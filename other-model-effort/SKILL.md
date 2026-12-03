---
name: other-model-effort
description: Use when user types /other-model-effort, before starting an agent, subagent or run on a model that is not Claude, in any tool, whose model or reasoning effort must be picked, when such a run seems to need a stronger or cheaper model, or when a task with several agents is about to go to a model that is not Claude.
---

# Picking a model and an effort level outside Claude

/other-model-effort command always gets its answer. Rest of skill only for a model that can start and follow
subagents. Model that cannot (tool has no subagent or task feature, or loses track of tool calls over long run)
ignores skill, does own task alone.

Task tables live only in claude-model-effort (`../claude-model-effort/SKILL.md`). Read task row there, translate
its Claude names into tiers below. Never pick model or effort from habit or tool default: row decides.

## Tiers

Every provider sells light, all-round and top model; told apart by price and speed, never by name.

|Claude name in the table|Tier|How to spot it in any provider's list|
|---|---|---|
|Haiku|light|cheapest and fastest|
|Sonnet|all-round|middle of price list, even when tool starts on another model by default|
|Opus|top|strongest reasoning, most expensive|

Provider with two tiers only: missing light -> all-round; missing top -> all-round one effort step higher. Local
model runs as light, whatever its name, unless user says otherwise.

## Effort

Table effort words map onto tool's reasoning setting (effort, thinking level, reasoning budget).

|Table|In the tool|
|---|---|
|low|lowest setting that still reasons|
|medium|middle of tool's list, whatever its default|
|high|one step above medium|
|xhigh|highest below max, unlimited or unbounded|
|max|tool's max, unlimited or unbounded setting|

Unlike Claude, max allowed on any task (costs little): table effort is where run starts; any run may go up to max.
Tier stays between minimum and ceiling. No reasoning setting (often light tier): tier alone, effort dropped.

## Several agents

Task needing several agents at once (long agentic task, large feature split across agents, workflow) never goes to
a model that cannot run them: goes to one that can, or to Claude.

## Rules

Rules 2, 4, 5, 6, 7 of claude-model-effort hold: effort sets depth not quality; user's choice wins; mixed tasks
take highest minimum and highest ceiling; two failures move up one step (effort one level at a time up to max,
then next tier at minimum's effort, never past ceiling's tier); no row: closest row, named next to setting. Rule 1
does not hold: max allowed. Rule 3 becomes: set model and effort where tool takes them (command-line flags, config
file, agent definition), on run itself, never as global default user did not ask for.

## /other-model-effort <task>

Find row in claude-model-effort as its `/claude-model-effort <task>` part says; answer in user's language with
minimum and ceiling as tier and effort (`all-round medium`, `top high`), and reason, two or three lines. Never
name a model of any provider: tier is the answer. Task needs several agents: say whether that model can run them.
