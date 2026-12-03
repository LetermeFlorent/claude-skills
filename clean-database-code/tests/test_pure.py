import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS / "lib"))
sys.path.insert(0, str(SCRIPTS / "checks" / "queries"))

import engine
import injection
import loops
import measure
import usage

ORDERS = (
    "import sqlite3\n\nDB_PATH = \"/var/data/shop.db\"\n\n\n"
    "def find(conn, name):\n"
    "    return conn.execute(f\"SELECT * FROM customers WHERE name = '{name}'\").fetchone()\n\n\n"
    "def totals(conn):\n"
    "    for (order_id,) in conn.execute(\"SELECT id FROM orders\").fetchall():\n"
    "        conn.execute(\"SELECT qty FROM items WHERE order_id = ?\", (order_id,))\n\n\n"
    "def place(conn, items):\n"
    "    conn.execute(\"INSERT INTO orders (total) VALUES (?)\", (1,))\n"
    "    conn.commit()\n"
    "    conn.execute(\"UPDATE stock SET qty = qty - 1 WHERE id = ?\", (2,))\n"
    "    conn.commit()\n\n\n"
    "def count(day):\n"
    "    conn = sqlite3.connect(DB_PATH)\n"
    "    return conn.execute(\"SELECT COUNT(*) FROM orders WHERE day = ?\", (day,)).fetchone()\n\n\n"
    "def remove(conn, order_id):\n"
    "    try:\n"
    "        conn.execute(\"DELETE FROM orders WHERE id = ?\", (order_id,))\n"
    "    except Exception:\n"
    "        pass\n")
SAFE = ("def find(conn, name):\n"
        "    with connect() as conn:\n"
        "        return conn.execute(\"SELECT id, name FROM customers WHERE name = ?\", (name,)).fetchone()\n")


def lines_of(module, text, rel="app/orders.py"):
    with tempfile.TemporaryDirectory() as base:
        path = Path(base) / rel
        path.parent.mkdir(parents=True)
        path.write_text(text, encoding="utf-8")
        files = [measure.describe(path, Path(base))]
        return sorted((item["rule"], item["line"]) for item in module.check(files, Path(base), {})[0])


class QueriesTest(unittest.TestCase):
    def test_injection_flags_built_query(self):
        self.assertEqual(lines_of(injection, ORDERS), [(1, 7)])

    def test_loops_flag_query_in_loop_and_split_commits(self):
        self.assertEqual(lines_of(loops, ORDERS), [(2, 12), (3, 15)])

    def test_shape_flags_star_bound_connection_swallow_and_path(self):
        found = lines_of(usage, ORDERS)
        for expected in ((5, 7), (6, 11), (4, 23), (7, 30), (8, 3)):
            self.assertIn(expected, found)

    def test_clean_code_gives_nothing(self):
        for module in (injection, loops, usage):
            self.assertEqual(lines_of(module, SAFE), [])

    def test_tests_and_migrations_are_skipped(self):
        self.assertEqual(lines_of(injection, ORDERS, "tests/test_orders.py"), [])
        self.assertEqual(lines_of(usage, ORDERS, "db/migrations/run.py"), [])

    def test_every_rule_has_a_phase(self):
        self.assertEqual(set(engine.PHASES), set(engine.RULES))


if __name__ == "__main__":
    unittest.main()
