import re

from paths import OK_KIND, classify
from repo import DELETED, UNTRACKED, read

IA_SPEC = ":(glob)**/.ia/**"
SKIPPED = re.compile(r"(^|/)\.ia/worktrees/")
AI_FILES = re.compile(r"(^|/)(\.ia|\.claude|\.codex|\.gemini|\.cursor|\.windsurf|\.continue|\.opencode)/"
                      r"|(^|/)\.aider[^/]*$|(^|/)(\.clinerules|\.cursorrules|CLAUDE\.md|CLAUDE\.local\.md|AGENTS\.md"
                      r"|GEMINI\.md)$|(^|/)\.github/copilot-instructions\.md$")
PRIVATE = ("PRIVATE", "INTERNAL")
PUBLIC = "PUBLIC"
MODIFIED = " M"


def kept_path(path):
    return bool(path) and not path.endswith("/") and not SKIPPED.search(path)


def _listed(root, flag):
    output = read(root, "ls-files", "-z", flag, "--", IA_SPEC) or ""
    return [path for path in output.split("\0") if kept_path(path)]


def _entry(path, code):
    return {"code": code, "path": path, "new": code == UNTRACKED, "deleted": DELETED in code}


def ia_entries(root):
    found = {path: _entry(path, UNTRACKED) for path in _listed(root, "--others")}
    found.update({path: _entry(path, MODIFIED) for path in _listed(root, "--modified")})
    found.update({path: _entry(path, " " + DELETED) for path in _listed(root, "--deleted")})
    return list(found.values())


def ia_pending(root):
    kept, left = [], []
    for entry in ia_entries(root):
        kind, reason = classify(root, entry, allow_ia=True)
        if kind == OK_KIND:
            kept.append(entry)
        else:
            left.append(f"{entry['path']}: {kind}, {reason}")
    return kept, left


def ai_paths(paths):
    return [path for path in paths if AI_FILES.search(path)]


def is_private(visibility):
    return visibility in PRIVATE
