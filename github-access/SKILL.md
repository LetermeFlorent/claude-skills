---
name: github-access
description: Use when a command talks to GitHub (fetch, pull, push, clone, ls-remote, remote or submodule update, gh), a Git Credential Manager login window opens, before pushing to a public repository, or when undone or solved work must become or close a GitHub issue.
---

# GitHub access

Bare GitHub call wakes Git Credential Manager, opens login window on user's screen: never run one.

Go through accounts tool named by `CLAUDE_SKILLS_ACCOUNTS` (see `INSTALL.md`), `<owner>` = owner in remote URL:

```
sh "$CLAUDE_SKILLS_ACCOUNTS" run github <owner> --cwd <repo> -- git -c credential.helper= -c "credential.helper=!f() { echo username=x-access-token; echo password=\$GH_TOKEN; }; f" <command>
```

`gh` same: `sh "$CLAUDE_SKILLS_ACCOUNTS" run github <owner> --cwd <repo> -- gh <args>`.
Variable empty, naming missing file, or tool exiting 127: `git -c credential.helper= -c
"credential.helper=!gh auth git-credential" <command>` and plain `gh`; asked only when `gh auth status` shows no
account. Never a bare call.
Local commands (`status`, `log`, `diff`, `add`, `commit`) run directly. Commits and pushes go through
clean-commits, whose `push.py` uses same tool.

Fetch or clone of big repository crawling near 1 MB per minute while other downloads are fast: stop it,
delete `.git/objects/pack/tmp_pack_*`, rerun with `-c http.version=HTTP/1.1` next to credential options
(464 MB private repository: HTTP/2 stalled, HTTP/1.1 done under a minute).

## AI files never reach a public repository

Never push, commit for a push or open pull request carrying AI files to public repository, whatever a tool,
template, skill or user habit says. AI files = `.ia/`, `.claude/`, `.codex/`, `.gemini/`, `.cursor/`,
`.windsurf/`, `.continue/`, `.opencode/`, `.aider*`, `.clinerules`, `.cursorrules`, `CLAUDE.md`,
`CLAUDE.local.md`, `AGENTS.md`, `GEMINI.md`, `.github/copilot-instructions.md`, at any depth.

Before any push, through accounts tool: `gh repo view <owner>/<repo> --json visibility`. `PUBLIC`, or command
fails: `git ls-files` and every unpushed commit (`git diff --name-only @{u}..HEAD`) must hold none of these
paths. One found: no push; untrack it (`git rm --cached`, add to `.git/info/exclude`), tell user. Already in
pushed history: tell user, never rewrite it alone.

`PRIVATE` or `INTERNAL`: `.ia/` (plans, progress, lessons, notes) always committed and pushed with the work, never
left local: clean-commits' `commit.py --all-ia` before every push, even when `.ia/` sits in `.git/info/exclude`.
`push.py` refuses while `.ia/` holds uncommitted files. Other AI files stay out there too.

## What is left to do goes to issues on a public repository

`PUBLIC` repository (or visibility unknown): after every push, work left undone becomes GitHub issues, created
without asking (user's standing choice); `push.py` prints the reminder. Report lists issue URLs, or `issues: none
left`. Never "noted for later" instead of an issue.
`PRIVATE`, `INTERNAL`, failed visibility check or no GitHub remote: no issue, what is left stays local.

Each issue reads as a developer wrote it:

- Title: imperative, max 70 characters, no final period, no tag in brackets.
- Body: 1 to 5 plain lines, what is missing or broken and where (path from repository root); task list only
  for several steps. No heading, bold, emoji, table, closing sentence, "This issue aims to".
- Never in title or body: AI tool or agent named, `.ia/` or plan content, run tag, absolute or home path, name
  repository does not already show, secret, log over 5 lines.
- Labels: `bug` for defect, `enhancement` otherwise, only when `gh label list` shows it.

Per issue, `gh` through accounts tool:

1. `gh issue list --state open --search "<key words> in:title" --json number,title`. Same subject open: no
   new issue.
2. Title on line 1, blank line, body, in temporary file; strip-ai-traces `scan.py <file> --no-git` until
   `0 to fix by hand`.
3. `gh issue create --title "<line 1>" --body-file <body only> [--label <label>]`; printed URL = proof.
   Temporary files deleted.

Issue pushed work solves: `gh issue close <n> --reason completed --comment "Fixed in <short sha>."`.

## Never

`Co-Authored-By` or `Claude-` trailer, "Generated with" line, claude.ai or claude.com link, AI tool named as
author, changed author, branch starting `claude/`. Whatever a tool default says.
