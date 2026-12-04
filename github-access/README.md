# github-access

A skill for Claude Code that reaches GitHub without opening a login window, and keeps AI files out of public repositories. To install it, see `INSTALL.md` at the root of the repository.

## What it does

Four rules, every time Claude Code talks to GitHub.

- Every GitHub command (fetch, pull, push, clone, `gh`) goes through the accounts tool named by `CLAUDE_SKILLS_ACCOUNTS`, so the token comes from there and no Git Credential Manager window pops up.
- Before a push to a public repository, it checks that no AI file is tracked or about to be pushed: `.ia/`, `.claude/`, `CLAUDE.md`, `AGENTS.md` and the like. One found, nothing is pushed and you are told. In a private repository the `.ia/` folder (plans, progress, notes) is always pushed with the work. In a public one, work left undone becomes GitHub issues after each push.
- On a public repository, what is left to do becomes GitHub issues, written like a developer would: a short title, a few plain lines, no AI wording, no local path. An issue that already exists is not opened twice, and one the pushed work solves gets closed. Private repositories get no issues.
- No AI tool is ever named as author or co-author.

## Not tested yet

No test run was made with this version.
