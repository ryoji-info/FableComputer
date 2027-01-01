# Provenance of the stored results

For every stored result of the study folder `model/`: the lane, the sitting, the program that wrote it, the device and the number format, the number of rows where the file gives it, the run time and the time of day. Written by the AI agents (Claude Opus 5.6) that assembled the package on 28 and 31 December 2026 and on 1 January 2027, from the result files themselves, the logs and notes of the study and the times of the files. Local paths and process numbers are left out.

How to read the tables

- **result**: file inside the folder named in the heading.
- **program**: in the same folder. "typed by hand": the file holds words or a list and no result of a run.
- **device and number format**: where the run behind the result took place. A program that only reads stored rows and writes tables ran on the processor.
- **rows**: entries of the file's list of rows, sets, cases or tests. One arm row is one arm of one pair of arms over its slots.
- **run time**: seconds that the file itself gives; with `~` the largest time that the program's log prints (the whole run can be a little longer); empty: not recorded, mostly programs of a few seconds.
- **stored**: the time (UTC+9) on 27 December 2026 at which the file was written for the last time, unless another day is named.

Machine: the author's workstation (Windows 11, one NVIDIA graphics processor with 12 GB). Two installations of Python 3.11.6 were used: numpy 2.4.6, scipy 1.17.1 and PyTorch 2.6.0+cu124 for everything on the graphics processor and for most programs without PyTorch; numpy 1.26.4, scipy 1.15.1 and PyTorch 2.6.0+cpu for the rows of the second code on the processor, the design program's first sitting, the kinetic programs and the small networks of the first sitting. Until 08:07 the library for the graphics processor could not be loaded, so everything before that time ran on the processor. The graphics processor was used by one job at a time (`model/common/with_gpu.py`).

Every program was written and started by AI: subagents, each with one lane, under one orchestrating session (Claude Fable 5.2). The model that each subagent reported:

| lane | sitting | time | model named by its system prompt | later system note |
|---|---|---|---|---|
| `first` | first; second | 03:30 to 05:35; 05:37 to 10:56 | Claude Opus 5.6 |  |
| `second` | first; first, taken over; second | 03:30 to 08:11; 08:12 to 08:59; 09:00 to 09:48 | Claude Opus 5.6 |  |
| `recount_first` | one | 10:57 to 11:58 | Claude Opus 5.6 |  |
| `recount_second` | one | 09:50 to 10:24 | Claude Opus 5.6 |  |
| `design` | first; second (two subagents) | 03:30 to 06:00; 10:23 to 10:46 and 16:55 to 19:07 | Claude Opus 5.6 |  |
| `physics` | one | 06:00 to 10:22 | Claude Opus 5.6 |  |
| `arch` | first | 03:30 to 04:42 | Claude Opus 5.6 |  |
| `arch2` | second | 17:00 to 17:43 | Claude Opus 5.6 |  |
| `err` | first | 04:42 to 10:20 | Claude Opus 5.6 | Opus 5.5, from about 05:13 |
| `err` | second (two subagents) | 10:25 to 10:46; 16:56 to 19:46 | Claude Opus 5.6 | Opus 5.5, both |
| `check` | one | 10:16 to 11:34 | Claude Opus 5.6 | Opus 5.5, at 11:16 |
| `pump` | one (two subagents) | 17:08 to 17:11; 17:15 to 19:37 | Claude Opus 5.6 |  |
| `photon` | one | 19:12 to 19:37 | Claude Opus 5.6 |  |

Which stored results were made again for this package, and with what difference: `CHANGES_FROM_THE_STUDY.md`, last section of each stage.

## The model work, round 1 (`model/`), 27 December 2026

### `model/first`: Part VII's first code, extended: every arm row on the processor (first code)

First sitting 03:30 to 05:35, second sitting 05:37 to 10:56. Lines with a time before 05:37 belong to the first sitting; the counts were written again at the end of the second.

The arm rows (one row is one arm over 17 slots; T0, `table` and `trim`: over fewer). `tune_nf`, `twin_nf`: without noise; `tune_n1`, `test_n1`: thermal noise; `test_n2`: twice the thermal noise. Run time: seconds of one thread, summed over the files; up to three processes ran side by side.

| rows | files | device and number format | arm rows | run time (s) | stored |
|---|---|---|---|---|---|
| `rows/A8-40/` test_n1 | 16 | processor, 64 bit | 512 | 1,137 | 06:17:05 to 09:56:52 |
| `rows/A8-40/` twin_nf | 16 | processor, 64 bit | 512 | 804 | 06:18:14 to 09:59:54 |
| `rows/A8-85/` test_n1 | 16 | processor, 64 bit | 512 | 1,013 | 06:12:37 to 09:50:48 |
| `rows/A8-85/` twin_nf | 16 | processor, 64 bit | 512 | 649 | 06:14:04 to 09:52:51 |
| `rows/B2-OO-40/` test_n1 | 16 | processor, 64 bit | 512 | 1,142 | 06:26:42 to 10:08:26 |
| `rows/B2-OO-40/` tune_n1 | 2 | processor, 64 bit | 64 | 223 | 06:25:58 to 06:26:05 |
| `rows/B2-OO-40/` tune_nf | 2 | processor, 64 bit | 64 | 142 | 06:24:14 to 06:24:52 |
| `rows/B2-OO-85/` test_n1 | 16 | processor, 64 bit | 512 | 1,258 | 06:22:18 to 10:04:21 |
| `rows/B2-OO-85/` tune_n1 | 2 | processor, 64 bit | 64 | 216 | 06:21:16 to 06:21:52 |
| `rows/B2-OO-85/` tune_nf | 2 | processor, 64 bit | 64 | 137 | 06:20:03 to 06:20:28 |
| `rows/B2-SG-40/` test_n1 | 32 | processor, 64 bit | 1,024 | 1,949 | 06:08:00 to 09:47:32 |
| `rows/B2-SG-40/` tune_n1 | 2 | processor, 64 bit | 64 | 161 | 06:07:22 to 06:07:44 |
| `rows/B2-SG-40/` tune_nf | 2 | processor, 64 bit | 64 | 81.8 | 06:06:06 to 06:06:30 |
| `rows/B2-SG-85/` test_n1 | 32 | processor, 64 bit | 1,024 | 2,289 | 06:03:19 to 09:40:57 |
| `rows/B2-SG-85/` tune_n1 | 2 | processor, 64 bit | 64 | 162 | 06:02:41 to 06:02:46 |
| `rows/B2-SG-85/` tune_nf | 2 | processor, 64 bit | 64 | 111 | 06:01:20 to 06:01:25 |
| `rows/fine/` 0.40 | 4 | processor, 64 bit | 128 | 912 | 10:42:20 to 10:49:35 |
| `rows/fine/` 0.85 | 4 | processor, 64 bit | 128 | 905 | 10:42:22 to 10:49:33 |
| `rows/R-OO-40/` test_n1 | 64 | processor, 64 bit | 2,048 | 6,468 | 05:00:35 to 08:30:43 |
| `rows/R-OO-40/` test_n2 | 32 | processor, 64 bit | 1,024 | 2,331 | 05:10:10 to 10:37:53 |
| `rows/R-OO-40/` tune_n1 | 4 | processor, 64 bit | 128 | 460 | 04:58:34 to 05:00:32 |
| `rows/R-OO-40/` tune_nf | 4 | processor, 64 bit | 128 | 226 | 04:09:43 to 04:10:25 |
| `rows/R-OO-85/` test_n1 | 64 | processor, 64 bit | 2,048 | 6,885 | 04:44:15 to 08:04:43 |
| `rows/R-OO-85/` test_n2 | 32 | processor, 64 bit | 1,024 | 2,074 | 04:52:51 to 10:29:55 |
| `rows/R-OO-85/` tune_n1 | 4 | processor, 64 bit | 128 | 452 | 04:40:54 to 04:42:45 |
| `rows/R-OO-85/` tune_nf | 4 | processor, 64 bit | 128 | 227 | 04:07:47 to 04:08:44 |
| `rows/R-SG-40/` test_n1 | 64 | processor, 64 bit | 2,048 | 7,350 | 04:27:11 to 07:35:25 |
| `rows/R-SG-40/` test_n2 | 32 | processor, 64 bit | 1,024 | 2,096 | 04:36:37 to 10:23:38 |
| `rows/R-SG-40/` tune_n1 | 4 | processor, 64 bit | 128 | 373 | 04:25:33 to 04:27:09 |
| `rows/R-SG-40/` tune_nf | 4 | processor, 64 bit | 128 | 235 | 04:06:49 to 04:07:46 |
| `rows/R-SG-85/` test_n1 | 64 | processor, 64 bit | 2,048 | 7,132 | 04:14:06 to 07:02:38 |
| `rows/R-SG-85/` test_n2 | 32 | processor, 64 bit | 1,024 | 2,421 | 04:20:41 to 10:17:25 |
| `rows/R-SG-85/` tune_n1 | 4 | processor, 64 bit | 128 | 351 | 04:12:56 to 04:14:06 |
| `rows/R-SG-85/` tune_nf | 4 | processor, 64 bit | 128 | 258 | 04:05:48 to 04:06:48 |
| `rows/S-SG-40/` test_n1 | 32 | processor, 64 bit | 1,024 | 3,384 | 05:55:25 to 09:18:57 |
| `rows/S-SG-40/` test_n2 | 16 | processor, 64 bit | 512 | 1,540 | 06:00:24 to 09:31:54 |
| `rows/S-SG-40/` tune_n1 | 2 | processor, 64 bit | 64 | 211 | 05:53:45 to 05:55:23 |
| `rows/S-SG-40/` tune_nf | 2 | processor, 64 bit | 64 | 158 | 05:42:08 to 05:43:21 |
| `rows/S-SG-85/` test_n1 | 32 | processor, 64 bit | 1,024 | 3,365 | 05:45:38 to 09:04:46 |
| `rows/S-SG-85/` test_n2 | 16 | processor, 64 bit | 512 | 1,636 | 05:51:52 to 09:25:21 |
| `rows/S-SG-85/` tune_n1 | 2 | processor, 64 bit | 64 | 265 | 05:45:38 to 05:45:39 |
| `rows/S-SG-85/` tune_nf | 2 | processor, 64 bit | 64 | 175 | 05:42:10 to 05:42:10 |
| `rows/T0-40/` a | 1 | processor, 64 bit | 8 | 4.5 | 04:02:52 to 04:02:52 |
| `rows/T0-40/` b | 2 | processor, 64 bit | 64 | 23.1 | 04:03:04 to 04:03:06 |
| `rows/T0-40/` c | 1 | processor, 64 bit | 16 | 5.2 | 04:03:09 to 04:03:09 |
| `rows/T0-40/` d | 2 | processor, 64 bit | 50 | 33.3 | 04:03:18 to 04:03:31 |
| `rows/T0-40/` e | 1 | processor, 64 bit | 12 | 5.3 | 04:03:23 to 04:03:23 |
| `rows/T0-85/` a | 1 | processor, 64 bit | 8 | 4.6 | 04:02:16 to 04:02:16 |
| `rows/T0-85/` b | 2 | processor, 64 bit | 64 | 26.6 | 04:02:25 to 04:02:29 |
| `rows/T0-85/` c | 1 | processor, 64 bit | 16 | 5.5 | 04:02:30 to 04:02:30 |
| `rows/T0-85/` d | 2 | processor, 64 bit | 50 | 36.8 | 04:02:42 to 04:02:54 |
| `rows/T0-85/` e | 1 | processor, 64 bit | 12 | 5.8 | 04:02:48 to 04:02:48 |
| `rows/tests/` hand | 1 | processor, 64 bit | 2 | 10.6 | 04:04:24 to 04:04:24 |
| `rows/U-40/` table_e+0.00 | 1 | processor, 64 bit | 8 | 5.2 | 05:16:21 to 05:16:21 |
| `rows/U-40/` table_e+0.01 | 1 | processor, 64 bit | 8 | 5.1 | 05:16:21 to 05:16:21 |
| `rows/U-40/` table_e+0.02 | 1 | processor, 64 bit | 8 | 4.8 | 05:16:25 to 05:16:25 |
| `rows/U-40/` table_e-0.01 | 1 | processor, 64 bit | 8 | 5.2 | 05:16:21 to 05:16:21 |
| `rows/U-40/` table_e-0.02 | 1 | processor, 64 bit | 8 | 5.3 | 05:16:15 to 05:16:15 |
| `rows/U-40/` test_n1_e+0.00_g01-08 | 6 | processor, 64 bit | 93 | 323 | 05:25:42 to 05:27:16 |
| `rows/U-40/` test_n1_e+0.00_g09-32 | 10 | processor, 64 bit | 292 | 742 | 08:44:33 to 08:47:47 |
| `rows/U-40/` test_n1_e+0.01_g01-08 | 4 | processor, 64 bit | 63 | 236 | 05:27:39 to 05:28:29 |
| `rows/U-40/` test_n1_e+0.01_g09-32 | 7 | processor, 64 bit | 200 | 509 | 08:48:51 to 08:50:35 |
| `rows/U-40/` test_n1_e+0.02_g01-08 | 2 | processor, 64 bit | 20 | 69.5 | 05:28:38 to 05:28:41 |
| `rows/U-40/` test_n1_e+0.02_g09-32 | 2 | processor, 64 bit | 33 | 91.3 | 08:50:39 to 08:51:37 |
| `rows/U-40/` test_n1_e-0.01_g01-08 | 4 | processor, 64 bit | 61 | 214 | 05:24:44 to 05:25:31 |
| `rows/U-40/` test_n1_e-0.01_g09-32 | 7 | processor, 64 bit | 193 | 463 | 08:41:47 to 08:43:46 |
| `rows/U-40/` test_n1_e-0.02_g01-08 | 2 | processor, 64 bit | 19 | 74.2 | 05:23:48 to 05:24:03 |
| `rows/U-40/` test_n1_e-0.02_g09-32 | 2 | processor, 64 bit | 50 | 121 | 08:40:59 to 08:41:15 |
| `rows/U-40/` trim | 28 | processor, 64 bit | 200 | 138 | 05:17:40 to 05:18:33 |
| `rows/U-85/` table_e+0.00 | 1 | processor, 64 bit | 8 | 5.3 | 05:16:10 to 05:16:10 |
| `rows/U-85/` table_e+0.01 | 1 | processor, 64 bit | 8 | 5.3 | 05:16:15 to 05:16:15 |
| `rows/U-85/` table_e+0.02 | 1 | processor, 64 bit | 8 | 5.3 | 05:16:15 to 05:16:15 |
| `rows/U-85/` table_e-0.01 | 1 | processor, 64 bit | 8 | 5.3 | 05:16:10 to 05:16:10 |
| `rows/U-85/` table_e-0.02 | 1 | processor, 64 bit | 8 | 5.3 | 05:16:10 to 05:16:10 |
| `rows/U-85/` test_n1_e+0.00_g01-08 | 6 | processor, 64 bit | 94 | 316 | 05:20:23 to 05:22:04 |
| `rows/U-85/` test_n1_e+0.00_g09-32 | 9 | processor, 64 bit | 284 | 649 | 08:34:44 to 08:37:21 |
| `rows/U-85/` test_n1_e+0.01_g01-08 | 5 | processor, 64 bit | 72 | 258 | 05:22:07 to 05:23:26 |
| `rows/U-85/` test_n1_e+0.01_g09-32 | 6 | processor, 64 bit | 176 | 406 | 08:38:25 to 08:39:43 |
| `rows/U-85/` test_n1_e+0.02_g01-08 | 1 | processor, 64 bit | 15 | 52.4 | 05:23:53 to 05:23:53 |
| `rows/U-85/` test_n1_e+0.02_g09-32 | 2 | processor, 64 bit | 54 | 127 | 08:40:29 to 08:40:33 |
| `rows/U-85/` test_n1_e-0.01_g01-08 | 4 | processor, 64 bit | 62 | 208 | 05:19:29 to 05:20:16 |
| `rows/U-85/` test_n1_e-0.01_g09-32 | 7 | processor, 64 bit | 211 | 475 | 08:31:54 to 08:33:52 |
| `rows/U-85/` test_n1_e-0.02_g01-08 | 1 | processor, 64 bit | 13 | 45.7 | 05:19:22 to 05:19:22 |
| `rows/U-85/` test_n1_e-0.02_g09-32 | 2 | processor, 64 bit | 43 | 103 | 08:31:09 to 08:31:14 |
| `rows/U-85/` trim | 32 | processor, 64 bit | 202 | 144 | 05:16:34 to 05:17:32 |
| all | 878 |  | 25,360 | 69,341 |  |

