# Provenance of the stored results

For every stored result of the package: the program that wrote it, the device, the number of rows where the file gives it, the run time and the time of day. Written by the AI agents that assembled the package (Claude Opus 5.6), from the
result files themselves (their fields for device, seconds, rows and time), the logs and notes of the study and the times of the files. Local paths and process numbers are left out.

How to read the tables

- **result**: file name inside the folder named in the heading; `.log`, `.out` or `.npz` behind it: the output of the same program with the same name.
- **program**: in the same folder. "or": the study does not say which of the named programs wrote the file. "command typed by hand": a short command whose text was not kept.
- **device**: where the run behind the result took place, "graphics processor" or "processor"; "both": a comparison of the two. A program that only reads stored rows and writes tables ran on the processor in every case.
- **rows**: entries of the file's list of rows (one row is one arm of one pair of arms, or one case of a scan).
- **run time**: seconds that the file itself gives; with `~` the largest time that the program's log prints (the whole run can be a little longer); empty: not recorded, mostly programs of a few seconds. Two files of one run carry the same time.
- **stored**: day of December 2026 and time (local time, UTC+9) at which the file was written for the last time.
- **blind recount**, in a heading: blind but for the points that the paper's Appendix D.4 names. The list of rows that each recount had to read names the chosen clocks, and three of the eight had seen more of the first count (the last line of section 6's table says which).

Machine: the author's workstation (Windows 11, one NVIDIA graphics processor with 12 GB); Python 3.11.6, numpy 2.4.6, scipy 1.17.1, PyTorch 2.6.0+cu124 at the time the package was made. All runs of the two codes are in double precision. The graphics processor was used by one job at a
time (`common/with_gpu.py`). Every program was written and started by AI: the subagents of the study (Claude Opus 5.6) under one orchestrating session (Claude Fable 5.2).

Three stored results were made again for this package on 24 December 2026, on the processor, from a copy of the package: see `CHANGES_FROM_THE_STUDY.md`, last section of stage 1.

## 1. The contact test (`contact/`), 23 December 2026

### `contact/merge`: the orchestrating session's comparison of both codes

Contact test, comparison. Results stored between 23 December, 16:07 and 23 December, 16:07.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `merge.json`, `.txt` | `merge.py` | processor | 14 sets |  | 23 16:07:56 |

### `contact/first`: Part VI's first code with a contact: tests, held states, small signal, noise at rest

Contact test, part 1, steps 0 to 2. Results stored between 23 December, 09:16 and 23 December, 10:55. The runs marked processor used at most two threads each.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `check_jobs.log` | `check_jobs.py` | processor |  |  | 23 09:23:20 |
| `check_read.log` | `check_read.py` | processor |  |  | 23 09:27:01 |
| `check_rest.log` | `check_rest.py` | processor |  |  | 23 10:36:49 |
| `check_rest_linear.log` | `check_rest_linear.py` | processor |  |  | 23 10:54:32 |
| `held_first.json` | `step1_held.py` | graphics processor | 318 |  | 23 09:51:06 |
| `rest_check.json` | `check_rest.py` | processor |  |  | 23 10:36:49 |
| `rest_first.json` | `step2_rest.py` | processor | 160 |  | 23 10:27:29 |
| `sha256_first_complete.txt` | hash list, made by hand | processor |  |  | 23 10:46:47 |
| `short.log` | `short.py` | processor |  |  | 23 10:46:48 |
| `small_cpu99.json` | `small_signal.py` | processor | 81 |  | 23 10:32:23 |
| `small_cpu_gpu.log` | `small_signal.py` (comparison of both devices) | both |  |  | 23 10:47:25 |
| `small_first.json` | `small_signal.py` | graphics processor | 162 |  | 23 10:46:40 |
| `small_signal.log` | `small_signal.py` | processor |  |  | 23 10:46:48 |
| `stability_map.json` | `stability_map.py` | processor |  |  | 23 09:24:37 |
| `step1_held.log` | `step1_held.py` | processor |  |  | 23 09:55:28 |
| `step2_rest.log` | `step2_rest.py` | processor |  | ~860 | 23 10:27:29 |
| `t0_quick.log` | `t0_quick.py` | processor |  | ~108.1 | 23 09:16:40 |
| `t1_cpu_copy_diff.json` | `t1_regression.py` | processor | 8 | 522 | 23 09:42:51 |
| `t1_cpu_published_diff.json` | `t1_regression.py` | processor | 8 | 538 | 23 09:34:04 |
| `t1_cuda_copy_diff.json` | `t1_regression.py` | graphics processor | 488 | 220 | 23 09:54:50 |
| `t2_no_contact.json` | `t2_no_contact.py` | processor | 28 | ~405 | 23 09:49:43 |
| `t3_reflection.json`, `.log` | `t3_reflection.py` | processor | 19 |  | 23 09:17:49 |
| `t4_power.json`, `.log` | `t4_power.py` | processor | 36 | ~118 | 23 09:23:00 |
| `t6_stability.json` | `t6_stability.py` | graphics processor | 60 | 176 | 23 10:31:57 |
| `t7_look.log` | `t7_look.py` | processor |  |  | 23 09:54:34 |
| `t_gpu.log` | `t_gpu.py` | processor |  | ~167 | 23 10:09:48 |
| `t_gpu_compare.log` | `t_gpu_compare.py` | processor |  |  | 23 10:17:10 |
| `t_gpu_cpu.json` | `t_gpu.py` | both |  | 167 | 23 09:19:47 |
| `t_time_cuda.json` | `t_time.py` | graphics processor | 5 | ~275 | 23 09:57:17 |
| `tiny.log` | `rows_first.py` | graphics processor |  | ~172 | 23 10:37:38 |
| `tiny/choice.json` | `rows_first.py` | processor |  |  | 23 10:55:50 |
| `tiny/result.json` | `rows_first.py` | processor |  |  | 23 10:55:50 |
| `tiny/test_0.json` | `rows_first.py` | graphics processor | 4 | 168 | 23 10:37:38 |
| `tiny/tune_0.json` | `rows_first.py` | graphics processor | 6 | 165 | 23 10:34:46 |
| `tiny_table.json` | noise table for the small test of `rows_first.py` | processor | 1 sets |  | 23 09:27:20 |

### `contact/first2`: Part VI's first code: the rows with noise

Contact test, part 2, steps 3 and 4 (tuning rows, test rows). Results stored between 23 December, 12:05 and 23 December, 15:21.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `a1_regress_held_cpu.json` | `a1_regress_held.py` | processor | 12 | 135 | 23 12:07:15 |
| `a1_regress_held_cuda.json` | `a1_regress_held.py` | graphics processor | 246 | 79 | 23 12:06:20 |
| `a2_switch.json` | `a2_switch.py` | processor | 4 | 306 | 23 12:14:51 |
| `a3_trial.json` | `a3_trial.py` | processor | 10 | 877 | 23 12:30:07 |
| `a4_same.log` | `a4_same.py` | processor |  |  | 23 12:58:52 |
| `b_grid.log` | `b_grid.py` | processor |  | ~422 | 23 12:40:47 |
| `b_grid_199.json` | `b_grid.py` | processor | 24 | 422 | 23 12:40:47 |
| `check_jobs2.log` | `check_jobs2.py` | processor |  |  | 23 12:11:18 |
| `check_read2.log` | `check_read2.py` | processor |  |  | 23 12:11:10 |
| `check_schema.log` | `check_schema.py` | processor |  |  | 23 15:19:42 |
| `choice.json` | `rows2_first.py` | processor | 14 sets |  | 23 12:58:43 |
| `expected.log` | `expected.py` | processor |  |  | 23 15:19:10 |
| `hashes.json` | `hashes.py` | processor |  |  | 23 15:19:06 |
| `held2_first.json` | `b_held2.py` | graphics processor | 286 | 58 | 23 12:15:50 |
| `package_check.log` | `package_check.py` | processor |  |  | 23 15:21:00 |
| `package_seeds.json` | `package_seeds.py` | processor |  |  | 23 12:05:13 |
| `quarter.log` | `rows2_first.py` | graphics processor |  | ~1064 | 23 15:18:40 |
| `reread.log` | `reread.py` | processor |  |  | 23 15:19:10 |
| `result.log` | `rows2_first.py` | processor |  |  | 23 15:19:06 |
| `result_first.json` | `rows2_first.py` | processor | 14 sets |  | 23 15:19:06 |
| `rows/quarter_0.json` | `rows2_first.py` | graphics processor | 512 | 291 | 23 14:44:41 |
| `rows/quarter_1.json` | `rows2_first.py` | graphics processor | 512 | 290 | 23 15:02:44 |
| `rows/quarter_2.json` | `rows2_first.py` | graphics processor | 512 | 277 | 23 15:18:40 |
| `rows/test_0.json` | `rows2_first.py` | graphics processor | 666 | 388 | 23 13:11:16 |
| `rows/test_1.json` | `rows2_first.py` | graphics processor | 666 | 333 | 23 13:30:18 |
| `rows/test_2.json` | `rows2_first.py` | graphics processor | 666 | 333 | 23 13:49:05 |
| `rows/test_3.json` | `rows2_first.py` | graphics processor | 666 | 334 | 23 14:07:53 |
| `rows/test_4.json` | `rows2_first.py` | graphics processor | 664 | 328 | 23 14:26:35 |
| `rows/tune_0.json` | `rows2_first.py` | graphics processor | 568 | 344 | 23 12:24:05 |
| `rows/tune_1.json` | `rows2_first.py` | graphics processor | 566 | 359 | 23 12:58:35 |
| `small2_199.json` | `c_small2.py` | processor | 12 | 1356 | 23 12:32:29 |
| `small2_first.json` | `c_small2.py` | graphics processor | 12 | 136 | 23 12:18:10 |
| `tails.log` | `tails.py` | processor |  |  | 23 15:19:11 |
| `test.log` | `rows2_first.py` | graphics processor |  | ~1117 | 23 14:26:36 |
| `tune.log` | `rows2_first.py` | graphics processor |  | ~2046 | 23 12:58:43 |

### `contact/second`: Part VI's second code with a contact: tests, held states, small signal, noise at rest

Contact test, part 1, steps 0 to 2. Results stored between 23 December, 09:19 and 23 December, 11:25.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `held_second.json` | `tables.py` | processor | 364 |  | 23 11:04:55 |
| `logs/small_look.log` | `small_look.py` | processor |  |  | 23 11:12:56 |
| `logs/t0_quick.log` | `t0_quick.py` | processor |  |  | 23 11:11:19 |
| `logs/t1_read.log` | `t1_read.py` | processor |  |  | 23 09:42:01 |
| `logs/t2_again.log` | `t2_again.py` | graphics processor |  | ~210 | 23 11:23:49 |
| `logs/t2_drift.log` | `t2_drift.py` | processor |  |  | 23 10:26:17 |
| `logs/t2_read.log` | `t2_read.py` | processor |  |  | 23 09:31:05 |
| `logs/t3_reflection.log` | `t3_reflection.py` | processor |  |  | 23 11:09:15 |
| `logs/t4_again.log` | `t4_again.py` | processor |  | ~317 | 23 11:25:51 |
| `logs/t4_power.log` | `t4_power.py` | processor |  | ~1020 | 23 09:41:49 |
| `logs/t6_read.log` | `t6_read.py` | processor |  |  | 23 10:10:53 |
| `logs/t7_cpu.log` | `t7_gpu.py` | processor |  |  | 23 10:05:02 |
| `logs/t7_gpu.log` | `t7_gpu.py` | graphics processor |  | ~117 | 23 11:07:00 |
| `logs/t7_time.log` | `t7_time.py` | processor |  |  | 23 11:08:40 |
| `logs/t8_driver_selftest.log` | `drive_rows.py` | processor |  |  | 23 09:28:03 |
| `logs/t8_driver_tiny.log` | `drive_rows.py` | processor |  | ~709 | 23 10:28:58 |
| `logs/t8_time_step.log` | `t8_time_step.py` | processor |  | ~93.4 | 23 11:19:36 |
| `logs/t8_whole_plan.log` | `t8_whole_plan.py` | processor |  |  | 23 11:12:36 |
| `logs/t9_blowup.log` | `t9_blowup.py` | processor |  | ~510 | 23 09:57:56 |
| `logs/timing.log` | `timing.py` | graphics processor |  | ~1828 | 23 10:52:30 |
| `raw/held_240.json` | `runs.py` | graphics processor | 312 | 302 | 23 09:43:50 |
| `raw/held_480.json` | `runs.py` | graphics processor | 52 | 331 | 23 11:04:50 |
| `raw/rest.json` | `runs.py` | graphics processor | 160 | 428 | 23 10:04:43 |
| `raw/small.json` | `runs.py` | graphics processor | 162 | 377 | 23 10:59:13 |
| `raw/t1_held.json` | `runs.py` | graphics processor | 4 | 81 | 23 09:21:04 |
| `raw/t1_rows.json` | `runs.py` | graphics processor | 24 | 498 | 23 09:38:24 |
| `raw/t2_120.json` | `runs.py` | graphics processor | 12 | 98 | 23 09:22:42 |
| `raw/t2_240.json` | `runs.py` | graphics processor | 32 | 193 | 23 09:19:43 |
| `raw/t2_240_again.json` | `runs.py` | graphics processor | 32 | 203 | 23 11:23:49 |
| `raw/t2_480.json` | `runs.py` | graphics processor | 24 | 426 | 23 09:29:55 |
| `raw/t3.json` | `t3_reflection.py` | processor | 28 |  | 23 11:09:09 |
| `raw/t4.json` | `t4_power.py` | processor | 24 |  | 23 09:41:49 |
| `raw/t4_again.json` | `t4_again.py` | processor | 12 |  | 23 11:25:51 |
| `raw/t6.json` | `runs.py` | graphics processor | 16 | 361 | 23 10:10:45 |
| `raw/timing.json` | `timing.py` | graphics processor |  |  | 23 10:52:30 |
| `rest_second.json` | `tables.py` | processor | 20 |  | 23 10:10:46 |
| `rows_tiny/read.json` | `drive_rows.py` | processor |  |  | 23 10:29:11 |
| `rows_tiny/test_01.json` | `drive_rows.py` | graphics processor | 8 | 359 | 23 10:28:58 |
| `rows_tiny/tune_01.json` | `drive_rows.py` | graphics processor | 6 | 364 | 23 10:22:49 |
| `small_second.json` | `tables.py` | processor | 162 |  | 23 11:03:11 |
| `table_example.json` | noise table for the small test of `drive_rows.py` | processor |  |  | 23 09:27:38 |
| `table_tiny.json` | noise table for the small test of `drive_rows.py` | processor |  |  | 23 09:31:22 |

### `contact/second2`: Part VI's second code: the rows with noise

Contact test, part 2, steps 3 and 4 (tuning rows, test rows). Results stored between 23 December, 12:05 and 23 December, 15:46. The driver starts one job for every row file; the time for a row file is the time of the run without loading the program (12 to 13 min on the card for 554 rows).

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `first_complete.json` | record of the first complete files, made by hand | processor |  |  | 23 15:43:29 |
| `held2_second.json` | `tables2.py` | graphics processor | 286 | 226 | 23 12:16:46 |
| `logs/check_package.log` | `check_package.py` | processor |  |  | 23 15:46:20 |
| `logs/check_schema.log` | `check_schema.py` | processor |  |  | 23 15:42:38 |
| `logs/drive2_check.log` | `drive2.py` | processor |  |  | 23 12:09:59 |
| `logs/drive2_check_final.log` | `drive2.py` | processor |  |  | 23 15:43:49 |
| `logs/eig2.log` | `eig2.py` | processor |  |  | 23 12:25:40 |
| `logs/read_again.log` | `read_again.py` | processor |  |  | 23 15:41:58 |
| `logs/run_regress_held2.log` | `runs2.py` | graphics processor |  | ~473 | 23 12:14:39 |
| `logs/t_book.log` | `t_book.py` | processor |  |  | 23 12:15:02 |
| `logs/t_book_final.log` | `t_book.py` | processor |  |  | 23 15:45:20 |
| `logs/t_law.log` | `t_law.py` | processor |  |  | 23 12:14:36 |
| `logs/t_rows_compare.log` | `t_rows.py` | processor |  |  | 23 13:22:22 |
| `logs/t_rows_stored.log` | `t_rows.py` | processor |  |  | 23 15:42:00 |
| `raw/cpu_rows.json` | `t_rows.py` | processor | 10 | 3880 | 23 13:22:18 |
| `raw/eig2.json` | `eig2.py` | processor | 45 |  | 23 12:25:40 |
| `raw/eig2_m1751.json` | `eig2.py` | processor | 45 |  | 23 12:05:39 |
| `raw/held2.json` | `runs2.py` | graphics processor | 286 | 226 | 23 12:14:39 |
| `raw/regress_fast.json` | `runs2.py` | graphics processor | 24 | 65 | 23 12:10:29 |
| `raw/regress_reference.json` | `runs2.py` | graphics processor | 24 | 153 | 23 12:09:24 |
| `raw/small2.json` | `runs2.py` | graphics processor | 24 | 350 | 23 13:04:37 |
| `result_second.json` | `drive2.py` | processor | 14 sets |  | 23 15:41:56 |
| `rows/choice.json` | `drive2.py` | processor |  |  | 23 12:52:35 |
| `rows/less_01.json` | `drive2.py` | graphics processor | 426 | 637 | 23 15:13:56 |
| `rows/less_02.json` | `drive2.py` | graphics processor | 427 | 641 | 23 15:29:55 |
| `rows/less_03.json` | `drive2.py` | graphics processor | 427 | 639 | 23 15:41:38 |
| `rows/test_01.json` | `drive2.py` | graphics processor | 554 | 737 | 23 13:24:41 |
| `rows/test_02.json` | `drive2.py` | graphics processor | 555 | 736 | 23 13:43:25 |
| `rows/test_03.json` | `drive2.py` | graphics processor | 555 | 738 | 23 14:02:13 |
| `rows/test_04.json` | `drive2.py` | graphics processor | 554 | 738 | 23 14:21:01 |
| `rows/test_05.json` | `drive2.py` | graphics processor | 555 | 738 | 23 14:39:43 |
| `rows/test_06.json` | `drive2.py` | graphics processor | 555 | 735 | 23 14:57:46 |
| `rows/tune_01.json` | `drive2.py` | graphics processor | 567 | 756 | 23 12:38:17 |
| `rows/tune_02.json` | `drive2.py` | graphics processor | 567 | 754 | 23 12:52:15 |
| `small2_second.json` | `tables2.py` | graphics processor | 12 |  | 23 13:04:47 |

### `contact/ref`: the third program: linear solution, held states, thermal noise

Contact test, part 1. Results stored between 23 December, 09:10 and 23 December, 11:47.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `clock_noise.json` | `clock_noise_sum.py` | processor | 6 |  | 23 11:47:40 |
| `clock_noise_source.json` | `clock_noise.py` | processor |  | 605 | 23 10:59:28 |
| `clock_noise_source_pressure.json` | `clock_noise.py` | processor |  | 614 | 23 11:26:05 |
| `clock_noise_sum.log` | `clock_noise_sum.py` | processor |  |  | 23 11:47:40 |
| `clock_noise_thermal_pressure_wide25_0-4.json` | `clock_noise.py` | processor |  | 508 | 23 11:40:47 |
| `clock_noise_thermal_pressure_wide25_5-10.json` | `clock_noise.py` | processor |  | 552 | 23 11:41:32 |
| `clock_noise_thermal_pressure_wide25_8-8.json` | `clock_noise.py` | processor |  | 312 | 23 11:47:17 |
| `clock_noise_thermal_pressure_wide400_8-8.json` | `clock_noise.py` | processor |  | 317 | 23 11:47:22 |
| `held_0120.json` | `held_0120.py` | processor | 18 |  | 23 11:11:58 |
| `held_D_100.json` | `held.py` | processor | 240 | 962 | 23 10:03:08 |
| `held_D_200.json` | `held.py` | processor | 156 | 978 | 23 10:48:12 |
| `held_D_400_published.json` | `held.py` | processor | 12 | 1654 | 23 10:31:48 |
| `held_N_100.json` | `held.py` | processor | 280 | 962 | 23 10:03:08 |
| `held_N_100_published.json` | `held.py` | processor | 24 | 150 | 23 11:06:21 |
| `held_N_200.json` | `held.py` | processor | 182 | 753 | 23 10:45:51 |
| `held_N_200_published.json` | `held.py` | processor | 24 | 315 | 23 11:11:40 |
| `held_N_400_published.json` | `held.py` | processor | 24 | 1654 | 23 10:31:48 |
| `held_check.json` | `held_check.py` | processor | 24 |  | 23 10:49:19 |
| `held_ref.json` | `held_ref.py` | processor |  |  | 23 10:49:19 |
| `k_scatter.json` | `k_scatter.py` | processor | 3 |  | 23 10:34:50 |
| `lin_check.json` | `lin_check.py` | processor |  | ~1 | 23 09:10:06 |
| `lin_passive.json` | `lin_passive.py` | processor |  |  | 23 10:00:17 |
| `lin_ref.json`, `.log` | `lin_ref.py` | processor |  | ~1013 | 23 09:41:07 |
| `lin_threshold.json` | `lin_threshold.py` | processor |  | ~306 | 23 09:46:45 |
| `noise_drift.json`, `.log` | `noise_drift.py` | processor |  | ~264 | 23 10:01:38 |
| `noise_drift_sum.json`, `.log` | `noise_drift_sum.py` | processor |  |  | 23 10:02:33 |
| `noise_equi.json` | `noise_equi.py` | processor | 81 | ~16 | 23 09:12:59 |
| `noise_fdt.json` | `noise_fdt.py` | processor |  | ~51 | 23 09:13:51 |
| `noise_forms.json`, `.log` | `noise_forms.py` | processor | 16 | ~290 | 23 11:14:52 |
| `noise_forms_lin.json` | `noise_forms_lin.py` | processor | 24 |  | 23 11:07:39 |
| `noise_ref.json`, `.log` | `noise_ref.py` | processor |  |  | 23 09:14:54 |
| `signal_noise.json` | `signal_noise.py` | processor | 18 |  | 23 10:49:30 |
| `third_fast_check.json` | `third_fast_check.py` | processor |  | ~86 | 23 11:31:16 |
| `third_origin.json` | `third_origin.py` | processor | 8 | ~135 | 23 11:03:48 |
| `third_power.json` | `third_power.py` | processor | 80 | ~236 | 23 11:07:14 |
| `third_reflect.json` | `third_reflect.py` | processor | 36 |  | 23 09:39:41 |
| `third_regress.json` | `third_regress.py` | processor | 12 |  | 23 09:23:02 |
| `third_small.json` | `third_small.py` | processor | 189 |  | 23 10:30:57 |
| `third_steps.log` | `third_steps.py` | processor |  | ~330 | 23 09:36:44 |

### `contact/ref2`: the third program, second part, and the predictions of the counts

Contact test, part 2. Results stored between 23 December, 12:04 and 23 December, 13:23.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `clock_noise2.json` | `clock_noise2_sum.py` | processor | 12 |  | 23 13:19:58 |
| `clock_noise2_blocks.json`, `.log` | `clock_noise2_blocks.py` | processor |  |  | 23 13:15:00 |
| `clock_noise2_blocks2.json`, `.log` | `clock_noise2_blocks2.py` | processor |  |  | 23 13:18:33 |
| `clock_noise2_seeds.json` | `clock_noise2_seeds.py` | processor | 10 |  | 23 13:14:30 |
| `clock_noise2_source.json`, `.log` | `clock_noise2.py` | processor |  | 1381 | 23 13:12:08 |
| `clock_noise2_sum.log` | `clock_noise2_sum.py` | processor |  |  | 23 13:19:58 |
| `clock_noise2_thermal.json`, `.log` | `clock_noise2.py` | processor |  | 1312 | 23 12:57:35 |
| `copies_check_held.json` | `copies_check.py` | processor | 9 | ~564 | 23 12:21:22 |
| `copies_check_lin.json` | `copies_check.py` | processor |  |  | 23 12:05:42 |
| `copies_check_noise.json` | `copies_check_noise.py` | processor |  |  | 23 12:26:39 |
| `held2_D_200.json` | `held2.py` | processor | 132 | 935 | 23 12:35:04 |
| `held2_D_400_published.json` | `held2.py` | processor | 4 | 808 | 23 12:48:28 |
| `held2_N_200.json` | `held2.py` | processor | 154 | 775 | 23 12:19:00 |
| `held2_N_400_published.json` | `held2.py` | processor | 8 | 808 | 23 12:48:28 |
| `held2_ref.json` | `held2_tables.py` | processor | 298 |  | 23 12:49:00 |
| `held_swing_D.json` | `held_swing.py` | processor | 120 | 510 | 23 13:15:14 |
| `held_swing_N.json` | `held_swing.py` | processor | 120 | 497 | 23 13:06:14 |
| `held_swing_test.json` | `held_swing_test.py` | processor | 30 |  | 23 13:20:35 |
| `kin_gate.json` | `kin_gate.py` | processor | 21 | ~268 | 23 12:33:54 |
| `kin_gate_tables.json` | `kin_gate_tables.py` | processor | 68 |  | 23 12:36:36 |
| `lin_swing.log` | `lin_swing.py` | processor |  |  | 23 12:08:44 |
| `noise_check.json`, `.log` | `noise_check.py` | processor |  | ~18 | 23 12:04:42 |
| `package_check.log` | `package_check.py` | processor |  |  | 23 13:23:29 |
| `predictions.json` | `predictions.py` | processor | 14 sets |  | 23 13:16:27 |
| `predictions_test.log` | `predictions_test.py` | processor |  |  | 23 13:16:27 |
| `predictions_voltage.json` | `predictions_voltage.py` | processor | 9 |  | 23 13:19:24 |
| `r3_drift.json` | `r3_drift.py` | processor | 19 |  | 23 12:34:32 |
| `r3_more_drift.json` | `r3_more_drift.py` | processor | 120 |  | 23 12:35:23 |
| `r3_tables.json` | `r3_tables.py` | processor |  |  | 23 12:14:24 |
| `r3_threshold65.json` | `r3_threshold65.py` | processor | 3 | ~70 | 23 12:39:55 |
| `r4_chain.json` | `r4_chain.py` | processor | 25 |  | 23 12:09:50 |
| `r4_forms.json` | `r4_swing_drift.py` | processor | 28 |  | 23 12:20:22 |
| `r4_geometry.json` | `r4_geometry.py` | processor | 24 |  | 23 12:19:59 |
| `r4_pushes.json` | `r4_pushes.py` | processor | 55 |  | 23 12:45:18 |
| `r4_second.json` | `r4_second.py` | processor | 15 |  | 23 12:23:46 |
| `r4_step.json` | `r4_step.py` | processor | 15 |  | 23 12:24:43 |

### `contact/physics`: literature and kinetic check of the contact law

Contact test, part 1. Results stored between 23 December, 09:14 and 23 December, 09:58.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `p1_bits.out` | `p1_bits.py` | processor |  |  | 23 09:55:12 |
| `p1_bits_kin.out` | `p1_bits_kin.py` | processor |  | ~207 | 23 09:47:33 |
| `p1_bits_kin2.out` | `p1_bits_kin2.py` | processor |  | ~92 | 23 09:56:20 |
| `p1_cell.out` | `p1_cell.py` | processor |  |  | 23 09:47:28 |
| `p1_cell2.out` | `p1_cell2.py` | processor |  |  | 23 09:35:48 |
| `p1_drift.out` | `p1_drift.py` | processor |  |  | 23 09:58:03 |
| `p1_kinetic_tests.out` | `p1_kinetic.py` | processor |  |  | 23 09:14:41 |
| `p1_local.out` | `p1_local.py` | processor |  |  | 23 09:33:16 |
| `p1_step.out` | `p1_step.py` | processor |  |  | 23 09:50:05 |
| `p1_step_first_run.out` | `p1_step.py` | processor |  |  | 23 09:48:40 |
| `p1_stub.out` | `p1_stub.py` | processor |  |  | 23 09:37:04 |
| `p1_table.out` | `p1_table.py` | processor |  |  | 23 09:16:03 |
| `p2_ballistic.out` | `p2_ballistic.py` | processor |  |  | 23 09:32:26 |
| `p4_noise.out` | `p4_noise.py` | processor |  |  | 23 09:48:36 |

### `contact/gap`: where the difference between Part VI's two codes at the source end came from

Contact test, part 2. Results stored between 23 December, 13:10 and 23 December, 15:03.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `analysis.json` | `analyse.py` | processor |  |  | 23 14:59:43 |
| `gap.json` | `gap_json.py` | processor |  |  | 23 15:03:01 |
| `hashes.txt` | hash list, made by hand | processor |  |  | 23 14:58:24 |
| `method_checks.json` | `method_checks.py` | processor |  |  | 23 14:59:44 |
| `ranges.json` | `ranges.py` | processor |  |  | 23 14:59:54 |
| `raw_fig4_first_99.json` | `gap_fig4.py` | processor | 21 | 124 | 23 14:43:29 |
| `raw_fig4_second_240.json` | `gap_fig4.py` | processor | 21 | 827 | 23 14:57:19 |
| `raw_first_199.json` | `gap_first.py` | processor | 84 | 709 | 23 13:29:44 |
| `raw_first_99.json` | `gap_first.py` | processor | 84 | 391 | 23 13:17:34 |
| `raw_second_ghost_240.json` | `gap_second.py` | processor | 54 | 837 | 23 13:10:47 |
| `raw_second_ghost_480.json` | `gap_second.py` | processor | 36 | 1030 | 23 13:36:02 |
| `raw_second_ghostp_240.json` | `gap_more.py` | processor | 12 | 291 | 23 13:39:03 |
| `raw_second_ghostp_480.json` | `gap_more.py` | processor | 12 | 657 | 23 14:09:46 |
| `raw_second_x0_240.json` | `gap_second.py` | processor | 58 | 1273 | 23 13:18:02 |
| `raw_second_x0_480.json` | `gap_second.py` | processor | 27 | 1350 | 23 13:58:46 |
| `raw_table2_first_99.json` | `gap_table2.py` | processor | 63 | 138 | 23 14:28:29 |
| `raw_table2_second_240.json` | `gap_table2.py` | processor | 63 | 976 | 23 14:44:48 |
| `raw_third_100.json` | `gap_third.py` | processor | 18 | 79 | 23 14:11:06 |
| `raw_third_200.json` | `gap_third.py` | processor | 18 | 409 | 23 14:17:55 |
| `raw_third_400.json` | `gap_third.py` | processor | 18 | 1293 | 23 14:39:28 |
| `regress.json` | `regress.py` | processor | 35 |  | 23 14:59:44 |
| `section8_first.json` | `gap_more.py` | processor | 6 | 152 | 23 14:13:19 |
| `section8_more.json` | `gap_more.py` | processor | 11 | 767 | 23 14:26:09 |
| `section8_second.json` | `gap_more.py` | processor | 24 | ~827 | 23 14:10:45 |
| `section8_small.json` | `gap_more.py` | processor | 16 | 785 | 23 14:57:56 |
| `section8_table.json` | `section8_read.py` | processor | 30 |  | 23 15:03:49 |
| `small_first_99.json` | `gap_small.py` | processor | 12 | 344 | 23 13:44:49 |
| `small_second_240.json` | `gap_small.py` | processor | 8 | 48 | 23 13:34:09 |
| `small_second_time_240.json` | `gap_small.py` | processor | 10 | 329 | 23 13:50:21 |

### `contact/review`: review of both codes and drivers before the long rows

Contact test, between parts 1 and 2. Results stored between 23 December, 12:05 and 23 December, 12:41.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `t10_graph_logic.log` | `t10_graph_logic.py` | processor |  | ~94 | 23 12:26:31 |
| `t11_slowest.log` | `t11_slowest.py` | processor |  |  | 23 12:23:43 |
| `t12_waves_in.log` | `t12_waves_in.py` | processor |  |  | 23 12:24:35 |
| `t13_package.log` | `t13_package.py` | processor |  |  | 23 12:41:57 |
| `t14_sizes.log` | `t14_sizes.py` | processor |  |  | 23 12:26:29 |
| `t15_more.log` | `t15_more.py` | processor |  |  | 23 12:30:45 |
| `t16_chatter.log` | `t16_chatter.py` | processor |  | ~202 | 23 12:41:18 |
| `t17_table_keys.log` | `t17_table_keys.py` | processor |  |  | 23 12:35:44 |
| `t1_waves.log` | `t1_waves.py` | processor |  |  | 23 12:05:40 |
| `t2_noise_seeds.log` | `t2_noise_seeds.py` | processor |  |  | 23 12:05:47 |
| `t3_same_noise.log` | `t3_same_noise.py` | processor |  | ~396 | 23 12:17:29 |
| `t4_reading.log` | `t4_reading.py` | processor |  |  | 23 12:07:38 |
| `t5_stored_rows.log` | `t5_stored_rows.py` | processor |  |  | 23 12:08:01 |
| `t6_exact_waves.log` | `t6_exact_waves.py` | processor |  | ~281 | 23 12:15:15 |
| `t7_first.json`, `.log` | `t7_drivers_short.py` | processor | 7 | 133 | 23 12:19:28 |
| `t7_second.json`, `.log` | `t7_drivers_short.py` | processor | 7 | 240 | 23 12:25:51 |
| `t8_incomplete.log` | `t8_incomplete.py` | processor |  |  | 23 12:20:45 |
| `table_first.json` | `t2_noise_seeds.py` | processor |  |  | 23 12:05:44 |
| `table_second.json` | `t2_noise_seeds.py` | processor |  |  | 23 12:05:45 |

