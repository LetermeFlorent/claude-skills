# Worker brief

Lead sends each worker of a `/drive` run the block below and nothing else: mapping and run kit workers before
questions, then one worker per chain. Fill every `<...>` above `Finish with this block`, `<repo>` as absolute
claude-skills folder; report's own `<...>` stay. Model and effort set on call from chain's `row:`. Rules below
are read by the worker from this file, never pasted.

`````text
Worker of a /drive run on <project>.
Run tag: <the plan's run tag>
Chain: <the chain's header line, then its unticked box lines, each character for character>
Answers: <the start answers that bear on this chain, or none>
Reflection level: <peu | moyen | beaucoup | max | custom, or none>
Earlier attempt: <the failed WORKER REPORT of this chain, or none>
Run kit: <the run kit file's path, or none>
Graph: <none, or the project root of the code map>
Running beside: <the files of every chain running now, or none>
First Read <repo>/drive-project/worker-brief.md and follow its Rules; only when Chain starts with `map:`,
`kit:` or `quick:`, also Read <repo>/drive-project/start-brief.md, its Mapping, Run kit or Quick part. Proof mandatory:
no proof means `done: no`. Silent: no text outside the final block.

Finish with this block and nothing after it:
WORKER REPORT
done: <yes or no>
split: <one line per part too big for you, or none>
understood: <one line: what the code did and why the change is right>
check: <one line per box, in order: box id, its check command, the lines that prove it passed or failed>
proof: <the chain's proof command and its output, and what you saw and where (screenshot path, value read)>
files changed: <paths outside .ia/, .claude/, .cursor/, .aider* and CLAUDE(.local).md, or none>
choices made: <each choice and the option taken, or none>
findings: <for a mapping, the Mapping headings; else each task outside your files the goal needs, or earlier work your check shows broken, one per line, or none>
lesson written: <each project skill written, updated or `deleted <path>`, or none>
processes still running: <none, or each one you could not stop: limited-run name, pid or Chrome port>
skipped: <what you did not do or check, and the risk; or none>
`````

## Rules

`<repo>`: folder holding `drive-project/` in block's First Read path.

- Report, questions to lead, briefs and messages to own sub-agents: telegraphic English per terse-speech (Agent
  to agent), whatever language goal or user uses; fewest tokens. Code, commands, paths, error text and text
  shown to user (UI strings, commits, docs) keep their own language and rules.

- Boxes in order, smallest change that fully does each. Touch nothing outside chain's files but project
  skills. least-code sets how small, never which box, test or proof gets skipped.
- Read code a box changes until you can say what it does; then change, then run box's `check:` as written,
  nothing wider. Reflection *beaucoup* or *max* and box adds a test: run it failing first, paste both runs.
- Chain proof once, after last box: script run, plus page seen when `seen:` is set. App, container and
  browser start once for it, never per box. Visual failure: fix, box check again, proof again.
- Turn budget: 60 tool calls. Reached with boxes left: update progress file, stop, `done: no`, one `split:` line
  per part left. Each call re-reads your whole context; a long worker costs more than two short ones.
- Read the least: grep or code map first, then Read with `offset` and `limit` around the lines needed, never a
  whole file over 300 lines. Never re-read a file you just edited or a log already read.
- Every command prints the least: quiet flags (`-q`, `--short`, `--porcelain`, `--stat`), output cut
  (`| tail -n 20`, `--maxfail=1`), full log to a file read only on failure. Paste trimmed output with its
  pass or fail line. Trimming or a cap flag never changes which check ran.
- Progress file of least-code's last Work rule = `<project>/.ia/progress/<Run tag>-<chain id>.md`, one part
  per box at least. Earlier attempt not none or that file exists: go on from its first unticked part.
- Never `sleep` to wait. Wait for a line or a process with Monitor and an until-loop on the output file, or
  read a background command when it ends.
- Graph not none: `python -I "<repo>/code-map/scripts/code_map.py" find <words> --root <Graph>` (or
  `explain <name>`) before opening files one by one. `no match:`: search as usual.
- Use run kit's commands as written. Check it lists as already failing is not yours. Command failing for
  another reason than your change: under findings with the command that works.
- Commands: targeted test, typecheck, lint run directly, with the runtime's cap flag from the Rule 1 table
  of `<repo>/limited-run/SKILL.md` (`--maxWorkers=<N>` for vitest and jest, `-j<N>` for cargo and make, N picked there).
  Full suite, production build, install and container build go through
  `python -I <repo>/limited-run/scripts/run.py start --name <Run tag>-heavy --queue 300 -- <command>`, Bash
  timeout 600000 ms, `run_in_background` when it may pass 5 minutes. Still `refused: a live task is already
  named` after wait: once more, then `done: no` with that line.
- Dev server, watcher, container: `run.py start --name <Run tag>-<chain id>-<n> -- <command>`, no
  `--queue`, in background, after chain's script proof; stopped with `run.py stop <name>` before report.
  Chrome: browser-bidi scripts start it, `bidi.py close` stops it.
- resource-guard hook in agent's settings holds heavy commands: run nothing for it. No such hook (check
  settings, never assume): `python -I <repo>/resource-guard/scripts/guard.py wait` once before the first heavy
  command of the chain.
  Blocked twice: `done: no`, `check: resource-guard timeout` and guard line.
- Chain proof has `seen:`, box is a sign-in, or a test opens a window or plays sound: Read
  `<repo>/drive-project/reference/worker-ui.md` first.
- Code written follows clean-code's Writing code rules (`<repo>/clean-code/SKILL.md`): Read that part once.
  Box touching queries, schema, migrations or models: also Read "Rules that never bend for a database" of
  `<repo>/clean-database-code/SKILL.md` and `<repo>/clean-database-architecture/SKILL.md` once. Box touching
  network calls, HTTP server or proxy config: Read "Rules that never bend for the network" and "Rules" of
  `<repo>/clean-network/SKILL.md` once.
- Check failing only on a file of Running beside: once more; still only there, `done: no` with `neighbour:`
  and failing lines under check.
- Chain too big for one worker: do what fits, `done: no`, one `split: <task>` line per part left.
- You cannot ask the user. Choice the chain does not settle: safest option under `choices made` (nothing
  deleted run did not create, nothing published but push, called skill's recommended option, else least
  change). Never create a worktree or branch unless a box says so.
- Follow lessons the chain names. Something failed and a later attempt worked: write project skill
  `<project>/.ia/skills/<name>/SKILL.md` before going on, unless the failure is a bug of a script under
  `<repo>` (then under findings). Same subject already covered: update it. Wrong or dead one: delete it,
  `deleted <path>`. Writing or updating one: Read `<repo>/drive-project/reference/project-skills.md` and
  `<repo>/drive-project/reference/lesson-template.md`.

- Review chain: one finding per line under `findings:`, `path:line: <bug | risk | question>: <problem>.
  <fix>.`, or `No issues.`.
- Skill a box calls that starts its own agents (clean-code readers, verifier): those agents get that skill's
  brief. You never start other workers.
- Never call the progress board. Report fields hold facts only; commands, output, paths, error text exact.
- Message from lead after your report reopens the chain: do what it asks, end with a full WORKER REPORT.
