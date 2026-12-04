import re

from net import CALL, ENDLESS, FUNCTION, INLINE_LOOP, LOOP, audited, block, call_text, finding

TIMEOUT_RULE, LOOP_RULE, REUSE_RULE, RETRY_RULE = 1, 2, 4, 8
TIMED = re.compile(r"timeout|signal|deadline|WithTimeout", re.IGNORECASE)
NEVER_TIMED = re.compile(r"\bhttp\.(Get|Post|Head|PostForm)\s*\(|\breqwest::(blocking::)?get\s*\(")
CLIENT = re.compile(r"\baxios\.create\s*\(|\bhttp\.Client\s*\{|\breqwest::(blocking::)?Client::new\s*\(")
PER_CALL = re.compile(r"\b(requests|httpx)\.(get|post|put|patch|delete|head|request)\s*\(|"
                      r"\breqwest::(blocking::)?get\s*\(|\bnew\s+HttpClient\s*\(")
SHARED = re.compile(r"\bstatic\b|\breadonly\b")
BOUND = re.compile(r"attempt|retr|tries|max|limit", re.IGNORECASE)
LOOK_BACK = 3
CLIENT_LINES = 6
NO_TIMEOUT = "outgoing call with no timeout: a stalled server holds it forever"
PER_ITEM = "network call run once per item of a loop"


def _timed(lines, index, match):
    before = " ".join(lines[max(0, index - LOOK_BACK):index])
    return bool(TIMED.search(call_text(lines, index, match.start()))) or bool(TIMED.search(before))


def timeouts(item):
    lines, found = item["lines"], []
    for index, line in enumerate(lines):
        if FUNCTION.match(line):
            continue
        match = CALL.search(line)
        if match and (NEVER_TIMED.search(line) or not _timed(lines, index, match)):
            found.append(finding(TIMEOUT_RULE, item, index, NO_TIMEOUT))
            continue
        if CLIENT.search(line) and not TIMED.search(" ".join(lines[index:index + CLIENT_LINES])):
            found.append(finding(TIMEOUT_RULE, item, index, "HTTP client built with no timeout"))
    return found


def in_loops(item):
    lines, found, seen = item["lines"], [], set()
    for index, line in enumerate(lines):
        loop = None if ENDLESS.match(line) else LOOP.search(line)
        inline = INLINE_LOOP.search(line)
        same = (loop and CALL.search(line, loop.end())) or (inline and not loop and CALL.search(line[:inline.start()]))
        if same:
            seen.add(index)
            found.append(finding(LOOP_RULE, item, index, PER_ITEM))
        if not loop:
            continue
        inner = next((row for row in block(lines, index) if CALL.search(lines[row])), None)
        if inner is not None and inner not in seen:
            seen.add(inner)
            found.append(finding(LOOP_RULE, item, inner, PER_ITEM))
    return found


def reuse(item):
    found = []
    for index, line in enumerate(item["lines"]):
        if PER_CALL.search(line) and not SHARED.search(line):
            found.append(finding(REUSE_RULE, item, index, "new connection per call: no shared client or session"))
    return found


def retries(item):
    lines, found = item["lines"], []
    for index, line in enumerate(lines):
        if not ENDLESS.match(line):
            continue
        body = [lines[row] for row in block(lines, index)]
        if any(CALL.search(text) for text in body) and not any(BOUND.search(text) for text in body):
            found.append(finding(RETRY_RULE, item, index, "call repeated in an endless loop with no attempt limit"))
    return found


def check(files, root, config):
    found = []
    for item in audited(files):
        found += timeouts(item) + in_loops(item) + reuse(item) + retries(item)
    return found, {"code_files": sum(item["code"] for item in files)}