| result | program | device and number format | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `check8.json` | `check8.py` | processor, 64 bit |  |  | 10:38:17 |
| `check8_base.json` | `check8.py` | processor, 64 bit |  |  | 06:33:14 |
| `check_a8.json` | `check_a8.py` | processor, 64 bit |  |  | 10:38:12 |
| `check_a8_base.json` | `check_a8.py` | processor, 64 bit |  |  | 06:33:16 |
| `check_u8.json` | `check_u8.py` | processor, 64 bit |  |  | 10:38:13 |
| `contact8.json` | `contact8.py` | processor, 64 bit | 4 rows |  | 05:29:29 |
| `cut8_R-OO-40.json` | `sets8.py` (step and axis, stored before the first row with noise) | processor, 64 bit |  |  | 04:10:27 |
| `cut8_R-OO-85.json` | `sets8.py` (step and axis, stored before the first row with noise) | processor, 64 bit |  |  | 04:10:26 |
| `cut8_R-SG-40.json` | `sets8.py` (step and axis, stored before the first row with noise) | processor, 64 bit |  |  | 04:10:26 |
| `cut8_R-SG-85.json` | `sets8.py` (step and axis, stored before the first row with noise) | processor, 64 bit |  |  | 04:10:26 |
| `cut8_S-SG-40.json` | `sets8.py` (step and axis, stored before the first row with noise) | processor, 64 bit |  |  | 05:43:22 |
| `cut8_S-SG-85.json` | `sets8.py` (step and axis, stored before the first row with noise) | processor, 64 bit |  |  | 05:43:22 |
| `extra8.json` | `extra8.py` | processor, 64 bit |  |  | 10:55:41 |
| `fine8.json` | `fine8.py` | processor, 64 bit |  |  | 10:49:36 |
| `fine8_test.json` | `fine8.py` | processor, 64 bit |  |  | 06:44:59 |
| `noise8.json` | `noise8.py` | processor, 64 bit | 6 sets |  | 10:38:43 |
| `result8_first.json` | `result8.py` | processor, 64 bit | 12 sets |  | 10:56:26 |
| `rows_again.json` | `rows_again.py` | processor, 64 bit | 84 rows | 175.5 | 10:52:46 |
| `rows_again_slow.json` | `rows_again.py` | processor, 64 bit | 4 rows | 157.6 | 05:31:47 |
| `rows_again_slow_new.json` | `rows_again.py` | processor, 64 bit | 4 rows | 75.3 | 10:51:06 |
| `sets_base.json` | `sets8.py` | processor, 64 bit | 12 sets |  | 06:32:48 |
| `sets_first.json` | `sets8.py` | processor, 64 bit | 12 sets |  | 10:38:02 |
| `sitting2_check.json` | `sitting2_check.py` | processor, 64 bit | 4 rows | 20.5 | 05:38:13 |
| `t0_first.json` | `t0_8.py` | processor, 64 bit |  |  | 04:03:57 |
| `table8.json` | `sets8.py` | processor, 64 bit |  |  | 03:59:23 |
| `test_engines.json` | `tests8.py` | processor, 64 bit | 3 cases |  | 04:03:01 |
| `test_grid.json` | `tests8.py` | processor, 64 bit |  |  | 04:04:14 |
| `test_hand.json` | `tests8.py` | processor, 64 bit |  |  | 04:04:24 |
| `test_old.json` | `tests8.py` | processor, 64 bit | 6 rows |  | 04:00:08 |
| `u_first.json` | `u8.py` | processor, 64 bit |  |  | 10:38:03 |

### `model/second`: Part VII's second code, extended: arm rows on the processor and on the graphics processor (second code)

Three subagents one after the other: 03:30 to 08:11 (processor; stopped by the orchestrating session because the graphics processor could be used again), 08:12 to 08:59 (base sizes complete), 09:00 to 09:48 (second sitting, full sizes).

The arm rows (one row is one arm over 17 slots). `tune0`: without noise; `tune1`, `test1`: thermal noise; `test2`: twice the thermal noise; `twin1`: without noise, with the weights and inputs of the `test1` group of the same number. One batch on the graphics processor covers several files: its time is shared out by rows here (in the files the time of the batch stands).

| rows | files | device and number format | arm rows | run time (s) | stored |
|---|---|---|---|---|---|
| `rows/A8-40_` test1 | 16 | graphics processor, 32 bit | 512 | 16.6 | 09:03:44 to 09:20:32 |
| `rows/A8-40_` twin1 | 16 | graphics processor, 32 bit | 512 | 16.6 | 09:03:44 to 09:20:33 |
| `rows/A8-85_` test1 | 16 | graphics processor, 32 bit | 512 | 18.1 | 09:03:44 to 09:19:55 |
| `rows/A8-85_` twin1 | 16 | graphics processor, 32 bit | 512 | 17.6 | 09:03:44 to 09:20:32 |
| `rows/B2-OO-40_` test1 | 16 | graphics processor, 32 bit | 512 | 22.3 | 09:05:06 to 09:20:58 |
| `rows/B2-OO-40_` tune0 | 2 | graphics processor, 32 bit | 64 | 2.6 | 09:04:53 to 09:04:53 |
| `rows/B2-OO-40_` tune1 | 2 | graphics processor, 32 bit | 64 | 2.6 | 09:04:53 to 09:04:53 |
| `rows/B2-OO-85_` test1 | 16 | graphics processor, 32 bit | 512 | 20.3 | 09:05:06 to 09:20:58 |
| `rows/B2-OO-85_` tune0 | 2 | graphics processor, 32 bit | 64 | 2.1 | 09:03:44 to 09:03:44 |
| `rows/B2-OO-85_` tune1 | 2 | graphics processor, 32 bit | 64 | 2.6 | 09:04:53 to 09:04:53 |
| `rows/B2-SG-40_` test1 | 32 | graphics processor, 32 bit | 1,024 | 40.6 | 09:04:37 to 09:19:55 |
| `rows/B2-SG-40_` tune0 | 2 | graphics processor, 32 bit | 64 | 2.1 | 09:03:43 to 09:03:43 |
| `rows/B2-SG-40_` tune1 | 2 | graphics processor, 32 bit | 64 | 2.1 | 09:03:43 to 09:03:44 |
| `rows/B2-SG-85_` test1 | 32 | graphics processor, 32 bit | 1,024 | 44.7 | 09:04:36 to 09:19:14 |
| `rows/B2-SG-85_` tune0 | 2 | graphics processor, 32 bit | 64 | 2.1 | 09:03:43 to 09:03:43 |
| `rows/B2-SG-85_` tune1 | 2 | graphics processor, 32 bit | 64 | 2.1 | 09:03:43 to 09:03:43 |
| `rows/R-OO-40_` test1 | 16 | graphics processor, 64 bit | 512 | 338 | 08:32:18 to 08:43:07 |
| `rows/R-OO-40_` test1 | 48 | graphics processor, 32 bit | 1,536 | 64.7 | 09:12:00 to 09:12:48 |
| `rows/R-OO-40_` test2 | 8 | graphics processor, 64 bit | 256 | 174 | 08:43:07 to 08:45:19 |
| `rows/R-OO-40_` test2 | 24 | graphics processor, 32 bit | 768 | 33.8 | 09:12:48 to 09:13:02 |
| `rows/R-OO-40_` tune0 | 4 | processor, 32 bit | 128 | 1,337 | 07:44:01 to 07:49:59 |
| `rows/R-OO-40_` tune1 | 4 | processor, 32 bit | 128 | 1,880 | 07:53:47 to 08:01:28 |
| `rows/R-OO-85_` test1 | 3 | processor, 32 bit | 96 | 1,493 | 08:05:40 to 08:10:05 |
| `rows/R-OO-85_` test1 | 13 | graphics processor, 64 bit | 416 | 270 | 08:32:17 to 08:32:18 |
| `rows/R-OO-85_` test1 | 48 | graphics processor, 32 bit | 1,536 | 64.5 | 09:10:25 to 09:11:13 |
| `rows/R-OO-85_` test2 | 8 | graphics processor, 64 bit | 256 | 166 | 08:43:07 to 08:43:07 |
| `rows/R-OO-85_` test2 | 24 | graphics processor, 32 bit | 768 | 32.3 | 09:11:13 to 09:12:00 |
| `rows/R-OO-85_` tune0 | 4 | processor, 32 bit | 128 | 1,395 | 07:25:37 to 07:31:15 |
| `rows/R-OO-85_` tune1 | 4 | processor, 32 bit | 128 | 2,114 | 07:36:19 to 07:44:39 |
| `rows/R-SG-40_` test1 | 16 | processor, 32 bit | 512 | 6,615 | 06:00:16 to 06:35:30 |
| `rows/R-SG-40_` test1 | 48 | graphics processor, 32 bit | 1,536 | 62.4 | 09:08:03 to 09:08:49 |
| `rows/R-SG-40_` test2 | 8 | processor, 32 bit | 256 | 4,459 | 07:02:20 to 07:23:28 |
| `rows/R-SG-40_` test2 | 24 | graphics processor, 32 bit | 768 | 32.6 | 09:08:49 to 09:09:01 |
| `rows/R-SG-40_` tune0 | 4 | processor, 32 bit | 128 | 1,367 | 05:01:39 to 05:07:14 |
| `rows/R-SG-40_` tune1 | 4 | processor, 32 bit | 128 | 1,953 | 05:09:34 to 05:17:25 |
| `rows/R-SG-85_` test1 | 16 | processor, 32 bit | 512 | 7,318 | 05:21:58 to 05:59:36 |
| `rows/R-SG-85_` test1 | 48 | graphics processor, 32 bit | 1,536 | 63.6 | 09:06:31 to 09:07:17 |
| `rows/R-SG-85_` test2 | 8 | processor, 32 bit | 256 | 4,217 | 06:38:07 to 07:01:22 |
| `rows/R-SG-85_` test2 | 24 | graphics processor, 32 bit | 768 | 31.2 | 09:07:17 to 09:08:03 |
| `rows/R-SG-85_` tune0 | 4 | processor, 64 bit | 128 | 3,146 | 04:45:12 to 05:00:20 |
| `rows/R-SG-85_` tune1 | 4 | processor, 32 bit | 128 | 2,174 | 04:30:54 to 04:55:45 |
| `rows/S-SG-40_` test1 | 32 | graphics processor, 32 bit | 1,024 | 47.7 | 09:04:36 to 09:17:30 |
| `rows/S-SG-40_` test2 | 16 | graphics processor, 32 bit | 512 | 22.5 | 09:04:36 to 09:17:45 |
| `rows/S-SG-40_` tune0 | 2 | graphics processor, 32 bit | 64 | 2.1 | 09:03:43 to 09:03:43 |
| `rows/S-SG-40_` tune1 | 2 | graphics processor, 32 bit | 64 | 2.1 | 09:03:43 to 09:03:43 |
| `rows/S-SG-40_` twin1 | 4 | graphics processor, 32 bit | 128 | 4.7 | 09:17:45 to 09:17:45 |
| `rows/S-SG-85_` test1 | 32 | graphics processor, 32 bit | 1,024 | 49.6 | 09:04:35 to 09:16:38 |
| `rows/S-SG-85_` test2 | 16 | graphics processor, 32 bit | 512 | 24.7 | 09:04:36 to 09:17:29 |
| `rows/S-SG-85_` tune0 | 2 | graphics processor, 32 bit | 64 | 2.1 | 09:03:43 to 09:03:43 |
| `rows/S-SG-85_` tune1 | 2 | graphics processor, 32 bit | 64 | 2.1 | 09:03:43 to 09:03:43 |
| `rows/S-SG-85_` twin1 | 4 | graphics processor, 32 bit | 128 | 4.7 | 09:17:45 to 09:17:45 |
| `rows/U-40_` test1 | 32 | graphics processor, 32 bit | 1,024 | 54.3 | 08:47:35 to 09:15:01 |
| `rows/U-85_` test1 | 32 | graphics processor, 32 bit | 1,024 | 54.2 | 08:47:35 to 09:15:00 |
| all | 768 |  | 24,576 | 41,289 |  |

