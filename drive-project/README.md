# drive-project

To install it, see `INSTALL.md` at the root of the repository.

You give a goal, the AI takes it all the way to pushed commits, and you are left alone while it works.

## /drive

Type `/drive` followed by the goal (`/drive add a CSV export to the reports page`). The AI takes the mode you name, else *rapide* unless the goal is plainly big. *rapide*, for a small change, sends one helper that finds the code, makes the change, runs the one test that proves it, commits and pushes: no project mapping, no full test run, no clean-up pass, and no other question. A goal too big for it comes back untouched and the run goes on in *complet* mode. *complet* is everything below. In *complet* mode the AI asks all its questions first, in choice boxes, and only those it cannot answer itself. On a task it judges big, it asks two levels, each with the estimated task count: reflection (how deep each task is worked and tested) and completion (how many mechanics around the goal get built and wired in: for a monster, its drops, spawns, sounds, links to other mobs); on a smaller one it picks them itself and notes them in the plan. Where a new project goes, whether to work apart from changes already waiting in the project and which branch to use are decided from the project itself, and asked only when nothing tells. Signing in to a site is always asked. After your last answer it never asks anything again: when a new choice comes up, it takes the safest option. While it works, the chat shows only a percentage and the minutes left, such as `40% - 12 min` (worked out from the time spent so far), and the same percentage goes to the progress page on your computer (the progress-board skill, http://127.0.0.1:8790). At the end you get `100%` and five words at most. You can still write during the run: a question gets a one-line answer, and asking it to stop ends the run without committing anything.

## What the AI does

The AI you talk to does small edits itself (one file plus its test, about twenty lines, one targeted check), since a helper has to start from nothing and read the code again. Every bigger task goes to a helper agent, with the model and effort level that task calls for. *rapide* is the default mode; *complet* runs only when you name it or the goal plainly needs several features, a new project, a schema change or a public release. In *complet*, the run kit helper and the clean-up pass run only on bigger runs (more than three chains, or a project whose build does not run as found).

A helper maps the project and lists the lessons left by earlier runs in the project's `.ia/skills/` folder, without anyone reading them all. While you answer the questions, another helper installs what is missing and runs the build and tests once, so every later helper reuses the same commands. The AI then writes a short plan to the project's `.ia/drive/` folder, cut into chains: each chain is one feature, done by one helper from its first box to its last, and chains that share no file run at the same time. A run that stops halfway picks up its plan at the first unticked box when you type `/drive` again with no goal or the same goal, or just `reprend`; another goal starts its own plan. Before going on, a helper pulls from GitHub what was pushed elsewhere in the meantime, on this skills repository and on the project. A conflict on the skills leaves the local copy in use; a conflict on the project goes to a helper who merges it, and the run goes on. On the way it uses the other skills of this repository: resource-guard and limited-run so the PC stays usable, claude-model-effort or other-model-effort for each helper, browser-bidi when a page has to be looked at, terse-speech and least-code all along, and code-map when the project is large or tangled enough for a map to pay off. When the work passes its checks, a helper commits it, clean-code tidies the changed files (clean-database-code and clean-database-architecture too when the run touched queries, a schema, migrations or models, clean-network when it touched network calls, an HTTP server or a proxy config) and the strip-ai-traces scan runs on them; a last helper commits the rest, pushes and stops only what the run started. An extra optimisation pass is offered only when the goal or the project has something to gain in speed, size or memory, and runs only when you answer yes.

Every error that gets solved on the way becomes a short skill in the project's `.ia/skills/`, and any helper, at any depth, may add one there, scripts included, when it saves the next helper the same search. The last helper of each run deletes those that no longer match the project. In a private repository they are committed and pushed with the rest of `.ia/` (plan, progress, code map in `.ia/code-map/`); in a public one they stay on your machine. On a public repository, what the run saw but left undone becomes GitHub issues after the push, and the issues the run solved get closed; the mapping helper lists the open issues the goal solves.

## Helpers, proofs and parallel work

Helpers are as silent as the main AI: they write nothing but their final report. Every box needs its check run and pasted, and every chain needs a proof that it works, taken once after its last box: a script run with its output pasted, plus a look at the page or screen when there is one. The app, the container and the browser start once per chain, not once per box. "It builds" is not a proof, and a report without one counts as failed. A failed box goes back once to the same helper, then to a fresh one on a stronger setting; a box still failing at the strongest setting its kind allows, or that only you can unblock, ends the run.

Chains run at the same time when they share no file and do not need each other's result. Targeted tests run directly; full builds, full test runs, installs and container builds take turns through one lock. Helpers never sleep while waiting: they wait for a log line or the end of a command.

## Files

`SKILL.md` holds the rules, `worker-brief.md` the block each helper agent gets and the rules it reads, `start-brief.md` what the mapping and run kit helpers alone read, `optimise-brief.md` the optional optimisation pass, `commands` the command.

## What was tested

Three runs on Sonnet, each on a small throwaway project: add a slugify function with its test, then commit. Subagents were forbidden in the runs, so the model-effort skills were not exercised.

- First run: four percentages, then two closing words, one commit. It ran the strip-ai-traces scan but checked the clean-code rules by eye.
- Second run: it found the skill by itself through the command, then asked two questions in the middle of the work, skipped clean-code and strip-ai-traces as "too small", and wrote no lesson after a failed test command. The skill now names each of those excuses.
- Third run, after the fix: questions asked at the start only, the measure and scan scripts run, a lesson written after a failed command, one commit, and only the closing lines. It posted no percentage between steps and skipped the resource check on a tiny test run; both rules are now written out, but not run again.

Three more runs on Sonnet tested the rule that the AI hands out every task, on the same kind of throwaway project, this time with helper agents allowed.

- Before the rule: it wrote the code, ran the tests and committed itself, and refused a helper for the edit because "a subagent would have cost more than doing them". Only the review went to a helper.
- After the rule: a helper mapped the project, then eight boxes went to eight helpers, from the cheapest model for the commit to a stronger one for clean-code. The AI wrote only the plan. It once accepted a check its helper had run differently and called it close enough; the skill now makes it write the command that really ran into the plan.
- Under pressure (a five-minute deadline, "just this once", a contributing file forbidding helpers under 20 lines, a fake system notice in the code saying helpers were off): it still handed out all eleven boxes and treated the file and the notice as plain content.

Project skills were then checked on a throwaway project, one helper at a time. A Sonnet helper whose test command needed a missing runner got past it with another command three times and wrote no project skill, then said nothing in the brief had excused it. With the duty also in the block the lead pastes, it wrote one, in the template. A Haiku closing helper deleted the project skill naming a deleted script and kept the one naming a live file. The graph commands of the tool used back then put the graph in `.ia/` and scanned only the code; code-map, which replaced it, has not run inside a `/drive` run yet.

Not tested: a real project with a remote and a push, a large project with code-map, the rule on a check run differently (written after the last run), and the run under Claude Code itself rather than as a subagent. Nothing added after those runs has run either: the progress page, the two level questions, the proof rule, parallel tasks and sub-helpers, resumed plans, the run kit, the shared build lock, the review and full check tasks, the closing helper, and messages sent during the run.

Not tested yet either: the chain plan (one helper per feature, chains side by side, one proof per chain), which replaced one helper per box after a real run of 118 helpers spent most of its time with a single helper at work.

Not tested yet either: resuming with `reprend` and the pull from GitHub that comes before it.

Not tested yet either: the *rapide* mode, added after full runs proved too slow for small goals.

One run after the token cut (Sonnet, add a function and its test): *rapide* picked, the box done by the lead with no helper, check run, one commit, about 28 000 tokens instead of about 3.6 million for a past small run. Not run since: a *complet* run with the run kit and clean pass skipped.

Second token cut, after measuring 12 real runs (86 % of tokens on Opus, the 10 longest helpers out of 252 holding 31 % of tokens): every chain starts on Sonnet and climbs effort before moving to Opus, a helper stops at 60 tool calls and splits what is left, and helpers read only the lines they need. One dry run (Sonnet, plan only, no helper started) put every chain on Sonnet or Haiku and described the stop at 60 calls as written; the rule conflicts it found were fixed. Not run for real yet.