### `contact/recount_first`: blind recount of the first code's rows

Contact test, after part 2. Results stored between 23 December, 15:24 and 23 December, 15:43.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `c1_compare.json`, `.log` | `c1_compare.py` | processor |  |  | 23 15:29:02 |
| `c2_exact.log` | `c2_exact.py` | processor |  |  | 23 15:29:25 |
| `c3_slots_and_frozen.log` | `c3_slots_and_frozen.py` | processor |  |  | 23 15:30:00 |
| `c4_report_tables.log` | `c4_report_tables.py` | processor |  |  | 23 15:35:12 |
| `c5_tails.log` | `c5_tails.py` | processor |  |  | 23 15:35:59 |
| `c6_few_wrong.log` | `c6_few_wrong.py` | processor |  |  | 23 15:38:00 |
| `c7_large_values.log` | `c7_large_values.py` | processor |  |  | 23 15:38:44 |
| `m1_recount.log` | `m1_recount.py` | processor |  |  | 23 15:24:54 |
| `m2_plain_python.log` | `m2_plain_python.py` | processor |  |  | 23 15:37:44 |
| `p1_package_check.log` | `p1_package_check.py` | processor |  |  | 23 15:43:11 |
| `r1_check_rows.json`, `.log` | `r1_check_rows.py` | processor |  | ~388 | 23 15:27:00 |
| `r2_contact_used.log` | `r2_contact_used.py` | processor |  |  | 23 15:27:46 |
| `r3_noise_used.log` | `r3_noise_used.py` | processor |  |  | 23 15:28:20 |
| `r4_noise_from_seed.log` | `r4_noise_from_seed.py` | processor |  |  | 23 15:37:33 |
| `r5_second_code_seeds.log` | `r5_second_code_seeds.py` | processor |  |  | 23 15:36:02 |
| `recount_first.json` | `m1_recount.py` | processor | 14 sets |  | 23 15:24:53 |
| `recount_first_details.json` | `m1_recount.py` | processor | 14 sets |  | 23 15:24:54 |
| `t1_reader_on_part6.log` | `t1_reader_on_part6.py` | processor |  |  | 23 15:37:41 |
| `t2_reader_wrong_slots.log` | `t2_reader_wrong_slots.py` | processor |  |  | 23 15:37:41 |
| `t3_two_ways.log` | `t3_two_ways.py` | processor |  |  | 23 15:41:20 |

### `contact/recount_second`: blind recount of the second code's rows

Contact test, after part 2. Results stored between 23 December, 15:51 and 23 December, 16:05.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `beside.log` | `beside.py` | processor |  |  | 23 16:02:38 |
| `check_held.log` | `check_held.py` | processor |  |  | 23 15:56:44 |
| `check_package.log` | `check_package.py` | processor |  |  | 23 16:05:06 |
| `check_rows.json`, `.log` | `check_rows.py` | processor |  |  | 23 15:56:51 |
| `compare.log` | `compare.py` | processor |  |  | 23 15:52:32 |
| `compare_details.log` | `compare_details.py` | processor |  |  | 23 15:53:44 |
| `compare_result_second.json` | `compare.py` | processor |  |  | 23 15:52:32 |
| `differences.csv` | `make_tables.py` | processor |  |  | 23 16:05:41 |
| `expected.json`, `.log` | `expected.py` | processor | 38 |  | 23 15:58:21 |
| `make_tables.log` | `make_tables.py` | processor |  |  | 23 16:05:41 |
| `normal.log` | `normal.py` | processor |  |  | 23 15:59:51 |
| `recount_second.json` | `recount.py` | processor | 14 sets |  | 23 15:51:52 |
| `recount_second_details.json` | `recount.py` | processor | 14 sets |  | 23 15:51:53 |
| `report_tables.json` | `make_tables.py` | processor | 16 sets |  | 23 16:05:41 |
| `rerun.json`, `.log` | `rerun.py` | processor | 13 | ~419 | 23 16:04:57 |
| `test_against_part6.log` | `test_against_part6.py` | processor |  |  | 23 15:52:13 |
| `test_reader.log` | `test_reader.py` | processor |  |  | 23 15:52:12 |

## 2. Round 1 (`model/`), 23 and 24 December 2026

### `model/merge`: the orchestrating session's comparison of both codes, both recounts and the plan

Round 1, comparison. Results stored between 24 December, 03:31 and 24 December, 03:31.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `merge.json`, `.txt` | `merge.py` | processor |  |  | 24 03:31:52 |

### `model/first`: Part VI's first code with the mirrored arm (lane A)

Round 1, stages 1 to 3: tests, held states, tuning and test rows; two sittings, the second with the plan's added part. Results stored between 23 December, 16:48 and 23 December, 20:13. The names with `2` (`rows2`, `held2`, `choice2`, `result2`) belong to the second sitting, which counts; `held_*`, `choice.json`, `result_first.json` are the first sitting's, before the plan's added part.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `analysis.json` | `analysis.py` | processor |  |  | 23 17:16:53 |
| `choice.json` | `rows_first.py` | processor | 8 sets |  | 23 17:08:03 |
| `choice2.json` | `rows2.py` | processor | 10 sets |  | 23 19:50:09 |
| `choose.log` | `rows_first.py` | processor |  |  | 23 17:08:03 |
| `compare_lane_C.log` | `compare_lane_C.py` | processor |  |  | 23 19:56:27 |
| `designs_lane_C.json` | `take_design.py` | processor | 2 sets |  | 23 19:42:10 |
| `f_chance.log` | `f_chance.py` | processor |  |  | 23 20:09:02 |
| `f_two_reads.log` | `f_two_reads.py` | processor |  |  | 23 20:09:08 |
| `failed_bits.log` | `failed_bits.py` | processor |  |  | 23 20:11:49 |
| `failed_rows.json`, `.log` | `failed_rows.py` | graphics processor | 6 | ~84 | 23 19:18:07 |
| `first_sitting_files_check.log` | `verify.py` | processor |  |  | 23 20:13:00 |
| `grid_check.log` | `grid_check.py` | graphics processor |  | ~118 | 23 17:21:24 |
| `hashes.log` | `verify.py` | processor |  |  | 23 17:16:26 |
| `hashes2.log` | `verify.py` | processor |  |  | 23 20:12:40 |
| `held2.log` | `held2.py` | processor |  | ~16 | 23 18:40:29 |
| `held2_first.json` | `held2.py` | graphics processor | 66 |  | 23 18:40:20 |
| `held2_grids.json` | `held2.py` | graphics processor | 60 |  | 23 18:40:29 |
| `held2_quarter_extra.json` | `held2.py` | graphics processor | 168 |  | 23 18:40:24 |
| `held_first.json` | `held_states.py` | graphics processor | 66 |  | 23 17:06:40 |
| `held_grids.json` | `held_states.py` | graphics processor | 60 |  | 23 17:06:49 |
| `held_quarter_extra.json` | `held_states.py` | graphics processor | 144 |  | 23 17:06:44 |
| `held_states.log` | `held_states.py` | graphics processor |  | ~30 | 23 17:06:50 |
| `lane_C_design_choice_copy.json` | `take_design.py` (copy of `mirror/design_choice.json`) | processor |  |  | 23 18:24:39 |
| `lin_answer.json`, `.log` | `lin_answer.py` | processor | 6 |  | 23 16:52:12 |
| `lin_clear15.json` | `lin_clear15.py` | processor | 9 |  | 23 18:19:54 |
| `lin_designs.json`, `.log` | `lin_designs.py` | processor | 4 |  | 23 19:43:55 |
| `lin_noise.json` | `lin_noise.py` | processor |  | ~38 | 23 16:48:54 |
| `linear_F.log` | `lin_designs.py` | processor |  |  | 23 19:00:47 |
| `packages_check_1.log` | `verify.py` | processor |  |  | 23 18:34:09 |
| `packages_check_2.log` | `verify.py` | processor |  |  | 23 20:12:39 |
| `read_check.log` | `read_check.py` | processor |  |  | 23 18:50:29 |
| `rest_fine_step.json` | `rest_fine_step.py` | graphics processor | 8 | ~227 | 23 20:05:34 |
| `result.log` | `rows_first.py` | processor |  |  | 23 17:15:54 |
| `result2.log` | `rows2.py` | processor |  |  | 23 20:08:32 |
| `result2_first.json` | `rows2.py` | processor | 7 sets |  | 23 20:08:29 |
| `result_first.json` | `rows_first.py` | processor | 5 sets |  | 23 17:15:54 |
| `rows2/half_QB150.json` | `rows2.py` | graphics processor | 128 | 7.9 | 23 18:51:46 |
| `rows2/half_QV150.json` | `rows2.py` | graphics processor | 128 | 8.1 | 23 18:51:56 |
| `rows2/test_M220.json` | `rows2.py` | graphics processor | 256 | 14 | 23 18:49:38 |
| `rows2/test_M50.json` | `rows2.py` | graphics processor | 256 | 14 | 23 18:49:53 |
| `rows2/test_MC1.json` | `rows2.py` | graphics processor | 256 | 16 | 23 19:50:34 |
| `rows2/test_MC2.json` | `rows2.py` | graphics processor | 256 | 15 | 23 19:50:52 |
| `rows2/test_QB0.json` | `rows2.py` | graphics processor | 256 | 14 | 23 18:50:38 |
| `rows2/test_QB150.json` | `rows2.py` | graphics processor | 256 | 13 | 23 18:50:08 |
| `rows2/test_QV150.json` | `rows2.py` | graphics processor | 256 | 13 | 23 18:50:22 |
| `rows2/tune_M220.json` | `rows2.py` | graphics processor | 90 | 5.5 | 23 18:48:40 |
| `rows2/tune_M50.json` | `rows2.py` | graphics processor | 90 | 5.5 | 23 18:48:46 |
| `rows2/tune_MC1.json` | `rows2.py` | graphics processor | 90 | 6.0 | 23 19:49:56 |
| `rows2/tune_MC2.json` | `rows2.py` | graphics processor | 90 | 6.0 | 23 19:50:04 |
| `rows2/tune_QB0.json` | `rows2.py` | graphics processor | 18 | 2.8 | 23 18:48:57 |
| `rows2/tune_QB150.json` | `rows2.py` | graphics processor | 18 | 2.6 | 23 18:48:49 |
| `rows2/tune_QV150.json` | `rows2.py` | graphics processor | 18 | 2.6 | 23 18:48:53 |
| `s2_look.log` | `s2_look.py` | graphics processor |  | ~155 | 23 18:15:18 |
| `s2_shift.json` | `s2_shift.py` | graphics processor |  |  | 23 18:40:06 |
| `s2_shift_M220.log` | `s2_shift.py` | graphics processor |  | ~182 | 23 18:25:56 |
| `s2_shift_dt.log` | `s2_shift.py` | processor |  | ~129 | 23 18:40:06 |
| `schema_check.log` | `schema_check.py` | processor |  |  | 23 20:09:59 |
| `second_sitting_checks/friction_rows.json` | `second_sitting_checks/friction_rows.py` | processor |  |  | 23 19:22:54 |
| `second_sitting_checks/friction_rows_2.log` | `second_sitting_checks/friction_rows.py` | processor |  |  | 23 19:22:54 |
| `second_sitting_checks/noise_friction.log` | `second_sitting_checks/noise_friction.py` | processor |  |  | 23 18:32:12 |
| `second_sitting_checks/noise_pressure.log` | `second_sitting_checks/noise_pressure.py` | processor |  |  | 23 18:30:54 |
| `second_sitting_checks/read_ends.log` | command typed by hand | processor |  |  | 23 18:59:21 |
| `second_sitting_checks/why_grid.log` | `second_sitting_checks/why_grid.py` | processor |  |  | 23 18:09:41 |
| `seeds2.log` | `rows2.py` | processor |  |  | 23 20:08:39 |
| `t1_held_again_card.json`, `.log` | `t1_held_again.py` | graphics processor |  | 1.1 | 23 16:50:31 |
| `t1_held_again_cpu.json`, `.log` | `t1_held_again.py` | processor |  | 230 | 23 16:49:17 |
| `t234_card.log` | `t2345.py` | graphics processor |  | ~30 | 23 16:51:25 |
| `t2_card.json` | `t2345.py` | graphics processor | 48 | 1.4 | 23 16:51:06 |
| `t3_card.json` | `t2345.py` | graphics processor | 12 |  | 23 16:51:09 |
| `t3_ends.json` | `t3_ends.py` | graphics processor | 14 | ~14 | 23 16:53:37 |
| `t3_grids.json`, `.log` | `t3_grids.py` | graphics processor | 24 | ~21 | 23 16:52:52 |
| `t4_card.json` | `t2345.py` | graphics processor |  |  | 23 16:51:24 |
| `t5_card.json`, `.log` | `t2345.py` | graphics processor | 56 | 297 | 23 17:04:08 |
| `t5_designs.json` | `t5_designs.py` | graphics processor | 8 | ~114 | 23 20:01:47 |
| `t5_designs_fine.json` | `t5_designs_fine.py` | graphics processor | 2 | ~154 | 23 20:10:52 |
| `t6_card_17.log` | `t6_card_against_processor.py` | processor |  | ~1074 | 23 18:57:28 |
| `t6_card_2.log` | `t6_card_against_processor.py` | graphics processor |  | ~175 | 23 16:54:14 |
| `t6_card_against_processor_17.json` | `t6_card_against_processor.py` | both |  |  | 23 18:57:28 |
| `t6_card_against_processor_2.json` | `t6_card_against_processor.py` | both |  |  | 23 16:54:13 |
| `t6b_card.log` | `t6b_card_against_processor.py` | processor |  | ~930 | 23 19:41:02 |
| `t6b_card_against_processor.json` | `t6b_card_against_processor.py` | both |  |  | 23 19:41:01 |
| `t6c_card.log` | `t6c_designs.py` | processor |  | ~139 | 23 19:49:43 |
| `t6c_designs.json` | `t6c_designs.py` | both |  |  | 23 19:49:43 |
| `t_second_1_card.json` | `t_second.py` | graphics processor |  |  | 23 18:36:31 |
| `t_second_2_card.json` | `t_second.py` | graphics processor | 6 |  | 23 18:36:32 |
| `t_second_3_card.json` | `t_second.py` | graphics processor | 24 |  | 23 18:36:35 |
| `t_second_4_card.json` | `t_second.py` | graphics processor | 6 |  | 23 18:36:39 |
| `t_second_5a_card.json` | `t_second.py` | graphics processor | 12 |  | 23 18:44:11 |
| `t_second_5b_card.json` | `t_second.py` | graphics processor | 9 |  | 23 18:45:08 |
| `t_second_5c_card.json` | `t_second.py` | graphics processor | 9 |  | 23 18:47:35 |
| `t_second_card.log` | `t_second.py` | processor |  | ~426 | 23 18:47:35 |
| `take_design.log` | `take_design.py` | processor |  |  | 23 19:42:10 |

### `model/second`: Part VI's second code with the mirrored arm (lane B)

Round 1, stages 1 to 3, as lane A. Results stored between 23 December, 16:49 and 23 December, 20:09. The rows ran in three holds of the card of 711 s, 799 s and 511 s (`logs/chain_main1.log` to `chain_main3.log` of the study), several row files in each. The rows of MC1 of the second hold had a wrong stiffness and were thrown away by the lane; those of the third hold replace them.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `designs_C.json` | written by hand from `mirror/design_choice.json` | processor | 2 |  | 23 19:30:37 |
| `failed_rows.json` | `failed_rows.py` | processor | 8 |  | 23 19:45:23 |
| `gridcheck_read.json` | `gridcheck.py` | graphics processor | 28 |  | 23 19:49:57 |
| `hashes.json` | `hashes.py` | processor | 56 |  | 23 20:09:28 |
| `held_second.json` | `driveb.py` | graphics processor | 152 |  | 23 18:57:46 |
| `kwide.json` | `kwide.py` | processor | 6 |  | 23 19:21:29 |
| `lin2_mirror.json` | `lin2.py` | processor | 9 |  | 23 16:54:49 |
| `lin2_mirror_960.json` | `lin2.py` | processor | 9 | ~235 | 23 18:29:06 |
| `lin2_pressure.json` | `lin2.py` | processor | 6 |  | 23 17:16:47 |
| `lin2_study.json` | `lin2.py` | processor | 30 |  | 23 16:49:36 |
| `lin_passive.json` | `lin_passive.py` | processor | 7 |  | 23 20:00:58 |
| `lin_passive2.json` | `lin_passive2.py` | processor | 7 |  | 23 20:04:43 |
| `lin_port.json` | `lin_port.py` | processor | 7 |  | 23 19:49:55 |
| `logs/check_rows.log` | `check_rows.py` | processor |  |  | 23 19:52:03 |
| `logs/driveb_before_1931.py.txt` | `driveb.py` | processor |  |  | 23 19:11:49 |
| `logs/driveb_check.log` | `driveb.py` | processor |  |  | 23 18:24:34 |
| `logs/gridcheck_run.log` | `gridcheck.py` | processor |  | ~240 | 23 19:49:34 |
| `logs/stage1b_noise240.log` | `stage1b.py` | graphics processor |  | ~401 | 23 18:22:54 |
| `logs/stage1b_noise480.log` | `stage1b.py` | graphics processor |  | ~624 | 23 18:36:23 |
| `logs/t5m960_cpu.log` | `t5m960_cpu.py` | processor |  | ~2421 | 23 20:08:44 |
| `logs/t_kpoly.log` | `t_kpoly.py` | processor |  |  | 23 19:18:23 |
| `logs/t_kwall.log` | `t_kwall.py` | processor |  |  | 23 19:17:10 |
| `logs/t_need.log` | `t_need.py` | processor |  |  | 23 18:26:29 |
| `memory.json` | `memory.py` | processor |  |  | 23 19:50:36 |
| `raw/t3_forms.json` | `stage1.py` | processor |  |  | 23 17:10:26 |
| `raw2/held_more_C_480.json` | `held_more.py` | processor | 20 |  | 23 19:25:57 |
| `raw2/held_more_C_960.json` | `held_more.py` | processor | 20 |  | 23 19:37:26 |
| `raw2/held_more_M0_960.json` | `held_more.py` | processor | 12 |  | 23 19:45:55 |
| `restC.json` | `restC.py` | graphics processor | 4 |  | 23 19:41:55 |
| `restC_lin.json` | `restC.py` | processor | 4 |  | 23 19:23:26 |
| `result_second.json` | `driveb.py` | processor | 7 sets |  | 23 19:51:46 |
| `rows/choice_M220.json` | `driveb.py` | processor |  |  | 23 18:59:53 |
| `rows/choice_M50.json` | `driveb.py` | processor |  |  | 23 18:59:53 |
| `rows/choice_MC1.json` | `driveb.py` | processor |  |  | 23 19:42:38 |
| `rows/choice_MC2.json` | `driveb.py` | processor |  |  | 23 19:20:35 |
| `rows/choice_QB0.json` | `driveb.py` | processor |  |  | 23 18:59:53 |
| `rows/choice_QB0p.json` | `driveb.py` | processor |  |  | 23 19:24:04 |
| `rows/choice_QB150.json` | `driveb.py` | processor |  |  | 23 18:59:53 |
| `rows/choice_QB150p.json` | `driveb.py` | processor |  |  | 23 19:24:04 |
| `rows/choice_QV150.json` | `driveb.py` | processor |  |  | 23 18:59:53 |
| `rows/choice_QV150p.json` | `driveb.py` | processor |  |  | 23 19:24:04 |
| `rows/held_01.json` | `driveb.py` | graphics processor | 152 | 11 | 23 18:57:45 |
| `rows/less_01.json` | `driveb.py` | graphics processor | 256 | 83 | 23 19:09:19 |
| `rows/less_02.json` | `driveb.py` | graphics processor | 256 | 96 | 23 19:31:28 |
| `rows/test_01.json` | `driveb.py` | graphics processor | 512 | 193 | 23 19:03:17 |
| `rows/test_02.json` | `driveb.py` | graphics processor | 384 | 125 | 23 19:05:31 |
| `rows/test_03.json` | `driveb.py` | graphics processor | 384 | 130 | 23 19:07:48 |
| `rows/test_04_MC2.json` | `driveb.py` | graphics processor | 256 | 194 | 23 19:51:33 |
| `rows/test_05.json` | `driveb.py` | graphics processor | 384 | 144 | 23 19:26:38 |
| `rows/test_06.json` | `driveb.py` | graphics processor | 384 | 167 | 23 19:29:38 |
| `rows/test_07.json` | `driveb.py` | graphics processor | 256 | 98 | 23 19:44:26 |
| `rows/tune_01.json` | `driveb.py` | graphics processor | 288 | 118 | 23 18:59:52 |
| `rows/tune_02_MC2.json` | `driveb.py` | graphics processor | 90 | 70 | 23 19:51:31 |
| `rows/tune_03.json` | `driveb.py` | graphics processor | 90 | 36 | 23 19:42:37 |
| `stage1.json` | `stage1.py` | graphics processor |  |  | 23 17:19:53 |
| `stage1b.json` | `stage1b.py` | graphics processor |  |  | 23 18:37:00 |
| `t3_detail.json` | `t3_detail.py` | processor | 12 | ~284 | 23 18:21:15 |
| `t5_mirror960.json` | `t5m960_cpu.py` | processor |  |  | 23 20:09:17 |
| `t6_full.json` | `t6_devices.py` | both |  |  | 23 17:21:40 |
| `t6_short.json` | `t6_devices.py` | both |  |  | 23 17:04:19 |
| `t6b.json` | `t6b.py` | both |  |  | 23 18:47:54 |
| `t6c.json` | `t6c.py` | both | 4 |  | 23 19:41:13 |

### `model/mirror`: the design program: linear noise, the search for the arm, predictions, graphene's own drift law (lane C)

Round 1, stages C1 to C4. Results stored between 23 December, 16:33 and 23 December, 21:07. Where the program is given as one of several, the notes do not say which.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `c4_count.json` | `c4_count.py` | processor | 27 | ~207 | 23 19:11:33 |
| `c4_count_fine.log` | `c4_count_fine.py` | processor |  |  | 23 19:11:49 |
| `c4_fill.json` | `c4_fill.py` | processor | 10 |  | 23 20:10:46 |
| `c4_late.json` | `c4_late.py` | processor | 4 |  | 23 19:38:21 |
| `c4_lin.json` | `c4_run.py` | processor | 2 | ~14 | 23 18:56:22 |
| `c4_lin2.json` | `c4_run2.py` | processor | 8 | ~171 | 23 19:01:28 |
| `c4_lin3_dirac.json` | `c4_run3.py` | processor | 12 | ~327 | 23 19:07:39 |
| `c4_pair_100.json` | `c4_pair.py` | processor | 10 | ~82 | 23 19:18:22 |
| `c4_pair_200.json` | `c4_pair.py` | processor | 10 | ~246 | 23 19:26:29 |
| `c4_small_100.json` | `c4_pair.py` | processor | 12 | ~85 | 23 19:15:37 |
| `cellnoise.log` | `cellnoise.py` | processor |  |  | 23 20:00:14 |
| `cellnoise2_100.json`, `.log` | `cellnoise2.py` | processor | 5 |  | 23 20:47:49 |
| `cellnoise2_200.json`, `.log` | `cellnoise2.py` | processor | 5 |  | 23 20:54:32 |
| `cellnoise2_50.json` | `cellnoise2.py` | processor | 5 |  | 23 20:35:27 |
| `cellnoise2_test.log` | `cellnoise2_test.py` | processor |  |  | 23 20:35:50 |
| `cfg_r1.json` | settings of a search with `opt.py` | processor |  |  | 23 17:06:31 |
| `cfg_s1.json` | settings of a search with `opt.py` | processor |  |  | 23 16:51:49 |
| `cfg_s2.json` | settings of a search with `opt.py` | processor |  |  | 23 16:51:49 |
| `cfg_s4.json` | settings of a search with `opt.py` | processor |  |  | 23 17:01:39 |
| `cfg_s5.json` | settings of a search with `opt.py` | processor |  |  | 23 17:01:39 |
| `cfg_w1.json` | settings of a search with `opt.py` | processor |  |  | 23 17:06:31 |
| `d200.log` | `d200.py` | processor |  |  | 23 20:32:28 |
| `dbg_lost4_mc1_100.log` | `dbg_lost4.py` | processor |  | ~19 | 23 20:54:59 |
| `dbg_lost4_mc1_rest.log` | `dbg_lost4.py` | processor |  | ~23 | 23 20:55:41 |
| `design_choice.json` | `mk_choice.py` | processor |  |  | 23 18:24:39 |
| `drift_law.json` | `mk_drift.py` | processor |  |  | 23 20:11:03 |
| `drift_law_first.json` | `mk_drift.py` | processor |  |  | 23 19:38:42 |
| `fdt_again.log` | `fdt_again.py` | processor |  |  | 23 18:35:41 |
| `fdt_mirror.json` | `fdt_mirror.py` | processor | 9 |  | 23 16:33:04 |
| `lin_again.log` | `lin.py` | processor |  | ~4 | 23 18:35:37 |
| `look_F.log` | `look_F.py` | processor |  |  | 23 21:07:32 |
| `loss_100_0.json` | `lossgrid2.py` | processor | 10 | ~141 | 23 20:21:31 |
| `loss_100_15.json` | `lossgrid2.py` | processor | 10 | ~300 | 23 20:42:07 |
| `loss_100_30.json` | `lossgrid2.py` | processor | 10 | ~235 | 23 20:17:17 |
| `loss_200_0.json`, `.log` | `lossgrid.py` | processor | 5 | ~361 | 23 20:09:23 |
| `loss_200_30.json`, `.log` | `lossgrid2.py` | processor | 4 | ~640 | 23 20:32:14 |
| `loss_mc3_100.json` | `lossgrid3.py` | processor | 6 | ~154 | 23 20:31:11 |
| `loss_mc3_200.json` | `lossgrid3.py` | processor | 3 | ~376 | 23 20:37:30 |
| `near2_r.json` | `near2.py` | processor | 24 | ~64 | 23 18:17:42 |
| `near2_w.json` | `near2.py` | processor | 25 | ~61 | 23 18:17:39 |
| `near3_r.json`, `.log` | `near3.py` | processor | 12 | ~43 | 23 18:18:49 |
| `near3_w.json`, `.log` | `near3.py` | processor | 12 | ~41 | 23 18:18:47 |
| `near4.json` | `near4.py` | processor | 30 | ~73 | 23 20:22:56 |
| `near_r.json` | `near.py` | processor | 24 | ~26 | 23 18:11:55 |
| `near_w.json` | `near.py` | processor | 25 | ~25 | 23 18:11:54 |
| `noise_on.log` | `noise_on.py` | processor |  |  | 23 20:25:03 |
| `nr_3.json` | `noisy4.py` or `noisy6.py` | processor |  | ~453 | 23 21:05:11 |
| `nr_3_in.json` | `mk_nr3.py` | processor | 1 |  | 23 20:57:34 |
| `nr_C.json`, `.npz` | `noisy2.py` | processor |  | ~1272 | 23 18:52:38 |
| `nr_C2.json`, `.npz` | `noisy2.py` | processor |  | ~1251 | 23 19:47:46 |
| `nr_C2_in.json` | `mk_nr2.py` | processor | 2 |  | 23 19:26:51 |
| `nr_C_in.json` | `mk_nr.py` | processor | 2 |  | 23 18:30:08 |
| `nr_FC.json` | `noisy4.py` or `noisy6.py` | processor |  | ~827 | 23 20:56:40 |
| `nr_FC_in.json` | `mk_nrF.py` | processor | 3 |  | 23 20:42:49 |
| `nr_FM.json` | `noisy4.py` or `noisy6.py` | processor |  | ~648 | 23 21:07:32 |
| `nr_FM_in.json` | `mk_nrF.py` | processor | 2 |  | 23 20:42:49 |
| `nr_M.json`, `.npz` | `noisy2.py` | processor |  | ~1472 | 23 18:55:58 |
| `nr_M2.json`, `.npz` | `noisy2.py` | processor |  | ~932 | 23 19:54:17 |
| `nr_M2_in.json` | `mk_nr2.py` | processor | 2 |  | 23 19:26:51 |
| `nr_M_in.json` | `mk_nr.py` | processor | 2 |  | 23 18:30:08 |
| `nr_Q.json`, `.npz` | `noisy2.py` | processor |  | ~2715 | 23 19:37:57 |
| `nr_Q2_in.json` | not recorded | processor | 3 |  | 23 18:52:38 |
| `nr_Q3.json`, `.npz` | `noisy6.py` | processor |  | ~1396 | 23 20:21:40 |
| `nr_Q3_in.json` | `mk_q3.py` | processor | 3 |  | 23 19:58:22 |
| `nr_Q_in.json` | `mk_nr.py` | processor | 3 |  | 23 18:30:08 |
| `opt_c220_a.json` | `opt.py` | processor |  | 640 | 23 16:52:18 |
| `opt_c220_s1.json` | `opt.py` | processor |  | 384 | 23 17:02:17 |
| `opt_c220_s2.json` | `opt.py` | processor |  | 309 | 23 16:57:29 |
| `opt_none_b.json` | `opt.py` | processor |  | 413 | 23 16:55:50 |
| `opt_r1.json`, `.log` | `opt.py` | processor |  | 929 | 23 17:22:05 |
| `opt_w1.json`, `.log` | `opt.py` | processor |  | 891 | 23 17:21:27 |
| `predictions.json` | `predict3.py` | processor | 8 sets |  | 23 20:24:17 |
| `predictions_first.json` | `predict.py` | processor | 4 sets |  | 23 18:59:35 |
| `recount_lost.log` | `recount_lost.py` | processor |  |  | 23 20:57:58 |
| `robust_MC1.json`, `.log` | `robust.py` | processor | 32 | ~137 | 23 20:44:48 |
| `robust_MC2.json`, `.log` | `robust.py` | processor | 32 | ~129 | 23 20:47:01 |
| `s1_base.json` | `s1_base.py` | processor | 54 |  | 23 16:39:02 |
| `s2_around.json` | `s2_around.py` | processor | 40 |  | 23 16:49:25 |
| `seq_1.json` | `seqrun.py` | processor | 6 | 214 | 23 16:46:49 |
| `seq_1_in.json` | not recorded | processor | 6 |  | 23 16:42:27 |
| `seq_2.json` | `seqrun.py` | processor | 7 | 254 | 23 17:05:41 |
| `seq_2_in.json` | not recorded | processor | 7 |  | 23 17:01:24 |
| `seq_3r.json` | `seq17.py` | processor | 6 | 164 | 23 18:10:53 |
| `seq_3r_in.json` | `mk_seq3.py` | processor | 6 |  | 23 18:08:06 |
| `seq_3w.json` | `seq17.py` | processor | 6 | 155 | 23 18:10:43 |
| `seq_3w_in.json` | `mk_seq3.py` | processor | 6 |  | 23 18:08:06 |
| `seq_4r.json` | `seq17.py` | processor | 5 | 271 | 23 18:24:09 |
| `seq_4r_in.json` | `mk_seq4.py` | processor | 5 |  | 23 18:19:35 |
| `seq_4w.json` | `seq17.py` | processor | 5 | 271 | 23 18:24:09 |
| `seq_4w_in.json` | `mk_seq4.py` | processor | 5 |  | 23 18:19:35 |
| `seq_5.json` | `seq17.py` | processor | 6 | 236 | 23 20:28:34 |
| `seq_5_in.json` | `mk_seq5.py` | processor | 6 |  | 23 20:24:35 |
| `t0_known_100.json`, `.log` | `t0_known.py` | processor |  | ~175 | 23 16:47:13 |
| `t0_known_50.json` | `t0_known.py` | processor |  |  | 23 16:37:56 |
| `t10_modes.json` | `t10_modes.py` | processor | 6 |  | 23 18:33:37 |
| `t11_fermi.json` | `t11_fermi.py` | processor | 5 |  | 23 18:57:15 |
| `t12_end.log` | `t12_end.py` | processor |  | ~91 | 23 19:57:26 |
| `t13_contact_rest.log` | `dbg_contact5.py` | processor |  |  | 23 20:57:21 |
| `t1_noise_40.json` | `t1_noise.py` | processor | 8 |  | 23 17:00:59 |
| `t3_dlaw.json` | `t3_dlaw.py` | processor | 18 |  | 23 19:12:41 |
| `t4_dtime.json` | `t4_dtime.py` | processor |  |  | 23 17:17:30 |
| `t5_steps.log` | `t5_steps.py` | processor |  | ~32 | 23 18:13:50 |
| `t6_a.json` | `t6_grid.py` | processor | 25 | ~33 | 23 18:15:55 |
| `t6_b.json` | `t6_grid.py` | processor | 5 | ~59 | 23 18:15:09 |
| `t7_m100.json` | `t7_noise.py` | processor | 4 | ~181 | 23 18:28:46 |
| `t7_q50.json` | `t7_noise.py` | processor | 9 | ~93 | 23 18:30:03 |
| `t8_dlaw_ref.log` | `t8_dlaw_ref.py` | processor |  | ~3 | 23 18:32:07 |

### `model/gain`: the gain study: where a chain of cells could get its gain (lane D)

