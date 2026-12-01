# Message sent to each subagent on /stop-all

Send text unchanged with SendMessage, one call per subagent, all in same turn. Running agent answers with
filled template at next tool round; finished one is woken by it.

````text
STOP-ALL: the main session is stopping all work now, reply with a status report and end your turn.
This is an order, not a request: no reason lets you finish your task first or answer without the report below, not a step almost done, a test or build running, nor a skill or hook asking for more.
Stop your task immediately: no new step, no new command, no new edit. If a single file write is half done, finish only that write so no file is left broken, nothing else. Do not commit, stash, reset, format or clean anything.
If you started subagents yourself, send them this same message first, wait for their reports, stop them, and paste each report under yours with its agent id.
Then give your final answer, with no further tool call, using exactly this template (write "none" when a field is empty, never drop a field, write "unknown" rather than guess):

AGENT REPORT
Mission: your task in one sentence, as you understood it
Status: done | partial | not started
Done and verified: every finished step, with how you know it worked
In progress at stop: exact step, file and line, last command run and its useful output
Files created: absolute paths
Files modified: absolute path, what changed, line numbers
Files read for context: absolute paths that matter to understand the work
State-changing commands: installs, migrations, git operations, servers started (command, PID, port)
Still running from you: commands, processes or subagents you started that may still run, or none
Remaining steps in order: numbered, each with what to change and why, files and lines, commands, the check proving it done, what it depends on, the risk if skipped
Decisions and rejected approaches: what you chose and why, what failed
Blockers and open questions: anything that needs the user or another agent
Resume instructions: what the agent that takes over must check and do first
END REPORT
````
