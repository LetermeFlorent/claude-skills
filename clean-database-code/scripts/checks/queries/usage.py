import re

from queries import CONNECT, FUNCTION, STATEMENT, audited, finding, functions, is_query

CLOSE_RULE, STAR_RULE, BOUND_RULE, SWALLOW_RULE, SETTING_RULE = 4, 5, 6, 7, 8
STAR = re.compile(r"\bselect\s+(\w+\.)?\*\s", re.IGNORECASE)
BOUNDED = re.compile(r"\b(where|limit|top\s+\d|fetch\s+first|count|sum|min|max|avg|group\s+by|exists)\b",
                     re.IGNORECASE)
SELECT = re.compile(r"\bselect\s.+\sfrom\b", re.IGNORECASE)
MANAGED = re.compile(r"^\s*(with|using|try\s*\(|await\s+using)\b|^\s*return\s+(await\s+)?[\w.:]+\(|\.close\(|\bdefer\b")
CLOSED = re.compile(r"\.(close|end|release|dispose)\s*\(|\bdrop\(|\bdefer\b")
EMPTY_HANDLER = re.compile(r"^\s*(except\b[^:]*:\s*(pass)?\s*$|}\s*catch\s*(\([^)]*\))?\s*\{\s*}?\s*$)")
QUIET = {"pass", "}", "continue", "return", "return None", "return null;", "return;"}
IGNORED = re.compile(r"\blet\s+_\s*=.*\b(execute|query)|\b(execute|query)\w*\(.*\)\s*\.ok\(\)\s*;")
DSN = re.compile(r"\b[a-z][\w+.-]*://[^\s:/@'\"]+:[^\s@'\"]+@", re.IGNORECASE)
LITERAL = re.compile(r"^\s*\w*(db|database|dsn|conn)\w*\s*[:=]\s*[\"'][^\"']+[\"']|" + CONNECT.pattern + r"\s*[\"']",
                     re.IGNORECASE)
ENV = re.compile(r"environ|getenv|process\.env|env::var|os\.Getenv|config", re.IGNORECASE)
LOOK_BACK = 10
CLOSED_ON_DROP = {".rs", ".cpp", ".cc", ".hpp"}
SECRET = "secret"


def connections(item):
    lines, found = item["lines"], []
    if item["path"].suffix in CLOSED_ON_DROP:
        return found
    for start, body in functions(lines):
        rows = [start, *body]
        if any(CLOSED.search(lines[row]) for row in rows):
            continue
        for row in rows:
            if CONNECT.search(lines[row]) and not FUNCTION.match(lines[row]) and not MANAGED.search(lines[row]):
                found.append(finding(CLOSE_RULE, item, row, "connection opened and never closed or pooled"))
    return found


def statements(item):
    found = []
    for index, line in enumerate(item["lines"]):
        if STAR.search(line):
            found.append(finding(STAR_RULE, item, index, "SELECT * reads every column"))
        if SELECT.search(line) and not BOUNDED.search(line):
            found.append(finding(BOUND_RULE, item, index, "query reads a whole table with no limit"))
    return found


def swallowed(item):
    lines, found = item["lines"], []
    for index, line in enumerate(lines):
        if IGNORED.search(line):
            found.append(finding(SWALLOW_RULE, item, index, "database error ignored"))
            continue
        if not EMPTY_HANDLER.match(line):
            continue
        after = next((text.strip() for text in lines[index + 1:] if text.strip()), "")
        quiet = line.rstrip().endswith(("pass", "}")) or after in QUIET
        if quiet and any(is_query(text) for text in lines[max(0, index - LOOK_BACK):index]):
            found.append(finding(SWALLOW_RULE, item, index, "database error caught and dropped"))
    return found


def settings(item):
    found = []
    for index, line in enumerate(item["lines"]):
        if DSN.search(line):
            found.append({**finding(SETTING_RULE, item, index, "database password written in the code"), "cap": SECRET})
        elif LITERAL.search(line) and not ENV.search(line) and not STATEMENT.search(line):
            found.append(finding(SETTING_RULE, item, index, "database location written in the code"))
    return found


def check(files, root, config):
    found = []
    for item in audited(files):
        found += connections(item) + statements(item) + swallowed(item) + settings(item)
    return found, {}