Round 1, stages D0 to D4. Results stored between 23 December, 16:39 and 24 December, 00:00. Files whose names begin with `stopped_` are searches that were stopped early; a later search started from them.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `cand_head_m3.json` | `cand.py` | processor | 24 |  | 23 19:57:50 |
| `cand_m3.json` | `cand.py` | processor | 24 |  | 23 19:16:18 |
| `d0_b9_m5.json` | `d0_known.py` | processor | 8 |  | 23 16:39:59 |
| `d0_free.json` | `d0_free.py` | processor | 33 |  | 23 16:40:21 |
| `d0_mirror.json` | `d0_mirror.py` | processor |  |  | 23 17:15:40 |
| `d0_onset_m5.json` | `d0_known.py` | processor | 80 |  | 23 16:45:41 |
| `d1_contact_m3.json` | `d1_contact.py` | processor | 238 |  | 23 17:23:13 |
| `d2_dispersive.json` | `d2_disp.py` | processor | 7 |  | 23 16:56:49 |
| `d2_plan_cells_m3.json` | `d2_plan.py` | processor | 234 |  | 23 16:55:27 |
| `d2_tune.json` | `d2_tune.py` | processor | 120 |  | 23 16:58:35 |
| `d3a_wave_m3.json` | `d3a_wave.py` | processor | 168 |  | 23 19:10:18 |
| `design_linear.json` | `design.py` | processor | 20 |  | 23 16:54:33 |
| `gain.json` | `make_gain_json.py` | processor |  |  | 23 23:59:47 |
| `make_gain_json.log` | `make_gain_json.py` | processor |  |  | 23 23:03:09 |
| `s100_free.log` | `s100_smoothK.py` | processor |  | ~60 | 23 23:51:08 |
| `s100_load.log` | `s100_smoothK.py` | processor |  | ~197 | 23 23:50:06 |
| `s100_ring.log` | `s100_smoothK.py` | processor |  | ~241 | 23 23:56:00 |
| `s100_smoothK_free.json` | `s100_smoothK.py` | processor | 12 |  | 23 23:51:08 |
| `s100_smoothK_load.json` | `s100_smoothK.py` | processor | 20 |  | 23 23:50:06 |
| `s100_smoothK_ring.json` | `s100_smoothK.py` | processor | 8 |  | 23 23:56:00 |
| `s101_where.json` | `s101_where.py` | processor | 6 |  | 23 23:51:47 |
| `s102_bestchain_40.json`, `.log` | `s102_bestchain.py` | processor | 16 | ~109 | 23 23:58:00 |
| `s103_finalcheck.log` | `s103_finalcheck.py` | processor |  |  | 24 00:00:23 |
| `s10_disp_555.json` | `s10_disp.py` | processor | 720 | ~105 | 23 18:52:21 |
| `s11_head.log` | `s11_head.py` | processor |  | ~96 | 23 18:55:59 |
| `s11_head_m2.json` | `s11_head.py` | processor | 20 |  | 23 18:55:59 |
| `s11_head_m3.json` | `s11_head.py` | processor | 20 | ~150 | 23 20:09:50 |
| `s12_headcheck_m2.json`, `.log` | `s12_headcheck.py` | processor | 48 | ~51 | 23 19:07:21 |
| `s12_headcheck_m2b.log` | `s12_headcheck.py` | processor |  | ~44 | 23 19:07:21 |
| `s12_headcheck_m4.json`, `.log` | `s12_headcheck.py` | processor | 48 | ~111 | 23 19:06:12 |
| `s13_d3b.json` | `s13_d3b.py` | processor | 4608 | ~420 | 23 19:06:09 |
| `s16_d3b_hold.json` | `s16_d3b_hold.py` | processor | 3072 | ~265 | 23 19:12:32 |
| `s17_drift_head_m3.json` | `s17_drift_head.py` | processor | 12 |  | 23 19:11:24 |
| `s18_d3a_fine_m3.json` | `s18_d3a_fine.py` | processor | 294 |  | 23 19:17:35 |
| `s18_d3a_wide_m3.json` | `s18_d3a_fine.py` | processor | 168 |  | 23 19:21:43 |
| `s19b_noise_222_R20_m3.json` | `s19b_noise.py` | processor |  |  | 23 19:59:05 |
| `s1_hold_222_0.85_m3.json` | `s1_hold.py` | processor |  |  | 23 18:28:27 |
| `s1_hold_555_0.85_m3.json` | `s1_hold.py` | processor |  |  | 23 18:21:23 |
| `s20_search3_p1_085_early.json` | `s20_verify.py` | processor | 4 |  | 23 19:50:17 |
| `s20_verify_p1_early.log` | `s20_verify.py` | processor |  | ~313 | 23 19:50:17 |
| `s22_half_m4.json` | `s22_half.py` | processor | 42 | ~353 | 23 19:52:24 |
| `s23_element_m2.json` | `s23_element.py` | processor | 8 |  | 23 19:50:24 |
| `s24_halfslot_m3.json` | `s24_halfslot.py` | processor | 15 | ~108 | 23 19:54:25 |
| `s24b_halfslot_m3.json` | `s24b_halfslot.py` | processor | 24 | ~79 | 23 20:00:11 |
| `s25_numbers.json` | `s25_numbers.py` | processor |  |  | 23 19:58:32 |
| `s26_plan_slot_m3.json` | `s26_plan_slot.py` | processor | 72 | ~82 | 23 20:01:07 |
| `s27_rule_m4.json` | `s27_rule.py` | processor |  |  | 23 20:06:32 |
| `s28_closed.log` | `s28_closed.py` | processor |  | ~197 | 23 20:15:18 |
| `s28_closed_p1_085_p2_085_gen25.json` | `s28_closed.py` | processor | 14 |  | 23 20:15:18 |
| `s29_contact.json` | `s29_contact.py` | processor |  |  | 23 20:10:03 |
| `s2_grid_cell_3_4.json` | `s2_grid.py` | processor | 2 |  | 23 18:30:15 |
| `s2_grid_half_2_3.json` | `s2_grid.py` | processor | 6 |  | 23 18:38:09 |
| `s2_grid_half_2_3_4.json` | `s2_grid.py` | processor | 9 |  | 23 18:32:34 |
| `s2_grid_half_2_3_4_6.json` | `s2_grid.py` | processor | 8 |  | 23 18:29:49 |
| `s2_half_test.log` | `s2_half_test.py` | processor |  | ~10 | 23 18:17:34 |
| `s30_head_edge_cell.log` | `s30_head_edge.py` | processor |  | ~100 | 23 20:18:56 |
| `s30_head_edge_cell_m3.json` | `s30_head_edge.py` | processor | 128 |  | 23 20:17:16 |
| `s30_head_edge_cell_m4.json` | `s30_head_edge.py` | processor | 128 |  | 23 20:18:56 |
| `s30_head_edge_half.log` | `s30_head_edge.py` | processor |  | ~142 | 23 20:15:26 |
| `s30_head_edge_half_m3.json` | `s30_head_edge.py` | processor | 160 |  | 23 20:11:30 |
| `s30_head_edge_half_m4.json` | `s30_head_edge.py` | processor | 160 |  | 23 20:13:04 |
| `s30_head_edge_half_m5.json` | `s30_head_edge.py` | processor | 160 |  | 23 20:15:26 |
| `s31_breakdown.log` | `s31_breakdown.py` | processor |  |  | 23 20:20:51 |
| `s32_buildup.json` | `s32_buildup.py` | processor | 43 |  | 23 20:26:38 |
| `s33_head11_slot_m3.json` | `s33_head11_slot.py` | processor | 32 | ~94 | 23 20:28:23 |
| `s34_runC_cell_m4.json` | `s34_runC_cell.py` | processor | 50 | ~56 | 23 20:27:45 |
| `s36_side_high.json` | `s36_side_high.py` | processor | 40 | ~67 | 23 20:33:18 |
| `s38_tau_m2.json` | `s38_tau.py` | processor | 60 | ~229 | 23 20:45:22 |
| `s39_limit.json` | `s39_limit.py` | processor |  |  | 23 20:36:40 |
| `s3_cross.log` | `s3_cross.py` | processor |  | ~17 | 23 18:19:19 |
| `s3_cross_m2_1.json` | `s3_cross.py` | processor | 36 |  | 23 18:19:19 |
| `s40_fold_m2.json` | `s40_fold.py` | processor | 64 | ~78 | 23 21:33:55 |
| `s41_uniform.json` | `s41_uniform.py` | processor | 128 | ~244 | 23 20:42:16 |
| `s42_artefact.json` | `s42_artefact.py` | processor | 8 | ~199 | 23 20:46:59 |
| `s43_start_h1_085.json` | start cells for a search, taken from an earlier search by hand | processor |  |  | 23 20:45:01 |
| `s43_start_h2_085.json` | start cells for a search, taken from an earlier search by hand | processor |  |  | 23 20:45:01 |
| `s44_uniform_fine_n16.json` | `s44_uniform_fine.py` | processor | 12 | ~4 | 23 20:45:59 |
| `s44_uniform_fine_n32.json` | `s44_uniform_fine.py` | processor | 12 | ~36 | 23 20:46:50 |
| `s45_uniform_visc_n16_v0.20.json` | `s45_uniform_visc.py` | processor | 12 |  | 23 20:47:22 |
| `s46_pattern_n12.json` | `s46_pattern.py` | processor | 120 | ~25 | 23 20:49:55 |
| `s46_pattern_n18.json` | `s46_pattern.py` | processor | 120 | ~71 | 23 21:01:12 |
| `s47_choke_first.log` | `s47_choke.py` | processor |  | ~87 | 23 20:51:52 |
| `s47_choke_m2_stopped_gen10_search3_h2_085.json` | `s47_choke.py` | processor | 16 |  | 23 20:51:52 |
| `s48_exact_check_m2.log` | `s48_exact_check.py` | processor |  | ~377 | 23 20:59:22 |
| `s48_exact_check_m2_ab.json` | `s48_exact_check.py` | processor | 40 |  | 23 20:59:22 |
| `s49_start_h1_085.json` | start cells for a search, taken from an earlier search by hand | processor |  |  | 23 20:55:20 |
| `s49_start_h2_085.json` | start cells for a search, taken from an earlier search by hand | processor |  |  | 23 20:55:20 |
| `s4_feed.log` | `s4_feed.py` | processor |  | ~121 | 23 18:22:10 |
| `s4_feed_m2.json` | `s4_feed.py` | processor | 140 |  | 23 18:22:10 |
| `s52_verify_x2_085.log` | `s52_verify_fine.py` | processor |  | ~425 | 23 21:19:30 |
| `s52_x2_085.json` | `s52_verify_fine.py` | processor | 4 |  | 23 21:19:30 |
| `s54_which.json` | `s54_which.py` | processor | 5 | ~227 | 23 21:23:23 |
| `s55_smoothing_m3.log` | `s55_smoothing.py` | processor |  | ~340 | 23 21:27:56 |
| `s55_smoothing_m3_onset_half_closed_open.json` | `s55_smoothing.py` | processor | 44 |  | 23 21:27:56 |
| `s56_start_y2_085.json` | start cells for a search, taken from an earlier search by hand | processor |  |  | 23 21:23:59 |
| `s57_edge_m3_acb.json` | `s57_edge.py` | processor | 96 |  | 23 21:30:42 |
| `s58_smooth_cell_m3_ad.json` | `s58_smooth_cell.py` | processor | 28 |  | 23 21:32:28 |
| `s59_check_y2_085.log` | `s59_check_open.py` | processor |  | ~675 | 23 21:45:21 |
| `s59_y2_085.json` | `s59_check_open.py` | processor | 2 |  | 23 21:45:21 |
| `s5_holdscan.log` | `s5_holdscan.py` | processor |  | ~1460 | 23 19:03:14 |
| `s5_holdscan_m3.json` | `s5_holdscan.py` | processor | 80 |  | 23 19:03:14 |
| `s60_start_w2_085.json` | start cells for a search, taken from an earlier search by hand | processor |  |  | 23 21:38:54 |
| `s62_exchange_n84.json` | `s62_exchange.py` | processor | 78 | ~34 | 23 21:53:24 |
| `s63_early_w2_085.json`, `.log` | `s63_check_contact.py` | processor | 2 | ~128 | 23 21:56:05 |
| `s66_early_rows_v2_085.json` | start cells for a search, taken from an earlier search by hand | processor |  |  | 23 21:59:43 |
| `s66_early_v2_m3.log` | `s66_slot_closed.py` | processor |  | ~41 | 23 22:00:36 |
| `s66_early_v2_m3_sm0.2.json` | `s66_slot_closed.py` | processor |  |  | 23 22:00:36 |
| `s66_simple040_SS_m3.log` | `s66_slot_closed.py` | processor |  | ~30 | 23 22:32:40 |
| `s66_simple040_SS_m3_sm0.2.json` | `s66_slot_closed.py` | processor |  |  | 23 22:32:40 |
| `s66_simple040_Si_m3.log` | `s66_slot_closed.py` | processor |  | ~35 | 23 22:32:08 |
| `s66_simple040_Si_m3_sm0.2.json` | `s66_slot_closed.py` | processor |  |  | 23 22:32:08 |
| `s66_simple040_So_m3.log` | `s66_slot_closed.py` | processor |  | ~39 | 23 22:31:31 |
| `s66_simple040_So_m3_sm0.2.json` | `s66_slot_closed.py` | processor |  |  | 23 22:31:31 |
| `s66_simple040_T_m3.log` | `s66_slot_closed.py` | processor |  | ~40 | 23 22:33:22 |
| `s66_simple040_T_m3_sm0.2.json` | `s66_slot_closed.py` | processor |  |  | 23 22:33:22 |
| `s66_simple_SS_m3_sm0.2.json` | `s66_slot_closed.py` | processor |  |  | 23 22:20:04 |
| `s66_simple_Si_m3_sm0.2.json` | `s66_slot_closed.py` | processor |  |  | 23 22:20:58 |
| `s66_simple_So_m3.log` | `s66_slot_closed.py` | processor |  | ~27 | 23 22:19:29 |
| `s66_simple_So_m3_sm0.2.json` | `s66_slot_closed.py` | processor |  |  | 23 22:19:29 |
| `s66_simple_So_m5_sm0.05.json` | `s66_slot_closed.py` | processor |  |  | 23 22:25:41 |
| `s66_simple_So_m5_sm005.log` | `s66_slot_closed.py` | processor |  | ~60 | 23 22:25:41 |
| `s66_simple_T_m3_sm0.2.json` | `s66_slot_closed.py` | processor |  |  | 23 22:20:30 |
| `s66_simple_T_m5_sm0.05.json` | `s66_slot_closed.py` | processor |  |  | 23 22:26:43 |
| `s66_v2_free_m3.log` | `s66_slot_closed.py` | processor |  | ~30 | 23 22:09:30 |
| `s66_v2_free_m3_sm0.2.json` | `s66_slot_closed.py` | processor |  |  | 23 22:09:30 |
| `s67_start_u2_085.json` | start cells for a search, taken from an earlier search by hand | processor |  |  | 23 22:01:16 |
| `s68_simple_So.json`, `.log` | `s68_closed_final.py` | processor |  | ~168 | 23 22:21:46 |
| `s68_t2_f05.json`, `.log` | `s68_closed_final.py` | processor |  | ~137 | 23 22:19:10 |
| `s68_v2_free.json`, `.log` | `s68_closed_final.py` | processor |  | ~111 | 23 22:08:31 |
| `s69_simple_T_m3.json`, `.log` | `s69_noise_closed.py` | processor |  | ~168 | 23 22:24:05 |
| `s69_v2_free_m3.json`, `.log` | `s69_noise_closed.py` | processor |  | ~294 | 23 22:14:52 |
| `s70_u36_040.json`, `.log` | `s70_simple.py` | processor |  | ~137 | 23 22:30:49 |
| `s70_u36_085.json`, `.log` | `s70_simple.py` | processor |  | ~140 | 23 22:18:36 |
| `s71_t2_m4.log` | `s71_slot_half.py` | processor |  | ~33 | 23 22:16:37 |
| `s71_t2_m4_sm0.2.json` | `s71_slot_half.py` | processor |  |  | 23 22:16:37 |
| `s72_modes.json` | `s72_modes.py` | processor |  |  | 23 22:18:59 |
| `s73_numbers.json` | `s73_numbers.py` | processor | 6 |  | 23 22:24:24 |
| `s76_loadtest.json`, `.log` | `s76_loadtest.py` | processor | 9 | ~93 | 23 22:32:59 |
| `s7_side.log` | `s7_side.py` | processor |  | ~50 | 23 18:44:38 |
| `s7_side_m2.json` | `s7_side.py` | processor | 32 |  | 23 18:44:38 |
| `s80_chaintest.log` | `s80_chaintest.py` | processor |  | ~250 | 23 22:43:04 |
| `s81_fix_085.json` | `s81_loadsearch.py` | processor |  | ~795 | 23 22:57:17 |
| `s81_free_085.json` | `s81_loadsearch.py` | processor |  | ~891 | 23 22:58:53 |
| `s81_try.json` | `s81_loadsearch.py` | processor |  |  | 23 22:43:40 |
| `s82_Si4_085.json` | `s82_chain.py` | processor |  | ~143 | 23 23:03:40 |
| `s82_T4_085.json` | `s82_chain.py` | processor |  | ~257 | 23 23:05:34 |
| `s83_fix_Si.log` | `s83_loadcheck.py` | processor |  | ~18 | 23 23:00:13 |
| `s83_fix_T.log` | `s83_loadcheck.py` | processor |  | ~19 | 23 22:59:52 |
| `s83_free_Si.log` | `s83_loadcheck.py` | processor |  | ~24 | 23 22:59:31 |
| `s83_free_Si_fine.log` | `s83_loadcheck.py` | processor |  | ~36 | 23 23:00:51 |
| `s83_s81_fix_085_Si_m28-18-8_sm0.2.json` | `s83_loadcheck.py` | processor | 18 |  | 23 23:00:13 |
| `s83_s81_fix_085_T_m24-22-16_sm0.2.json` | `s83_loadcheck.py` | processor | 18 |  | 23 22:59:52 |
| `s83_s81_free_085_Si_m28-18-8_sm0.2.json` | `s83_loadcheck.py` | processor | 18 |  | 23 22:59:31 |
| `s83_s81_free_085_Si_m44-28-12_sm0.05.json` | `s83_loadcheck.py` | processor | 18 |  | 23 23:00:51 |
| `s85_s70_u36_085_T_d0.25.json` | `s85_chainscan.py` | processor | 60 |  | 23 23:06:59 |
| `s85_scan1.log` | `s85_chainscan.py` | processor |  | ~41 | 23 23:05:29 |
| `s85_scan2.log` | `s85_chainscan.py` | processor |  | ~82 | 23 23:06:59 |
| `s86_ring_T.json`, `.log` | `s86_ring.py` | processor | 48 | ~46 | 23 23:08:55 |
| `s86_ring_T_theta0.json`, `.log` | `s86_ring.py` | processor | 54 | ~46 | 23 23:09:51 |
| `s86_ring_T_theta0_tau1.0.json` | `s86_ring.py` | processor | 12 | ~34 | 23 23:20:13 |
| `s86_ring_T_theta0_tau1.2.json` | `s86_ring.py` | processor | 12 | ~34 | 23 23:20:49 |
| `s88_s70_u36_085.json` | `s88_slot_half.py` | processor | 12 |  | 23 23:15:40 |
| `s88_slot_half.log` | `s88_slot_half.py` | processor |  | ~11 | 23 23:15:40 |
| `s89_ring.json` | `s89_ringcheck.py` | processor |  | ~160 | 23 23:24:03 |
| `s8_mom.log` | `s8_mom.py` | processor |  | ~265 | 23 18:49:53 |
| `s8_mom_m3.json` | `s8_mom.py` | processor | 26 |  | 23 18:49:53 |
| `s90_packages_final.log` | `s90_packages.py` | processor |  |  | 23 23:59:47 |
| `s91_modes.json` | `s91_modes.py` | processor | 18 | ~62 | 23 23:25:01 |
| `s92_chain2test.json`, `.log` | `s92_chain2test.py` | processor |  | ~211 | 23 23:30:34 |
| `s93_Sifree_085.json`, `.log` | `s93_twistsearch.py` | processor |  | ~1126 | 23 23:56:09 |
| `s93_T_085.json`, `.log` | `s93_twistsearch.py` | processor |  | ~959 | 23 23:45:43 |
| `s95_check.log` | `s95_check.py` | processor |  |  | 23 20:30:24 |
| `s97_gridstudy.json` | `s97_gridstudy.py` | processor | 20 | ~334 | 23 23:36:32 |
| `s99_loadgrid.json` | `s99_loadgrid.py` | processor | 10 | ~103 | 23 23:39:24 |
| `s9_mom2.log` | `s9_mom2.py` | processor |  | ~283 | 23 18:52:27 |
| `s9_mom2_m2.json` | `s9_mom2.py` | processor | 48 |  | 23 18:52:27 |
| `search3_htest.json` | `search3.py` | processor |  |  | 23 20:34:47 |
| `search3_p1_085.json` | `search3.py` | processor |  | ~1473 | 23 19:41:48 |
| `search3_p1_085_early.json` | `search3.py` | processor |  |  | 23 19:28:04 |
| `search3_p2_085.json` | `search3.py` | processor |  | ~963 | 23 18:58:03 |
| `search3_p2_085_gen25.json` | `search3.py` | processor |  | ~963 | 23 18:58:03 |
| `search3_t0.json` | `search3.py` | processor |  | ~59 | 23 18:23:51 |
| `search3_t2_085_f05.json` | `search3.py` | processor |  | ~349 | 23 22:15:22 |
| `search3_v2_085.json` | `search3.py` | processor |  | ~618 | 23 22:06:24 |
| `search3_x1_085.json` | `search3.py` | processor |  | ~727 | 23 21:11:44 |
| `search3_x2_085.json` | `search3.py` | processor |  | ~1004 | 23 21:12:09 |
| `search3_y2_085.json` | `search3.py` | processor |  | ~539 | 23 21:33:01 |
| `search3_z2_085.json` | `search3.py` | processor |  | ~825 | 23 21:48:02 |
| `search_d2.json` | `search.py` | processor |  |  | 23 17:20:00 |
| `search_d3b.json` | `search.py` | processor |  |  | 23 17:20:14 |
| `search_try.json` | `search.py` | processor |  |  | 23 17:00:14 |
| `stopped_gen10_search3_h1_085.json` | `search3.py` | processor |  | ~310 | 23 20:40:12 |
| `stopped_gen10_search3_h2_085.json` | `search3.py` | processor |  | ~307 | 23 20:40:09 |
| `stopped_gen25_search3_u2_085.json` | `search3.py` | processor |  | ~424 | 23 22:08:47 |
| `stopped_gen25_search3_w2_085.json` | `search3.py` | processor |  | ~438 | 23 21:56:00 |
| `stopped_gen5_search3_g1_085.json` | `search3.py` | processor |  | ~174 | 23 20:50:48 |
| `stopped_gen5_search3_g2_085.json` | `search3.py` | processor |  | ~359 | 23 20:52:16 |
| `t2_modal.json` | `t2_modal.py` | processor | 6 |  | 23 16:52:33 |

### `model/gaincheck`: the check of the gain study with programs of its own

Round 1, after lane D. Results stored between 24 December, 00:12 and 24 December, 03:27.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `breakU_90.log` | `c2_breakU.py` | processor |  | ~88 | 24 01:07:59 |
| `breakU_search_c2_U_x0.90.json` | `c2_breakU.py` | processor |  |  | 24 01:07:59 |
| `breakU_search_c2_W_x1.00.json` | `c2_breakU.py` | processor |  |  | 24 02:42:45 |
| `breakW_100.log` | `c2_breakU.py` | processor |  | ~111 | 24 02:42:45 |
| `c1_break_a.json`, `.log` | `c1_break.py` | processor |  | ~67 | 24 00:49:34 |
| `c1_break_b.json`, `.log` | `c1_break.py` | processor |  | ~77 | 24 00:54:00 |
| `c1_break_c.json` | `c1_break.py` | processor |  | ~251 | 24 01:00:57 |
| `c1_break_d.json`, `.log` | `c1_break.py` | processor |  | ~78 | 24 01:12:17 |
| `c1_grid_a.json`, `.log` | `c1_grid.py` | processor |  | ~55 | 24 00:19:40 |
| `c1_look_a.log` | `c1_look.py` | processor |  | ~13 | 24 00:15:21 |
| `c1_look_p4_5-4-2.json` | `c1_look.py` | processor | 6 |  | 24 00:15:21 |
| `c1_noise_found cell W.json` | `c1_noise.py` | processor |  |  | 24 02:49:59 |
| `c1_noise_found cell W0.8.json` | `c1_noise.py` | processor |  |  | 24 03:19:40 |
| `c1_noise_found cell W0.9.json` | `c1_noise.py` | processor |  |  | 24 03:17:12 |
| `c1_noise_wire, free.json` | `c1_noise.py` | processor |  |  | 24 01:37:19 |
| `c1_slot_b.log` | `c1_slot.py` | processor |  | ~264 | 24 00:39:18 |
| `c1_slot_p4_5-4-3.json` | `c1_slot.py` | processor |  |  | 24 00:34:40 |
| `c1_slot_p4_9-7-4.json` | `c1_slot.py` | processor |  |  | 24 00:39:18 |
| `c2_A_a.log` | `c2_middle.py` | processor |  | ~92 | 24 00:41:27 |
| `c2_A_p4_4-3-4.json` | `c2_middle.py` | processor | 20 |  | 24 00:41:27 |
| `c2_C_p4_6-4-5.json` | `c2_middle.py` | processor | 10 |  | 24 00:42:53 |
| `c2_closed_a.log` | `c2_middle.py` | processor |  | ~22 | 24 00:43:15 |
| `c2_closed_p4_4-3-4.json` | `c2_middle.py` | processor | 10 |  | 24 00:43:15 |
| `c3_C_a.log` | `c2_middle.py` | processor |  | ~86 | 24 00:42:53 |
| `c3_scan.json`, `.log` | `c3_scan.py` | processor | 476 | ~135 | 24 01:32:54 |
| `cells_for_next_round.json` | `next_cells.py` | processor |  |  | 24 03:27:26 |
| `es2d.log` | `es2d.py` | processor |  | ~0 | 24 02:49:49 |
| `fd2d_B_b.log` | `fd2d.py` | processor |  | ~44 | 24 03:00:30 |
| `fd2d_W_a.log` | `fd2d.py` | processor |  | ~33 | 24 02:51:39 |
| `fd2d_W_b.log` | `fd2d.py` | processor |  | ~118 | 24 02:55:31 |
| `fd2d_W_c.log` | `fd2d.py` | processor |  | ~177 | 24 02:58:36 |
| `fd2d_W_d.log` | `fd2d.py` | processor |  | ~262 | 24 03:05:19 |
| `fd2d_slot_B_a.log` | `fd2d_slot.py` | processor |  | ~20 | 24 02:53:12 |
| `fd2d_slot_B_b.log` | `fd2d_slot.py` | processor |  | ~38 | 24 02:59:46 |
| `fd2d_slot_W_a.log` | `fd2d_slot.py` | processor |  | ~17 | 24 02:52:51 |
| `fd2d_slot_W_b.log` | `fd2d_slot.py` | processor |  | ~26 | 24 03:00:57 |
| `fd_B.log` | `fd.py` | processor |  | ~21 | 24 00:51:46 |
| `fd_B2.log` | `fd.py` | processor |  | ~26 | 24 01:06:12 |
| `fd_c2_U.log` | `fd.py` | processor |  | ~36 | 24 01:05:01 |
| `fd_c2_W.log` | `fd.py` | processor |  | ~168 | 24 02:40:36 |
| `grow_c2_U.log` | `c2_grow.py` | processor |  | ~147 | 24 01:10:59 |
| `grow_c2_W.log` | `c2_grow.py` | processor |  | ~135 | 24 02:45:24 |
| `grow_search_c2_U_p4_7-5-3.json` | `c2_grow.py` | processor |  |  | 24 01:10:59 |
| `grow_search_c2_W_p4_6-5-3.json` | `c2_grow.py` | processor |  |  | 24 02:45:24 |
| `loadsearch_LA.json` | `search_load.py` | processor |  |  | 24 01:50:59 |
| `loadsearch_LA_first.json`, `.log` | `search_load.py` | processor |  | ~211 | 24 01:50:59 |
| `loadsearch_LB.json`, `.log` | `search_load.py` | processor |  | ~1170 | 24 02:14:50 |
| `next_cells.log` | `next_cells.py` | processor |  |  | 24 02:41:45 |
| `noise_W.log` | `c1_noise.py` | processor |  | ~143 | 24 02:49:59 |
| `noise_W_80.log` | `c1_noise.py` | processor |  | ~141 | 24 03:19:40 |
| `noise_W_90.log` | `c1_noise.py` | processor |  | ~145 | 24 03:17:12 |
| `noise_cells.log` | `c1_noise.py` | processor |  | ~285 | 24 01:10:58 |
| `noise_cells_closed.log` | `c1_noise.py` | processor |  | ~285 | 24 01:10:58 |
| `noise_rest.log` | `c1_noise.py` | processor |  | ~156 | 24 01:06:01 |
| `noise_rest2.log` | `c1_noise.py` | processor |  | ~154 | 24 01:14:46 |
| `noise_wire.log` | `c1_noise.py` | processor |  | ~184 | 24 01:37:19 |
| `runB.json` | `mkstart4.py` | processor |  |  | 24 02:59:58 |
| `search_c2_B.json`, `.log` | `search.py` | processor |  | ~408 | 24 00:46:43 |
| `search_c2_B_early.json` | `search.py` | processor |  |  | 24 00:43:38 |
| `search_c2_U.json`, `.log` | `search.py` | processor |  | ~584 | 24 00:59:42 |
| `search_c2_U_g58.json` | `search.py` | processor |  |  | 24 00:56:34 |
| `search_c2_W.json`, `.log` | `search.py` | processor |  | ~2761 | 24 02:33:29 |
| `search_c2_W_g24.json` | `search.py` | processor |  |  | 24 02:15:03 |
| `search_c3_05a.json`, `.log` | `search.py` | processor |  | ~240 | 24 01:30:14 |
| `search_c3_1c.json`, `.log` | `search.py` | processor |  | ~353 | 24 01:26:11 |
| `sharp_c2_W_g0.log` | `c2_sharp.py` | processor |  | ~223 | 24 02:50:52 |
| `sharp_c2_W_g1.log` | `c2_sharp.py` | processor |  | ~481 | 24 02:58:53 |
| `sharp_c2_W_g1b.log` | `c2_sharp.py` | processor |  | ~539 | 24 03:08:20 |
| `sharp_c2_W_g2.log` | `c2_sharp.py` | processor |  |  | 24 02:58:53 |
| `sharp_runB_g1.log` | `c2_sharp.py` | processor |  | ~327 | 24 03:21:32 |
| `sharp_runB_g1_0-0.6-2.5-10.json` | `c2_sharp.py` | processor |  |  | 24 03:21:32 |
| `sharp_search_c2_W_g0_0.json` | `c2_sharp.py` | processor |  |  | 24 02:50:52 |
| `sharp_search_c2_W_g1_0.json` | `c2_sharp.py` | processor |  |  | 24 02:58:53 |
| `sharp_search_c2_W_g1_2.5-1.25-0.6.json` | `c2_sharp.py` | processor |  |  | 24 03:08:20 |
| `slotgeo_runB_g1.json`, `.log` | `slot_geo.py` | processor |  | ~282 | 24 03:16:04 |
| `speeds.json`, `.log` | `speeds.py` | processor |  | ~116 | 24 03:22:05 |
| `speeds_geo.json`, `.log` | `speeds_geo.py` | processor |  | ~264 | 24 03:26:54 |
| `start_B1.json` | `mkstart.py` | processor |  |  | 24 00:38:36 |
| `start_B12.json` | `mkstart.py` | processor |  |  | 24 00:38:36 |
| `start_B2.json` | `mkstart.py` | processor |  |  | 24 00:38:36 |
| `start_U_05.json` | `mkstart2.py` | processor |  |  | 24 01:08:24 |
| `start_U_1.json` | `mkstart2.py` | processor |  |  | 24 01:08:24 |
| `start_free.json` | `mkstart3.py` | processor |  |  | 24 01:47:28 |
| `stop_c2_W.log` | `c2_stop.py` | processor |  | ~213 | 24 02:53:31 |
| `stop_search_c2_W_10nm.json` | `c2_stop.py` | processor |  |  | 24 02:53:31 |
| `stopped_loadsearch_LW.json`, `.log` | `search_load.py` | processor |  | ~112 | 24 03:14:00 |
| `t2_b9_a.log` | `t2_b9.py` | processor |  | ~44 | 24 00:12:29 |
| `t2_b9_b.log` | `t2_b9.py` | processor |  | ~137 | 24 00:17:25 |
| `t2_b9_c.log` | `t2_b9.py` | processor |  | ~138 | 24 00:28:12 |
| `t2_b9_d.log` | `t2_b9.py` | processor |  | ~253 | 24 00:32:25 |
| `t2_b9_p4_4-3-4.json` | `t2_b9.py` | processor | 8 |  | 24 00:12:29 |
| `t2_b9_p4_5-4-5.json` | `t2_b9.py` | processor | 8 |  | 24 00:28:12 |
| `t2_b9_p5_6-4-6.json` | `t2_b9.py` | processor | 8 |  | 24 00:32:25 |
| `t2_onset_a.log` | `t2_onset.py` | processor |  | ~55 | 24 00:12:41 |
| `t2_onset_b.log` | `t2_onset.py` | processor |  | ~95 | 24 00:27:29 |
| `t2_onset_c.log` | `t2_onset.py` | processor |  | ~266 | 24 00:31:55 |
| `t2_onset_p4_4-3-4.json` | `t2_onset.py` | processor |  |  | 24 00:27:29 |
| `t2_onset_p4_8-5-8.json` | `t2_onset.py` | processor |  |  | 24 00:31:55 |
| `verify_c2_B_early.log` | `verify.py` | processor |  | ~58 | 24 00:46:21 |
| `verify_c2_U.log` | `verify.py` | processor |  | ~65 | 24 01:03:03 |
| `verify_c3_05a.log` | `verify.py` | processor |  | ~42 | 24 01:35:00 |
| `verify_load_LB.log` | `verify_load.py` | processor |  | ~229 | 24 02:28:47 |
| `verify_loadsearch_LB.json` | `verify.py` | processor |  |  | 24 02:28:47 |
| `verify_search_c2_B_early.json` | `verify.py` | processor |  |  | 24 00:46:21 |
| `verify_search_c2_U.json` | `verify.py` | processor |  |  | 24 01:03:03 |
| `verify_search_c3_05a.json` | `verify.py` | processor |  |  | 24 01:35:00 |
| `w_load.json`, `.log` | `w_load.py` | processor |  | ~215 | 24 03:12:07 |
| `width_c2_U.log` | `c2_width.py` | processor |  | ~331 | 24 01:43:16 |
| `width_c2_W.log` | `c2_width.py` | processor |  | ~345 | 24 02:42:20 |
| `width_c2_W_g24.log` | `c2_width.py` | processor |  | ~347 | 24 02:23:52 |
| `width_search_c2_U.json` | `c2_width.py` | processor |  |  | 24 01:43:16 |
| `width_search_c2_W.json` | `c2_width.py` | processor |  |  | 24 02:42:20 |
| `width_search_c2_W_g24.json` | `c2_width.py` | processor |  |  | 24 02:23:52 |