| result | program | device and number format | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `noise_facts8.json` | `noise_facts8.py` | processor (reads stored rows) | 20 sets |  | 09:47:07 |
| `read_ends8.json` | `read_ends8.py` | processor (reads stored rows) | 18 rows |  | 09:47:50 |
| `result8_second.json` | `drive8.py` | processor (reads stored rows) | 12 sets |  | 09:48:45 |
| `sets8b.json` | `sets8b.py` | processor (reads stored rows) | 8 sets |  | 09:46:44 |
| `summary8.json` | `summary8.py` | processor (reads stored rows) |  |  | 09:48:37 |
| `t0.json` | `t0.py` | processor (reads stored rows) |  |  | 04:14:30 |
| `table_sizes.json` | `t0.py` | processor (reads stored rows) |  |  | 04:14:30 |
| `tests8.json` | `tests8.py` | processor (reads stored rows) |  |  | 04:33:38 |
| `tests_card8.json` | `tests_card8.py` | graphics processor against processor | 34 rows |  | 08:53:03 |
| `tests_list.json` | `tests_list.py` | processor (reads stored rows) | 36 entries |  | 09:47:04 |
| `u8.json` | `u8.py` | processor (reads stored rows) |  |  | 09:46:41 |
| `u_rates8.json` | `u_rates8.py` | processor (reads stored rows) | 12 rows |  | 09:47:48 |
| `logs/again_processor.log` | `again8.py` | processor, in the format of the file |  |  | 08:57:04 |
| `logs/again_processor_2.log` | `again8.py` | processor, in the format of the file |  |  | 09:05:16 |
| `logs/all_sets8.md` | `summary8.py` | processor (reads stored rows) |  |  | 09:48:37 |
| `logs/card_again_1.log` | `again8.py` | graphics processor, in the format of the file |  | ~80 | 08:54:44 |
| `logs/card_again_2.log` | `again8.py` | graphics processor, in the format of the file |  | ~57 | 09:02:27 |
| `logs/card_again_3.log` | `again8.py` | graphics processor, in the format of the file |  | ~16 | 09:41:44 |
| `logs/engines8.md` | `summary8.py` | processor (reads stored rows) |  |  | 09:48:37 |
| `logs/f4_against_f8.md` | `scratch/f4_against_f8.py` | processor (reads stored rows) |  |  | 08:49:21 |
| `logs/facts8.md` | `facts8.py` | processor (reads stored rows) |  |  | 09:48:02 |
| `logs/files8.md` | `scratch/files_table.py` | processor (reads stored rows) |  |  | 09:48:05 |
| `logs/final_facts.txt` | `scratch/final_facts.py` | processor (reads stored rows) |  |  | 09:48:39 |
| `logs/noise_by_slot.md` | `scratch/noise_by_slot.py` | processor (reads stored rows) |  |  | 09:48:04 |
| `logs/noise_facts8.md` | `noise_facts8.py` | processor (reads stored rows) |  |  | 09:47:07 |
| `logs/own_check8b.txt` | `scratch/own_check8b.py` | processor (reads stored rows) |  |  | 09:47:03 |
| `logs/paper_tables8.md` | `summary8.py` | processor (reads stored rows) |  |  | 09:48:37 |
| `logs/read_ends8.md` | `read_ends8.py` | processor (reads stored rows) |  |  | 09:47:50 |
| `logs/sets8.md` | `drive8.py` | processor (reads stored rows) |  |  | 09:48:45 |
| `logs/sets8_base_size.md` | `drive8.py` | processor (reads stored rows) |  |  | 08:58:55 |
| `logs/sets8b.md` | `sets8b.py` | processor (reads stored rows) |  |  | 09:46:44 |
| `logs/sets8b_base_size.md` | `sets8b.py` | processor (reads stored rows) |  |  | 09:06:04 |
| `logs/summary8.md` | `facts8.py` | processor (reads stored rows) |  |  | 09:48:02 |
| `logs/t0.md` | `t0.py` | processor (reads stored rows) |  |  | 04:14:30 |
| `logs/tests8.md` | `tests8.py` | processor (reads stored rows) |  |  | 04:33:38 |
| `logs/tests_card8.md` | `tests_card8.py` | graphics processor against processor |  |  | 08:53:03 |
| `logs/tests_list.md` | `tests_list.py` | processor (reads stored rows) |  |  | 09:47:04 |
| `logs/text_check8.txt` | `scratch/text_check8.py` | processor (reads stored rows) |  |  | 09:48:07 |
| `logs/u8.md` | `u8.py` | processor (reads stored rows) |  |  | 09:46:41 |
| `logs/u8_base_size.md` | `u8.py` | processor (reads stored rows) |  |  | 08:57:23 |
| `logs/u_rates8.md` | `u_rates8.py` | processor (reads stored rows) |  |  | 09:47:48 |
| `raw/card_f4_hs.json` | `tests_card8.py` | graphics processor, 32 bit | 24 rows | 3.3 | 08:36:19 |
| `raw/card_f4_length.json` | `tests_card8.py` | graphics processor, 32 bit | 64 rows | 4.5 | 08:36:33 |
| `raw/card_f4_noise.json` | `tests_card8.py` | graphics processor, 32 bit | 64 rows | 3.2 | 08:36:27 |
| `raw/card_f4_sizes.json` | `tests_card8.py` | graphics processor, 32 bit | 8 rows | 1.1 | 08:36:20 |
| `raw/card_f4_t0.json` | `tests_card8.py` | graphics processor, 32 bit | 352 rows | 1.8 | 08:36:28 |
| `raw/card_f4_tune.json` | `tests_card8.py` | graphics processor, 32 bit | 128 rows | 3.1 | 08:36:23 |
| `raw/card_f8_hs.json` | `tests_card8.py` | graphics processor, 64 bit | 24 rows | 23.8 | 08:22:47 |
| `raw/card_f8_length.json` | `tests_card8.py` | graphics processor, 64 bit | 56 rows | 18.1 | 08:25:45 |
| `raw/card_f8_noise.json` | `tests_card8.py` | graphics processor, 64 bit | 64 rows | 44.7 | 08:24:49 |
| `raw/card_f8_sizes.json` | `tests_card8.py` | graphics processor, 64 bit | 8 rows | 16.8 | 08:23:04 |
| `raw/card_f8_t0.json` | `tests_card8.py` | graphics processor, 64 bit | 352 rows | 37.2 | 08:25:27 |
| `raw/card_f8_tune.json` | `tests_card8.py` | graphics processor, 64 bit | 128 rows | 60.1 | 08:24:04 |
| `raw/grid_1_40.json` | `tests8.py` | processor, 64 bit | 4 rows | 18.6 | 04:14:23 |
| `raw/grid_1_85.json` | `tests8.py` | processor, 64 bit | 4 rows | 18.3 | 04:14:23 |
| `raw/grid_2_40.json` | `tests8.py` | processor, 64 bit | 4 rows | 60.9 | 04:15:23 |
| `raw/grid_2_85.json` | `tests8.py` | processor, 64 bit | 4 rows | 60.3 | 04:15:05 |
| `raw/hs_f4_40_free.json` | `tests8.py` | processor, 32 bit | 4 rows | 115.4 | 04:04:25 |
| `raw/hs_f4_40_noise.json` | `tests8.py` | processor, 32 bit | 8 rows | 172.6 | 04:03:23 |
| `raw/hs_f4_85_free.json` | `tests8.py` | processor, 32 bit | 4 rows | 125.6 | 04:00:31 |
| `raw/hs_f4_85_noise.json` | `tests8.py` | processor, 32 bit | 8 rows | 142.1 | 03:58:53 |
| `raw/hs_f8_40_free.json` | `tests8.py` | processor, 64 bit | 4 rows | 141 | 04:02:30 |
| `raw/hs_f8_40_noise.json` | `tests8.py` | processor, 64 bit | 8 rows | 238.9 | 04:02:52 |
| `raw/hs_f8_85_free.json` | `tests8.py` | processor, 64 bit | 4 rows | 114.3 | 03:58:25 |
| `raw/hs_f8_85_noise.json` | `tests8.py` | processor, 64 bit | 8 rows | 217.9 | 04:00:09 |
| `raw/ref.json` | `tests8.py` | processor, 64 bit | 4 entries |  | 04:24:47 |
| `raw/t0_change_40_1.json` | `t0.py` | processor, 64 bit | 8 rows | 27.5 | 04:13:59 |
| `raw/t0_change_85_1.json` | `t0.py` | processor, 64 bit | 8 rows | 31 | 04:13:32 |
| `raw/t0_held_40_1.json` | `t0.py` | processor, 64 bit | 8 rows | 27.6 | 04:13:58 |
| `raw/t0_held_85_1.json` | `t0.py` | processor, 64 bit | 8 rows | 31.1 | 04:13:30 |
| `raw/t0_history_40_1.json` | `t0.py` | processor, 64 bit | 32 rows | 144 | 04:09:48 |
| `raw/t0_history_40_2.json` | `t0.py` | processor, 64 bit | 32 rows | 140.7 | 04:09:48 |
| `raw/t0_history_85_1.json` | `t0.py` | processor, 64 bit | 32 rows | 154.5 | 04:07:24 |
| `raw/t0_history_85_2.json` | `t0.py` | processor, 64 bit | 32 rows | 153.3 | 04:07:23 |
| `raw/t0_inner_40_1.json` | `t0.py` | processor, 64 bit | 12 rows | 41.9 | 04:13:41 |
| `raw/t0_inner_85_1.json` | `t0.py` | processor, 64 bit | 12 rows | 50.5 | 04:12:59 |
| `raw/t0_random_40_1.json` | `t0.py` | processor, 64 bit | 4 rows | 101.2 | 04:13:01 |
| `raw/t0_random_85_1.json` | `t0.py` | processor, 64 bit | 4 rows | 100.7 | 04:12:59 |
| `raw/t0_size_40_1.json` | `t0.py` | processor, 64 bit | 32 rows | 94 | 04:11:18 |
| `raw/t0_size_40_2.json` | `t0.py` | processor, 64 bit | 32 rows | 91.6 | 04:11:20 |
| `raw/t0_size_40_3.json` | `t0.py` | processor, 64 bit | 20 rows | 74.9 | 04:12:08 |
| `raw/t0_size_85_1.json` | `t0.py` | processor, 64 bit | 32 rows | 157.9 | 04:07:27 |
| `raw/t0_size_85_2.json` | `t0.py` | processor, 64 bit | 32 rows | 141.6 | 04:09:44 |
| `raw/t0_size_85_3.json` | `t0.py` | processor, 64 bit | 20 rows | 65.6 | 04:10:54 |
| `raw/u_table_40_eps+00_01.json` | `u8.py` | processor, 64 bit | 8 rows | 35.6 | 08:25:00 |
| `raw/u_table_40_eps+10_01.json` | `u8.py` | processor, 64 bit | 8 rows | 32.1 | 08:25:25 |
| `raw/u_table_40_eps+20_01.json` | `u8.py` | processor, 64 bit | 8 rows | 32.2 | 08:25:32 |
| `raw/u_table_40_eps-10_01.json` | `u8.py` | processor, 64 bit | 8 rows | 34.7 | 08:24:53 |
| `raw/u_table_40_eps-20_01.json` | `u8.py` | processor, 64 bit | 8 rows | 34 | 08:24:24 |
| `raw/u_table_85_eps+00_01.json` | `u8.py` | processor, 64 bit | 8 rows | 31.8 | 08:23:47 |
| `raw/u_table_85_eps+10_01.json` | `u8.py` | processor, 64 bit | 8 rows | 34.1 | 08:23:50 |
| `raw/u_table_85_eps+20_01.json` | `u8.py` | processor, 64 bit | 8 rows | 30.8 | 08:24:18 |
| `raw/u_table_85_eps-10_01.json` | `u8.py` | processor, 64 bit | 8 rows | 35.1 | 08:23:16 |
| `raw/u_table_85_eps-20_01.json` | `u8.py` | processor, 64 bit | 8 rows | 34.2 | 08:23:15 |
| `raw/u_trim1_40_eps+10_01.json` | `u8.py` | graphics processor, 64 bit | 22 rows | 7.7 | 08:46:35 |
| `raw/u_trim1_40_eps+20_01.json` | `u8.py` | graphics processor, 64 bit | 22 rows | 7.9 | 08:46:35 |
| `raw/u_trim1_40_eps-10_01.json` | `u8.py` | graphics processor, 64 bit | 22 rows | 7.6 | 08:46:35 |
| `raw/u_trim1_40_eps-20_01.json` | `u8.py` | graphics processor, 64 bit | 22 rows | 8.4 | 08:46:35 |
| `raw/u_trim1_85_eps+10_01.json` | `u8.py` | graphics processor, 64 bit | 22 rows | 7.7 | 08:46:35 |
| `raw/u_trim1_85_eps+20_01.json` | `u8.py` | graphics processor, 64 bit | 22 rows | 7.9 | 08:46:35 |
| `raw/u_trim1_85_eps-10_01.json` | `u8.py` | graphics processor, 64 bit | 22 rows | 7.6 | 08:46:35 |
| `raw/u_trim1_85_eps-20_01.json` | `u8.py` | graphics processor, 64 bit | 22 rows | 8.4 | 08:46:35 |
| `raw/u_trim2_40_eps+10_01.json` | `u8.py` | graphics processor, 64 bit | 6 rows | 3.4 | 08:46:50 |
| `raw/u_trim2_40_eps+20_01.json` | `u8.py` | graphics processor, 64 bit | 6 rows | 3.5 | 08:46:50 |
| `raw/u_trim2_40_eps-10_01.json` | `u8.py` | graphics processor, 64 bit | 6 rows | 3.4 | 08:46:50 |
| `raw/u_trim2_40_eps-20_01.json` | `u8.py` | graphics processor, 64 bit | 6 rows | 3.5 | 08:46:50 |
| `raw/u_trim2_85_eps+10_01.json` | `u8.py` | graphics processor, 64 bit | 6 rows | 3.4 | 08:46:50 |
| `raw/u_trim2_85_eps+20_01.json` | `u8.py` | graphics processor, 64 bit | 6 rows | 3.5 | 08:46:50 |
| `raw/u_trim2_85_eps-10_01.json` | `u8.py` | graphics processor, 64 bit | 6 rows | 3.4 | 08:46:50 |
| `raw/u_trim2_85_eps-20_01.json` | `u8.py` | graphics processor, 64 bit | 3 rows | 3.5 | 08:46:50 |
| `raw/u_trim3_40_eps+10_01.json` | `u8.py` | graphics processor, 64 bit | 4 rows | 3.4 | 08:47:04 |
| `raw/u_trim3_40_eps+20_01.json` | `u8.py` | graphics processor, 64 bit | 4 rows | 3.4 | 08:47:04 |
| `raw/u_trim3_40_eps-10_01.json` | `u8.py` | graphics processor, 64 bit | 4 rows | 3.4 | 08:47:04 |
| `raw/u_trim3_40_eps-20_01.json` | `u8.py` | graphics processor, 64 bit | 4 rows | 3.4 | 08:47:04 |
| `raw/u_trim3_85_eps+10_01.json` | `u8.py` | graphics processor, 64 bit | 4 rows | 3.4 | 08:47:04 |
| `raw/u_trim3_85_eps+20_01.json` | `u8.py` | graphics processor, 64 bit | 4 rows | 3.4 | 08:47:04 |
| `raw/u_trim3_85_eps-10_01.json` | `u8.py` | graphics processor, 64 bit | 4 rows | 3.4 | 08:47:04 |
| `raw/u_trim3_85_eps-20_01.json` | `u8.py` | graphics processor, 64 bit | 2 rows | 3.4 | 08:47:04 |
| `rows/choice8_*.json` (10 files) | `drive8.py` (step and axis, stored before the first test row) | processor (reads stored rows) |  |  | 05:00:21 to 09:04:53 |
| `scratch/cross_S-SG-40_tune0_g01.json` | `scratch/card_rows_on_processor.py` | processor, 64 bit, against stored rows of the graphics processor, 32 bit |  | 375.7 | 09:16:44 |
| `scratch/cross_S-SG-40_tune1_g01.json` | `scratch/card_rows_on_processor.py` | processor, 64 bit, against stored rows of the graphics processor, 32 bit |  | 683.5 | 09:21:52 |
| `scratch/f4_against_f8.json` | `scratch/f4_against_f8.py` | both number formats compared | 4 rows |  | 08:49:21 |
| `scratch/f4_rows.json` | `scratch/f4_against_f8.py` | graphics processor, 32 bit |  | 62.1 | 08:49:19 |
| `scratch/f8_new_sets.json` | `scratch/f8_check_new_sets.py` | graphics processor, 64 bit, against stored rows in 32 bit |  | 245.7 | 09:46:20 |
| `scratch/noise_law.json` | `scratch/noise_law.py` | processor (reads stored rows) |  |  | 04:36:15 |
| `scratch/recheck8.json` | `scratch/own_check8.py` | processor (reads stored rows) | 2 entries |  | 09:46:59 |
| `scratch/recheck8b.json` | `scratch/own_check8b.py` | processor (reads stored rows) | 2 entries |  | 09:47:03 |
| `scratch/recheck_u8.json` | `scratch/own_check_u8.py` | processor (reads stored rows) | 2 entries |  | 09:47:01 |
| `scratch/result8_second_as_of_0900.json` | `drive8.py` (state after the first sitting) | processor (reads stored rows) | 4 sets |  | 08:58:55 |
| `scratch/sets8b_base_size.json` | `sets8b.py` | processor (reads stored rows) | 8 sets |  | 09:06:04 |
| `scratch/takeover_R-OO-85_test1_g03.json` | `scratch/takeover_rerun.py` | processor, 32 bit | 2 rows | 276.5 | 08:20:21 |
| `scratch/takeover_R-SG-40_test2_g07.json` | `scratch/takeover_rerun.py` | processor, 32 bit | 2 rows | 320.2 | 08:21:05 |
| `scratch/takeover_R-SG-85_tune0_g01.json` | `scratch/takeover_rerun.py` | processor, 64 bit | 2 rows | 375.8 | 08:22:00 |
| `scratch/u8_base_size.json` | `u8.py` | processor (reads stored rows) |  |  | 08:57:23 |
| `scratch/u_twin_U-40_g27.json` | `scratch/u_twin_check.py` | processor, 32 bit |  | 444 | 09:35:39 |
| `scratch/u_twin_U-85_g01.json` | `scratch/u_twin_check.py` | processor, 32 bit |  | 438.9 | 09:35:34 |

