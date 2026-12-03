# Scoring

`score.py` starts from 100, deducts only for confirmed findings, no limit per rule, no floor:

| Rule | Deduction |
|---|---|
| 0 | the points of each finding, 2.5 to 15 |
| 1 | share of code files over the limit: 2.5 up to 10 %, then 12.5 more per 30 % (15 at 40 %, 40 at 100 %) |
| 14, 15, 18 | 10 times the share of files carrying the defect |
| 12 | 5 per finding |
| 2, 5, 9, 10, 11 | 2.5 per finding |
| 3, 4, 6, 7, 8, 13, 16, 17, 19 | 1 per finding |

Caps hold note down, lowest wins: `secret` 25, `build` 40, `swallowed`, `test-in-prod` and `attribution` 50.
Note rounded down to whole point: any deduction keeps it under 100.
