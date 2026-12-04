# clean-database-architecture

A skill and a command for Claude Code. To install it, see `INSTALL.md` at the root of the repository. It needs the clean-code skill from the same repository, because it borrows its scripts.

## Usage

`/clean-db-arch` followed by the folder that holds the schema, the migrations or the models. With no argument, Claude takes the scope from the conversation and the project, and asks only when nothing tells. The skill also starts when you ask to review a database schema, or when a table has no key, money is stored as a float or two migrations share a number.

Where clean-architecture looks at the folder tree, this one looks at the database itself. Scripts read every `CREATE TABLE`, `CREATE INDEX` and `ALTER TABLE`, in `.sql` files and in SQL written inside code, and find what can be counted: tables with no primary key, `_id` columns that are not foreign keys, foreign keys with no index, money in floats, dates and booleans in text, mixed naming, migrations spread over several folders or sharing a number, test rows inserted by a migration, a migration changed after it was added, a table written in two places, a table no code uses, and SQL written in a handler or a page instead of the data layer. Claude reads the rest: missing constraints and badly split tables. A fresh agent confirms or rejects each finding, and a script turns the confirmed ones into a note out of 20.

Below 20, Claude writes a plan and applies it. A migration already applied is never edited: every fix goes into a new migration, tried on a throwaway database built from all migrations, never on a real one. Nothing that deletes data (a dropped table or column, removed seed rows) happens without your yes. Each step is tested and committed on its own by `clean-commits`, never pushed.

## Files

Each run goes into `.ia/clean-database-architecture/` at the project root (excluded from git). `SKILL.md` holds the rules and steps, `verify-brief.md` the prompt of the checking agent, `scripts/checks/schema/` the measurements, and `tests/` their tests.

## What was tested

The same small Python and SQLite shop, with planted schema defects (a table with no primary key, `_id` columns without foreign keys, money in `REAL`, a `Product` table among snake_case ones, two migrations numbered 002, test rows inserted by a migration, a second schema file that drifted, an unused table, SQL in `web.py`), and a README saying migrations up to 003 are applied. Without the skill, the agent gave a made-up 13/20, missed the keys, the indexes, the money type and the unused table, and only moved one file. With it, the script gave 5.5/20, a fresh agent confirmed the findings, and the fixes went into a new migration with keys, indexes, constraints and integer cents, checked by row counts on an in-memory database; applied migrations were left alone and nothing was dropped without a yes. That run still estimated its final note by hand and also fixed query code, so both were forbidden. A second run then got 9/20, then 16/20 from the script after a second checking agent, and left query defects to clean-database-code.

The scripts were also run on a real Rust server with SQLite, which cut false hits from test code and from SQL built with placeholders. Not tested yet: an ORM project, PostgreSQL or MySQL, and a run inside `/drive`.
