import argparse
import datetime
import os
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
DIGEST = HERE.parents[1] / "stop-resume-agents" / "scripts"
for folder in (HERE / "lib", DIGEST / "lib", DIGEST):
    sys.path.insert(0, str(folder))

from agent_digest import find_transcripts
from common import config_dir
from status import classify, line
from transcript import collect, read_entries, read_meta

POLL = 30
FRESH = 2 * POLL
FAILED = 2
HINT = "run TaskList or ListAgents, and SendMessage each running agent asking for one line on where it is"


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Wait, then say which subagents of this session look stuck.")
    parser.add_argument("--wait", type=int, default=300, help="seconds to wait before the check")
    parser.add_argument("--stale", type=int, default=10, help="minutes without activity that count as stuck")
    parser.add_argument("--session", default=os.environ.get("CLAUDE_CODE_SESSION_ID", ""))
    parser.add_argument("--config", default=config_dir())
    return parser.parse_args(argv)


def running(transcripts):
    return {k: v for k, v in transcripts.items() if read_meta(v).get("finished") is not True}


def lock_path(session):
    return Path(tempfile.gettempdir()) / "claude-skills" / "watch" / f"{session}.lock"


def lock_is_fresh(path):
    try:
        return time.time() - path.stat().st_mtime < FRESH
    except OSError:
        return False


def wait(args, lock):
    end = time.monotonic() + args.wait
    while time.monotonic() < end:
        lock.touch()
        if not running(find_transcripts(args.config, args.session)):
            return
        time.sleep(min(POLL, max(0, end - time.monotonic())))


def report(args):
    transcripts = find_transcripts(args.config, args.session)
    alive = running(transcripts)
    now = datetime.datetime.now(datetime.timezone.utc)
    flagged = 0
    for agent_id, path in sorted(alive.items()):
        verdict = classify(collect(read_entries(path)), now, args.stale)
        flagged += verdict[0] != "ok"
        print(line(agent_id, read_meta(path).get("description", ""), verdict))
    print(f"running: {len(alive)}, flagged: {flagged}, done: {len(transcripts) - len(alive)}")
    print("next: start the watch again" if alive else "next: none, no subagent running")


def main(argv):
    args = parse_args(argv)
    if not args.session:
        print("no session id: CLAUDE_CODE_SESSION_ID is empty; pass --session <id>")
        sys.exit(FAILED)
    lock = lock_path(args.session)
    if lock_is_fresh(lock):
        print(f"watch already running for this session ({lock.as_posix()}); do not start another")
        return
    lock.parent.mkdir(parents=True, exist_ok=True)
    try:
        wait(args, lock)
        report(args)
    finally:
        lock.unlink(missing_ok=True)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        main(sys.argv[1:])
    except KeyboardInterrupt:
        sys.exit(FAILED)
    except Exception as error:
        print(f"watch-subagents: {type(error).__name__}: {error}")
        print(f"by hand: {HINT}")
        sys.exit(1)
