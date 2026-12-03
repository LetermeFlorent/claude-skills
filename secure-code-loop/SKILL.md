---
name: secure-code-loop
description: Use when the user types /secure-code-loop, when code written or changed must be secured, audited or hardened, when the user asks to run the security scanners, for a security review or for code without flaws, when Semgrep, Gitleaks, Trivy, SonarQube, Bandit, gosec, cargo audit, npm audit or OSV is named, when a secret or a vulnerable dependency turns up, or when the clean-code skill reports security findings.
---

# Secure code loop

Scan, fix, rescan until no serious finding left in scope. Scanners run on this machine, tests end at least as
green as they started, code does not swell, no temporary file stays. clean-code audits and tidies; this skill
gets code through security scanners.

`<skill>` = this folder. Scripts: Python 3, standard library only, never install anything:

```
python -I "<skill>/scripts/start.py" --root "<project>" [--base <revision> | --scope <path>...]
python -I "<skill>/scripts/scan.py" --work "<work>" --passed <n> --failed <n>
python -I "<skill>/scripts/finish.py" --work "<work>" [--close --passed <n> --failed <n>]
```

`start.py` records files, uncommitted changes, test digests, line counts in work folder under system temp
(nothing in project or `.git`); prints `work:`, three `ledger:` paths, `tool:` lines (ready, missing, not
needed), `stack:` lines (manifests), `not covered:` for category without scanner. `scan.py` runs every scanner
present (two workers, below normal priority, JSON into work folder), merges duplicates, raises injection, path,
deserialisation, XXE, SSRF and hardcoded-secret CWEs to high, ends on `stop:` or `continue:`. `finish.py`
deletes what manifest lists, puts old tests back, prints report material. Exit 2 = `refused:` lines, 1 =
failure. Other flags (`--offline`, `--rules <folder>`, `--timeout`): `--help`.

Scope: `--base` = files changed since that revision; `--scope` = files or folders named; neither = whole project;
files touched after start join it. `--passed`, `--failed` = counts of test run just before call, errors as
failed. Row = `<label>: <level> <key> <path>[:<line>] <tools> <ids>: <message>`, key stable across line shifts.

## Rules

Hold on every run, whatever scope.

1. Never delete, disable, edit or weaken a test that existed at start; one red at start must not get worse.
2. Never silence a finding: no `# nosemgrep`, `# nosec`, `// NOSONAR`, `@SuppressWarnings`, `gitleaks:allow`,
   ignore file or rule switched off. Proven false positive = line `<key> <reason>` in `false-positives.txt`,
   reason drawn from real data flow ("internal code" is none); code stays as is.
3. Nothing about code leaves machine: no `semgrep login`, no cloud option, no upload. Scanners reach only public
   rule and advisory sources; web queries hold public package names and versions, never code, paths, secrets,
   hosts or project names. `scan.py --offline` cuts all downloads.
4. Fix cause: swap dangerous API for safe one (bound parameters, argument list without shell, `yaml.safe_load`,
   `secrets`), never a filter on top when a safe API exists.
5. Minimal change: touch only what a finding needs, rewrite nothing around it.
6. Scanner missing: install only with user's consent; else go on with what is present, report gap.
7. Secret found: move to environment (sample entry in `.env.example`), never print it, tell user to revoke it:
   it sits in git history once committed. Never rewrite history without consent.
8. Only manifest entries get deleted. Each temporary file goes into `manifest.txt` the moment it exists.

Heavy runs: resource-guard's `guard.py wait` before `scan.py` and each test run (Claude Code hook does it),
start on exit 0. Long scan through limited-run, so all scanners share one memory cap:

```
python -I "<limited-run>/scripts/run.py" start --name secure-scan -- python -I "<skill>/scripts/scan.py" ...
```

SonarQube only when a server already answers on this machine with `SONAR_TOKEN` set; starting one (docker with
`mem_limit` and `--cpus 1`) is user's call.

## Procedure

Steps 4 to 10 repeat until `scan.py` prints `stop:`.

1. `start.py` with scope. `old temporary:` line = leftover of earlier run: ask before deleting it.
2. New code to write, or `not covered: code`: read `reference/checklist.md`, review scope files against it.
   Each flaw seen by hand -> `open <level> review-<n> <file> : <flaw>` in `advisories.txt`, so loop counts it.
3. Baseline: run project's tests once, note passed and failed.
4. `scan.py` with baseline counts.
5. Known advisories, once after first scan, again after each dependency bump. Machine sources first: `osv`,
   `npm-audit`, `pnpm-audit`, `cargo-audit`, `trivy` rows. Then web search for what they miss: runtime,
   framework, plugin and engine versions behind `stack:` lines, packages without lockfile pin, private
   registries. Query = public name plus version (`<name> <version> CVE`, `<name> <version> security advisory`);
   trust vendor advisory, GitHub Advisory Database or NVD; forum, blog or unknown repository alone proves
   nothing (results hold fake trackers). Each hit that applies -> `advisories.txt` as
   `open <level> <id> <file|-> : <note>`; after fix it turns `fixed`, or `not-applicable` with its reason.