Random numbers: the engines of the graphics processor draw 601 numbers across an arm, as Part VII's code did; the processor's engine drew 601 in the groups 1 and 2 of R-SG-85 `tune1` and 72 + 32 in all other rows with noise. Each file's head names its engine, number format and random numbers (`ROWS8.md`, Section 2).

### `model/recount_first`: blind recount of the first code's rows

One sitting, 10:57 to 11:58. The recount was complete and stored at 11:05:39, before any reader, table or result of the first code was opened; `blind/` holds that state.

| result | program | device and number format | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `check_claims8.json` | `check_claims8.py` | processor, 64 bit |  |  | 11:17:42 |
| `check_report8.json` | `check_report8.py` | processor, 64 bit |  |  | 11:16:17 |
| `check_rows8.json` | `check_rows8.py` | processor, 64 bit |  |  | 11:07:09 |
| `compare8.json` | `compare8.py` | processor, 64 bit |  |  | 11:08:41 |
| `compare8b.json` | `compare8b.py` | processor, 64 bit |  |  | 11:12:52 |
| `compare8b.log` | `compare8b.py` | processor, 64 bit |  |  | 11:12:52 |
| `extra_checks8.json` | `extra_checks8.py` | processor, 64 bit |  |  | 11:53:46 |
| `manifest_rows.json` | `manifest.py` | processor, 64 bit |  |  | 11:01:21 |
| `manifest_rows_end.json` | `manifest.py` | processor, 64 bit |  |  | 11:58:11 |
| `more8.json` | `more8.py` | processor, 64 bit |  |  | 11:57:18 |
| `recount8_first.json` | `recount8.py` | processor, 64 bit | 12 sets | 2.6 | 11:05:27 |
| `recount8_first.txt` | `recount8.py` | processor, 64 bit |  |  | 11:05:31 |
| `recount8_wrong_reads.json` | `recount8.py` | processor, 64 bit |  |  | 11:05:27 |
| `report_tables.md` | `build_report8.py` | processor, 64 bit |  |  | 11:58:38 |
| `rerun8.json` | `rerun8.py` | processor, 64 bit |  |  | 11:53:39 |
| `rerun_plan.json` | `rerun8.py` | processor, 64 bit |  |  | 11:14:37 |
| `tests_again_fine.json` | `tests_again8.py` | processor, 64 bit | 4 rows | 29.8 | 11:55:35 |
| `tests_again_grid.json` | `tests_again8.py` | processor, 64 bit |  |  | 11:54:26 |
| `tests_again_old.json` | `tests_again8.py` | processor, 64 bit | 12 rows | 39.6 | 11:55:06 |
| `tests_again_slow.json` | `tests_again8.py` | processor, 64 bit | 6 rows | 76.1 | 11:56:51 |
| `tests_again_start.json` | `tests_again8.py` | processor, 64 bit |  |  | 11:53:51 |
| `blind/recount8_first.json` | `recount8.py` | processor, 64 bit | 12 sets | 2.6 | 11:05:27 |
| `blind/recount8_first.txt` | `recount8.py` | processor, 64 bit |  |  | 11:05:31 |
| `blind/recount8_wrong_reads.json` | `recount8.py` | processor, 64 bit |  |  | 11:05:27 |
| `rerun/batch_000.json` to `rerun/batch_104.json` (105 files) | `rerun8.py` | processor, 64 bit | 2,973 | 4,516 | 11:14:46 to 11:53:22 |

### `model/recount_second`: blind recount of the second code's rows

One sitting, 09:50 to 10:24. The recount was stored at 09:59:23, before any reader, table or result of the second code was opened.

| result | program | device and number format | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `cause_checks.json` | `cause_checks.py` | processor (reads stored rows) |  |  | 10:12:57 |
| `checks8_more.json` | `check_more.py` | processor (reads stored rows) |  |  | 10:10:27 |
| `checks8_rows.json` | `check_rows.py` | processor (reads stored rows) | 21 tests |  | 10:02:01 |
| `checks8_tests.json` | `check_tests.py` | processor (reads stored rows) |  |  | 10:02:51 |
| `compare8_more.json` | `compare_more.py` | processor (reads stored rows) |  |  | 10:21:38 |
| `compare8_second.json` | `compare8.py` | processor (reads stored rows) |  |  | 10:04:44 |
| `rates_drawn.json` | `rates_drawn.py` | processor (reads stored rows) |  |  | 10:22:23 |
| `recount8_second.json` | `recount8.py` | processor (reads stored rows) | 12 sets |  | 09:59:23 |
| `recount8_second_tables.txt` | `recount8.py` | processor (reads stored rows) |  |  | 10:00:08 |
| `rerun8_result.json` | `rerun8.py` | processor (reads stored rows) |  |  | 10:21:07 |
| `tables_for_report.md` | `make_tables.py` | processor (reads stored rows) |  |  | 10:23:35 |
| `rerun/card_f4.json` | `rerun8.py` | graphics processor, 32 bit | 579 rows | 30.1 | 10:11:15 |
| `rerun/card_f8.json` | `rerun8.py` | graphics processor, 64 bit | 68 rows | 45.9 | 10:12:01 |
| `rerun/card_f8_trims.json` | `rerun8.py` | graphics processor, 64 bit | 54 rows | 17.4 | 10:12:19 |
| `rerun/sample8.json` | `rerun8.py` | processor (reads stored rows) |  |  | 10:07:29 |
| `rerun/tile0.json` | `rerun8.py` | processor, 64 bit | 16 rows | 252.6 | 10:11:55 |
| `rerun/tile1.json` | `rerun8.py` | processor, 32 bit | 16 rows | 81.3 | 10:21:05 |
| `rerun/tile2.json` | `rerun8.py` | processor, 32 bit | 16 rows | 185.3 | 10:10:48 |
| `rerun/tile3.json` | `rerun8.py` | processor, 32 bit | 16 rows | 165.4 | 10:13:34 |
| `rerun/tile4.json` | `rerun8.py` | processor, 32 bit | 16 rows | 138.6 | 10:15:52 |
| `rerun/tile5.json` | `rerun8.py` | processor, 32 bit | 16 rows | 123.8 | 10:17:56 |
| `rerun/tile6.json` | `rerun8.py` | processor, 32 bit | 16 rows | 128 | 10:20:04 |
| `rerun/tile7.json` | `rerun8.py` | processor, 32 bit | 16 rows | 131.1 | 10:19:44 |
| `rerun/tile8.json` | `rerun8.py` | processor, 64 bit | 16 rows | 337.5 | 10:17:33 |

### `model/merge`: the orchestrating session's comparison of both codes

Written by the orchestrating session (Claude Fable 5.2) after both recounts.

| result | program | device and number format | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `COMPARE8.md` | `compare8.py` (11:34:38); the note at its end typed by hand | processor |  |  | 21:52:04 |
| `compare8_codes.json` | `compare8.py` | processor | 12 sets |  | 11:34:38 |

### `model/design`: the design program

First sitting 03:30 to 06:00 on the processor (predictions stored at 04:16:46); second sitting on the graphics processor, files `g_*` and folder `card/`: a first subagent 10:23 to 10:46, a second one 16:55 to 19:07.

