# /stop-all

In this order, none skipped.

1. Stop own work now, even one step from done (rule 9). Finish only half-written file; irreversible
   operation already running (migration, deploy, push) reaches its safe point first.
2. Inventory, one parallel round: ListAgents; `echo "$CLAUDE_CODE_SESSION_ID"`; `agent_digest.py --list`;
   `resume_file.py find`; background task ids you started; CronList; any /loop, workflow, server or Chrome
   port you opened; `git status`, `git diff --stat`, `git log -1` in each repo touched. Empty session id
   makes digest refuse: rerun with `--latest`, check ids match your agents. `NO_AGENT` is not an id. Agent
   list = ListAgents plus digest (ListAgents forgets finished agents within minutes).
   Then close mode: argument `force` or `wait` decides. Else, ListAgents shows running subagent -> one
   AskUserQuestion: `Wait for their reports (Recommended)` (steps 6, 7, then 8) or `Force close now` (no
   report asked, wait delay ignored: skip steps 6, 7, go to 8). No running subagent: wait mode, no question.
3. Earlier stop of same session (newest `find` result with your session id, `State: STOPPED`): nothing runs
   in ListAgents and no work since -> answer "deja arrete" with its path, end. Else carry on; agents with
   no activity since keep old section (copy it in step 5, no message in step 6).
4. `agent_digest.py --out "<scratch>/digest.md"`, read it.
5. Folder: `.ia/` at repo root (`git rev-parse --show-toplevel`), else `.ia/` in project folder, else
   `~/Desktop`. Never home folder, Temp, drive root, or project root next to code. Create `.ia/` if missing,
   keep out of git through exclude file, not `.gitignore`:

   ```bash
   git -C "<root>" check-ignore -q .ia/resume.md; [ $? -eq 1 ] && echo ".ia/" >> "$(git -C "<root>" rev-parse --path-format=absolute --git-common-dir)/info/exclude"
   ```

   Older stop's file at project root stays; /resume-all still finds it. `resume.md` without marker: write
   `resume-stop-all.md` instead. Marked file already there: rename it `resume-<mtime YYYY-MM-DD-HHMM>.md`;
   same session -> its state `State: REPLACED by <new path>`; other session not resumed -> keep its state,
   list it in new file's `## Open questions`. Write new file from `resume-template.md` with
   `State: STOP IN PROGRESS`, own section, repos, one section per depth 1 agent of digest (depth 2 reports
   sit inside parent's section), each `Answer at stop: pending <id>` (finished agent whose last words are
   AGENT REPORT: paste it, `Answer at stop: no, finished before the stop`). Then
   `resume_file.py log "<path>" stop`.
6. Send `report-request.md` unchanged, one SendMessage per agent, all in one turn, to every depth 1 agent,
   running or finished, except finished one whose last words already are AGENT REPORT. Message depth 2
   agent yourself only when its parent is finished. Failed send = silent.
7. Wait with Monitor, `timeout_ms` 300000, or N x 60000 when /stop-all got bare number N (1800000 at most),
   command
   `until ! grep -qE "^Answer at stop: pending [^[:space:]]+[[:space:]]*$" "<path>"; do sleep 5; done; echo all answered`.
   Paste each AGENT REPORT into its section as its notification lands, set `Answer at stop: yes, at HH:MM`.
   Wait ends on `all answered` or monitor expiry. Never foreground `sleep` (Bash blocks it);
   `ScheduleWakeup` only works inside /loop.
8. ListAgents again. Each agent still running: TaskStop it. Each agent still `pending`, running or finished:
   copy `Pending at end` block of its `--agent <id>` digest into its section, set `Answer at stop: no,
   rebuilt from its log`, fill section from digest.
9. Processes outliving their agent: every `[background]` command in digest, every server or watcher in a
   report. Find each by command line (`Get-CimInstance Win32_Process`); note matches with PID and command
   line, list others as not found. Non-matching process is not yours.
10. Write every remaining item in resume.md in one edit, then stop them: background tasks and workflows
    with TaskStop, dynamic /loop with `ScheduleWakeup({stop: true})`, crons this session created with
    CronDelete, servers by PID after reading their command line, Chrome ports with
    `python -I "<base>/../browser-bidi/scripts/bidi.py" close --port <P>` then browser-bidi's Procedure step 5
    check, step 9 processes with `taskkill /PID <pid> /T /F` through PowerShell.
11. Complete each main session findings entry comparing report, digest and git; never trust report alone.
    Digest sees Write and Edit only: shell-made changes show in `git status` and mtimes after agent's first
    activity. State gaps plainly, flag untrustworthy results (tests run while another agent edited). Fill
    `To relaunch`, `Relaunch order`, owned files with `resume_file.py hash <files>`, questions, plan.
    Report Status maps to `Status:` as done, partial, not started, else unknown. `Model and effort:` and
    every agent row of `## Work done` come from digest's `model:` line, never from memory; main session rows
    take model and effort this session runs on. `## Future work` lists every step still needed, every
    template field filled: step reading only "finish the feature" or "see report" is not done. Last step
    always: commit and push through clean-commits once every check passes. Set `State: STOPPED`.
12. `resume_check.py "<path>" --agent <id>` for every depth 1 id until it prints OK; ListAgents must show no
    running subagent. After three failed attempts write what is wrong under `## Open questions`, tell user.
    Delete scratch folder.
13. Answer in three or four lines in user's language: what was stopped, close mode, path, who did not
    answer. Then wait: nothing restarts before user speaks.
