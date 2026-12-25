# Recount of the second code, round 2 (stage A, part B1) and check of stage B's rates

Subagent "recount_second" (Claude Opus 5.6), 24 December 2026. First form 07:33 JST. This file is kept current; what is open is said in "State".

## State

- Done: the reader (`hread.py`), its tests, the recount of all rows of stage A and of part B1.
- Open: comparison with the driver's results, check of the rows, the noise, parts B2 and B3, final table.

## 1. The recount's file, fixed before the comparison

- `recount_second.json`, SHA-256 `4bf716fdc69f52423e8eecba8ce95aec29c56134001cbcb5f7aa65508b72eb51`, written 2026-12-24 07:32:57 JST, into this report 07:33 JST.
- At that time these files of `second` had not been opened: `result_second.json`, `stageB_second.json`, `REPORT.md`, `REPORT_B.md`, the files `rows\choice_*.json` and `b_rows\choice_*.json`, and the reading part of `drive3.py` (from line 166 on).
- Seen before: `ROWS.md` and `ROWS_B.md`, which I was told to start with. They name the clocks of the test rows, so I knew the driver's own choices.

## 2. What the recount found (from `recount_A.log`, `recount_B1.log`)

| set | chosen clock | nominal clock | read end at the nominal clock | wave for unequal bits | F SUM / CARRY / OR, tuning | wrong of 1,024, noise x 1 | F, test rows | wrong of 1,024, noise x 2 | works |
|---|---|---|---|---|---|---|---|---|---|
| M220-M-85 | 0.140 | 0.140 | 42.864 | 0.1361 | 7.52 / 7.61 / 7.64 | 0 / 0 / 0 | 7.56 / 7.60 / 7.62 | 0 / 0 / 0 | yes |
| MC2-M-85 | 0.150 | 0.130 | 42.864 | 0.2312 | 13.92 / 13.40 / 13.45 | 0 / 0 / 0 | 13.50 / 12.93 / 12.98 | 0 / 0 / 0 | yes |
| M220-G-85 | 0.140 | 0.140 | 42.864 | 0.2508 | 15.29 / 13.38 / 13.39 | 0 / 0 / 0 | 14.09 / 13.39 / 13.40 | 0 / 0 / 0 | yes |
| MC2-G-85 | 0.190 | 0.190 | 42.864 | 0.3220 | 25.29 / 20.74 / 20.75 | 0 / 0 / 0 | 22.28 / 21.89 / 21.91 | 0 / 0 / 0 | yes |
| A85-G-85 | 0.185 | 0.185 | 38.864 | 0.6123 | 37.23 / 38.82 / 38.92 | 0 / 0 / 0 | 36.48 / 34.15 / 34.23 | 0 / 0 / 0 | yes |
| A40-G-40 | 0.255 | 0.255 | 38.864 | 0.4186 | 24.64 / 26.04 / 26.11 | 0 / 0 / 0 | 24.40 / 23.55 / 23.61 | 0 / 0 / 0 | yes |
| MC2-G-40 | 0.270 | 0.270 | 42.864 | 0.2548 | 15.84 / 17.36 / 17.37 | 0 / 0 / 0 | 17.39 / 17.10 / 17.11 | 0 / 0 / 0 | yes |
| A85-G-40 | the rows of A40-G-40: no rows of its own | | | | | | | | |
| P6N-M | 0.120 | 0.120 | 42.864 | 0.2790 | 12.29 / 10.96 / 10.99 | 0 / 0 / 0 | 10.67 / 10.39 / 10.41 | not run | yes |
| P6N-G | 0.120 | 0.120 | 38.864 | 0.3310 | 13.30 / 13.72 / 13.72 | 0 / 0 / 0 | 13.48 / 13.68 / 13.67 | not run | yes |
| P6D-M | none by the letter of the rule (speed without noise 0.3604) | 0.060 | 46.864 | 0.3907 | 10.53 / 10.15 / 10.16 | 0 / 0 / 0 | 10.78 / 9.79 / 9.80 | not run | yes |
| P6D-G | 0.060 | 0.060 | 38.864 | 0.3222 | 11.66 / 9.57 / 9.55 | 0 / 0 / 0 | 10.04 / 9.76 / 9.75 | not run | yes |

- No test row was lost at noise x 1 or x 2. Rows were lost only in the tuning rows of M220-G-85: 2 of 16 at 0.220; 16 of 16 and both rows without noise at 0.260.

## Not done

(open)

## Rule breaks

None so far.