| result | program | device and number format | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `clock_table8.json` | `table8.py` | processor |  |  | 04:05:32 |
| `cloud_check.json` | `cloudcheck/table_md.py` | processor |  |  | 05:59:14 |
| `cloud_check.md` | `cloudcheck/table_md.py` | processor |  |  | 05:59:14 |
| `design_choice8.json` | `build_choice.py` | processor |  |  | 05:59:15 |
| `end_checks.log` | `end_checks.py` | processor |  |  | 05:59:55 |
| `free8_40_100.npz` | `free8.py` | processor, 64 bit |  |  | 03:50:54 |
| `free8_40_200.npz` | `free8.py` | processor, 64 bit |  |  | 04:04:37 |
| `free8_85_100.npz` | `free8.py` | processor, 64 bit |  |  | 03:49:20 |
| `free8_85_200.npz` | `free8.py` | processor, 64 bit |  |  | 03:56:30 |
| `list2.txt` | list of runs, typed by hand, for `runlist.py` | processor |  |  | 04:07:34 |
| `list3.txt` | list of runs, typed by hand, for `runlist.py` | processor |  |  | 04:25:47 |
| `list4.txt` | list of runs, typed by hand, for `runlist.py` | processor |  |  | 04:46:40 |
| `list5.txt` | list of runs, typed by hand, for `runlist.py` | processor |  |  | 04:55:12 |
| `noise8_40_100.json` | `noise_table8.py` | processor, 64 bit | 24 rows |  | 04:11:11 |
| `noise8_40_200.json` | `noise_table8.py` | processor, 64 bit | 4 rows |  | 04:14:09 |
| `noise8_85_100.json` | `noise_table8.py` | processor, 64 bit | 24 rows |  | 04:08:11 |
| `noise8_85_200.json` | `noise_table8.py` | processor, 64 bit | 4 rows |  | 04:12:49 |
| `p7codes.json` | `p7codes.py` | processor |  |  | 03:48:11 |
| `predictions8.json` | `predict8.py` | processor | 14 sets |  | 04:16:46 |
| `predictions_tables.md` | `tables_md.py` | processor |  |  | 04:16:59 |
| `q_a.json` | `q_a.py` | processor |  |  | 05:59:13 |
| `q_a8_read.json` | `q_a8_read.py` | processor | 2 rows |  | 05:13:43 |
| `q_a_phase_40.json` | `q_a_phase.py` | processor, 64 bit |  | ~429 | 05:15:53 |
| `q_a_phase_85.json` | `q_a_phase.py` | processor, 64 bit |  | ~416 | 05:08:36 |
| `q_b.json` | `q_b_read.py` | processor |  |  | 05:59:15 |
| `q_b_nslot_40.json` | `q_b_noise.py` | processor, 64 bit | 16 rows | ~858 | 05:05:54 |
| `q_b_nslot_85.json` | `q_b_noise.py` | processor, 64 bit | 16 rows | ~854 | 05:04:10 |
| `q_b_p7_40.json` | `q_b_noise.py` | processor, 64 bit | 3 rows | ~132 | 04:30:22 |
| `q_b_p7_85.json` | `q_b_noise.py` | processor, 64 bit | 3 rows | ~128 | 04:28:03 |
| `q_b_read_40.json` | `q_b_noise.py` | processor, 64 bit | 6 rows | ~579 | 04:49:50 |
| `q_b_read_85.json` | `q_b_noise.py` | processor, 64 bit | 6 rows | ~573 | 04:40:02 |
| `q_b_rows_40_burst_6.json` | `q_b_rows.py` | processor, 32 bit (rows with noise) |  | ~531 | 05:33:53 |
| `q_b_rows_40_on_4.json` | `q_b_rows.py` | processor, 32 bit (rows with noise) |  | ~366 | 05:45:30 |
| `q_b_rows_85_burst_6.json` | `q_b_rows.py` | processor, 32 bit (rows with noise) |  | ~535 | 05:24:54 |
| `q_b_rows_85_on_4.json` | `q_b_rows.py` | processor, 32 bit (rows with noise) |  | ~320 | 05:39:19 |
| `q_b_slot_40.json` | `q_b_slot.py` | processor, 64 bit | 16 rows | ~696 | 05:01:34 |
| `q_b_slot_85.json` | `q_b_slot.py` | processor, 64 bit | 16 rows | ~749 | 04:50:37 |
| `q_b_swap_40.json` | `q_b_swap.py` | processor, 64 bit | 6 rows | ~510 | 05:21:58 |
| `q_b_swap_85.json` | `q_b_swap.py` | processor, 64 bit | 6 rows | ~545 | 05:13:21 |
| `q_c_40.json` | `q_c_inner.py` | processor, 64 bit | 20 rows | ~142 | 04:37:59 |
| `q_c_85.json` | `q_c_inner.py` | processor, 64 bit | 20 rows | ~134 | 04:35:31 |
| `q_d_40.npz` | `q_d_runs.py` | processor, 64 bit |  | ~89 | 04:16:58 |
| `q_d_85.npz` | `q_d_runs.py` | processor, 64 bit |  | ~86 | 04:16:01 |
| `q_d_budget.json` | `q_d_budget.py` | processor | 12 entries |  | 04:19:55 |
| `q_d_exact.json` | `q_d_read.py` | processor |  |  | 04:18:25 |
| `q_efg.json` | `q_efg.py` | processor |  |  | 04:19:00 |
| `q_levels.json` | `q_levels.py` | processor | 12 rows |  | 04:33:17 |
| `result_design.json` | `build_result.py` | processor |  |  | 05:59:21 |
| `t1_leap8.log` | `t1_leap8.py` | processor, 32 and 64 bit |  | ~8.8 | 03:39:40 |
| `t2_adj8.log` | `t2_adj8.py` | processor, 64 bit |  | ~86 | 03:46:24 |
| `t3_weights.log` | `t3_weights.py` | processor, 32 and 64 bit |  |  | 04:23:31 |
| `tables8.json` | `table8.py` | processor |  |  | 04:05:32 |
| `venv_check.log` | `venv_check.py` | processor |  | ~204 | 05:48:56 |
| `venv_check.txt` | `venv_check.py` | processor |  | ~204 | 05:48:56 |
| `card/g3_frames_40.json` | `g_run.py` | graphics processor, 32 bit |  |  | 17:21:55 |
| `card/g3_frames_85.json` | `g_run.py` | graphics processor, 32 bit |  |  | 17:16:14 |
| `card/g4_frames_40.json` | `g_run.py` | graphics processor, 32 bit |  |  | 17:36:32 |
| `card/g4_frames_85.json` | `g_run.py` | graphics processor, 32 bit |  |  | 17:32:53 |
| `card/g6_frames_40.json` | `g_run.py` | graphics processor, 32 bit |  |  | 18:12:40 |
| `card/g6_frames_85.json` | `g_run.py` | graphics processor, 32 bit |  |  | 18:02:07 |
| `card/g7_frames.json` | `g_run.py` | graphics processor, 32 bit |  |  | 18:31:07 |
| `card/g_check_count.json` | `g_check.py` | processor |  |  | 17:46:40 |
| `card/g_check_rows.json` | `g_check.py` | processor |  |  | 17:54:35 |
| `card/g_end_checks.json` | `g_end_checks.py` | processor |  |  | 19:07:30 |
| `card/g_g1.json` | `g_read.py` | processor, from rows of the graphics processor in 32 bit (`g_run.py`) | 16 rows |  | 17:06:40 |
| `card/g_g2.json` | `g_read.py` | processor, from rows of the graphics processor in 32 bit (`g_run.py`) | 20 sets |  | 17:45:40 |
| `card/g_g3.json` | `g_read.py` | processor, from rows of the graphics processor in 32 bit (`g_run.py`) | 12 cases |  | 17:22:34 |
| `card/g_g3b.json` | `g_read.py` | processor, from rows of the graphics processor in 32 bit (`g_run.py`) | 12 cases |  | 19:00:03 |
| `card/g_g3b_rows.json` | `g_read.py` | processor, from rows of the graphics processor in 32 bit (`g_run.py`) | 2 cases |  | 19:02:58 |
| `card/g_g3p.json` | `g_read.py` | processor, from rows of the graphics processor in 32 bit (`g_run.py`) | 12 cases |  | 19:04:59 |
| `card/g_g4.json` | `g_read.py` | processor, from rows of the graphics processor in 32 bit (`g_run.py`) | 36 cases |  | 17:36:42 |
| `card/g_g5.json` | `g_read.py` | processor, from rows of the graphics processor in 32 bit (`g_run.py`) | 4 cases |  | 19:00:44 |
| `card/g_g6.json` | `g_read.py` | processor, from rows of the graphics processor in 32 bit (`g_run.py`) | 80 cases |  | 18:18:28 |
| `card/g_g6t.json` | `g_read.py` | processor, from rows of the graphics processor in 32 bit (`g_run.py`) | 6 cases |  | 18:29:28 |
| `card/g_g7.json` | `g_read.py` | processor, from rows of the graphics processor in 32 bit (`g_run.py`) | 4 cases |  | 18:35:20 |
| `card/g_g8.json` | `g_read.py` | processor, from rows of the graphics processor in 32 bit (`g_run.py`) |  |  | 17:13:36 |
| `card/g_pred4.json` | `g_pred4.py` | processor | 6 rows |  | 17:10:14 |
| `card/g_t1_free.json` | `g_t1.py` | graphics processor against processor | 24 cases | ~42 | 16:57:17 |
| `card/g_t1_gen.json` | `g_t1.py` | processor, 64 bit |  |  | 10:37:05 |
| `card/g_t1_noise.json` | `g_t1.py` | graphics processor against processor | 2 cases | ~8 | 16:56:02 |
| `card/g_t1_noise_cpu.npz` | `g_t1.py` | processor, 64 bit |  | ~24 | 10:38:36 |
| `card/g_t1_qd.json` | `g_t1.py` | graphics processor against processor | 2 cases | ~6 | 17:00:11 |
| `card/g_t1_sp.json` | `g_t1.py` | graphics processor against processor | 4 cases | ~30 | 17:01:02 |
| `card/g_t1_time.json` | `g_t1.py` | graphics processor against processor | 10 cases | ~48 | 16:58:37 |
| `card/tables_g1.md` | `g_tables.py` | processor |  |  | 19:07:31 |
| `card/tables_g2.md` | `g_tables.py` | processor |  |  | 19:07:31 |
| `card/tables_g3.md` | `g_tables.py` | processor |  |  | 19:07:31 |
| `card/tables_g4.md` | `g_tables.py` | processor |  |  | 19:07:31 |
| `card/tables_g5.md` | `g_tables.py` | processor |  |  | 19:07:31 |
| `card/tables_g6.md` | `g_tables.py` | processor |  |  | 19:07:31 |
| `card/tables_g7.md` | `g_tables.py` | processor |  |  | 19:07:31 |
| `card/tables_g8.md` | `g_tables.py` | processor |  |  | 19:07:31 |
| `cloudcheck/compare.json` | `cloudcheck/compare.py` | processor |  |  | 05:29:29 |
| `cloudcheck/compare.log` | `cloudcheck/compare.py` | processor |  |  | 05:29:29 |
| `cloudcheck/pool_meaning.json` | `cloudcheck/pool_meaning.py` | processor |  |  | 04:51:58 |
| `rows/*.npz`, arm rows (39 files) | `batch8.py` | processor, 32 bit (rows with noise) | 3,744 | 8,625 | 03:43:23 to 05:58:56 |

The rows of the second sitting (248 files, 243 MB) are not in the package; `CHANGES_FROM_THE_STUDY.md` says how they are made again. `card/g*_frames*.json` hold the steps, axes and offsets that those rows were read with, `card/g_g*.json` the counts.

### `model/physics`: the kinetic check, the field of a strip, the strip as a line, readers and sources of published parts

One sitting, 06:00 to 10:22. Runs on the graphics processor between 09:23 and 10:10.

