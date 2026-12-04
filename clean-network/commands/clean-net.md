---
description: Audit the network side of a project, show the note out of 20, then fix it.
argument-hint: "[scope: folder or files holding the calls and the server config]"
allowed-tools: Read,Write,Edit,Bash,Grep,Glob,Skill,Agent,SendMessage,AskUserQuestion
---

Scope: $ARGUMENTS. Empty: skill picks it from conversation and repo, asks only when nothing tells.

Load the `clean-network` skill with the `Skill` tool and follow Audit then Apply.

Final answer in the user's language, as its Report section describes.