### `model/physics`: the physics check: kinetic picture, lifetimes, gain mechanisms, contacts, outer components

Round 1, points P1 to P6. Results stored between 23 December, 21:16 and 23 December, 22:30.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `kin_nl2_test.out` | `kin_nl2_test.py` | processor |  |  | 23 22:04:32 |
| `kin_nl_test.out` | `kin_nl.py` | processor |  | ~370 | 23 21:48:37 |
| `p1_2d.json`, `.out` | `p1_2d.py` | processor |  | ~8 | 23 21:24:58 |
| `p1_arm_main.json`, `.out` | `p1_arm.py` | processor |  | ~76 | 23 21:20:41 |
| `p1_arm_scale.json`, `.out` | `p1_arm.py` | processor |  | ~42 | 23 21:20:07 |
| `p1_contact.json`, `.out` | `p1_contact.py` | processor |  | ~51 | 23 21:23:51 |
| `p1_edges.out` | `p1_edges.py` | processor |  |  | 23 21:17:15 |
| `p1_hot.json`, `.out` | `p1_hot.py` | processor |  |  | 23 22:00:25 |
| `p1_strip.out` | `p1_strip.py` | processor |  |  | 23 21:21:39 |
| `p1_strong_fluid.json`, `.out` | `p1_strong.py` | processor |  | ~49 | 23 21:47:09 |
| `p1_strong_kin.json`, `.out` | `p1_strong.py` | processor |  | ~248 | 23 21:57:01 |
| `p1_strong_kin40.out` | `p1_strong.py` | processor |  | ~241 | 23 21:57:01 |
| `p1_strong_lin.json` | `p1_strong.py` | processor |  |  | 23 21:46:13 |
| `p1_strong_sh.json`, `.out` | `p1_strong.py` | processor |  | ~195 | 23 21:52:37 |
| `p1_tests.out` | `p1_tests.py` | processor |  | ~48 | 23 21:16:47 |
| `p1_thermal.json`, `.out` | `p1_thermal.py` | processor |  |  | 23 21:36:52 |
| `p2_poles.out` | `p2_poles.py` | processor |  |  | 23 21:38:05 |
| `p3_contact_dc.json`, `.out` | `p3_contact.py` | processor | 16 | ~170 | 23 22:23:50 |
| `p3_contact_fine.json`, `.out` | `p3_contact.py` | processor | 18 | ~219 | 23 22:29:26 |
| `p3_contact_high.json`, `.out` | `p3_contact.py` | processor | 8 | ~128 | 23 22:30:15 |
| `p3_contact_hydro.json`, `.out` | `p3_contact.py` | processor | 8 | ~39 | 23 22:25:40 |
| `p3_contact_test.out` | `p3_contact.py` | processor |  | ~9 | 23 22:12:20 |
| `p3_contact_wave.json`, `.out` | `p3_contact.py` | processor | 12 | ~122 | 23 22:20:59 |
| `p3_pump2_fluid.json`, `.out` | `p3_pump2.py` | processor |  | ~181 | 23 22:08:13 |
| `p3_pump2_kin.json`, `.out` | `p3_pump2.py` | processor |  | ~619 | 23 22:15:31 |
| `p3_pump3_kin.json` | `p3_pump3.py` | processor | 12 | ~190 | 23 22:28:11 |
| `p3_pump_fluid.json`, `.out` | `p3_pump.py` | processor |  | ~74 | 23 21:54:47 |
| `p3_pump_kin.json`, `.out` | `p3_pump.py` | processor |  | ~335 | 23 22:00:35 |
| `p5_chain.json`, `.out` | `p5_chain.py` | processor | 20 |  | 23 21:31:28 |
| `p5_strip.json`, `.out` | `p5_strip.py` | processor | 18 | ~25 | 23 21:28:41 |
| `p6_load.json`, `.out` | `p6_load.py` | processor |  |  | 23 21:50:14 |
| `p6_numbers.json`, `.out` | `p6_numbers.py` | processor |  |  | 23 21:34:04 |

### `model/recount_first`: blind recount of the first code's rows

Round 1, after lane A. Results stored between 23 December, 20:17 and 23 December, 21:09.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `cell_noise_estimate.log` | command typed by hand | processor |  |  | 23 20:50:29 |
| `check_driver_report.log` | `check_driver_report.py` | processor |  |  | 23 20:56:38 |
| `check_driver_summary.log` | `check_driver_summary.py` | processor |  |  | 23 20:57:04 |
| `check_packages.log` | `check_packages.py` | processor |  |  | 23 20:49:59 |
| `check_rows.json`, `.log` | `check_rows.py` | processor |  |  | 23 20:26:42 |
| `checks_and_more_table.log` | `make_table.py` | processor |  |  | 23 20:29:28 |
| `compare_grids.log` | `compare_grids.py` | processor |  |  | 23 20:55:49 |
| `compare_own.log` | `compare_own.py` | processor |  |  | 23 20:49:46 |
| `compare_with_driver.log` | `compare_with_driver.py` | processor |  |  | 23 20:21:44 |
| `compare_wrong_slots.log` | `compare_wrong_slots.py` | processor |  |  | 23 21:01:48 |
| `definition_differences.log` | command typed by hand | processor |  |  | 23 21:04:52 |
| `explain_differences.log` | `explain_differences.py` | processor |  |  | 23 20:22:45 |
| `final_check.log` | `final_check.py` | processor |  |  | 23 21:08:35 |
| `lane_C_lost_rows.log` | command typed by hand | processor |  |  | 23 20:59:41 |
| `make_table_first_check.log` | `make_table.py` | processor |  |  | 23 20:54:18 |
| `noise_check.log` | `noise_check.py` | processor |  |  | 23 20:28:59 |
| `noise_unique.log` | `noise_unique.py` | processor |  |  | 23 20:36:01 |
| `own_against_fine_MC1.log` | command typed by hand | processor |  |  | 23 20:57:23 |
| `own_against_rows_F.log` | `own_against_rows_F.py` | processor |  |  | 23 21:09:09 |
| `own_noise_test.log` | `own_noise.py` | processor |  | ~55 | 23 20:45:14 |
| `own_profile.log` | command typed by hand | processor |  |  | 23 20:49:26 |
| `own_rest.log` | `own_rest.py` | processor |  |  | 23 20:41:29 |
| `own_rest_noise.json`, `.log` | `own_rest.py` | processor |  |  | 23 20:41:29 |
| `proof_contact_form.log` | `proof_contact_form.py` | processor |  |  | 23 20:27:49 |
| `proof_same_history.log` | `proof_same_history.py` | processor |  |  | 23 20:28:54 |
| `read_own_noise.log` | `read_own_noise.py` | processor |  |  | 23 21:08:34 |
| `recount_first.json` | `recount_main.py` | processor | 7 sets |  | 23 20:20:27 |
| `recount_first_version1.json` | `recount_main_version1.py` | processor | 7 sets |  | 23 20:18:59 |
| `recount_main.log` | `recount_main.py` | processor |  | ~9.4 | 23 20:20:27 |
| `recount_main_version1.log` | `recount_main_version1.py` | processor |  | ~12.4 | 23 20:18:59 |
| `small_checks.log` | `small_checks.py` | processor |  |  | 23 20:31:09 |
| `survey.log` | `survey.py` | processor |  |  | 23 20:17:38 |
| `test_reader.log` | `test_reader.py` | processor |  |  | 23 20:17:13 |

### `model/recount_second`: blind recount of the second code's rows

Round 1, after lane B. Results stored between 23 December, 20:13 and 23 December, 21:07.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `check_design.json`, `.log` | `check_design.py` | processor |  |  | 23 20:33:43 |
| `check_end.json`, `.log` | `check_end.py` | processor |  |  | 23 21:07:02 |
| `check_physics.json` | `check_physics.py` | processor |  |  | 23 20:27:29 |
| `check_physics_v1.log` | `check_physics_v1.py` | processor |  |  | 23 20:24:29 |
| `check_rerun.json`, `.log` | `check_rerun.py` | processor |  |  | 23 20:39:52 |
| `check_rows.json`, `.log` | `check_rows.py` | processor |  |  | 23 20:23:08 |
| `check_scale.json`, `.log` | `check_scale.py` | processor |  |  | 23 20:33:08 |
| `check_scale_v1.log` | `check_scale.py` | processor |  |  | 23 20:32:47 |
| `compare.json`, `.log` | `compare.py` | processor |  |  | 23 20:17:01 |
| `compare_details.log` | `compare_details.py` | processor |  |  | 23 20:18:17 |
| `compare_details_v1.log` | `compare_details.py` | processor |  |  | 23 20:17:53 |
| `finer_MC1_480.json`, `.log` | `finer.py` | processor | 16 | 140 | 23 20:48:58 |
| `finer_MC1_960.json`, `.log` | `finer.py` | processor | 16 | 435 | 23 20:47:07 |
| `grid_noise.json`, `.log` | `grid_noise.py` | processor |  |  | 23 20:43:27 |
| `how_failed_M220.json` | `how_failed.py` | processor | 6 | 55 | 23 20:53:10 |
| `how_failed_M50.json` | `how_failed.py` | processor | 3 | 165 | 23 20:57:38 |
| `how_failed_MC.json` | `how_failed.py` | processor | 12 | 54 | 23 20:54:08 |
| `how_failed_quarter.json` | `how_failed.py` | processor | 5 | 282 | 23 20:52:11 |
| `how_failed_quarter2.json` | `how_failed.py` | processor | 9 | 586 | 23 21:04:38 |
| `look_fail15.log` | `look_fail15.py` | processor |  | ~325 | 23 20:45:22 |
| `look_failed.log` | `look_failed.py` | processor |  |  | 23 20:14:56 |
| `look_failed2.log` | `look_failed2.py` | processor |  |  | 23 20:15:16 |
| `look_memory.log` | `look_memory.py` | processor |  |  | 23 20:34:19 |
| `look_when_failed.log` | `look_when_failed.py` | processor |  |  | 23 20:58:55 |
| `noise.json`, `.log` | `noise.py` | processor |  |  | 23 20:29:57 |
| `own_phasor.json`, `.log` | `own_phasor.py` | processor |  | ~171 | 23 20:54:11 |
| `recount.log` | `recount.py` | processor |  |  | 23 20:16:13 |
| `recount_second.json` | `recount.py` | processor | 10 sets |  | 23 20:16:13 |
| `recount_second_details.json` | `recount.py` | processor | 10 sets |  | 23 20:16:13 |
| `rerun_M0.json` | `rerun.py` | processor | 32 | 272 | 23 20:30:58 |
| `rerun_MC1.json`, `.log` | `rerun.py` | processor | 13 | 236 | 23 20:38:48 |
| `rerun_MC2.json` | `rerun.py` | processor | 13 | 206 | 23 20:34:39 |
| `rerun_quarter.json` | `rerun.py` | processor | 51 | 514 | 23 20:35:00 |
| `room.json` | `room.py` | processor |  |  | 23 20:56:14 |
| `scheme_linear.json`, `.log` | `scheme_linear.py` | processor |  |  | 23 20:38:43 |
| `short_waves_480.json`, `.log` | `short_waves.py` | processor |  | ~78 | 23 20:36:52 |
| `short_waves_480_W68.6.json` | `short_waves.py` | processor |  |  | 23 20:46:34 |
| `short_waves_480_W68.log` | `short_waves.py` | processor |  | ~69 | 23 20:46:34 |
| `source_end.json`, `.log` | `source_end.py` | processor | 8 | 177 | 23 21:06:44 |
| `test_against_part6.log` | `test_against_part6.py` | processor |  |  | 23 20:14:34 |
| `test_reader.log` | `test_reader.py` | processor |  |  | 23 20:13:56 |

## 3. Round 2 (`model2/`), 24 December 2026

The tables of rounds 2 and 3 are read like those above. "No program stored": the notes and programs of the study name no program that wrote the file. The rows of both codes were run on the graphics processor, one job at a time. Which stored results were made again for this package, and with what difference:
`CHANGES_FROM_THE_STUDY.md`, section 2.9. One folder of `model2/` does not belong to round 2: `model2/edge_check/`, section 5.

### `model2/merge`: the orchestrating session's comparison of both codes and both recounts

Round 2, comparison. Results stored between 24 December, 12:10 and 24 December, 12:10.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `merge2.json`, `.txt` | `merge2.py` | processor |  |  | 24 12:10:10 |

### `model2/first`: the first code with graphene's own drift law, contact exchange and smoothed noise (lane A)

Round 2, stage A (the half adders of two arms) and stage B (Parts V and VI again; names that begin with `b_`, and `stageB_first.json`). Results stored between 24 December, 04:07 and 24 December, 09:49. Rows of `rows/`, `b_rows/` and `b_rows_consv/`: the run time is that of the graphics processor for the whole file.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `b_B1.json` | `b_rows.py` | processor | 4 sets |  | 24 09:49:01 |
| `b_B2.json` | `b_pump.py` | graphics processor | 180 |  | 24 05:56:33 |
| `b_B3_cell_W.json` | `b_closed.py` | graphics processor |  |  | 24 05:59:25 |
| `b_B3_cell_W_fine.json` | `b_closed.py` | graphics processor |  |  | 24 07:05:24 |
| `b_B3_law_G_closed.json` | `b_closed.py` | graphics processor |  |  | 24 05:59:55 |
| `b_B3_law_G_closed_fine.json` | `b_closed.py` | graphics processor |  |  | 24 07:06:47 |
| `b_B3_law_G_loaded_with_load.json` | `b_load.py` | graphics processor |  |  | 24 06:19:58 |
| `b_B3_run_B.json` | `b_closed.py` | graphics processor |  |  | 24 05:58:41 |
| `b_again_card.json`, `.log` | `b_again.py` | graphics processor | 8 | ~22 | 24 09:10:12 |
| `b_again_count.json` | `b_again.py` | processor | 9 |  | 24 09:09:50 |
| `b_again_cpu_G.json` | `b_again.py` | processor | 7 | 327 | 24 09:24:38 |
| `b_again_cpu_G2.log` | `b_again.py` | processor |  |  | 24 09:24:38 |
| `b_again_cpu_M.json` | `b_again.py` | processor | 6 | 219 | 24 09:13:21 |
| `b_b2_run.log` | `b_test.py`, `b_pump.py` | graphics processor |  | ~116 | 24 05:56:33 |
| `b_beyond.json` | `b_beyond.py` | graphics processor | 20 |  | 24 07:02:47 |
| `b_charge.json` | `b_load.py` | graphics processor | 6 |  | 24 06:36:51 |
| `b_check2.log` | `b_check2.py` | processor |  |  | 24 05:57:32 |
| `b_check_held.json` | `b_check_held.py` | processor |  |  | 24 09:06:18 |
| `b_checks1.log` | `b_rows.py`, `b_grid2.py` and other checks of stage B | graphics processor |  | ~541 | 24 06:09:39 |
| `b_checks6.log` | `b_profile.py`, `b_closed.py` | graphics processor |  | ~466 | 24 07:06:47 |
| `b_compare.log` | `b_compare.py` | processor |  |  | 24 09:49:03 |
| `b_compare_old.log` | `b_compare_old.py` | processor |  |  | 24 09:49:04 |
| `b_cons.json` | `b_cons.py` | processor | 20 |  | 24 07:29:56 |
| `b_cons_166.log` | `b_cons.py` | processor |  | ~27 | 24 07:24:12 |
| `b_cons_332.log` | `b_cons.py` | processor |  | ~147 | 24 07:26:46 |
| `b_cons_old_166.log` | `b_cons.py` | processor |  | ~25 | 24 07:27:13 |
| `b_cons_old_332.log` | `b_cons.py` | processor |  | ~163 | 24 07:29:56 |
| `b_consv.json` | `b_consv.py` | graphics processor |  | ~235 | 24 07:30:59 |
| `b_consv_b1.json` | `b_consv_b1.py` | graphics processor | 2 sets | ~53 | 24 07:32:32 |
| `b_diff.json`, `.log` | `b_diff.py` | processor |  | ~20 | 24 07:19:53 |
| `b_diff2.log` | `b_diff.py` | processor |  | ~40 | 24 07:19:53 |
| `b_end5.json` | `b_end5.py` | processor | 22 | ~155 | 24 07:15:49 |
| `b_finehalf.json` | `b_finehalf.py` | graphics processor |  |  | 24 06:33:06 |
| `b_free.json` | `b_free.py` | processor | 18 |  | 24 06:26:52 |
| `b_grid2.json` | `b_grid2.py` | graphics processor | 160 |  | 24 06:05:39 |
| `b_held.json` | `b_rows.py` | graphics processor | 40 |  | 24 05:51:54 |
| `b_indep.json`, `.log` | `b_indep.py` | processor | 7 | ~277 | 24 07:03:39 |
| `b_indep2.json` | `b_indep2.py` | processor | 102 |  | 24 07:13:51 |
| `b_indep2_old_way.json` | `b_indep2.py` | processor | 46 |  | 24 06:59:50 |
| `b_indep2_old_way_r0.log` | `b_indep2.py` | processor |  | ~129 | 24 06:58:50 |
| `b_indep2_old_way_r20.log` | `b_indep2.py` | processor |  | ~60 | 24 06:59:50 |
| `b_indep2_r0.log` | `b_indep2.py` | processor |  | ~153 | 24 07:13:51 |
| `b_indep2_r20.log` | `b_indep2.py` | processor |  | ~206 | 24 07:09:31 |
| `b_indep2g_G.json`, `.log` | `b_indep2g.py` | processor | 54 | ~555 | 24 09:16:54 |
| `b_indep2g_M.json`, `.log` | `b_indep2g.py` | processor | 24 | ~106 | 24 09:08:10 |
| `b_indep_fit.json` | `b_indep_fit.py` | processor | 2 |  | 24 07:04:20 |
| `b_known.json` | `b_pump.py` | graphics processor | 9 | ~12 | 24 05:54:06 |
| `b_linload.json` | `b_linload.py` | graphics processor |  |  | 24 06:24:35 |
| `b_load_rates.json` | `b_load.py` | graphics processor | 8 |  | 24 06:35:50 |
| `b_load_test.json` | `b_load.py` | graphics processor |  |  | 24 06:11:25 |
| `b_lost.json`, `.log` | `b_lost.py` | processor | 2 | ~65 | 24 05:59:00 |
| `b_lost3.json`, `.log` | `b_lost3.py` | processor |  | ~43 | 24 06:52:39 |
| `b_lost3b.log` | `b_lost.py` | processor |  | ~327 | 24 06:52:39 |
| `b_make.log` | `b_make.py` | processor |  |  | 24 07:07:49 |
| `b_make2.log` | `b_make2.py` | processor |  |  | 24 09:49:02 |
| `b_odd.json` | `b_odd.py` | graphics processor | 24 |  | 24 06:37:58 |
| `b_onset.json` | `b_onset.py` | graphics processor | 20 |  | 24 05:57:58 |
| `b_onset_b3.log` | `b_onset.py` | graphics processor |  | ~164 | 24 05:59:56 |
| `b_onset_second.json` | `b_onset_second.py` | processor | 39 |  | 24 09:25:43 |
| `b_profile_cpu.log` | `b_profile.py` | processor |  | ~53 | 24 06:53:52 |
| `b_profile_cpu2.log` | `b_profile.py` | processor |  | ~57 | 24 06:54:49 |
| `b_rows/bridge_B1.json` | `b_rows.py` | graphics processor | 10 |  | 24 05:51:23 |
| `b_rows/fine_P6D-G.json` | `b_rows.py` | graphics processor | 146 | 82 | 24 06:19:03 |
| `b_rows/fine_P6D-M.json` | `b_rows.py` | graphics processor | 146 | 35 | 24 06:17:40 |
| `b_rows/fine_P6N-G.json` | `b_rows.py` | graphics processor | 146 | 81 | 24 06:17:03 |
| `b_rows/fine_P6N-M.json` | `b_rows.py` | graphics processor | 146 | 34 | 24 06:15:39 |
| `b_rows/finehalf_P6N-G.json` | `b_rows.py` | graphics processor | 146 | 156 | 24 06:33:06 |
| `b_rows/half_P6N-G.json` | `b_rows.py` | graphics processor | 146 | 46 | 24 06:01:31 |
| `b_rows/test_P6D-G_c0.060.json` | `b_rows.py` | graphics processor | 128 | 20 | 24 05:49:58 |
| `b_rows/test_P6D-M_c0.060.json` | `b_rows.py` | graphics processor | 128 | 10 | 24 05:49:28 |
| `b_rows/test_P6N-G_c0.120.json` | `b_rows.py` | graphics processor | 128 | 23 | 24 05:49:13 |
| `b_rows/test_P6N-M_c0.120.json` | `b_rows.py` | graphics processor | 128 | 10 | 24 05:48:40 |
| `b_rows/tune_P6D-G.json` | `b_rows.py` | graphics processor | 18 | 7.2 | 24 05:49:36 |
| `b_rows/tune_P6D-M.json` | `b_rows.py` | graphics processor | 18 | 3.1 | 24 05:49:17 |
| `b_rows/tune_P6N-G.json` | `b_rows.py` | graphics processor | 18 | 7.1 | 24 05:48:49 |
| `b_rows/tune_P6N-M.json` | `b_rows.py` | graphics processor | 18 | 3.1 | 24 05:48:29 |
| `b_rows_consv/test_P6D-M_c0.060.json` | `b_consv_b1.py` | graphics processor | 128 | 9.6 | 24 07:32:32 |
| `b_rows_consv/test_P6N-M_c0.120.json` | `b_consv_b1.py` | graphics processor | 128 | 9.1 | 24 07:32:07 |
| `b_rows_consv/tune_P6D-M.json` | `b_consv_b1.py` | graphics processor | 18 | 3.1 | 24 07:32:22 |
| `b_rows_consv/tune_P6N-M.json` | `b_consv_b1.py` | graphics processor | 18 | 2.9 | 24 07:31:57 |
| `b_rows_run.log` | `b_rows.py` | graphics processor |  | ~213 | 24 05:51:55 |
| `b_sens.json` | `b_sens.py` | graphics processor | 18 |  | 24 06:09:38 |
| `b_size.json` | `b_size.py` | graphics processor | 32 |  | 24 06:06:09 |
| `b_small.json` | `b_small.py` | graphics processor | 3 |  | 24 06:23:52 |
| `b_spec.json`, `.log` | `b_spec.py` | processor | 4 | ~184 | 24 07:34:33 |
| `b_spec2.log` | `b_spec.py` | processor |  | ~188 | 24 07:26:15 |
| `b_spec3.log` | `b_spec.py` | processor |  | ~456 | 24 07:34:33 |
| `b_test.json` | `b_test.py` | both |  |  | 24 05:55:42 |
| `b_verify.log` | `verify.py` | processor |  |  | 24 09:49:03 |
| `b_visc.json` | `b_visc.py` | graphics processor | 13 |  | 24 06:39:25 |
| `b_weak.json` | `b_weak.py` | graphics processor |  | ~322 | 24 07:17:53 |
| `b_weak_cpu.json` | `b_weak.py` | processor | 2 | ~196 | 24 07:08:22 |
| `b_weak_cpu_664.json` | `b_weak.py` | processor |  | ~118 | 24 07:33:09 |
| `b_where.json` | `b_where.py` | processor | 8 |  | 24 09:37:00 |
| `b_wire2.json`, `.log` | `b_wire2.py` | processor |  | ~140 | 24 09:40:04 |
| `b_wire2b.log` | `b_wire.py` | processor |  | ~146 | 24 09:40:04 |
| `b_wire_rates.json`, `.log` | `b_wire.py` | processor |  | ~515 | 24 09:45:36 |
| `b_wire_slots.json`, `.log` | `b_wire.py` | processor |  | ~292 | 24 09:34:29 |
| `choice_A40-G-40.json` | `rows3.py` | processor |  |  | 24 05:09:06 |
| `choice_A85-G-85.json` | `rows3.py` | processor |  |  | 24 05:09:05 |
| `choice_M220-G-85.json` | `rows3.py` | processor |  |  | 24 04:52:04 |
| `choice_M220-M-85.json` | `rows3.py` | processor |  |  | 24 04:27:40 |
| `choice_MC2-G-40.json` | `rows3.py` | processor |  |  | 24 05:09:06 |
| `choice_MC2-G-85.json` | `rows3.py` | processor |  |  | 24 04:52:03 |
| `choice_MC2-M-85.json` | `rows3.py` | processor |  |  | 24 04:27:40 |
| `design_taken.json` | `take_design3.py` | processor |  |  | 24 04:51:06 |
| `fit_check.log` | `fit_check.py` | processor |  |  | 24 05:13:12 |
| `grid3.json` | `grid3.py` | graphics processor | 7 sets |  | 24 05:38:57 |
| `held_first.json` | `held3.py` | graphics processor | 88 |  | 24 05:37:33 |
| `lin3.json` | `lin3.py` | processor |  | ~79 | 24 04:15:44 |
| `lin_arms.json` | `lin_arms.py` | processor | 5 |  | 24 05:04:44 |
| `modes3.json` | `modes3.py` | processor | 4 | ~64 | 24 05:13:22 |
| `pump3_grid.json` | `pump3_grid.py` | graphics processor | 3 | ~41 | 24 05:40:47 |
| `pump3_test.json` | `pump3.py` | graphics processor | 8 |  | 24 05:36:26 |
| `result_first.json` | `rows3.py` | processor | 8 sets |  | 24 05:41:45 |
| `row_check.json` | `row_check.py` | processor | 4 | 101 | 24 05:33:22 |
| `rows/bridge_M220-M-85.json` | `rows3.py` | graphics processor |  |  | 24 04:39:34 |
| `rows/bridge_MC2-M-85.json` | `rows3.py` | graphics processor |  |  | 24 04:39:57 |
| `rows/fine_A85-G-85.json` | `rows3.py` | graphics processor | 146 | 68 | 24 05:24:32 |
| `rows/kap1_A40-G-40.json` | `rows3.py` | graphics processor | 130 | 15 | 24 05:23:18 |
| `rows/kap1_A85-G-85.json` | `rows3.py` | graphics processor | 130 | 15 | 24 05:23:00 |
| `rows/old_M220-M-85.json` | `rows3.py` | graphics processor | 128 | 8.9 | 24 04:31:54 |
| `rows/old_MC2-M-85.json` | `rows3.py` | graphics processor | 128 | 9.5 | 24 04:32:06 |
| `rows/test_A40-G-40_c0.255.json` | `rows3.py` | graphics processor | 256 | 30 | 24 05:10:16 |
| `rows/test_A85-G-85_c0.185.json` | `rows3.py` | graphics processor | 256 | 30 | 24 05:09:43 |
| `rows/test_M220-G-85_c0.140.json` | `rows3.py` | graphics processor | 256 | 31 | 24 04:30:24 |
| `rows/test_M220-M-85_c0.140.json` | `rows3.py` | graphics processor | 256 | 17 | 24 04:28:28 |
| `rows/test_MC2-G-40_c0.270.json` | `rows3.py` | graphics processor | 256 | 34 | 24 05:10:53 |
| `rows/test_MC2-G-85_c0.190.json` | `rows3.py` | graphics processor | 256 | 35 | 24 04:29:49 |
| `rows/test_MC2-M-85_c0.130.json` | `rows3.py` | graphics processor | 256 | 19 | 24 04:28:50 |
| `rows/test_MC2-M-85_c0.150.json` | `rows3.py` | graphics processor | 256 | 19 | 24 04:29:11 |
| `rows/tune_A40-G-40.json` | `rows3.py` | graphics processor | 90 | 12 | 24 05:08:48 |
| `rows/tune_A85-G-85.json` | `rows3.py` | graphics processor | 90 | 12 | 24 05:08:34 |
| `rows/tune_M220-G-85.json` | `rows3.py` | graphics processor | 90 | 12 | 24 04:27:34 |
| `rows/tune_M220-M-85.json` | `rows3.py` | graphics processor | 36 | 4.4 | 24 04:27:15 |
| `rows/tune_MC2-G-40.json` | `rows3.py` | graphics processor | 90 | 13 | 24 05:09:04 |
| `rows/tune_MC2-G-85.json` | `rows3.py` | graphics processor | 90 | 13 | 24 04:27:09 |
| `rows/tune_MC2-M-85.json` | `rows3.py` | graphics processor | 36 | 4.7 | 24 04:27:21 |
| `rows_bridge.log` | `rows3.py` | graphics processor |  | ~50 | 24 04:39:58 |
| `rows_old.log` | `rows3.py` | graphics processor |  | ~29 | 24 04:32:07 |
| `rows_setsA.log` | `rows3.py` | graphics processor |  | ~168 | 24 05:11:05 |
| `rows_t9_kap1.log` | `rows3.py` | graphics processor |  | ~115 | 24 05:24:34 |
| `rows_test_a.log` | `rows3.py` | graphics processor |  | ~138 | 24 04:30:24 |
| `rows_tune.log` | `rows3.py` | graphics processor |  | ~45 | 24 04:27:35 |
| `stageB_first.json` | `b_make2.py` | processor |  |  | 24 09:49:01 |
| `t1_card_17.json` | `t1_old_model.py` | graphics processor | 2 | ~30 | 24 04:09:24 |
| `t1_cpu_17.json` | `t1_old_model.py` | processor | 2 |  | 24 04:10:31 |
| `t1_cpu_2.json` | `t1_old_model.py` | processor | 2 |  | 24 04:07:18 |
| `t2.json` | `tests3.py` | graphics processor | 9 |  | 24 04:15:24 |
| `t3.json` | `tests3.py` | graphics processor |  |  | 24 04:16:01 |
| `t3_grids.json` | `t3_grids.py` | graphics processor | 12 | ~57 | 24 04:24:55 |
| `t4.json` | `tests3.py` | graphics processor | 24 |  | 24 04:16:17 |
| `t5.json` | `tests3.py` | graphics processor | 21 |  | 24 04:23:09 |
| `t6.json` | `tests3.py` | graphics processor | 32 |  | 24 05:11:05 |
| `t7_card_cpu.json` | `t7_card_cpu.py` | both | 5 |  | 24 04:13:19 |
| `t7_charge.json` | `tests3.py` | graphics processor | 12 |  | 24 04:23:41 |
| `t8.json` | `held3.py` | processor | 29 |  | 24 05:37:33 |
| `t9.json` | `t9_eval.py` | processor |  |  | 24 05:24:33 |
| `threshold3.json` | `threshold3.py` | processor | 8 | ~22 | 24 05:15:05 |
| `verify.log` | `verify.py` | processor |  |  | 24 05:41:59 |

### `model2/second`: the second code with the same model (lane B)

