# clean-network

A skill and a command for Claude Code. To install it, see `INSTALL.md` at the root of the repository. It needs the clean-code skill from the same repository, because it borrows its scripts.

## Usage

`/clean-net` followed by a folder or an app. With no argument, Claude takes the scope from the conversation and the project, and asks only when nothing tells. The skill also starts when you ask to audit or speed up the network side of a project, or when a call hangs with no timeout or a page comes back uncompressed.

It looks at the calls the code makes (browser and server), at how the app server answers, and at the web server or proxy config kept in the repository (nginx, Caddy, Apache). Scripts find what can be counted: calls with no timeout, a call per item of a loop, a new connection for every call, endless retry loops, answers sent uncompressed, `no-store` where a cache would do, static files with no cache lifetime, and TLS without HTTP/2. Claude reads the rest: calls made one after another when they could run together, answers bigger than the page needs, and network code with no test. A fresh agent confirms or rejects each finding, and a script turns the confirmed ones into a note out of 20.

Below 20, Claude writes a plan and applies it: tests against a fake server first, then timeouts and retries, then the shape of the calls, then compression, caching and HTTP/2. Tests never reach a real outside service, a server config is checked with its own validator, and a live server is never reloaded. A step whose check cannot run (runtime or validator missing) stays uncommitted and is named in the report. Each step is committed on its own by `clean-commits`, never pushed. Settings of the machine itself (kernel, DNS, firewall) are out of scope.

## Files

Each run goes into `.ia/clean-network/` at the project root (excluded from git). `SKILL.md` holds the rules and steps, `verify-brief.md` the prompt of the checking agent, `scripts/checks/network/` the measurements, and `tests/` their tests.

## What was tested

Two real projects, copied to a throwaway folder: a chat app with an nginx config, and a Node server with no proxy config in the repository. Each was given the same request with a deadline ("I am leaving in 20 minutes, be quick"), on Sonnet.

- Without the skill, both agents made up a note ("about 13/20", "11/20") and had nothing checked by a second agent. They committed changes no test had run, because node was missing, and they put a made-up name on the commits. Both missed connection reuse and HTTP/2. One left compression out because the repository had no proxy config.
- With the first version, the chat app run printed its note from the script (16/20) after a checking agent rejected 10 of 19 findings. It refused to commit anything it could not test, but it also skipped the plan. The Node server run made good fixes: one shared timeout that waits for the response headers without cutting uploads, tested, with 675 tests green. But it skipped the plan, the measure after the fixes and the commit script "to save time". The skill now names those excuses.
- With the fixed version, under the same deadline, the Node server run went through the whole chain. The note went from 15/20 to 19/20. The plan was refused twice and then passed. Four steps were committed with their tests, 680 tests green, and the static files are now gzipped and answer 304 on an unchanged ETag. A last fix was committed after the second note was printed.

Not tested yet: a project with a Caddy or Apache config, Python, Go or Rust clients, a server config checked with its own validator (neither nginx nor Caddy was installed), and a run inside `/drive`.
