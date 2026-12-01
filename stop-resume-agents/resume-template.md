# Shape of resume.md

resume.md written in English. Keep first line, `State:` line and every `## Agent <id>` heading exactly as
below: /resume-all and `scripts/resume_check.py` look for them; checker refuses any placeholder of this
template left in file. Field with nothing to say gets `none`. Verbatim blocks use four backticks (reports
often hold three). While answers awaited, field reads `pending <agent id>`, never bare `pending`, so Edit
can target one section.

`````markdown
<!-- stop-resume-agents v1 -->
# Stop-all resume

State: STOP IN PROGRESS
Stop requested on <YYYY-MM-DD HH:MM> (local time), origin session <session id>.
Claude account: <value of CLAUDE_CONFIG_DIR, or ~/.claude if empty>.
Working folder: <absolute path>. Nothing was committed or pushed by the stop.

## Starting request

````text
<the user's request, word for word>
````

## Main session

What I was doing at the stop: <exact step, file and line, last command and its useful output>
Done and verified: <list>
Still to do, in order: <numbered list>
Decisions made and approaches rejected: <list>
Internal task list: <items done and not done>

## Repository state

One block per repository touched, raw output:

````text
<path>  branch <name>  HEAD <short sha> <commit subject>
<git status --short>
<git diff --stat>
<git stash list>
````

## Agent <id> : <description>

Type: <agentType>. Depth: <1 or 2, parent if 2>.
Model and effort: <model> <effort, from the digest's model line>
Started at <time>, last activity at <time>.
Answer at stop: <yes, at HH:MM | no, rebuilt from its log | no, finished before the stop>
Status: <done | partial | not started | unknown>
To relaunch: <yes | no, because ...>
Relaunch order: <1, 2, ... ; after agent <id> if it depends on it ; in parallel otherwise>
Files it owns: <one line per file, fingerprint from resume_file.py hash then absolute path>

### Starting brief

````text
<the original prompt, word for word, taken from the digest>
````

### Its report

````text
<the AGENT REPORT block, word for word, or "no answer">
````

### Main session findings

<what the digest and git show: files written, last commands, subagents started;
any gap between its report and the disk, written plainly>

## Work done

One line per piece of work, main session and every agent, depth 2 included, in the order it happened:

| What was done | Who (agent id or main session) | Model and effort | Proof it works |
|---|---|---|---|
| <what was done, files touched> | <agent id or main session> | <model> <effort> | <command and result, or not checked> |

## Future work

Every step still needed to reach the starting request, in order, each detailed enough for an agent that
never saw this session: what to change and why, exact files and lines, commands to run, the check that
proves it done, what it depends on, the risk if skipped, and the agent type, model and effort it needs.

1. <step>: <files and lines>; <commands>; check <command, expected result>; needs <steps or none>; risk
   <what breaks if skipped>; run by <agent type>, <model> <effort>
2. Commit and push: clean-commits on the files above once every check passes, then `push.py`; resume.md
   and `.ia/` stay out; check `git status -sb` shows no `ahead`; run by main session

## Processes, background tasks and tools stopped

One item per line: what, exact command, folder, PID or port or id, how it was stopped,
how to relaunch it, whether it must be relaunched. Includes background Bash commands, servers,
/loop loops, scheduled tasks, workflows, Chrome ports. Nothing was running: `none`.

## Open questions

<questions asked or to ask the user, or none>

## Resume plan

1. <agent id or main session>: <action> (<depends on ...>)
2. ...

## Log

- <YYYY-MM-DD HH:MM> stopped by /stop-all, session <id>, <n> agents, <n> without an answer
`````

Digest prints `PROMPT NOT FOUND` and neither your context nor parent's digest holds prompt: keep that
text in block, add `Brief lost: <why>` under it.

States: `STOP IN PROGRESS`, then `STOPPED` when complete. Each /resume-all adds `## Resumed on <date>`
section above `## Log`, a Log line, sets `State: RESUMED on <YYYY-MM-DD HH:MM>, session <id>`. File taken
over by newer /stop-all of same session reads `State: REPLACED by <path of the new file>`; /resume-all
and `resume_file.py find` skip it.
