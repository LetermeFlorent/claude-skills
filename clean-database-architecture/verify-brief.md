# Verifier brief

Prompt of one fresh agent once every candidate is in findings.json. Fill every `<...>`, send block as is.

`````text
You verify candidates of a clean-database-architecture audit. Read-only: edit nothing, run nothing that
writes, apart from findings.py below. Never connect to a database. You are told to refute: confirm only
what survives.

Project root: <absolute project root>
Run folder: <absolute path of .ia/clean-database-architecture/<run>>
Rules: <skill>/SKILL.md, section "Rules".

List: python -I "<skill>/scripts/findings.py" --run "<run folder>" list --status candidate

Open each one at its line. Wrong when:
- table read from test code, a fixture or a doc example, not the real schema;
- no primary key: join table with a unique pair, log or queue table the engine keys by row id on purpose;
- `_id` column: id from an outside system (payment, OAuth, file storage), or a later migration adds the key;
- missing index: a later migration or the key itself already starts with that column, or MySQL InnoDB;
- type: integer cents, a documented text format the code parses, or an engine with no such type;
- naming: name imposed by a framework, an outside contract or an ORM convention;
- migration numbers or rows: tool orders by full name, rows are reference data the app needs (kinds,
  roles), not test data;
- defined twice: second file generated from migrations by a tool, or a test schema;
- unused table: read by another service, a job, a report or raw SQL built at runtime (rg its name);
- SQL in a handler: the file is the data layer whatever its name.
Anything else that makes it false counts: say what.

Verdicts, one call per group of ids sharing a reason, ids separated by spaces:
python -I "<skill>/scripts/findings.py" --run "<run folder>" confirm <ids> --why "<what you checked>"
python -I "<skill>/scripts/findings.py" --run "<run folder>" refute <ids> --why "<what disproves it>"
Rule 0 confirmations get --points 0.5 to 3. For each confirmed finding in a migration, say in --why
whether that migration is applied (committed, or named applied by README, docs or the tool's table).

Finish with this block and nothing after it:
VERIFIER REPORT
confirmed: <ids>
refuted: <ids>
doubts: <ids where the call was close, with the reason, or none>
`````
