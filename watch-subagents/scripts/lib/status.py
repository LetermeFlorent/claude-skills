import datetime

WAITING_TOOLS = ("Agent ", "Task ")
LOOP_WINDOW = 6
LOOP_COUNT = 3
SECONDS_PER_MINUTE = 60


def parse_stamp(text):
    try:
        moment = datetime.datetime.fromisoformat(text.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None
    return moment if moment.tzinfo else moment.replace(tzinfo=datetime.timezone.utc)


def minutes_since(text, now):
    moment = parse_stamp(text)
    return int((now - moment).total_seconds() // SECONDS_PER_MINUTE) if moment else None


def repeated_command(commands):
    recent = [line.split(" ", 1)[1] if " " in line else line for line in commands[-LOOP_WINDOW:]]
    for command in recent:
        if command and recent.count(command) >= LOOP_COUNT:
            return command, recent.count(command)
    return None


def pending_call(open_calls):
    calls = list(open_calls.values())
    return calls[-1].split(" ", 1)[1] if calls and " " in calls[-1] else (calls[-1] if calls else "")


def classify(data, now, stale):
    idle = minutes_since(data.get("last", ""), now)
    pending = pending_call(data.get("open", {}))
    loop = repeated_command(data.get("commands", []))
    if loop:
        return "LOOP", f"same command x{loop[1]}: {loop[0][:160]}"
    if pending.startswith(WAITING_TOOLS):
        return "ok", f"waits on its own subagent: {pending[:160]}"
    if idle is None:
        return "ok", "no activity yet"
    if idle >= stale:
        return "STUCK", f"idle {idle} min, pending: {pending[:160] or 'none'}"
    return "ok", f"active {idle} min ago"


def line(agent_id, description, verdict):
    state, detail = verdict
    return f"{state} {agent_id} | {description or 'no description'} | {detail}"
