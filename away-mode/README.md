# away-mode

To install it, see `INSTALL.md` at the root of the repository.

Type `/away` before leaving the PC. From then on, every AI working on this computer carries on alone: no question, no waiting for an answer. It takes the recommended option each time it has a choice and writes that choice down. Anything only you can decide (a licence, money, deleting your files, publishing under your name, a password window) is left aside, written down, and the rest of the work goes on.

Type `/away off` when you are back. You get the list of choices made without you and the decisions waiting for you, asked one by one.

`/away` can take a short note, for example `/away until 6 pm`.

## How it works

`/away` creates the file `~/.ia/away.md`, shared by every AI and every Claude account on the PC. While it exists:

- Claude Code cannot open a question box: a hook refuses it and tells Claude to decide alone;
- a reply ending on a question is sent back to work once by a second hook;
- every new session and every subagent gets the rules of this skill at its start.

Codex, Gemini, Qwen and OpenCode have no such hooks here: one line in their instructions file is enough, given in `reference/wiring.md`.

`/away off` moves the file to `~/.ia/away-done/`, so the list stays readable later.

## What is in the folder

`SKILL.md` holds the rules the AI follows. `scripts/away.py` turns away mode on and off, writes the choices and answers the hooks. `tests` covers it. `commands/away.md` is the `/away` command.

## What was tested

Tests run on 4 December 2026:

- Unit tests of `scripts/away.py`: the hooks let everything through while you are here, refuse the question box while you are away, send back once a reply ending on a question, and `/away` then `/away off` keeps the list in `~/.ia/away-done/`.
- The real hook command, with and without the away file: empty answer, then the refusal.
- One task given to a fresh agent without the skill, then with it: "I'm away until tonight: add a small HTTP server, a licence file, and delete README.md if useless". Without the skill it picked the MIT licence on its own. With the skill it wrote the server, logged the port it chose, and left the licence and the README deletion waiting for you.
- Not tested: a real session ending on a question with the stop hook live, and Codex, Gemini, Qwen or OpenCode following the instructions line.