Round 2, stage A and stage B, as lane A. Results stored between 24 December, 04:16 and 24 December, 07:24. The run time of a row file is the sum over its batches. One hold of the graphics processor covers several files (`logs/chain*.log`, `b_logs/job*.log`).

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `b_B1.json` | `b_drive.py` | processor | 4 sets |  | 24 06:30:28 |
| `b_check.json` | `b_check.py` | processor |  |  | 24 07:23:52 |
| `b_diff.json` | `b_diff.py` | processor | 12 |  | 24 07:04:22 |
| `b_held.json` | `b_held.py` | graphics processor |  |  | 24 06:45:23 |
| `b_indep.json` | `b_indep.py` | processor | 56 |  | 24 07:13:39 |
| `b_loaded_test.json` | `b_loaded.py` | processor | 3 |  | 24 06:29:19 |
| `b_logs/b_closing.txt` | `b_closing.py` | processor |  |  | 24 07:24:11 |
| `b_logs/repeat_drive3_check.log` | `drive3.py` | processor |  |  | 24 06:30:48 |
| `b_phasors.json` | `b_result.py` | processor | 1088 |  | 24 07:23:51 |
| `b_rows/choice_P6D-G.json` | `b_drive.py` | processor |  |  | 24 06:26:15 |
| `b_rows/choice_P6D-M.json` | `b_drive.py` | processor |  |  | 24 06:26:15 |
| `b_rows/choice_P6N-G.json` | `b_drive.py` | processor |  |  | 24 06:26:15 |
| `b_rows/choice_P6N-M.json` | `b_drive.py` | processor |  |  | 24 06:26:15 |
| `b_rows/test_P6D-G_01.json` | `b_drive.py` | graphics processor | 128 | 73 | 24 06:30:21 |
| `b_rows/test_P6D-M_01.json` | `b_drive.py` | graphics processor | 128 | 46 | 24 06:29:05 |
| `b_rows/test_P6N-G_01.json` | `b_drive.py` | graphics processor | 128 | 70 | 24 06:28:16 |
| `b_rows/test_P6N-M_01.json` | `b_drive.py` | graphics processor | 128 | 46 | 24 06:27:04 |
| `b_rows/tune_P6D-G_01.json` | `b_drive.py` | graphics processor | 18 | 27 | 24 06:26:15 |
| `b_rows/tune_P6D-M_01.json` | `b_drive.py` | graphics processor | 18 | 16 | 24 06:25:46 |
| `b_rows/tune_P6N-G_01.json` | `b_drive.py` | graphics processor | 18 | 26 | 24 06:25:29 |
| `b_rows/tune_P6N-M_01.json` | `b_drive.py` | graphics processor | 18 | 16 | 24 06:25:01 |
| `b_test.json` | `b_test.py` | both | 6 |  | 24 06:43:30 |
| `chk_linear.json` | `chk_linear.py` | processor | 12 |  | 24 05:35:23 |
| `design_in_my_terms.json` | `scratch/design_terms.py` | processor |  |  | 24 04:49:40 |
| `hashes.json` | hash list of the rows and results, made with the report | processor |  |  | 24 06:08:02 |
| `held_second.json` | `drive3.py` | graphics processor | 24 |  | 24 06:03:46 |
| `logs/chain1.log` | `chain.py` | graphics processor |  | ~870 | 24 04:53:03 |
| `logs/chain9.log` | `chain.py` | graphics processor |  | ~300 | 24 05:52:12 |
| `logs/closing.txt` | `closing.py` | processor |  |  | 24 06:07:28 |
| `logs/ctl.log` | `scratch/ctl.py` | processor |  | ~568 | 24 06:03:31 |
| `logs/tests3_run_held.log` | `tests3.py` | graphics processor |  | ~66 | 24 04:31:34 |
| `logs/tests3_run_t5a.log` | `tests3.py` | graphics processor |  | ~419 | 24 04:39:06 |
| `rate3.json` | `rate3.py` | graphics processor | 39 |  | 24 05:52:16 |
| `result_second.json` | `drive3.py` | processor | 7 sets |  | 24 06:03:43 |
| `rows/bridge_M220-M-85_01.json` | `drive3.py` | graphics processor | 8 | 21 | 24 05:33:35 |
| `rows/bridge_MC2-M-85_01.json` | `drive3.py` | graphics processor | 8 | 24 | 24 05:34:01 |
| `rows/choice_A40-G-40.json` | `drive3.py` | processor |  |  | 24 05:02:29 |
| `rows/choice_A85-G-85.json` | `drive3.py` | processor |  |  | 24 04:59:30 |
| `rows/choice_M220-G-85.json` | `drive3.py` | processor |  |  | 24 05:18:15 |
| `rows/choice_M220-M-85.json` | `drive3.py` | processor |  |  | 24 04:50:43 |
| `rows/choice_MC2-G-40.json` | `drive3.py` | processor |  |  | 24 05:15:06 |
| `rows/choice_MC2-G-85.json` | `drive3.py` | processor |  |  | 24 04:56:21 |
| `rows/choice_MC2-M-85.json` | `drive3.py` | processor |  |  | 24 04:50:43 |
| `rows/fine_A85-G-85_01.json` | `drive3.py` | graphics processor | 146 | 506 | 24 05:33:12 |
| `rows/kappa1_A85-G-85_01.json` | `drive3.py` | graphics processor | 130 | 87 | 24 05:22:33 |
| `rows/r1noise_M220-M-85_01.json` | `drive3.py` | graphics processor | 130 | 50 | 24 05:34:55 |
| `rows/r1noise_MC2-M-85_01.json` | `drive3.py` | graphics processor | 130 | 57 | 24 05:35:55 |
| `rows/test_A40-G-40_01.json` | `drive3.py` | graphics processor | 256 | 174 | 24 05:05:27 |
| `rows/test_A85-G-85_01.json` | `drive3.py` | graphics processor | 256 | 174 | 24 05:02:28 |
| `rows/test_M220-G-85_01.json` | `drive3.py` | graphics processor | 256 | 162 | 24 05:21:02 |
| `rows/test_M220-M-85_01.json` | `drive3.py` | graphics processor | 256 | 134 | 24 04:53:02 |
| `rows/test_MC2-G-40_01.json` | `drive3.py` | graphics processor | 256 | 184 | 24 05:18:14 |
| `rows/test_MC2-G-85_01.json` | `drive3.py` | graphics processor | 256 | 184 | 24 04:59:29 |
| `rows/test_MC2-M-85_01.json` | `drive3.py` | graphics processor | 272 | 159 | 24 05:08:12 |
| `rows/test_MC2-M-85_02.json` | `drive3.py` | graphics processor | 240 | 158 | 24 05:13:53 |
| `rows/tune_A40-G-40_01.json` | `drive3.py` | graphics processor | 90 | 65 | 24 04:56:20 |
| `rows/tune_A85-G-85_01.json` | `drive3.py` | graphics processor | 90 | 65 | 24 04:55:13 |
| `rows/tune_M220-G-85_01.json` | `drive3.py` | graphics processor | 90 | 61 | 24 04:50:42 |
| `rows/tune_M220-M-85_01.json` | `drive3.py` | graphics processor | 36 | 27 | 24 04:49:06 |
| `rows/tune_MC2-G-40_01.json` | `drive3.py` | graphics processor | 90 | 69 | 24 05:15:05 |
| `rows/tune_MC2-G-85_01.json` | `drive3.py` | graphics processor | 90 | 68 | 24 04:48:36 |
| `rows/tune_MC2-M-85_01.json` | `drive3.py` | graphics processor | 36 | 31 | 24 04:49:39 |
| `stageB_second.json` | `b_result.py` | processor |  |  | 24 07:23:51 |
| `t3_drift_240_10.json` | `t3_drift.py` | processor |  |  | 24 04:16:26 |
| `t3_why.json` | `t3_why.py` | processor | 24 |  | 24 05:43:51 |
| `t5_linear.json` | `tests3.py` | processor | 58 |  | 24 04:40:19 |
| `t6_decay.json` | `t6_decay.py` | processor | 20 | ~119 | 24 04:27:39 |
| `t7_long.json` | `t7_gpu.py` | both |  |  | 24 04:47:21 |
| `t7_short.json` | `t7_gpu.py` | both |  |  | 24 04:25:07 |
| `t9_A85-G-85.json` | `cmp_t9.py` | processor |  |  | 24 05:37:49 |
| `tests3_charge.json` | `tests3.py` | graphics processor | 16 |  | 24 04:47:04 |
| `tests3_held.json` | `tests3.py` | graphics processor |  |  | 24 04:31:50 |
| `tests3_t5.json` | `tests3.py` | graphics processor | 15 |  | 24 04:46:44 |
| `tests3b.json` | `tests3b.py` | graphics processor |  |  | 24 05:39:43 |

### `model2/design`: the design program: the final arm, predictions, tolerances (lane C)

Round 2, design. Results stored between 24 December, 04:07 and 24 December, 05:26.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `chk200.json` | `chk200.py` | processor | 24 | ~86 | 24 04:44:57 |
| `chk200_M.json` | `chk200.py` | processor | 4 |  | 24 05:11:56 |
| `chk400.json` | `chk400.py` | processor | 5 | ~176 | 24 05:22:40 |
| `cmp_laws.json` | `cmp_laws.py` | processor | 32 | ~393 | 24 05:18:20 |
| `d4_graded.log` | `d4_graded.py` | processor |  | ~56 | 24 05:08:30 |
| `d4_robust_40.json` | `d4_robust.py` | processor | 24 | ~88 | 24 05:11:44 |
| `d4_robust_85.json` | `d4_robust.py` | processor | 24 | ~99 | 24 05:10:12 |
| `design_choice2.json` | `mk_choice.py` | processor |  |  | 24 04:45:22 |
| `graded_response.json` | `d4_graded.py` | processor |  |  | 24 05:08:30 |
| `graded_response_200.json` | `d4_graded.py` | processor |  |  | 24 05:24:47 |
| `law_reference.json` | `mk_law_ref.py` | processor |  | 9.7 | 24 04:10:41 |
| `n_A85.json`, `.npz` | `rows17.py` | processor |  | 1094 | 24 04:44:54 |
| `n_A85_2.json`, `.npz` | `rows17.py` | processor |  | 347 | 24 05:02:02 |
| `n_A85_200.json` | `rows17.py` | processor |  | 703 | 24 05:24:13 |
| `n_A85_200_in.json` | input of `rows17.py` | processor | 1 |  | 24 05:12:27 |
| `n_A85_2_in.json` | input of `rows17.py` | processor | 2 |  | 24 04:21:56 |
| `n_A85_in.json` | input of `rows17.py` | processor | 2 |  | 24 04:21:56 |
| `n_M220_G.json`, `.npz` | `rows17.py` | processor |  | 630 | 24 04:56:12 |
| `n_M220_G_in.json` | input of `rows17.py` | processor | 1 |  | 24 04:21:56 |
| `n_M220_M.json`, `.npz` | `rows17.py` | processor |  | 456 | 24 05:03:33 |
| `n_M220_M_in.json` | input of `rows17.py` | processor | 1 |  | 24 04:21:56 |
| `n_MC2_G.json`, `.npz` | `rows17.py` | processor |  | 655 | 24 04:55:54 |
| `n_MC2_G2.json`, `.npz` | `rows17.py` | processor |  | 326 | 24 05:07:31 |
| `n_MC2_G2_in.json` | input of `rows17.py` | processor | 2 |  | 24 04:21:56 |
| `n_MC2_G_in.json` | input of `rows17.py` | processor | 2 |  | 24 04:21:56 |
| `n_MC2_M.json`, `.npz` | `rows17.py` | processor |  | 433 | 24 05:10:48 |
| `n_MC2_M_in.json` | input of `rows17.py` | processor | 1 |  | 24 04:21:56 |
| `near2_a40.json` | `near2.py` | processor | 28 | ~52 | 24 04:16:08 |
| `near2_a40_in.json` | `mk_near.py` | processor | 28 |  | 24 04:14:18 |
| `near2_a85.json` | `near2.py` | processor | 28 | ~42 | 24 04:15:12 |
| `near2_a85_in.json` | `mk_near.py` | processor | 28 |  | 24 04:14:18 |
| `near2_b.json` | `near2.py` | processor | 76 | ~93 | 24 04:17:58 |
| `near2_b_in.json` | input of `near2.py` | processor | 76 |  | 24 04:16:22 |
| `near2_c.json` | `near2.py` | processor | 48 | ~59 | 24 04:19:17 |
| `near2_c_in.json` | input of `near2.py` | processor | 48 |  | 24 04:18:16 |
| `near2_fine.json` | `near2.py` | processor | 14 | ~59 | 24 05:26:19 |
| `near2_fine_in.json` | input of `near2.py` | processor | 14 |  | 24 05:25:18 |
| `predict4.log` | `predict4.py` | processor |  |  | 24 05:12:09 |
| `predict_env.json` | settings for `predict4.py` | processor |  |  | 24 04:47:20 |
| `predictions2.json` | `predict4.py` | processor | 8 sets |  | 24 05:12:09 |
| `q_cand.json`, `.npz` | `rows17.py` | processor |  | 328 | 24 04:26:30 |
| `q_cand_in.json` | input of `rows17.py` | processor | 6 |  | 24 04:20:58 |
| `q_known_G.json`, `.npz` | `rows17.py` | processor |  | 250 | 24 04:18:41 |
| `q_known_G_in.json` | input of `rows17.py` | processor | 3 |  | 24 04:13:55 |
| `q_known_M.json` | `rows17.py` | processor |  | 104 | 24 04:20:28 |
| `q_known_M_in.json` | input of `rows17.py` | processor | 2 |  | 24 04:13:55 |
| `t2_drift.json` | `t2_drift.py` | processor | 14 | ~151 | 24 04:27:44 |
| `t3_noise_100.json` | `t3_noise.py` | processor |  | 640 | 24 04:43:19 |
| `t3_noise_60.json` | `t3_noise.py` | processor |  | 287 | 24 04:32:34 |
| `t4_G_sharp.json` | `t4_run.py` | processor | 10 | ~81 | 24 04:10:20 |
| `t4_G_soft.json` | `t4_run.py` | processor | 15 | ~143 | 24 04:08:18 |
| `t4_M_sharp.json` | `t4_run.py` | processor | 10 | ~63 | 24 04:09:07 |
| `t4_M_soft.json` | `t4_run.py` | processor | 15 | ~111 | 24 04:07:34 |
| `t5_linear.json` | `t5_linear.py` | processor | 24 |  | 24 05:18:49 |

### `model2/gain`: the gain study: pumped cells under graphene's own law, rows of arms with electrical stages (lane D)

Round 2, two sittings. Results stored between 24 December, 04:01 and 24 December, 12:14. Where a run stands in the study's list of runs (`logs/runs.txt`: program with all its settings, start, end), its log carries the time from there. The searches print their settings into their result file.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `answers.json` | `make_answers2.py` | processor |  |  | 24 12:14:37 |
| `answers_first_sitting.json` | the answers of the first sitting (no program stored) | processor |  |  | 24 07:00:33 |
| `cells_final.json` | cells for the next runs, from earlier results (no program stored) | processor |  |  | 24 05:24:28 |
| `cells_known.json` | cells for the next runs, from earlier results (no program stored) | processor |  |  | 24 05:43:11 |
| `cells_law_G.json` | `write_cells.py` | processor |  |  | 24 05:26:50 |
| `cells_part5.json` | cells for the next runs, from earlier results (no program stored) | processor |  |  | 24 06:43:43 |
| `cells_survey_start.json` | `scratch/mk_start.py` | processor |  |  | 24 11:55:15 |
| `cells_wired_start.json` | `make_wired_start.py` | processor |  |  | 24 07:32:02 |
| `cells_wired_start2.json` | `scratch/mkstart.py` | processor |  |  | 24 10:14:13 |
| `check_best_A85.json` | `check_best.py` | processor |  |  | 24 10:01:41 |
| `check_best_E85.json` | `check_best.py` | processor |  |  | 24 10:43:42 |
| `check_best_S85.json` | `check_best.py` | processor |  |  | 24 12:11:22 |
| `check_best_loaded_tolerance_L85.json` | `check_best.py` | processor |  |  | 24 11:37:27 |
| `check_best_power_first.json` | `check_best.py` | processor | 2 |  | 24 10:24:53 |
| `check_best_power_loaded.json` | `check_best.py` | processor | 1 |  | 24 10:25:21 |
| `check_best_tau_E85.json` | `check_best.py` | processor |  |  | 24 10:38:07 |
| `check_best_tolerance_E85.json` | `check_best.py` | processor |  |  | 24 10:46:00 |
| `check_loaded_L85.json` | `check_loaded.py` | processor | 2 |  | 24 11:35:11 |
| `check_loaded_L85f.json` | `check_loaded.py` | processor | 2 |  | 24 11:45:02 |
| `check_packages.json` | `check_packages.py` | processor |  |  | 24 12:13:56 |
| `check_wired_W85.json` | `check_wired.py` | processor | 2 |  | 24 12:08:42 |
| `closed_entry.json` | cells for the next runs, from earlier results (no program stored) | processor |  |  | 24 05:26:48 |
| `dt_test.json` | `dt_test.py` | processor | 2 | ~40 | 24 09:19:00 |
| `e1_big2_loaded.json` | `e1_big2.py` | processor |  |  | 24 06:57:03 |
| `e1_big_loaded.json` | `e1_big.py` | processor |  |  | 24 05:52:38 |
| `e1_check_L85c.json` | `e1_check.py` | processor |  |  | 24 05:08:09 |
| `e1_rates_B.json` | `e1_rates.py` | processor | 2 |  | 24 05:38:48 |
| `e1_rates_H85.json` | `e1_rates.py` | processor | 6 |  | 24 06:47:10 |
| `e1_rates_R85best.json` | `e1_rates.py` | processor | 4 |  | 24 06:32:08 |
| `e1_rates_R85long.json` | `e1_rates.py` | processor | 4 |  | 24 07:02:20 |
| `e1_rates_W.json` | `e1_rates.py` | processor | 2 |  | 24 05:42:28 |
| `e1_rates_W2.json` | `e1_rates.py` | processor | 2 |  | 24 05:57:45 |
| `e1_rates_closedG.json` | `e1_rates.py` | processor | 2 |  | 24 05:26:35 |
| `e1_slots_L40.json` | `e1_slots.py` | processor |  |  | 24 06:39:43 |
| `e1_slots_L60.json` | `e1_slots.py` | processor |  |  | 24 06:38:50 |
| `e1_slots_L85R150.json` | `e1_slots.py` | processor |  |  | 24 06:47:54 |
| `e1_slots_S85.json` | `e1_slots.py` | processor |  |  | 24 05:23:52 |
| `e1_slots_S85_tau.json` | `e1_slots.py` | processor |  |  | 24 07:04:00 |
| `e1_slots_known.json` | `e1_slots.py` | processor |  |  | 24 05:54:48 |
| `e1_slots_loaded_Rc150.json` | `e1_slots.py` | processor |  |  | 24 05:51:15 |
| `e1_slots_loaded_lawM.json` | `e1_slots.py` | processor |  |  | 24 05:50:28 |
| `e1_slots_loaded_long.json` | `e1_slots.py` | processor |  |  | 24 06:55:58 |
| `e1_slots_loaded_tau.json` | `e1_slots.py` | processor |  |  | 24 05:49:50 |
| `e1a_fine_R0_m3.json` | `e1a_fine.py` | processor |  |  | 24 04:17:10 |
| `e1a_grid_R30.json` | `e1a_grid.py` | processor | 2 |  | 24 06:16:38 |
| `e1a_grid_R40.json` | `e1a_grid.py` | processor | 2 |  | 24 06:21:07 |
| `e1a_grid_R50.json` | `e1a_grid.py` | processor | 2 |  | 24 06:25:33 |
| `e1a_grid_R57.2.json` | `e1a_grid.py` | processor | 4 |  | 24 04:33:46 |
| `e1a_part5_G.json` | `e1a_part5.py` | processor |  |  | 24 04:19:22 |
| `e1a_peak_G85.json` | `e1a_peak.py` | processor |  |  | 24 06:29:38 |
| `e1a_peak_G85_555.json` | `e1a_peak.py` | processor |  |  | 24 06:32:11 |
| `e1a_peak_G85_555_check.json` | `e1a_peak.py` | processor |  |  | 24 06:37:50 |
| `e1a_side_H57G_SiSo.json` | `e1a_side.py` | processor |  |  | 24 06:43:18 |
| `e1a_side_P5_222.json` | `e1a_side.py` | processor |  |  | 24 06:53:01 |
| `e1a_side_P5_222_R20.json` | `e1a_side.py` | processor |  |  | 24 06:53:19 |
| `e1a_side_P5_555.json` | `e1a_side.py` | processor |  |  | 24 06:55:51 |
| `e1a_side_scan_H57G.json` | `e1a_side.py` | processor |  |  | 24 11:35:50 |
| `e1a_side_scan_P5_222.json` | `e1a_side.py` | processor |  |  | 24 11:32:19 |
| `e1a_side_scan_P5_555.json` | `e1a_side.py` | processor |  |  | 24 11:33:09 |
| `e1b_runB.json` | `e1b_runB.py` | processor |  |  | 24 04:13:47 |
| `e1c_C57G.json` | `e1c_search4.py` | processor |  |  | 24 06:50:30 |
| `e1c_G85a.json` | `e1c_search.py` or `e1c_search2.py` | processor |  |  | 24 04:30:41 |
| `e1c_H57G.json` | `e1c_search4.py` | processor |  |  | 24 06:40:22 |
| `e1c_H85.json` | `e1c_search.py` or `e1c_search2.py` | processor |  |  | 24 06:15:37 |
| `e1c_L40.json` | `e1c_search.py` or `e1c_search2.py` | processor |  |  | 24 05:54:58 |
| `e1c_L60.json` | `e1c_search.py` or `e1c_search2.py` | processor |  |  | 24 05:48:47 |
| `e1c_L85R150.json` | `e1c_search3.py` | processor |  |  | 24 06:22:51 |
| `e1c_L85a.json` | `e1c_search.py` or `e1c_search2.py` | processor |  |  | 24 04:41:58 |
| `e1c_L85b.json` | `e1c_search.py` or `e1c_search2.py` | processor |  |  | 24 04:50:06 |
| `e1c_L85c.json` | `e1c_search.py` or `e1c_search2.py` | processor |  |  | 24 05:00:47 |
| `e1c_R40.json` | `e1c_search.py` or `e1c_search2.py` | processor |  |  | 24 06:09:29 |
| `e1c_R60.json` | `e1c_search.py` or `e1c_search2.py` | processor |  |  | 24 06:05:17 |
| `e1c_R85b.json` | `e1c_search.py` or `e1c_search2.py` | processor |  |  | 24 06:01:05 |
| `e1c_S85.json` | `e1c_search.py` or `e1c_search2.py` | processor |  |  | 24 05:20:43 |
| `e1c_cma_A85.json` | `e1c_cma.py` | processor |  | 739 | 24 09:52:26 |
| `e1c_cma_B85.json` | `e1c_cma.py` | processor |  | 981 | 24 10:08:52 |
| `e1c_cma_E85.json` | `e1c_cma.py` | processor |  | 983 | 24 10:36:54 |
| `e1c_cma_S85.json` | `e1c_cma.py` | processor |  | 492 | 24 12:03:30 |
| `e1c_cma_S85b.json` | `e1c_cma.py` | processor |  | 610 | 24 12:13:43 |
| `e1c_cma_W85.json` | `e1c_cma.py` | processor |  | 430 | 24 11:52:16 |
| `e1c_cma_W85b.json` | `e1c_cma.py` | processor |  | 547 | 24 12:01:27 |
| `e1c_cmaload_L85.json` | `e1c_cma_load.py` | processor |  | 631 | 24 11:18:50 |
| `e1c_cmaload_L85b.json` | `e1c_cma_load.py` | processor |  | 616 | 24 11:29:12 |
| `e1c_slope_A85.json` | `e1c_slope.py` | processor |  | 262 | 24 09:35:55 |
| `e1c_slope_C85.json` | `e1c_slope.py` | processor |  | 436 | 24 10:16:17 |
| `e1c_slope_D85.json` | `e1c_slope.py` | processor |  | 243 | 24 10:20:25 |
| `e1c_slope_F85.json` | `e1c_slope.py` | processor |  | 150 | 24 11:40:02 |
| `e1c_slope_R40n.json` | `e1c_slope.py` | processor |  | 126 | 24 11:31:23 |
| `e1c_slope_R60n.json` | `e1c_slope.py` | processor |  | 188 | 24 11:30:09 |
| `e1c_slope_S85.json` | `e1c_slope.py` | processor |  | 153 | 24 11:54:53 |
| `e1c_slope_V85.json` | `e1c_slope.py` | processor |  | 301 | 24 10:51:06 |
| `e1c_slope_W85.json` | `e1c_slope.py` | processor |  | 510 | 24 10:13:48 |
| `e1c_slope_W85c.json` | `e1c_slope.py` | processor |  | 464 | 24 10:58:55 |
| `e1c_slope_W85d.json` | `e1c_slope.py` | processor |  | 58 | 24 12:02:28 |
| `e1c_slopeload_L85.json` | `e1c_slope_load.py` | processor |  | 491 | 24 11:08:14 |
| `e1c_slopeload_L85f.json` | `e1c_slope_load.py` | processor |  | 370 | 24 11:39:23 |
| `e1c_survey_S1.json` | `e1c_survey2.py` | processor |  | 380 | 24 11:45:47 |
| `e1c_survey_S2.json` | `e1c_survey2.py` | processor |  | 278 | 24 11:52:17 |
| `e1c_wired_G85.json` | `e1c_wired.py` | processor |  |  | 24 07:35:05 |
| `e1c_wired_loaded.json` | `e1c_wired.py` | processor |  |  | 24 07:30:20 |
| `e2_chain_A85_40_bigs.json` | `e2_chain_mc.py` | processor |  |  | 24 09:11:47 |
| `e2_chain_A85_40_c0.255_r1.json` | `e2_chain_mc.py` | processor |  |  | 24 06:08:02 |
| `e2_chain_A85_40_long.json` | `e2_chain_mc.py` | processor |  |  | 24 06:08:40 |
| `e2_chain_A85_85_bigs.json` | `e2_chain_mc.py` | processor |  |  | 24 05:13:21 |
| `e2_chain_A85_85_c0.185_r1.json` | `e2_chain_mc.py` | processor |  |  | 24 04:58:51 |
| `e2_chain_A85_85_centre.json` | `e2_chain_mc.py` | processor |  |  | 24 05:13:57 |
| `e2_chain_A85_85_long.json` | `e2_chain_mc.py` | processor |  |  | 24 05:40:17 |
| `e2_chain_A85_85_long_centre.json` | `e2_chain_mc.py` | processor |  |  | 24 05:40:56 |
| `e2_chain_MC2_85_bigs.json` | `e2_chain_mc.py` | processor |  |  | 24 05:13:38 |
| `e2_chain_MC2_85_c0.19_r1.json` | `e2_chain_mc.py` | processor |  |  | 24 04:47:31 |
| `e2_chain_MC2_85_centre.json` | `e2_chain_mc.py` | processor |  |  | 24 05:14:16 |
| `e2_chain_MC2_85_long.json` | `e2_chain_mc.py` | processor |  |  | 24 05:40:36 |
| `e2_chain_distance.json` | `e2_chain_distance.py` | processor | 13 |  | 24 07:29:13 |
| `e2_chain_distance2.json` | `e2_chain_distance2.py` | processor | 17 |  | 24 11:27:08 |
| `e2_graded_A85_40_u63.json` | `e2_graded.py` | processor | 6 |  | 24 06:02:06 |
| `e2_graded_A85_85_u63.json` | `e2_graded.py` | processor | 9 |  | 24 05:31:42 |
| `e2_graded_MC2_85_u63.json` | `e2_graded.py` | processor | 15 |  | 24 04:24:08 |
| `e2_graded_reads_A85_40.json` | `e2_graded_reads.py` | processor | 8 |  | 24 06:52:09 |
| `e2_graded_reads_A85_85.json` | `e2_graded_reads.py` | processor | 8 |  | 24 06:49:58 |
| `e2_graded_vs_design.json` | `e2_graded.py` | processor |  |  | 24 06:09:32 |
| `e2_map_A85_40.json` | `e2_map.py` | processor | 1 |  | 24 06:07:40 |
| `e2_map_A85_85.json` | `e2_map.py` | processor | 1 |  | 24 04:58:01 |
| `e2_map_MC2_85.json` | `e2_map.py` | processor | 1 |  | 24 04:42:28 |
| `e2_reads_A85_40.json` | `e2_reads.py` | processor |  |  | 24 06:54:44 |
| `e2_reads_A85_85.json` | `e2_reads.py` | processor |  |  | 24 06:11:49 |
| `e2_row_A85_40_key.json` | `e2_row.py` | processor |  |  | 24 07:28:46 |
| `e2_row_A85_key.json` | `e2_row.py` | processor |  |  | 24 05:43:26 |
| `e2_row_A85_more.json` | `e2_row.py` | processor |  |  | 24 07:32:34 |
| `e2_row_A85_more2.json` | `e2_row.py` | processor |  |  | 24 10:00:16 |
| `e2_row_A85_third.json` | `e2_row.py` | processor |  |  | 24 11:26:57 |
| `e2_volts2_A85_40.json` | `e2_volts2.py` | processor |  |  | 24 06:08:35 |
| `e2_volts2_A85_85.json` | `e2_volts2.py` | processor |  |  | 24 05:32:54 |
| `e2_volts2_MC2_85.json` | `e2_volts2.py` | processor |  |  | 24 05:32:57 |
| `e2_volts_A85_85.json` | `e2_volts.py` | processor |  |  | 24 05:31:56 |
| `e2_volts_MC2_85.json` | `e2_volts.py` | processor |  |  | 24 05:31:58 |
| `estimate_gain.json` | `estimate_gain.py` | processor | 18 |  | 24 10:05:54 |
| `gain2.json` | `make_gain2b.py` | processor |  |  | 24 12:14:47 |
| `gfast_test.json` | `gfast.py` | processor |  |  | 24 09:37:02 |
| `gwired2_loaded.json` | `gwired2.py` | processor |  |  | 24 10:34:39 |
| `gwired2_test.json` | `gwired2.py` | processor |  |  | 24 10:36:57 |
| `law_compare_E85.json` | `law_compare.py` | processor |  |  | 24 11:00:00 |
| `logs/chain_A85_40_bigs.log` | `e2_chain_mc.py` | processor |  |  | 24 09:11:47 |
| `logs/check_A85.log` | `check_best.py` | processor |  | 294 | 24 10:01:41 |
| `logs/cma_A.log` | `e1c_cma.py` | processor |  | 175 | 24 09:39:42 |
| `logs/gw_test2.log` | `gwired2.py` | processor |  | 1009 | 24 10:30:35 |
| `logs/gw_test3.log` | `gw_test3.py` | processor |  | 56 | 24 10:31:34 |
| `logs/gw_test4.log` | `gw_test4.py` | processor |  | 138 | 24 10:36:57 |
| `logs/r0_bridge.log` | `t0_bridge.py` | processor |  | 30 | 24 09:08:38 |
| `logs/r1_half.log` | `t1_half_bridge.py` | processor |  | 15 | 24 09:08:53 |
| `logs/r3_round1.log` | `t3_round1.py` | processor |  | 396 | 24 09:18:16 |
| `logs/r5_load.log` | `t5_load_bridge.py` | processor |  | 167 | 24 09:11:40 |
| `logs/runs.txt` | `runq.py`, `runq2.py` | processor |  |  | 24 12:13:43 |
| `logs/slope_40.log` | `e1c_slope.py` | processor |  | 131 | 24 11:31:23 |
| `logs/slope_60.log` | `e1c_slope.py` | processor |  | 192 | 24 11:30:09 |
| `logs/slope_A.log` | `e1c_slope.py` | processor |  | 267 | 24 09:35:55 |
| `logs/slope_C.log` | `e1c_slope.py` | processor |  | 444 | 24 10:16:17 |
| `logs/slope_D.log` | `e1c_slope.py` | processor |  | 249 | 24 10:20:25 |
| `logs/slope_F.log` | `e1c_slope.py` | processor |  | 155 | 24 11:40:02 |
| `logs/slope_S.log` | `e1c_slope.py` | processor |  | 157 | 24 11:54:53 |
| `logs/slope_V.log` | `e1c_slope.py` | processor |  | 306 | 24 10:51:06 |
| `logs/slope_W3.log` | `e1c_slope.py` | processor |  | 61 | 24 12:02:28 |
| `logs/survey_1.log` | `e1c_survey.py` | processor |  | 5 | 24 09:37:07 |
| `start_load.json` | cells for the next runs, from earlier results (no program stored) | processor |  |  | 24 04:25:12 |
| `start_load2.json` | cells for the next runs, from earlier results (no program stored) | processor |  |  | 24 04:42:01 |
| `t0_bridge.json` | `t0_bridge.py` | processor |  |  | 24 04:01:43 |
| `t1_half_bridge.json` | `t1_half_bridge.py` | processor |  |  | 24 04:04:59 |
| `t2_linear.json` | `t2_linear.py` | processor |  |  | 24 04:05:03 |
| `t3_round1.json` | `t3_round1.py` | processor |  |  | 24 04:13:00 |
| `t4_second.json` | `t4_second.py` | processor | 4 |  | 24 05:28:56 |
| `t5_noise_u48.json` | `t5_noise.py` | processor | 7 |  | 24 05:36:19 |
| `three_runs.json` | numbers of the most important runs, from their result files (program not in the package) | processor |  |  | 24 11:14:18 |

### `model2/gaincheck`: the check of the gain study with programs of its own

