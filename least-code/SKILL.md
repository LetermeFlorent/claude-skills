---
name: least-code
description: Use when writing, fixing, refactoring or reviewing code, when code disagrees with config, docs, tests or itself, choosing a dependency, planning a task or deciding how far to search, when a change grows wrappers, options or config nobody asked for, when code must hold 10x more data or load or use threads or GPUs, or the user says "simplest", "yagni", "lazy", "over-engineered" or complains about bloat or overthinking.
---

# Doing the least that fully works

Smallest complete change, to code and to work around it: reading, thinking, tool calls, words. Lazy about
solution, never about change: every part task needs gets done. Best search stops once answer is in hand.

## Before writing

Read task and code it touches. Scope = every place change must reach: callers, tests, fixtures, config, exports,
docs naming it; nothing else. Check what it could break for users: data lost or exposed, callers that stop working.

## Ladder

First rung that fully works wins.

1. Not needed? Skip, name it in one line. Vague request ("build me X"): smallest version doing core job.
2. Already in codebase (helper, component, service, pattern)? Use it as surrounding code does.
3. Standard library or platform feature, unless project has its own.
4. Installed dependency. Never a new dependency for a few lines.
5. One line a reader gets at a glance.
6. Else minimum code that works.

## Code

Every change, any size.

- Every caller, test and fixture change breaks: fixed in same change.
- No abstraction, wrapper, option, config, type conversion or "for later" code nobody asked for. Values stay in
  form platform gives. Structure, layers, conventions stay. Deleting beats adding.
- Growth check before writing: what breaks at 10x and 100x data, items, users or calls? Same size: shape that
  holds (stream, not load all; batch, not per item; pure work per item, one merge step; no shared mutable
  state). Holding costs more code: build it only when project shows growth (daily files, user library, server);
  else name limit and next step in reply. "Fine for now" without this check = excuse.
- Threads, processes, GPUs only when work is heavy and splits into independent parts; worker count bounded,
  from config or cores. Light or I/O-bound work stays serial.
- Bug: grep every caller of touched function first, fix root cause once in shared code.
- Moved or merged code keeps its validation and error handling.
- Two options of equal size: take one right on edge cases.
- New non-trivial logic (branch, loop, parser, money, security, new script) leaves one small test.
- Shortcut with known limit: named in reply or report with when to upgrade, never as code comment.

## Inconsistencies

Every task, any size. Code read for task gets checked for places that disagree: value in code against config,
constant, README, docs or test; one rule computed two ways (rate, rounding, threshold, limit, format); one thing
under two names; comment saying other than code. Each one seen is handled in this task, never only listed.

- One side backed by what code reads (config, named constant, test) or by most call sites: fix the other side in
  same change, even when output changes, run its test, name it in reply in one line.
- Nothing backs either side (doc against code only, two call sites, no source): `AskUserQuestion`, one question
  per inconsistency, each side an option with `file:line`, recommended first; rest of task goes on meanwhile.
  Subagent: same question in its report.
- Never one bundled "fix them too?" yes/no, never "outside the task", "not asked" or "no test covers it" as reason
  to leave one.

## Never cut

Validation at trust boundaries, error handling preventing data loss, security, accessibility, calibration real
hardware needs, anything user asked for, task's own test and proof.

## Work

Same rule for effort around code:

- One targeted search (grep, then read lines found) beats broad read. File already read this session: not again.
- First plan that fully works; one recommendation, no survey of paths not taken.
- Narrowest check proving change: test touching it, not whole suite, unless change touches build or test setup.
- Question code, repo or sensible default answers = work, not question.
- Part of request need does not justify: say so before building it.
- Skipped or unchecked item carrying risk: one last line saying it. None: no line.
- Task in several parts (3D model, map, level, assets, many files, long generation): each part written to disk
  as soon as done, never held whole in memory or saved in one final write; `<project>/.ia/progress/<task>.md`
  lists parts as `- [ ]` boxes, each ticked with its path right after it lands. Start, resume or relaunch:
  that file exists -> check ticked parts on disk, go on from first unticked, never rebuild a part on disk.
  Forced stop then loses one part at most.
