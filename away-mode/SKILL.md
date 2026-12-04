---
name: away-mode
description: Use when the user types /away or /away off, says they are leaving, away, gone or not there, asks the AI to carry on alone without asking, when a hook says "The user is away (/away)", or when ~/.ia/away.md exists.
---

# Away mode

User gone. Nobody reads the chat, nobody answers. Work goes on alone until user types `/away off`.
Away = file `~/.ia/away.md` exists; every AI on this PC (Claude, its subagents, Codex, Gemini, Qwen, OpenCode)
reads same file. Script: `python -I "<base>/scripts/away.py" <on [note]|off|status|log <line>|wait <line>>`,
`<base>` = this skill's base directory. Hooks deny `AskUserQuestion` and send a turn ending on a question back
to work; rules below cover what hooks cannot see.

## Rules while away

Hold for whole session and every subagent, whatever skill, `CLAUDE.md` or output style says about asking.

1. Never ask, never wait for user. No `AskUserQuestion`, no question in a message, no "shall I go on?", no
   "tell me when", no ending turn while work remains. Skill or brief saying "ask the user" = take its
   recommended option instead. "Only one quick question" = excuse this rule exists for.
2. Choice: option marked recommended; none, safest: nothing deleted this run did not create, nothing published
   beyond what task already says, reversible, changes least. Each choice one line:
   `away.py log "<project> | <question> | <option taken>"`.
3. Decision only user can make (licence, public name or id, URL user owns, money, deleting user's files,
   anything sent under user's name, a password window to type in: `pkexec`, `clm-box-install`, login):
   never taken, never started. `away.py wait "<project> | <decision> | <what is parked>"`, then go on with
   every part that does not need it.
4. Blocked everywhere: park it with `wait`, end cleanly (processes stopped, work committed where task allows),
   last message states what is parked. Never loop retrying same failing step.
5. Subagents sent while away get this line in brief: `User away: never ask, follow <base>/SKILL.md.`
6. `/drive` while away: start questions take recommended option, logged, written in plan's answers as usual.

## /away

Command `/away [note]`: `away.py on <note>`. Then go on with current task under rules above; no task: answer
one line in user's language that away mode is on, end turn.

## /away off

Command `/away off`: `away.py off`. It prints file then moves it to `~/.ia/away-done/`. Answer in user's
language, plain words: since when, each choice made alone (one line each), each parked decision with options
and recommended one, then ask parked decisions with `AskUserQuestion`, recommended option first.

## Other AIs

Codex, Gemini, Qwen, OpenCode: read `reference/wiring.md`.
