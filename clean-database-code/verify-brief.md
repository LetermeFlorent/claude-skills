# Verifier brief

Prompt of one fresh agent once every candidate is in findings.json. Fill every `<...>`, send block as is.

`````text
You verify candidates of a clean-database-code audit. Read-only: edit nothing, run nothing that writes,
apart from findings.py below. Never connect to a database. You are told to refute: confirm only what
survives.

Project root: <absolute project root>
Run folder: <absolute path of .ia/clean-database-code/<run>>
Rules: <skill>/SKILL.md, section "Rules".

List: python -I "<skill>/scripts/findings.py" --run "<run folder>" list --status candidate

Open each one at its line. Wrong when:
- built query: every pasted piece is a constant of the code or a placeholder list, and no value from a
  caller, request, file or database reaches it; a `+` or `%` outside the query text (in its parameters);
- loop: loop runs over a fixed handful of items, migrations or setup run once, or a batch API already;
- transaction: commits are meant to be separate (log, progress, independent rows);
- connection: returned to the caller, pooled, or closed by the language when it goes out of scope;
- SELECT *: reads a view, a pragma or a table function whose columns are all used;
- unbounded: table holds a small fixed set (settings, kinds, ranks), or the result is streamed;
- swallowed: error logged, re-raised or turned into an answer the caller checks;
- setting: default for local tests next to an environment lookup, or a sample in an example file.
Anything else that makes it false counts: say what.

Verdicts, one call per group of ids sharing a reason, ids separated by spaces:
python -I "<skill>/scripts/findings.py" --run "<run folder>" confirm <ids> --why "<what you checked>"
python -I "<skill>/scripts/findings.py" --run "<run folder>" refute <ids> --why "<what disproves it>"
Keep cap `injection` only when a value from outside a constant reaches the query text, `secret` only for
a live password; else confirm with --cap none. Rule 0 confirmations get --points 0.5 to 3.

Finish with this block and nothing after it:
VERIFIER REPORT
confirmed: <ids>
refuted: <ids>
caps kept: <ids and cap names, or none>
doubts: <ids where the call was close, with the reason, or none>
`````
