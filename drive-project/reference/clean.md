# Clean box

Read by the `clean` worker: its box action names this file and the plan. `<plan>` = that plan path; `files:` =
its box's files. Reflection level comes from its brief.

## Steps

In order.

1. clean-commits as caller on `files:`, no push: run's work committed before tidying.
2. clean-code on `files:`, step commits allowed in caller mode, no push. Sets `"readers": 2` in
   `<project>/.ia/clean-code/config.json` (other keys kept, old value put back before report). Runs
   `python -I <repo>/clean-code/scripts/measure.py <file> ...` once on files still existing; only findings on
   those files become steps, rest under `Left as is`. Audit step 4 results come from `<plan>.checks.txt` when no
   box changed a file after `final`. Verifier only at reflection *beaucoup* and *max*, row Code review; else
   worker checks each finding itself. Never deletes a whole file run did not create. After last step:
   `measure.py` on same files once, no second verifier, no `score.py`.
3. Database: a file of `files:` holds SQL, a schema, a migration or a database model: section Database below.
   Else skipped, nothing about it in report.
   Network: a file of `files:` makes an outgoing call, starts an HTTP server or is a proxy config (nginx,
   Caddy, Apache): `python -I <repo>/clean-network/scripts/measure.py <file> ...` once, same caller mode as
   Database (no `score.py`, validator per its never-bend rule 2). Else skipped.
4. `python -I <repo>/strip-ai-traces/scripts/scan.py <file> --no-git --fix` per file still existing, one shell
   call; fixes every `by hand` row; passes at `0 to fix by hand`.

Proof: last `measure.py` output of each skill run, `plan ok` line when a plan was written, last suite output,
each scan summary line, `git log --oneline -3`. A skill would send a subagent and worker cannot: Audit steps 1
to 5 alone, run folder under findings, not a failed check.

## Database

Step 3, only when a file of run holds SQL, a schema, a migration or a database model:
`python -I <repo>/clean-database-code/scripts/measure.py <file> ...` and
`python -I <repo>/clean-database-architecture/scripts/measure.py <file> ...`, once each, on files still
existing. Candidates on those files become steps of that skill in caller mode under limits of step 2, which
replace its rule 1 (no `score.py`); its other "Rules that never bend for a database" hold, data deletion goes
under `Left as is`. No candidate: nothing more.
