# Recount of the second code's rows, round 3, stage C (independent check)

Subagent "recount_second" of round 3 (Claude Opus 5.6), 24 December 2026, start 19:47 JST. The folder was empty: nobody worked here before. Form of 2026-12-24 20:47:09 JST. This file is made by `make_report3.py` from `report_text3.md` and the stored files; the word "confirmed" in a table is worked out by that program from the two readings. Times are read from the PC's clock.

## 1. Result, per set and case

**Every set and every case is confirmed: 52 of 52 lines of the first table, and 80 of 80 lines of the detailed tables 1.1 to 1.3 (counts, thresholds, margins, spreads, lowest right levels, F).** Every count of the driver (wrong levels, outputs, updates, reads, bits, words, symbols, signs, lost rows and slots) is the same in my reading, which was fixed before I opened the driver's results (section 2). The other numbers agree to 1.7e-8 or better. So one number stands for both readings in the detailed tables. Three groups of side numbers differ; none of them is a result (section 3).

How to read the tables: "-85" and "-40" in the name of a set are the friction times 0.85 and 0.40 ps. "x 1" and "x 2" are the noise scales. "Stage's number 0": the stage adds nothing to the read (s_stage = 0); "1": it adds a random number as large as the spread of the read (s_stage = 1). No row was lost. "Lowest right level" is the smallest distance of a right decision from its nearest threshold in units of the margin.

| set | case | what is counted | without noise: recount, driver | noise x 1: recount, driver | noise x 2: recount, driver | result |
|---|---|---|---|---|---|---|
| C0-85 | half adder on round 2's rows, Part VI's sequence | wrong levels (every output is computed from the level) | 0, 0 of 16 | 0, 0 of 1024 | 0, 0 of 1024 | **confirmed** |
| C0-40 | half adder on round 2's rows, Part VI's sequence | wrong levels (every output is computed from the level) | 0, 0 of 16 | 0, 0 of 1024 | 0, 0 of 1024 | **confirmed** |
| HS-85 | half adder with the strip read, random bits | wrong levels (every output is computed from the level) | 0, 0 of 128 | 0, 0 of 1024 | 0, 0 of 1024 | **confirmed** |
| HS-40 | half adder with the strip read, random bits | wrong levels (every output is computed from the level) | 0, 0 of 128 | 0, 0 of 1024 | 0, 0 of 1024 | **confirmed** |
| G3-85 | three arms, random bits | wrong levels (every output is computed from the level) | 0, 0 of 128 | 0, 0 of 1024 | 0, 0 of 1024 | **confirmed** |
| G3-85 | three arms, program bit, mode 1 | wrong levels (every output is computed from the level) | 0, 0 of 128 | 0, 0 of 512 | 0, 0 of 512 | **confirmed** |
| G3-85 | three arms, program bit, mode 2 | wrong levels (every output is computed from the level) | 0, 0 of 128 | 0, 0 of 512 | 0, 0 of 512 | **confirmed** |
| G3-40 | three arms, random bits | wrong levels (every output is computed from the level) | 0, 0 of 128 | 0, 0 of 1024 | 0, 0 of 1024 | **confirmed** |
| G3-40 | three arms, program bit, mode 1 | wrong levels (every output is computed from the level) | 0, 0 of 128 | 0, 0 of 512 | 0, 0 of 512 | **confirmed** |
| G3-40 | three arms, program bit, mode 2 | wrong levels (every output is computed from the level) | 0, 0 of 128 | 0, 0 of 512 | 0, 0 of 512 | **confirmed** |
| G7-85 | seven arms, random bits | wrong levels (every output is computed from the level) | 0, 0 of 128 | 0, 0 of 1024 | 0, 0 of 1024 | **confirmed** |
| G7-40 | seven arms, random bits | wrong levels (every output is computed from the level) | 0, 0 of 128 | 0, 0 of 1024 | 0, 0 of 1024 | **confirmed** |
| ACC-85 | toggle, stage's number 0 | wrong updates + wrong reads against the ideal course | 0 + 0, 0 + 0 of 48 | 0 + 0, 0 + 0 of 768 | 0 + 0, 0 + 0 of 768 | **confirmed** |
| ACC-85 | toggle, stage's number 1 | wrong updates + wrong reads against the ideal course | - | 0 + 0, 0 + 0 of 768 | 0 + 0, 0 + 0 of 768 | **confirmed** |
| ACC-85 | hold, stage's number 0 | wrong updates + wrong reads against the ideal course | 0 + 0, 0 + 0 of 48 | 0 + 0, 0 + 0 of 384 | 0 + 0, 0 + 0 of 384 | **confirmed** |
| ACC-85 | hold, stage's number 1 | wrong updates + wrong reads against the ideal course | - | 0 + 0, 0 + 0 of 384 | 0 + 0, 0 + 0 of 384 | **confirmed** |
| ACC-85 | hold of 96 slots, stage's number 1 | wrong updates + wrong reads against the ideal course | 0 + 0, 0 + 0 of 192 | 0 + 0, 0 + 0 of 384 | 0 + 0, 0 + 0 of 384 | **confirmed** |
| ACC-40 | toggle, stage's number 0 | wrong updates + wrong reads against the ideal course | 0 + 0, 0 + 0 of 48 | 0 + 0, 0 + 0 of 768 | 0 + 0, 0 + 0 of 768 | **confirmed** |
| ACC-40 | toggle, stage's number 1 | wrong updates + wrong reads against the ideal course | - | 0 + 0, 0 + 0 of 768 | 0 + 0, 0 + 0 of 768 | **confirmed** |
| ACC-40 | hold, stage's number 0 | wrong updates + wrong reads against the ideal course | 0 + 0, 0 + 0 of 48 | 0 + 0, 0 + 0 of 384 | 0 + 0, 0 + 0 of 384 | **confirmed** |
| ACC-40 | hold, stage's number 1 | wrong updates + wrong reads against the ideal course | - | 0 + 0, 0 + 0 of 384 | 0 + 0, 0 + 0 of 384 | **confirmed** |
| ACC-40 | hold of 96 slots, stage's number 1 | wrong updates + wrong reads against the ideal course | 0 + 0, 0 + 0 of 192 | 0 + 0, 0 + 0 of 384 | 0 + 0, 0 + 0 of 384 | **confirmed** |
| SER-85 | words, stage's number 0 | wrong sum bits + carries + words (of 1024, 1024, 128) | 0 + 0 + 0, 0 + 0 + 0 of 64 | 0 + 0 + 0, 0 + 0 + 0 of 1024 | 0 + 0 + 0, 0 + 0 + 0 of 1024 | **confirmed** |
| SER-85 | words, stage's number 1 | wrong sum bits + carries + words (of 1024, 1024, 128) | - | 0 + 0 + 0, 0 + 0 + 0 of 1024 | 0 + 0 + 0, 0 + 0 + 0 of 1024 | **confirmed** |
| SER-40 | words, stage's number 0 | wrong sum bits + carries + words (of 1024, 1024, 128) | 0 + 0 + 0, 0 + 0 + 0 of 64 | 0 + 0 + 0, 0 + 0 + 0 of 1024 | 0 + 0 + 0, 0 + 0 + 0 of 1024 | **confirmed** |
| SER-40 | words, stage's number 1 | wrong sum bits + carries + words (of 1024, 1024, 128) | - | 0 + 0 + 0, 0 + 0 + 0 of 1024 | 0 + 0 + 0, 0 + 0 + 0 of 1024 | **confirmed** |
| Q3 | 0.85 ps, 5 x 5 points, A85, w = 0.7, corrected | wrong symbols | 0, 0 of 25 | 3, 3 of 1000 (first 8: 2, 2 of 200) | 3, 3 of 200 | **confirmed** |
| Q3 | 0.85 ps, 5 x 5 points, A85, w = 0.5, corrected | wrong symbols | 0, 0 of 25 | 0, 0 of 1000 (first 8: 0, 0 of 200) | 1, 1 of 200 | **confirmed** |
| Q3 | 0.85 ps, 5 x 5 points, A85, w = 0.7, uncorrected | wrong symbols | 4, 4 of 25 | 153, 153 of 1000 (first 8: 31, 31 of 200) | 33, 33 of 200 | **confirmed** |
| Q3 | 0.85 ps, 5 x 5 points, A85, w = 0.5, uncorrected | wrong symbols | 0, 0 of 25 | 20, 20 of 1000 (first 8: 3, 3 of 200) | 5, 5 of 200 | **confirmed** |
| Q3 | 0.85 ps, 9 x 9 points, A85, w = 0.7, corrected | wrong symbols | 0, 0 of 81 | 3, 3 of 324 | not in the plan | **confirmed** |
| Q3 | 0.85 ps, 5 x 5 points, A85S, w = 0.7, corrected | wrong symbols | 0, 0 of 25 | 3, 3 of 1000 (first 8: 0, 0 of 200) | 1, 1 of 200 | **confirmed** |
| Q3 | 0.40 ps, 5 x 5 points, A85, w = 0.7, corrected | wrong symbols | 0, 0 of 25 | 4, 4 of 1000 (first 8: 3, 3 of 200) | 5, 5 of 200 | **confirmed** |
| Q3 | 0.40 ps, 5 x 5 points, A85, w = 0.5, corrected | wrong symbols | 0, 0 of 25 | 0, 0 of 1000 (first 8: 0, 0 of 200) | 5, 5 of 200 | **confirmed** |
| Q3 | 0.40 ps, 5 x 5 points, A85, w = 0.7, uncorrected | wrong symbols | 2, 2 of 25 | 64, 64 of 1000 (first 8: 13, 13 of 200) | 16, 16 of 200 | **confirmed** |
| Q3 | 0.40 ps, 5 x 5 points, A85, w = 0.5, uncorrected | wrong symbols | 0, 0 of 25 | 3, 3 of 1000 (first 8: 0, 0 of 200) | 5, 5 of 200 | **confirmed** |
| Q3 | 0.40 ps, 9 x 9 points, A85, w = 0.7, corrected | wrong symbols | 0, 0 of 81 | 6, 6 of 324 | not in the plan | **confirmed** |
| Q3 | 0.40 ps, 5 x 5 points, A85S, w = 0.7, corrected | wrong symbols | 0, 0 of 25 | 8, 8 of 1000 (first 8: 1, 1 of 200) | 7, 7 of 200 | **confirmed** |
| Q2 | 0.85 ps, w = 0.7, corrected | wrong signs | 0, 0 of 120 | 6, 6 of 960 | 14, 14 of 960 | **confirmed** |
| Q2 | 0.85 ps, w = 0.7, weight of B negative, corrected | wrong signs | 0, 0 of 120 | 7, 7 of 960 | 13, 13 of 960 | **confirmed** |
| Q2 | 0.85 ps, w = 0.5, corrected | wrong signs | 0, 0 of 110 | 0, 0 of 880 | 0, 0 of 880 | **confirmed** |
| Q2 | 0.85 ps, w = 0.7, uncorrected | wrong signs | 3, 3 of 120 | 23, 23 of 960 | 28, 28 of 960 | **confirmed** |
| Q2 | 0.85 ps, w = 0.7, weight of B negative, uncorrected | wrong signs | 3, 3 of 120 | 26, 26 of 960 | 25, 25 of 960 | **confirmed** |
| Q2 | 0.85 ps, w = 0.5, uncorrected | wrong signs | 2, 2 of 110 | 18, 18 of 880 | 19, 19 of 880 | **confirmed** |
| Q2 | 0.40 ps, w = 0.7, corrected | wrong signs | 0, 0 of 120 | 14, 14 of 960 | 24, 24 of 960 | **confirmed** |
| Q2 | 0.40 ps, w = 0.7, weight of B negative, corrected | wrong signs | 0, 0 of 120 | 5, 5 of 960 | 18, 18 of 960 | **confirmed** |
| Q2 | 0.40 ps, w = 0.5, corrected | wrong signs | 0, 0 of 110 | 0, 0 of 880 | 1, 1 of 880 | **confirmed** |
| Q2 | 0.40 ps, w = 0.7, uncorrected | wrong signs | 1, 1 of 120 | 17, 17 of 960 | 28, 28 of 960 | **confirmed** |
| Q2 | 0.40 ps, w = 0.7, weight of B negative, uncorrected | wrong signs | 1, 1 of 120 | 14, 14 of 960 | 18, 18 of 960 | **confirmed** |
| Q2 | 0.40 ps, w = 0.5, uncorrected | wrong signs | 0, 0 of 110 | 0, 0 of 880 | 7, 7 of 880 | **confirmed** |
| Q1 | 0.85 ps | width (std of u - x) | 0.00093, 0.00093; 128 reads | 0.02070, 0.02070; 2048 reads | 0.04246, 0.04246; 1024 reads | **confirmed** |
| Q1 | 0.40 ps | width (std of u - x) | 0.00129, 0.00129; 128 reads | 0.03001, 0.03001; 2048 reads | 0.05776, 0.05776; 1024 reads | **confirmed** |

