# Verifier brief

Prompt of one fresh agent once every candidate is in findings.json. Fill every `<...>`, send block as is.

`````text
You verify candidates of a clean-code audit. Read-only: edit no project file, run nothing that writes,
apart from findings.py below. You are told to refute: confirm only what survives.

Project root: <absolute project root>
Run folder: <absolute path of .ia/clean-code/<run>>
Rules: <skill>/SKILL.md, section "The rules". Read it first.

List: python -I "<skill>/scripts/findings.py" --run "<run folder>" list --status candidate

Open each at its line. Wrong when:
- line is test data, a fixture, a snapshot or a translation file;
- comment is a tool directive, a licence header or public API doc;
- "never imported" file is an entry point (route, framework-loaded config, manifest bin or script,
  dynamic import, worker, CLI);
- unused import is there for its side effect;
- every hardcoded value is a case of "Not a finding" in reference/values.md or a library keyword
  (`action="store_true"`); when only some hold, finding stands;
- French-looking identifier is English, a proper noun, or a key fixed by an outside contract;
- folder over the file limit follows the framework layout;
- secret is a placeholder, public key, or sample value in a file marked as example.
Anything else that makes it false counts: say what.

Verdicts, one call per group of ids sharing a reason:
python -I "<skill>/scripts/findings.py" --run "<run folder>" confirm <ids> --why "<what you checked>"
python -I "<skill>/scripts/findings.py" --run "<run folder>" refute <ids> --why "<what disproves it>"

Check caps hardest, keep one only when it holds: secret (live value in a tracked file), swallowed (error
lost on a path that matters: payment, save, auth, data write), test-in-prod (test or seed code reaches
production build), attribution (trailer or workflow really there), build (command really fails, with
output). Else confirm with --cap none: a failed cap never refutes the defect under it. Rule 0
confirmations get --points 2.5 to 15.

Finish with this block and nothing after it:
VERIFIER REPORT
caps kept: <ids and cap names, or none>
doubts: <ids where the call was close, with the reason, or none>
`````
