# clean-database-code

A skill and a command for Claude Code. To install it, see `INSTALL.md` at the root of the repository. It needs the clean-code skill from the same repository, because it borrows its scripts.

## Usage

`/clean-db-code` followed by the folder or files that hold the queries. With no argument, Claude takes the scope from the conversation and the project, and asks only when nothing tells. The skill also starts when you ask to review the code that talks to a database, or when a query is built by pasting values into it.

Where clean-code looks at code in general, this one looks at the code that talks to the database. Scripts find what can be counted: values pasted into a query instead of placeholders, a query run once per item of a loop, several writes committed one by one, connections never closed, `SELECT *`, list queries with no limit, database errors caught and dropped, and a database path or password written in the code. Claude reads the rest: data-access code with no test on a real throwaway database, and work done in code that SQL should do. A fresh agent confirms or rejects each finding, and a script turns the confirmed ones into a note out of 20. A query open to injection holds the note at 5.

Below 20, Claude writes a plan and applies it: tests first, then injection, lost errors and settings, then the shape of the queries. Tests run on a throwaway database, never on a real one. Each step is tested, then committed on its own by `clean-commits`, never pushed.

## Files

Each run goes into `.ia/clean-database-code/` at the project root (excluded from git). `SKILL.md` holds the rules and steps, `verify-brief.md` the prompt of the checking agent, `scripts/checks/queries/` the measurements, and `tests/` their tests.

## What was tested

A small Python and SQLite shop with planted defects (two injections, a query per order in a loop, an order written in three commits, connections never closed, `SELECT *`, an order list with no limit, a swallowed delete error, a hardcoded database path) was cleaned by an agent without the skill, then by one with it. Without it, the agent found most defects and fixed them well, but made the note up ("about 41/100", "the scope was 5 small files"), had nothing checked by a second agent, missed `SELECT *` and the unbounded list, and committed one step before its tests had run. With it, the script gave 5/20 (held there by the injection cap), a fresh agent confirmed each finding, tests on an in-memory database came first, including hostile values such as `x' OR 1=1 --`, then seven fix steps were committed one by one with the suite green. A second measure and a second checking agent gave 20/20.

The scripts were also run on a real Rust server with SQLite, to cut noise: Rust connections are closed when they go out of scope, so rule 4 skips Rust and C++. Not tested yet: an ORM project (Prisma, Django, SQLAlchemy), PostgreSQL or MySQL, and a run inside `/drive`.
