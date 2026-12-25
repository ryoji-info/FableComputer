# Provenance of the stored results

For every stored model result of the package: the job, the script, the round, the device, the number of rows, the
number of time steps, the run time and the time of day when the run started. Written on 20 December 2026 by the AI agent
that assembled the package (Claude Opus 5.5), from the result files themselves (fields `device`, `seconds`, `nsteps`,
`job.rows`), the run logs of the study (lines `done ... s, B ...`, `arm rows ...`, `steps ...`, `DONE ...`) and the
study's lists of started processes (`pids.txt` of the first code, the notes `NOTES*.md` of the second code). The logs
and the process lists are not in the package: their lines carry local paths and process numbers; nothing else in them
is left out here. "not recorded" means that the fields and the kinds of lines named above do not give the value.
Eighteen of these values stand elsewhere in the files and logs. The lists `rows` of `grG0`, `grG0b`, `grG1`, `grG1b`,
`grGI`, `grGI400`, `grGIb`, `map/G0grow` and `map/G1grow` hold 12, 22, 12, 22, 14, 4, 18, 289 and 289 rows; the logs of
`d3c_chain`, `d3map_a1_G1`, `d4_nf`, `d4_noisy_a1`, `d4_noisy_a197`, `d56_td`, `matrix_td_G1` and `matrix_td_GI_G0` name
12, 81, 20, 52, 52, 6, 9 and 18; and `matrix_td_G1` ran for 1,143 s. Section 5 was added on 25 December 2026.

Machine: the author's workstation (Windows 11, one NVIDIA graphics processor with 12 GB; Python 3.11.6, numpy 2.4.6,
PyTorch 2.6.0+cu124 at the time this package was made; the logs do not record the versions used on 19 and 20 December
2026). Device "cuda" = the graphics processor, "cpu" = the processor. All runs are double precision (float64).

