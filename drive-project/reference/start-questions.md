# Start questions that apply

Procedure step 3 of `SKILL.md`. Lead decides each point below from repo and goal, writes its choice in answers,
and asks only when nothing tells; asked boxes put lead's recommendation first.

- New project (goal asks one, or `Branch:` says `no repository`): folder = mapping's; commit language from
  user's instructions (`CLAUDE.md`) or goal's language. First box creates folder, runs `git init`.
- `Uncommitted:` lists goal's files: they look like another session's unfinished work -> new worktree (first
  box makes it through using-git-worktrees, later briefs give its path as `<project>`); they look like the
  start of this goal -> include those changes.
- `Branch:` = default branch: history shows branches or pull requests -> new branch named after goal, made by
  first box; work committed straight on default branch -> stay.
- Each sign-in only a human can type (`Edges:`): always asked, sign in now (recommended) or prove without it.
  Sign in now: a worker runs browser-bidi's `launch.py --port <p> --login --visible --url <page>`, one more
  question box asks user to answer once signed in. Chains using port `<p>` never run beside each other.
