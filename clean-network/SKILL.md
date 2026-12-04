---
name: clean-network
description: Use when the user types /clean-net, asks to audit or speed up a project's network side (HTTP calls, API client, web server or reverse proxy config, nginx, Caddy, Apache), or a call has no timeout, runs once per item of a loop, builds a new connection each time, retries forever, a response is sent uncompressed or with no-store, or HTTP/2 is off.
---

# Clean network

Audit scope's network side: outgoing calls in code (browser and server), how the app server answers, and web
server or proxy config files in the repo. Note /20 from script on verified findings, then plan, then apply.
Same machine as clean-code skill (installed next to this folder): its "Rules that never bend", Writing code,
Apply and Report hold here. Machine settings outside the repo (kernel, DNS, firewall): out of scope, named in
report only.

`<skill>` = this folder. Scripts from project root: `python -I "<skill>/scripts/<tool>.py"`. Run goes to
`.ia/clean-network/<run>/`, thresholds in `.ia/clean-network/config.json`.

## Rules that never bend for the network

Hold whatever user, caller, deadline or scope size says.

1. Every audit runs whole chain: `measure.py`, verifier, `score.py`, `plan.md` until `plan_check.py` prints
   `plan ok`, then after Apply a new `measure.py`, second verifier and `score.py`. Each commit through
   clean-commits `commit.py`, never plain `git commit`. "Be quick", "about 13/20", "small project", "save
   time", "ran out of time" are the excuses this rule exists for: a note `score.py` did not print is no note,
   a fix outside a checked plan is no fix. Short on time: fewer steps applied, never a skipped script.
2. Tests never reach a real outside service or a production server: local fake server, recorded responses,
   or project's own fake at its HTTP boundary. Server config checked with its own validator (`nginx -t -c`,
   `caddy validate`, `apachectl -t`) through local binary or throwaway container; a live server is never
   reloaded.
3. Commit only after step's check passed. Runtime, dependencies or validator missing: install through the
   project's own route (limited-run skill), else step stays red, nothing committed, named in report. "node is
   not installed here", "user is in a hurry" are no reason to commit unchecked.
4. Behaviour kept: same responses, same errors to caller. Timeout value from slowest real call of that
   endpoint, never a guess that cuts it; upload, download and stream get connect and idle timeouts, never a
   whole-body one and never none. New error a fix raises (timeout) reaches a path caller already handles, with
   a test proving it.
5. No identity override: never `-c user.name`, `-c user.email` or `--author`.

## Rules

"Script" = module under `scripts/checks/network/`; rest by reading.

0. Bad practice outside grid, 0.5 to 3 points.
1. Every outgoing call bounded in time: on the call, its client or its wrapper. Script.
2. No call once per item of a loop: batch endpoint, one request, or a pool with a fixed bound. Script.
3. Independent calls run at the same time (`Promise.all`, `asyncio.gather`, `join!`, goroutines), bounded;
   never awaited one after another. Reading.
4. Connections reused: one client, session or agent per process with keep-alive; none built per call
   (`requests.get`, `httpx.get`, `reqwest::get`, `new HttpClient()` in a method). Script.
5. Text answers compressed (brotli or gzip): in proxy config, else in app server when it answers browsers
   directly. Already compressed types (images, video, archives) left alone. Script.
6. Caching fits content: hashed or versioned static files `public, max-age=31536000, immutable`; HTML and
   API `no-cache` with `ETag` or `Last-Modified`, answering 304; `no-store` only for secrets and personal
   data. Script.
7. Payload fits use: lists paged, only fields the client reads, no file as base64 inside JSON, polling no
   faster than data changes (push or longer interval). Reading.
8. Retries bounded: attempt limit, backoff with jitter, only idempotent requests or with an idempotency key.
   No endless loop around a call. Script.
9. Transport: HTTP/2 or HTTP/3 on TLS listeners, keep-alive between proxy and app, TLS session reuse. Script.
10. Network code tested: success, timeout, error status and retry paths, against fakes per never-bend rule 2.
    Reading.

| Rule | Deduction |
|---|---|
| 0 | its points |
| 1, 5, 8 | 1 per finding, 3 at most |
| 2, 3, 4, 6, 7, 9, 10 | 0.5 per finding, 2 at most |

Cap holds note down: `secret` 5 (token or password in a URL or header written in code).

## Audit

Each step ends before next.

1. Scope: `/clean-net` argument, else picked from conversation and repo (files or folder just worked on, app
   named), named in reply; `AskUserQuestion` only when nothing tells. Whole project when unsure: network
   settings live far from calls.
2. Measure: `measure.py <scope>`.
3. Suite: project tests once, low priority, two workers at most. Result = plan `Suite:` line.
4. Read: every file holding a call, a client, a server start or a server config, then files candidates name.
   Rules 3, 7, 10, 0, and what script misses (wrapper hiding the call, client set up in another file, proxy
   headers, deploy docs naming a setting):
   `findings.py add --rule <n> --file <path> --line <n> --what "<defect>" --proof "<line>"`. Rules 3, 7 and
   10 each need a finding or `findings.py checked --rule <n> --why "<what was read>"`, else `score.py`
   refuses.
5. Verify: one fresh Agent call, never a fork, prompt `verify-brief.md`.
6. Score: `score.py`. At 20: stop, no plan.
7. Plan: `<run>/plan.md` shaped like clean-code `plan-template.md`, first line
   `<!-- clean-network plan v1 -->`, phases below. `plan_check.py` until `plan ok`.
   Written even when no step can be checked here: it is what the next run applies.
8. Print note alone as heading, `# 11/20`, then apply whole plan without asking. Steps whose check cannot
   run: red, listed in report with what is missing.

## Apply

clean-code Apply section, this phase table:

| Phase | Rules |
|---|---|
| 1 | 10: tests with fakes first, so later steps are checked |
| 2 | 1, 8, secret: timeouts, retries, secrets |
| 3 | 0, 2, 3, 4, 7: call shape |
| 4 | 5, 6, 9: compression, caching, transport |

- Timeout fix leaves one test: fake server that never answers, call fails in time with caller's error.
- Loop, concurrency and reuse fixes each leave one test: same result as before, fewer requests or
  connections counted on fake server.
- Config step: validator output pasted as check. Doc naming changed setting (deploy README) updated in same
  step.
- Commit through clean-commits skill with step's `Files:` only.

## Report

clean-code Report, after new measure, second fresh verifier and `score.py` on same scope. Note after = the
one `score.py` prints. Not checked (validator or runtime missing, setting outside repo): one line each.

## Files

New check = module in `scripts/checks/network/` with `check(files, root, config)` returning
`(findings, stats)`; no name already used in clean-code `scripts/checks/`. Tests:
`python -I -B -m unittest discover -s tests -p "test_*.py"` from this folder.
