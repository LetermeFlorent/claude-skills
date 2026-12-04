import datetime
import json
import shutil
import sys
import threading
from pathlib import Path

sys.dont_write_bytecode = True

MARKER = "<!-- away-mode v1 -->"
CHOICES = "## Choices made alone"
WAITING = "## Waiting for you"
ENCODING = "utf-8"
STDIN_WAIT = 2
QUESTION_MARK = "?"
EMPTY = "{}"
FAILED = 2
SCRIPT = f'"{Path(sys.executable).as_posix()}" -I "{Path(__file__).resolve().as_posix()}"'
ASK_REASON = ("The user is away (/away) and will not answer. Do not ask. Take the recommended option, else the "
              "safest one, log it with " + SCRIPT + ' log "<project> | <question> | <option taken>", go on. '
              "A decision only the user can make: do not take it, log it with " + SCRIPT +
              ' wait "<project> | <decision> | <what is parked>", go on with the rest.')
STOP_REASON = ("The user is away (/away) and will not answer. If your last message asks the user anything or waits "
               "for an answer: take the recommended option, log it with " + SCRIPT +
               ' log "<project> | <question> | <option taken>", go on working. If the work is done, or you wait on '
               "background agents or commands that will wake you, end your turn again.")


def away_file():
    return Path.home() / ".ia" / "away.md"


def stamp():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def start_text(when, note):
    return f"{MARKER}\naway since: {when}\nnote: {note or 'none'}\n\n{CHOICES}\n\n{WAITING}\n"


def add_line(text, section, line):
    entry = f"- {line.strip()}\n"
    if section == WAITING or WAITING not in text:
        return text.rstrip("\n") + "\n" + entry
    head, tail = text.split(WAITING, 1)
    return head.rstrip("\n") + "\n" + entry + "\n" + WAITING + tail


def hook_answer(data, away):
    if not away or not isinstance(data, dict):
        return {}
    event = data.get("hook_event_name", "")
    if event == "PreToolUse":
        return {"hookSpecificOutput": {"hookEventName": event, "permissionDecision": "deny",
                                       "permissionDecisionReason": ASK_REASON}}
    if event != "Stop" or data.get("stop_hook_active"):
        return {}
    last = data.get("last_assistant_message")
    if isinstance(last, str) and QUESTION_MARK not in last:
        return {}
    return {"decision": "block", "reason": STOP_REASON}


def read_stdin():
    stream, box = sys.stdin, []
    if stream is None or stream.isatty():
        return ""

    def pull():
        try:
            box.append(stream.read())
        except (OSError, ValueError):
            pass

    worker = threading.Thread(target=pull, daemon=True)
    worker.start()
    worker.join(STDIN_WAIT)
    return box[0] if box else ""


def run_hook():
    try:
        data = json.loads(read_stdin() or EMPTY)
        print(json.dumps(hook_answer(data, away_file().is_file())))
    except Exception:
        print(EMPTY)


def turn_on(path, note):
    if path.is_file():
        print(f"already away: {path.read_text(encoding=ENCODING).splitlines()[1]}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(start_text(stamp(), note), encoding=ENCODING)
    print(f"away from now, file {path.as_posix()}")


def turn_off(path):
    if not path.is_file():
        print("not away: no file to close")
        return
    print(path.read_text(encoding=ENCODING))
    done = path.parent / "away-done" / f"away-{datetime.datetime.now():%Y-%m-%d-%H%M%S}.md"
    done.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(path), str(done))
    print(f"back: file kept as {done.as_posix()}")


def write_line(path, section, line):
    if not path.is_file():
        print("not away: nothing logged, ask the user as usual")
        return
    text = path.read_text(encoding=ENCODING)
    path.write_text(add_line(text, section, f"{stamp()} | {line}"), encoding=ENCODING)
    print("logged")


def main(argv):
    action, rest = (argv[0], " ".join(argv[1:])) if argv else ("status", "")
    path = away_file()
    if action == "hook":
        return run_hook()
    if action == "on":
        return turn_on(path, rest)
    if action == "off":
        return turn_off(path)
    if action in ("log", "wait") and rest.strip():
        return write_line(path, CHOICES if action == "log" else WAITING, rest)
    if action == "status":
        return print("away" if path.is_file() else "present")
    print("usage: away.py on [note] | off | status | log <line> | wait <line> | hook")
    sys.exit(FAILED)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Exception as error:
        print(f"away-mode: {type(error).__name__}: {error}")
        print(f"by hand: the away file is {away_file().as_posix()}; create, edit or move it yourself")
        sys.exit(1)
