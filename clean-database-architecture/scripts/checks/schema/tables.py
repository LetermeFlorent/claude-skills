import re
from collections import Counter

from schema import collect

KEY_RULE, FOREIGN_RULE, INDEX_RULE, TYPE_RULE, NAMING_RULE, UNUSED_RULE = 1, 2, 3, 4, 6, 9
ID_SUFFIX = "_id"
FLOATS = {"REAL", "FLOAT", "DOUBLE", "DOUBLE PRECISION", "FLOAT4", "FLOAT8"}
TEXTS = ("TEXT", "VARCHAR", "CHAR", "NVARCHAR", "STRING")
MONEY = re.compile(r"(price|amount|total|cost|balance|fee|salary|tax|money)", re.IGNORECASE)
DATE = re.compile(r"(_at|_on|date|time)$", re.IGNORECASE)
FLAG = re.compile(r"^(is|has|can)_", re.IGNORECASE)
SNAKE = re.compile(r"^[a-z0-9_]+$")
DDL = re.compile(r"^\s*(create|alter|drop)\s", re.IGNORECASE)


def finding(rule, place, what, proof):
    return {"rule": rule, "file": place["file"], "line": place["line"], "what": what, "proof": proof}


def keys(table):
    found = [] if table["primary"] else [finding(KEY_RULE, table, f"table {table['name']} has no primary key",
                                                 "no PRIMARY KEY in its CREATE TABLE")]
    for column in table["columns"]:
        name = column["name"].lower()
        if not name.endswith(ID_SUFFIX) or name in table["primary"]:
            continue
        where = {"file": column.get("file", table["file"]), "line": column.get("line", table["line"])}
        if name not in table["foreign"]:
            found.append(finding(FOREIGN_RULE, where, f"{table['name']}.{column['name']} is not a foreign key",
                                 f"{column['name']} {column['type']} {column['rest']}".strip()))
        elif name not in table["indexed"]:
            found.append(finding(INDEX_RULE, where, f"foreign key {table['name']}.{column['name']} has no index",
                                 "no CREATE INDEX starting with this column"))
    return found


def types(table):
    found = []
    for column in table["columns"]:
        name, kind = column["name"], column["type"].split("(")[0]
        if MONEY.search(name) and kind in FLOATS:
            why = "money stored as a float"
        elif DATE.search(name) and kind.startswith(TEXTS):
            why = "date stored as text"
        elif FLAG.search(name) and kind.startswith(TEXTS):
            why = "boolean stored as text"
        else:
            continue
        found.append(finding(TYPE_RULE, table, f"{table['name']}.{name}: {why}", f"{name} {column['type']}"))
    return found


def naming(tables):
    styles = Counter("snake_case" if SNAKE.match(table["name"]) else "other" for table in tables)
    found = []
    for table in tables:
        odd = [column["name"] for column in table["columns"] if not SNAKE.match(column["name"])]
        if not SNAKE.match(table["name"]) and styles["snake_case"] >= styles["other"]:
            found.append(finding(NAMING_RULE, table, f"table {table['name']} breaks snake_case",
                                 f"{styles['snake_case']} other tables in snake_case"))
        if odd:
            found.append(finding(NAMING_RULE, table, f"columns of {table['name']} break snake_case", ", ".join(odd)))
    return found


def unused(tables, project):
    code = "\n".join(line for item in project if item["code"] and not item["rel"].endswith(".sql")
                     for line in item["lines"] if not DDL.match(line)).lower()
    return [finding(UNUSED_RULE, table, f"table {table['name']} is never used outside schema files",
                    f"no '{table['name']}' in code outside CREATE, ALTER and DROP lines")
            for table in tables if not re.search(rf"\b{re.escape(table['name'].lower())}\b", code)]


def check(files, root, config):
    tables = collect(files)
    first = {}
    for table in sorted(tables, key=lambda table: table["file"]):
        first.setdefault(table["name"].lower(), table)
    kept = list(first.values())
    found = [item for table in kept for item in keys(table) + types(table)]
    found += naming(kept) + unused(kept, config.get("project_files", files))
    return found, {"tables": len(kept)}
