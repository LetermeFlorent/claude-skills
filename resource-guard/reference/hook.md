# What the hook reads and lets through


Hook runs before every shell call, so light command costs one Python start, nothing else: no sampling, no
output, exit 0. Reads command from `tool_input.command` (string, or list where leading `bash -lc` style wrapper
is dropped), `tool_input.cmd` or top-level `command`. Heredoc bodies and quoted text after `-m`, `--message`,
`--grep`, `-e`, `--regexp`, `rg` or `grep` are not read as commands, so commit messages and search patterns
never wait. Command calling `resource-guard/scripts/guard.py` is never held (word `resource-guard` elsewhere
does not count), so chain heavy command after `guard.py wait` with `&&`, never `;`. Light skill scripts run
through Python are not held either: browser-bidi's `bidi.py`, clean-code's `findings.py`, `score.py`,
`plan_check.py` and `measure.py`, strip-ai-traces' `scan.py`, clean-commits' `state.py`, progress-board's
`server.py`, stop-resume-agents' `agent_digest.py`, `resume_file.py` and `resume_check.py`, and
limited-run's `run.py list` and `run.py stop`. `run.py start` always held; heavy command chained after light
script still waits.