| result | program | device and number format | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `cl_k0_check.out` | `cl_k0_check.py` (copy of a program of the author's cloud task) | processor, 32 bit (sums and temperature in 64 bit) |  | ~37 | 06:05:06 |
| `cl_k1_40.json` | `cl_kin_gate.py` (copy of a program of the author's cloud task) | processor, 32 bit (sums and temperature in 64 bit) | 24 rows | 5407 | 07:39:56 |
| `cl_k1_40_read.json` | `cl_k1_read.py` (copy of a program of the author's cloud task) | processor, 64 bit |  |  | 07:39:57 |
| `cl_k1_85.json` | `cl_kin_gate.py` (copy of a program of the author's cloud task) | processor, 32 bit (sums and temperature in 64 bit) | 24 rows | 5389.8 | 07:39:39 |
| `cl_k1_85_read.json` | `cl_k1_read.py` (copy of a program of the author's cloud task) | processor, 64 bit |  |  | 07:39:40 |
| `cl_k2_40.json` | `cl_k2_row.py` (copy of a program of the author's cloud task) | processor, 32 bit (sums and temperature in 64 bit) | 15 rows | 3200.9 | 08:53:13 |
| `cl_k2_85.json` | `cl_k2_row.py` (copy of a program of the author's cloud task) | processor, 32 bit (sums and temperature in 64 bit) | 15 rows | 3823.5 | 07:13:32 |
| `endcheck8.out` | `endcheck8.py` | processor, 64 bit |  |  | 10:22:08 |
| `list_a.txt` | list of runs, typed by hand | processor, 64 bit |  |  | 08:36:44 |
| `list_b.txt` | list of runs, typed by hand | processor, 64 bit |  |  | 08:56:36 |
| `list_c.txt` | list of runs, typed by hand | processor, 64 bit |  |  | 08:56:36 |
| `outer_components8.json` | `p8_components8.py` | processor, 64 bit |  |  | 10:22:03 |
| `p1_compare8.json` | `p1_compare8.py` | processor, 64 bit |  |  | 10:22:01 |
| `p1_compare8.out` | `p1_compare8.py` | processor, 64 bit |  |  | 10:22:01 |
| `p2_cell8_A_40.json` | `p2_cell8.py` (engine `kin8.py`) | processor, 32 bit (sums and temperature in 64 bit) | 24 rows | 1050.8 | 07:59:41 |
| `p2_cell8_A_85.json` | `p2_cell8.py` (engine `kin8.py`) | processor, 32 bit (sums and temperature in 64 bit) | 24 rows | 1211.3 | 07:41:59 |
| `p2_cell8_B_40.json` | `p2_cell8.py` (engine `kin8.py`) | processor, 32 bit (sums and temperature in 64 bit) |  | ~115 | 08:10:25 |
| `p2_cell8_B_85.json` | `p2_cell8.py` (engine `kin8.py`) | processor, 32 bit (sums and temperature in 64 bit) |  | ~110 | 08:10:08 |
| `p2_cell8_C_40.json` | `p2_cell8.py` (engine `kin8.py`) | processor, 32 bit (sums and temperature in 64 bit) | 10 rows | 610.4 | 09:30:22 |
| `p2_cell8_C_85.json` | `p2_cell8.py` (engine `kin8.py`) | processor, 32 bit (sums and temperature in 64 bit) | 10 rows | 645.8 | 09:27:59 |
| `p2_cell8_D_40.json` | `p2_cell8.py` (engine `kin8.py`) | processor, 32 bit (sums and temperature in 64 bit) |  | ~390 | 09:17:22 |
| `p2_cell8_D_85.json` | `p2_cell8.py` (engine `kin8.py`) | processor, 32 bit (sums and temperature in 64 bit) |  | ~389 | 09:17:02 |
| `p2_cell8_E_40.json` | `p2_cell8.py` (engine `kin8.py`) | processor, 32 bit (sums and temperature in 64 bit) |  | ~172 | 08:43:44 |
| `p2_cell8_E_85.json` | `p2_cell8.py` (engine `kin8.py`) | processor, 32 bit (sums and temperature in 64 bit) |  | ~171 | 08:43:34 |
| `p2_noise8_40_hot_1.json` | `p2_noise8.py` (engine `kin8.py`) | processor, 32 bit (sums and temperature in 64 bit) |  | 1578.1 | 08:06:26 |
| `p2_noise8_40_hot_1_events.json` | `p2_noise8.py` (engine `kin8.py`, second form of the noise: `events`) | processor, 32 bit (sums and temperature in 64 bit) |  | 1202.9 | 10:17:17 |
| `p2_noise8_40_iso_2.json` | `p2_noise8.py` (engine `kin8.py`) | processor, 32 bit (sums and temperature in 64 bit) |  | 1330.3 | 09:39:44 |
| `p2_noise8_85_hot_1.json` | `p2_noise8.py` (engine `kin8.py`) | processor, 32 bit (sums and temperature in 64 bit) |  | 1573 | 08:06:04 |
| `p2_noise8_85_hot_1_events.json` | `p2_noise8.py` (engine `kin8.py`, second form of the noise: `events`) | processor, 32 bit (sums and temperature in 64 bit) |  | 1199 | 10:17:12 |
| `p2_noise8_85_iso_2.json` | `p2_noise8.py` (engine `kin8.py`) | processor, 32 bit (sums and temperature in 64 bit) |  | 1597.9 | 09:20:01 |
| `p2_noise_summary.json` | `p2_noise_sum8.py` | processor, 64 bit |  |  | 10:22:02 |
| `p2_row8g.json` | `p2_row8g.py` (engine `kin8g.py`) | graphics processor, 32 bit |  | 851.4 | 09:41:25 |
| `p2_row8h_12.json` | `p2_row8h.py` (engine `kin8g.py`) | graphics processor, 32 bit |  | 1446.6 | 10:10:34 |
| `p2_rows_summary.json` | `p2_rows_sum8.py` | processor, 64 bit |  |  | 10:22:03 |
| `p3_cross8.json` | `p3_cross8.py` | processor, 64 bit | 6 entries | ~11 | 06:50:38 |
| `p3_field8.json` | `p3_field8.py` | processor, 64 bit |  | ~26 | 06:11:31 |
| `p3_line8.json` | `p3_line8.py` | processor, 64 bit | 48 rows |  | 06:52:41 |
| `p3_reader8.json` | `p3_reader8.py` | processor, 64 bit |  |  | 10:22:03 |
| `p3_reader8_table.md` | `p3_reader8.py` | processor, 64 bit |  |  | 10:22:03 |
| `p3_scale8.json` | `p3_scale8.py` | processor, 64 bit | 6 rows |  | 10:22:02 |
| `p4_lines8.json` | `p4_lines8.py` | processor, 64 bit |  |  | 06:40:44 |
| `p4_text8.json` | `p4_text8.py` | processor, 64 bit |  |  | 10:22:03 |
| `p5_hold8.json` | `p5_hold8.py` | processor, 64 bit |  | ~12 | 06:42:25 |
| `p67_8.json` | `p67_8.py` | processor, 64 bit |  |  | 10:22:03 |
| `p8_table.md` | `p8_components8.py` | processor, 64 bit |  |  | 10:22:03 |
| `result_physics.json` | `make_report8.py` | processor, 64 bit | 17 tests |  | 10:22:04 |
| `t_bits8.json` | `t_bits8.py` | processor, 64 bit against 32 bit | 2 entries | ~144 | 09:35:42 |
| `t_gpu8.json` | `p2_row8g.py` (engine `kin8g.py`) | graphics processor, 32 and 64 bit | 7 cases |  | 09:27:07 |
| `t_grid8.out` | `t_grid8.py` | processor, 32 bit (sums and temperature in 64 bit) |  | ~96.1 | 06:27:58 |
| `t_kin8.out` | `t_kin8.py` | processor, 32 bit (sums and temperature in 64 bit) |  |  | 10:18:02 |
| `t_line8.out` | `t_line8.py` | processor, 64 bit |  |  | 06:52:42 |
| `t_noise_fdt_40.json` | `t_noise_fdt.py` | processor, 32 bit (sums and temperature in 64 bit) |  | 1098 | 09:03:09 |
| `t_noise_fdt_85.json` | `t_noise_fdt.py` | processor, 32 bit (sums and temperature in 64 bit) |  | 1098.6 | 09:02:58 |
| `t_noise_form8.json` | `t_noise_form8.py` | processor, 64 bit |  |  | 10:22:02 |
| `t_noise_rest.json` | `t_noise_rest.py` | processor, 32 bit (sums and temperature in 64 bit) | 2 entries | ~237 | 07:21:35 |
| `p7/outer_components3.json` | copy of a result of Part VII (its package, `model3/physics`) | processor, 64 bit |  |  | 24 December, 19:19:47 |
| `p7/p2_field.json` | copy of a result of Part VII (its package, `model3/physics`) | processor, 64 bit | 56 entries |  | 24 December, 12:18:56 |

The six results `cl_*.json` were made here with copies of programs of the author's cloud task. Four programs of this folder (`make_report8.py`, `p3_reader8.py`, `p3_scale8.py`, `p4_text8.py`), `model/arch2/reader9.py` and three programs of `model/photon` read them: so the second sitting of the machine arithmetic rests on `cl_k2_85.json` and `cl_k2_40.json`.

### `model/arch`: the machine arithmetic, first sitting

03:30 to 04:42, without any count of the two codes and before the physics check. Where `arch2` differs, `arch2` holds.

| result | program | device and number format | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `design_numbers8.json` | `take_design8.py` | processor, 64 bit |  |  | 04:24:56 |
| `error_model.json` | `make_error_model.py` | processor, 64 bit |  |  | 04:41:19 |
| `result_arch.json` | `collect8.py` | processor, 64 bit | 27 tests |  | 04:42:02 |
| `state_other.txt` | typed by hand | processor, 64 bit |  |  | 04:38:02 |
| `out/arith8.json` | `arith8.py` | processor, 64 bit |  | 296.9 | 04:30:36 |
| `out/check_cloud8.json` | `check_cloud8.py` | processor, 64 bit | 46 rows |  | 03:55:18 |
| `out/kv8.json` | `kv8.py` | processor, 64 bit |  |  | 03:58:19 |
| `out/machine8.json` | `machine8.py` | processor, 64 bit |  |  | 04:30:39 |
| `out/netlist8.json` | `netlist8.py` | processor, 64 bit | 14 rows |  | 03:57:39 |
| `out/reader8.out` | `reader8.py` | processor, 64 bit |  |  | 03:55:55 |
| `out/slots8.json` | `slots8.py` | processor, 64 bit | 26 rows | 68.5 | 04:17:53 |
| `out/t_machine8.json` | `t_machine8.py` | processor, 64 bit | 31 tests |  | 04:30:39 |
| `out/t_unit8.json` | `t_unit8.py` | processor, 64 bit | 10 tests | 85.3 | 04:01:38 |
| `out/tables8.md` | `collect8.py` | processor, 64 bit |  |  | 04:42:02 |
| `out/work8.json` | `work8.py` | processor, 64 bit |  |  | 04:25:38 |

### `model/arch2`: the machine arithmetic, second sitting

17:00 to 17:43, after the two codes, both recounts, the physics check and the independent check.

| result | program | device and number format | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `error_model2.json` | `make_error_model2.py` | processor, 64 bit |  |  | 17:40:51 |
| `result_arch2.json` | `collect9.py` | processor, 64 bit |  |  | 17:42:14 |
| `out/chips9.json` | `chips9.py` | processor, 64 bit | 27 rows |  | 17:42:12 |
| `out/choices9.json` | `m1_9.py` | processor, 64 bit | 9 entries |  | 17:42:13 |
| `out/choices9.md` | `m1_9.py` | processor, 64 bit |  |  | 17:42:13 |
| `out/extra9.json` | `extra9.py` | processor, 64 bit |  |  | 17:42:13 |
| `out/m1_table.json` | `m1_9.py` | processor, 64 bit | 17 rows |  | 17:42:13 |
| `out/m1_table.md` | `m1_9.py` | processor, 64 bit |  |  | 17:42:13 |
| `out/machine9.json` | `machine9.py` | processor, 64 bit |  |  | 17:42:13 |
| `out/reader9.out` | `reader9.py` | processor, 64 bit |  |  | 17:18:19 |
| `out/t_a2_drawn.json` | `t_a2_drawn.py` | processor, 64 bit | 16 rows |  | 17:23:12 |
| `out/t_layout9.json` | `t_layout9.py` | processor, 64 bit |  |  | 17:42:14 |
| `out/t_machine9.json` | `t_machine9.py` | processor, 64 bit | 44 rows |  | 17:42:13 |
| `out/tables9.md` | `collect9.py` | processor, 64 bit |  |  | 17:42:14 |

### `model/err`: the small ternary networks and the errors of the reads

First sitting 04:42 to 10:20 on the processor; second sitting, files `g_*` and folder `card/`: a first subagent 10:25 to 10:46, a second one 16:56 to 19:46 (graphics processor, small parts on the processor).

| result | program | device and number format | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `result_err.json` | `collect8.py` | processor |  |  | 10:15:10 |
| `card/chain.json` | `g_chainplan.py` | processor |  |  | 19:38:42 |
| `card/d3_summary.json` | `g_d3sum.py` | processor |  |  | 19:39:53 |
| `card/d3_summary.md` | `g_d3sum.py` | processor |  |  | 19:39:53 |
| `card/d3all.jsonl` | `g_d3all.py` | graphics processor, 32 bit | 36 cases | 758 | 19:28:57 |
| `card/eval_f8x512.jsonl` | `g_eval.py` | processor, 32 bit | 1 cases |  | 18:16:09 |
| `card/eval_full.jsonl` | `g_eval.py` | processor, 32 bit | 1 cases |  | 18:01:28 |
| `card/eval_t4c1_best.jsonl` | `g_eval.py` | processor, 32 bit | 1 cases |  | 18:31:13 |
| `card/eval_t6x384.jsonl` | `g_eval.py` | graphics processor, 32 bit: 320, processor, 32 bit: 18 | 338 cases | 1,578 in 197 of 338 | 19:39:21 |
| `card/eval_t8x512.jsonl` | `g_eval.py` | graphics processor, 32 bit: 313, processor, 32 bit: 18 | 331 cases | 2,268 in 190 of 331 | 19:43:11 |
| `card/eval_ternary.jsonl` | `g_eval.py` | processor, 32 bit | 9 cases | 128 in 8 of 9 | 18:18:22 |
| `card/f8x512.log` | `g_train.py` | graphics processor, 32 bit |  | ~522 | 18:01:54 |
| `card/f8x512_train.json` | `g_train.py` | graphics processor, 32 bit |  |  | 18:01:54 |
| `card/fixed_three.md` | `g_fixedtab.py` | processor |  |  | 19:44:32 |
| `card/g1_test.json` | `g_g1.py` | graphics processor, 32 bit |  |  | 10:35:33 |
| `card/g1b_cases.jsonl` | `g_g1b.py`, `g_g1b2.py` | graphics processor, 32 bit: 63, processor, 32 bit: 61 | 124 cases | 4,164 in 105 of 124 | 19:31:30 |
| `card/g1b_table196.json` | `g_table196b.py` | processor | 196 cases |  | 19:39:52 |
| `card/g1b_table196.md` | `g_table196b.py` | processor |  |  | 19:39:52 |
| `card/g1c_findings.md` | typed by hand | processor |  |  | 19:45:31 |
| `card/g1c_kinetic.json` | `g_g1c.py` | processor | 80 rows |  | 19:39:53 |
| `card/g1c_kinetic.md` | `g_g1c.py` | processor |  |  | 19:39:53 |
| `card/g4_table.json` | `g_g4.py` | processor | 78 rows |  | 19:44:32 |
| `card/g4_table.md` | `g_g4.py` | processor |  |  | 19:44:32 |
| `card/g_cases.json` | `g_cases.py` | processor | 228 cases |  | 10:35:05 |
| `card/g_cases2.json` | `g_cases2.py` | processor | 298 cases |  | 17:00:56 |
| `card/layers_t6x384.json` | `g_eval.py` | graphics processor, 32 bit | 21 rows |  | 18:21:25 |
| `card/layers_t8x512.json` | `g_eval.py` | graphics processor, 32 bit | 27 rows |  | 18:11:53 |
| `card/single_t6x384.json` | `g_eval.py` | graphics processor, 32 bit |  |  | 18:21:44 |
| `card/single_t8x512.json` | `g_eval.py` | graphics processor, 32 bit |  |  | 18:12:26 |
| `card/single_ternary.json` | `g_eval.py` | graphics processor, 32 bit |  |  | 17:16:30 |
| `card/t4a1.log` | `g_train.py` | graphics processor, 32 bit |  | ~192 | 18:28:36 |
| `card/t4a1_train.json` | `g_train.py` | graphics processor, 32 bit |  |  | 18:28:36 |
| `card/t4a2.log` | `g_train.py` | graphics processor, 32 bit |  | ~204 | 19:23:51 |
| `card/t4a2_train.json` | `g_train.py` | graphics processor, 32 bit |  |  | 19:23:51 |
| `card/t4c1.log` | `g_train.py` | graphics processor, 32 bit |  | ~162 | 18:25:14 |
| `card/t4c1_train.json` | `g_train.py` | graphics processor, 32 bit |  |  | 18:25:14 |
| `card/t4c2.log` | `g_train.py` | graphics processor, 32 bit |  | ~156 | 19:20:15 |
| `card/t4c2_train.json` | `g_train.py` | graphics processor, 32 bit |  |  | 19:20:15 |
| `card/t6x384.log` | `g_train.py` | graphics processor, 32 bit |  | ~336 | 17:11:47 |
| `card/t6x384_train.json` | `g_train.py` | graphics processor, 32 bit |  |  | 17:11:47 |
| `card/t8x512.log` | `g_train.py` | graphics processor, 32 bit |  | ~654 | 17:40:38 |
| `card/t8x512_train.json` | `g_train.py` | graphics processor, 32 bit |  |  | 17:40:38 |
| `card/tpack_t6x384.json` | `g_tpack.py` | processor |  |  | 17:14:00 |
| `card/tpack_t8x512.json` | `g_tpack.py` | processor |  |  | 17:42:05 |
| `net/ft_a8_10dB.npz` | `train8.py`, packed by `pack8.py` | processor, 32 bit |  |  | 08:21:25 |
| `net/ft_a8_hot.npz` | `train8.py`, packed by `pack8.py` | processor, 32 bit |  |  | 08:04:32 |
| `net/ft_chip.npz` | `train8.py`, packed by `pack8.py` | processor, 32 bit |  |  | 08:54:30 |
| `net/ft_counts.npz` | `train8.py`, packed by `pack8.py` | processor, 32 bit |  |  | 08:37:09 |
| `net/ft_none.npz` | `train8.py`, packed by `pack8.py` | processor, 32 bit |  |  | 07:48:28 |
| `net/full.npz` | `train8.py`, packed by `pack8.py` | processor, 32 bit |  |  | 07:35:41 |
| `net/positions8.json` | `common8.py` | processor, 32 bit |  |  | 06:04:22 |
| `net/ternary.npz` | `train8.py`, packed by `pack8.py` | processor, 32 bit |  |  | 06:04:16 |
| `out/cases8.json` | `cases8.py` | processor | 196 cases |  | 09:25:56 |
| `out/d1_cases_ternary.jsonl` | `d1_cases.py` | processor, 32 bit | 119 cases | 7,645 in 64 of 119 | 09:49:40 |
| `out/d1_cases_ternary_b.jsonl` | `d1_cases.py` | processor, 32 bit | 29 cases | 762 in 14 of 29 | 10:01:15 |
| `out/d1_cases_ternary_c.jsonl` | `d1_cases.py` | processor, 32 bit | 1 cases | 425 | 10:00:12 |
| `out/d1_cases_ternary_d.jsonl` | `d1_cases.py` | processor, 32 bit | 2 cases | 596 | 10:03:02 |
| `out/d1_greedy_ternary.jsonl` | `d1_greedy.py` | processor, 32 bit | 17 cases | 1,918 in 11 of 17 | 09:34:40 |
| `out/d1_greedy_ternary_16x768_stopped.jsonl` | `d1_greedy.py` | processor, 32 bit | 2 cases | 406 in 1 of 2 | 08:54:49 |
| `out/d1_single_ternary.json` | `d1_single.py` | processor, 32 bit |  | 622.3 | 07:25:19 |
| `out/d1_ternary.jsonl` | `d1_sweep.py` | processor, 32 bit | 67 cases | 4,092 in 66 of 67 | 07:14:48 |
| `out/d2_ternary.jsonl` | `d2_seeds.py` | processor, 32 bit | 48 cases | 1,696 in 8 of 48 | 08:35:52 |
| `out/d3_code.json` | `d3_code.py` | processor | 108 rows |  | 05:02:49 |
| `out/d3_code_ternary.jsonl` | `d3_code.py` | processor, 32 bit | 30 cases | 2,588 in 22 of 30 | 09:46:28 |
| `out/d3_layers_ternary.json` | `d3_layers.py` | processor, 32 bit | 15 rows |  | 07:34:40 |
| `out/d3_train.jsonl` | `d3_train.py` | processor, 32 bit | 30 cases | 1,114 in 25 of 30 | 09:13:20 |
| `out/ft_a8_10dB.log` | `train8.py` | processor, 32 bit |  | ~984 | 08:21:17 |
| `out/ft_a8_hot.log` | `train8.py` | processor, 32 bit |  | ~942 | 08:04:22 |
| `out/ft_chip.log` | `train8.py` | processor, 32 bit |  | ~1020 | 08:54:21 |
| `out/ft_counts.log` | `train8.py` | processor, 32 bit |  | ~924 | 08:37:02 |
| `out/ft_none.log` | `train8.py` | processor, 32 bit |  | ~726 | 07:48:20 |
| `out/full.log` | `train8.py` | processor, 32 bit |  | ~5340 | 07:35:33 |
| `out/reference8_ternary.json` | `ref8.py` | processor, 32 bit |  |  | 06:05:12 |
| `out/t_engine8_ternary.json` | `t_engine8.py` | processor, 32 bit | 20 tests |  | 06:05:08 |
| `out/t_round8_ternary.json` | `t_round8.py` | processor, 32 bit |  |  | 06:06:08 |
| `out/tables8.md` | `collect8.py` | processor |  |  | 10:15:10 |
| `out/temperature8.json` | short command, typed by hand | processor, 32 bit |  |  | 08:36:44 |
| `out/ternary.log` | `train8.py` | processor, 32 bit |  | ~3774 | 06:03:46 |
| `out/try_adamw3.log` | `train8.py` | processor, 32 bit |  | ~318 | 04:57:04 |
| `out/try_muon2.log` | `train8.py` | processor, 32 bit |  | stopped | 05:00:04 |
| `card/net/f8x512_pack.json` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 18:02:00 |
| `card/net/t4a1_best.npz` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 18:29:23 |
| `card/net/t4a1_best_pack.json` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 18:29:23 |
| `card/net/t4a1_last.npz` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 18:29:18 |
| `card/net/t4a1_last_pack.json` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 18:29:18 |
| `card/net/t4a2_last.npz` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 19:24:10 |
| `card/net/t4a2_last_pack.json` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 19:24:10 |
| `card/net/t4c1_best.npz` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 18:25:20 |
| `card/net/t4c1_best_pack.json` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 18:25:20 |
| `card/net/t4c1_last.npz` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 18:25:17 |
| `card/net/t4c1_last_pack.json` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 18:25:17 |
| `card/net/t4c2_last.npz` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 19:20:19 |
| `card/net/t4c2_last_pack.json` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 19:20:19 |
| `card/net/t6x384.npz` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 17:13:41 |
| `card/net/t6x384_pack.json` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 17:13:41 |
| `card/net/t8x512.npz` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 17:40:42 |
| `card/net/t8x512_pack.json` | `g_pack.py` | processor (packs the weights of a training on the graphics processor) |  |  | 17:40:42 |
| `out/runs_ternary/*.npz`, the bytes that the network wrote (14 files) | `d1_greedy.py` | processor, 32 bit | 160 texts of 512 bytes; 16 and 320 texts of 768 | see `out/d1_greedy_ternary.jsonl` | 08:47:52 to 09:29:11 |

### `model/check`: the independent check of `arch` and `err` with programs of its own

One sitting, 10:16 to 11:34.

| result | program | device and number format | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `findings.json` | `make_findings.py` | processor, 64 bit | 36 findings |  | 11:31:16 |
| `report_fill.json` | typed by hand (words of the report) | processor, 64 bit |  |  | 11:31:39 |
| `short.json` | typed by hand (labels of the findings) | processor, 64 bit |  |  | 11:33:08 |
| `out/c1_budget.json` | `c1_budget.py` | processor, 64 bit |  |  | 10:26:20 |
| `out/c1_errors.json` | `c1_errors.py` | processor, 64 bit |  | 547.8 | 10:36:13 |
| `out/c1_more.json` | `c1_more.py` | processor, 64 bit | 52 rows |  | 10:56:07 |
| `out/c1_netlist.json` | `c1_netlist.py` | processor, 64 bit | 14 rows |  | 10:36:00 |
| `out/c1_unit.json` | `c1_unit.py` | processor, 64 bit |  |  | 10:24:04 |
| `out/c1_workload.json` | `c1_workload.py` | processor, 64 bit | 11 tests |  | 10:21:41 |
| `out/c2_base.json` | `c2_base.py` | processor, 32 bit |  |  | 10:29:58 |
| `out/c2_damage_cases.jsonl` | `c2_damage.py` | processor, 32 bit | 2 cases | 115 | 10:44:25 |
| `out/c2_damage_codes.jsonl` | `c2_damage.py` | processor, 32 bit | 4 cases | 194 | 10:50:41 |
| `out/c2_damage_new.jsonl` | `c2_damage.py` | processor, 32 bit | 4 cases | 180 | 10:47:26 |
| `out/c2_damage_sweep.jsonl` | `c2_damage.py` | processor, 32 bit | 13 cases | 620 | 10:40:52 |
| `out/c2_fixed.jsonl` | `c2_fixed.py` | processor, 32 bit | 5 cases |  | 11:25:44 |
| `out/c2_fixed4.json` | `c2_fixed4.py` | processor, 32 bit | 2 rows | ~232 | 11:30:28 |
| `out/c2_ft.json` | `c2_ft.py` | processor, 32 bit |  | ~123 | 10:58:34 |
| `out/c2_mean_10dB.json` | `c2_mean.py` | processor, 32 bit | 4 rows | ~544 | 11:07:48 |
| `out/c2_more_dead.json` | `c2_more.py` | processor, 32 bit | 8 rows |  | 11:29:07 |
| `out/c2_more_greedy.json` | `c2_more.py` | processor, 32 bit |  |  | 11:27:34 |
| `out/c2_more_layers.json` | `c2_more.py` | processor, 32 bit |  |  | 10:53:26 |
| `out/c2_more_single.json` | `c2_more.py` | processor, 32 bit |  |  | 10:55:33 |
| `out/c2_seeds_inside.json` | `c2_seeds.py` | processor, 32 bit | 2 rows |  | 11:24:25 |
| `out/c2_seeds_last.json` | `c2_seeds.py` | processor, 32 bit |  | 726.2 | 11:20:56 |
| `out/c2_tokens.npz` | `c2_base.py` | processor, 32 bit |  |  | 10:29:47 |
| `out/c3_codes.json` | `c3_codes.py` | processor, 64 bit |  |  | 10:32:37 |
| `out/c3b_repeat.json` | `c3b_repeat.py` | processor, 64 bit | 3 rows |  | 10:44:00 |
| `out/c4_summary.json` | `c4_summary.py` | processor, 32 bit | 12 rows |  | 11:21:26 |
| `out/c4_train.jsonl` | `c4_train.py` | graphics processor, 32 bit | 31 cases | 1,569 | 11:14:39 |
| `out/c7_exact.json` | `c7_exact.py` | processor, 64 bit | 116 rows |  | 11:25:24 |
| `out/c8_energy.json` | `c8_energy.py` | processor, 64 bit |  |  | 10:46:00 |
| `out/c9_overlap.json` | `c9_overlap.py` | processor, 32 bit | 2 rows |  | 10:53:29 |
| `out/tables_check.md` | `make_tables.py` | processor, 64 bit |  |  | 11:31:21 |

### `model/pump`: Part IV's pumped pair in the unit

Two subagents, 17:08 to 17:11 and 17:15 to 19:37.

| result | program | device and number format | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `pairstub.json` | `pairstub.py` | processor, 64 bit |  | ~54 | 18:54:38 |
| `report_texts.json` | typed by hand (words of the report) | processor, 64 bit |  |  | 19:36:06 |
| `result_pump.json` | `collect_pump3.py`, then `make_report3.py` | processor, 64 bit |  |  | 19:36:09 |
| `t_energy.json` | `t_energy.py` | processor, 64 bit | 70 rows |  | 18:19:46 |
| `t_energy2.json` | `t_energy2.py` | processor, 64 bit | 98 rows |  | 18:43:55 |
| `t_energy3.json` | `t_energy3.py` | processor, 64 bit | 112 rows |  | 19:36:09 |
| `t_pairfast.json` | `t_pairfast.py` | processor, 64 bit |  | ~3.7 | 17:23:20 |
| `t_pumpread.json` | `t_pumpread.py` | processor, 64 bit |  |  | 17:59:33 |
| `tables_pump3.md` | `collect_pump3.py` | processor, 64 bit |  |  | 19:36:09 |
| `u0_claims.json` | `u0_claims.py` | processor, 64 bit | 25 rows | ~456 | 17:33:54 |
| `u0_engines.json` | `u0_engines.py` | processor, 64 bit |  |  | 19:34:26 |
| `u0_engines_run.out` | `u0_engines.py` | processor, 64 bit |  | ~285 | 19:34:26 |
| `u0_latch.json` | `u0_latch.py` | processor, 64 bit | 6 rows |  | 17:46:50 |
| `u0_noise.json` | `u0_noise.py` | processor, 64 bit |  | ~80 | 17:25:29 |
| `u0_record_A.json` | `u0_record.py` | processor, 64 bit | 12 entries | ~305 | 19:35:56 |
| `u0_record_A_more.out` | `u0_record.py` | processor, 64 bit |  | ~385 | 19:35:56 |
| `u0_record_B.json` | `u0_record.py` | processor, 64 bit | 22 rows | ~484 | 18:17:58 |
| `u1_r1_rerun.out` | `p4_r1_pair.py` | processor, 64 bit |  |  | 17:11:11 |
| `u2_joined_hold_40_c.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) |  | ~61 | 18:19:37 |
| `u2_joined_hold_85.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) |  | ~119 | 18:16:27 |
| `u2_joined_hold_85_c.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) |  | ~51 | 18:18:31 |
| `u2_joined_ladder_40_K2.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 1 rows | ~184 | 18:51:46 |
| `u2_joined_ladder_40_K2c.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 1 rows | ~191 | 19:24:39 |
| `u2_joined_ladder_40_K4c.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 1 rows | ~295 | 19:29:39 |
| `u2_joined_ladder_85.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 2 rows | ~369 | 18:25:51 |
| `u2_joined_ladder_85_K2.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 1 rows | ~185 | 18:48:38 |
| `u2_joined_ladder_85_K2c.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 1 rows | ~193 | 19:17:56 |
| `u2_joined_ladder_85_K4c.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 1 rows | ~202 | 19:21:23 |
| `u2_joined_line_40.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 3 rows | ~94 | 18:41:06 |
| `u2_joined_line_40_cx.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 3 rows | ~100 | 18:43:37 |
| `u2_joined_line_40_p15.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 2 rows | ~74 | 18:55:02 |
| `u2_joined_line_40_p20.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 2 rows | ~60 | 18:57:19 |
| `u2_joined_line_40_p30.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 2 rows | ~58 | 18:59:25 |
| `u2_joined_line_85.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 3 rows | ~84 | 18:39:27 |
| `u2_joined_line_85_cx.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 3 rows | ~103 | 18:45:25 |
| `u2_joined_line_85_p15.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 2 rows | ~67 | 18:56:14 |
| `u2_joined_line_85_p20.json` | `u2_joined.py` | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 2 rows | ~58 | 18:58:22 |
| `u2_load.json` | `u2_load.py` | processor, 64 bit | 28 rows | ~94 | 17:37:22 |
| `u2_load2.json` | `u2_load2.py` | processor, 64 bit | 7 rows | ~67 | 18:02:15 |
| `u2_memory.json` | `u2_memory.py` | processor, 64 bit | 17 rows | ~43 | 17:35:26 |
| `u2_memory2.json` | `u2_memory2.py` | processor, 64 bit | 21 rows | ~21 | 17:36:09 |
| `u2_reader_cell.json` | `u2_reader_cell.py` | processor, 64 bit |  | ~42 | 18:28:09 |
| `u3_counts_A.json` | `u3_counts.py` | processor, 64 bit | 48 rows | ~1094 | 17:56:15 |
| `u3_counts_B.json` | `u3_counts.py` | processor, 64 bit | 36 rows | ~677 | 17:49:18 |
| `u3_counts_C.json` | `u3_counts.py` | processor, 64 bit | 12 rows | ~703 | 18:01:02 |
| `u3_counts_codes.json` | `u3_counts.py` | processor, 64 bit | 6 rows |  | 17:37:34 |
| `u3_counts_P4.json` | `u3_counts.py` | processor, 64 bit | 5 rows | ~371 | 18:08:29 |
| `u3_final.json` | `u3_final.py` | processor, 64 bit |  | ~742 | 18:54:56 |
| `u3_final3_direct_40.json` | `u3_final3.py` | processor, 64 bit | 4 rows | ~655 | 19:29:31 |
| `u3_final3_direct_85.json` | `u3_final3.py` | processor, 64 bit | 4 rows | ~364 | 19:18:35 |
| `u3_final3_engines.json` | `u3_final3.py` | processor, 64 bit | 4 rows | ~192 | 19:11:08 |
| `u3_fine.json` | `u3_fine.py` | processor, 64 bit | 40 rows | ~72 | 17:34:51 |
| `u3_linear3_40.json` | `u3_linear3.py` | processor, 64 bit | 18 rows | ~127 | 19:12:24 |
| `u3_linear3_85.json` | `u3_linear3.py` | processor, 64 bit | 14 rows | ~77 | 19:07:55 |
| `u3_more_offset.json` | `u3_more.py` | processor, 64 bit | 21 rows | ~105 | 18:26:02 |
| `u3_more_sens.json` | `u3_more.py` | processor, 64 bit | 32 rows | ~287 | 18:24:16 |
| `u3_more_tail.json` | `u3_more.py` | processor, 64 bit | 2 rows | ~444 | 18:33:27 |
| `u3_more_zero.json` | `u3_more.py` | processor, 64 bit | 3 rows | ~89 | 18:19:29 |
| `u3_points_main.json` | `u3_points.py` | processor, 64 bit | 5 rows | ~741 | 18:09:54 |
| `u3_points_more.json` | `u3_points.py` | processor, 64 bit | 4 rows | ~351 | 18:14:22 |
| `u3_raised_scan_40.json` | `u3_raised.py` | processor, 64 bit | 18 rows |  | 19:10:16 |
| `u3_raised_scan_85.json` | `u3_raised.py` | processor, 64 bit | 14 rows | ~299 | 19:06:37 |
| `u3_scan.json` | `u3_scan.py` | processor, 64 bit | 140 rows | ~396 | 17:33:13 |
| `u3_sens3_points.json` | `u3_sens3.py` | processor, 64 bit | 52 rows | ~114 | 19:14:38 |
| `u3_sens3_true.json` | `u3_sens3.py` | processor, 64 bit | 2 rows |  | 19:12:43 |
| `u4_energy.json` | `u4_energy.py` | processor, 64 bit |  |  | 18:02:17 |
| `u4_energy2.json` | `u4_energy2.py` | processor, 64 bit |  |  | 18:41:56 |
| `u4_energy3.json` | `u4_energy3.py` | processor, 64 bit |  |  | 19:12:26 |
| `u4_line_pump.json` | `u4_line_pump.py` | processor, 64 bit |  |  | 18:36:54 |
| `u4_line_pump3.json` | `u4_line_pump3.py` | processor, 64 bit |  |  | 19:00:33 |
| `u4_ops.json` | `u4_ops.py` | processor, 64 bit |  | ~65 | 17:57:22 |
| `u4_points.json` | `u4_points.py` | processor, 64 bit |  | ~441 | 18:36:29 |
| `u4_points3.json` | `u4_points3.py` | processor, 64 bit |  | ~242 | 19:01:36 |
| `u4_pump.json` | `u4_pump.py` | processor, 64 bit | 26 rows | ~8 | 17:58:55 |
| `u4_table.json` | `u4_table.py` | processor, 64 bit |  |  | 18:19:45 |
| `u4_table.md` | `u4_table.py` | processor, 64 bit |  |  | 18:19:45 |
| `u4_table2.json` | `u4_table2.py` | processor, 64 bit |  |  | 18:42:36 |
| `u4_table2.md` | `u4_table2.py` | processor, 64 bit |  |  | 18:42:36 |
| `u4_table3.json` | `u4_table3.py` | processor, 64 bit |  |  | 19:16:37 |
| `u4_table3.md` | `u4_table3.py` | processor, 64 bit |  |  | 19:16:37 |

`result_pump.json` holds every table of the lane; its five tables of the report (1, 3, 9, 10 and the tests) were added by `make_report3.py`.

### `model/photon`: the check of a record on a reader by light

One sitting, 19:12 to 19:37.

| result | program | device and number format | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `result_photon.json` | `make_report.py` | processor, 64 bit | 21 tests |  | 19:37:52 |
| `t_photon.json` | `t_photon.py` | processor, 64 bit | 21 tests |  | 19:31:09 |
| `v1_inputs.json` | `v1_inputs.py` | processor, 64 bit | 7 rows |  | 19:21:47 |
| `v2_photonic.json` | `v2_photonic.py` | processor, 64 bit |  |  | 19:25:11 |
| `v3_tap.json` | `v3_tap.py` | processor, 64 bit |  |  | 19:27:25 |
| `v4_carry.json` | `v4_carry.py` | processor, 64 bit |  |  | 19:28:36 |
| `x_extra.json` | `x_extra.py` | processor, 64 bit |  |  | 19:35:15 |

### Outputs of the copies of cloud programs in the folders of the lanes

Taken in on 31 December 2026, after the author had let the cloud tasks' programs into the package. The programs are the copies `cl_*.py` and `joint8.py` in the same folders; the last lines of the physics part above and the files `u2_joined_*.json` of the pump part belong to them too.

| result | program | device and number format | what | stored |
|---|---|---|---|---|
| `model/design/cloudcheck/t0_check.out` | `cl_t0_check.py` | processor, 64 bit | Part VII's rows with the changed program | 04:14:30 |
| `model/design/cloudcheck/out/s1_free.json`, `s1_free.log`, `s1_read.out` | `cl_s1_free.py`, `cl_s1_read.py` | processor, 64 bit | cells without noise, 138 arm rows, 1,025 s | 04:33:10 |
| `model/design/cloudcheck/out/s1b_trim.json`, `s1b_trim.out` | `cl_s1b_trim.py` | processor, 64 bit | trims of single arms | 05:26:33 |
| `model/design/cloudcheck/out/s3_sign.json`, `s3_sign.out` | `cl_s3_sign.py` | processor, 64 bit | the sign of the burst as input | 04:15:23 |
| `model/design/cloudcheck/out/s2_85.npz`, `s2_85.log` | `cl_s2_noise.py` | processor, 64 bit | 256 arm rows, 240 of them with noise, 0.85 ps; 1,573 s | 04:49:52 |
| `model/design/card/cloud/s2_40.npz`, `s2_85_x2.npz`, `s2_40_x2.npz` | `cl_s2_noise.py` | processor, 64 bit | the other three noise runs, 256 arm rows each; 890, 477 and 501 s | 10:43:39 to 17:12:33 |
| `model/design/cloudcheck/s2_read_*.out`, `rec_s2_read_*.out` | `cl_s2_read.py` | processor, 64 bit | rows drawn from the noise runs: from the runs made here, and from the record's stored runs | 05:26:54 to 05:27:53 |
| `model/physics/cl_k1_read_85.log`, `cl_k1_read_40.log` | `cl_k1_read.py` | processor, 64 bit | the printed reading of `cl_k1_85.json` and `cl_k1_40.json` | 07:39:40 to 07:39:57 |
| `model/pump/rec/*.json` | `cl_pairread.py`, `cl_second_read.py`, `cl_latch.py` | processor, 64 bit | eleven stored cases of the record run again, with the same seeds; `u0_record.py A` compares them | 18:34:22 to 19:35:56 |

`list1.txt`, `g8_list.txt` and `g8_list.txt.log` name what was started, and when.

## The programs and outputs of the author's cloud tasks (`cloud/`)

They were made by Claude tasks that the author ran in the cloud, on processors as far as the files say. The study received them as archives (the first at 03:08, the second at 17:19 on 27 December 2026) and did not change them. The times are those of the files in the archives, by the clock of the cloud machine, whose time zone the files do not name. If it ran at Coordinated Universal Time, the files of the first task were written from 00:54 to 02:48 on 27 December, Japan time, as the paper says (Appendix D.1); `cloud/README.md` has more on the dates.

| folder | files here | programs | device and number format | time |
|---|---|---|---|---|
| `cloud/part8-cloud-model/` | 57 | `s*.py`, `t0_check.py` on `tern3.py` (PyTorch); `k*.py`, `kin_gate.py` (PyTorch); `u1_unit.py`, `scripts/*.py` (numpy) | processor, 64 bit; kinetic runs in 32 bit with sums in 64 bit | 26 December, 15:54 to 26 December, 17:48 |
| `cloud/part8-cloud-rtd-pair/` | 322 | `runs-rtd/scripts/*.py` (numpy), `runs-joint/scripts/*.py` (numpy, PyTorch, SciPy; Linux, Python 3.13, as its `README.txt` says) | processor, 64 bit (circuit) and 32 bit (kinetic arms) | 26 December, 14:45 to 27 December, 08:12 |

The record of the second task came at about 17:14 and that of the third, on a reader by light, at about 17:50 on 27 December 2026, as text. What the study found when it checked them: `cloud/README.md`.

## Made for the package (`recount/`, `figures/`)

| file | made by | when | from what |
|---|---|---|---|
| `recount/recount.json`, `recount.log` | `recount/recount.py`, processor, numpy | 31 December 2026; again on 1 January 2027, the same byte for byte | every stored arm row of the counted sets, rows of single arms, `model/design/predictions8.json` |
| `recount/compare_recount.log` | `recount/compare_recount.py` | 31 December 2026; again on 1 January 2027, the same byte for byte | `recount.json`, both codes' result files, both blind recounts, `paper_values.json` |
| `recount/paper_values.json` | read from the manuscript of the paper | 31 December 2026; again on 1 January 2027, the same byte for byte | its Tables 7, 8, 9, B1 to B9 and the sentences that `compare_recount.py` names |
| `figures/plots_a/src/traces_F6.npz` | `record_traces_F6.py`, first code, processor, 64 bit | 27 December 2026, 19:32:58 to 19:35:11 | sixteen stored arm rows of `model/first/rows/R-SG-85/`, run again; their outputs equal the stored ones to 6.6e-13 |
| `figures/*/src/fc8_data.json` | `extract_data.py` in each folder | 27 and 28 December 2026 | the stored results that `extract_data.py -list` names |

`recount/trace_run.py`, `trace_read.py` and `part4_pump_current.py` are programs of the second checker of the paper's text (27 December 2026); `rerun_row.py`, `small_network.py`, `recount.py` and `compare_recount.py` were written on 31 December 2026 by the AI subagent that made the documents of the package.

## The arithmetic of two additions to the paper (`recount/`)

Two pieces came into the paper on 31 December 2026, after the last check of its text on 28 December: the ternary step alone (Section 11.7 and Table B25, with two paragraphs on other holders of a trim in Section 9.4), and diodes without bias as readers (the last two paragraphs of Section 13.4). Both were drafted outside this study, in cloud tasks of the author, on 30 and on 31 December, from the rounded entries that the paper prints and from published figures. **The drafts are not in the package.** On 31 December subagents on the study's computer made the numbers again from the stored results, for each piece with a program of its own, and read the sources on the web. Of 44 numbers of the first draft 32 held and 12 changed; of the 8 results of the second 4 held and 4 changed. The paper has the checked ones.

| file | made by | when (31 December 2026) | from what |
|---|---|---|---|
| `recount/ternary_step.json` | `recount/ternary_step.py` (in the check: `numbers.py`), Python's standard library, 64 bit, processor, under 1 s. Written by two subagents on Claude Opus 5.6, the second going on from the first; the second one's part begins at the line "added by the second checker" | program: first form 09:27:32, last form 10:02:30; run 10:02:31 | `model/arch2/result_arch2.json`, `model/arch2/error_model2.json`, `model/physics/p5_hold8.json`, `model/photon/result_photon.json`, `model/first/result8_first.json`, `model/second/result8_second.json`; `ternary_step_sources.json`; `paper_lines.md` |
| `recount/ternary_step_sources.json` | typed in the same check | 10:01:45 | 31 values of published papers, each with the place where it was read |
| `recount/diodes_without_bias.json` | `recount/diodes_without_bias.py` (in the check: `numbers.py`), the same library, about 1 s. Written by one subagent on Claude Opus 5.6 | program: 10:07:43; run 10:16:05 | `model/arch2/result_arch2.json`, `model/physics/p3_field8.json`, `p2_noise_summary.json`, `p3_reader8.json`, `p4_lines8.json`, `cl_k2_85.json`, `cl_k2_40.json`, `model/design/q_d_budget.json`; published values in its dictionary `SOURCES`; `paper_lines.md`; `diodes_draft_numbers.txt` |
| `recount/diodes_draft_numbers.txt` | taken out by a program when the two programs were put into the package, by one more subagent on Claude Opus 5.6 | 11:22 | the draft on diodes |
| `recount/paper_lines.md` | taken out by the same program; the lines as they stand now were put in when the package was brought in line with the text of 31 December, by the first of the subagents of that step (Claude Opus 5.6); the head, which names the text of 1 January 2027, by a further subagent on the same model, and once more by each of two others, after passages of the text had changed later on that day | the lines 14:03; the head 1 January 2027, 02:53, 10:09 and, as it stands now, 11:11 | the paper: every line is word for word the same in its texts of 31 December 2026 and of 1 January 2027; before 14:03 the text of 28 December, which the checkers had read (`CHANGES_FROM_THE_STUDY.md`, Sections 4.1, 5.2 and 5.5) |

In both results `relayed` stands for what a draft said: these are the claims of the cloud tasks, not of this study. The hashes in the results are those of the files that the checkers read; `model/common/plan8_values.json` has another one here, because a path in it was made relative (`CHANGES_FROM_THE_STUDY.md`, stage 1). Each checker also worked out the main numbers in a second way, with a short program that is not here. When they were put into the package, and after each later change of the text, the two programs were only run again (`CHANGES_FROM_THE_STUDY.md`, Sections 3.4, 4.3 and 5.4). One more subagent on Claude Opus 5.6, which checked the changes made to the paper's text on 31 December, made 85 of their numbers or pairs of numbers again with a program of its own, which is not here; none was different (the paper's Appendix D.7).

## Known slips of the orchestrating session's summary

`model/RESULT_ROUND1.md` is the summary that the orchestrating session wrote for the author on 27 December 2026 (12:00, with an addendum of 19:48). It is in the package as it was sent, but for the paths. It is not a source: a number holds only if the stored results or the lanes' reports give it. These sentences of it, and one column of the comparison, are wrong or say less than they should.

| where, and what it says | what is right | stored in |
|---|---|---|
| The physics check: "With a perfect reader one read of a row of 16 on one tap lasts 61 / 139 slots" | 61 / 139 slots belong to the reader of published parts. With an ideal reader the arms' own noise leaves F = 13.0 / 9.1 with the parity rule in one slot (hot arms, a read over three periods), where one wrong read in 10^9 needs 6.11: one slot is enough. The addendum says that the sentence is a slip. | `model/physics/p3_reader8.json`: `wanted` (reader A, 16 cells, 1 tap) and `table` (`F_arms_only`) |
| The machine (section "The machine", points 8 to 10): numbers of the first sitting | The second sitting holds. Swapped weights need 26 / 52 units of 256 cells that read back to back, not 5 to 7. No entry is "exact": expected wrong reads per token stand in its place. In place of three energy accounts there is one: 7.1 / 14.4 J per token with a trim, 9.4 / 25.1 J without. A read takes 6 / 12 slots on four taps (8 / 21 without a trim). The held version covers 356 cm2. | `model/arch2/result_arch2.json` (`tables`: `three_forms`, `energy_by_part`, `versions`), `model/arch2/error_model2.json` |
| The two codes: F falls "as the design program had predicted before either code counted (stored 04:16:46)" | The predictions (04:16:46) are older than the first count of a code (04:29, first code) and than the second code's first rows of the sets (from 04:30:54). They are not older than both codes' tests of a single cell without noise, nor than the first code's first rows with noise: its first tuning rows with noise were stored at 04:12:56, its first test rows at 04:14:06. | times of the study's files, given in the tables above; `model/first/notes.md` |
| Point 3: with the parity rule "no read was wrong for any row length up to 64 cells" | This holds for the plan's sets in both codes: equal arms up to 64 cells, arms that scatter by 1 % up to 32 cells, two bits per slot up to 16 cells. Beyond them reads go wrong with the parity rule too. First code, 128 cells at twice the noise and 0.40 ps: 1 of 64. Design program: arms that scatter by 1 %, 64 cells, 0.85 ps: 1 of 128; two bits per slot, 0.40 ps, 32 cells: 1 of 256; the loose class of all errors without a trim, 16 cells: 25 / 69 of 4,096. | `model/first/extra8.json` (`k128`), `model/design/card/g_g2.json` (`sets`: U-85, B2-SG-40), `model/design/card/g_g3.json`; both recounts for the plan's sets |
| The two codes: the second code "lost 4 of 5,120 rows at twice the noise and 0.40 ps" | 4 of 2,560. The 5,120 rows are those at twice the noise for both friction times; none was lost at 0.85 ps. | `model/second/rows` (`lost`: `R-OO-40_test2_g14`, `R-OO-40_test2_g15`, `R-SG-40_test2_g07`, `R-SG-40_test2_g26`); `model/recount_second/recount8_second.json` (`rows_lost_by_part`) |
| The table of counts, column F: rows of 64 with held weights and sign input at 0.40 ps, second code, 3.1; rows of 16 with unequal arms at 0.85 ps, first code, 2.9 | 3.0 (3.048) and 3.0 (2.9505): two numbers that were rounded twice. The other 174 values of the table agree with the two recounts. | `model/recount_second/recount8_second.json`, `model/recount_first/recount8_first.json`: half a step over `rms_v_minus_c` |
| `model/merge/COMPARE8.md`, Section 4, last column ("v of the +1 cell") | The column sets two different quantities side by side, because the two codes store different things under that key. It shows no difference between the codes and must not be used. The note at the end of the file says so. | `model/first/u_first.json`, `model/second/u8.json` |
| Against the expectations (plan, Section 10), no. 9: "five hold; a noisy last read is close to sampling only for the best normal noise with a filter" | The summary names the wrong one of the six statements. The part that does not hold is another: errors of 20 to 30 dB were to change the likeliest byte at several per cent of the positions, and they do so at 20 dB (4.4 %) but not at 30 dB (1.5 %). The noisy last read is close to sampling for the best normal noise, as expected, and not for the unit's own. | `model/check/REPORT.md` ("Read this first"), `model/err/REPORT_G.md` ("Read this first"), `model/err/out/d1_ternary.jsonl` |
