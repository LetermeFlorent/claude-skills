import re
from pathlib import PurePosixPath

STATEMENT = re.compile(r"\b(select\s.+\sfrom|insert\s+into|update\s+\w+\s+set|delete\s+from|replace\s+into)\b",
                       re.IGNORECASE)
WRITE = re.compile(r"\b(insert\s+into|update\s+\w+\s+set|delete\s+from|replace\s+into)\b", re.IGNORECASE)
CALL = re.compile(r"\b(execute\w*|query\w*|prepare\w*|raw|exec|fetch_all|fetch_one|sqlx::query\w*)\s*[!(]")
CONNECT = re.compile(r"\b(sqlite3\.connect|psycopg2?\.connect|pymysql\.connect|mysql\.connector\.connect|connect|"
                     r"createConnection|createPool|Connection::open\w*|sql\.Open|DriverManager\.getConnection)\s*\(")
LOOP = re.compile(r"^\s*(for|while|loop)\b|\.(forEach|map|each|for_each)\s*\(")
INLINE_LOOP = re.compile(r"\bfor\b.+\bin\b")
FUNCTION = re.compile(r"^\s*(pub(\(\w+\))?\s+)?(async\s+)?(def|function|fn|func)\s+(\w+)")
TEST_STEM = re.compile(r"(^|_)tests?$|^test_|\.(test|spec)$", re.IGNORECASE)
MIGRATION = re.compile(r"migrat", re.IGNORECASE)
TAB_WIDTH = 4


def indent(line):
    return len(line.expandtabs(TAB_WIDTH)) - len(line.expandtabs(TAB_WIDTH).lstrip())


def is_query(line):
    return bool(CALL.search(line) or STATEMENT.search(line))


def block(lines, start):
    head = indent(lines[start])
    end = start + 1
    while end < len(lines) and (not lines[end].strip() or indent(lines[end]) > head):
        end += 1
    return range(start + 1, end)


def functions(lines):
    for index, line in enumerate(lines):
        if FUNCTION.match(line):
            yield index, block(lines, index)


def audited(files):
    for item in files:
        path = PurePosixPath(item["rel"])
        if (item["code"] and not item["test"] and not TEST_STEM.search(item["path"].stem)
                and not any(MIGRATION.search(part) for part in path.parts[:-1])):
            yield item


def finding(rule, item, index, what):
    return {"rule": rule, "file": item["rel"], "line": index + 1, "what": what,
            "proof": item["lines"][index].strip()}
