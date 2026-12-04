---
name: watch-subagents
description: Use when the user types /watch, when subagents or /drive workers run in the background and the session would end its turn waiting for them, when a subagent has been silent for a long time, looks stuck, hung, frozen or looping, or never sends its report.
---

# Watching subagents

Waiting on background subagents blind is forbidden: a stuck one never sends its report, and nothing wakes the
session. Every 5 minutes a script checks each running subagent of this session; the session acts on what it
flags.

Script: `python -I "<base>/scripts/watch.py" --wait 300`, `<base>` = this skill's base directory, forward
slashes, double quotes. It sleeps until 5 minutes have passed or no subagent runs, then prints one line per
running subagent and two closing lines. It reads transcripts through the stop-resume-agents skill's scripts,
which must sit beside this folder in `<repo>`, the folder holding `<base>`. `--wait <seconds>` changes the delay, `--stale <minutes>` (10 by default)
the silence that counts as stuck.

## Rules

Hold for whole session, `/drive` lead included.

1. Same message that starts a background subagent starts the watch: Bash, `run_in_background: true`. Turn
   never ends with a subagent of yours running and no watch: a watch started this turn, or its
   `watch already running` line, is the proof. "Its report will wake me", "it is almost done", "only one
   agent" = excuses this rule exists for.
2. Watch ends: read its lines, act per table, then start the next watch while its `next:` line says
   `start the watch again`. `next: none` = no new watch.
3. Only the script checks. Never open transcripts, never ping every agent each round, never `sleep` in the
   foreground to wait.
4. Never stop an agent on its first flag, never stop an `ok` agent however long it runs.

| Line starts with | First time for this agent | Flagged again at next watch |
|---|---|---|
| `ok` | nothing | nothing |
| `STUCK` (silent past `--stale`, pending call shown) | SendMessage, text below | stop and relaunch |
| `LOOP` (same command 3 times in its last 6) | SendMessage, text below | stop and relaunch |

SendMessage text, one block:
`Watch: <detail of its line>. Hung command: stop it, go on. Waiting on the user: nobody answers, take the
recommended option. Same command failing again: change approach or end with your report saying blocked.`

Stop and relaunch: `TaskStop` on it (loaded with ToolSearch `select:TaskStop,SendMessage` when deferred);
`python -I "<repo>/stop-resume-agents/scripts/agent_digest.py" --agent <id> --out "<temp>/claude-skills/watch/<id>.md"`,
read that file only; fresh agent, same type, with its original prompt word for word plus
`Earlier attempt stopped stuck: <detail>. Files it touched: <list>. Check them before redoing; never rerun
<pending call> unchanged.` Delete the digest file after. Under `/drive`, a stopped worker is a failed box
instead: `drive-project/reference/failed-box.md` rule 4, `Earlier attempt:` = the digest's pending call, files
and last words.

## /watch

Command `/watch [minutes]`: start the watch now, `--wait` = minutes x 60 (5 by default), then apply the rules
for the rest of the session. No subagent running: say so in one line in the user's language, start nothing.
