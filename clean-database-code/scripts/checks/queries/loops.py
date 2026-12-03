import re

from queries import INLINE_LOOP, LOOP, WRITE, audited, block, finding, functions, is_query

LOOP_RULE, TRANSACTION_RULE = 2, 3
COMMIT = re.compile(r"\.commit\s*\(|\bcommit\b\s*;?\s*[\"'`]", re.IGNORECASE)
LEAST = 2
PER_ITEM = "query run once per item of a loop"


def in_loops(item):
    lines, found, seen = item["lines"], [], set()
    for index, line in enumerate(lines):
        inline = INLINE_LOOP.search(line)
        if inline and not LOOP.search(line) and is_query(line[:inline.start()]):
            seen.add(index)
            found.append(finding(LOOP_RULE, item, index, PER_ITEM))
        if not LOOP.search(line):
            continue
        inner = next((row for row in block(lines, index) if is_query(lines[row])), None)
        if inner is not None and inner not in seen:
            seen.add(inner)
            found.append(finding(LOOP_RULE, item, inner, PER_ITEM))
    return found


def split_writes(item):
    lines, found = item["lines"], []
    for start, body in functions(lines):
        writes = sum(bool(WRITE.search(lines[row])) for row in body)
        commits = sum(bool(COMMIT.search(lines[row])) for row in body)
        if writes >= LEAST and commits >= LEAST:
            found.append(finding(TRANSACTION_RULE, item, start,
                                 f"{writes} writes with {commits} commits: a failure leaves half the change"))
    return found


def check(files, root, config):
    found = []
    for item in audited(files):
        found += in_loops(item) + split_writes(item)
    return found, {}