6. Triage order: secrets, blocker and critical, high, vulnerable dependency with fix, then medium and lower.
   Each row: read whole function, callers and callees, decide true or false positive.
7. Fix in triage order, per rules. Dependency: lowest fixed version compatible with project, through its
   package manager so lockfile follows, then build. Check fix opens no new checklist hole (validation with
   ReDoS, lock held during I/O).
8. Non-trivial fix gets temporary test proving hostile input is blocked, nothing more: `../../etc/passwd`
   refused, quote in SQL input kept as value, URL to `127.0.0.1` or `169.254.169.254` refused, fresh IV per
   encryption, archive entry with `../` refused. Names: `test_secureloop_tmp_*.py`, `secureloop-tmp-*.test.ts`,
   `*_secureloop_tmp_test.go`, `SecureLoopTmp_*Test.java` or `.php`, `secureloop_tmp_*.spec.luau`. Path into
   `manifest.txt` at once.
9. Run all tests, old and temporary. Old test passing before, failing now: fix wrong or too broad, redo it.
   Temporary test failing: fix incomplete.
10. `scan.py` with new counts; act on its last line (table below).
11. On `stop:`: each temporary test passing now stays as regression test: rename to project's test naming
    without `secureloop_tmp` part (`test_secureloop_tmp_sql.py` -> `test_security_sql.py`), drop its line from
    `manifest.txt`. Failing one stays listed, gets deleted. Then `finish.py`, then old tests once more, then
    `finish.py --close` with those counts.
12. Report (last section).

## Lines of scan.py

Last line decides; others say what to do before next scan.

| Line | Do |
|---|---|
| `stop: clean` | no blocking finding in scope, tests at least as green as iteration 1: step 11 |
| `stop: limit of 5 iterations` | step 11, report what remains |
| `stop: stalled, ...` | no drop in blocking over two iterations: step 11, remaining rows to user as design decisions |
| `stop: no scanner ran` | step 2 by hand, then step 11; ask user before installing a scanner |
| `continue: <n> blocking in scope` | fix `fix:` rows, step 9, rescan |
| `continue: ..., tests worse than iteration 1` | regression first: redo fix, never old test |
| `continue: ..., old tests touched` | rule 1 broken: undo change to old tests, rescan |
| `fix:` | blocking in scope: fix |
| `also:` | medium or lower in scope: fix when cheap, else report |
| `elsewhere:` | blocking outside scope: report, fix only with user's consent |
| `revoke:` | secret in git history: rule 7, never blocks |
| `more: <n> rows in findings.json` | rest in `<work>/iteration-<n>/findings.json` |
| `tool: <name> <place> missing` | rule 6 |
| `tool: <name> <place> failed: ...` | rerun once; failing again, report it |
| `tool: <name> <place> skipped: ...` | offline, no server or nothing to scan: report it |
| `not covered: code`, `secrets`, `dependencies` | code: step 2; secrets: checklist `rg`; dependencies: step 5, web |
| `bad line: <ledger>: ...` | that ledger line not applied: fix it |
| `bloat: over 30%, ...` | share one helper instead of copies, drop extra checks |
| `changed test:`, `missing test:` | rule 1 broken: undo now |

## Lines of finish.py

Cleanup lines first, report material after.

| Line | Do |
|---|---|
| `deleted: <file>` | nothing |
| `kept: <entry> (a folder: list its files)` | put its files in manifest, rerun `finish.py` |
| `kept: <entry> (<why>)` | existed at start, ignored, tool folder or outside project: never delete by hand |
| `restored: <file>` | old test or file put back from git: rerun old tests |
| `changed test:`, `missing test:`, `gone:` | could not be put back (uncommitted at start, no git): tell user |
| `left: <file>` | temporary file missing from manifest: add it, rerun `finish.py` |
| `new since start: <file>` | kept; name it in report so user sees it |
| `tool: <name> <place> skipped: ...` or `failed: ...` | that place unchecked at last scan: report as not covered |
| `closed: <work> deleted` | done |

`--close` refuses while `changed test:`, `missing test:` or `left:` lines remain, or tests worse than iteration 1.

## Report

Short, in user's language, from `finish.py` lines:

- tools used, tools missing, what was not covered;
- blocking findings at iteration 1 and at last scan, by level;
- each fix on one line: file, problem, fix;
- false positives with reason, advisories with state;
- what remains and why (out of scope, design decision, iteration limit);
- secrets to revoke;
- tests at start and at end;
- cleanup: security tests kept as regression tests, other temporary files deleted, no old test touched.

No step-by-step story, no copy of JSON.
