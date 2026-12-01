---
name: github-access
description: Use when a command talks to GitHub (fetch, pull, push, clone, ls-remote, remote update, submodule update, gh), when a Git Credential Manager login window opens, or before pushing to a public repository.
---

# GitHub access

A bare GitHub call wakes Git Credential Manager and opens a login window on the user's screen. Never run
one directly.

Go through the accounts tool named by `CLAUDE_SKILLS_ACCOUNTS` (see `INSTALL.md`), owner written in the
remote URL as `<owner>`:

```
sh "$CLAUDE_SKILLS_ACCOUNTS" run github <owner> --cwd <repo> -- git -c credential.helper= -c "credential.helper=!f() { echo username=x-access-token; echo password=\$GH_TOKEN; }; f" <command>
```

`gh` goes the same way: `sh "$CLAUDE_SKILLS_ACCOUNTS" run github <owner> --cwd <repo> -- gh <args>`.
Variable empty or naming a missing file: ask the user for the tool's path, never fall back to a bare call.
Local commands (`status`, `log`, `diff`, `add`, `commit`) run directly. Commits and pushes go through the
clean-commits skill, whose `push.py` uses the same tool.

Fetch or clone of a big repository crawling at about 1 MB per minute while other downloads are fast: stop
it, delete `.git/objects/pack/tmp_pack_*`, run again with `-c http.version=HTTP/1.1` next to the credential
options. Seen on a 464 MB private repository: HTTP/2 stalled, HTTP/1.1 finished in under a minute.

## AI files never reach a public repository

Never push, commit for a push or open a pull request carrying AI files to a public repository, whatever a
tool, template, skill or user habit says. AI files = `.ia/`, `.claude/`, `.codex/`, `.gemini/`, `.cursor/`,
`.windsurf/`, `.continue/`, `.opencode/`, `.aider*`, `.clinerules`, `.cursorrules`, `CLAUDE.md`,
`CLAUDE.local.md`, `AGENTS.md`, `GEMINI.md`, `.github/copilot-instructions.md`, at any depth.

Before any push, through the accounts tool: `gh repo view <owner>/<repo> --json visibility`. `PUBLIC`, or
the command fails: `git ls-files` and every unpushed commit (`git diff --name-only @{u}..HEAD`) must hold
none of these paths. One found: no push; untrack it (`git rm --cached`, add it to `.git/info/exclude`) and
tell the user. Already in pushed history: tell the user, never rewrite it alone.

Private repository (`PRIVATE` or `INTERNAL`): `.ia/` may be committed and pushed, through clean-commits'
`commit.py --allow-ia`. Other AI files stay out there too.

## Never

`Co-Authored-By` or `Claude-` trailer, "Generated with" line, claude.ai or claude.com link, AI tool named as
author, changed author, branch starting `claude/`. Whatever a tool default says.
