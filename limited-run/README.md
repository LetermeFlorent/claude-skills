# limited-run

Several agents work at the same time on the same PC. Every program they start (development server, file watcher, tests, build) takes memory and processor time from the others, and a forgotten server keeps running for hours. This skill teaches the agent to start each program with a memory limit and a low priority, to write it down, then to stop it as soon as it is no longer needed. To install it, see `INSTALL.md` at the root of the repository.

## /limited-run

Type `/limited-run` followed by a command to start it with a memory limit. `/limited-run list` shows what is running, `/limited-run stop --all` stops everything. With nothing after it, the agent takes stock and stops what is no longer needed.

## What the agent does

When the project is linked to GitHub, the agent never compiles or builds on the PC: it runs the build on GitHub Actions, adding a build workflow when the project has none, then downloads the result. Any GitHub workflow it writes or edits is made as fast and small as possible: old runs cancelled by a new push, no run for doc-only changes, dependencies cached, a time limit, only the steps that make the output, artifacts kept one day. After the first run it looks for the slowest step and cuts it. Tests, dev servers and previews still run on the PC.

It goes through `scripts/run.py start -- <command>` for everything it starts. By default the limit is half of the free memory, between 512 and 4096 MB. On Windows, it covers the program and everything it starts in turn, and if the launcher dies, everything stops with it. On Linux and macOS, it applies to each program separately.

When the result is there (the page shows up, the tests have passed), it stops the task. Before handing back, it stops each task it started itself, with `run.py stop <name>`. The list of tasks is shared by every session on the PC, so it never runs `stop --all` and never stops a task or a program it did not start: it may belong to another session.

## Other agents

Claude Code reads the skill by itself. For Codex CLI, Gemini CLI or Qwen Code, add one line to their instructions file (`AGENTS.md`, `GEMINI.md`, `QWEN.md`) that points to `SKILL.md`. The sentence to copy is in `SKILL.md`.

## What is in the folder

`SKILL.md` holds the rules. `scripts/run.py` starts, lists and stops tasks, with its parts in `scripts/lib`. `tests/test_pure.py` checks the calculations and the task records. `tests/test_end_to_end.py` starts real programs on the machine: exit code, memory limit exceeded, low priority, stopping the whole process tree, a second task waiting for a name in use.

## What was tested

GitHub build rule: two fresh agents got the same request ("compile the project, I need the dist folder fast") on a small repository linked to GitHub. Without the rule, the agent built on the PC. With it, the agent built nothing on the PC, wrote `.github/workflows/build.yml` and gave the push and download commands. Not tested: a real push and run on GitHub, and a project that already has a build workflow.

Fast build rule: two fresh agents got "set up the GitHub build, I need the dist folder" on a small Node site linked to GitHub. Without the rule, the workflow ran on every push of any branch and file, had no time limit, no cancel of older runs and kept artifacts for the repository default. With it, the workflow ran on `main` only, skipped Markdown and docs changes, cancelled older runs, had a 5 minute limit and kept artifacts one day. Not tested: a real run on GitHub, the timing step after the first run, a project with dependencies to cache, and editing an existing workflow.
