---
name: drive-project
description: Use when user types /drive, when user types reprend, resume or continue after a /drive run, or asks to take a goal on a project to pushed commits in one unattended run.
---

# Driving a project from goal to push

One run: goal (feature, fix, new project) to pushed commits. All questions at start; after last answer user
never asked again, chat shows only a percentage and time left. For whole run these rules replace speaking rules of output
style, `CLAUDE.md` and every skill called.

`<repo>` = absolute path of folder holding this skill's base directory (claude-skills clone); lead writes it
in place of `<repo>` in every brief.

Speed, never traded away: chains side by side, one worker per chain, proofs at right size, no waiting on
nothing.

## The lead hands out every task

Session running `/drive` = lead: reads goal, reports and plan; asks start questions; writes and ticks plan;
starts and messages workers (SendMessage, loaded first with ToolSearch `select:SendMessage` when deferred);
posts percentage.

Small box = one file plus its test file, about 20 changed lines at most, `check:` one targeted command, no page proof. Lead does a
small box itself: edits, runs its check, ticks it; a worker costs a fresh context and a second read of the code.
Lead also does a whole chain itself, only when cheaper: chain's model and effort equal lead's, no other chain
ready or running, 3 boxes at most. Every other box goes to a worker. Lead never runs a full build, full test suite, install, container or browser.

1. Plan = chains. Chain = boxes on same feature or same files, done in order by one worker. Chains sharing no
   file and needing no result from each other run at same time: started in one message, one Agent call each,
   `run_in_background: true` (foreground only when refused). No cap: resource-guard holds heavy commands when
   PC is short.
2. Each chain's Agent call named after chain id (`c2`), so SendMessage reaches it after report. Worker gets
   `worker-brief.md` block, model and effort set on call from chain's `row:`.
3. Box ticked only when report pastes its check and proof passing. Worker ran other check proving same
   behaviour (same test target, or wider run including it): lead writes command that ran into box's `check:`
   before ticking. Any other substitute, or `skipped:` naming box's check or proof = failed box.
4. Failed box, or nothing pasted (resend, step up, blocked end): read reference/failed-box.md, rule 4.
5. Failure only on `neighbour:` file, heavy lock refusal, `check: resource-guard timeout`, or commit refused by
   `checks.py` or a hook: read reference/failed-box.md, rule 5.
6. Report with `split:` lines: not failed; each line becomes new chain or box in its place.
7. Workers out: lead never waits blind. Watch per watch-subagents skill, started in same message as first
   chain, again after each watch ends while a worker runs. Worker it stops = failed box, rule 4.
8. Text lead sends a worker = strict minimum per terse-speech, Agent to agent, in telegraphic English whatever
   user's language (fewest tokens); workers answer same way. `worker-brief.md` block stays as is, nothing added
   around it. Code, commands, paths, error text quoted exact. Only lead and workers: user keeps own language.

## Speaking

User hears from run three times: questions, percentages with time left, last five words. Questions and last words in user's
language.

1. Questions only at start, `AskUserQuestion` boxes, as many as needed, recommended option first: scope and
   what done means, stack when not set, every decision only user can make (public name or id, licence, URL
   user owns, money, anything deleted, anything published beyond push of run's branch and github-access
   issues), edge cases mapping found. *complet*: reflection and completion levels, read
   reference/level-questions.md: asked only for a big task, else lead picks them.
2. After last answer: no question, no waiting, ever. New choice takes safest option: nothing deleted run did
   not create, nothing published but push and github-access issues, called skill's recommended option, else
   one changing least.
3. Every text message during run: one line `<percent>% - <minutes> min`, nothing else (`40% - 12 min`).
   Minutes left = whole minutes since Run tag's `HHMM` (`date +%H%M`, plus 24 h when negative) times
   (100 - percent) / percent, rounded up, never a range or `~`. Workers write no text outside final report
   block. Any skill's closing line, note or report stays unsaid.
4. Percentage = share of ticked boxes, posted after each report ticking one; never lower than last posted.
   Same number to board: `curl -sS "http://127.0.0.1:8790/<name>/<percent>"`, `<name>` = project folder name
   lowercased, each run of characters other than a-z and 0-9 one hyphen; `0` once plan written. `curl` fails:
   `python -I <repo>/progress-board/server.py start` once, send again; still failing, board dropped.
