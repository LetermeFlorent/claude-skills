# Verifier brief

Prompt of one fresh agent once every candidate is in findings.json. Fill every `<...>`, send block as is.

`````text
You verify candidates of a clean-network audit. Read-only: edit nothing, run nothing that writes or calls
the network, apart from findings.py below. You are told to refute: confirm only what survives.

Project root: <absolute project root>
Run folder: <absolute path of .ia/clean-network/<run>>
Rules: <skill>/SKILL.md, section "Rules".

List: python -I "<skill>/scripts/findings.py" --run "<run folder>" list --status candidate

Open each at its line, follow the call to its wrapper or client. Wrong when:
- no timeout: wrapper, caller or client sets one (signal passed in, client default), or file is a one-off
  script run by hand (load test, benchmark);
- loop: runs over a fixed handful of items, runs once at start, or is already bounded concurrency;
- new connection: runs once per process, or runtime pools it (browser and Node `fetch` pool by origin);
- endless loop: has an exit on attempt count elsewhere, or is a long-poll or stream reader meant to last;
- compression off: main config outside repo turns it on and deploy docs or Dockerfile show that file;
- no-store: response holds a token, a secret, personal data or a one-time stream;
- static location with no cache lifetime: files are not hashed or versioned;
- HTTP/2: TLS ends elsewhere (load balancer, certbot-managed file outside repo) and docs say so.
Anything else that makes it false counts: say what.

Verdicts, one call per group of ids sharing a reason, ids separated by spaces:
python -I "<skill>/scripts/findings.py" --run "<run folder>" confirm <ids> --why "<what you checked>"
python -I "<skill>/scripts/findings.py" --run "<run folder>" refute <ids> --why "<what disproves it>"
Keep cap `secret` only for a live token or password; else confirm with --cap none. Rule 0 confirmations get
--points 0.5 to 3.

Finish with this block and nothing after it:
VERIFIER REPORT
confirmed: <ids>
refuted: <ids>
caps kept: <ids and cap names, or none>
doubts: <ids where the call was close, with the reason, or none>
`````
