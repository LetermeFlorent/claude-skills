# Clean box, conditional parts

Procedure step 6 of `SKILL.md`.

## Database

Sub-step 3, only when a file of run holds SQL, a schema, a migration or a database model:
`python -I <repo>/clean-database-code/scripts/measure.py <file> ...` and
`python -I <repo>/clean-database-architecture/scripts/measure.py <file> ...`, once each, on files still
existing. Candidates on those files become steps of that skill in caller mode under limits of sub-step 2, which
replace its rule 1 (no `score.py`); its other "Rules that never bend for a database" hold, data deletion goes
under `Left as is`. No candidate: nothing more.
