---
name: clean-database-code
description: Use when the user types /clean-db-code, asks to audit or tidy the code that talks to a database (queries, connections, transactions, repositories), or when a query is built by pasting values into SQL, runs inside a loop, uses SELECT *, has no LIMIT, swallows a database error or a connection is never closed.
---

# Clean database code

Audit scope's database access code: query text, loops, transactions, connections, error handling,
settings, tests. Note /20 from script on verified findings, then plan, then apply. Same machine as the
clean-code skill: its "Rules that never bend", Writing code, Apply and Report hold here. Needs clean-code
installed next to this folder. Schema, keys, indexes and migrations: clean-database-architecture skill.

`<skill>` = this folder. Scripts from project root: `python -I "<skill>/scripts/<tool>.py"`. Run goes to
`.ia/clean-database-code/<run>/`, thresholds in `.ia/clean-database-code/config.json`.

## Rules that never bend for a database

Hold whatever the user, a caller or the size of the scope says.

1. Scripts, verifier and `score.py` run on every audit. "Small scope", "I read it all", "only a few
   files" are the excuses this rule exists for: a note `score.py` did not print is no note.
2. Tests and checks run on a throwaway database only: in-memory, temp file or test container, built from
   the project's migrations. Never a database URL from environment or config: it may be production.
3. Commit only after the step's check passed. A commit made before its check counts as red.
4. Behaviour kept: same rows returned, same order, same errors raised to the caller. A fix that changes
   them (an added `LIMIT`, an error now raised) gets a test proving the new behaviour in the same step.

## Rules

"Script" = module under `scripts/checks/queries/`; the rest by reading.

0. Bad practice outside grid, 0.5 to 3 points.
1. Values reach a query through placeholders only, never pasted into its text (f-string, `%`, `+`,
   `format`, template literal). Table or column names from code constants: checked against a fixed list.
   Script, cap `injection`.
2. No query run once per item of a loop: one query with `IN`, a `JOIN` or a batch. Script.
3. Writes that belong together run in one transaction with one commit. Script, confirmed by reading.
4. Connection closed or taken from a pool: `with`, `try`/`finally`, `using`, `defer`. Script.
5. No `SELECT *`: read the columns the code uses. Script.
6. Every query that lists rows is bounded: `LIMIT`, paging, or a `WHERE` on a key. Script.
7. Database errors never swallowed: no empty `except`/`catch`, no `let _ =` or `.ok()` on a write. Script.
8. Connection settings from environment or config, password never in code (cap `secret`). Script.
9. Each data-access function tested against a real throwaway database, not a mock. Reading.
10. Query fits its job: work done in SQL rather than in code after fetching every row (sum, filter, sort,
    count), right column read, no query whose result is unused. Reading.

| Rule | Deduction |
|---|---|
| 0 | its points |
| 1, 3 | 1 per finding, 3 at most |
| 2, 4, 6, 7, 8, 9, 10 | 0.5 per finding, 2 at most |
| 5 | 0.25 per finding, 1 at most |

Caps hold note down, lowest wins: `injection` 5 (value from outside a constant reaches query text),
`secret` 5.

## Audit

Each step ends before next.

1. Scope: `/clean-db-code` argument, else `AskUserQuestion`, narrowest folder first.
2. Measure: `measure.py <scope>`.
3. Suite: run project tests once, low priority, two workers at most. Result = plan `Suite:` line.
4. Read: every file holding a query, then files the candidates name. Rules 9, 10, 0, and what the script
   misses (multi-line queries, ORM calls in loops, lazy loading):
   `findings.py add --rule <n> --file <path> --line <n> --what "<defect>" --proof "<line>"`. Rules 9 and
   10 each need a finding or `findings.py checked --rule <n> --why "<what was read>"`, else `score.py`
   refuses.
5. Verify: one fresh Agent call, never a fork, prompt `verify-brief.md`.
6. Score: `score.py`. At 20: stop, no plan.
7. Plan: `<run>/plan.md` shaped like clean-code `plan-template.md`, first line
   `<!-- clean-database-code plan v1 -->`, phases below. `plan_check.py` until `plan ok`.
8. Print note alone as heading, `# 14/20`, then apply whole plan without asking.

## Apply

clean-code Apply section, this phase table:

| Phase | Rules |
|---|---|
| 1 | 9: tests on a throwaway database first, so later steps are checked |
| 2 | 1, 7, 8, secret: injection, lost errors, settings |
| 3 | 0, 2 to 6, 10: query shape |

- Injection fix leaves one test passing a hostile value (`' OR 1=1 --`) that the query treats as text.
- Loop fix and transaction fix each leave one test: same result as before, and for a transaction, a
  failure halfway leaves no row written.
- Commit through the clean-commits skill with the step's `Files:` only.

## Report

clean-code Report, after a new measure, a second fresh verifier and `score.py` on same scope. Note after
= the one `score.py` prints. "Second verifier is heavy", "the figure does not change the work" are
excuses: a hand-estimated note after is no note.

## Files

New check = module in `scripts/checks/queries/` with `check(files, root, config)` returning
`(findings, stats)`; no name already used in clean-code `scripts/checks/`. Tests:
`python -I -B -m unittest discover -s tests -p "test_*.py"` from this folder.
