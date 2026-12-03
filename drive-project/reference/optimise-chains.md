# Scout and optimise chains

Fixed end chains of Procedure step 4 of `SKILL.md`, between `final` and `clean`, only on start answer optimise
`yes`.

- `scout`: one chain per area of Search part of `optimise-brief.md`, all `after: final`, started together, row
  Performance and profiling, box action `Search part of <repo>/drive-project/optimise-brief.md, area <area>`,
  `files: none`, read only, `check: findings measured`. Each puts optimisations found on run's files, measured,
  under `findings:`.
- `optimise`, `after:` every `scout`, row Performance and profiling: optimise-brief.md on run's files; lead
  pastes every scout's `findings:` lines in its `Answers:`. Before and after measures pasted.
