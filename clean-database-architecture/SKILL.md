---
name: clean-database-architecture
description: Use when the user types /clean-db-arch, asks to audit or reorganise a database schema, its tables, keys, indexes or migrations, or when a table has no primary key, a foreign key is missing, money is stored as a float, two migrations share a number or the schema is written in two places.
---

# Clean database architecture

Audit scope's database structure: tables, keys, indexes, column types, migrations and where SQL lives. Note
/20 from script on verified findings, then plan, then apply. Same machine as the clean-code skill: its
"Rules that never bend", Apply and Report hold here. Needs clean-code installed next to this folder.

`<skill>` = this folder. Scripts from project root: `python -I "<skill>/scripts/<tool>.py"`. Run goes to
`.ia/clean-database-architecture/<run>/`, thresholds in `.ia/clean-database-architecture/config.json`.

## Rules that never bend for a database

Hold whatever the user, a caller or the size of the scope says.

1. Scripts, verifier and `score.py` run on every audit. "Small scope", "I read it all", "only a few
   files" are the excuses this rule exists for: a note `score.py` did not print is no note.
2. Applied migration never edited, renamed, reordered or deleted. Applied = committed in git, or named as
   applied by README, docs or the migration tool's table. In doubt: applied. Its fix is a new migration.
3. Schema change = new migration in the project's own folder and format, never a hand edit of a live
   database. It runs on a throwaway database only: in-memory, temp file or test container, built from
   every migration in order. Never a database URL from environment or config: it may be production.
4. Data never lost without the user's yes: dropping a table or a column holding rows, deleting seeded rows,
   narrowing a type. Asked with scope (step 1) as one `AskUserQuestion` listing each; caller that forbids
   questions: `Left as is`, reason `deletes data`.
5. Fix losing no data is applied, not asked: add key, foreign key, index, `NOT NULL` or `UNIQUE` where
   current rows already obey it, safer type through a copied column, rename with every query updated in
   the same step.

## Rules

Defaults in brackets.

0. Bad design outside grid, 0.5 to 3 points.
1. Every table has a primary key. Script.
2. Column pointing at another table's row (`<name>_id`) is a declared foreign key. Script.
3. Every foreign key column has an index (SQLite and PostgreSQL never add one). Script.
4. Column type fits its value: money in integer cents or `DECIMAL`, never float; dates in a date type or
   one documented format; booleans never text. Script.
5. Constraints carry the rules: `NOT NULL`, `UNIQUE`, `CHECK`, `ON DELETE` where the code relies on them.
   Reading.
6. One naming style for tables and columns, `snake_case` unless project has another. Script.
7. Migrations in one folder, numbers unique and ordered, no test or seed rows inside. Script.
8. One source of truth: schema written in one place (second schema file generated from migrations or
   gone), migration never changed after it was added. Script.
9. No unused table or column. Script for tables.
10. Normalised: no repeated column groups (`phone1`, `phone2`), no list in one text column, no copied data
    without a reason the code shows. Reading.
11. SQL lives in the data layer: no query in handler, route, view, component or CLI files. Script.

Defects inside a query (injection, query in a loop, transaction, connection) belong to the
clean-database-code skill: listed in the Report, never a finding or a step here. A query moved by rule 11
moves as it is.

Schema only in ORM models (Prisma, Django, SQLAlchemy, TypeORM, Entity Framework): rules 1 to 6 by
reading those files, each one with findings or `findings.py checked`.

| Rule | Deduction |
|---|---|
| 0 | its points |
| 7, 8 | 1 per finding, 3 at most |
| 1, 2, 3, 4, 5, 9, 10, 11 | 0.5 per finding, 2 at most |
| 6 | 0.25 per finding, 1 at most |

Cap: `secret` (password in a tracked schema or seed file) holds note at 5.

## Audit

Each step ends before next.

1. Scope, and every data deletion rule 4 names: `/clean-db-arch` argument, else `AskUserQuestion`,
   narrowest folder first.
2. Measure: `measure.py <scope>`.
3. Suite: run project tests once, low priority, two workers at most. Result = plan `Suite:` line. Also
   every migration from empty on a throwaway database: its command goes on plan `Check:` lines.
4. Read: migrations, schema files and models, then files the candidates name. Rules 5, 10, 0, and 1 to 6
   for ORM models: `findings.py add --rule <n> --file <path> --line <n> --what "<defect>" --proof "<line>"`.
   Rules 5 and 10 each need a finding or `findings.py checked --rule <n> --why "<what was read>"`, else
   `score.py` refuses.
5. Verify: one fresh Agent call, never a fork, prompt `verify-brief.md`.
6. Score: `score.py`. At 20: stop, no plan.
7. Plan: `<run>/plan.md` shaped like clean-code `plan-template.md`, first line
   `<!-- clean-database-architecture plan v1 -->`, phases below. Finding rule 2 forbids fixing goes
   under `Left as is`, reason `applied migration`. `plan_check.py` until `plan ok`.
8. Print note alone as heading, `# 14/20`, then apply whole plan without asking.

## Apply

clean-code Apply section, this phase table:

| Phase | Rules |
|---|---|
| 1 | 0, 7, 8, secret: files around migrations, migrations not yet applied |
| 2 | 1 to 6, 10: one new migration per step |
| 3 | 9: drop, only with the user's yes |
| 4 | 11: move queries into the data layer |

- Step check = every migration from empty on a throwaway database, then the project tests. Commit only
  after it passed: a commit made before its check counts as red.
- New migration on SQLite that changes a column or key: copy table, copy rows, drop, rename, in one
  transaction; row count before and after pasted in the step's check.
- Commit through the clean-commits skill with the step's `Files:` only.
- Move = `git mv`, then every import and path fixed in same step; `rg` old name: no hit left.

## Report

clean-code Report, after a new measure, a second fresh verifier and `score.py` on same scope. Note after
= the one `score.py` prints. "Second verifier is heavy", "the figure does not change the work" are
excuses: a hand-estimated note after is no note.

## Files

New check = module in `scripts/checks/schema/` with `check(files, root, config)` returning
`(findings, stats)`. Tests: `python -I -B -m unittest discover -s tests -p "test_*.py"` from this folder.
