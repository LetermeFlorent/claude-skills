---
name: resource-guard
description: Use when the user types /resource-guard, when a heavy command (build, tests, docker, dev server, package install) is about to run on a PC shared by several agent sessions, when the machine is slow, short of RAM or its disk is saturated, when a resource-guard hook blocked a shell call, or when a pre-tool resource check must be wired into Claude Code, Codex CLI, Gemini CLI or Qwen Code.
---

# Resource guard

Several agent sessions share one PC. Before heavy command, check there is room; wait when not.
`scripts/guard.py` measures with standard library only (no PowerShell, no psutil): call as
`python -I "<skill>/scripts/guard.py" <action>`, `<skill>` = this folder, absolute path, forward slashes.

## Actions

`guard.py` takes one of three actions.

| Action | What it does | Exit |
|---|---|---|
| `check` | one line: free RAM, CPU load, disk busy time, free space on current drive, then `ok` or `wait (<reasons>)` | 0 ok, 1 not |
| `wait` | re-checks every 5 s; one line when it starts waiting, one when done | 0 ok, 2 timeout |
| `hook` | reads pre-tool event on stdin, waits only when shell command is heavy | 0 go, 2 blocked |

Before heavy command, run `wait`, start only on exit 0 (in Claude Code installed hook already does this);
`check` only prints numbers. Heavy = build, test runner, docker, dev server, install, or script run through npm,
pnpm, yarn or bun, pip, uv or uvx, python, java, gradle, maven, cargo, rustc, go, dotnet, deno, tauri, tsc,
webpack, vitest, jest or playwright. Full list: pattern in `scripts/lib/heavy.py`.

## Thresholds

Flag beats environment variable, which beats default.

| Limit | Flag | Variable | Default |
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

Hook runs before every shell call, so light command costs one Python start, nothing else: no sampling, no
output, exit 0. Reads command from `tool_input.command` (string, or list where leading `bash -lc` style wrapper
is dropped), `tool_input.cmd` or top-level `command`. Heredoc bodies and quoted text after `-m`, `--message`,
`--grep`, `-e`, `--regexp`, `rg` or `grep` are not read as commands, so commit messages and search patterns
never wait. Command calling `resource-guard/scripts/guard.py` is never held (word `resource-guard` elsewhere
does not count), so chain heavy command after `guard.py wait` with `&&`, never `;`. Light skill scripts run
through Python are not held either: browser-bidi's `bidi.py`, clean-code's `findings.py`, `score.py`,
`plan_check.py` and `measure.py`, strip-ai-traces' `scan.py`, clean-commits' `state.py`, progress-board's
`server.py`, stop-resume-agents' `agent_digest.py`, `resume_file.py` and `resume_check.py`, and
limited-run's `run.py list` and `run.py stop`. `run.py start` always held; heavy command chained after light
script still waits.

Heavy command waits as `wait` does; on timeout hook writes reason to stderr, exits 2, which blocks call and tells
agent why. After block, no retry loop: first finish or stop heavy job you started yourself (`run.py stop <name>`,
never `--all`: limited-run's records hold every session's tasks), or tell user PC is full. Unreadable input lets
call through.

## Inside the clm-box container

Hook knows it runs in box when hostname is `clm-box` or `/run/.containerenv` exists. Box has no cgroups, so
caps come from each command. Real work there (build, test, interpreter, compiler, package manager, server,
container, GPU program) is blocked with exit 2 unless every program carries:

| Cap | Accepted |
|---|---|
| RAM | `prlimit --as=<bytes>`, `ulimit -v <KB>` earlier in same command, `run.py start` without `--ram-mb 0`, or heap cap `--max-old-space-size=<MB>` (also in `NODE_OPTIONS`) or `-Xmx` |
| CPU | `taskset -c <list>` or mask, at most 2 cores |
| GPU | device pin (`HIP_VISIBLE_DEVICES`, `ROCR_VISIBLE_DEVICES`, `GGML_VK_VISIBLE_DEVICES`, `LLAMA_ARG_DEVICE`, `--device`) plus VRAM cap: `GPU_MAX_HEAP_SIZE=<1-99>` (HIP heap, % of board memory), `-ngl <layers>` or `LLAMA_ARG_N_GPU_LAYERS` (llama.cpp), `OLLAMA_GPU_OVERHEAD=<bytes>` (VRAM ollama keeps free) |

Example: `taskset -c 0,1 prlimit --as=2147483648 nice -n 10 make -j2`. GPU program = `ollama serve`, `llama-*`,
`whisper*`, `blender`, `sd`, Python naming torch, tensorflow, jax, vllm, rocm, hip, cuda, vulkan and alike, or
any command with a device pin set. Read-only commands, `--version` and `--help` pass. On host, only what goes
through `clm-box` or `clm-box-enter` is checked; caps placed before `clm-box` do not cross into box. Allowed
command runs at once: box commands never wait for room. Detection reads command line only: script run as
`bash x.sh` or Python script loading torch without naming it is not seen.

## Wiring it into an agent

claude-skills installer adds Claude Code hook. To wire check into Codex CLI, Qwen Code, Gemini CLI or any other
agent, read `reference/wiring.md`.