Dates: round 1 ran on the evening of 19 December 2026 (from about 20:40), round 2 from about 22:13 the same evening,
round 3 from about 23:53 on 19 December into 20 December 2026 (local time, UTC+9). The control of section 4 is not part of the
study; it ran on 20 December 2026 from 07:14 to 08:18, and the test of the source end from 08:40 to 11:41. The runs
of section 5 were made on 23 December 2026. The second code's regression jobs
(`va_circ.py`) and `d1check2.py` (both log through Part V's `va_h_core.py`) write their log times in UTC; they are given here in local time with the logged time beside them.

The first code ran every job on the processor except those marked cuda (in the study round 1 only; its `pids.txt` records the device
of every start). The second code ran its arm jobs of rounds 2 and 3 (`r2_grid.py`, `r3_rows.py`) on the graphics
processor with a CUDA graph (device in each job file `cfg_*.json`); every other engine of the second code (`p6core.py`
`Lin` and `TEngine`, `va_h_core.py` `PEngine` as called by `va_circ.py`, `r3_b1.py`, `r2_q9.py`, `t_r2chk.py`,
`t_r3link.py`) is built on the processor in its code. The graphics processor was checked against the processor to
1.3e-14 relative on a test job (`phase/r2/runs/t_r2gpu.json`).

Time steps of the first code: 400 steps per half carrier period (750 in round 1), dt = (half carrier period) / 400; a row
runs 150 units of settling, its slots and one unit more (`g3_row.py`: `ttot = Tset + nsl * S + 1.0`). The result files
of the arm jobs store dt (field `dt`) but not the step count; the regression jobs (`reg.json`) store it.

## 1. First code (`gain/`)

| result | round | script | device | rows | steps | run time (s) | started |
|---|---|---|---|---|---|---|---|
| `gain/code/ha/res_part5/reg.json` | Part V (the stored reference of the regression job, from Part V's package) | ha_run.py | cpu | not recorded | 59,046 | 38 | not recorded |
| `gain/r2/reg0/reg.json` | 2 | ha_run.py | cpu | not recorded | 59,046 | 76 | 22:13:47 |
| `gain/r2/reg1/reg.json` | 2 | ha_run.py | cpu | not recorded | 59,046 | 85 | 22:45:50 |
| `gain/r2/runs/cw/q8q9.json` | 2 | g2_cw.py | cpu | not recorded | not recorded | not recorded | 22:33:05 |
| `gain/r2/runs/e1/e1a.json` | 2 | g2_row.py | cpu | 54 | not recorded | 370 | 22:54:44 |
| `gain/r2/runs/e1/e1b.json` | 2 | g2_row.py | cpu | 54 | not recorded | 372 | 22:56:40 |
| `gain/r2/runs/e1/test_C6.json` | 2 | g2_row.py | cpu | 60 | not recorded | 392 | 23:04:19 |
| `gain/r2/runs/grid/g01clamp.json` | 2 | not recorded | cpu | 2 | not recorded | 313 | 22:33:05 |
| `gain/r2/runs/grid/gridA.json` | 2 | not recorded | cpu | 72 | not recorded | 730 | 22:19:42 |
| `gain/r2/runs/grid/gridB.json` | 2 | not recorded | cpu | 54 | not recorded | 684 | 22:19:42 |
| `gain/r2/runs/grid/gridC.json` | 2 | not recorded | cpu | 54 | not recorded | 682 | 22:19:42 |
| `gain/r2/runs/grid/test_G01.json` | 2 | g2_row.py | cpu | 60 | not recorded | 421 | 22:37:41 |
| `gain/r2/runs/grid/test_G09.json` | 2 | g2_row.py | cpu | 60 | not recorded | 451 | 22:33:52 |
| `gain/r2/runs/post/j1.json` | 2 | g2_row.py | cpu | 132 | not recorded | 510 | 23:04:19 |
| `gain/r2/runs/post/j10.json` | 2 | g2_row.py | cpu | 8 | not recorded | 280 | 23:30:49 |
| `gain/r2/runs/post/j2.json` | 2 | g2_row.py | cpu | 157 | not recorded | 546 | 23:04:19 |
| `gain/r2/runs/post/j3.json` | 2 | g2_row.py | cpu | 18 | not recorded | 238 | 23:14:19 |
| `gain/r2/runs/post/j4.json` | 2 | g2_row.py | cpu | 18 | not recorded | 435 | 23:14:19 |
| `gain/r2/runs/post/j5.json` | 2 | g2_e3.py | cpu | 35 | not recorded | 577 | 23:12:05 |
| `gain/r2/runs/post/j6.json` | 2 | g2_row.py | cpu | 9 | not recorded | 284 | 23:18:29 |
| `gain/r2/runs/post/j7.json` | 2 | g2_row.py | cpu | 18 | not recorded | 169 | 23:22:08 |
| `gain/r2/runs/post/j8.json` | 2 | g2_row.py | cpu | 18 | not recorded | 132 | 23:22:08 |
| `gain/r2/runs/post/j9.json` | 2 | g2_row.py | cpu | 16 | not recorded | 297 | 23:23:59 |
| `gain/r2/runs/post/x1.json` | 2 | g2_row.py | cpu | 128 | not recorded | 469 | 23:25:56 |
| `gain/r2/runs/post/x2.json` | 2 | g2_row.py | cpu | 128 | not recorded | 469 | 23:25:56 |
| `gain/r2/runs/screen/scr_f0.4.json` | 2 | g2_row.py | cpu | 168 | not recorded | 365 | 22:42:25 |
| `gain/r2/runs/screen/scr_f0.5.json` | 2 | g2_row.py | cpu | 168 | not recorded | 371 | 22:39:56 |
| `gain/r2/runs/screen/scr_f0.6.json` | 2 | g2_row.py | cpu | 168 | not recorded | 365 | 22:47:38 |
| `gain/r2/runs/screen/scr_f0.7.json` | 2 | g2_row.py | cpu | 168 | not recorded | 370 | 22:49:47 |
| `gain/r2/runs/screen_d/scrd.json` | 2 | g2_row.py | cpu | 156 | not recorded | 359 | 22:50:04 |
| `gain/r2/runs/test/t18_cpu.json` | 2 | not recorded | cpu | 18 | not recorded | 111 | 22:15:24 |
| `gain/r2/runs/test/t2_cpu.json` | 2 | not recorded | cpu | 2 | not recorded | 101 | 22:15:24 |
| `gain/r3/reg0/reg.json` | 3 | ha_run.py | cpu | not recorded | 59,046 | 78 | 23:53:42 |
| `gain/r3/reg1/reg.json` | 3 | ha_run.py | cpu | not recorded | 59,046 | 77 | 23:55:57 |
| `gain/r3/runs/a12/a12.json` | 3 | g3_row.py | cpu | 126 | not recorded | 544 | 00:27:58 |
| `gain/r3/runs/grd/grd_n199_p800.json` | 3 | g3_row.py | cpu | 2 | not recorded | 602 | 00:33:29 |
| `gain/r3/runs/grd/grd_n99_p800.json` | 3 | g3_row.py | cpu | 2 | not recorded | 591 | 00:33:29 |
| `gain/r3/runs/p1/p1.json` | 3 | g3_row.py | cpu | 79 | not recorded | 452 | 23:58:44 |
| `gain/r3/runs/p2/p2.json` | 3 | g3_row.py | cpu | 128 | not recorded | 537 | 23:58:44 |
| `gain/r3/runs/p3/p3.json` | 3 | g3_row.py | cpu | 130 | not recorded | 543 | 23:58:44 |
| `gain/r3/runs/r3/r3.json` | 3 | g3_e3.py | cpu | 35 | not recorded | 646 | 00:10:56 |
| `gain/r3/runs/r4/r4f.json` | 3 | g3_row.py | cpu | 4 | not recorded | 315 | 00:10:56 |
| `gain/r3/runs/r4/r4t.json` | 3 | g3_row.py | cpu | 78 | not recorded | 467 | 00:16:49 |
| `gain/r3/runs/r5/R5s050.json` | 3 | g3_row.py | cpu | 18 | not recorded | 202 | 00:27:58 |
| `gain/r3/runs/r5/R5s075.json` | 3 | g3_row.py | cpu | 18 | not recorded | 283 | 00:19:43 |
| `gain/r3/runs/r5/R5s150.json` | 3 | g3_row.py | cpu | 18 | not recorded | 506 | 00:10:56 |
| `gain/r3/runs/r6/r6.json` | 3 | g3_row.py | cpu | 22 | not recorded | 139 | 00:22:56 |
| `gain/r3/runs/xtol/xtol.json` | 3 | g3_row.py | cpu | 20 | not recorded | 345 | 00:38:44 |
| `gain/runs/c3c/G1n.json` | 1 | g_cw.py | cuda | 14 | not recorded | 573 | 21:01:30 |
| `gain/runs/c3c/G1w.json` | 1 | g_cw.py | cuda | 14 | not recorded | 569 | 21:01:30 |
| `gain/runs/c3c/linchk.json` | 1 | g_cw.py | cpu | 4 | not recorded | 132 | 21:15:43 |
| `gain/runs/c3d/G1_0.5.json` | 1 | g_cw.py | cuda | 81 | not recorded | 567 | 21:12:31 |
| `gain/runs/c3d/G1_0.8.json` | 1 | g_cw.py | cuda | 81 | not recorded | 512 | 21:22:38 |
| `gain/runs/grG0.json` | 1 | g_growth.py | cpu | not recorded | not recorded | 50 | 20:40:38 |
| `gain/runs/grG0b.json` | 1 | g_growth.py | cpu | not recorded | not recorded | 59 | 20:42:03 |
| `gain/runs/grG1.json` | 1 | g_growth.py | cpu | not recorded | not recorded | 50 | 20:40:38 |
| `gain/runs/grG1b.json` | 1 | g_growth.py | cpu | not recorded | not recorded | 59 | 20:42:03 |
| `gain/runs/grGI.json` | 1 | g_growth.py | cpu | not recorded | not recorded | 51 | 20:40:47 |
| `gain/runs/grGI400.json` | 1 | g_growth.py | cuda | not recorded | not recorded | 315 | 21:33:18 |
| `gain/runs/grGIb.json` | 1 | g_growth.py | cpu | not recorded | not recorded | 62 | 20:42:04 |
| `gain/runs/ha/hb_CARRY.json` | 1 | g_burst.py | cpu | 27 | not recorded | 598 | 21:11:34 |
| `gain/runs/ha/hb_CARRYst.json` | 1 | g_burst.py | cpu | 8 | not recorded | 136 | 21:09:41 |
| `gain/runs/ha/hb_SUM.json` | 1 | g_burst.py | cpu | 27 | not recorded | 650 | 21:11:34 |
| `gain/runs/ha/hb_SUMst.json` | 1 | g_burst.py | cpu | 8 | not recorded | 139 | 21:09:41 |
| `gain/runs/ha/hc4_CARRY.json` | 1 | g_burst.py | cpu | 27 | not recorded | 659 | 21:18:20 |
| `gain/runs/ha/hf50_CARRY.json` | 1 | g_burst.py | cpu | 3 | not recorded | 191 | 21:28:32 |
| `gain/runs/ha/hf50_SUM.json` | 1 | g_burst.py | cpu | 3 | not recorded | 178 | 21:30:13 |
| `gain/runs/ha/hf75_CARRY.json` | 1 | g_burst.py | cpu | 3 | not recorded | 342 | 21:22:39 |
| `gain/runs/ha/hf75_SUM.json` | 1 | g_burst.py | cpu | 3 | not recorded | 337 | 21:24:38 |
| `gain/runs/ha/hs150_CARRY.json` | 1 | g_burst.py | cpu | 27 | not recorded | 663 | 21:33:10 |
| `gain/runs/ha/hs150_SUM.json` | 1 | g_burst.py | cpu | 27 | not recorded | 728 | 21:33:10 |
| `gain/runs/map/G0grow.json` | 1 | g_growmap.py | cuda | not recorded | not recorded | 244 | 20:56:53 |
| `gain/runs/map/G0s.json` | 1 | g_cw.py | cpu | 289 | not recorded | 710 | 20:52:15 |
| `gain/runs/map/G1a.json` | 1 | g_cw.py | cpu | 289 | not recorded | 711 | 20:52:15 |
| `gain/runs/map/G1grow.json` | 1 | g_growmap.py | cuda | not recorded | not recorded | 245 | 20:56:53 |
| `gain/runs/map/G1s.json` | 1 | g_cw.py | cpu | 289 | not recorded | 707 | 20:52:15 |
| `gain/runs/q3/G0.json` | 1 | g_cw.py | cpu | 57 | not recorded | 453 | 20:44:00 |
| `gain/runs/q3/G1.json` | 1 | g_cw.py | cpu | 57 | not recorded | 454 | 20:44:00 |
| `gain/runs/q3/G1n400.json` | 1 | g_cw.py | cuda | 57 | not recorded | 678 | 20:44:00 |
| `gain/runs/q3/GI.json` | 1 | g_cw.py | cpu | 41 | not recorded | 452 | 20:44:00 |
| `gain/runs/q5/G0.json` | 1 | g_cw.py | cpu | 1 | not recorded | 278 | 20:44:00 |
| `gain/runs/q5/G1.json` | 1 | g_cw.py | cpu | 1 | not recorded | 274 | 20:44:00 |
| `gain/runs/q5/GI.json` | 1 | g_cw.py | cpu | 1 | not recorded | 280 | 20:44:00 |
| `gain/runs/reg2/reg.json` | 1 | ha_run.py | cpu | not recorded | 59,046 | 84 | not recorded |
| `gain/runs/reg/reg.json` | 1 | ha_run.py | cpu | not recorded | 59,046 | 77 | not recorded |

## 2. Second code (`phase/`)

The second code wrote one log per job next to its result (`<name>.log` beside `arm_<name>.json`, `<name>.json` or
`va_circ_<name>.json`); the table names each job by the name of that log, without the ending. The logs themselves are
not in the package (see above); the results are. For the jobs on the graphics processor the column "steps" gives the
count that the log prints before the run; the code runs whole blocks of 32 steps, and the result files give the steps that
were run (`nsteps`), 3 to 30 more.

| log of the second code (result next to it) | round | script | device | rows | steps | run time (s) | started |
|---|---|---|---|---|---|---|---|
| `phase/r2/runs/extra` | 2 | r2_grid.py (cfg_extra.json) | cuda | 36 | 845,270 | 444 | 22:58:02 |
| `phase/r2/runs/f1_burst` | 2 | r2_f1burst.py | cpu | not recorded | not recorded | not recorded | 22:34:18 |
| `phase/r2/runs/f1_grid` | 2 | r2_f1.py | cpu | not recorded | not recorded | not recorded | 22:22:30 |
| `phase/r2/runs/f1_map` | 2 | r2_f1.py | cpu | not recorded | not recorded | not recorded | 22:25:33 |
| `phase/r2/runs/f2` | 2 | r2_f2.py | cpu | not recorded | not recorded | not recorded | 22:34:10 |
| `phase/r2/runs/f3` | 2 | r2_grid.py (cfg_f3.json) | cuda | 18 | 879,298 | 444 | 22:49:46 |
| `phase/r2/runs/f4` | 2 | r2_grid.py (cfg_f4.json) | cuda | 20 | 863,517 | 437 | 22:42:10 |
| `phase/r2/runs/k0a` | 2 | va_circ.py (Part V regression CKTEST) | cpu | 17 | 188,861 | 519 | 22:13:25 (log in UTC: 13:13:25) |
| `phase/r2/runs/k0b` | 2 | va_circ.py (Part V regression CKTEST) | cpu | 17 | 188,861 | 455 | 23:00:13 (log in UTC: 14:00:13) |
| `phase/r2/runs/q9` | 2 | r2_q9.py | cpu | not recorded | not recorded | not recorded | 22:38:56 |
| `phase/r2/runs/t_r2chk` | 2 | t_r2chk.py | cpu | not recorded | not recorded | not recorded | 22:19:12 |
| `phase/r2/runs/test` | 2 | r2_grid.py (cfg_test.json) | cuda | 120 | 863,517 | 573 | 22:31:33 |
| `phase/r2/runs/tune` | 2 | r2_grid.py (cfg_tune.json) | cuda | 180 | 863,517 | 665 | 22:18:54 |
| `phase/r3/runs/A` | 3 | r3_rows.py (cfg_A.json) | cuda | 1,115 | 863,517 | 2,775 | 00:12:33 |
| `phase/r3/runs/B` | 3 | r3_rows.py (cfg_B.json) | cuda | 458 | 1,318,506 | 1,761 | 00:59:53 |
| `phase/r3/runs/b1` | 3 | r3_b1.py | cpu | not recorded | not recorded | 747 | 00:14:52 |
| `phase/r3/runs/b2` | 3 | r3_b2.py | cpu | not recorded | not recorded | not recorded | 00:14:26 |
| `phase/r3/runs/k0a` | 3 | va_circ.py (Part V regression CKTEST) | cpu | 17 | 188,861 | 436 | 23:54:06 (log in UTC: 14:54:06) |
| `phase/r3/runs/k0b` | 3 | va_circ.py (Part V regression CKTEST) | cpu | 17 | 188,861 | 472 | 00:27:49 (log in UTC: 15:27:49) |
| `phase/r3/runs/t_r3link` | 3 | t_r3link.py | cpu | not recorded | not recorded | not recorded | not recorded |
| `phase/runs/cktest` | 1 (first start, before any change of the code) | va_circ.py (Part V regression CKTEST) | cpu | 17 | 188,861 | 450 | 20:24:20 (log in UTC: 11:24:20) |
| `phase/runs/cktest_mass` | 1 | va_circ.py (Part V regression CKTEST) | cpu | 17 | 188,861 | 694 | 20:38:00 (log in UTC: 11:38:00) |
| `phase/runs/d1check2` | 1 | d1check2.py | cpu | not recorded | not recorded | not recorded | 20:39:40 (log in UTC: 11:39:40) |
| `phase/runs/old_predecessor/d1check` | 1 (first start, before the mass factor was added; `phase/REPORT.md` cites its row without drift) | d1check.py | cpu | not recorded | not recorded | 387 | 20:28:38 (log in UTC: 11:28:38) |
| `phase/runs/d3c_chain` | 1 | d3c_chain.py | cpu | not recorded | not recorded | 505 | 21:23:31 |
| `phase/runs/d3map_a1_G1` | 1 | d3map_a1.py | cpu | not recorded | not recorded | 784 | 21:10:32 |
| `phase/runs/d3map_lin_G0` | 1 | d3map_lin.py | cpu | not recorded | not recorded | not recorded | 21:01:56 |
| `phase/runs/d3map_lin_G1` | 1 | d3map_lin.py | cpu | not recorded | not recorded | not recorded | 20:51:41 |
| `phase/runs/d4_nf` | 1 | d4_ha.py (cfg_d4_nf.json) | cpu | not recorded | 422,069 | 1,237 | 21:08:39 |
| `phase/runs/d4_noisy_a1` | 1 | d4_ha.py (cfg_d4_noisy_a1.json) | cpu | not recorded | 416,509 | 1,197 | 21:32:04 |
| `phase/runs/d4_noisy_a197` | 1 | d4_ha.py (cfg_d4_noisy_a197.json) | cpu | not recorded | 416,509 | 1,199 | 21:32:12 |
| `phase/runs/d56_lin` | 1 | d56_lin.py | cpu | not recorded | not recorded | not recorded | 20:56:46 |
| `phase/runs/d56_td` | 1 | d56_td.py | cpu | not recorded | not recorded | 374 | 21:23:26 |
| `phase/runs/fund_th` | 1 | fund_th.py | cpu | not recorded | not recorded | not recorded | not recorded |
| `phase/runs/grid_g1` | 1 | grid_g1.py | cpu | not recorded | not recorded | not recorded | not recorded |
| `phase/runs/matrix_lin` | 1 | matrix_lin.py | cpu | not recorded | not recorded | not recorded | 20:40:09 |
| `phase/runs/matrix_q5` | 1 | matrix_q5.py | cpu | not recorded | not recorded | 641 | 21:13:15 |
| `phase/runs/matrix_td_G1` | 1 | matrix_td.py / matrix_td2.py | cpu | not recorded | not recorded | not recorded | 20:47:22 |
| `phase/runs/matrix_td_GI_G0` | 1 | matrix_td.py / matrix_td2.py | cpu | not recorded | not recorded | 490 | 21:03:41 |

## 3. Runs made for the package

| check | code | device | run time (s) | started (20 December 2026) |
|---|---|---|---|---|
| Part V regression job `reg` (59,046 steps) | first code | cpu | 81 | 02:31:00 |
| Part V regression job CKTEST (188,861 steps) | second code | cpu | 454 | 02:32:55 |
| noise-free pair of the final design (rows R2D1_A_nf, R2D1_B_nf of `gain/r3/runs/p1/p1.job.json`) | first code | cpu | 314 | 02:36:09 |
| noise-free pair of the final design (group G09, kind nf, of `phase/r3/runs/cfg_A.json`; 863,520 steps) | second code | cpu | 1,369 | 02:31:01 |

The results of these runs are not stored in the package; they agree with the stored results to 1e-15 (`README.md`).

## 4. The control without the drift current (`control/`)

Planned, run and read by the orchestrating session (Claude Opus 5.5) after the study (paper, Section 7.9). The two codes ran one
after the other on the graphics processor; a row is one arm.

| result | code | script | device | rows | steps | run time (s) | started (20 December 2026) |
|---|---|---|---|---|---|---|---|
| `control/first/tune.json` | first | `gain/code/ha/g3_row.py` | cuda | 92 | not recorded (400 per half carrier period) | 1,123 | 07:14:16 |
| `control/second/tune.json` | second | `control/second_rows.py` (engine `phase/code/r3core.py`) | cuda, CUDA graph | 92 | 863,520 | 530 | 07:33:01 |
| `control/first/test.json` | first | `gain/code/ha/g3_row.py` | cuda | 188 | not recorded (400 per half carrier period) | 1,145 | 07:41:57 |
| `control/second/test.json` | second | `control/second_rows.py` | cuda, CUDA graph | 384 | 863,520 | 990 | 08:01:05 |

`control/choice.json` and `control/run_control.log` were written by `control/run_control.py` from these four files (finished
08:17:51). The first code's earlier arm jobs ran on the processor; on the graphics processor it gives the stored noise-free pair
of the final design to 1.7e-15.

The calculations read beside the control ran on the processor; `read_phase.py` and `source_closure.py read` only read stored
results, and so does `source_rows.py read`. The results were written at these times:

| result | code | script | written |
|---|---|---|---|
| `control/linmap.json` | second code's linear model | `linmap.py` | 07:11 |
| `control/lintol.json` | second code's linear model | `lintol.py` | 07:34 |
| `control/held_heat.json` | first | `held_heat.py` | 07:49 |
| `control/speed_place_first.json` | first | `speed_place.py first` | 07:54 |
| `control/speed_profile.json` | both | `speed_profile.py` | 07:56 |
| `control/speed_place_second.json` | second | `speed_place.py second` | 07:57 |
| `control/source_end.json` | both | `source_end.py` | 08:12 |
| `control/source_closure_first.json` | first | `source_closure.py first` | 09:20 |
| `control/source_closure_second.json` | second | `source_closure.py second` | 09:36 |
| `control/source_third.json` | a third program | `source_third.py` | 10:09 |

The half adder's rows with the right number of conditions at the source end (paper, Section 6.11 and Table B10 without its last
three rows, which are from the runs of 23 December 2026 in section 5) ran on the graphics processor, two jobs at a time, so
that their run times are longer than those of the control:

| result | code | script | device | rows | steps | run time (s) | started (20 December 2026) |
|---|---|---|---|---|---|---|---|
| `control/source_rows/first.json` | first | `control/source_rows.py first` (`gain/code/ha/g3_row.py`) | cuda | 412 | not recorded (400 per half carrier period) | 1,420 | 08:40:21 |
| `control/source_rows/second.json` | second | `control/source_rows.py second` (`control/second_rows.py`, engine `phase/code/r3core.py`) | cuda, CUDA graph | 804 | 863,520 | 4,721 | 09:02:32 |
| `control/source_rows/first_next.json` | first | `control/source_rows.py first next` (`gain/code/ha/g3_row.py`) | cuda | 206 | not recorded (400 per half carrier period) | 2,405 | 09:04:33 |
| `control/source_rows/second_next.json` | second | `control/source_rows.py second next` (`control/second_rows.py`, engine `phase/code/r3core.py`) | cuda, CUDA graph | 402 | 863,520 | 2,749 | 09:44:47 |
| `control/source_rows/first_pressure.json` | first | `control/source_rows.py first pressure` (`gain/code/ha/g3_row.py`) | cuda | 412 | not recorded (400 per half carrier period) | 2,689 | 10:42:15 |
| `control/source_rows/second_pressure.json` | second | `control/source_rows.py second pressure` (`control/second_rows.py`, engine `phase/code/r3core.py`) | cuda, CUDA graph | 804 | 863,520 | 3,514 | 10:42:16 |

## 5. The runs at the ends of the cell (`control/ends/`)

Made on 23 December 2026 on the same machine by subagents on Claude Opus 5.6 under a later orchestrating session (Claude Fable 5.2;
paper, Appendix D, "A correction, 23 December 2026"). The programs that made them are not in this package; `control/ends/README.md` says
what each of them does. The values come from the stored result files or, where it is said, from the program or its log; the devices of
`raw_third_400.json` and of the files `raw_table2_*`, `raw_fig4_*` and `section8_*` are also from the programs. The last column is the
time at which the file was written (UTC+9). The files do not record the versions of Python, numpy and PyTorch.

| result in `control/ends/` | code | device | rows | steps | run time (s) | written (23 December 2026) |
|---|---|---|---|---|---|---|
| `raw_first_99.json` | first | cpu | 84 | 400 per half carrier period | 391 | 13:17 |
| `raw_first_199.json` | first | cpu | 84 | 800 per half carrier period | 709 | 13:29 |
| `raw_second_ghost_240.json` | second | cpu | 54 | 148,992 | 837 | 13:10 |
| `raw_second_ghost_480.json` | second | cpu | 36 | 297,280 | 1,030 | 13:36 |
| `raw_second_ghostp_240.json` | second | cpu | 12 | 148,992 | 291 | 13:39 |
| `raw_second_ghostp_480.json` | second | cpu | 12 | 297,280 | 657 | 14:09 |
| `raw_second_x0_240.json` | second | cpu | 58 | 148,992 | 1,273 | 13:18 |
| `raw_second_x0_480.json` | second | cpu | 27 | 297,280 | 1,350 | 13:58 |
| `t2_240.json` | second | cuda | 32 | 148,992 | 193 | 09:19 |
| `t2_480.json` | second | cuda | 24 | 297,280 | 426 | 09:29 |
| `raw_third_400.json` | the third program (`control/source_third.py`) | cpu | 18 | 5,740 per carrier period | 1,293 | 14:39 |
| `raw_table2_first_99.json` | first | cpu | 63 | 400 per half carrier period | 138 | 14:28 |
| `raw_table2_second_240.json` | second | cpu | 63 | 1,751 per half carrier period | 976 | 14:44 |
| `raw_fig4_first_99.json` | first | cpu | 21 | 400 per half carrier period | 124 | 14:43 |
| `raw_fig4_second_240.json` | second | cpu | 21 | 1,727 per half carrier period | 827 | 14:57 |
| `section8_first.json` | first | cpu | 6 | 400 per half carrier period | 152 | 14:13 |
| `section8_second.json` | second | cpu | 24 | 1,751 per half carrier period (from the program) | 1,220 (from its log) | 14:10 |
| `section8_more.json` | second | cpu | 11 | 1,751 per half carrier period (from the program) | 767 | 14:26 |
| `section8_small.json` | second | cpu | 16 | 1,751 per half carrier period (from the program) | 785 | 14:57 |
| `first/tune_0.json` | first | cuda | 54 | 400 per half carrier period | not given: the job held other rows too | 12:24 |
| `first/test_0.json` | first | cuda | 666 | 400 per half carrier period | 388 | 13:11 |
| `first/test_1.json` | first | cuda | 102 | 400 per half carrier period | not given: the job held other rows too | 13:30 |
| `second/tune_01.json` | second | cuda | 54 | 863,520 | not given: the job held other rows too | 12:38 |
| `second/test_01.json` | second | cuda | 554 | 863,520 | 737 | 13:24 |
| `second/test_02.json` | second | cuda | 214 | 863,520 | not given: the job held other rows too | 13:43 |
