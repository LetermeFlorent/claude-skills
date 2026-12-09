---
name: resource-guard
description: Use when the user types /resource-guard, a heavy command (build, tests, docker, dev server, package install) is about to run on a PC shared by several agent sessions, the machine is slow, short of RAM or its disk saturated, a resource-guard hook blocked a shell call, or a pre-tool resource check must be wired into Claude Code, Codex CLI, Gemini CLI or Qwen Code.
---

# Resource guard

Several agent sessions share one PC. Before heavy command, check there is room; wait when not.
`scripts/guard.py` measures with standard library only (no PowerShell, no psutil): call as
`python -I "<skill>/scripts/guard.py" <action>`, `<skill>` = this folder, absolute path, forward slashes.

## Actions

| Action | What it does | Exit |
|---|---|---|
| `check` | one line: free RAM, CPU load, disk busy time, free space on current drive, then `ok` or `wait (<reasons>)` | 0 ok, 1 not |
| `wait` | re-checks every 5 s; one line when it starts waiting, one when done | 0 ok, 2 timeout |
| `hook` | reads pre-tool event on stdin, waits only when shell command is heavy | 0 go, 2 blocked |

Before heavy command, run `wait`, start only on exit 0 (hook in agent's settings, when installed, does this; never assume it is);
`check` only prints numbers. Heavy = build, test runner, docker, dev server, install, script run through npm,
pnpm, yarn or bun, pip, uv or uvx, java, gradle, maven, cargo, rustc, go, dotnet, tauri, tsc, webpack, vitest,
jest or playwright, or interpreter running test, server, build or heavy module (`-m pytest`, `-m http.server`,
`server.js`). Plain script or `node a.js` call is light. Full list: pattern in `scripts/lib/heavy.py`.

## Thresholds

| Limit (flag beats variable beats default) | Flag | Variable | Default |
|---|---|---|---|
| free RAM at least | `--ram-gb` | `RESOURCE_GUARD_RAM_GB` | 1.5 GB |
| CPU load at most | `--cpu` | `RESOURCE_GUARD_CPU` | 85 % |
| disk busy time at most | `--disk` | `RESOURCE_GUARD_DISK` | 100 % |
| longest wait | `--timeout` | `RESOURCE_GUARD_TIMEOUT` | 300 s |
| free disk space warning | none | `RESOURCE_GUARD_FREE_GB` | 20 GB |
| free GPU memory, GPU command only | none | `RESOURCE_GUARD_GPU_GB` | 1 GB |

Metric platform cannot give prints as `unknown`, never makes anyone wait (disk busy time on macOS, for one). Low
free space only prints warning line: waiting does not free disk, deleting own leftovers does.

## How the hook behaves

Light command costs one Python start: no sampling, no output, exit 0. Chain heavy command after `guard.py wait`
with `&&`, never `;`. Which part of a command is read, which skill scripts pass unheld: `reference/hook.md`.

Heavy command waits as `wait` does; on timeout hook writes reason to stderr, exits 2, which blocks call and tells
agent why. After block, no retry loop: first finish or stop heavy job you started yourself (`run.py stop <name>`,
never `--all`: limited-run's records hold every session's tasks), or tell user PC is full. Unreadable input lets
call through.

Inside clm-box (hostname `clm-box` or `/run/.containerenv`): every real job needs its own caps, read
`reference/clm-box.md` before one.

## Wiring it into an agent

claude-skills installer adds Claude Code hook. To wire check into Codex CLI, Qwen Code, Gemini CLI or any other
agent, read `reference/wiring.md`.
