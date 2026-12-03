# Phase check red

Phase-end typecheck or full suite red: revert phase's step commits newest first with `git revert --no-edit`
until green; report output of last one reverted. Bring back newer ones by reverting their revert commits, suite
again; one turning it red goes back out, reported as culprit.
