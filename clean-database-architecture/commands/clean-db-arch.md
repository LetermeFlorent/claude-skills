---
description: Audit a database schema and its migrations, show the note out of 20, then fix it through new migrations.
argument-hint: "[scope: folder holding the schema, migrations or models]"
allowed-tools: Read,Write,Edit,Bash,Grep,Glob,Skill,Agent,SendMessage,AskUserQuestion
---

Scope: $ARGUMENTS. Empty: skill picks it from conversation and repo, asks only when nothing tells.

Load the `clean-database-architecture` skill with the `Skill` tool and follow Audit then Apply.

Final answer in the user's language, as its Report section describes.
