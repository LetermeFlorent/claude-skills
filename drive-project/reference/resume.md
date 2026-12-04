# Resuming a plan

Procedure step 1 of `SKILL.md`, plan resumed.

Plan in `<project>/.ia/drive/` with unticked boxes resumed when `/drive` came with no goal or same goal, or user
typed `reprend`, `resume` or `continue` after a `/drive` (several: newest): first line back to `lead: running`,
sync worker below, then step 5 from first unticked box. First line already `lead: running`: maybe another
session's live run; one start question, new plan (recommended) or resume.

Run stopped by /stop-all: `python -I "<repo>/stop-resume-agents/scripts/resume_file.py" find` from project
lists a resume.md whose `State:` reads `STOPPED` or `STOP IN PROGRESS` and holds sections of this run's workers
(prompt starting `Worker of a /drive run on <project>` with this plan's run tag). Then this resume runs through
stop-resume-agents skill: load it with `Skill` tool, follow its /resume-all part on that file, with one change
at its step 5: each worker of this run is not skipped but relaunched by lead as its chain's worker,
`worker-brief.md` block, `Earlier attempt:` = that worker's section of resume.md word for word (report or
rebuilt from its log, files touched, remaining steps), so it goes on where it stopped and redoes nothing on
disk. Sent after sync worker below. Box whose check that section pastes passing: ticked before sending.
Then step 5 for every other ready chain. Such a resume.md found: plan's `lead: running` is that stopped run,
no start question about it.

Sync worker, row Run upkeep, before any other chain (GitHub may hold commits made elsewhere since plan stopped).
Through github-access, in `<repo>` then in `<project>`, each with a remote: `git fetch`, then
`git pull --rebase --autostash` on its branch. Conflict in rebase: `git rebase --abort`; in stash pop: stash left
as is. In `<repo>` run goes on with local skills. In `<project>` never a blocked end: conflict = fix box for a
worker (newest upstream work kept, only missing local work re-applied, stash dropped once applied), run goes on;
ends only on what needs user (password, money, deleting their files). Proof per
folder: `git log --oneline -1`, `git status -sb` without `behind`. Pull changed `drive-project/`: lead reads
`SKILL.md` again before step 5.
