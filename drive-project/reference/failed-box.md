# Failed box

Lead rules 4 and 5 of `SKILL.md`.

4. Failed box, or nothing pasted: one SendMessage to same worker with failing lines (`Fix b7. Check failed.
   Paste command + output.`). Fails again: fresh worker one step up (claude-model-effort rule 6) on chain's
   unticked boxes, `Earlier attempt:` = failed WORKER REPORT. Failing at row's ceiling, or blocked on what no
   worker can fix (push refused, missing credential, refusal needing user): run ends per Speaking rule 5,
   after closing worker cleans up without commit or push.
5. Not failed (resent at same setting, no step up): failure only on file of chain running beside
   (`neighbour:`), heavy lock refusal, `check: resource-guard timeout` (resent once nothing runs beside it;
   third in a row ends run like blocked box). Commit refused by `checks.py` or a hook: lead adds fix box first,
   then resends.