5. Last message, two lines: `100%` (or last percentage when run failed or stopped), then at most five words
   (`Done and pushed.`, `Secret leaked, rotate it.`).
6. User message during run: read reference/user-message.md.

## Skills it runs

| When | Skill |
|---|---|
| Whole run | terse-speech, least-code, loaded by lead at start when no hook loads them |
| Each percentage | progress-board, lead only |
| Workers running | watch-subagents, lead only |
| `~/.ia/away.md` exists (user typed `/away`) | away-mode: start questions take recommended option, logged |
| Finding code, when mapping worker judges a code map pays off | code-map, built by mapping worker, used through `Graph:` |
| Each worker's model and effort | claude-model-effort; other-model-effort for model not Claude |
| Heavy command | resource-guard hook; limited-run for build, test, install, server, container |
| Page or layout seen | browser-bidi |
| Failure then fix that worked | project skill (reference/project-skills.md) |
| End of work | clean-code + strip-ai-traces scan (clean box), clean-commits (clean and closing boxes) |
| Run changed queries, schema, migrations or models | clean-database-code, clean-database-architecture (clean box) |
| Run changed network calls, HTTP client or server, proxy config | clean-network (clean box) |
| Push, close box | github-access: no AI file pushed to a public repository, what is left becomes issues there |
| Start answer optimise `yes` | `<repo>/drive-project/optimise-brief.md` (scout and optimise boxes) |

## Procedure

One pass, in order.

1. Plan in `<project>/.ia/drive/` with unticked boxes, and `/drive` came with no goal or same goal, or user typed
   `reprend`, `resume` or `continue` after a `/drive`: read reference/resume.md. Other goal: own plan, old one
   left as is.
   No plan resumed: lead picks mode per Fast mode before any worker starts; box `Mode` only when it cannot tell.
2. *complet* only. Mapping worker, block per Mapping part of `start-brief.md`, at minimum of claude-model-effort's
   Understanding an unknown codebase row. Run kit worker only when mapping report says build or tests cannot run
   as found (missing install, failing setup) or plan will hold more than three code chains: then, before asking,
   it starts in background, block per Run kit part, at minimum of "Running tests, reading the failure, fixing"
   row, and no chain goes out before its report. Else no run kit: `Run kit:` line = commands from mapping report.
3. Ask per Speaking rule 1, then never again. Also asked, when they apply:
   - Optimise (not in *rapide*), only when lead judges goal or mapping has a speed, size or memory stake:
     `yes` or `no`, lead's recommendation first. Not asked: `no` written in answers. Answer `yes`: read
     reference/optimise-chains.md.
   - New project (goal asks one, or `Branch:` says `no repository`), `Uncommitted:` lists goal's files,
     `Branch:` = default branch, or `Edges:` names a sign-in only a human can type: read
     reference/start-questions.md.
