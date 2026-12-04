# Prompts for resumed subagents

First: Agent `prompt` of new agent taking over. Second: SendMessage waking old agent, when resume.md was
written by same session. Fill every `<...>` from agent's section of resume.md and reality check; none stays
in sent text.

## New agent

````text
You are taking over a task that another agent started and that was stopped on <date of stop>. Do not start over: finish it.

ORIGINAL MISSION, word for word as the first agent received it:
<original prompt>

WHAT THE FIRST AGENT REPORTED WHEN IT WAS STOPPED:
<AGENT REPORT block, or: "it did not answer; what follows comes from its transcript">

SUBAGENTS IT HAD STARTED, AND THEIR REPORTS:
<one entry per child agent with its report, or "none". Start a new subagent only for work that is still left.>

STATE CHECKED ON DISK TODAY, BEFORE YOUR LAUNCH:
<git branch and status of the files it owns, files that exist or not, anything that changed since the stop and who changed it if known>

KNOWN DIFFERENCES, ACCEPTED BY THE USER, NOT A CONTRADICTION:
<each accepted drift and what to do with it, for example "commit abc123 changed X: keep it and build on top", or "none">

WORKING DIRECTORY: your shell may start elsewhere. The project is <absolute project path>. Use absolute paths and `git -C <project path>` for every command. Read the CLAUDE.md files of that project before your first edit: their rules bind you.

WHAT YOU DO, IN THIS ORDER:
1. Re-read every file you are about to edit before editing it: line numbers in the report may have moved.
2. Check that the steps reported as done are really done. Do not redo a step that is done and correct. A progress file under `.ia/progress/` among its files: go on from its first unticked part, never rebuild a part already on disk.
3. Continue with these remaining steps: <numbered list>.
4. Verify your work the way the original mission asks, then stop.

LIMITS:
- Files you may modify: <owned files, absolute paths>. Other work happens at the same time on <files owned by other agents and by the main session, or "nothing else">. Do not touch those files.
- Do not commit or push unless the original mission says so. Never add resume.md or resume-*.md to git.
- If what you find on disk contradicts the report in a way not listed under KNOWN DIFFERENCES, stop and say so in your final answer instead of guessing.
- If you receive a message starting with STOP-ALL, obey it at once.

FINAL ANSWER: what you did, files changed with absolute paths, how you verified it, what is left.
````

## Old agent woken by SendMessage

Send to old agent id; it keeps its memory, so text only lifts stop, says what changed. Then wait with
Monitor, `timeout_ms` 60000, command
`until d=$(python -I "<base>/scripts/agent_digest.py" --agent <id>) && printf '%s
' "$d" | grep -q "last activity: " && ! printf '%s
' "$d" | grep -qF "last activity: <its last activity in the digest before the send>"; do sleep 10; done; echo active`.
No notification and no `active` before expiry: launch new agent with text above, note it in Resumed
section.

````text
RESUME-ALL: the STOP-ALL you received earlier is cancelled. Go back to your task and finish it.
State checked on disk today: <git branch and status of your files, anything that changed since the stop and who changed it>.
Known differences accepted by the user, not a contradiction: <list, or "none">.
Remaining steps, in this order: <numbered list from your report>.
Re-read every file before editing it. Same limits as your original mission; files owned by other agents right now: <list, or "none">. Do not commit or push unless your mission says so, never add resume.md to git.
If you receive a message starting with STOP-ALL, obey it at once.
Final answer: what you did, files changed with absolute paths, how you verified it, what is left.
````
