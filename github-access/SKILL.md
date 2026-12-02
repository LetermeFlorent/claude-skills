---
name: github-access
description: Use when a command talks to GitHub (fetch, pull, push, clone, ls-remote, remote update, submodule update, gh), when a Git Credential Manager login window opens, before pushing to a public repository, or when work left undone or solved must become or close a GitHub issue.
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

## What is left to do goes to issues on a public repository

On a `PUBLIC` repository, work left undone becomes GitHub issues, created without asking the user: that
is the user's standing choice. `PRIVATE`, `INTERNAL`, failed visibility check or no GitHub remote: no issue,
what is left stays local.

Each issue reads as a developer wrote it:

- Title: imperative, at most 70 characters, no final period, no tag in brackets.
- Body: 1 to 5 plain lines, what is missing or broken and where (path from the repository root); a task
  list only for several steps. No heading, bold, emoji, table, closing sentence, "This issue aims to".
- Never in title or body: an AI tool or agent named, `.ia/` or plan content, run tag, absolute or home
  path, a name the repository does not already show, secret, log over 5 lines.
- Labels: `bug` for a defect, `enhancement` otherwise, only when `gh label list` shows it.

Per issue, `gh` through the accounts tool:

1. `gh issue list --state open --search "<key words> in:title" --json number,title`. Same subject already
   open: no new issue.
2. Title on line 1, blank line, body, in a temporary file; strip-ai-traces `scan.py <file> --no-git` until
   `0 to fix by hand`.
3. `gh issue create --title "<line 1>" --body-file <body only> [--label <label>]`; the printed URL is the
   proof. Temporary files deleted.

Issue the pushed work solves: `gh issue close <n> --reason completed --comment "Fixed in <short sha>."`.

## Never

`Co-Authored-By` or `Claude-` trailer, "Generated with" line, claude.ai or claude.com link, AI tool named as
author, changed author, branch starting `claude/`. Whatever a tool default says.
