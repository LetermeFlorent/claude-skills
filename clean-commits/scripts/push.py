import os
import shutil
import sys

sys.dont_write_bytecode = True
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "lib"))

from common import FAILED, REFUSED, guard, joined, refuse, run
from ia import ai_paths, ia_pending, is_private
from message import ATTRIBUTION
from repo import (GIT, GITHUB_KIND, NO_REMOTE, ORIGIN, OTHER_KIND, branch, find_root, operation, remote, unpushed,
                  unpushed_files, unpushed_matching)

PUSH_TIMEOUT = 180
ACCOUNTS_VAR = "CLAUDE_SKILLS_ACCOUNTS"
SHELL = "sh"
SERVICE = "github"
ACCOUNTS_RUN = "run"
TOKEN_HELPER = "credential.helper=!f() { echo username=x-access-token; echo password=$GH_TOKEN; }; f"
GH = "gh"
CLEAR_HELPER = "credential.helper="
GH_HELPER = "credential.helper=!gh auth git-credential"
GH_TIMEOUT = 30
MISSING_TOOL = 127
REJECTED = ("rejected", "non-fast-forward", "fetch first")


def _push_args(name, upstream):
    return ["push"] if upstream else ["push", "-u", ORIGIN, name]


def _accounts_tool():
    value = os.environ.get(ACCOUNTS_VAR)
    return Path(value).expanduser() if value else None


def _accounts_problems(target, accounts):
    if target["kind"] != GITHUB_KIND or not accounts or accounts.exists():
        return []
    return [f"{ACCOUNTS_VAR} names {accounts.as_posix()}, which does not exist: fix the path or unset the variable"]


def _command(root, target, args, accounts=None):
    accounts = accounts or _accounts_tool()
    git = [GIT, "-c", CLEAR_HELPER, "-c", TOKEN_HELPER, *args]
    if target["kind"] == GITHUB_KIND and accounts and accounts.exists():
        return [shutil.which(SHELL) or SHELL, str(accounts), ACCOUNTS_RUN, SERVICE, target["owner"], "--cwd",
                root.as_posix(), "--", *git]
    return [GIT, *args]


def _problems(root, name, target):
    busy = operation(root)
    problems = [] if name else ["detached HEAD: ask the user which branch to push"]
    problems += [f"a {busy} is in progress"] if busy else []
    if target["kind"] == OTHER_KIND:
        problems.append(f"{target['url']} is neither GitHub nor a local or ssh remote: push it by hand")
    marked = unpushed_matching(root, ATTRIBUTION)
    problems += [f"{len(marked)} unpushed commits carry an attribution: run scrub.py first"] if marked else []
    return problems + _accounts_problems(target, _accounts_tool())


def _gh(root, target, args):
    accounts = _accounts_tool()
    if accounts and accounts.exists():
        code, out, _ = run([shutil.which(SHELL) or SHELL, str(accounts), ACCOUNTS_RUN, SERVICE, target["owner"],
                            "--cwd", root.as_posix(), "--", GH, *args], root, GH_TIMEOUT)
        if code == 0:
            return out
    if not shutil.which(GH):
        return None
    code, out, _ = run([GH, *args], root, GH_TIMEOUT)
    return out if code == 0 else None


def visibility(root, target):
    if target["kind"] != GITHUB_KIND or not target.get("name"):
        return None
    found = _gh(root, target, ["repo", "view", f"{target['owner']}/{target['name']}", "--json", "visibility", "-q",
                               ".visibility"])
    return found.strip() if found else None


def visibility_problems(seen, pending, pushed_ai):
    if is_private(seen):
        return [f"private repository: {len(pending)} .ia/ files not committed: run commit.py --all-ia first, "
                f"then push"] if pending else []
    if pushed_ai:
        return [f"{seen or 'unknown visibility, handled as public'}: unpushed commits carry AI files "
                f"({', '.join(pushed_ai[:5])}): untrack them per github-access, never push them"]
    return []


def _push(root, target, args):
    code, out, err = run(_command(root, target, args), root, PUSH_TIMEOUT)
    if code == MISSING_TOOL and _accounts_tool() and shutil.which(GH):
        print("accounts tool cannot run here: push through gh auth git-credential")
        code, out, err = run([GIT, "-c", CLEAR_HELPER, "-c", GH_HELPER, *args], root, PUSH_TIMEOUT)
    return code, joined(out, err)


def main():
    root = find_root(Path.cwd())
    name, upstream = branch(root)
    target = remote(root)
    if target["kind"] == NO_REMOTE:
        print("no remote: the commits stay local")
        return
    problems = _problems(root, name, target)
    seen = visibility(root, target) if target["kind"] == GITHUB_KIND else None
    if target["kind"] == GITHUB_KIND:
        problems += visibility_problems(seen, ia_pending(root)[0], ai_paths(unpushed_files(root)))
    if problems:
        refuse(problems)
    if not unpushed(root) and upstream:
        print("nothing to push")
        return
    if target["kind"] == GITHUB_KIND and not _accounts_tool():
        print(f"{ACCOUNTS_VAR} is not set: plain git push with the user's own credentials, no login window")
    code, output = _push(root, target, _push_args(name, upstream))
    if code == 0:
        print(f"pushed {name} to {target['url']}")
        if target["kind"] == GITHUB_KIND and not is_private(seen):
            print(f"{seen or 'visibility unknown, handled as public'}: work left undone goes to GitHub issues now "
                  f"(github-access), their URLs in the report")
    elif any(word in output for word in REJECTED):
        print(f"rejected, the remote has commits this branch lacks. Never forced: the user runs git pull --rebase\n"
              f"{output}")
        sys.exit(REFUSED)
    else:
        print(f"push failed, not retried:\n{output}")
        sys.exit(FAILED)


if __name__ == "__main__":
    guard(main, "push through the tool named by CLAUDE_SKILLS_ACCOUNTS when that variable is set, "
                "else ask the user to push")
