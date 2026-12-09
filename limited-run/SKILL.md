---
name: limited-run
description: Use when the user types /limited-run, before starting a dev server, watcher, build or compile, test suite or docker container on a machine shared with other agent sessions, when RAM runs low or the PC slows down, when node, vite, vitest, jest, java, gradle or python processes were left running, when a server, watcher or job started this session still runs at the end of a turn, or when a GitHub Actions workflow is written, edited or slow.
---

# Running task processes with a cap, then closing them

Agent sessions share one machine; each process takes RAM and CPU from all others until stopped. So every task
process starts with RAM cap and low priority, is tracked, stops as soon as its result is in hand.

`<skill>` = this folder. Python 3, standard library only:

```
python -I "<skill>/scripts/run.py" start [--ram-mb N] [--name NAME] [--queue S] [--cwd DIR] -- <command...>
python -I "<skill>/scripts/run.py" list
python -I "<skill>/scripts/run.py" stop NAME|PID
python -I "<skill>/scripts/run.py" stop --all
```

`start` runs command, waits, returns its exit code. Just before command runs, prints:
`limited-run: <name> pid <pid>, cap <N> MB, below normal priority`. After that line exit code is command's, or
128 plus signal number when launcher was stopped; without it, 2 = refusal (`refused: ...`), 1 = tool failure.
Default cap: half of free RAM, between 512 and 4096 MB; `--ram-mb 0` drops memory cap, keeps low priority. Default
name: command's first word plus counter (`npm-1`). Name used by live task refused, unless `--queue S` comes with
`--name`: `start` prints `limited-run: waiting for <name>` once, takes name when that task ends, refuses only after
S seconds. So one name works as lock between agents.

- Windows: Job Object holds whole tree: one RAM cap for all its processes, below normal priority, tree dies with
  launcher, even when launcher is killed. Command starts suspended, joins job before it runs: no child escapes.
- Linux, macOS: new session, `nice` 10, `RLIMIT_AS` at cap. Per process, not per tree; counts address space: node
  and JVMs reserve far more than they use, so give them `--ram-mb 0` and runtime's own cap below.

Ctrl+C or SIGTERM on launcher stops whole tree, removes record. Records in `<system temp>/limited-run/` (or folder
in `LIMITED_RUN_STATE`); `list` drops those whose launcher died.

## Rules

Every agent, every project.

0. Project whose `git remote -v` shows `github.com`: every compile and build runs on GitHub Actions, never on
   this machine, even when the user wants it fast, a local build looks quicker or a runtime is at hand. Workflow
   already building it: push through clean-commits, or `gh workflow run <file>` when it has `workflow_dispatch`
   and the commit is already pushed. None: add `.github/workflows/build.yml` (`on: push` and `workflow_dispatch`,
   project's own build command, output uploaded with `actions/upload-artifact`, versions from each action's
   README), commit and push it. Then `gh run watch <id> --exit-status`, fetch output with `gh run download <id>`;
   every `gh` and push through github-access. Push not allowed in this session: write the workflow, report the
   commands, build nothing locally. Tests, dev servers and previews stay local under rule 1.
   Every workflow written or edited, build or not: as fast and small as `reference/fast-builds.md` makes it.
1. Every dev server, watcher, build, test run and container goes through `run.py start`. Agent cannot wrap command
   (a tool runs it for you): give runtime its own cap, picked from free RAM same way. Cores: agent picks N each
   time, `nproc` x (100 - cpu % of resource-guard `guard.py check`) / 100, rounded down, minus 1 left to other
   sessions, at least 1; same N in `taskset -c` and the table's flags:

   |Runtime|Cap|
   |---|---|
   |node, vite, next|`node --max-old-space-size=<MB>`, or `NODE_OPTIONS=--max-old-space-size=<MB>`|
   |java|`-Xmx<MB>m`; gradle: `org.gradle.jvmargs=-Xmx<MB>m` in `gradle.properties`|
   |vitest, jest|`--maxWorkers=<N>`|
   |make, cargo|`-j<N>`|
   |turbo, lerna|`--concurrency <N>`; pnpm: `--workspace-concurrency <N>`; nx: `--parallel=<N>`|
   |docker|`docker run --memory <MB>m --cpus <N>`; compose: `mem_limit` and `cpus` under service|

   Inside `run.py start` too: node heap or `-Xmx` at about three quarters of cap (cap counts whole process).
2. Long-lived process (server, watcher) runs in agent's background mode, still wrapped: `run_in_background` in
   Claude Code, or agent's equivalent. Never `&` alone, `nohup` or `start /b` without wrapper. Build or test run
   that may outlast shell timeout: background mode too, or longer timeout.
3. Stop each task the moment its result is in hand: page loaded, test passed or failed, build finished.
   `stop <name>` stops whole tree.
4. Before ending turn or session, stop each name you started, read from its `limited-run: <name>` line. Records
   shared by every session on machine: never `stop --all`, never stop a name you did not start. Task kept on
   purpose for user (a preview) is named in reply with command that stops it.
5. Never stop process this tool did not start, even one looking like leftover: another session may own it. `stop`
   acts only on records this tool wrote, checks process is still the one recorded.

## Following this from other agents

Codex CLI, Gemini CLI and Qwen Code do not load skills: add one line to their instructions file (`AGENTS.md` for
Codex CLI, `GEMINI.md` for Gemini CLI, `QWEN.md` for Qwen Code; any other agent: its own), global or per project:

```
Start every server, watcher, build and test run as described in <absolute path>/limited-run/SKILL.md, and stop them before ending.
```

Hooks enforcing this are not part of skill.