### 1.1 One read of several arms, and the half adder with the strip read

| set | clock | smallest margin | tuning rows: spread, smallest F | wrong outputs without noise | test rows | wrong levels, wrong outputs of the slots read (rows lost), noise x 1 | noise x 2 | lowest right level x 1, x 2 | smallest F of the test rows x 1, x 2 | works | result |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C0-85 (half adder on round 2's rows, 0.85 ps) | 0.185 | 0.3049 | 0.00773, 39.45 | 0 of 16 | Part VI's sequence | 0, 0 of 1024 (0) | 0, 0 of 1024 (0) | 0.923, 0.828 | 36.96, 17.81 | yes | **confirmed** |
| C0-40 (half adder on round 2's rows, 0.40 ps) | 0.255 | 0.2084 | 0.00904, 23.05 | 0 of 16 | Part VI's sequence | 0, 0 of 1024 (0) | 0, 0 of 1024 (0) | 0.867, 0.744 | 24.01, 12.39 | yes | **confirmed** |
| HS-85 (half adder with the strip read, 0.85 ps) | 0.260 | 0.2853 | 0.00895, 31.89 | 0 of 128 | random bits | 0, 0 of 1024 (0) | 0, 0 of 1024 (0) | 0.906, 0.814 | 33.26, 16.59 | yes | **confirmed** |
| HS-40 (half adder with the strip read, 0.40 ps) | 0.375 | 0.1977 | 0.00867, 22.81 | 0 of 128 | random bits | 0, 0 of 1024 (0) | 0, 0 of 1024 (0) | 0.893, 0.750 | 25.72, 12.06 | yes | **confirmed** |
| G3-85 (three arms, 0.85 ps) | 0.185 | 0.3040 | 0.01050, 28.94 | 0 of 128 | random bits | 0, 0 of 1024 (0) | 0, 0 of 1024 (0) | 0.875, 0.789 | 28.88, 14.73 | yes | **confirmed** |
| G3-85 (three arms, 0.85 ps) | 0.185 | 0.3040 | 0.01050, 28.94 | 0 of 128 | program bit, mode 1 | 0, 0 of 512 (0); AND 0 of 256, OR 0 of 256, first slots 0 of 512 | 0, 0 of 512 (0); AND 0 of 256, OR 0 of 256, first slots 0 of 512 | 0.866, 0.728 | 28.82, 14.16 | yes | **confirmed** |
| G3-85 (three arms, 0.85 ps) | 0.185 | 0.3040 | 0.01050, 28.94 | 0 of 128 | program bit, mode 2 | 0, 0 of 512 (0); AND 0 of 256, OR 0 of 256, first slots 0 of 128 | 0, 0 of 512 (0); AND 0 of 256, OR 0 of 256, first slots 0 of 128 | 0.900, 0.804 | 27.95, 14.63 | yes | **confirmed** |
| G3-40 (three arms, 0.40 ps) | 0.255 | 0.2078 | 0.01180, 17.61 | 0 of 128 | random bits | 0, 0 of 1024 (0) | 0, 0 of 1024 (0) | 0.840, 0.685 | 20.45, 9.85 | yes | **confirmed** |
| G3-40 (three arms, 0.40 ps) | 0.255 | 0.2078 | 0.01180, 17.61 | 0 of 128 | program bit, mode 1 | 0, 0 of 512 (0); AND 0 of 256, OR 0 of 256, first slots 0 of 512 | 0, 0 of 512 (0); AND 0 of 256, OR 0 of 256, first slots 0 of 512 | 0.849, 0.623 | 20.69, 9.02 | yes | **confirmed** |
| G3-40 (three arms, 0.40 ps) | 0.255 | 0.2078 | 0.01180, 17.61 | 0 of 128 | program bit, mode 2 | 0, 0 of 512 (0); AND 0 of 256, OR 0 of 256, first slots 0 of 128 | 0, 0 of 512 (0); AND 0 of 256, OR 0 of 256, first slots 0 of 128 | 0.865, 0.721 | 20.09, 9.96 | yes | **confirmed** |
| G7-85 (seven arms, 0.85 ps) | 0.185 | 0.3005 | 0.01628, 18.46 | 0 of 128 | random bits | 0, 0 of 1024 (0) | 0, 0 of 1024 (0) | 0.820, 0.590 | 18.60, 8.77 | yes | **confirmed** |
| G7-40 (seven arms, 0.40 ps) | 0.255 | 0.2054 | 0.01596, 12.87 | 0 of 128 | random bits | 0, 0 of 1024 (0) | 0, 0 of 1024 (0) | 0.758, 0.520 | 13.05, 6.31 | yes | **confirmed** |

### 1.2 Stored state

| set | rows | noise | stage's number | decided slots | wrong updates (ACC); wrong sum bits, carries, words (SER) | reads against the ideal course | lowest right level | smallest F | result |
|---|---|---|---|---|---|---|---|---|---|
| ACC-85 | toggle, 32 x 24 slots | x 1 | 0 | 768 | 0 of 768 (slot 0: 0 of 32) | 0 of 768 | 0.892 | 36.19 | **confirmed** |
| ACC-85 | toggle, 32 x 24 slots | x 1 | 1 | 768 | 0 of 768 (slot 0: 0 of 32) | 0 of 768 | 0.876 | 35.21 | **confirmed** |
| ACC-85 | toggle, 32 x 24 slots | x 2 | 0 | 768 | 0 of 768 (slot 0: 0 of 32) | 0 of 768 | 0.820 | 17.98 | **confirmed** |
| ACC-85 | toggle, 32 x 24 slots | x 2 | 1 | 768 | 0 of 768 (slot 0: 0 of 32) | 0 of 768 | 0.745 | 17.50 | **confirmed** |
| ACC-85 | hold, 16 x 24 slots | x 1 | 0 | 384 | 0 of 384 (slot 0: 0 of 16) | 0 of 384 | 0.934 | 34.55 | **confirmed** |
| ACC-85 | hold, 16 x 24 slots | x 1 | 1 | 384 | 0 of 384 (slot 0: 0 of 16) | 0 of 384 | 0.866 | 35.48 | **confirmed** |
| ACC-85 | hold, 16 x 24 slots | x 2 | 0 | 384 | 0 of 384 (slot 0: 0 of 16) | 0 of 384 | 0.818 | 17.57 | **confirmed** |
| ACC-85 | hold, 16 x 24 slots | x 2 | 1 | 384 | 0 of 384 (slot 0: 0 of 16) | 0 of 384 | 0.775 | 17.65 | **confirmed** |
| ACC-85 | hold, 4 x 96 slots | x 1 | 1 | 384 | 0 of 384 (slot 0: 0 of 4) | 0 of 384 | 0.895 | 37.02 | **confirmed** |
| ACC-85 | hold, 4 x 96 slots | x 2 | 1 | 384 | 0 of 384 (slot 0: 0 of 4) | 0 of 384 | 0.822 | 17.88 | **confirmed** |
| ACC-40 | toggle, 32 x 24 slots | x 1 | 0 | 768 | 0 of 768 (slot 0: 0 of 32) | 0 of 768 | 0.873 | 24.77 | **confirmed** |
| ACC-40 | toggle, 32 x 24 slots | x 1 | 1 | 768 | 0 of 768 (slot 0: 0 of 32) | 0 of 768 | 0.797 | 24.01 | **confirmed** |
| ACC-40 | toggle, 32 x 24 slots | x 2 | 0 | 768 | 0 of 768 (slot 0: 0 of 32) | 0 of 768 | 0.760 | 12.05 | **confirmed** |
| ACC-40 | toggle, 32 x 24 slots | x 2 | 1 | 768 | 0 of 768 (slot 0: 0 of 32) | 0 of 768 | 0.679 | 12.29 | **confirmed** |
| ACC-40 | hold, 16 x 24 slots | x 1 | 0 | 384 | 0 of 384 (slot 0: 0 of 16) | 0 of 384 | 0.873 | 23.63 | **confirmed** |
| ACC-40 | hold, 16 x 24 slots | x 1 | 1 | 384 | 0 of 384 (slot 0: 0 of 16) | 0 of 384 | 0.778 | 24.84 | **confirmed** |
| ACC-40 | hold, 16 x 24 slots | x 2 | 0 | 384 | 0 of 384 (slot 0: 0 of 16) | 0 of 384 | 0.809 | 12.80 | **confirmed** |
| ACC-40 | hold, 16 x 24 slots | x 2 | 1 | 384 | 0 of 384 (slot 0: 0 of 16) | 0 of 384 | 0.724 | 12.41 | **confirmed** |
| ACC-40 | hold, 4 x 96 slots | x 1 | 1 | 384 | 0 of 384 (slot 0: 0 of 4) | 0 of 384 | 0.795 | 23.86 | **confirmed** |
| ACC-40 | hold, 4 x 96 slots | x 2 | 1 | 384 | 0 of 384 (slot 0: 0 of 4) | 0 of 384 | 0.771 | 13.15 | **confirmed** |
| SER-85 | 64 rows, 128 additions | x 1 | 0 | 1024 | 0 of 1024, 0 of 1024 (written 896), 0 of 128 | 0, 0 wrong against the exact sum | 0.875 | 29.04 | **confirmed** |
| SER-85 | 64 rows, 128 additions | x 1 | 1 | 1024 | 0 of 1024, 0 of 1024 (written 896), 0 of 128 | 0, 0 wrong against the exact sum | 0.829 | 29.05 | **confirmed** |
| SER-85 | 64 rows, 128 additions | x 2 | 0 | 1024 | 0 of 1024, 0 of 1024 (written 896), 0 of 128 | 0, 0 wrong against the exact sum | 0.771 | 14.00 | **confirmed** |
| SER-85 | 64 rows, 128 additions | x 2 | 1 | 1024 | 0 of 1024, 0 of 1024 (written 896), 0 of 128 | 0, 0 wrong against the exact sum | 0.762 | 14.35 | **confirmed** |
| SER-40 | 64 rows, 128 additions | x 1 | 0 | 1024 | 0 of 1024, 0 of 1024 (written 896), 0 of 128 | 0, 0 wrong against the exact sum | 0.828 | 20.04 | **confirmed** |
| SER-40 | 64 rows, 128 additions | x 1 | 1 | 1024 | 0 of 1024, 0 of 1024 (written 896), 0 of 128 | 0, 0 wrong against the exact sum | 0.780 | 20.28 | **confirmed** |
| SER-40 | 64 rows, 128 additions | x 2 | 0 | 1024 | 0 of 1024, 0 of 1024 (written 896), 0 of 128 | 0, 0 wrong against the exact sum | 0.726 | 9.85 | **confirmed** |
| SER-40 | 64 rows, 128 additions | x 2 | 1 | 1024 | 0 of 1024, 0 of 1024 (written 896), 0 of 128 | 0, 0 wrong against the exact sum | 0.663 | 9.94 | **confirmed** |

Tuning rows of these sets (thresholds frozen from them):

| set | margins | spread, smallest F (tuning rows) | wrong without noise | works |
|---|---|---|---|---|
| ACC-85 | 0.3055, 0.3048 | 0.00875, 34.82 | 0 of 128 | yes, yes |
| ACC-40 | 0.2088, 0.2084 | 0.00897, 23.23 | 0 of 128 | yes, yes |
| SER-85 | 0.3053, 0.3046, 0.3040 | 0.00945, 32.17 | 0 of 128 | yes, yes |
| SER-40 | 0.2087, 0.2083, 0.2078 | 0.00984, 21.12 | 0 of 128 | yes, yes |

Where a level written by the stage differs from the exact course, it would show as a wrong read. There is none. The first decision of a row (slot 0, not counted, but written into slot 1) is right in all 400 rows of ACC. In SER it is a read of three arms at bit 0 and is right in all 512 rows of noise.

### 1.3 Part II's analogue unit

**Q3, the 2-bit ladder** (wrong symbols of the reads):

| friction time | grid, arm | w | table | wrong symbols without noise | noise x 1 (first 8 reads per point) | noise x 2 | points that were missed at x 1 (x_A, x_B: times) | v_unit | result |
|---|---|---|---|---|---|---|---|---|---|
| 0.85 ps | 5 x 5, A85 | 0.7 | corrected | 0 of 25 | 3 of 1000 (2 of 200) | 3 of 200 | (-0.5, 0): 2; (0.5, 0): 1 | 0.4329 | **confirmed** |
| 0.85 ps | 5 x 5, A85 | 0.5 | corrected | 0 of 25 | 0 of 1000 (0 of 200) | 1 of 200 | none | 0.4334 | **confirmed** |
| 0.85 ps | 5 x 5, A85 | 0.7 | uncorrected | 4 of 25 | 153 of 1000 (31 of 200) | 33 of 200 | (-1, 0.5): 40; (0.5, 0): 40; (-0.5, 0): 36; (1, -1): 34; (0, -1): 3 | 0.4329 | **confirmed** |
| 0.85 ps | 5 x 5, A85 | 0.5 | uncorrected | 0 of 25 | 20 of 1000 (3 of 200) | 5 of 200 | (0.5, 0): 11; (0, 0.5): 9 | 0.4334 | **confirmed** |
| 0.85 ps | 9 x 9, A85 | 0.7 | corrected | 0 of 81 | 3 of 324 | not in the plan | (-1, 0.75): 1; (0.25, 0.5): 1; (0.75, -0.25): 1 | 0.4329 | **confirmed** |
| 0.85 ps | 5 x 5, A85S | 0.7 | corrected | 0 of 25 | 3 of 1000 (0 of 200) | 1 of 200 | (-0.5, 0): 2; (0.5, 0): 1 | 0.4055 | **confirmed** |
| 0.40 ps | 5 x 5, A85 | 0.7 | corrected | 0 of 25 | 4 of 1000 (3 of 200) | 5 of 200 | (-0.5, 0): 4 | 0.2976 | **confirmed** |
| 0.40 ps | 5 x 5, A85 | 0.5 | corrected | 0 of 25 | 0 of 1000 (0 of 200) | 5 of 200 | none | 0.2965 | **confirmed** |
| 0.40 ps | 5 x 5, A85 | 0.7 | uncorrected | 2 of 25 | 64 of 1000 (13 of 200) | 16 of 200 | (-0.5, 0): 36; (0.5, 0): 25; (1, -0.5): 3 | 0.2976 | **confirmed** |
| 0.40 ps | 5 x 5, A85 | 0.5 | uncorrected | 0 of 25 | 3 of 1000 (0 of 200) | 5 of 200 | (0, -0.5): 3 | 0.2965 | **confirmed** |
| 0.40 ps | 9 x 9, A85 | 0.7 | corrected | 0 of 81 | 6 of 324 | not in the plan | (-0.75, 0.25): 2; (0, 0.75): 2; (-1, 0.75): 1; (0.25, 0.5): 1 | 0.2976 | **confirmed** |
| 0.40 ps | 5 x 5, A85S | 0.7 | corrected | 0 of 25 | 8 of 1000 (1 of 200) | 7 of 200 | (-0.5, 0): 6; (0, -1): 1; (0.5, 0): 1 | 0.2829 | **confirmed** |

**Q2, the sign of a weighted sum** (right signs; points with y = 0 are not counted):

| friction time | w, sign of B | table | right signs without noise | noise x 1: all; points with abs(y) = 0.006; the others | noise x 2: all; near zero; the others | largest abs(y) of a miss: none, x 1, x 2 | result |
|---|---|---|---|---|---|---|---|
| 0.85 ps | 0.7, + | corrected | 120 of 120 | 954 of 960; 12 of 16; 942 of 944 | 946 of 960; 8 of 16; 938 of 944 | -, 0.046, 0.110 | **confirmed** |
| 0.85 ps | 0.7, - | corrected | 120 of 120 | 953 of 960; 9 of 16; 944 of 944 | 947 of 960; 8 of 16; 939 of 944 | -, 0.006, 0.110 | **confirmed** |
| 0.85 ps | 0.5, + | corrected | 110 of 110 | 880 of 880; -; 880 of 880 | 880 of 880; -; 880 of 880 | -, -, - | **confirmed** |
| 0.85 ps | 0.7, + | uncorrected | 117 of 120 | 937 of 960; 10 of 16; 927 of 944 | 932 of 960; 9 of 16; 923 of 944 | 0.104, 0.213, 0.213 | **confirmed** |
| 0.85 ps | 0.7, - | uncorrected | 117 of 120 | 934 of 960; 9 of 16; 925 of 944 | 935 of 960; 13 of 16; 922 of 944 | 0.104, 0.213, 0.213 | **confirmed** |
| 0.85 ps | 0.5, + | uncorrected | 108 of 110 | 862 of 880; -; 862 of 880 | 861 of 880; -; 861 of 880 | 0.141, 0.141, 0.141 | **confirmed** |
| 0.40 ps | 0.7, + | corrected | 120 of 120 | 946 of 960; 7 of 16; 939 of 944 | 936 of 960; 9 of 16; 927 of 944 | -, 0.064, 0.122 | **confirmed** |
| 0.40 ps | 0.7, - | corrected | 120 of 120 | 955 of 960; 11 of 16; 944 of 944 | 942 of 960; 9 of 16; 933 of 944 | -, 0.006, 0.122 | **confirmed** |
| 0.40 ps | 0.5, + | corrected | 110 of 110 | 880 of 880; -; 880 of 880 | 879 of 880; -; 879 of 880 | -, -, 0.141 | **confirmed** |
| 0.40 ps | 0.7, + | uncorrected | 119 of 120 | 943 of 960; 13 of 16; 930 of 944 | 932 of 960; 12 of 16; 920 of 944 | 0.046, 0.104, 0.104 | **confirmed** |
| 0.40 ps | 0.7, - | uncorrected | 119 of 120 | 946 of 960; 13 of 16; 933 of 944 | 942 of 960; 13 of 16; 929 of 944 | 0.046, 0.052, 0.104 | **confirmed** |
| 0.40 ps | 0.5, + | uncorrected | 110 of 110 | 880 of 880; -; 880 of 880 | 873 of 880; -; 873 of 880 | -, -, 0.141 | **confirmed** |

**Q1, the comparator** (one standard arm; u and x run from -1 to +1):

| friction time | noise | reads | width: std of u - x | shift: mean of u - x | fits (threshold r: place, width) | result |
|---|---|---|---|---|---|---|
| 0.85 ps | none (addition) | 128 | 0.00093 | -0.00019 | none (fewer than three inputs on the slope of every threshold) | **confirmed** |
| 0.85 ps | x 1 | 2048 | 0.02070 | -0.00153 | none (fewer than three inputs on the slope of every threshold) | **confirmed** |
| 0.85 ps | x 2 | 1024 | 0.04246 | -0.00693 | -0.333: -0.3217, 0.0674 | **confirmed** |
| 0.40 ps | none (addition) | 128 | 0.00129 | +0.00007 | none (fewer than three inputs on the slope of every threshold) | **confirmed** |
| 0.40 ps | x 1 | 2048 | 0.03001 | -0.00212 | none (fewer than three inputs on the slope of every threshold) | **confirmed** |
| 0.40 ps | x 2 | 1024 | 0.05776 | -0.00521 | -0.667: -0.6623, 0.0797; +0.667: 0.6733, 0.0664 | **confirmed** |

**The ten tables Lambda(x)**, made again from the stored held rows:

| arm | friction time | clock | P0 | P1 | axis (deg) | M | u at lambda = 1/2 | result |
|---|---|---|---|---|---|---|---|---|
| A85, W/W0 1.2088 | 0.85 ps | 0.185 | -0.52302 -0.33427i | -0.00744 -0.68242i | -34.030 | 0.31106 | -0.1183 | **confirmed** |
| A85, W/W0 1.0000 | 0.85 ps | 0.185 | -0.51706 -0.33476i | -0.00915 -0.67778i | -34.034 | 0.30644 | -0.1171 | **confirmed** |
| A85, W/W0 0.7912 | 0.85 ps | 0.185 | -0.50848 -0.33539i | -0.01172 -0.67073i | -34.022 | 0.29967 | -0.1138 | **confirmed** |
| A85, W/W0 1.2088 | 0.40 ps | 0.255 | -0.52911 -0.34469i | -0.21152 -0.62593i | -41.525 | 0.21211 | +0.0462 | **confirmed** |
| A85, W/W0 1.0000 | 0.40 ps | 0.255 | -0.52574 -0.34456i | -0.21196 -0.62269i | -41.553 | 0.20965 | +0.0470 | **confirmed** |
| A85, W/W0 0.7912 | 0.40 ps | 0.255 | -0.52078 -0.34431i | -0.21258 -0.61779i | -41.584 | 0.20602 | +0.0487 | **confirmed** |
| A85S, W/W0 1.2088 | 0.85 ps | 0.260 | -0.49255 -0.29453i | -0.00761 -0.61591i | -33.533 | 0.29088 | -0.1293 | **confirmed** |
| A85S, W/W0 0.7912 | 0.85 ps | 0.260 | -0.48004 -0.29507i | -0.01275 -0.60627i | -33.663 | 0.28072 | -0.1222 | **confirmed** |
| A85S, W/W0 1.2088 | 0.40 ps | 0.375 | -0.51404 -0.27510i | -0.23242 -0.56250i | -45.581 | 0.20119 | +0.0491 | **confirmed** |
| A85S, W/W0 0.7912 | 0.40 ps | 0.375 | -0.50772 -0.27562i | -0.23401 -0.55589i | -45.678 | 0.19587 | +0.0515 | **confirmed** |

### 1.4 What the counts can say

- With 95 % certainty the chance of an error per read is: 0 of 1,024 means below 0.29 %, 0 of 512 below 0.58 %; 3 of 1,000 means 0.06 to 0.87 %, 8 of 1,000 0.35 to 1.57 %, 6 of 324 0.68 to 3.99 %.
- The misses of the analogue unit are what the size of the noise gives. Over the 46 entries of Q2 and Q3 with noise I count 673 misses. The noise-free reads together with a normal noise of the measured strength give 666 (`compare3_rest.log`).
- At noise scale 2 and 0.40 ps some rows come close to an empty cell. Lowest densities: 0.004 (G3-40, program_mode_2, x 2), 0.012 (ACC-40, toggle, x 2, stage's number 1), 0.064 (ACC-40, hold_96, x 2, stage's number 1), 0.096 (C0-40, part_VI_sequence, x 2). They went on and were read right.

## 2. When the recount was fixed

| file | SHA-256 | written (JST) | what was known by then |
|---|---|---|---|
| `recount3_second.json` | `ee913805c494d60aceeeabad46624bfbe633e3988328c3276e3c6f2b5f064d2a` | 24 December 2026, 19:56:06; into this report at 19:56:21 | not opened: `result3_second.json`, `c2_result3_second.json`, both reports, the notes, the hand-over, the logs, the choice files, `c2_cases.json`, `c2_tables.json`, and the reading programs. Seen: `ROWS3.md`, `c2_ROWS3.md`, the row files, and the lines with the word "seed" of the programs that wrote the rows |

- The reader is `reader3.py`, written from the plan and from Part VI's Appendix C. It imports nothing of the driver. `test_reader3.py` holds it against a plain second version on made-up numbers: 652 tests, 0 failed (19:52:17).
- Two tests of the check itself. 15 single wrong numbers planted in a copy of the driver's result file, one at a time: each turns exactly one line of the detailed tables, and of the first table where it shows such a number, into "differs", and adds exactly one entry to the list of differences (`test_compare3.log`). 7 errors planted in the rows in memory (outputs of the wrong bit, a wrong held level, a lost row, a wrong analogue read): my recount gives exactly the counts that I had written down before (`test_planted3.log`). So the programs do see an error where there is one.
- `recount3_second_corrected.json` (SHA-256 `5f459a0af104258fe34457f0a262144c5723cf1711b109c9c923d2914b9ae48f`, 20:13:51) is a copy made after the comparison, with two side entries put right: (a) and (b) of section 3. The frozen file is unchanged and is the recount.
- The driver's files that I then opened: `result3_second.json` (SHA-256 `4fc588f3...`, 12:27:05) and `c2_result3_second.json` (`2078e2c5...`, 19:40:28).

## 3. Comparison with the driver's files

**Compared:** 2,636 whole numbers, 5,477 other numbers, 475 texts and yes/no entries, 70 lists of misses (`compare3.log`), and then 17,130 numbers that only the driver's file has and that I made again from the rows: means and spreads per grid point, errors, expected misses, sizes and angles, the clocks' limits, the spread with the stage's number (`compare3_rest.log`: 0 differ, largest difference 1.5e-11).

**Whole numbers, texts and lists of misses: all equal**, except the entries of (c). Largest difference of any other number: 1.7e-8 (F of ACC-85, hold, noise x 2). The three groups that differ (60 entries):

| what | entries | driver | recount | which follows the plan |
|---|---|---|---|---|
| (a) F of the loop rows without noise | 18 | 2.6e9 to 7.4e11 | 2.6e9 to 5.9e9 | neither means anything: it is a margin over a rounding error. It should be empty |
| (b) gain g of arm A in the uncorrected cases, w = 0.7 | 18 | 1 | 0.9632 (0.85 ps), 0.9711 (0.40 ps) | the driver ("Uncorrected: g_i = 1"). My file repeats the gain of the corrected case. This is my error. It enters no count: g sets the levels, and I read the levels' outputs |
| (c) "first 8 reads per point" without noise, at noise x 2 and on the 9 x 9 grid | 24 | all reads of the entry | empty | the plan asks for it at noise x 1 on the 5 x 5 grid only. There both have the same numbers |

**Frozen before use.** The ten files with frozen thresholds hold 78 sets of axis, thresholds and margins (three read ends, both rules, every clock). All 78 are the ones that I get. Each file is older than the first row that used it. The same holds for the tables and the cases of the analogue unit.

**The text of the driver's reports.** I worked out 23 groups of statements of `REPORT.md` and `REPORT_C2.md` again (sums of misses, F against the number of arms, lowest densities, expected misses): 0 differ (`check_text3.log`).

## 4. The rows (step 4)

### 4.1 Row by row against the plan

`check_rows3.log` (20:01:55): 49 tests over all 12,644 stored arm rows, 0 failed.

- **Numbers.** Every batch of the plan is there with its number of rows, and every grid point is read as often as the plan says. Beyond the plan: 32 reference rows, 8 rows of Q1 without noise per friction time, 2 groups of the 96-slot hold without noise per set, and the rows of the loop tests. No count of the plan uses them.
- **Seeds.** 11,428 seeds, each used once, all by the formula that the driver wrote down before the rows were run, none of round 2's. The 62 replay rows use 62 of them again on purpose. No two rows with noise have the same outputs, so no arm row stands twice in a set.
- **Bits.** The bits of all tuning, random and program rows come out again from the generator. The program bit changes in all 16 counted slots in mode 1 and in 4 in mode 2.
- **Analogue rows.** The frozen tables are the tables that the stored held rows give (largest difference 2.2e-16). Lambda of all 88,196 slots is Lambda_i(g_i x), or (x + 1)/2 without the correction (2.2e-16). The inverse is a smooth monotone curve through the 41 points. The tables were frozen at 12:34:31 and the cases at 12:38:14; the first analogue row was begun not before 12:38:17. `c2_tables.json` has the SHA-256 `e72a16be5aaba3b161cb806c16befc91c5300de822626484481bf9792d44c364`, the one in the driver's report.
- **The stage.** 932 groups with a loop, 20,580 decisions, those in slot 0 and in the rows without noise included. In every one: the stored v is the read of the stored outputs (1.6e-12); the random number is the generator's times my spread of the tuning rows; the decoded level is the decision that this read gives; the level written is what the plan writes; and the arm holds that level in the next slot.
- **The loops.** b is Part V's sequence 0 0 1 0 1 1 0 0 0 1 0 1 0 0 1 1 0 1 0 0 0 0 1 0 (I looked it up in Part V, Appendix A.9), or 0 in the hold rows. Half of the toggle rows, of the hold rows and of the 96-slot rows start with a = 1. In SER the carry is 0 in the slots 0, 1 and 9.
- **The arms had these levels.** 40 loop rows without noise and 62 with noise were run by the driver a second time without the loop, with the levels given beforehand. The outputs are the same to the last stored digit.

### 4.2 By the outputs

`prove_labels3.log` (20:03:22). The question: do the outputs of a row belong to its own arm type, width, friction time and clock, or to another one?

- **Rows without noise: 744 of 744 belong to their own label.** In the closest case of each set the next label is 3.5 to 16 times as far away.
- **Rows with noise: in every one of the batches the own label is the likeliest.** A single row cannot always tell two neighbouring widths apart, because their outputs differ by less than the noise: 9,274 of 11,428 single rows are nearest to their own label. In the weakest batch (26 rows of the wide arm, Q3 at 0.40 ps, noise x 2) its own label is still the likelier one by a factor of e^9.
- **Strength of the noise.** It should grow as scale x sqrt(W0/W):

| arm | expected over the standard arm, x 1; x 2 | 0.85 ps | 0.40 ps |
|---|---|---|---|
| standard | 1; 2 | 1; 2.003 +- 0.017 | 1; 2.008 +- 0.017 |
| 1.2088 W0 | 0.9095; 1.8191 | 0.924 +- 0.008; 1.792 +- 0.016 | 0.920 +- 0.007; 1.828 +- 0.017 |
| 0.7912 W0 | 1.1242; 2.2485 | 1.124 +- 0.009; 2.251 +- 0.021 | 1.126 +- 0.009; 2.244 +- 0.020 |

- No row of scale 1 has the noise of scale 2 or the other way round (single rows: 0.56 to 1.51 and 0.57 to 1.58 times their expected strength).

### 4.3 Sample rows run again

I ran sample rows again on the processor for their first three slots. I built them from the plan's numbers (lengths, contact, widths, levels, clock, friction time, noise width, seeds). The time step is the driver's array program `cell4.py`; the rows themselves were run by its program for the graphics card. The read is my own: own fit, the plan's formula 1.5, the strip's mean without a term for the clock.

- **A85** (`rerun3_A85.log`): 64 rows, 1152 outputs, largest difference 2.6e-06; 16 controls, the smallest of their largest differences 1.5e-03.
- **A85S** (`rerun3_A85S.log`): 36 rows, 648 outputs, largest difference 7.0e-13; 8 controls, the smallest of their largest differences 1.7e-03.
- **At the deciding read end 42.864, and at 38.864, my read of my own runs gives the stored outputs to 7e-13 in both jobs.** That is the rounding of the stored digits. The 2.6e-6 of the A85 job are at 46.864 only. There the clock's window falls inside the read period, and the term for the clock's own swing at the wall depends a little on the number of points of a sum: I took 2,000, the driver takes 1,200. With 1,200 points I get the stored outputs to 7e-13 there too; the exact integral lies 6.5e-6 away from them (`rerun3_read.log`). This read end decides nothing.
- Largest speed and lowest density per slot agree to 4.9e-07, 4.9e-07 (A85) and 5.0e-07, 4.9e-07 (A85S); the row files give them with 6 decimals. For the 18 table rows, which have three slots only, the full numbers agree to 1.3e-15.
- The samples cover every kind of row: tables, tuning, random bits, both program modes, toggle, both holds, words, Q1 to Q3, the 9 x 9 grid, the strip read, both noise scales, all three widths, all clocks.

Controls, with one number changed on purpose:

| row | what was changed | largest difference |
|---|---|---|
| table A85 1.2088 0.85 27 | gc = 0.5279 | 6.3e-03 |
| table A85 0.7912 0.85 8 | tau = 1.6169 | 1.7e-01 |
| table A85 1.0 0.85 13 | clock = 0.19 | 1.4e-02 |
| table A85 1.0 0.85 13 | kappa = 0.0 | 2.7e-02 |
| Q3-85 0 corrected 1 0 A | noise_W = 1.0 | 2.5e-03 |
| Q3-85 0 corrected 1 0 A | noise_W = 0.7912 | 5.8e-03 |
| Q3-85 0 corrected 1 0 A | scale = 2 | 2.4e-02 |
| Q3-85 0 corrected 1 0 A | seed = 1 | 3.9e-02 |
| table A85 1.2088 0.4 27 | gc = 0.5279 | 4.0e-03 |
| table A85 0.7912 0.4 8 | tau = 3.4359 | 1.7e-01 |
| table A85 1.0 0.4 13 | clock = 0.26 | 1.1e-02 |
| table A85 1.0 0.4 13 | kappa = 0.0 | 1.6e-02 |
| Q3-40 0 corrected 1 0 A | noise_W = 1.0 | 1.5e-03 |
| Q3-40 0 corrected 1 0 A | noise_W = 0.7912 | 3.6e-03 |
| Q3-40 0 corrected 1 0 A | scale = 2 | 1.5e-02 |
| Q3-40 0 corrected 1 0 A | seed = 1 | 2.2e-02 |

| row | what was changed | largest difference |
|---|---|---|
| table A85S 1.2088 0.85 27 | gc = 0.5279 | 5.6e-03 |
| table A85S 0.7912 0.85 8 | clock = 0.265 | 7.9e-03 |
| Q3S-85 0 corrected 1 62 A | noise_W = 1.0 | 1.7e-03 |
| Q3S-85 0 corrected 1 62 A | scale = 2 | 1.7e-02 |
| table A85S 1.2088 0.4 27 | gc = 0.5279 | 3.3e-03 |
| table A85S 0.7912 0.4 8 | clock = 0.38 | 6.0e-03 |
| Q3S-40 0 corrected 1 62 A | noise_W = 1.0 | 1.9e-03 |
| Q3S-40 0 corrected 1 62 A | scale = 2 | 2.0e-02 |

### 4.4 A program that shares nothing with the driver's

`own_model3.py` is written from the plans (it goes back to my predecessor's program of round 2): another grid, another time step, own code for the width, the levels between the bits and the strip. It runs one held arm from rest and works out the thermal noise of the read by going back in time. No random numbers and no fit to the rows enter.

- **Outputs without noise** (`noise3.log`, part 1; both arm types, three widths, levels 0, 1/2 and 1, all eight clocks): 42 held states, size +0.23 to +0.79 % against the stored ones, phase within 0.31 degrees. My cells are twice as large (2.98 nm); round 2's recount saw the same differences for that reason.
- **What the width does.** From the standard arm to the wide or the narrow one the output moves by 0.4 to 1.4 % of its size. Stored and mine agree on this change to 0.02 % of the size (A85) and 0.09 % (A85S), direction included. So the scaled contact of 1.2 is in the driver's program as the plan has it.
- **Noise at rest.** I read the driver's test rows without a clock again (`raw\tc4_noise.npz`: 34 rows, 35 reads each, noise x 1; not part of any set; the arms of one line have the same random numbers, so the ratios hold little chance). The plan's factor sqrt(W0/W) is 0.9095 and 1.1242; the scaled contact changes the noise by at most 0.2 % more, in the rows and in my program (read at the wall):

| friction time, bit | rows at rest: standard, wide, narrow arm (x 1e-3) | wide over standard, narrow over standard: rows | mine | rows over mine |
|---|---|---|---|---|
| 0.85 ps, bit 0 | 6.473, 5.896, 7.262 | 0.9107, 1.1218 | 0.9102, 1.1229 | 0.988, 0.988, 0.987 |
| 0.85 ps, bit 1 | 5.957, 5.419, 6.693 | 0.9098, 1.1237 | 0.9100, 1.1234 | 0.979, 0.979, 0.979 |
| 0.40 ps, bit 0 | 6.342, 5.774, 7.118 | 0.9105, 1.1224 | 0.9104, 1.1227 | 0.991, 0.992, 0.991 |
| 0.40 ps, bit 1 | 5.991, 5.456, 6.722 | 0.9108, 1.1220 | 0.9102, 1.1230 | 0.979, 0.980, 0.978 |

  One value has a chance error of 1.4 %. In these rows the noise at the wall is 1 to 2 % smaller than mine, that of the strip read 0.5 to 3 %.
- **Noise under the clock**, rows over my program, per quadrature and bit held: 24 values, 0.916 to 1.102, weighted mean 0.9973 +- 0.0015; the eight values with more than 11,000 outputs each (A85): 8 values, 0.991 to 1.000.
- **The noise is not the same along both axes**, and its shape changes from slot to slot, because a slot is 14.49 carrier periods long and the clock starts each slot with another phase. Size along the read axis over the mean of both axes (`own_model3b.py` runs my arm in the 1st, 8th, 16th and 24th slot):

| friction time, bit | slot 1: rows, mine | slot 8 | slot 16 | slot 24 |
|---|---|---|---|---|
| 0.85 ps, bit 0 | 1.122 +- 0.012, 1.128 | 1.100 +- 0.013, 1.116 | 1.089 +- 0.013, 1.081 | 1.045 +- 0.029, 1.027 |
| 0.85 ps, bit 1 | 0.914 +- 0.014, 0.932 | 0.944 +- 0.014, 0.928 | 0.944 +- 0.013, 0.933 | 0.907 +- 0.050, 0.943 |
| 0.40 ps, bit 0 | 1.106 +- 0.012, 1.099 | 1.090 +- 0.012, 1.074 | 1.012 +- 0.013, 1.026 | 1.041 +- 0.029, 0.991 |
| 0.40 ps, bit 1 | 0.977 +- 0.014, 0.977 | 0.983 +- 0.014, 0.967 | 0.965 +- 0.013, 0.959 | 0.906 +- 0.050, 0.956 |

- **F of every set.** The F of the tuning rows carry a chance error of 6 % each. My linear noise gives one expected F per set without chance:

| set | smallest margin | F, tuning rows (chance 6 %) | F, all test rows x 1 | twice the F of all test rows x 2 | F from my linear noise |
|---|---|---|---|---|---|
| C0-85 | 0.3049 | 39.45 | 36.96 | 35.62 | **35.8** |
| C0-40 | 0.2084 | 23.05 | 24.01 | 24.79 | **24.7** |
| HS-85 | 0.2853 | 31.89 | 33.26 | 33.18 | **33.5** |
| HS-40 | 0.1977 | 22.81 | 25.72 | 24.13 | **24.5** |
| G3-85 | 0.3040 | 28.94 | 28.62 | 29.11 | **29.2** |
| G3-40 | 0.2078 | 17.61 | 20.42 | 19.30 | **20.1** |
| G7-85 | 0.3005 | 18.46 | 18.60 | 17.55 | **18.9** |
| G7-40 | 0.2054 | 12.87 | 13.05 | 12.62 | **13.0** |
| ACC-85 | 0.3048 | 34.82 | 35.67 | 35.43 | **35.8** |
| ACC-40 | 0.2084 | 23.23 | 24.26 | 24.83 | **24.7** |
| SER-85 | 0.3040 | 32.17 | 29.05 | 28.34 | **29.2** |
| SER-40 | 0.2078 | 21.12 | 20.16 | 19.78 | **20.1** |

  The 24 spreads of the test rows over mine: 0.954 to 1.076, weighted mean 1.0099 +- 0.0036, chi-square 41 for 24 numbers. The small excess is a shift of the mean read by the noise, which a theory for weak noise does not have. It is 0.01 to 0.17 of the spread at noise x 1 and 0.07 to 0.31 at x 2 (largest: seven arms at 0.40 ps, 5 % of the margin). With it taken out the weighted mean is 1.0012 +- 0.0036 and chi-square 29 for 24 numbers (`mean_shift3.log`). So the noise in the rows has the strength that the plan asks for.
- **What this means for the F of the tuning rows.** G3-40 has 17.61 there; 20.1 is expected, and its test rows give 20.4. That F is low by chance. C0-85 (39.45, expected 35.8) and SER-85 (32.17, expected 29.2) are high by chance. No threshold and no count depends on this, but the stage's random number does: it is scaled with the spread of the tuning rows, so in SER-85 it is 10 % smaller than the spread that the test rows have (in SER-40 5 %, in the ACC sets it is 2 to 4 % larger).
- **Independence.** The noises of two arms of a group are not correlated (0.003, chance 0.0025), nor are those of a slot and the next (0.006, chance 0.003). The deviations are normal (kurtosis 3.05; largest of 225,792 numbers: 4.6 standard deviations).

## 5. Readings that I took, and remarks

Readings (fixed in `notes.md` before any count):

1. Test and loop rows have no noise-free row of their own in the plan. For their spread I took the noise-free output of an arm from the stored rows without noise, by slot number and by the bits held in this slot and the two before. Rows that give the same key agree to 3.6e-10. No slot was without such a value. No count of errors uses this.
2. "Wrong updates", "wrong sum bits" and "wrong carries" are held against the bits that the arms really had; beside it against the exact course. Both are 0 everywhere.
3. A word is wrong if a sum bit or the last carry differs from the exact sum of its two numbers.
4. Standard deviations are divided by the number of reads.

To be known when the driver's file is used, or when the two files are laid side by side:

- F in `noise_free_loop_rows` (ACC, SER) has no meaning (section 3 (a)).
- The rows of C0 are called "random" there. They are round 2's rows with Part VI's fixed sequence of inputs, 64 times with new noise. In my file these two sets are called C0-85 and C0-40 (there: "C0: A85-G-85", "C0: A40-G-40"), and the kind of their rows is "part_VI_sequence".
- Q1: the rule of A4 allows a fit where three inputs have a share between 0.02 and 0.98. Only three of the ten thresholds at noise x 2 pass (none at x 1), and they pass because one or two reads far off bring a third input inside these limits (33 of 34, 38 of 39 and 56 of 58 reads above). So the rule picks wide cases: the widths of the three fits (0.067, 0.080, 0.066) are 1.15 to 1.6 times the width that all reads give (0.042, 0.058). The width of A4 is the one to use.
- At the points with abs(y) = 0.006 the sign is left to chance, as A5 says: 39 of 64 right at noise x 1 and 34 of 64 at noise x 2 (corrected table).
- Levels that change in every slot miss the held level by up to 0.0097 M (A85, wide arm, 0.40 ps) and 0.0099 M (A85S, wide arm, 0.40 ps) in the noise-free rows. A7 expected at most 0.007 M. The noise of this arm is about 0.026 M at noise x 1. The driver's report gives 0.0098 M.

What I would change in the plan: nothing that would move a count. The fit of Q1 could be left out, and a noise-free row beside every test row would make the spread of the test rows independent of an additional table.

## 6. Not done

- **Whole rows were not run again.** My runs cover the first three slots of 100 sample rows out of 12,644 (the 18 table rows among them are whole rows). For all other rows the labels rest on section 4.1 and on the evidence per batch of 4.2.
- **I did not close the loop myself.** Sample loop rows were run with the levels that the stage wrote. That the loop did what the plan says follows from the stored reads and decisions (4.1) and from the driver's own second runs of 102 loop rows.
- The time step of 4.3 is the driver's array program on the processor. No graphics processor was allowed here. The program that shares nothing with it (4.4) ran on one grid (2.98 nm). Whether the outputs of the strip arm move with the grid was not tested by me.
- Later slots (4.4, the shape of the noise) were run for the standard width only.
- Of the driver's test rows I read only those of the noise at rest (TC4) again, not TC2, TC3 and TC5.
- C0: round 2's rows were proved by round 2's recount. Here I only checked that their noise-free outputs equal those of round 3 for the same bits (2.0e-10).
- The rows of the first code were not looked at. This was not my task.

## 7. Rule breaks

- Rule 5: about a dozen small checks, made up of a few lines or building this report, ran for a few seconds each without `OMP_NUM_THREADS` set. All longer programs had it set to 2.
- Rule 7: one single wait of 20 s (20:12 JST) to see whether a job had started. I waited for the other jobs with one blocking call per job on my own process.

No rule break, but to be known:

- Never more than two heavy jobs of mine ran at the same time. Beside them ran short check programs of mine (one thread, up to about 40 s each).
- Long outputs of my commands were stored by the command tool in its own folder, and I read them there. I wrote nothing outside my folder myself.
- Before the recount was frozen I searched the programs that wrote the rows for the word "seed" and saw those lines. They hold no reading rule and no result.

## 8. Closing checks

`end_checks3.log`, 24 December 2026, 20:47:07 JST, after my last heavy job had ended:

- Part VI's package: 601 files in the list, 601 on the disk, 0 missing, 0 new, 0 changed. Part V's package: 665 and 665, 0 missing, 0 new, 0 changed.
- Round 1's folder (`part7\model`): 1,900 files, the newest from 24 December 2026, 03:39:11 JST. No file is later than 03:50 JST.
- The 84 row files that were counted (80 of round 3, 4 of round 2) still have the hashes with which they were counted. No file of `model3\second` was written after my start.
- No `__pycache__` folder in round 1's folder, both packages, `model3\second`, `model2\second`, `model2\recount_second` and my folder.
- `recount3_second.json` still has the hash of section 2.
- No graphics processor, no network and no git command was used. No process of mine is running.

## 9. Axes, thresholds and clocks in detail

| set | axis | thresholds | margins (single arms, A2) | margins by the rule of 1.1 | levels that occurred: slots | inside their bounds | other read ends: smallest margin, smallest F at 38.864; at 46.864 |
|---|---|---|---|---|---|---|---|
| C0-85 | 326.0 | -0.1772, 0.4353 | 0.3057, 0.3049 | 0.3059, 0.3054 | 0: 4, 1: 8, 2: 4 | yes | 0.3046, 38.79; 0.2556, 29.37 |
| C0-40 | 318.5 | -0.1214, 0.2973 | 0.2089, 0.2084 | 0.2091, 0.2087 | 0: 4, 1: 8, 2: 4 | yes | 0.2081, 26.03; 0.1412, 18.30 |
| HS-85 at 0.236 | 328.0 | -0.1975, 0.3462 | 0.2713, 0.2707 | 0.2714, 0.2708 | 0: 31, 1: 72, 2: 25 | yes | 0.2704, 32.87; 0.2297, 27.10 |
| HS-85 at 0.260 | 326.5 | -0.2014, 0.3718 | 0.2860, 0.2853 | 0.2861, 0.2855 | 0: 34, 1: 55, 2: 39 | yes | 0.2850, 32.99; 0.2416, 30.65 |
| HS-85 at 0.267 | 326.0 | -0.2010, 0.3796 | 0.2897, 0.2890 | 0.2898, 0.2892 | 0: 35, 1: 64, 2: 29 | yes | 0.2887, 31.61; 0.2446, 27.48 |
| HS-40 at 0.338 | 316.5 | -0.1271, 0.2443 | 0.1851, 0.1848 | 0.1851, 0.1849 | 0: 25, 1: 58, 2: 45 | yes | 0.1844, 22.64; 0.1276, 15.88 |
| HS-40 at 0.375 | 314.5 | -0.1254, 0.2721 | 0.1981, 0.1977 | 0.1981, 0.1978 | 0: 35, 1: 75, 2: 18 | yes | 0.1973, 22.64; 0.1364, 18.95 |
| HS-40 at 0.380 | 314.5 | -0.1304, 0.2704 | 0.1997, 0.1993 | 0.1997, 0.1995 | 0: 33, 1: 59, 2: 36 | yes | 0.1989, 26.10; 0.1373, 15.85 |
| G3-85 | 326.0 | -0.4185, 0.1939, 0.8063 | 0.3053, 0.3046, 0.3040 | 0.3057, 0.3052, 0.3047 | 0: 19, 1: 37, 2: 52, 3: 20 | yes | 0.3032, 28.54; 0.2361, 20.15 |
| G3-40 | 318.5 | -0.2868, 0.1320, 0.5508 | 0.2087, 0.2083, 0.2078 | 0.2088, 0.2084, 0.2085 | 0: 18, 1: 50, 2: 46, 3: 14 | yes | 0.2072, 19.69; 0.1159, 11.98 |
| G7-85 | 326.0 | -1.3845, -0.7720, -0.1596, 0.4528, 1.0653, 1.6777, 2.2901 | 0.3044, 0.3038, 0.3031, 0.3025, 0.3018, 0.3012, 0.3005 | a level did not occur | 0: 3, 1: 6, 2: 29, 3: 30, 4: 36, 5: 20, 6: 4, 7: 0 | yes | 0.2988, 16.83; 0.1597, 10.03 |
| G7-40 | 319.0 | -0.9852, -0.5664, -0.1476, 0.2712, 0.6900, 1.1088, 1.5276 | 0.2080, 0.2076, 0.2072, 0.2067, 0.2063, 0.2059, 0.2054 | a level did not occur | 0: 0, 1: 8, 2: 15, 3: 38, 4: 42, 5: 16, 6: 8, 7: 1 | yes | 0.2040, 12.92; 0.0178, 1.12 |
| ACC-85 | 326.0 | -0.1771, 0.4354 | 0.3055, 0.3048 | 0.3057, 0.3050 | 0: 33, 1: 64, 2: 31 | yes | 0.3044, 34.84; 0.2554, 30.58 |
| ACC-40 | 318.5 | -0.1215, 0.2973 | 0.2088, 0.2084 | 0.2089, 0.2087 | 0: 30, 1: 65, 2: 33 | yes | 0.2079, 24.19; 0.1407, 17.54 |
| SER-85 | 326.0 | -0.4185, 0.1939, 0.8063 | 0.3053, 0.3046, 0.3040 | 0.3056, 0.3051, 0.3046 | 0: 15, 1: 43, 2: 56, 3: 14 | yes | 0.3032, 30.10; 0.2361, 22.64 |
| SER-40 | 318.5 | -0.2868, 0.1320, 0.5508 | 0.2087, 0.2083, 0.2078 | 0.2088, 0.2084, 0.2080 | 0: 14, 1: 39, 2: 51, 3: 24 | yes | 0.2072, 22.25; 0.1159, 10.74 |

Clocks of the strip-read arm (A3; limits of plan 2: speed at most 0.36, density at least 0.45, reported and not used for a choice):

| set, clock | speed, lowest density without noise | the same with noise (tuning rows) | margins | F | wrong outputs without noise, with noise |
|---|---|---|---|---|---|
| HS-85, 0.236 | 0.3169, 0.5208 | 0.3590, 0.4441 | 0.2713, 0.2707 | 32.05, 31.99 | 0, 0 of 128 |
| HS-85, 0.260 (nominal) | 0.3400, 0.4716 | 0.3859, 0.3920 | 0.2860, 0.2853 | 31.96, 31.89 | 0, 0 of 128 |
| HS-85, 0.267 | 0.3465, 0.4540 | 0.3914, 0.3782 | 0.2897, 0.2890 | 35.23, 35.15 | 0, 0 of 128 |
| HS-40, 0.338 | 0.3277, 0.5077 | 0.3862, 0.4426 | 0.1851, 0.1848 | 23.31, 23.27 | 0, 0 of 128 |
| HS-40, 0.375 (nominal) | 0.3548, 0.4630 | 0.4073, 0.3711 | 0.1981, 0.1977 | 22.85, 22.81 | 0, 0 of 128 |
| HS-40, 0.380 | 0.3582, 0.4552 | 0.4108, 0.3810 | 0.1997, 0.1993 | 25.40, 25.35 | 0, 0 of 128 |

C0, the ladder read beside Part VI's read on the same rows:

| set | read | margins | F, tuning rows | F, test rows x 1 | F, test rows x 2 | wrong, x 1 and x 2 |
|---|---|---|---|---|---|---|
| C0-85 | ladder read at 42.864 | 0.3057, 0.3049 | 39.55, 39.45 | 37.05, 36.96 | 17.86, 17.81 | 0, 0 of 1024 |
| C0-85 | Part VI's read at 38.864 (SUM, CARRY, OR), round 2's read end | 0.3049, 0.3048, 0.3056 | 37.23, 38.82, 38.92 | 36.48, 34.15, 34.23 | 17.48, 17.37, 17.41 | 0, 0 of 1024 |
| C0-85 | Part VI's read at 42.864 (SUM, CARRY, OR) | 0.3054, 0.3054, 0.3059 | 34.01, 39.52, 39.57 | 35.86, 37.02, 37.07 | 17.52, 17.84, 17.87 | 0, 0 of 1024 |
| C0-40 | ladder read at 42.864 | 0.2089, 0.2084 | 23.10, 23.05 | 24.07, 24.01 | 12.42, 12.39 | 0, 0 of 1024 |
| C0-40 | Part VI's read at 38.864 (SUM, CARRY, OR), round 2's read end | 0.2084, 0.2082, 0.2087 | 24.64, 26.04, 26.11 | 24.40, 23.55, 23.61 | 12.46, 11.49, 11.52 | 0, 0 of 1024 |
| C0-40 | Part VI's read at 42.864 (SUM, CARRY, OR) | 0.2088, 0.2087, 0.2091 | 24.22, 23.08, 23.12 | 24.34, 24.05, 24.09 | 12.66, 12.41, 12.43 | 0, 0 of 1024 |

## 10. Files

| file | what it is |
|---|---|
| `reader3.py`, `test_reader3.py` | the reader and its tests |
| `recount3_ladder.py`, `recount3_analogue.py`, `make_recount3.py` | the recount; `part_*.json` its two halves, `part_*_slots.npz` every read |
| `recount3_second.json` | the frozen recount |
| `compare3.py`, `compare3_rest.py`, `check_text3.py` | step 3 (`compare3_rest_v1.log`: first run with 29 differences that came from my comparison itself) |
| `check_rows3.py`, `prove_labels3.py`, `rerun3.py`, `own_model3.py`, `noise3.py` | step 4 |
| `test_compare3.py`, `test_planted3.py` | tests of the check itself |
| `make_report3.py`, `report_text3.md`, `text_*.md`, `end_checks3.py`, `notes.md` | this report, closing checks, notes |

SHA-256 of the data files:

| file | written (JST) | SHA-256 |
|---|---|---|
| `recount3_second.json` | 19:56:06 | `ee913805c494d60aceeeabad46624bfbe633e3988328c3276e3c6f2b5f064d2a` |
| `recount3_second_corrected.json` | 20:13:51 | `5f459a0af104258fe34457f0a262144c5723cf1711b109c9c923d2914b9ae48f` |
| `part_ladder.json` | 19:54:07 | `603eca6f4df4de83fcf27d10293d06fbcc140e9b985b316afdaf4a89898fb0d9` |
| `part_analogue.json` | 19:55:36 | `7f5e75b03419f224e1804ee8673214dec3351aaff42c6cebcda46c96d3a825d5` |
| `part_ladder_slots.npz` | 19:54:07 | `ca71bb8242b7b4c09ec2e507c34e1af5eab76a5b2f40c8ddff605330e950f4cf` |
| `part_analogue_slots.npz` | 19:55:36 | `5a66ddc6293f5c2021d5d2cf04215189651fbf492b209b71bb3a001112cf684e` |
| `compare3.json` | 19:57:15 | `73f7da4ac259b5abb5a3268bdd9fe73afbff2cf73d6dcb4f8d1bd25dc95f8b9a` |
| `compare3_rest.json` | 19:59:22 | `7769df961311e508bdc05dd7a0ae0d7d8955ce66cde8178a108e63753094e493` |
| `check_rows3.json` | 20:01:55 | `0a518953bcdbf23a4b2c8feae055ebc1a3ab23dea847c8f3a8b358b2041dd971` |
| `prove_labels3.json` | 20:03:22 | `bf2e9a43a48de906ebdb42cfa69a7594029de8838b099510059490c43f477b81` |
| `rerun3_A85.json` | 20:23:35 | `c672bc5e0bc78e14a4e7bf37d5851ab5a4459a894003cf4c313624ea90d6235b` |
| `rerun3_A85S.json` | 20:30:49 | `d6f3609cb7fb28227dc7f2510a27db6818ebda102a4c347ddf4c99542fb60bdb` |
| `own3_A85_0.85_2.json` | 20:12:27 | `11efb5f6125d8cb64311552da145966cc17422f300a57153b8bdb1f6e10c3ca1` |
| `own3_A85_0.40_2.json` | 20:17:33 | `7161c293808d7c4db957059a99e775d7ff2045a82e0722e157f8272203ff2fbc` |
| `own3_A85S_0.85_2.json` | 20:23:15 | `1830e3292060bc7460afffc85b9ab2a086d6619307edcddeffbdfdb33b8005c6` |
| `own3_A85S_0.40_2.json` | 20:28:20 | `6d7aeed30c9d20bcd2a2ec544af7ddb8655ca05ace56aac264d1a7e32a942086` |
| `own3b.json` | 20:39:40 | `ab0eb57144755aa45b14963ba2b67d35644c849c1ed9756a34bda7ebc1c0bc44` |
| `own3b_A85S.json` | 20:41:29 | `d4d5fe706525e74e3e27a788d20aa8d4bbd202261165a0bbc1e81850e0dd4cbc` |
| `noise3.json` | 20:41:37 | `55ee4f4dc312cfb8303c6457a48b80e0a1202ffbf09e6f19f44260ffd74d4123` |
