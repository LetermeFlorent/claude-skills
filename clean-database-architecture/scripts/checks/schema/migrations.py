import re
from collections import Counter, defaultdict
from pathlib import PurePosixPath

from runs import git
from schema import CREATE, testing

LAYOUT_RULE, HISTORY_RULE = 7, 8
MIGRATION = re.compile(r"migrat", re.IGNORECASE)
NUMBER = re.compile(r"^(\d+)")
INSERT = re.compile(r"^\s*insert\s+into\s+[`\"\[]?(\w+)", re.IGNORECASE)
COPY = re.compile(r"\bselect\b", re.IGNORECASE)
COMMIT_MARK = "@"


def is_migration(item):
    return not item["test"] and any(MIGRATION.search(part) for part in PurePosixPath(item["rel"]).parts[:-1])


def layout(migrations):
    found, folders = [], defaultdict(list)
    for item in migrations:
        folders[str(PurePosixPath(item["rel"]).parent)].append(item)
    if len(folders) > 1:
        names = sorted(folders)
        found.append({"rule": LAYOUT_RULE, "file": names[1], "line": 0,
                      "what": f"migrations spread over {len(folders)} folders", "proof": ", ".join(names)})
    for folder, items in sorted(folders.items()):
        names = [PurePosixPath(i["rel"]).name for i in items if NUMBER.match(PurePosixPath(i["rel"]).name)]
        numbers = Counter(NUMBER.match(name).group(1) for name in names)
        found += [{"rule": LAYOUT_RULE, "file": folder, "line": 0, "what": f"migration number {number} used twice",
                   "proof": ", ".join(sorted(name for name in names if NUMBER.match(name).group(1) == number))}
                  for number, count in sorted(numbers.items()) if count > 1]
    for item in migrations:
        for index, line in enumerate(item["lines"], 1):
            if INSERT.match(line) and not COPY.search(line):
                found.append({"rule": LAYOUT_RULE, "file": item["rel"], "line": index,
                              "what": "rows inserted by a migration", "proof": line.strip()})
    return found


def edited(root, migrations):
    paths = [item["rel"] for item in migrations]
    log = git(root, "log", f"--format={COMMIT_MARK}%h", "--name-only", "--", *paths) if paths else None
    touched = Counter(line for line in (log or "").splitlines() if line and not line.startswith(COMMIT_MARK))
    return [{"rule": HISTORY_RULE, "file": rel, "line": 0, "what": "migration changed after it was added",
             "proof": f"{count} commits touch it"} for rel, count in sorted(touched.items()) if count > 1]


def twice(files, migrations):
    inside = {m["rel"] for m in migrations}
    defined = defaultdict(set)
    for item in files:
        if testing(item):
            continue
        for match in CREATE.finditer("\n".join(item["lines"])):
            defined[match.group(1).lower()].add(item["rel"])
    found = []
    for table, paths in sorted(defined.items()):
        outside = sorted(paths - inside)
        if outside and len(paths) > 1:
            found.append({"rule": HISTORY_RULE, "file": outside[0], "line": 0,
                          "what": f"table {table} defined in two places", "proof": ", ".join(sorted(paths))})
    return found


def check(files, root, config):
    migrations = [item for item in files if is_migration(item)]
    return layout(migrations) + edited(root, migrations) + twice(files, migrations), {"migrations": len(migrations)}