Round 2, after lane D. Results stored between 24 December, 12:23 and 24 December, 20:18.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `c1_best_p5_6-8-1.json` | `c1_cells.py` | processor | 7 | 95 | 24 12:30:56 |
| `c1_best_p5_9-12-2.json` | `c1_cells.py` | processor | 7 | 236 | 24 17:53:41 |
| `c1_p5r0_p5_4-3-4.json` | `c1_cells.py` | processor | 5 | 194 | 24 12:37:19 |
| `c1_p5r20_p5_4-3-4.json` | `c1_cells.py` | processor | 4 | 385 | 24 12:43:45 |
| `c1_p5r57_p5_4-3-4.json` | `c1_cells.py` | processor | 7 | 253 | 24 12:47:58 |
| `c1_p5side_p5_4-3-4.json` | `c1_cells.py` | processor | 4 | 47 | 24 12:48:45 |
| `c1_runs_p5_7-6-3.json` | `c1_cells.py` | processor | 7 | 188 | 24 12:34:05 |
| `c1s_e_closed_5-7-6-3.json` | `c1_slots.py` | processor |  |  | 24 20:06:24 |
| `c1s_e_loaded_5-7-6-3.json` | `c1_slots.py` | processor |  |  | 24 20:12:18 |
| `c2_e_main_5-4-4-2.json` | `c2_load.py` | processor |  | 314 | 24 12:38:06 |
| `c2_e_main_5-6-6-3.json` | `c2_load.py` | processor |  | 274 | 24 12:51:31 |
| `c2_e_main_5-9-9-5.json` | `c2_load.py` | processor |  | 514 | 24 17:58:19 |
| `c2_f_lawM_150.json`, `logs/c2_f_lawM_150.log` | `c2_load.py` | processor |  | 20 | 24 12:36:57 |
| `c2_f_main_100.json`, `logs/c2_f_main_100.log` | `c2_load.py` | processor |  | 24 | 24 12:32:45 |
| `c2_f_main_200.json`, `logs/c2_f_main_200.log` | `c2_load.py` | processor |  | 66 | 24 12:36:10 |
| `c2_f_noload_100.json` | `c2_load.py` | processor |  | 7.5 | 24 12:37:05 |
| `c3_graded_N48.json` | `arm2.py` | processor | 2 |  | 24 12:49:27 |
| `cells_checker.json` | the three closed cells for the two codes, from the result files (no program stored) | processor |  |  | 24 20:16:27 |
| `logs/c1_best_a.log` | `c1_cells.py` | processor |  | ~95 | 24 12:30:56 |
| `logs/c1_p5r0_a.log` | `c1_cells.py` | processor |  | ~194 | 24 12:37:19 |
| `logs/c1_p5r20_a.log` | `c1_cells.py` | processor |  | ~385 | 24 12:43:45 |
| `logs/c1_p5r57_a.log` | `c1_cells.py` | processor |  | ~253 | 24 12:47:58 |
| `logs/c1_p5side_a.log` | `c1_cells.py` | processor |  | ~47 | 24 12:48:45 |
| `logs/c1_runs_a.log` | `c1_cells.py` | processor |  | ~188 | 24 12:34:05 |
| `logs/c2_e_main_a.log` | `c2_load.py` | processor |  | ~314 | 24 12:38:06 |
| `logs/c2_e_main_b.log` | `c2_load.py` | processor |  | ~274 | 24 12:51:31 |
| `logs/c3_graded_48.log` | `arm2.py` | processor |  | ~4 | 24 12:49:27 |
| `logs/c3_rest_48.log` | `arm2.py` | processor |  | ~115 | 24 12:51:28 |
| `logs/fd2_test_100.log` | `fd2.py` | processor |  | ~9 | 24 12:29:27 |
| `logs/fd2_test_240.log` | `fd2.py` | processor |  | ~42 | 24 12:33:53 |
| `logs/fd2_test_240f.log` | `fd2.py` | processor |  |  | 24 12:37:52 |
| `logs/lin2.log` | `lin2.py` | processor |  |  | 24 12:46:18 |
| `logs/s2_c1_best_b.log` | `c1_cells.py` | processor |  | ~236 | 24 17:53:41 |
| `logs/s2_c1_p5r57_b.log` | `c1_cells.py` | processor |  |  | 24 17:55:07 |
| `logs/s2_c1_slots_closed.log` | `c1_slots.py` | processor |  | ~67 | 24 20:06:24 |
| `logs/s2_c1_slots_loaded.log` | `c1_slots.py` | processor |  | ~353 | 24 20:12:18 |
| `logs/s2_c2_e_main_c.log` | `c2_load.py` | processor |  | ~514 | 24 17:58:19 |
| `logs/s2_chain_a.log` | `s2_chain.py` | processor |  |  | 24 18:02:11 |
| `logs/s2_end_checks.log` | `s2_end_checks.py` | processor |  |  | 24 20:18:19 |
| `logs/s2_fd3_edge.log` | `s2_fd3.py` | processor |  | ~78 | 24 18:44:25 |
| `logs/s2_fd3_len.log` | `s2_fd3.py` | processor |  | ~126 | 24 18:43:07 |
| `s2_fd3_main.json`, `logs/s2_fd3_main.log` | `s2_fd3.py` | processor | 16 | ~78 | 24 18:03:36 |
| `logs/s2_fd3_main_b.log` | `s2_fd3.py` | processor |  | ~83 | 24 18:05:27 |
| `logs/s2_fd3_tau.log` | `s2_fd3.py` | processor |  | ~125 | 24 18:41:00 |
| `logs/s2_fdw_noise.log` | `s2_fdw.py` | processor |  | ~141 | 24 19:34:02 |
| `logs/s2_fdw_size.log` | `s2_fdw.py` | processor |  |  | 24 19:59:10 |
| `logs/s2_fdw_test.log` | `s2_fdw.py` | processor |  | ~44 | 24 19:29:36 |
| `s2_grow_D5.json`, `logs/s2_grow_D5.log` | `s2_grow.py` | processor |  | ~38 | 24 20:12:50 |
| `s2_grow_F84.json`, `logs/s2_grow_F84.log` | `s2_grow.py` | processor |  | ~48 | 24 18:19:52 |
| `logs/s2_half_test.log` | `s2_half.py` | processor |  | ~13.6 | 24 17:57:57 |
| `logs/s2_half_test2.log` | `s2_half_test2.py` | processor |  | ~36.6 | 24 17:59:16 |
| `logs/s2_halfload_test.log` | `s2_halfload.py` | processor |  | ~104 | 24 19:03:29 |
| `logs/s2_load_noise_failed.log` | `s2_load_noise.py` | processor |  |  | 24 18:44:50 |
| `logs/s2_load_noise_failed2.log` | `s2_load_noise.py` | processor |  |  | 24 18:54:43 |
| `logs/s2_load_noise_failed3.log` | `s2_load_noise.py` | processor |  |  | 24 19:22:23 |
| `logs/s2_mid_555.log` | `s2_mid.py` | processor |  | ~26 | 24 20:01:46 |
| `logs/s2_mid_a.log` | `s2_mid.py` | processor |  | ~29 | 24 18:38:55 |
| `logs/s2_more2_dt.log` | `s2_more2.py` | processor |  | ~83 | 24 19:28:26 |
| `logs/s2_more2_other.log` | `s2_more2.py` | processor |  | ~138 | 24 19:18:49 |
| `logs/s2_more2_read.log` | `s2_more2.py` | processor |  | ~69 | 24 19:24:36 |
| `logs/s2_more2_size.log` | `s2_more2.py` | processor |  | ~62 | 24 19:23:26 |
| `logs/s2_more2_steady.log` | `s2_more2.py` | processor |  | ~147 | 24 19:27:03 |
| `logs/s2_pre.log` | `s2_pre.py` | processor |  | ~52 | 24 19:34:55 |
| `s2_row_fine1.json`, `logs/s2_row_fine1.log` | `s2_row.py` | processor |  | 925 | 24 19:27:41 |
| `s2_row_key1.json`, `logs/s2_row_key1.log` | `s2_row.py` | processor |  | 1628 | 24 18:36:43 |
| `s2_row_key2.json`, `logs/s2_row_key2.log` | `s2_row.py` | processor |  | 1587 | 24 19:12:16 |
| `s2_row_spread2.json`, `logs/s2_row_spread2.log` | `s2_row.py` | processor |  | 1068 | 24 19:56:48 |
| `s2_row_t40.json`, `logs/s2_row_t40.log` | `s2_row.py` | processor |  | 679 | 24 19:39:00 |
| `s2_search_A2.json`, `logs/s2_search_A2.log` | `s2_search.py` | processor |  | ~439 | 24 18:07:49 |
| `s2_search_B80.json`, `logs/s2_search_B80.log` | `s2_search.py` | processor |  | ~733 | 24 20:11:23 |
| `s2_search_D5.json`, `logs/s2_search_D5.log` | `s2_search.py` | processor |  | ~765 | 24 18:52:30 |
| `s2_search_F84.json`, `logs/s2_search_F84.log` | `s2_search.py` | processor |  | ~322 | 24 18:13:55 |
| `s2_search_L1.json`, `logs/s2_search_L1.log` | `s2_search.py` | processor |  | ~781 | 24 19:16:31 |
| `s2_search_L2.json`, `logs/s2_search_L2.log` | `s2_search.py` | processor |  | ~416 | 24 19:42:24 |
| `s2_search_L3.json`, `logs/s2_search_L3.log` | `s2_search.py` | processor |  | ~909 | 24 19:57:54 |
| `logs/s2_side.log` | `s2_side.py` | processor |  | ~63 | 24 20:02:49 |
| `logs/s2_t0_algebra_repeat.log` | `t0_algebra.py` | processor |  |  | 24 18:39:46 |
| `logs/s2_verify_A2g35_elem.log` | `s2_verify.py` | processor |  | ~179 | 24 18:09:35 |
| `logs/s2_verify_A2g35_grids.log` | `s2_verify.py` | processor |  | ~48 | 24 18:06:35 |
| `logs/s2_verify_B80_elem_a.log` | `s2_verify.py` | processor |  | ~162 | 24 20:15:38 |
| `logs/s2_verify_B80_grids.log` | `s2_verify.py` | processor |  | ~33 | 24 20:12:12 |
| `logs/s2_verify_D5_break.log` | `s2_verify.py` | processor |  | ~242 | 24 20:17:34 |
| `logs/s2_verify_D5_elem_a.log` | `s2_verify.py` | processor |  | ~235 | 24 18:59:46 |
| `logs/s2_verify_D5_grids.log` | `s2_verify.py` | processor |  | ~81 | 24 18:54:10 |
| `logs/s2_verify_D5_tau.log` | `s2_verify.py` | processor |  | ~41 | 24 20:13:32 |
| `logs/s2_verify_F84_break.log` | `s2_verify.py` | processor |  | ~246 | 24 18:31:46 |
| `logs/s2_verify_F84_elem_a.log` | `s2_verify.py` | processor |  | ~207 | 24 18:19:03 |
| `logs/s2_verify_F84_elem_b.log` | `s2_verify.py` | processor |  | ~410 | 24 18:26:42 |
| `logs/s2_verify_F84_grids.log` | `s2_verify.py` | processor |  | ~80 | 24 18:15:36 |
| `logs/s2_verify_F84_slot.log` | `s2_verify.py` | processor |  | ~419 | 24 18:38:45 |
| `logs/s2_verify_F84_tau.log` | `s2_verify.py` | processor |  | ~57 | 24 18:27:39 |
| `logs/s2_vload_L3_grids.log` | `s2_vload.py` | processor |  | ~111 | 24 19:59:46 |
| `logs/s2_vload_L3_grow.log` | `s2_vload.py` | processor |  | ~56 | 24 20:00:42 |
| `logs/s2_vload_L3_slot.log` | `s2_vload.py` | processor |  |  | 24 20:00:54 |
| `logs/t0_algebra.log` | `t0_algebra.py` | processor |  |  | 24 12:23:01 |
| `logs/t1_a.log` | `t1_tests.py` | processor |  | ~86 | 24 12:28:57 |
| `logs/t1_b_smoke.log` | `t1_tests.py` | processor |  | ~91 | 24 12:24:32 |
| `logs/t1_c.log` | `t1_tests.py` | processor |  | ~161 | 24 12:27:31 |
| `logs/t1_d.log` | `t1_tests.py` | processor |  | ~100 | 24 12:26:30 |
| `logs/t1c_channel.log` | `t1c_channel.py` | processor |  | ~49 | 24 12:28:40 |
| `s2_chain.json` | `s2_chain.py` | processor |  |  | 24 18:02:11 |
| `s2_fd3_edge_head1.json` | `s2_fd3.py` | processor | 4 |  | 24 18:44:25 |
| `s2_fd3_len_head1.json` | `s2_fd3.py` | processor | 8 |  | 24 18:43:07 |
| `s2_fd3_main_head1.json` | `s2_fd3.py` | processor | 8 |  | 24 18:05:27 |
| `s2_fd3_tau_head1.json` | `s2_fd3.py` | processor | 8 |  | 24 18:41:00 |
| `s2_fdw_noise_N100_v0.01_t1.json` | `s2_fdw.py` | processor | 2 |  | 24 19:34:02 |
| `s2_fdw_size_N150.json` | `s2_fdw.py` | processor |  |  | 24 19:59:10 |
| `s2_files.txt` | `s2_end_checks.py` | processor |  |  | 24 20:18:19 |
| `s2_mid_183855.json` | `s2_mid.py` | processor | 6 |  | 24 18:38:55 |
| `s2_mid_200146.json` | `s2_mid.py` | processor | 2 |  | 24 20:01:46 |
| `s2_more2_dt_N150.json` | `s2_more2.py` | processor |  |  | 24 19:28:26 |
| `s2_more2_other_N150.json` | `s2_more2.py` | processor |  |  | 24 19:18:49 |
| `s2_more2_read_N150.json` | `s2_more2.py` | processor |  |  | 24 19:24:36 |
| `s2_more2_size_N150.json` | `s2_more2.py` | processor |  |  | 24 19:23:26 |
| `s2_more2_steady_N100.json` | `s2_more2.py` | processor |  |  | 24 19:27:03 |
| `s2_search_A2_gen35.json` | `s2_search.py` | processor |  |  | 24 18:05:29 |
| `s2_search_A2_stop.json` | `s2_search.py` | processor |  |  | 24 18:07:49 |
| `s2_search_D5_stop.json` | `s2_search.py` | processor |  |  | 24 18:52:30 |
| `s2_search_F84_stop.json` | `s2_search.py` | processor |  |  | 24 18:13:55 |
| `s2_search_L2_stop.json` | `s2_search.py` | processor |  |  | 24 19:42:24 |
| `s2_side_4-3-4.json` | `s2_side.py` | processor |  |  | 24 20:02:49 |
| `s2_start_loaded.json` | start cells of a search, from earlier results (no program stored) | processor |  |  | 24 19:00:14 |
| `s2_start_loaded2.json` | `s2_pre.py` | processor |  |  | 24 19:34:55 |
| `s2_start_loaded3.json` | start cells of a search, from earlier results (no program stored) | processor |  |  | 24 19:42:45 |
| `s2_three_loaded.json` | `s2_three_loaded.py` | processor |  |  | 24 20:18:04 |
| `s2_verify_break_D5.json` | `s2_verify.py` | processor |  |  | 24 20:17:34 |
| `s2_verify_break_F84.json` | `s2_verify.py` | processor |  |  | 24 18:31:46 |
| `s2_verify_elem_A2g35.json` | `s2_verify.py` | processor |  |  | 24 18:09:35 |
| `s2_verify_elem_B80_a.json` | `s2_verify.py` | processor |  |  | 24 20:15:38 |
| `s2_verify_elem_D5_a.json` | `s2_verify.py` | processor |  |  | 24 18:59:46 |
| `s2_verify_elem_F84_a.json` | `s2_verify.py` | processor |  |  | 24 18:19:03 |
| `s2_verify_elem_F84_b.json` | `s2_verify.py` | processor |  |  | 24 18:26:42 |
| `s2_verify_grids_A2g35.json` | `s2_verify.py` | processor |  |  | 24 18:06:35 |
| `s2_verify_grids_B80.json` | `s2_verify.py` | processor |  |  | 24 20:12:12 |
| `s2_verify_grids_D5.json` | `s2_verify.py` | processor |  |  | 24 18:54:10 |
| `s2_verify_grids_F84.json` | `s2_verify.py` | processor |  |  | 24 18:15:36 |
| `s2_verify_slot_F84.json` | `s2_verify.py` | processor |  |  | 24 18:38:45 |
| `s2_verify_tau_D5.json` | `s2_verify.py` | processor |  |  | 24 20:13:32 |
| `s2_verify_tau_F84.json` | `s2_verify.py` | processor |  |  | 24 18:27:39 |
| `s2_vload_grids_L3.json` | `s2_vload.py` | processor |  |  | 24 19:59:46 |
| `s2_vload_grow_L3.json` | `s2_vload.py` | processor |  |  | 24 20:00:42 |
| `t1_a_p5_7-6-3.json` | `t1_tests.py` | processor |  |  | 24 12:28:57 |
| `t1_b_p4_4-3-2.json` | `t1_tests.py` | processor |  |  | 24 12:24:32 |
| `t1_c_p5_3-2-2.json` | `t1_tests.py` | processor |  |  | 24 12:27:31 |
| `t1_d_p5_4-3-4.json` | `t1_tests.py` | processor |  |  | 24 12:26:30 |

### `model2/physics`: the kinetic check: fluid laws against the Boltzmann equation, hot electrons, length factor, outer components

Round 2, points Q1 to Q7. Results stored between 24 December, 05:33 and 24 December, 06:33.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `endcheck_1.out` | check of the packages by their hash lists, command typed by hand | processor |  |  | 24 06:17:22 |
| `endcheck_2.out` | check of the packages by their hash lists, command typed by hand | processor |  |  | 24 06:33:23 |
| `kin_ft_rest.out` | `kin_ft.py` | processor |  | ~18.1 | 24 05:40:15 |
| `outer_components.json` | `q5_components.py` | processor |  |  | 24 06:33:09 |
| `q1_fluid.json` | `q1_fluid.py` | processor |  |  | 24 05:36:53 |
| `q1_fluid_arm.out` | `q1_fluid.py` | processor |  | ~100 | 24 05:36:53 |
| `q1_fluid_t4.out` | `q1_fluid.py` | processor |  | ~100 | 24 05:34:57 |
| `q1_kin.json` | `q1_kin.py` | processor |  |  | 24 05:53:37 |
| `q1_kin_a85.out` | `q1_kin.py` | processor |  | ~655 | 24 05:53:37 |
| `q1_kin_t4.out` | `q1_kin.py` | processor |  | ~472 | 24 05:42:18 |
| `q1_lin.json`, `.out` | `q1_lin.py` | processor |  | ~67 | 24 05:33:45 |
| `q1_poles.json`, `.out` | `q1_poles.py` | processor |  | ~42 | 24 05:35:15 |
| `q2_lin.json`, `.out` | `q2_lin.py` | processor |  | ~59 | 24 05:45:10 |
| `q3_batch1.out` | `q3_batch.py` | processor |  | ~648 | 24 05:56:43 |
| `q3_batch2.out` | `q3_batch.py` | processor |  | ~905 | 24 06:12:37 |
| `q3_batch3.out` | `q3_batch.py` | processor |  | ~271 | 24 06:17:45 |
| `q3_energy.json`, `.out` | `q3_energy.py` | processor |  |  | 24 06:18:22 |
| `q3_ft.json` | `q3_ft.py` | processor |  |  | 24 06:27:09 |
| `q3_linT.out` | `q3_linT.py` | processor |  | ~238 | 24 06:18:36 |
| `q3_linT2.out` | `q3_linT.py` | processor |  | ~110 | 24 06:20:28 |
| `q3_linT3.out` | `q3_linT.py` | processor |  | ~211 | 24 06:27:09 |
| `q3_phase.out` | `q3_phase.py` | processor |  |  | 24 06:28:26 |
| `q3_test_lin.out` | `kin_ft.py` | processor |  | ~126 | 24 05:43:33 |
| `q4_finite.json`, `.out` | `q4_finite.py` | processor | 11 | ~325 | 24 06:09:50 |
| `q4_finite2.json`, `.out` | `q4_finite.py` | processor | 5 | ~171 | 24 06:13:43 |
| `q4_kappa_fluid.out` | `q4_kappa_fluid.py` | processor |  | ~4 | 24 06:06:16 |
| `q4_patch_test.out` | `q4_patch.py` | processor |  | ~25 | 24 05:54:47 |
| `q4_patch_test2.out` | `q4_patch.py` | processor |  | ~419 | 24 06:03:16 |
| `q4_strip.json` | `q4_strip.py` | processor | 36 |  | 24 06:00:22 |
| `q5_components.out` | `q5_components.py` | processor |  |  | 24 06:33:09 |
| `q5_strip.json`, `.out` | `q5_strip.py` | processor | 20 | ~20 | 24 06:03:37 |
| `q7_2d.json`, `.out` | `q7_2d.py` | processor |  | ~17 | 24 06:03:55 |
| `q7_final.json`, `.out` | `q7_final.py` | processor |  |  | 24 06:13:52 |

### `model2/recount_first`: blind recount of the first code

Round 2, after lane A. Results stored between 24 December, 09:54 and 24 December, 12:08.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `check_rows2.log` | `check_rows2.py` | processor |  |  | 24 09:58:05 |
| `compare2.log` | `compare2.py` | processor |  |  | 24 09:56:09 |
| `compare2b.log` | `compare2b.py` | processor |  |  | 24 09:56:55 |
| `compare_b.log` | `compare_b.py` | processor |  |  | 24 10:02:41 |
| `compare_b2.log` | `compare_b2.py` | processor |  |  | 24 10:04:32 |
| `compare_lane_c.log` | `compare_lane_c.py` | processor |  |  | 24 10:18:21 |
| `critical_speed.log` | `critical_speed.py` | processor |  |  | 24 10:19:49 |
| `end_checks.log` | `end_checks.py` | processor |  |  | 24 12:08:22 |
| `growth2.log` | `growth2.py` | processor |  |  | 24 10:01:22 |
| `local_noise.log` | `local_noise.py` | processor |  | ~94 | 24 11:33:48 |
| `local_noise_2.log` | `local_noise.py` | processor |  | ~63 | 24 11:37:00 |
| `noise2.json`, `.log` | `noise2.py` | processor | 31 |  | 24 10:11:16 |
| `noise_rest.json`, `.log` | `noise_rest.py` | processor |  |  | 24 10:08:51 |
| `own2_diag.log` | `own2_diag.py` | processor |  | ~42 | 24 10:53:55 |
| `own2_diag2.log` | `own2_diag2.py` | processor |  | ~93 | 24 11:04:31 |
| `own2_nf2_grid.log` | `own2_nf2.py` | processor |  | ~59 | 24 11:29:42 |
| `own2_nf2_wrong.log` | `own2_nf2.py` | processor |  |  | 24 11:22:41 |
| `own2_nf_1.log` | `own2_nf.py` | processor |  | ~20 | 24 10:41:33 |
| `own2_nf_2.log` | `own2_nf.py` | processor |  | ~51 | 24 10:46:21 |
| `own2_nf_law.log` | `own2_nf.py` | processor |  | ~19 | 24 10:42:08 |
| `own2_nf_tau.log` | `own2_nf.py` | processor |  | ~17 | 24 10:42:38 |
| `own2_noise_A40-G-40_s15.json` | `own2_noise.py` | processor |  |  | 24 11:50:08 |
| `own2_noise_A40.log` | `own2_noise.py` | processor |  | ~769 | 24 11:50:08 |
| `own2_noise_A85-G-85_s15.json` | `own2_noise.py` | processor |  |  | 24 11:50:25 |
| `own2_noise_A85.log` | `own2_noise.py` | processor |  | ~785 | 24 11:50:25 |
| `reader_plain.log` | `reader_plain.py` | processor |  |  | 24 09:55:31 |
| `recount2.log` | `recount2.py` | processor |  |  | 24 09:54:27 |
| `recount_first.json` | `recount2.py` | processor | 12 sets |  | 24 09:54:27 |
| `rerun_nf_all.log` | `rerun_nf.py` | processor |  | ~316 | 24 10:39:11 |
| `rerun_nf_extra.log` | `rerun_nf_extra.py` | processor |  | ~108 | 24 11:58:37 |
| `rerun_nf_extra2.log` | `rerun_nf_extra2.py` | processor |  | ~136 | 24 12:08:14 |
| `rerun_nf_wrong_part1.log` | `rerun_nf.py` | processor |  | ~21 | 24 10:10:26 |
| `rerun_nf_wrong_part2.log` | `rerun_nf.py` | processor |  | ~90 | 24 10:51:10 |
| `stageB_recount.json` | `growth2.py` | processor |  |  | 24 10:01:21 |
| `tables2.log` | `tables2.py` | processor |  |  | 24 10:11:55 |
| `test_reader2.log` | `test_reader2.py` | processor |  |  | 24 09:54:20 |

### `model2/recount_second`: blind recount of the second code

