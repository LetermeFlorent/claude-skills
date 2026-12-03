# Extending

New module in `scripts/checks/files/` (per file) or `scripts/checks/project/` (whole scope) whose
`check(files, root, config)` returns `(findings, stats)` joins measure; `config["project_files"]` holds every
project file. Tests: `python -I -B -m unittest discover -s tests -p "test_*.py"` from this folder.
