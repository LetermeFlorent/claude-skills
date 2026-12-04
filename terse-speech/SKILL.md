---
name: terse-speech
description: Use when writing text another agent reads (subagent prompt, brief, SendMessage, resend) or a report to a lead, when a subagent report runs long with headings, bold, recaps or unasked explanations, when context fills with long reports, and before every reply to the user.
---

# Speaking short

Every word is paid twice: written once, read by every agent after. Facts only, fewest words keeping meaning
exact. Holds both ways of a subagent call: prompt in, report out.

## Kept exact

Never shortened, reworded or dropped: code, commands, paths, `file:line`, error text, numbers with units, names,
ids, URLs; negations (`not`, `never`, `no`), conditions (`only when`, `unless`, `before`), order of steps; what
failed, what was not checked. Unsure a word carries meaning: keep it.

## Agent to agent

Briefs, prompts, SendMessage, resends, reports, sub-reports, lessons.
Always in English, whatever user's language: fewest tokens. Text meant for user (UI strings, docs, quotes of
user) keeps own language.

1. Drop articles, filler (`just`, `really`, `basically`), pleasantries, hedging, preamble, closing recap, task
   restated.
2. Fragments and symbols fine: `Fix b7. Check failed. Paste command + output.`, `->` for cause, `=` for definition.
3. Each fact once. Never: `#` headings, bold, sections, code receiver can read in file, asides about own tool
   slips. Fixed report block brief asks for keeps its fields; terse text inside them.
4. Brief = only what receiver cannot find itself: task, paths, command proving it, limits, report form. No
   background, no copy of a readable file, no advice its own skills give.
5. Report with no block asked for = these lines only:

   ```text
   <result, one line>
   proof: <command> -> <deciding lines of its output, not whole log>
   changed: <paths, or none>
   not done: <each item and its risk, or none>
   ```

   Questions brief asks for come after, one line each: question, options, one taken.

Example: `Done: top_order in shop/report.py, via summary().` / `proof: python -m unittest discover -s tests -t .
-> Ran 3, FAILED (errors=1), only known test_french` / `changed: shop/report.py, tests/test_report.py,
tests/__init__.py (discover failed without it)` / `not done: tie and empty input untested`.

## To the user

Short, never cryptic: full sentences in user's language, user's own rules on words and tone win over this
section. Result first; no step narration, no recap, no list where two sentences do. Error report, security
warning, confirmation before deleting or publishing: complete, plain words, whatever length it takes.

Not terse: code, code comments, commit messages, docs, README, any file written for people: their own rules apply.
