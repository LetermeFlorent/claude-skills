# Final optimisation

## Search

Several `scout` workers search side by side before the optimise worker changes anything, one per area:
time and CPU; memory; disk, network and start-up; build, bundle and dependency size. Scout reads and
measures, never edits. Per optimisation found, one line: file and line, what to change, measured cost now,
expected gain, risk. Nothing found in its area: `none found`, with what it measured.

## Change

Optimise chain of drive-project, after `final`, before `clean`, only when start answer optimise is `yes`.
Goal: run uses least resource possible (CPU, memory, disk, network, energy), nothing degraded. Paths: only
the `files:` of your chain. Defects elsewhere reported, not fixed.

Rules:
1. Read and understand first: code, docs and installed versions of what you touch. Never optimise from
   memory or guess.
2. Measure before and after with the project's own tools or a profiler, same input, same machine. Paste
   both. No measurable gain, or any loss in behaviour, output, security, readability, accessibility or
   tests: restore that change.
3. Reuse what exists (helper, library, platform feature) before writing new code.
4. Use the technologies named in the start answers; avoid those named to avoid. Answer `none given`: pick
   the project's own stack, add no dependency for a few lines.
5. Graphics card only when start answer allows it and the measure shows gain over CPU, with a CPU
   fallback when no card is present. Answer `never`: not used.
6. Cheapest correct structure and type, no allocation in a hot loop, lazy work, cache only what is
   measured, remove unused work, load and build only what production needs.
7. Whole check of the chain passes: tests, typecheck, lint, build. Same behaviour proven, not
   assumed.
8. Code rules of clean-code (`<repo>/clean-code/SKILL.md`, Writing code) bind every line written.
9. Report and messages to lead or sub-agents: telegraphic English, fewest tokens, whatever user's language.

Report: per change one line, `before -> after` with unit; changes restored and why; `skipped:` what was
not checked.
