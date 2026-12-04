# Wiring away mode into another agent

`<python>` = full path of Python 3 interpreter, `<repo>` = claude-skills clone, both written in full with
forward slashes.

Claude Code: claude-skills installer adds a `PreToolUse` hook on matcher `AskUserQuestion` and a `Stop` hook,
both running `"<python>" -I "<repo>/away-mode/scripts/away.py" hook`, and `tools/inject.py` adds this skill to
the context of every session and subagent starting while `~/.ia/away.md` exists. Nothing to do by hand.

Codex CLI, Gemini CLI, Qwen Code, OpenCode, any other agent: one line in its instructions file (`AGENTS.md`,
`GEMINI.md`, `QWEN.md`; OpenCode reads `~/.config/opencode/AGENTS.md`, or `~/.claude/CLAUDE.md` when that file
is missing):

```text
Before asking the user anything, and at the start of each task, run python -I "<repo>/away-mode/scripts/away.py" status; when it prints away, the user is gone: follow <repo>/away-mode/SKILL.md and never ask.
```
