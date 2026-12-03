# Resuming a plan

Procedure step 1 of `SKILL.md`, plan resumed.

Plan in `<project>/.ia/drive/` with unticked boxes resumed when `/drive` came with no goal or same goal, or user
typed `reprend`, `resume` or `continue` after a `/drive` (several: newest): first line back to `lead: running`,
sync worker below, then step 5 from first unticked box. First line already `lead: running`: maybe another
session's live run; one start question, new plan (recommended) or resume.

Sync worker, row Run upkeep, before any other chain (GitHub may hold commits made elsewhere since plan stopped).
Through github-access, in `<repo>` then in `<project>`, each with a remote: `git fetch`, then
`git pull --rebase --autostash` on its branch. Conflict in rebase: `git rebase --abort`; in stash pop: stash left
as is. In `<repo>` run goes on with local skills, in `<project>` it ends per lead rule 4 (blocked). Proof per
folder: `git log --oneline -1`, `git status -sb` without `behind`. Pull changed `drive-project/`: lead reads
`SKILL.md` again before step 5.
