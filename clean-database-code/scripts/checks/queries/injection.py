import re

from queries import STATEMENT, audited, finding

RULE = 1
CAP = "injection"
BUILT = re.compile(r"\bf[\"'].*\{|[\"']\s*%\s*[(\w]|[\"']\s*\+\s*\w|\w\s*\+\s*[\"']|\.format\(|`[^`]*\$\{|"
                   r"\bformat!\(|\bSprintf\(|String\.format\(|\bsprintf\(|\.concat\(")


def check(files, root, config):
    found = []
    for item in audited(files):
        for index, line in enumerate(item["lines"]):
            if STATEMENT.search(line) and BUILT.search(line):
                found.append({**finding(RULE, item, index, "query text built from values instead of placeholders"),
                              "cap": CAP})
    return found, {"code_files": sum(item["code"] for item in files)}
