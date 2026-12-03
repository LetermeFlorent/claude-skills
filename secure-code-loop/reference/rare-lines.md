# Rare lines of scan.py and finish.py

Steps and rules = those of SKILL.md.

## scan.py

| Line | Do |
|---|---|
| `stop: limit of 5 iterations` | step 11, report what remains |
| `stop: stalled, ...` | no drop in blocking over two iterations: step 11, remaining rows to user as design decisions |
| `stop: no scanner ran` | step 2 by hand, then step 11; ask user before installing a scanner |
| `continue: ..., tests worse than iteration 1` | regression first: redo fix, never old test |
| `continue: ..., old tests touched` | rule 1 broken: undo change to old tests, rescan |
| `revoke:` | secret in git history: rule 7, never blocks |
| `bad line: <ledger>: ...` | that ledger line not applied: fix it |
| `bloat: over 30%, ...` | share one helper instead of copies, drop extra checks |
| `changed test:`, `missing test:` | rule 1 broken: undo now |

## finish.py

| Line | Do |
|---|---|
| `restored: <file>` | old test or file put back from git: rerun old tests |
| `changed test:`, `missing test:`, `gone:` | could not be put back (uncommitted at start, no git): tell user |
| `left: <file>` | temporary file missing from manifest: add it, rerun `finish.py` |
| `tool: <name> <place> skipped: ...` or `failed: ...` | that place unchecked at last scan: report as not covered |

`--close` refuses while `changed test:`, `missing test:` or `left:` lines remain, or tests worse than iteration 1.