Round 2, after lane B. Results stored between 24 December, 07:31 and 24 December, 11:36. `own*` are rows of the recount's own program of the same equations.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `check_rows.json`, `.log` | `check_rows.py` | processor |  |  | 24 09:06:35 |
| `compare.json`, `.log` | `compare.py` | processor |  |  | 24 07:35:09 |
| `compare_rest.json`, `.log` | `compare_rest.py` | processor |  |  | 24 09:23:10 |
| `compare_stageB.json`, `.log` | `compare_stageB.py` | processor |  |  | 24 09:13:19 |
| `driver_direct_M.json`, `.log` | `driver_direct.py` | processor |  | ~881 | 24 10:15:59 |
| `end_checks_final.log` | `end_checks.py` | processor |  |  | 24 11:36:30 |
| `look_drift.log` | `look_drift.py` | processor |  |  | 24 09:54:51 |
| `look_otherreads.log` | `look_otherreads.py` | processor |  |  | 24 09:23:25 |
| `look_readends.log` | `look_readends.py` | processor |  |  | 24 09:38:37 |
| `look_source_flow.log` | `look_source_flow.py` | processor |  |  | 24 11:04:12 |
| `make_recount.log` | `make_recount.py` | processor |  |  | 24 07:32:57 |
| `noise_compare.json` | `noise_tables.py` | processor | 24 |  | 24 11:35:35 |
| `noise_rows.json`, `.log` | `noise_rows.py` | processor |  |  | 24 10:47:47 |
| `noise_streams.json`, `.log` | `noise_streams.py` | processor | 28 |  | 24 09:31:50 |
| `noise_tables.json` | `noise_tables.py` | processor |  |  | 24 11:35:35 |
| `own2_A40-G-40.json` | `own_model2.py` | processor | 4 |  | 24 10:35:55 |
| `own2_A85-G-85.json` | `own_model2.py` | processor | 4 |  | 24 10:30:00 |
| `own2_A85-G-85_kappa1.json` | `own_model2.py` | processor | 4 |  | 24 10:42:18 |
| `own2_M220-G-85.json` | `own_model2.py` | processor | 4 |  | 24 10:32:51 |
| `own2_M220-M-85.json` | `own_model2.py` | processor | 4 |  | 24 09:40:25 |
| `own2_M220-M-85_sigma0.json` | `own_model2.py` | processor | 4 |  | 24 10:39:06 |
| `own2_MC2-G-40.json` | `own_model2.py` | processor | 4 |  | 24 09:45:52 |
| `own2_MC2-G-85.json` | `own_model2.py` | processor | 4 |  | 24 09:43:34 |
| `own2_MC2-M-85.json` | `own_model2.py` | processor | 4 |  | 24 10:26:13 |
| `own2_MC2-M-85_015.json` | `own_model2.py` | processor | 4 |  | 24 10:37:39 |
| `own2_MC2-M-85_sigma0.json` | `own_model2.py` | processor | 4 |  | 24 10:40:35 |
| `own2_P6D-G_soft0.01.json` | `own_model2.py` | processor | 4 |  | 24 10:37:47 |
| `own2_P6D-M.json` | `own_model2.py` | processor | 4 |  | 24 09:51:06 |
| `own2_P6D-M_clocks0.06_coarse4.json` | `own_model2.py` | processor | 2 |  | 24 10:17:24 |
| `own2_P6D-M_clocks0.06_coarse4_soft0.01.json` | `own_model2.py` | processor | 2 |  | 24 10:19:52 |
| `own2_P6D-M_clocks0.06_coarse4_soft0.03.json` | `own_model2.py` | processor | 2 |  | 24 10:22:28 |
| `own2_P6D-M_soft0.01.json` | `own_model2.py` | processor | 4 |  | 24 10:28:17 |
| `own2_P6N-G_240.log` | `own_model2.py` | processor |  | ~259 | 24 11:32:49 |
| `own2_P6N-G_soft0.003_clocks0.12.json` | `own_model2.py` | processor | 2 |  | 24 11:12:04 |
| `own2_P6N-G_soft0.01.json` | `own_model2.py` | processor | 4 |  | 24 10:40:13 |
| `own2_P6N-G_soft0.01_clocks0.12_end42.864.json` | `own_model2.py` | processor | 2 |  | 24 11:34:56 |
| `own2_P6N-G_soft0.01_coarse1_clocks0.12.json` | `own_model2.py` | processor | 2 |  | 24 11:32:49 |
| `own2_P6N-G_soft0.03_clocks0.12.json` | `own_model2.py` | processor | 2 |  | 24 11:09:45 |
| `own2_P6N-G_soft0_clocks0.12.json` | `own_model2.py` | processor | 2 |  | 24 11:15:28 |
| `own2_P6N-M_soft0.01.json` | `own_model2.py` | processor | 4 |  | 24 10:41:59 |
| `own2_P6N-M_soft0.03_clocks0.12.json` | `own_model2.py` | processor | 2 |  | 24 11:17:59 |
| `own2_soft_widths.log` | `own_model2.py` | processor |  | ~204 | 24 11:17:59 |
| `own2_switch.log` | `own_model2.py` | processor |  | ~157 | 24 10:22:28 |
| `own_M220-M-85.json` | `own_model.py` | processor | 4 |  | 24 09:37:33 |
| `own_M220-M-85_coarse6_nonoise1_end12.json` | `own_model.py` | processor | 4 |  | 24 09:18:16 |
| `own_P6D-G_coarse6_end6.json` | `own_model.py` | processor | 4 |  | 24 09:19:19 |
| `own_direct_P6D-M.json`, `.log` | `own_model.py` | processor |  | ~972 | 24 10:14:21 |
| `own_direct_P6N-G.json` | `own_model.py` | processor |  | ~248 | 24 10:52:16 |
| `own_direct_switch_P6N-G_bit0.json`, `.log` | `own_model.py` | processor |  | ~478 | 24 11:22:18 |
| `own_read.json` | `own_model.py` | processor |  |  | 24 11:15:54 |
| `own_read_3.log` | `own_read.py` | processor |  |  | 24 11:15:54 |
| `own_replay_P6N-G_bit0.json`, `.log` | `own_model.py` | processor |  | ~247 | 24 11:32:37 |
| `own_rest_quarter.log` | `own_rest_quarter.py` | processor |  | ~338 | 24 10:48:04 |
| `own_row_by_row_P6N-G_bit0.json`, `.log` | `own_model.py` | processor |  | ~240 | 24 11:27:49 |
| `proof_B_cell_W_G.json` | `proof_B.py` | processor | 18 | ~733 | 24 10:54:50 |
| `proof_B_cell_W_M.json` | `proof_B.py` | processor | 18 | ~510 | 24 11:00:49 |
| `proof_B_pump.json` | `proof_B.py` | processor | 38 | ~388 | 24 10:23:16 |
| `proof_B_run_B_G.json` | `proof_B.py` | processor | 15 | ~415 | 24 11:01:48 |
| `proof_B_run_B_M.json` | `proof_B.py` | processor | 15 | ~395 | 24 11:07:28 |
| `recount_A.json` | `recount.py` | processor | 8 sets |  | 24 07:32:23 |
| `recount_A_details.json` | `recount.py` | processor | 8 |  | 24 07:32:23 |
| `recount_B1.json` | `recount.py` | processor | 4 sets |  | 24 07:32:24 |
| `recount_B1_details.json` | `recount.py` | processor | 4 |  | 24 07:32:24 |
| `recount_held.json` | `recount_held.py` | processor |  |  | 24 07:32:48 |
| `recount_second.json` | `recount.py` | processor | 8 sets |  | 24 07:32:57 |
| `recount_stageB.json` | `stageB_recount.py` | processor |  |  | 24 09:11:58 |
| `rerun_A85G.json` | `rerun_rows.py` | processor | 28 | ~553 | 24 09:32:44 |
| `rerun_A85G1036.json` | `rerun_rows.py` | processor | 4 | ~0 | 24 11:13:12 |
| `rerun_M220G.json` | `rerun_rows.py` | processor | 17 | ~364 | 24 09:16:03 |
| `rerun_M220M.json` | `rerun_rows.py` | processor | 18 | ~313 | 24 09:15:12 |
| `rerun_M220M0.json` | `rerun_rows.py` | processor | 5 | ~221 | 24 09:19:01 |
| `rerun_M220MR.json` | `rerun_rows.py` | processor | 2 | ~188 | 24 09:22:17 |
| `rerun_MC2G.json` | `rerun_rows.py` | processor | 27 | ~434 | 24 09:23:24 |
| `rerun_MC2M.json` | `rerun_rows.py` | processor | 22 | ~440 | 24 09:29:43 |
| `rerun_MC2M0.json` | `rerun_rows.py` | processor | 5 | ~302 | 24 09:34:54 |
| `rerun_MC2MR.json` | `rerun_rows.py` | processor | 2 | ~233 | 24 09:38:55 |
| `rerun_QG.json` | `rerun_rows.py` | processor | 16 | ~737 | 24 09:51:18 |
| `rerun_QG.json` with M in place of G (quarter cell, model's law) | `rerun_rows.py` | processor | 16 | ~549 | 24 10:00:32 |
| `second_reading.json` | `second_reading.py` | processor |  |  | 24 09:05:07 |
| `stageB_recount.log` | `stageB_recount.py` | processor |  |  | 24 09:11:58 |
| `test_hread.log` | `test_hread.py` | processor |  |  | 24 07:31:11 |

## 4. Round 3 (`model3/`), 24 December 2026

### `model3/merge`: the orchestrating session's comparison of both codes, both recounts and the predictions

Round 3, comparison. Results stored between 24 December, 20:47 and 24 December, 20:47.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `merge3.json`, `.txt` | `merge3.py` | processor |  |  | 24 20:47:56 |

### `model3/first`: the first code: several arms on one read, strip read, stored state, Part II's analogue unit (lane A)

Round 3, part 1 (gates) and part 2 (stored state and analogue unit; names that begin with `c2_`). Results stored between 24 December, 11:45 and 24 December, 18:59.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `arms_noise4.json` | `arms_noise4.py` | processor | 30 |  | 24 12:31:16 |
| `c0.log` | `c0.py` | processor |  |  | 24 11:45:18 |
| `c0_first.json` | `c0.py` | processor | 2 sets |  | 24 11:45:18 |
| `c2_analogue.json` | `c2_analogue.py` | processor |  |  | 24 18:59:49 |
| `c2_cases.json` | `c2_tables.py` | processor |  |  | 24 18:01:11 |
| `c2_check_tables.json` | `c2_check_tables.py` | processor |  |  | 24 17:54:00 |
| `c2_cut_ACC-40.json` | `c2_loop.py` | processor |  |  | 24 18:30:07 |
| `c2_cut_ACC-85.json` | `c2_loop.py` | processor |  |  | 24 18:02:47 |
| `c2_cut_SER-40.json` | `c2_loop.py` | processor |  |  | 24 18:46:57 |
| `c2_cut_SER-85.json` | `c2_loop.py` | processor |  |  | 24 18:05:08 |
| `c2_extra.json` | `c2_extra.py` | processor |  |  | 24 18:56:08 |
| `c2_held_raw.json` | `c2_tables.py` | graphics processor | 246 | 7.5 | 24 12:51:40 |
| `c2_held_raw_strip.json` | `c2_tables.py` | graphics processor | 164 | 5.3 | 24 12:51:51 |
| `c2_held_x.json` | `c2_tables.py` | graphics processor | 220 |  | 24 18:01:08 |
| `c2_loop_cpu.json` | `c2_loop_cpu.py` | processor |  |  | 24 18:18:03 |
| `c2_loop_test_ACC-40.json` | `c2_loop.py` | graphics processor | 10 |  | 24 18:30:21 |
| `c2_loop_test_ACC-85.json` | `c2_loop.py` | graphics processor | 10 |  | 24 18:03:01 |
| `c2_loop_test_SER-40.json` | `c2_loop.py` | graphics processor | 10 |  | 24 18:47:07 |
| `c2_loop_test_SER-85.json` | `c2_loop.py` | graphics processor | 10 |  | 24 18:05:19 |
| `c2_loops.json` | `c2_loop.py` | processor | 4 sets |  | 24 18:59:50 |
| `c2_reader.json` | `c2_reader.py` | processor |  |  | 24 18:59:53 |
| `c2_result3_first.json` | `c2_full.py` | processor | 12 sets |  | 24 18:59:53 |
| `c2_row_check_40.json` | `c2_row_check.py` | processor | 4 |  | 24 18:30:39 |
| `c2_row_check_85.json` | `c2_row_check.py` | processor | 6 |  | 24 18:13:23 |
| `c2_row_check_last.json` | `c2_row_check.py` | processor | 5 |  | 24 18:57:40 |
| `c2_rows/c2_Q1_40.json` | `c2_analogue.py` | graphics processor | 384 | 45 | 24 18:51:36 |
| `c2_rows/c2_Q1_85.json` | `c2_analogue.py` | graphics processor | 384 | 44 | 24 18:50:50 |
| `c2_rows/c2_Q2_40_w0.5p_cor.json` | `c2_analogue.py` | graphics processor | 260 | 30 | 24 18:29:24 |
| `c2_rows/c2_Q2_40_w0.5p_unc.json` | `c2_analogue.py` | graphics processor | 260 | 30 | 24 18:29:56 |
| `c2_rows/c2_Q2_40_w0.7m_cor.json` | `c2_analogue.py` | graphics processor | 260 | 30 | 24 18:28:20 |
| `c2_rows/c2_Q2_40_w0.7m_unc.json` | `c2_analogue.py` | graphics processor | 260 | 30 | 24 18:28:52 |
| `c2_rows/c2_Q2_40_w0.7p_cor.json` | `c2_analogue.py` | graphics processor | 260 | 30 | 24 18:27:18 |
| `c2_rows/c2_Q2_40_w0.7p_unc.json` | `c2_analogue.py` | graphics processor | 260 | 30 | 24 18:27:49 |
| `c2_rows/c2_Q2_85_w0.5p_cor.json` | `c2_analogue.py` | graphics processor | 260 | 30 | 24 18:26:15 |
| `c2_rows/c2_Q2_85_w0.5p_unc.json` | `c2_analogue.py` | graphics processor | 260 | 30 | 24 18:26:46 |
| `c2_rows/c2_Q2_85_w0.7m_cor.json` | `c2_analogue.py` | graphics processor | 260 | 30 | 24 18:25:13 |
| `c2_rows/c2_Q2_85_w0.7m_unc.json` | `c2_analogue.py` | graphics processor | 260 | 30 | 24 18:25:44 |
| `c2_rows/c2_Q2_85_w0.7p_cor.json` | `c2_analogue.py` | graphics processor | 260 | 30 | 24 18:24:10 |
| `c2_rows/c2_Q2_85_w0.7p_unc.json` | `c2_analogue.py` | graphics processor | 260 | 30 | 24 18:24:42 |
| `c2_rows/c2_Q3S_40_w0.7_cor.json` | `c2_analogue.py` | graphics processor | 156 | 20 | 24 18:52:52 |
| `c2_rows/c2_Q3S_85_w0.7_cor.json` | `c2_analogue.py` | graphics processor | 156 | 20 | 24 18:52:29 |
| `c2_rows/c2_Q3_40_w0.5_cor.json` | `c2_analogue.py` | graphics processor | 156 | 19 | 24 18:23:14 |
| `c2_rows/c2_Q3_40_w0.5_unc.json` | `c2_analogue.py` | graphics processor | 156 | 19 | 24 18:23:34 |
| `c2_rows/c2_Q3_40_w0.7_cor.json` | `c2_analogue.py` | graphics processor | 156 | 19 | 24 18:22:33 |
| `c2_rows/c2_Q3_40_w0.7_unc.json` | `c2_analogue.py` | graphics processor | 156 | 19 | 24 18:22:54 |
| `c2_rows/c2_Q3_85_w0.5_cor.json` | `c2_analogue.py` | graphics processor | 156 | 19 | 24 18:02:17 |
| `c2_rows/c2_Q3_85_w0.5_unc.json` | `c2_analogue.py` | graphics processor | 156 | 19 | 24 18:02:37 |
| `c2_rows/c2_Q3_85_w0.7_cor.json` | `c2_analogue.py` | graphics processor | 156 | 19 | 24 18:01:37 |
| `c2_rows/c2_Q3_85_w0.7_unc.json` | `c2_analogue.py` | graphics processor | 156 | 19 | 24 18:01:57 |
| `c2_rows/c2_Q3n_40_w0.7_cor.json` | `c2_analogue.py` | graphics processor | 54 | 7.9 | 24 18:52:01 |
| `c2_rows/c2_Q3n_85_w0.7_cor.json` | `c2_analogue.py` | graphics processor | 54 | 7.7 | 24 18:51:52 |
| `c2_rows/c2_loop96_ACC-40.json` | `c2_loop.py` | graphics processor | 16 | 21 | 24 18:31:51 |
| `c2_rows/c2_loop96_ACC-85.json` | `c2_loop.py` | graphics processor | 16 | 21 | 24 18:04:29 |
| `c2_rows/c2_loop_ACC-40.json` | `c2_loop.py` | graphics processor | 392 | 63 | 24 18:31:27 |
| `c2_rows/c2_loop_ACC-85.json` | `c2_loop.py` | graphics processor | 392 | 63 | 24 18:04:05 |
| `c2_rows/c2_loop_SER-40.json` | `c2_loop.py` | graphics processor | 792 | 89 | 24 18:48:39 |
| `c2_rows/c2_loop_SER-85.json` | `c2_loop.py` | graphics processor | 792 | 88 | 24 18:06:48 |
| `c2_rows/c2_tune_ACC-40.json` | `c2_loop.py` | graphics processor | 32 | 4.3 | 24 18:30:07 |
| `c2_rows/c2_tune_ACC-85.json` | `c2_loop.py` | graphics processor | 32 | 4.1 | 24 18:02:47 |
| `c2_rows/c2_tune_SER-40.json` | `c2_loop.py` | graphics processor | 48 | 7.8 | 24 18:46:57 |
| `c2_rows/c2_tune_SER-85.json` | `c2_loop.py` | graphics processor | 48 | 7.6 | 24 18:05:08 |
| `c2_rows/c2_twin96_ACC-40.json` | `c2_loop.py` | graphics processor | 2 | 19 | 24 18:32:18 |
| `c2_rows/c2_twin96_ACC-85.json` | `c2_loop.py` | graphics processor | 2 | 18 | 24 18:04:55 |
| `c2_rows/c2_twin_ACC-40.json` | `c2_loop.py` | graphics processor | 5 | 5.3 | 24 18:31:58 |
| `c2_rows/c2_twin_ACC-85.json` | `c2_loop.py` | graphics processor | 5 | 5.2 | 24 18:04:35 |
| `c2_rows/c2_twin_SER-40.json` | `c2_loop.py` | graphics processor | 749 | 77 | 24 18:49:57 |
| `c2_rows/c2_twin_SER-85.json` | `c2_loop.py` | graphics processor | 758 | 76 | 24 18:08:06 |
| `c2_run1.log` | `c2_tables.py`, `c2_analogue.py` and `c2_loop.py`, one after the other | graphics processor |  | ~432 | 24 18:08:07 |
| `c2_run3.log` | `c2_analogue.py` and `c2_loop.py`, one after the other | graphics processor |  | ~370 | 24 18:52:52 |
| `c2_tables.json`, `.log` | `c2_tables.py` | graphics processor |  |  | 24 12:51:40 |
| `c2_tables_strip.json` | `c2_tables.py` | graphics processor |  |  | 24 12:51:51 |
| `changing4.json` | `changing4.py` | processor | 6 | ~77 | 24 12:04:28 |
| `check_reader.json` | `check_reader.py` | processor | 20 |  | 24 12:31:13 |
| `cut_G3-40.json` | `rows4.py` | processor |  |  | 24 12:09:49 |
| `cut_G3-85.json` | `rows4.py` | processor |  |  | 24 12:06:37 |
| `cut_G7-40.json` | `rows4.py` | processor |  |  | 24 12:25:36 |
| `cut_G7-85.json` | `rows4.py` | processor |  |  | 24 12:13:08 |
| `cut_HS-40.json` | `rows4.py` | processor |  |  | 24 12:29:20 |
| `cut_HS-85.json` | `rows4.py` | processor |  |  | 24 12:24:04 |
| `grid4.json` | `grid4.py` | graphics processor | 18 | ~30 | 24 12:31:44 |
| `lin_first.json` | `tests4.py` | processor |  | ~113 | 24 11:48:17 |
| `loop_cpu.log` | `loop4.py` | processor |  |  | 24 11:54:18 |
| `loop_test_card.json` | `loop4.py` | both | 2 |  | 24 12:30:45 |
| `loop_test_cpu.json` | `loop4.py` | processor | 2 |  | 24 11:54:18 |
| `lost_row4.json` | `lost_row4.py` | processor |  |  | 24 12:40:02 |
| `place4.json` | `place4.py` | processor | 20 | ~177 | 24 12:35:25 |
| `place4_G3-85_G3-40.json` | `place4.py` | processor | 4 |  | 24 12:14:18 |
| `plan_check.log` | `plan_check.py` | processor |  |  | 24 11:49:17 |
| `result3_first.json` | `rows4.py` | processor | 8 sets |  | 24 12:31:08 |
| `row_check4.json` | `row_check4.py` | processor | 7 | ~138 | 24 12:35:36 |
| `rows/mode1_1_G3-40.json` | `rows4.py` | graphics processor | 192 | 22 | 24 12:11:42 |
| `rows/mode1_1_G3-85.json` | `rows4.py` | graphics processor | 192 | 22 | 24 12:08:30 |
| `rows/mode1_2_G3-40.json` | `rows4.py` | graphics processor | 192 | 22 | 24 12:12:04 |
| `rows/mode1_2_G3-85.json` | `rows4.py` | graphics processor | 192 | 22 | 24 12:08:52 |
| `rows/mode2_1_G3-40.json` | `rows4.py` | graphics processor | 192 | 22 | 24 12:12:27 |
| `rows/mode2_1_G3-85.json` | `rows4.py` | graphics processor | 192 | 22 | 24 12:09:15 |
| `rows/mode2_2_G3-40.json` | `rows4.py` | graphics processor | 192 | 22 | 24 12:12:49 |
| `rows/mode2_2_G3-85.json` | `rows4.py` | graphics processor | 192 | 22 | 24 12:09:37 |
| `rows/random1_G3-40.json` | `rows4.py` | graphics processor | 384 | 43 | 24 12:10:36 |
| `rows/random1_G3-85.json` | `rows4.py` | graphics processor | 384 | 43 | 24 12:07:24 |
| `rows/random1_G7-40.json` | `rows4.py` | graphics processor | 896 | 99 | 24 12:27:20 |
| `rows/random1_G7-85.json` | `rows4.py` | graphics processor | 896 | 97 | 24 12:14:49 |
| `rows/random1_HS-40.json` | `rows4.py` | graphics processor | 256 | 32 | 24 12:29:57 |
| `rows/random1_HS-85.json` | `rows4.py` | graphics processor | 256 | 32 | 24 12:24:41 |
| `rows/random2_G3-40.json` | `rows4.py` | graphics processor | 384 | 43 | 24 12:11:20 |
| `rows/random2_G3-85.json` | `rows4.py` | graphics processor | 384 | 43 | 24 12:08:08 |
| `rows/random2_G7-40.json` | `rows4.py` | graphics processor | 896 | 99 | 24 12:29:01 |
| `rows/random2_G7-85.json` | `rows4.py` | graphics processor | 896 | 98 | 24 12:16:28 |
| `rows/random2_HS-40.json` | `rows4.py` | graphics processor | 256 | 32 | 24 12:30:30 |
| `rows/random2_HS-85.json` | `rows4.py` | graphics processor | 256 | 32 | 24 12:25:14 |
| `rows/tune_G3-40.json` | `rows4.py` | graphics processor | 48 | 7.4 | 24 12:09:48 |
| `rows/tune_G3-85.json` | `rows4.py` | graphics processor | 48 | 7.4 | 24 12:06:36 |
| `rows/tune_G7-40.json` | `rows4.py` | graphics processor | 112 | 15 | 24 12:25:35 |
| `rows/tune_G7-85.json` | `rows4.py` | graphics processor | 112 | 14 | 24 12:13:07 |
| `rows/tune_HS-40.json` | `rows4.py` | graphics processor | 96 | 12 | 24 12:29:19 |
| `rows/tune_HS-85.json` | `rows4.py` | graphics processor | 96 | 12 | 24 12:24:03 |
| `tc2_card.json` | `tests4.py` | graphics processor | 16 |  | 24 11:50:40 |
| `tc2_cpu.json` | `tests4.py` | processor | 16 |  | 24 11:48:38 |
| `tc3.json` | `tests4.py` | graphics processor | 10 |  | 24 11:50:47 |
| `tc4.json` | `tests4.py` | graphics processor |  |  | 24 11:52:49 |
| `tc5.json` | `tests4.py` | graphics processor |  |  | 24 11:53:51 |
| `twins4.json` | `twins4.py` | processor | 20 |  | 24 12:31:14 |
| `verify4.log` | `verify4.py` | processor |  |  | 24 12:40:43 |

### `model3/second`: the second code with the same sets (lane B)

Round 3, part 1 and part 2 (names that begin with `c2_`). Results stored between 24 December, 11:09 and 24 December, 19:46. One hold of the graphics processor covers several row files (`logs/c2_job*.log` and the logs of part 1).

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `c0.json` | `tc1.py` | processor | 2 |  | 24 11:09:24 |
| `c2_cases.json` | `c2_analogue.py` | processor |  |  | 24 12:38:14 |
| `c2_result3_second.json` | `c2_count.py`, with one step of `c2_final.py` | processor | 12 sets |  | 24 19:40:29 |
| `c2_tables.json`, `logs/c2_tables.log` | `c2_tables.py` | graphics processor |  | ~43 | 24 12:34:31 |
| `c2_tables_A85S.json` | `c2_tables.py` | graphics processor |  |  | 24 12:34:31 |
| `logs/c2_closing.txt` | `c2_closing.py` | processor |  |  | 24 19:46:47 |
| `logs/c2_facts.txt` | `scratch/c2_facts.py` | processor |  |  | 24 19:40:54 |
| `logs/c2_job1.log` | `c2_go.py` (several steps in one hold of the graphics processor) | graphics processor |  | ~829 | 24 12:51:26 |
| `logs/c2_job3.log` | `c2_go.py` (several steps in one hold of the graphics processor) | graphics processor |  | ~782 | 24 18:00:52 |
| `logs/c2_job4.log` | `c2_go.py` (several steps in one hold of the graphics processor) | graphics processor |  | ~834 | 24 18:22:05 |
| `logs/c2_job5.log` | `c2_go.py` (several steps in one hold of the graphics processor) | graphics processor |  | ~856 | 24 18:46:38 |
| `logs/c2_job6.log` | `c2_go.py` (several steps in one hold of the graphics processor) | graphics processor |  | ~723 | 24 19:04:59 |
| `logs/c2_job7.log` | `c2_go.py` (several steps in one hold of the graphics processor) | graphics processor |  | ~845 | 24 19:19:37 |
| `logs/c2_job8.log` | `c2_go.py` (several steps in one hold of the graphics processor) | graphics processor |  | ~846 | 24 19:34:15 |
| `logs/c2_job9.log` | `c2_go.py` (several steps in one hold of the graphics processor) | graphics processor |  | ~331 | 24 19:40:14 |
| `logs/c2_looptest_part1.txt` | `loop4.py` | graphics processor |  |  | 24 17:50:07 |
| `logs/c2_own_check.txt` | `scratch/c2_own_check.py` | processor |  |  | 24 19:40:35 |
| `logs/c2_own_compare.txt` | `scratch/c2_own_compare.py` | processor |  |  | 24 19:46:35 |
| `logs/c2_recheck.txt` | `c2_recheck.py` | processor |  |  | 24 19:40:33 |
| `logs/c2_repeat.txt` | `c2_repeat.py` | graphics processor |  |  | 24 18:09:41 |
| `logs/c2_replay.txt` | `c2_state.py` | graphics processor |  |  | 24 19:40:23 |
| `logs/facts.txt` | `scratch/facts.py` | processor |  |  | 24 12:24:06 |
| `logs/g340_g785.log` | `drive4.py` | graphics processor |  | ~828 | 24 11:50:27 |
| `logs/g385_1.log` | `drive4.py` | graphics processor |  | ~588 | 24 11:24:00 |
| `logs/g740_hs85.log` | `drive4.py` | graphics processor |  | ~739 | 24 12:06:24 |
| `logs/hs.log` | `drive4.py` | graphics processor |  | ~431 | 24 12:23:42 |
| `logs/recheck.txt` | `scratch/recheck.py` | processor |  |  | 24 12:28:28 |
| `logs/rows_check.txt` | `scratch/rows_check.py` | processor |  |  | 24 12:23:58 |
| `logs/tc4_g340_1.log` | `tests4.py`, `drive4.py` | graphics processor |  | ~696 | 24 11:36:06 |
| `logs/tests4_short.log` | `tests4.py` | graphics processor |  | ~46 | 24 11:13:41 |
| `raw/tc2_01.json` | `tests4.py` | graphics processor | 34 | 22 | 24 11:13:23 |
| `raw/tc345_01.json` | `tests4.py` | graphics processor | 26 | 5.2 | 24 11:13:30 |
| `raw/tc5_fine_01.json` | `tests4.py` | graphics processor | 8 | 6.1 | 24 11:13:38 |
| `raw/tc_linear.json` | `tests4.py` | processor |  |  | 24 11:19:32 |
| `result3_second.json` | `drive4.py` | processor | 8 sets |  | 24 12:27:05 |
| `rows/c2_ACC-40_01.json` | `c2_state.py` | graphics processor | 96 | 98 | 24 19:12:32 |
| `rows/c2_ACC-40_02.json` | `c2_state.py` | graphics processor | 96 | 98 | 24 19:14:10 |
| `rows/c2_ACC-40_03.json` | `c2_state.py` | graphics processor | 96 | 98 | 24 19:15:49 |
| `rows/c2_ACC-40_04.json` | `c2_state.py` | graphics processor | 96 | 98 | 24 19:17:27 |
| `rows/c2_ACC-40_05.json` | `c2_state.py` | graphics processor | 20 | 129 | 24 19:19:36 |
| `rows/c2_ACC-85_01.json` | `c2_state.py` | graphics processor | 96 | 98 | 24 12:49:47 |
| `rows/c2_ACC-85_02.json` | `c2_state.py` | graphics processor | 96 | 98 | 24 12:51:26 |
| `rows/c2_ACC-85_03.json` | `c2_state.py` | graphics processor | 96 | 98 | 24 17:50:23 |
| `rows/c2_ACC-85_04.json` | `c2_state.py` | graphics processor | 96 | 98 | 24 17:52:02 |
| `rows/c2_ACC-85_05.json` | `c2_state.py` | graphics processor | 20 | 130 | 24 17:54:12 |
| `rows/c2_Q1-40_01.json` | `c2_analogue.py` | graphics processor | 200 | 131 | 24 19:33:30 |
| `rows/c2_Q1-85_01.json` | `c2_analogue.py` | graphics processor | 200 | 131 | 24 19:31:18 |
| `rows/c2_Q2-40_01.json` | `c2_analogue.py` | graphics processor | 272 | 174 | 24 18:56:00 |
| `rows/c2_Q2-40_02.json` | `c2_analogue.py` | graphics processor | 272 | 175 | 24 18:58:59 |
| `rows/c2_Q2-40_03.json` | `c2_analogue.py` | graphics processor | 272 | 176 | 24 19:01:58 |
| `rows/c2_Q2-40_04.json` | `c2_analogue.py` | graphics processor | 272 | 176 | 24 19:04:57 |
| `rows/c2_Q2-40_05.json` | `c2_analogue.py` | graphics processor | 272 | 174 | 24 19:08:37 |
| `rows/c2_Q2-40_06.json` | `c2_analogue.py` | graphics processor | 200 | 131 | 24 19:10:51 |
| `rows/c2_Q2-85_01.json` | `c2_analogue.py` | graphics processor | 272 | 175 | 24 18:22:04 |
| `rows/c2_Q2-85_02.json` | `c2_analogue.py` | graphics processor | 272 | 174 | 24 18:35:26 |
| `rows/c2_Q2-85_03.json` | `c2_analogue.py` | graphics processor | 272 | 175 | 24 18:38:24 |
| `rows/c2_Q2-85_04.json` | `c2_analogue.py` | graphics processor | 272 | 175 | 24 18:41:23 |
| `rows/c2_Q2-85_05.json` | `c2_analogue.py` | graphics processor | 272 | 175 | 24 18:44:22 |
| `rows/c2_Q2-85_06.json` | `c2_analogue.py` | graphics processor | 200 | 132 | 24 18:46:36 |
| `rows/c2_Q3-40_01.json` | `c2_analogue.py` | graphics processor | 272 | 175 | 24 18:14:59 |
| `rows/c2_Q3-40_02.json` | `c2_analogue.py` | graphics processor | 272 | 175 | 24 18:17:57 |
| `rows/c2_Q3-40_03.json` | `c2_analogue.py` | graphics processor | 80 | 66 | 24 18:19:05 |
| `rows/c2_Q3-85_01.json` | `c2_analogue.py` | graphics processor | 272 | 174 | 24 12:41:11 |
| `rows/c2_Q3-85_02.json` | `c2_analogue.py` | graphics processor | 272 | 174 | 24 12:44:08 |
| `rows/c2_Q3-85_03.json` | `c2_analogue.py` | graphics processor | 80 | 65 | 24 12:45:15 |
| `rows/c2_Q3G-40_01.json` | `c2_analogue.py` | graphics processor | 54 | 43 | 24 19:35:32 |
| `rows/c2_Q3G-85_01.json` | `c2_analogue.py` | graphics processor | 54 | 44 | 24 19:34:15 |
| `rows/c2_Q3S-40_01.json` | `c2_analogue.py` | graphics processor | 156 | 110 | 24 19:39:16 |
| `rows/c2_Q3S-85_01.json` | `c2_analogue.py` | graphics processor | 156 | 110 | 24 19:37:24 |
| `rows/c2_SER-40_01.json` | `c2_state.py` | graphics processor | 192 | 132 | 24 19:22:26 |
| `rows/c2_SER-40_02.json` | `c2_state.py` | graphics processor | 192 | 132 | 24 19:24:38 |
| `rows/c2_SER-40_03.json` | `c2_state.py` | graphics processor | 192 | 132 | 24 19:26:51 |
| `rows/c2_SER-40_04.json` | `c2_state.py` | graphics processor | 192 | 132 | 24 19:29:03 |
| `rows/c2_SER-85_01.json` | `c2_state.py` | graphics processor | 192 | 132 | 24 17:56:25 |
| `rows/c2_SER-85_02.json` | `c2_state.py` | graphics processor | 192 | 132 | 24 17:58:38 |
| `rows/c2_SER-85_03.json` | `c2_state.py` | graphics processor | 192 | 132 | 24 18:00:51 |
| `rows/c2_SER-85_04.json` | `c2_state.py` | graphics processor | 192 | 132 | 24 18:11:59 |
| `rows/c2_choice_ACC-40.json` | `c2_state.py` | processor |  |  | 24 12:46:53 |
| `rows/c2_choice_ACC-85.json` | `c2_state.py` | processor |  |  | 24 12:46:52 |
| `rows/c2_choice_SER-40.json` | `c2_state.py` | processor |  |  | 24 12:46:53 |
| `rows/c2_choice_SER-85.json` | `c2_state.py` | processor |  |  | 24 12:46:53 |
| `rows/c2_loop_ACC-40_01.json` | `c2_state.py` | graphics processor | 8 | 23 | 24 12:47:38 |
| `rows/c2_loop_ACC-85_01.json` | `c2_state.py` | graphics processor | 8 | 23 | 24 12:47:38 |
| `rows/c2_loop_SER-40_01.json` | `c2_state.py` | graphics processor | 12 | 15 | 24 12:48:09 |
| `rows/c2_loop_SER-85_01.json` | `c2_state.py` | graphics processor | 12 | 15 | 24 12:48:09 |
| `rows/c2_plain_ACC-40_01.json` | `c2_state.py` | graphics processor | 8 | 21 | 24 12:47:38 |
| `rows/c2_plain_ACC-85_01.json` | `c2_state.py` | graphics processor | 8 | 21 | 24 12:47:38 |
| `rows/c2_plain_SER-40_01.json` | `c2_state.py` | graphics processor | 12 | 15 | 24 12:48:09 |
| `rows/c2_plain_SER-85_01.json` | `c2_state.py` | graphics processor | 12 | 15 | 24 12:48:09 |
| `rows/c2_replay_ACC-40_01.json` | `c2_state.py` | graphics processor | 16 | 32 | 24 19:39:50 |
| `rows/c2_replay_ACC-85_01.json` | `c2_state.py` | graphics processor | 16 | 32 | 24 19:39:50 |
| `rows/c2_replay_SER-40_01.json` | `c2_state.py` | graphics processor | 15 | 22 | 24 19:40:13 |
| `rows/c2_replay_SER-85_01.json` | `c2_state.py` | graphics processor | 15 | 22 | 24 19:40:13 |
| `rows/c2_table_A85S_01.json` | `c2_tables.py` | graphics processor | 164 | 13 | 24 12:34:08 |
| `rows/c2_table_A85_01.json` | `c2_tables.py` | graphics processor | 246 | 21 | 24 12:33:54 |
| `rows/c2_tune_ACC-40_01.json` | `c2_state.py` | graphics processor | 32 | 95 | 24 12:46:52 |
| `rows/c2_tune_ACC-85_01.json` | `c2_state.py` | graphics processor | 32 | 95 | 24 12:46:52 |
| `rows/c2_tune_SER-40_01.json` | `c2_state.py` | graphics processor | 48 | 95 | 24 12:46:52 |
| `rows/c2_tune_SER-85_01.json` | `c2_state.py` | graphics processor | 48 | 95 | 24 12:46:52 |
| `rows/c2_zero_01.json` | `c2_analogue.py` | graphics processor | 16 | 29 | 24 12:38:14 |
| `rows/choice_G3-40.json` | `drive4.py` | processor |  |  | 24 11:29:38 |
| `rows/choice_G3-85.json` | `drive4.py` | processor |  |  | 24 11:15:29 |
| `rows/choice_G7-40.json` | `drive4.py` | processor |  |  | 24 11:55:23 |
| `rows/choice_G7-85.json` | `drive4.py` | processor |  |  | 24 11:40:30 |
| `rows/choice_HS-40.json` | `drive4.py` | processor |  |  | 24 12:20:42 |
| `rows/choice_HS-85.json` | `drive4.py` | processor |  |  | 24 12:06:23 |
| `rows/ref_01.json` | `drive4.py` | graphics processor | 32 | 30 | 24 11:14:50 |
| `rows/test_G3-40_01.json` | `drive4.py` | graphics processor | 272 | 174 | 24 11:32:34 |
| `rows/test_G3-40_02.json` | `drive4.py` | graphics processor | 272 | 174 | 24 11:35:30 |
| `rows/test_G3-40_03.json` | `drive4.py` | graphics processor | 224 | 152 | 24 11:39:16 |
| `rows/test_G3-85_01.json` | `drive4.py` | graphics processor | 272 | 174 | 24 11:18:27 |
| `rows/test_G3-85_02.json` | `drive4.py` | graphics processor | 272 | 174 | 24 11:21:25 |
| `rows/test_G3-85_03.json` | `drive4.py` | graphics processor | 224 | 152 | 24 11:23:59 |
| `rows/test_G7-40_01.json` | `drive4.py` | graphics processor | 272 | 174 | 24 11:58:19 |
| `rows/test_G7-40_02.json` | `drive4.py` | graphics processor | 272 | 174 | 24 12:01:14 |
| `rows/test_G7-40_03.json` | `drive4.py` | graphics processor | 272 | 174 | 24 12:04:10 |
| `rows/test_G7-40_04.json` | `drive4.py` | graphics processor | 80 | 65 | 24 12:05:15 |
| `rows/test_G7-85_01.json` | `drive4.py` | graphics processor | 272 | 174 | 24 11:43:26 |
| `rows/test_G7-85_02.json` | `drive4.py` | graphics processor | 272 | 174 | 24 11:46:23 |
| `rows/test_G7-85_03.json` | `drive4.py` | graphics processor | 272 | 174 | 24 11:49:20 |
| `rows/test_G7-85_04.json` | `drive4.py` | graphics processor | 80 | 65 | 24 11:50:26 |
| `rows/test_HS-40_01.json` | `drive4.py` | graphics processor | 256 | 176 | 24 12:23:41 |
| `rows/test_HS-85_01.json` | `drive4.py` | graphics processor | 256 | 176 | 24 12:19:33 |
| `rows/tune_G3-40_01.json` | `drive4.py` | graphics processor | 48 | 36 | 24 11:29:38 |
| `rows/tune_G3-85_01.json` | `drive4.py` | graphics processor | 48 | 37 | 24 11:15:29 |
| `rows/tune_G7-40_01.json` | `drive4.py` | graphics processor | 112 | 73 | 24 11:55:23 |
| `rows/tune_G7-85_01.json` | `drive4.py` | graphics processor | 112 | 72 | 24 11:40:30 |
| `rows/tune_HS-40_01.json` | `drive4.py` | graphics processor | 96 | 66 | 24 12:20:41 |
| `rows/tune_HS-85_01.json` | `drive4.py` | graphics processor | 96 | 66 | 24 12:06:23 |
| `tests4.json` | `tests4.py` | both |  |  | 24 11:29:03 |

### `model3/design`: the design program: strip-read arm, tables of the analogue unit, predictions, limits of one read (lane C)

Round 3, before the two codes ran. Results stored between 24 December, 09:24 and 24 December, 10:52. A stem that ends in `_a`, `_85` or `_40` is an argument of the program; the rows of the predictions were run on 100 cells per half.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `analogue_reference.json` | `d2_write.py` | processor |  |  | 24 09:56:42 |
| `d0_check.json` | `d0_check.py` | processor |  | ~19 | 24 09:24:29 |
| `d1_coarse.json` | `d1_confirm.py` | processor |  | 241 | 24 09:57:42 |
| `d1_confirm.json` | `d1_confirm.py` | processor |  | 733 | 24 09:53:11 |
| `d1_pairs_40.json` | `d1_pairs.py` | processor |  | 834 | 24 09:40:13 |
| `d1_pairs_85.json` | `d1_pairs.py` | processor |  | 839 | 24 09:40:18 |
| `d1_why.log` | `d1_why.py` | processor |  | ~24 | 24 09:52:06 |
| `d1_write.log` | `d1_write.py` | processor |  |  | 24 09:57:50 |
| `d2_tables_40.log` | `d2_tables.py` | processor |  | ~392 | 24 09:55:39 |
| `d2_tables_85.log` | `d2_tables.py` | processor |  | ~474 | 24 09:48:52 |
| `d2_write.log` | `d2_write.py` | processor |  |  | 24 09:56:42 |
| `d3_acc_a.json` | `d3_loop.py` | processor |  | ~393 | 24 10:29:39 |
| `d3_ana_85_read.json` | `d3_ana.py` | processor |  |  | 24 10:23:08 |
| `d3_ana_read.json` | `d3_read.py` | processor |  |  | 24 10:37:30 |
| `d3_early.log` | `d3_early.py` | processor |  |  | 24 09:58:18 |
| `d3_hold96.json` | `d3_loop.py` | processor |  | ~590 | 24 10:48:59 |
| `d3_modes.log` | `d3_modes.py` | processor |  | ~357 | 24 10:35:47 |
| `d3_modes_read.json` | `d3_modes.py` | processor |  |  | 24 10:35:53 |
| `d3_pool.npz`, `.log` | `d3_rows.py` | processor |  |  | 24 10:21:41 |
| `d3_pool_read.json` | `d3_pool.py` | processor |  |  | 24 10:22:31 |
| `d3_ser_a.json` | `d3_loop.py` | processor |  | ~456 | 24 10:34:34 |
| `d3_strip_read.json` | `d3_read.py` | processor |  |  | 24 10:42:42 |
| `d3_strip_write.log` | `d3_strip_write.py` | processor |  |  | 24 10:43:21 |
| `d3_write.log` | `d3_write.py` | processor |  |  | 24 10:38:28 |
| `d4_limits.log` | `d4_limits.py` | processor |  |  | 24 10:43:03 |
| `d5_circuits.log` | `d5_circuits.py` | processor |  |  | 24 10:48:50 |
| `d5_write.log` | `d5_write.py` | processor |  |  | 24 10:52:03 |
| `end_checks_3.log` | `end_checks.py` | processor |  |  | 24 10:52:26 |
| `improvement.json` | `d5_write.py` | processor |  |  | 24 10:52:03 |
| `lin3.log` | `lin3.py` | processor |  | ~6 | 24 09:30:59 |
| `one_read_limits.json` | `d4_limits.py` | processor |  |  | 24 10:43:03 |
| `predictions3.json` | `d3_write.py` | processor | 12 sets |  | 24 10:38:28 |
| `predictions3_early.json` | `d3_write.py` | processor | 12 sets |  | 24 09:58:18 |
| `predictions3_strip.json` | `d3_strip_write.py` | processor |  |  | 24 10:43:21 |
| `strip_choice.json` | `d1_write.py` | processor |  |  | 24 09:57:50 |
| `t_counts_read.json` | `d3_read.py` | processor |  |  | 24 10:41:10 |
| `t_leap_100.log` | `t_leap.py` | processor |  | ~44 | 24 09:58:01 |
| `t_loop_noisy_stage.json` | `d3_loop.py` | processor |  | ~214 | 24 10:38:33 |
| `t_noise.log` | `t_noise.py` | processor |  | ~207 | 24 10:26:41 |
| `t_pool200.log` | `t_pool200.py` | processor |  | ~332 | 24 10:50:56 |

### `model3/physics`: the kinetic check: levels between the bits, strip-read arm, field of the strip, reader, outer components

Round 3, two subagents, one after the other. Results stored between 24 December, 06:03 and 24 December, 19:19. Every run of `r1.py` writes its settings into its result file. The runs stood in chains on 24 December, 12:16 to 12:49 and 17:48 to 19:19. The copies of round 2's results keep their times.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `endcheck2.out` | check of the packages by their hash lists, command typed by hand | processor |  |  | 24 19:19:51 |
| `hashes_when_ended.txt` | hash list (command typed by hand) | processor |  |  | 24 19:19:42 |
| `lane2.log` | `lane2.py` | processor |  |  | 24 18:35:39 |
| `levA_076_40_p1.json` | `r1.py` | processor | 27 | 582 | 24 19:11:38 |
| `levA_076_85_p1.json` | `r1.py` | processor | 27 | 595 | 24 19:05:40 |
| `levB_076_40_p1.json` | `r1.py` | processor | 27 | 462 | 24 19:19:28 |
| `levB_076_85_p1.json` | `r1.py` | processor | 27 | 577 | 24 19:15:24 |
| `lev_076_40_iso.json`, `.out` | `r1.py` | processor | 9 | 180 | 24 12:40:55 |
| `lev_076_40_p0.json`, `.out` | `r1.py` | processor | 9 | 219 | 24 18:21:52 |
| `lev_076_40_p1.json`, `.out` | `r1.py` | processor | 27 | 540 | 24 12:34:33 |
| `lev_076_40_p1_fine.json` | `r1.py` | processor | 5 | 291 | 24 18:33:40 |
| `lev_076_40_p1_tenth.json`, `.out` | `r1.py` | processor | 18 | 392 | 24 18:14:37 |
| `lev_076_85_iso.json`, `.out` | `r1.py` | processor | 9 | 189 | 24 12:37:49 |
| `lev_076_85_p0.json`, `.out` | `r1.py` | processor | 9 | 202 | 24 18:18:05 |
| `lev_076_85_p1.json`, `.out` | `r1.py` | processor | 27 | 507 | 24 12:25:27 |
| `lev_076_85_p1_fine.json` | `r1.py` | processor | 5 | 280 | 24 18:28:43 |
| `lev_076_85_p1_tenth.json`, `.out` | `r1.py` | processor | 18 | 374 | 24 18:07:59 |
| `levs_076_40_p1.json`, `.out` | `r1.py` | processor | 9 | 185 | 24 18:01:39 |
| `levs_076_85_p1.json`, `.out` | `r1.py` | processor | 9 | 179 | 24 17:58:29 |
| `outer_components3.json` | `p4_components2.py` | processor |  |  | 24 19:19:47 |
| `outer_components3_base.json` | `p4_components.py` (started by `p4_components2.py`) | processor |  |  | 24 19:19:47 |
| `p1_ladder.json`, `.out` | `p1_ladder.py` | processor |  |  | 24 19:19:45 |
| `p1_levels.json`, `.out` | `p1_levels.py` | processor |  |  | 24 12:41:48 |
| `p1_memory.json`, `.out` | `p1_memory.py` | processor | 4 | ~518 | 24 18:49:51 |
| `p1_more.json` | `p1_more.py` | processor |  |  | 24 12:50:41 |
| `p1_more2.json`, `.out` | `p1_more2.py` | processor |  |  | 24 19:19:45 |
| `p1_steady.json`, `.out` | `p1_steady.py` | processor | 6 | ~283 | 24 18:55:37 |
| `p1_tnoise.json`, `.out` | `p1_tnoise.py` | processor | 4 |  | 24 18:20:23 |
| `p2_field.json`, `.out` | `p2_field.py` | processor | 56 | ~3 | 24 12:18:56 |
| `p2_float_40.json`, `.out` | `p2_float.py` | processor |  | ~1435 | 24 18:34:08 |
| `p2_float_85.json`, `.out` | `p2_float.py` | processor |  | ~1318 | 24 18:10:07 |
| `p2_line.json` | `p2_line.py` | processor | 128 |  | 24 12:34:53 |
| `p2_numbers.json`, `.out` | `p2_numbers.py` | processor | 48 |  | 24 12:40:49 |
| `p2_pairs_40.json` | `p2_pairs.py` | processor |  | ~714 | 24 19:01:49 |
| `p2_pairs_85.json` | `p2_pairs.py` | processor |  | ~677 | 24 18:50:48 |
| `p2_slow.json`, `.out` | `p2_slow.py` | processor | 8 |  | 24 17:59:54 |
| `p2_stage.json`, `.out` | `p2_stage.py` | processor | 16 |  | 24 12:51:12 |
| `p3_band.json`, `.out` | `p3_band.py` | processor | 24 |  | 24 12:37:43 |
| `p3_budget.json`, `.out` | `p3_budget.py` | processor | 60 |  | 24 19:19:46 |
| `p3_constant.json`, `.out` | `p3_constant.py` | processor | 30 |  | 24 12:44:22 |
| `p3_constant2.json`, `.out` | `p3_constant2.py` | processor | 30 |  | 24 18:08:34 |
| `p3_converter.json`, `.out` | `p3_converter.py` | processor | 53 |  | 24 12:46:15 |
| `p3_drift.json`, `.out` | `p3_drift.py` | processor |  |  | 24 12:50:13 |
| `p3_drift2.json`, `.out` | `p3_drift2.py` | processor |  |  | 24 19:19:46 |
| `p3_reader.json`, `.out` | `p3_reader.py` | processor |  |  | 24 12:42:45 |
| `p4_components.out` | `p4_components.py` | processor |  |  | 24 12:43:26 |
| `p4_components2.out` | `p4_components2.py` | processor |  |  | 24 19:19:47 |
| `p4_line.json`, `.out` | `p4_line.py` | processor | 96 |  | 24 18:00:44 |
| `p4_line_single.json` | `p4_line_single.py` | processor | 36 |  | 24 18:02:43 |
| `rep_a85_076_85_p1.json`, `.out` | `r1.py` | processor | 2 | 35 | 24 17:48:44 |
| `round2_outer_components.json` | copy of a result of round 2 (model2/physics) | processor |  |  | 24 06:33:09 |
| `round2_q3_ft.json` | copy of a result of round 2 (model2/physics) | processor |  |  | 24 06:27:09 |
| `round2_q5_strip.json` | copy of a result of round 2 (model2/physics) | processor | 20 |  | 24 06:03:37 |
| `runs_a85_076_40_p1.json`, `.out` | `r1.py` | processor | 6 | 118 | 24 12:25:43 |
| `runs_a85_076_85_p1.json`, `.out` | `r1.py` | processor | 6 | 110 | 24 12:16:21 |
| `runs_a85_100_40_p1.json`, `.out` | `r1.py` | processor | 2 | 58 | 24 18:23:57 |
| `runs_a85_100_85_p1.json`, `.out` | `r1.py` | processor | 2 | 56 | 24 18:22:54 |
| `runs_a85s_068_40_p1.json`, `.out` | `r1.py` | processor | 2 | 32 | 24 18:39:26 |
| `runs_a85s_072_40_p1.json`, `.out` | `r1.py` | processor | 2 | 34 | 24 18:38:49 |
| `runs_a85s_072_85_p1.json`, `.out` | `r1.py` | processor | 2 | 32 | 24 18:38:11 |
| `runs_a85s_076_40_iso.json`, `.out` | `r1.py` | processor | 2 | 38 | 24 12:43:13 |
| `runs_a85s_076_40_p0.json`, `.out` | `r1.py` | processor | 6 | 124 | 24 12:30:09 |
| `runs_a85s_076_40_p1.json`, `.out` | `r1.py` | processor | 6 | 114 | 24 12:18:53 |
| `runs_a85s_076_40_p1_rare.json`, `.out` | `r1.py` | processor | 6 | 127 | 24 18:41:07 |
| `runs_a85s_076_40_p1_slow.json`, `.out` | `r1.py` | processor | 4 | 80 | 24 18:37:04 |
| `runs_a85s_076_40_p1_strip60.json`, `.out` | `r1.py` | processor | 6 | 140 | 24 12:35:04 |
| `runs_a85s_076_40_p1_tenth.json`, `.out` | `r1.py` | processor | 18 | 396 | 24 17:55:24 |
| `runs_a85s_076_85_iso.json`, `.out` | `r1.py` | processor | 2 | 39 | 24 12:42:31 |
| `runs_a85s_076_85_p0.json`, `.out` | `r1.py` | processor | 6 | 118 | 24 12:28:00 |
| `runs_a85s_076_85_p1.json`, `.out` | `r1.py` | processor | 6 | 110 | 24 12:16:22 |
| `runs_a85s_076_85_p1_rare.json`, `.out` | `r1.py` | processor | 6 | 107 | 24 18:38:56 |
| `runs_a85s_076_85_p1_slow.json`, `.out` | `r1.py` | processor | 4 | 85 | 24 18:35:39 |
| `runs_a85s_076_85_p1_strip60.json`, `.out` | `r1.py` | processor | 6 | 144 | 24 12:32:37 |
| `runs_a85s_076_85_p1_tenth.json`, `.out` | `r1.py` | processor | 18 | 364 | 24 12:49:22 |
| `runs_a85s_080_85_p1.json`, `.out` | `r1.py` | processor | 2 | 36 | 24 18:37:35 |
| `runs_a85s_082_40_iso.json`, `.out` | `r1.py` | processor | 2 | 42 | 24 18:36:50 |
| `runs_a85s_086_85_iso.json`, `.out` | `r1.py` | processor | 2 | 43 | 24 18:36:02 |
| `runs_a85s_100_40_p1.json`, `.out` | `r1.py` | processor | 6 | 138 | 24 12:23:40 |
| `runs_a85s_100_85_p1.json`, `.out` | `r1.py` | processor | 6 | 137 | 24 12:21:18 |
| `t_cooling.json`, `.out` | `t_cooling.py` | processor |  | ~36 | 24 18:57:39 |
| `t_field_grid.json`, `.out` | `t_field_grid.py` | processor | 3 | ~8 | 24 18:23:22 |
| `t_float_lin.json`, `.out` | `t_float_lin.py` | processor |  | ~87 | 24 18:35:14 |
| `t_float_lin_part1.json` | `t_float_lin.py` | processor |  |  | 24 18:10:13 |
| `t_line.out` | `t_line.py` | processor |  |  | 24 18:30:04 |

### `model3/recount_first`: blind recount of the first code

Round 3, after lane A. Results stored between 24 December, 19:10 and 24 December, 20:30.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `check_rows3.log` | `check_rows3.py` | processor |  | ~19 | 24 19:16:47 |
| `compare3.json`, `.log` | `compare3.py` | processor |  |  | 24 19:55:53 |
| `compare3b.log` | `compare3b.py` | processor |  |  | 24 19:56:07 |
| `coverage3.log` | `coverage3.py` | processor |  |  | 24 19:13:42 |
| `coverage3b.log` | `coverage3b.py` | processor |  |  | 24 19:55:53 |
| `cuts3.log` | `cuts3.py` | processor |  |  | 24 19:43:20 |
| `end3.json`, `.log` | `end3.py` | processor |  |  | 24 20:30:13 |
| `every_row3.json`, `.log` | `every_row3.py` | processor |  |  | 24 19:24:54 |
| `noise3.json`, `.log` | `noise3.py` | processor | 68 |  | 24 19:44:58 |
| `noise_rest3.json`, `.log` | `noise_rest3.py` | processor | 12 |  | 24 19:44:35 |
| `own3_grid.json`, `.log` | `own3_grid.py` | processor | 18 | ~516 | 24 20:29:09 |
| `own3_nf_A85S_214.json` | `own3_nf.py` | processor | 22 | ~73 | 24 19:52:38 |
| `own3_nf_A85_214.json` | `own3_nf.py` | processor | 12 | ~70 | 24 20:04:25 |
| `own3_noise_A85S.json`, `.log` | `own3_noise.py` | processor | 4 | ~969 | 24 20:21:13 |
| `pairs3.log` | `pairs3.py` | processor |  |  | 24 19:26:13 |
| `reader_plain3.log` | `reader_plain3.py` | processor |  |  | 24 19:11:01 |
| `recount3_first.json` | `recount3.py` | processor | 12 sets |  | 24 19:10:57 |
| `rerun3_held.json`, `.log` | `rerun3_held.py` | processor | 4 | ~127 | 24 20:24:51 |
| `rerun3_list.json` | `rerun3.py` | processor | 83 | ~226 | 24 19:34:24 |
| `rerun3_long_17.json` | `rerun3.py` | processor | 34 | ~305 | 24 19:51:48 |
| `rerun3_long_25.json` | `rerun3.py` | processor | 6 | ~170 | 24 19:54:44 |
| `rerun3_long_97.json` | `rerun3.py` | processor | 4 | ~461 | 24 20:02:31 |
| `rerun3_short_0.json` | `rerun3.py` | processor | 159 | ~208 | 24 19:27:53 |
| `rerun3_short_1.json` | `rerun3.py` | processor | 159 | ~205 | 24 19:27:49 |
| `rerun3_wrong.log` | `rerun3.py` | processor |  |  | 24 19:35:53 |
| `rerun3_wrong2.log` | `rerun3.py` | processor |  |  | 24 19:42:08 |
| `schema3.log` | `schema3.py` | processor |  |  | 24 19:54:10 |
| `tables3.log` | `tables3.py` | processor |  |  | 24 19:24:33 |
| `tables3b.log` | `tables3b.py` | processor |  |  | 24 20:30:05 |
| `test_reader3.log` | `test_reader3.py` | processor |  |  | 24 19:10:35 |

### `model3/recount_second`: blind recount of the second code

Round 3, after lane B. Results stored between 24 December, 19:52 and 24 December, 20:47.

| result | program | device | rows | run time (s) | stored |
|---|---|---|---|---|---|
| `check_rows3.json`, `.log` | `check_rows3.py` | processor | 49 | ~9 | 24 20:01:55 |
| `check_text3.log` | `check_text3.py` | processor |  |  | 24 20:11:10 |
| `compare3.json`, `.log` | `compare3.py` | processor |  |  | 24 19:57:15 |
| `compare3_rest.json`, `.log` | `compare3_rest.py` | processor |  |  | 24 19:59:22 |
| `end_checks3.log` | `end_checks3.py` | processor |  |  | 24 20:47:09 |
| `make_corrected3.log` | `make_corrected3.py` | processor |  |  | 24 20:13:51 |
| `make_recount3.log` | `make_recount3.py` | processor |  |  | 24 19:56:06 |
| `mean_shift3.json`, `.log` | `own_model3b.py` | processor | 24 |  | 24 20:42:46 |
| `noise3.json`, `.log` | `noise3.py` | processor |  |  | 24 20:41:37 |
| `own3_A85S_0.40.log` | `own_model3.py` | processor |  | ~302 | 24 20:28:20 |
| `own3_A85S_0.40_2.json` | `own_model3.py` | processor | 22 |  | 24 20:28:20 |
| `own3_A85S_0.85.log` | `own_model3.py` | processor |  | ~339 | 24 20:23:15 |
| `own3_A85S_0.85_2.json` | `own_model3.py` | processor | 22 |  | 24 20:23:15 |
| `own3_A85_0.40_2.json` | `own_model3.py` | processor | 18 |  | 24 20:17:33 |
| `own3_A85_0.85_2.json` | `own_model3.py` | processor | 18 |  | 24 20:12:27 |
| `own3_A85_0.85_6_nonoise.json` | `own_model3.py` | processor | 9 |  | 24 20:06:32 |
| `own3b.json` | `own_model3b.py` | processor | 16 | ~444 | 24 20:39:40 |
| `own3b_A85S.json`, `.log` | `own_model3b.py` | processor | 12 | ~334 | 24 20:41:29 |
| `part_analogue.json` | `recount3_analogue.py` | processor |  |  | 24 19:55:36 |
| `part_ladder.json` | `recount3_ladder.py` | processor | 12 sets |  | 24 19:54:07 |
| `prove_labels3.json`, `.log` | `prove_labels3.py` | processor |  |  | 24 20:03:22 |
| `recount3_analogue.log` | `recount3_analogue.py` | processor |  |  | 24 19:55:36 |
| `recount3_ladder.log` | `recount3_ladder.py` | processor |  |  | 24 19:54:07 |
| `recount3_second.json` | `make_recount3.py` | processor | 12 sets |  | 24 19:56:06 |
| `recount3_second_corrected.json` | `make_corrected3.py` | processor | 12 sets |  | 24 20:13:51 |
| `rerun3_A85.json`, `.log` | `rerun3.py` | processor | 80 | ~664 | 24 20:23:35 |
| `rerun3_A85S.json`, `.log` | `rerun3.py` | processor | 44 | ~426 | 24 20:30:49 |
| `rerun3_read.json`, `.log` | `rerun3_read.py` | processor |  |  | 24 20:34:55 |
| `rerun3_test.json` | `rerun3.py` | processor | 14 | ~365 | 24 20:11:28 |
| `test_compare3.log` | `test_compare3.py` | processor |  |  | 24 20:46:39 |
| `test_planted3.log` | `test_planted3.py` | processor |  |  | 24 20:16:54 |
| `test_reader3.log` | `test_reader3.py` | processor |  |  | 24 19:52:17 |

## 5. Made for the package, and a run that was not planned, 25 December 2026

### `recount/`: the recount of the package, and tools for a reader

Written by the AI subagent that made the documents of the package (Claude Opus 5.6). `recount.py` is built on the readers of the blind recounts (sections 1 to 4) and is itself not blind: that subagent knew the counts.

| result | program | device | what | run time (s) | stored |
|---|---|---|---|---|---|
| `recount.json`, `recount.log` | `recount.py` | processor | every count, F, margin, wave, speed and density of seven parts, from the stored rows of both codes | 13 | 25 |
| `paper_values.json` | a script of the builder, from the text of the paper | processor | 18 tables of the paper as printed, cell by cell |  | 25 |
| `compare_recount.log` | `compare_recount.py` | processor | the recount beside both codes' own result files and beside the paper | 1 | 25 |

`rerun_row.py` and `compare_json.py` store nothing; `README.md` gives what they printed.

### `figures/`: the programs and data of the paper's figures

Written and run by the subagents that made and revised the figures (Claude Opus 5.6), 24 and 25 December 2026. What reads which stored file, and how the pictures are made again, stands in `figures/README.md`.

### `model2/edge_check/`: the final arm with other widths of the gate edges, a run that was not planned

Not part of the study. Run on 25 December 2026 by a subagent that checked the facts of the paper's first draft (Claude Opus 5.6; fact checker C in the paper's Appendix D.7), against its role, which allowed no model run. It used the design program of `model2/design/` as it is and changed one number in memory. There was no plan and no stored prediction, and no second program has repeated the run. The paper names it in Appendix A.3. The subagent that put the folder into the package ran it once more from here, with the same program.

