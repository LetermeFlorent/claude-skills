---
name: least-code
description: Use when writing, fixing, refactoring or reviewing code, when code disagrees with config, docs, tests or itself, choosing a dependency, when a change grows wrappers, options or config nobody asked for, when code must hold 10x more data or load or use threads or GPUs, or the user types /least-code, says "simplest", "yagni", "lazy", "over-engineered" or complains about bloat or overthinking.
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
- Growth check: what breaks at 10x and 100x data or calls? Same size: shape that holds (stream, batch, no shared
  mutable state). Costs more code: only when project shows growth; else name limit in reply.
- Threads, processes, GPUs only when work is heavy and splits into independent parts; worker count bounded,
  from config or cores. Light or I/O-bound work stays serial.
- Bug: grep every caller of touched function first, fix root cause once in shared code.
- Moved or merged code keeps its validation and error handling.
- Two options of equal size: take one right on edge cases.
- New non-trivial logic (branch, loop, parser, money, security, new script) leaves one small test.
- Shortcut with known limit: named in reply or report with when to upgrade, never as code comment.

## Inconsistencies

Only lines the task changes, against what names them (config, constant, README, docs, test, comment): value
differing, one rule computed two ways, one thing under two names. Code only read is not hunted through.

- One side backed by what code reads (config, named constant, test) or by most call sites: fix the other side in
  same change, name it in reply in one line.
- Nothing backs either side: `AskUserQuestion`, one question per inconsistency, each side an option with
  `file:line`, recommended first; task goes on meanwhile. Subagent: same question in its report.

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
- Task in several parts (assets, many files, long generation): each part written to disk once done;
  `<project>/.ia/progress/<task>.md` lists parts as `- [ ]` boxes, ticked with path as each lands. File exists on
  start or resume: go on from first unticked, never rebuild a part on disk.
