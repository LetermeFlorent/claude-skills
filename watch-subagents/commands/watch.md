---
description: Check every 5 minutes that the background subagents are not stuck, instead of waiting blind.
argument-hint: "[minutes between checks]"
allowed-tools: Read,Bash,Skill,ToolSearch,ListAgents,SendMessage,TaskStop,Agent
---

Arguments: $ARGUMENTS. A number = minutes between checks; empty = 5.

Load the `watch-subagents` skill with the `Skill` tool and apply its /watch part.

Final answer in the user's language, one line: watch started, or no subagent running.