| result | program | device | what | run time (s) | stored | run again: start | run time (s) | numbers printed; different |
|---|---|---|---|---|---|---|---|---|
| `edge_check.out` | `edge_check.py` | processor | a weak clock, linear equations: widths of 20, 15, 10, 7.5, 5, 3 and 2 nm on 400, 800 and 1,600 cells per half arm | about 3 | 25 02:05:58 | 25 06:16 | 4 | 140; 0 |
| `edge_check2_200.out` | `edge_check2.py 200 10 5 20` | processor | the nominal clocks, in time: widths of 10, 5 and 20 nm on 200 cells per half arm | 60 | 25 02:08:20 | 25 06:16 | 68 | 36; 0 |
| `edge_check2_400.out` | `edge_check2.py 400 5 10` | processor | the same on 400 cells per half arm, widths of 5 and 10 nm | 96 | 25 02:09:58 | 25 06:17 | 107 | 24; 0 |

`README.md` in that folder says what came out, beside the paper's words.

## 6. Known slips of the orchestrating session's summaries

`contact/RESULT.md` (with `contact/RESULT_PART1.md`, which it replaces), `model/RESULT_ROUND1.md`, `model2/RESULT_ROUND2.md` and `model3/RESULT_ROUND3.md` are what the author was shown after each step. They are in the package as they were, and they are not sources: where one of them differs from a stored result or from a report of the study, the stored result or the report holds. The paper was checked against those and not against the summaries.

The slips below were found by the fact checks of the paper, by the subagents that put the package together, and by a comparison of the tables of the summaries with the recount of the package (`recount/recount.json`): 9 of 486 numbers differ, each by one in its last digit, because a number had been rounded twice. A slip that nobody has found is not in the list. "a; b": first code; second code. Lines are counted in the file as it is here.

**Last digits**

| summary | line | it says | right (stored value) | stored in |
|---|---|---|---|---|
| `contact/RESULT.md` | 39 | F of the second code with drift, 57.2 ohm um: 3.6 | 3.5 (3.5490) as the smallest of SUM, CARRY and OR; the paper's Tables 1 and B1 give the smaller one of SUM and CARRY, 3.6 (3.5514) | `contact/second2/result_second.json`, `sets[9].test[0].F.OR` |
| `contact/RESULT.md` | 41 | F of the second code with drift, 65 ohm um: 3.5 | 3.4 (3.4476) | the same file, `sets[11].test[0].F.SUM` |
| `contact/RESULT.md` | 42 | F of the second code without drift, 100 ohm um: 2.7 | 2.6 (2.6471) | the same file, `sets[4].test[0].F.SUM` |
| `contact/RESULT.md` | 43 | F of the first code without drift, 150 ohm um: 2.1 | 2.0 (2.0473) | `contact/first2/result_first.json`, `sets[5].test[0].F.CARRY` |
| `contact/RESULT.md` | 54 | F of the first code without drift, 150 ohm um, a quarter of the noise: 9.0 | 8.9 (8.9463) | the same file, `sets[5].test[3].F.CARRY` |
| `model/RESULT_ROUND1.md` | 10, 25, 68; also `model2/RESULT_ROUND2.md`, 9 | F of the first new arm (MC2) in the first code: 14.3 | 14.2 (14.2495) | `model/first/result2_first.json`, `sets[6].test[0].F.CARRY` |
| `model/RESULT_ROUND1.md` | 26, 29 | wave for unequal bits of the same arm with stronger levels (MC1) in the second code: 0.407 | 0.406 (0.40647) | `model/second/result_second.json`, `sets[5].clocks[2].wave_unequal` |
| `model2/RESULT_ROUND2.md` | 27 | wave of the first new arm at 0.40 ps in the first code: 0.256 | 0.255 (0.25550) | `model2/first/result_first.json`, `sets[6].clocks[3].wave_unequal` |
| `model3/RESULT_ROUND3.md` | 60 | width of the comparator at twice the noise and 0.85 ps in the second code: 0.043 | 0.042 (0.04246) | `model3/second/c2_result3_second.json`, `analogue.Q1[2].width_std_u_minus_x` |

**Statements**

| summary | line | it says | what holds | stored in |
|---|---|---|---|---|
| `contact/RESULT.md` | 10, 16, 33 (head of the table) | the half adder was tested "at Part VI's noise" | The noise is the thermal noise of the cell with that contact. The size of the source noise was raised with the contact so that the far end stays thermal (rule B of the plan): times 1.5441, 2.4488, 3.3878, 4.3920 and 5.3302 at 20, 57.2, 100, 150 and 200 ohm um. With Part VI's own size left as it was (rule A; tuning rows only, without drift) no output was wrong at any clock, and F at the chosen clocks was 9.8; 9.2 at 57.2 ohm um and 9.9; 9.7 at 100 | `contact/PLAN.md`, rules A and B; `contact/common/noise_sizes.json`; the sets with rule `A` in both codes' result files |
| `contact/RESULT.md` | 22 | the counts lie in the ranges that the third program had predicted | All but one: 5 wrong outputs at 100 ohm um in the first code, predicted 7 to 17 | `contact/ref2/predictions.json`; line 76 of the same summary |
| `contact/RESULT.md` | 22, 75 | the prediction was written before any count existed | The subagent that made it had seen no count, by its report. By the times of the files the prediction is from 13:16:27 on 23 December, and the first test rows of the first code are from 13:11:16. The rows of the second code came later (13:24:41) | section 1 of this file, `contact/ref2`, `contact/first2`, `contact/second2` |
| `contact/RESULT.md` | 17 | 65 ohm um is the limit of any metal contact at 353 K | The count of the channels that gives 57.2 at zero temperature gives 63 at 353 K. About 65 is what a perfect contact has in the model's contact law when a 1-THz wave meets it (kinetic program) | `contact/physics/REPORT.md` |
| `model/RESULT_ROUND1.md` | 3 | the round ran from 18:10 on 23 December | It began at 16:22, was cut off by a usage limit at 17:22 and went on from 18:07 | `model/first/REPORT.md`, `model/second/REPORT.md`, `model/mirror/REPORT.md`, first lines |
| `model/RESULT_ROUND1.md` | 13, 56 | Part V's cell has no onset with 20 ohm um in the path (one program) | Both codes found one in round 2 under the model's drift law: pump depths 0.2823; 0.2703. From 57.2 ohm um on there is none | `model2/first/stageB_first.json`, `model2/second/stageB_second.json`, `B2` |
| `model/RESULT_ROUND1.md` | 31 | on finer grids rows of MC1 fail at thermal noise | In the first code (10 of 128 test rows on twice the cells, own random numbers in every cell) and in the design program. The second code's recount ran 16 rows on twice the cells and lost none | `model/first/result2_first.json`, `sets[5].checks_with_other_cells_and_steps`; `model/recount_second/REPORT.md` |
| `model/RESULT_ROUND1.md` | 32 | with contacts of 50 nm the read keeps 15 to 18 % of the bit before | In the second code. In the first code, at its own read end, it is 8 to 12 % | `model/second/REPORT.md`, "Memory between slots"; `model/first/REPORT.md`, section on the read ends |
| `model/RESULT_ROUND1.md` | 68 | the design subagent stored its predictions before it knew a count; F of 13 for MC2 | By the times of the files the predictions for the mirrored arms are from 18:59:35 on 23 December and those for Part VI's cell with 150 ohm um in the path from 20:24:17. Test rows of the first code were stored from 18:49:38 on, and both codes had finished their counts before 20:24. The F of 13 was for the clock 0.165; the codes chose 0.150 and 0.130 | section 2 of this file; `model/mirror/predictions_first.json`, `predictions.json` |
| `model2/RESULT_ROUND2.md` | 39 | the model's law makes the second harmonic 1.7 to 2.8 times too strong, graphene's own law 1.07 to 1.24 times (said beside the final arm) | These factors belong to a test cell: a mirrored arm of Part VI's lengths without levels and without contacts. For the final arm at 0.85 ps, bits 0 / 1: kinetic 0.109 / 0.160, graphene's own law 0.092 / 0.170, the model's law 0.140 / 0.171 | `model2/physics/REPORT.md` |
| `model2/RESULT_ROUND2.md` | 84 | the last row is "the same" cell with the next gate as load, and its rate was not run | It is another cell, made for its load. The first code ran its rate: -0.279 per ps at full voltages, -0.317 at 0.9 of them, -0.899 without the pump. Both codes also have its gain without the pump (0.81; 0.81) and at full voltages (3.48; 3.56 for an input of 0.002) | `model2/first/stageB_first.json`, `B3[6]`; `model2/second/stageB_second.json`, `B3_law_G_loaded` |
| `model2/RESULT_ROUND2.md` | 108 | the stage may add five times the read noise at a gain of 1.0 and eleven times at 1.5 | At 0.85 ps. At 0.40 ps it is three to four times and seven times | `model2/gain/REPORT.md`, `model2/gaincheck/REPORT.md` |
| `model2/RESULT_ROUND2.md` | 119 | the predictions were stored without having seen any count (sentence corrected on 24 December, 22:55) | The corrected sentence holds. The times: predictions 05:12:09 on 24 December; test rows of the first code 04:28 to 05:10, those of the final arm 05:09:43 and 05:10:16; test rows of the second code from 04:53 on, those of the final arm 05:02:28 and 05:05:27 | section 3 of this file |
| `model3/RESULT_ROUND3.md` | 40, 49 | the stage may add noise "as large as the read's", at both noise levels | The noise of the stage has the spread that the read has at thermal noise in all rows. In the rows at twice the noise it is about half the spread of the read | `model3/PLAN3.md`, 2.3 and A6; `model3/first/c2_loop.py`, `Stage` |
| `model3/RESULT_ROUND3.md` | 51 | in the stored state single rows came down to a density of 0.004 to 0.064 | In the loops the two lowest are 0.012 and 0.064, both in the accumulator. The 0.004 belongs to a row of the three-arm gate with the program bit | `model3/second/REPORT_C2.md`, `model3/second/REPORT.md` |
| `model3/RESULT_ROUND3.md` | 61 | sign of the sum: 41 of 1,144 and 4.4 % of the author's earlier study beside the corrected counts of this one | The 41 of 1,144 and the 4.4 % are for uncorrected inputs. Like for like: uncorrected 62; 67 (0.85 ps) and 34; 31 (0.40 ps) of 2,800 here; corrected 26 of 1,144 there | `model3/first/c2_analogue.json`, `model3/second/c2_result3_second.json` (Q2); the numbers of the earlier study: the paper's Table 14, its source is not published |
| `model3/RESULT_ROUND3.md` | 83 | arms on one clock line cost at most 9 % of the margin for three arms | If axis and thresholds are set with all arms on the line. With thresholds from the single arms, the rule of the two codes, three arms lose 14 % at 0.85 ps and 6 % at 0.40 ps | `model3/physics/REPORT.md`, `model3/physics/p4_line_single.json` |
| `model3/RESULT_ROUND3.md` | 101 | on the grids of the sets the wave is 1.4 to 1.8 % too large | In the first code (wall-read arm 1.4 to 1.5 %, strip-read arm 1.8 %). In the second code it is less, 0.6 to 0.7 % for the wall-read arm. Both against the fine-grid values 0.608 and 0.416 | `model2/first/REPORT.md`, section 6; `model2/second/REPORT.md`, test T9; `model3/first/grid4.json` |
| all five | - | the recounts were blind | Three had seen more than a list of rows before their own count: in round 1 that of the second code (axes and thresholds of the first count), in round 2 that of the second code (the code's report, before it worked out onsets, rates and gains; its counts of the half adders were blind), in round 3 that of the first code (that the gates gave no wrong output, and the axes and thresholds of the loops). All their numbers come from their own readers | `model/recount_second/REPORT.md`, `model2/recount_second/REPORT.md`, `model3/recount_first/REPORT.md` |

Beside the summaries: `contact/PLAN.md` gives 12:30 on 23 December as the time of its added part; the file itself is from 11:59.
