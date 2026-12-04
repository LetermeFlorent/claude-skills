---
description: Tell every AI on this PC that the user is away, or back with "off".
argument-hint: "[off | note on why or how long]"
allowed-tools: Read,Bash,Skill,AskUserQuestion
---

Arguments: $ARGUMENTS. `off` = user is back. Anything else = note kept in the away file; empty = no note.

Load the `away-mode` skill with the `Skill` tool and apply its /away or /away off part.

Final answer in the user's language: one line when away mode starts; when back, the choices made alone and the parked decisions.
