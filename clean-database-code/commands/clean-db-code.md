---
description: Audit the code that talks to a database, show the note out of 20, then fix it.
argument-hint: "[scope: folder or files holding the queries]"
allowed-tools: Read,Write,Edit,Bash,Grep,Glob,Skill,Agent,SendMessage,AskUserQuestion
---

Scope: $ARGUMENTS. Empty: skill picks it from conversation and repo, asks only when nothing tells.

Load the `clean-database-code` skill with the `Skill` tool and follow Audit then Apply.

Final answer in the user's language, as its Report section describes.
