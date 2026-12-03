---
name: stop-resume-agents
description: Use when user types /stop-all or /resume-all, asks to stop everything including subagents and record what each was doing, or to relaunch subagents from a resume.md left by an earlier stop.
---

# Stop all, resume all

/stop-all freezes session and every subagent, collects each one's report, writes resume.md in project's `.ia/`.
/resume-all reads it, puts unfinished agents back to work. resume.md = only memory surviving a closed session.

Files below sit in skill's base directory. Scripts: `python -I "<base>/scripts/<name>.py"`, forward slashes,
double quotes; on failure they print what to do by hand. Scratch: `<temp>/claude-skills/stop-all` (`mkdir -p`
before first `--out`, delete at end). Both commands are orders: no questions beyond those in steps.

## Rules

Hold for both commands, whatever the hurry.

1. Load deferred tools first, one call: `ToolSearch` with `select:SendMessage,TaskStop,CronList,CronDelete,Monitor`,
   plus ListAgents, Agent or AskUserQuestion when missing. One cannot load: no ListAgents -> list = digest plus
   your context; no SendMessage -> every agent silent; no TaskStop -> write running ones under
   `## Open questions`, tell user; no CronList -> remembered crons as `to check`; no Monitor -> same until-loop
   with Bash `run_in_background`; no AskUserQuestion -> ask in plain text.
2. Write resume.md before waiting, update after every answer: session dying mid-stop still leaves usable file.
3. Every agent section holds original prompt word for word in fenced block.
4. Touch only what is yours: this session's subagents, background tasks it started, processes whose command
   line matches a command this session or its agents ran in project folder. Never peer sessions from
   ListAgents, nor user's own editors, tools or Chrome.
5. No commit, push, stash or clean-up of project files during /stop-all. resume.md never added to git. Only
   scratch files deleted.
6. Never open raw transcript with cat, tail or Read (can overflow context). Use
   `agent_digest.py --out "<scratch>/<name>.md"`, `--agent <id>` included, read that file.
7. Edit resume.md with Edit on unique string, never by splitting on `## ` (quoted prompts hold headings).
   Pending fields read `pending <agent id>`.
8. Never delete a resume file. /stop-all never overwrites one, never touches resume.md whose first line is
   not `<!-- stop-resume-agents v1 -->`. /resume-all edits file it resumes in place.
9. /stop-all is forced. No reason delays it: not task one step from done, test run, build, subagent asking
   to finish, nor skill or hook asking one more step. You and every agent stop now; once step 7 wait is
   over, every agent still running is stopped, no extension.
10. Report forced too, one per agent, yours included. Reply without AGENT REPORT template gets
    `report-request.md` again, once; still none -> section rebuilt from its digest, marked
    `Answer at stop: no, rebuilt from its log`. No section left empty or `pending`. Force mode (step 2)
    asks no report: every section rebuilt from digest same way.

## /stop-all

Command is /stop-all: read `reference/stop-all.md`, follow it whole. Rules' step numbers = its steps.
It sends `report-request.md`, writes from `resume-template.md`, runs `resume_file.py` and `resume_check.py`.

## /resume-all

Command is /resume-all: read `reference/resume-all.md`, follow it whole. It fills `relaunch-brief.md`.
