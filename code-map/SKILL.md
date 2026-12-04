---
name: code-map
description: Use when finding where something is defined or used, what calls what, mapping an unknown project before reading files, looking for dead code or import cycles, keeping project memory or a second brain, asking "why is this like that", or when graphify or a graphify-out folder is mentioned.
---

# Mapping a project's code

Small local map of any project, 3 files or monorepo: definitions with line numbers, imports, which files mention
which symbol, which docs talk about it, notes kept from earlier sessions. No model call, no network, no
dependency, Python 3 standard library only. Replaces graphify.

`<skill>` = this folder. Every query refreshes map first, reading only files whose size or mtime changed: no build
step to remember.

```
python -I "<skill>/scripts/code_map.py" build [--root DIR] [--scope SUBDIR]
python -I "<skill>/scripts/code_map.py" report
python -I "<skill>/scripts/code_map.py" find <words...> [--budget N]
python -I "<skill>/scripts/code_map.py" explain <name or file>
python -I "<skill>/scripts/code_map.py" path <a> <b>
python -I "<skill>/scripts/code_map.py" unused
python -I "<skill>/scripts/code_map.py" note "<fact>" [--about <symbol or file>...]
python -I "<skill>/scripts/code_map.py" note --drop <id>
python -I "<skill>/scripts/code_map.py" notes [--stale]
```

Run inside project, or pass `--root`. Root = git top level, else folder given. Flags in `--help`.

Prints:

- `build`: files, symbols, edges, languages, changed files read, time. Forces refresh.
- `report`: biggest files, most referenced symbols (hubs), import cycles, folders, dead code. Writes `report.md`.
- `find`: matching notes first, then `path:line kind name` for symbols, files, doc headings matching words
  (camelCase, snake_case split), with who references each. Cut at budget (about 6000 characters).
- `explain`: where defined, what file uses, who references it, import neighbours, docs mentioning it, its notes.
  Accepts file path.
- `path`: shortest chain of references and imports between two symbols or files.
- `unused`: symbols no code file mentions: dead code candidates. Doc mention does not count.
- `note`: saves one fact, gives its id. `--about` ties it to symbols or files, which must exist in map.
- `notes`: every note with id, `stale` on those whose files changed since. `--stale` keeps only those.

## When to use it

|Situation|Use|
|---|---|
|Starting any work on a project|`find` on topic, `explain` on what you will touch|
|Unknown project, about to open files one by one|`report`, then `find`|
|Who calls or uses X, what breaks if X changes|`explain X`|
|How A reaches B|`path A B`|
|Cleanup, import cycles, dead code|`report`, `unused`|
|"Why is this like that", what was tried before|`find` on topic, `notes`|
|Tiny project, one exact string to locate|grep is enough|

Map beats grep on callers, cycles, unused code, unknown projects. Does not replace reading: take lines it gives,
open only those files.

## Notes: the project's memory

Notes keep what code does not show, so next session does not learn it again.

Before any work: `find` on topic, `explain` on each symbol or file you will change; both print tied notes and docs.
Note marked `stale` predates its file's last change: check against code, then rewrite as new note or drop it.

Write a note on a fact code does not show (why it is so, a trap, where a flow lives), after a failed attempt
followed by one that worked (both), and after a decision. One fact per note, one or two sentences, `--about` its
symbols or files so `explain` finds it. Never note what reading code tells at once.

```
python -I "<skill>/scripts/code_map.py" note "retry loop stays: the API drops 1 call in 50" --about fetch_all
```

## Limits

What map cannot tell:

1. Reference = whole identifier token. Same-name symbols not told apart; names under 3 characters, very common
   names or names defined in more than 4 files not linked.
2. Python parsed with `ast`. JS, TS, Go, Rust, Java, Kotlin, C#, C and C++, PHP, Ruby, Swift, Lua, Luau and shell
   use line patterns. Markdown gives heading nodes; words in backticks, code blocks and code-looking words
   (`snake_case`, `camelCase`, `name(`) matching a symbol link doc to it. Other text files: file node only.
3. `unused` = candidate list: entry points, tests, dunder names, index files skipped; names reached by reflection
   or from outside project still show up.
4. File edited in this run: read it directly; map refreshes on next query, not live.
5. Files over 1 MB, binaries and `.ia/` left out.

## Storage

Map in `<root>/.ia/code-map/` (`map.json`, `report.md`), notes in `notes.json` next to it. Committed
with rest of `.ia/` in private repository only (github-access), never in public one.
Rebuilds never touch `notes.json`: delete `map.json` to force full rebuild, keeping notes. Note id never reused
after `--drop`.
