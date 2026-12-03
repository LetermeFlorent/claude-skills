import re
from pathlib import PurePosixPath

from schema import testing

RULE = 11
STATEMENT = re.compile(r"\b(select\s.+\sfrom|insert\s+into|update\s+\w+\s+set|delete\s+from)\b", re.IGNORECASE)
WORD = re.compile(r"[a-z0-9]+")
OUTER = {"web", "http", "api", "route", "routes", "handler", "handlers", "controller", "controllers", "view",
         "views", "page", "pages", "component", "components", "ui", "screen", "screens", "cli", "command",
         "commands"}


def outer_layer(rel):
    path = PurePosixPath(rel)
    return any(OUTER & set(WORD.findall(part.lower())) for part in (*path.parts[:-1], path.stem))


def check(files, root, config):
    found = []
    for item in files:
        if not item["code"] or testing(item) or item["rel"].endswith(".sql") or not outer_layer(item["rel"]):
            continue
        line = next((index for index, text in enumerate(item["lines"], 1) if STATEMENT.search(text)), None)
        if line:
            found.append({"rule": RULE, "file": item["rel"], "line": line,
                          "what": "SQL written in a handler or UI file, outside the data layer",
                          "proof": item["lines"][line - 1].strip()})
    return found, {"code_files": sum(item["code"] for item in files)}
