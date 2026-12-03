import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS / "lib"))
sys.path.insert(0, str(SCRIPTS / "checks" / "schema"))

import engine
import access
import measure
import migrations
import schema
import tables

INIT = ("CREATE TABLE customers (id INTEGER PRIMARY KEY, email TEXT UNIQUE);\n"
        "CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers(id), "
        "total REAL, created_at TEXT);\n"
        "CREATE TABLE order_items (order_id INTEGER, product_id INTEGER, qty INTEGER);\n")


def project(base, tree):
    root = Path(base)
    for rel, text in tree.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return [measure.describe(root / rel, root) for rel in tree]


def found(module, files, root):
    return sorted((item["rule"], item["what"]) for item in module.check(files, root, {})[0])


class SchemaTest(unittest.TestCase):
    def test_parse_reads_keys_and_constraints(self):
        parsed = schema.parse(INIT, "init.sql")[0]
        orders = next(table for table in parsed if table["name"] == "orders")
        self.assertEqual(orders["primary"], ["id"])
        self.assertEqual(orders["foreign"], {"customer_id"})
        self.assertEqual([column["name"] for column in orders["columns"]], ["id", "customer_id", "total", "created_at"])

    def test_placeholder_column_keeps_primary_key(self):
        parsed = schema.parse('"CREATE TABLE items ({KEY} INTEGER PRIMARY KEY, name TEXT)"', "items.rs")[0]
        self.assertEqual(parsed[0]["primary"], [schema.UNKNOWN])


class ChecksTest(unittest.TestCase):
    def test_tables_flag_keys_types_and_unused(self):
        with tempfile.TemporaryDirectory() as base:
            tree = {"db/migrations/001_init.sql": INIT, "app/repo.py": "SQL = 'FROM orders, customers'\n"}
            files = project(base, tree)
            rules = found(tables, files, Path(base))
        self.assertIn((1, "table order_items has no primary key"), rules)
        self.assertIn((2, "order_items.order_id is not a foreign key"), rules)
        self.assertIn((3, "foreign key orders.customer_id has no index"), rules)
        self.assertIn((4, "orders.total: money stored as a float"), rules)
        self.assertIn((4, "orders.created_at: date stored as text"), rules)
        self.assertIn((9, "table order_items is never used outside schema files"), rules)
        self.assertNotIn((9, "table orders is never used outside schema files"), rules)

    def test_migrations_flag_numbers_seeds_and_copies(self):
        tree = {"db/migrations/001_init.sql": INIT,
                "db/migrations/002_a.sql": "INSERT INTO customers VALUES (1, 'a');\n",
                "db/migrations/002_b.sql": "INSERT INTO kept SELECT * FROM orders;\n",
                "sql/schema.sql": "CREATE TABLE orders (id INTEGER);\n"}
        with tempfile.TemporaryDirectory() as base:
            rules = found(migrations, project(base, tree), Path(base))
        self.assertIn((7, "migration number 002 used twice"), rules)
        self.assertEqual(rules.count((7, "rows inserted by a migration")), 1)
        self.assertIn((8, "table orders defined in two places"), rules)

    def test_access_flags_sql_in_handlers_only(self):
        tree = {"app/web.py": "db.execute('DELETE FROM orders WHERE id = ?', (1,))\n",
                "app/preview.py": "db.execute('DELETE FROM orders WHERE id = ?', (1,))\n"}
        with tempfile.TemporaryDirectory() as base:
            rules = [item["file"] for item in access.check(project(base, tree), Path(base), {})[0]]
        self.assertEqual(rules, ["app/web.py"])

    def test_every_rule_has_a_phase(self):
        self.assertEqual(set(engine.PHASES), set(engine.RULES))


if __name__ == "__main__":
    unittest.main()