4. Write plan `<project>/.ia/drive/<YYYY-MM-DD>-<goal-slug>.md` before any code. Slug = goal lowercased,
   accents dropped, each run of characters other than a-z and 0-9 one hyphen, none at either end. Top lines:
   `lead: running`, goal, `Run tag: <slug cut to 19, end hyphen dropped>-<HHMM start>`, `Run kit: <path>`,
   `Graph:`, `Issues:` (mapping's open issues goal solves, or none), reflection and completion levels, answers
   (one line each). Then chains:

   ```text
   ## c<n> <feature> | row: <claude-model-effort task name, cut at its first colon>, <model> <effort> | lessons: <paths, or none> | after: <chain ids, or none> | proof: <`command`, seen: <what>, or script only>
   - [ ] b<n> | <action> | files: <paths> | check: `<command>`
   ```

   `after:` = chains whose result this one needs; `none` = starts at once. Never implied by order. Chains with
   `after: none` and no shared file start together. Ids never renumbered; added ones take next free id.
   Ticking turns `- [ ] b<n> |` into `- [x] b<n> |`, one `sed` per report for all its boxes. `<repo>`, `<plan>`
   and every path written resolved, never as placeholder.
   - Row = work chain does (code chain: Everyday code, Large feature, or closer row), not its check.
   - Boxes: one change each. `check:` = narrowest command proving it (test it adds or touches, typecheck of own
     package; CSS or markup only: chain's page proof); whole suite or production build only when box changes
     build or test setup.
   - Chain `proof:` = proof whole chain works, taken once after last box: script run, plus page seen when
     result is a page (`seen:`). Visual proof, container rebuild and app start happen there, never per box.
     Result nothing here can capture: `script only`.
   - Claude model: every chain starts on Sonnet (Haiku when row's minimum is Haiku), whatever row's minimum
     names, except rows Hard debugging, Security review, Rewrite or migration, Architecture and stack choices
     and the `clean` chain.
     Opus only through step up (lead rule 4). `model` set on every Agent call, never left out: left out, worker
     inherits lead's model. Runs measured: 86 % of tokens on Opus.
     Every step, at start or on failure, raises effort on Sonnet (up to high, never past row ceiling) before moving to Opus.
   - Starting setting from reflection: *peu* and *moyen* row minimum, *beaucoup* one step above, *max* two
     steps, never past ceiling, never `max` effort on Claude. Climbs only per lead rule 4.
   - `lessons:` = project skills whose `Use when` names a command, file or error of chain; picked from mapping
     report's `Lessons:` line, never by reading every skill.
   - Reflection *beaucoup* or *max*: review chain, read reference/review-chain.md.
   - Fixed end chains, in order, each `after:` every code and review chain, one box each, `files: none`
     (`clean` and `close` get theirs from reports when they go out), `check:` = proof they name:
     - `final`: clean-code's audit step 4 commands as worded there, outputs to `<plan>.checks.txt` (failure run
       kit lists as already failing stays), then proof of start answer on what done means, end to end. Row
       Running tests at minimum. New failure: fix box added to chain owning the file, `final` resent after.
     - `scout` then `optimise`, only on start answer optimise `yes`: reference/optimise-chains.md, Chains.
     - `clean`: step 6, only when plan holds more than three code chains or run changed queries, schema,
       migrations, models, network calls or proxy config; else close worker runs the
       strip-ai-traces scan on changed files.
     - `close`: step 7.
   Nothing to do lives outside this file.
5. Start every ready chain (all `after:` chains ticked, no shared file with a running one). Report in: tick,
   copy `choices made` and `skipped` lines not `none` under `## Choices` after chain, then start every chain
   now ready. Task found on the way: new box in owning chain (or new chain) only when goal needs it or
   completion level covers it; else under `## Seen, not done`. Ticked box never unticked: repair = new box.
   `lesson written:` path joins `lessons:` of chains not yet out that it names; `deleted` path comes off.
   Report changes a command: lead edits run kit before next chain.
6. `clean` worker, row Rewriting for readability, structure or speed, minimum. Box action
   `Clean per <repo>/drive-project/reference/clean.md, plan <plan>`; `files:` = union of every report's
   `files changed`, tooling paths left out (`.ia/`, `.claude/`, `.cursor/`, `.aider*`, `CLAUDE.md`,
   `CLAUDE.local.md`, any depth). Report says a skill would send a subagent and worker could not: lead adds
   verifier box (prompt `verify-brief.md` of that skill) then fresh clean worker going on from Audit step 7.
7. `close` worker, row Run upkeep. Box action `Close per <repo>/drive-project/reference/close.md`; lead
   pastes in its `Answers:` each `## Seen, not done` line, each `skipped` line under `## Choices` and plan's
   `Issues:` line. `100%` only once every box ticked; lead removes `lead: running` just before last message.

## Fast mode

Mode picked by lead, never asked: goal or user naming *rapide* or *complet* wins; else *rapide* by default;
*complet* only when goal plainly needs several features, a new project, a schema or migration change, or
public release. `Mode:` line in plan, `picked by lead`. Unsure = *rapide*: a goal too big comes back with
`split:` lines and goes on in *complet* (reference/fast-mode.md rule 3). *complet* = Procedure from step 2 as written.

*rapide*: no mapping, run kit, other question (but step 3), review, `final`, `scout`, `optimise` or `clean`
chain.

Answer *rapide*: read reference/fast-mode.md.
