# /resume-all

In order, from file back to working agents.

1. Load deferred tools as in rule 1. Path in arguments wins. Else `resume_file.py find` (looks in `.ia/` and
   at root of repo and of current folder, then in journals of every account; `REPLACED` files skipped).
   Several files not resumed: newest whose repo is current folder taken, named in reply; AskUserQuestion,
   newest first, only when none or several match equally. Only resumed ones: ask whether to resume newest
   again. None: AskUserQuestion for path. Never guess a file.
2. Read whole file, run `resume_check.py` on it. `State: STOP IN PROGRESS` = stop was cut: run digest with
   `--session <id from the file>` and `--config <Claude account from the file>`, fill gaps.
3. Reality check, one round: branch, HEAD, status and diff stat of each repo against file;
   `resume_file.py hash` on every owned file against recorded prints; ListAgents; free RAM, CPU, disk.
4. Drift = moved HEAD, another branch, or owned file whose print changed (unless change is agent's own
   recorded work). On drift, AskUserQuestion before relaunching agents it touches; others start meanwhile.
   Accepted drift goes into brief as known difference.
5. Depth 1 agents only, one by one (parent's brief lists its children and their reports).
   `Status: done` or `To relaunch: no`: skip, write why. Worker of a /drive run (prompt starting
   `You are a worker of a /drive run` or `Worker of a /drive run`): skip, write why; main session takes its
   /drive run back through drive-project skill (reference/resume.md), which relaunches each such worker
   with its section of this file as `Earlier attempt:`, so it goes on where it stopped. File written by same session
   (origin session equals `$CLAUDE_CODE_SESSION_ID`): SendMessage RESUME-ALL text of `relaunch-brief.md`
   to old id, check as that file says. Else, or if that fails: Agent in background, same subagent_type,
   model and effort as its `Model and effort:` line, description `<old description> (resumed)`, prompt
   filled from `relaunch-brief.md`. Type no longer existing: general-purpose.
6. Independent agents start together, four at most at once, next when a slot frees. `after agent <id>` =
   after that agent finished and its result was checked. Two agents owning same file never run together.
7. Relaunch marked processes only when an agent or own part needs them; close them at end.
8. Right after launches, edit resume.md: `## Resumed on <date>` section above `## Log` (new session id, old
   id to new id or `SendMessage`, skipped agents and why, waiting agents, drift found),
   `State: RESUMED on <date>, session <id>`, a Log line, then `resume_file.py log "<path>" resume`. File
   stays, marked RESUMED.
9. ListAgents must show every agent started now. Retry failed launch once, then write it in resume.md, tell
   user.
10. Delete scratch folder, take back own part from `## Main session`, answer in three or four lines in
    user's language.
11. Every agent done and every `## Future work` check passing: commit and push through clean-commits
    (`/commit` caller: commit then `push.py`), github-access rules holding; resume.md and `.ia/` never
    committed. Push refused or check failing: no push, tell user. Log line `pushed <hash>`.
