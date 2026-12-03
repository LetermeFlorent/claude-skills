import re

NAME = r"[`\"\[]?(\w+)[`\"\]]?"
CREATE = re.compile(rf"create\s+table\s+(?:if\s+not\s+exists\s+)?(?:\w+\.)?{NAME}\s*\(", re.IGNORECASE)
INDEX = re.compile(rf"create\s+(?:unique\s+)?index\s+(?:if\s+not\s+exists\s+)?\w+\s+on\s+{NAME}\s*\(([^)]*)\)",
                   re.IGNORECASE)
ADD = re.compile(rf"alter\s+table\s+{NAME}\s+add\s+(?:column\s+)?{NAME}\s+([^;]*)", re.IGNORECASE)
TABLE_CONSTRAINT = re.compile(r"^(constraint\s+\w+\s+)?(primary\s+key|foreign\s+key|unique|check|index|key)\b",
                              re.IGNORECASE)
COLUMNS = re.compile(r"\(([^)]*)\)")
PRIMARY = re.compile(r"primary\s+key", re.IGNORECASE)
REFERENCES = re.compile(r"\breferences\b", re.IGNORECASE)
UNIQUE = re.compile(r"\bunique\b", re.IGNORECASE)
IDENTIFIER = re.compile(r"^[A-Za-z_]\w*$")
KEYWORDS = {"column", "constraint", "primary", "foreign", "unique", "check", "key", "index"}
TEST_STEM = re.compile(r"(^|_)tests?$|^test_|\.(test|spec)$", re.IGNORECASE)
UNKNOWN = "?"
OPEN, CLOSE, COMMA = "(", ")", ","


def testing(item):
    return item["test"] or bool(TEST_STEM.search(item["path"].stem))


def _body(text, start):
    depth, index = 1, start
    while index < len(text) and depth:
        depth += {OPEN: 1, CLOSE: -1}.get(text[index], 0)
        index += 1
    return text[start:index - 1]


def _parts(body):
    parts, depth, current = [], 0, []
    for char in body:
        depth += {OPEN: 1, CLOSE: -1}.get(char, 0)
        if char == COMMA and not depth:
            parts.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    parts.append("".join(current).strip())
    return [part for part in parts if part]


def _names(text):
    found = COLUMNS.search(text)
    return [name.strip(" `\"[]").lower() for name in found.group(1).split(COMMA)] if found else []


def _column(part):
    words = part.split(None, 2)
    return {"name": words[0].strip("`\"[]"), "type": words[1].upper() if len(words) > 1 else "",
            "rest": words[2] if len(words) > 2 else ""}


def _table(name, body, where):
    table = {"name": name, **where, "columns": [], "primary": [], "foreign": set(), "indexed": set()}
    for part in _parts(body):
        constraint = TABLE_CONSTRAINT.match(part)
        if constraint:
            kind = constraint.group(2).lower()
            names = _names(part)
            if kind.startswith("primary"):
                table["primary"] = names
            elif kind.startswith("foreign"):
                table["foreign"].update(names)
            elif kind in ("unique", "index", "key") and names:
                table["indexed"].add(names[0])
            continue
        column = _column(part)
        if not IDENTIFIER.match(column["name"]) or column["name"].lower() in KEYWORDS:
            table["primary"] = table["primary"] or ([UNKNOWN] if PRIMARY.search(part) else [])
            continue
        table["columns"].append(column)
        if PRIMARY.search(column["rest"]):
            table["primary"] = [column["name"].lower()]
        if REFERENCES.search(column["rest"]):
            table["foreign"].add(column["name"].lower())
        if UNIQUE.search(column["rest"]):
            table["indexed"].add(column["name"].lower())
    return table


def line_of(text, offset):
    return text.count("\n", 0, offset) + 1


def parse(text, rel):
    tables, indexes, added = [], [], []
    for match in CREATE.finditer(text):
        where = {"file": rel, "line": line_of(text, match.start())}
        tables.append(_table(match.group(1), _body(text, match.end()), where))
    for match in INDEX.finditer(text):
        first = match.group(2).split(COMMA)[0].strip(" `\"[]").lower()
        indexes.append((match.group(1).lower(), first))
    for match in ADD.finditer(text):
        added.append({"table": match.group(1).lower(), "file": rel, "line": line_of(text, match.start()),
                      **_column(f"{match.group(2)} {match.group(3)}")})
    return tables, indexes, added


def collect(files):
    tables, indexes, added = [], [], []
    for item in files:
        text = "\n".join(item["lines"])
        if testing(item) or not ("create" in text.lower() or "alter" in text.lower()):
            continue
        found = parse(text, item["rel"])
        tables += found[0]
        indexes += found[1]
        added += found[2]
    for table in tables:
        table["indexed"].update(first for owner, first in indexes if owner == table["name"].lower())
        table["indexed"].update(table["primary"][:1])
        for column in added:
            if column["table"] == table["name"].lower() and column["name"].lower() not in KEYWORDS:
                table["columns"].append(column)
                if REFERENCES.search(column["rest"]):
                    table["foreign"].add(column["name"].lower())
    return tables
