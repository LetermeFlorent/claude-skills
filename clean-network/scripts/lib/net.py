import re

CALL = re.compile(r"(?<![\w.])(fetch|fetcher)\s*\(|\baxios(\.(get|post|put|patch|delete|head|request))?\s*\(|"
                  r"\bhttps?\.(get|request)\s*\(|\b(requests|httpx)\.(get|post|put|patch|delete|head|request)\s*\(|"
                  r"\burlopen\s*\(|\breqwest::(blocking::)?get\s*\(|\bhttp\.(Get|Post|Head|PostForm)\s*\(|"
                  r"\.(GetAsync|PostAsync|PutAsync|DeleteAsync|SendAsync)\s*\(")
LOOP = re.compile(r"^\s*(for|while|loop)\b|\.(forEach|map|each|for_each)\s*\(")
INLINE_LOOP = re.compile(r"\bfor\b.+\bin\b")
ENDLESS = re.compile(r"^\s*(while\s*\(?\s*(true|True|1)\s*\)?|for\s*\(\s*;\s*;\s*\)|loop)\s*[:{]?\s*$")
FUNCTION = re.compile(r"^\s*(export\s+)?(pub(\(\w+\))?\s+)?(async\s+)?(def|function|fn|func)\s+(\w+)")
TEST_STEM = re.compile(r"(^|_)tests?$|^test_|\.(test|spec)$", re.IGNORECASE)
TAB_WIDTH = 4
CALL_LINES = 12


def indent(line):
    return len(line.expandtabs(TAB_WIDTH)) - len(line.expandtabs(TAB_WIDTH).lstrip())


def block(lines, start):
    head = indent(lines[start])
    end = start + 1
    while end < len(lines) and (not lines[end].strip() or indent(lines[end]) > head):
        end += 1
    return range(start + 1, end)


def call_text(lines, index, start):
    depth, parts = 0, []
    for row in range(index, min(index + CALL_LINES, len(lines))):
        text = lines[row][start:] if row == index else lines[row]
        parts.append(text)
        depth += text.count("(") - text.count(")")
        if depth <= 0:
            break
    return " ".join(parts)


def audited(files):
    for item in files:
        if item["code"] and not item["test"] and not TEST_STEM.search(item["path"].stem):
            yield item


def finding(rule, item, index, what):
    return {"rule": rule, "file": item["rel"], "line": index + 1, "what": what,
            "proof": item["lines"][index].strip()}
