# clean-commits

A skill and a command for Claude Code that make clean commits in any repository. To install it, see `INSTALL.md` at the root of the repository.

## /commit

Type `/commit` when the work is ready. Claude only takes the files it created, changed or deleted itself during the session. If other files have changed, it asks a single question: leave them, include them, or pick one by one. It then sorts the changes by intention, one commit each, and pushes the branch. `/commit the cart` limits it to what touches the cart.

The message follows the history: the language of the repository, and the `feat(scope): ...` form only if the repository uses it. With no history, the language comes from your instructions, the README or the code; it is asked only when nothing tells. Before the commits, the project's lint and type check scripts run once: an error in the files being committed blocks, an error elsewhere is only reported.

## The push

If the `CLAUDE_SKILLS_ACCOUNTS` variable points to an accounts tool, the GitHub push goes through it. If it names a file that does not exist, the push is refused until the path is fixed. Without the variable it is a plain `git push` with your own credentials, never opening a login window. A refused push is never forced.

## Called by another skill

clean-code calls clean-commits at the end of each step with the exact list of files: no question, no push. The closing box of drive-project hands over its files the same way, then pushes.

## What never goes through

No AI tool signature in a message (Claude, Codex, Copilot, Cursor, Gemini, Jules, Devin, Aider): it is refused, and removed if it is lingering in a commit that has not been pushed yet. In a commit already pushed, Claude reports it and rewrites nothing. Secret files, build output and the `.claude/` folder never go out. The `.ia/` folder stays out of public repositories, but in a private one it is always committed and pushed: the push is refused while it holds unsaved files. No `git add .`, `--no-verify`, forced push or stash of another session's work.

## The folder

`SKILL.md` holds the procedure. `scripts`: `state.py` reads the state, `scrub.py` removes attribution from unpushed commits, `checks.py` runs the quick checks, `commit.py` checks then commits, `push.py` pushes. `commands` holds `/commit`.
