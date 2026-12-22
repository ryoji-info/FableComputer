# Provenance of the stored results

For every stored result of the package: the job, where it ran (machine and device), the number of time steps (not for the single cells of sections 4 and 5 and the speeds computed again in section 5) and the run time (not for `front.py` and `links.py` in section 5). Sections 1 to 3 were written on 19 December 2026 by the AI agent that assembled the package, from the result files themselves (fields `device`, `nsteps`, `seconds`) and, for `ha/r11_out`, from the study's run logs of each job (`<job>.log`, one progress line every 18,000 steps). The logs are not in the package because their last line ends with a local path; nothing else in them is left out here. Run time is wall-clock time in seconds; a job that was stopped and resumed from its checkpoint ran in several pieces, and the time given is the sum of the pieces (each piece counts from its own start).

Machines: "cloud" = the study's cloud machine (4 processor cores, no graphics processor; Python 3.11 with numpy, scipy and PyTorch on the processor; the exact versions were not recorded). "workstation" = the author's workstation (Windows 11, one NVIDIA graphics processor with 12 GB; Python 3.11.6, numpy 2.4.6, PyTorch 2.6.0+cu124 at the time this package was made; the logs do not record the versions of 18 December 2026). Device "cuda" = the graphics processor, "cpu" = the processor. All runs are double precision (float64).


## 1. First code, large batches (`ha/r11_out`, workstation, 18 December 2026)

| result | device | rows x cells x slots | grid | time steps | pieces | run time (s) |
|---|---|---|---|---|---|---|
| `ha1_x0.95_f0` | cuda | 17 x 12 x 16 | MC99 | 377821 | 1 | 2285 |
| `r11_acc_x0.95_s32` | cuda | 97 x 10 x 24 | MC99 | 566188 | 1 | 3581 |
| `r11_dual_sinf_x0.85_f0_s64` | cuda | 129 x 12 x 16 | MC99 | 377821 | 1 | 2575 |
| `r11_dual_sinf_x0.90_f0_s64` | cuda | 129 x 12 x 16 | MC99 | 377821 | 1 | 2580 |
| `r11_dual_sinf_x0.95_f0_s64` | cuda | 129 x 12 x 16 | MC99 | 377821 | 1 | 2565 |
| `r11_ha1_x0.85_f0_s64` | cuda | 129 x 12 x 16 | MC99 | 377821 | 1 | 2906 |
| `r11_ha1_x0.95_f0_MC159_s16` | cuda | 33 x 12 x 16 | MC159 | 604513 | 1 | 3636 |
| `r11_ha1_x0.95_f0_s64` | cuda | 129 x 12 x 16 | MC99 | 377821 | 2 | 2586 |
| `r11_ha1_x0.95_f3b_s64` | cuda | 129 x 12 x 16 | MC99 | 377821 | 1 | 2801 |
| `r11_ha1_x1.05_f0_s64` | cuda | 129 x 12 x 16 | MC99 | 377821 | 1 | 2908 |
| `r11_ha1long_x0.95_f0` | cpu | 33 x 12 x 128 | MC99 | 2812101 | 1 | 11779 |
| `r11_pg_x0.95_s32` | cuda | 130 x 6 x 16 | MC99 | 370576 | 1 | 2281 |
| `r11_scan_x0.800_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 1 | 1165 |
| `r11_scan_x0.825_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 1 | 1169 |
| `r11_scan_x0.850_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 1 | 1155 |
| `r11_scan_x0.875_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 1 | 1168 |
| `r11_scan_x0.900_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 1 | 1159 |
| `r11_scan_x0.925_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 1 | 1153 |
| `r11_scan_x0.950_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 1 | 1162 |
| `r11_scan_x0.975_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 1 | 1156 |
| `r11_scan_x1.000_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 1 | 1167 |
| `r11_scan_x1.025_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 1 | 1166 |
| `r11_scan_x1.050_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 1 | 1163 |
| `r11_scan_x1.075_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 1 | 1171 |
| `r11_scan_x1.100_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 1 | 1052 |
| `reg` | cuda | 1 x 3 x 2 | MC99 | 59046 | 1 | 340 |

Sum of the run times: 16.1 hours. The sum is longer than the whole batch (18 December 2026, 06:14 to 14:53 UTC, from the study's report) because the jobs on the processor ran side by side with those on the graphics processor.

## 2. First code, small runs and calibrations (`ha/res`, cloud, 18 December 2026)

The cloud logs are not in the study's repository. The time is the field `seconds` of the result: the time of the last piece only, if a run was resumed. `ha/RUNLOG.txt` gives the start and end times of each run.

| result | device | rows x cells x slots | grid | time steps | run time of the last piece (s) |
|---|---|---|---|---|---|
| `acc0_x0.95` | cpu | 12 x 10 x 16 | MC99 | 392311 | 447 |
| `acc2_x0.95` | cpu | 16 x 10 x 24 | MC99 | 566188 | 774 |
| `acc3_x0.95` | cpu | 20 x 10 x 24 | MC99 | 566188 | 915 |
| `acc4_x0.95` | cpu | 25 x 10 x 24 | MC99 | 566188 | 52 |
| `acc5_x0.95_hold96` | cpu | 10 x 10 x 96 | MC99 | 2131082 | 207 |
| `acc6_x0.95` | cpu | 18 x 10 x 24 | MC99 | 566188 | 817 |
| `acc7_L7.5_W4` | cpu | 25 x 10 x 24 | MC99 | 566188 | 17 |
| `acc7_L8.5_W4` | cpu | 25 x 10 x 24 | MC99 | 566188 | 17 |
| `acc7_L8.5_W4_conf1` | cpu | 25 x 10 x 24 | MC99 | 566188 | 17 |
| `acc7_L8.5_W4_conf2` | cpu | 25 x 10 x 24 | MC99 | 566188 | 16 |
| `acc8_x0.95_latch96` | cpu | 10 x 10 x 96 | MC99 | 2131082 | 181 |
| `ax99` | cpu (single-cell runs of `ha3_job.py`) | 38 runs | MC99 | not stored | not stored (RUNLOG: on159 83 s, ax99 about 60 s) |
| `ha1_x0.85_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 653 |
| `ha1_x0.85_f3b` | cpu | 17 x 12 x 16 | MC99 | 377821 | 665 |
| `ha1_x0.95_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 651 |
| `ha1_x0.95_f0_MC159_n2_2` | cpu | 5 x 12 x 16 | MC159 | 604513 | 634 |
| `ha1_x0.95_f3` | cpu | 17 x 12 x 16 | MC99 | 377821 | 653 |
| `ha1_x0.95_f3b` | cpu | 17 x 12 x 16 | MC99 | 377821 | 646 |
| `ha1_x1.05_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 651 |
| `ha1_x1.05_f3b` | cpu | 17 x 12 x 16 | MC99 | 377821 | 670 |
| `ha1x_x0.95_f0_s12` | cpu | 25 x 12 x 16 | MC99 | 377821 | 888 |
| `ha1x_x1.05_f0_s12` | cpu | 25 x 12 x 16 | MC99 | 377821 | 867 |
| `ha1x_x1.05_f3b_s12` | cpu | 25 x 12 x 16 | MC99 | 377821 | 861 |
| `ha3_cal` | calibration written by `ha3_cal.py` from on159 and ax99 | | | | |
| `ha3_sinf_x0.85_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 672 |
| `ha3_sinf_x0.95_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 657 |
| `ha3_sinf_x0.9_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 670 |
| `on159` | cpu (single-cell runs of `ha3_job.py`) | 6 runs | MC159 | not stored | not stored (RUNLOG: on159 83 s, ax99 about 60 s) |
| `pg2_x0.95` | cpu | 18 x 6 x 16 | MC99 | 370576 | 450 |
| `pg_x0.95` | cpu | 18 x 6 x 16 | MC99 | 370576 | 432 |
| `reg` | cpu | 1 x 3 x 2 | MC99 | 59046 | 38 |
| `tab_ha1_ha1_x0.85_f0_ha1_x0.95_f0_ha1_x1.05_f0_ha1_x0.95_f3b_ha1_x0.95_f3` | table written by `ha_tab.py ha1` from the results named in its file name | | | | |
| `tab_ha1_ha1_x0.85_f3b` | table written by `ha_tab.py ha1` from the results named in its file name | | | | |
| `tab_ha1_ha1_x0.95_f3_ha1_x0.95_f0` | table written by `ha_tab.py ha1` from the results named in its file name | | | | |
| `tab_ha1_ha1x_x0.95_f0_s12` | table written by `ha_tab.py ha1` from the results named in its file name | | | | |
| `tab_ha1_ha1x_x0.95_f0_s12_ha1x_x1.05_f0_s12` | table written by `ha_tab.py ha1` from the results named in its file name | | | | |
| `tab_ha1_ha1x_x1.05_f0_s12` | table written by `ha_tab.py ha1` from the results named in its file name | | | | |
| `tab_ha1_ha1x_x1.05_f3b_s12` | table written by `ha_tab.py ha1` from the results named in its file name | | | | |
| `tab_ha1_ha3_sinf_x0.85_f0` | table written by `ha_tab.py ha1` from the results named in its file name | | | | |
| `tab_ha1_ha3_sinf_x0.95_f0_ha1_x0.95_f0_MC159_n2_2` | table written by `ha_tab.py ha1` from the results named in its file name | | | | |
| `tab_ha1_ha3_sinf_x0.9_f0_ha1_x1.05_f3b` | table written by `ha_tab.py ha1` from the results named in its file name | | | | |

## 3. Second code (`va/`, cloud, 18 December 2026, blind stage 06:17 to 09:45 UTC)

Fields of each result; `va/RUNLOG.txt` gives the start time and the wall time of each job as its queue recorded them.

| result | device | circuits / rows | grid | steps per pump period | time steps | run time (s) |
|---|---|---|---|---|---|---|
| `va_circ_A_2th_p0.1407_a` | cpu | 10 / 120 | RM240 | 1498 | 796632 | 2629 |
| `va_circ_A_2th_p0.1555` | cpu | 8 / 96 | RM240 | 1498 | 796632 | 2234 |
| `va_circ_A_n0_p0.1259` | cpu | 2 / 17 | RM240 | 1498 | 796632 | 1056 |
| `va_circ_A_n0_p0.1407` | cpu | 2 / 17 | RM240 | 1498 | 796632 | 1014 |
| `va_circ_A_n0_p0.1407_RM360` | cpu | 2 / 17 | RM360 | 2247 | 1194948 | 1760 |
| `va_circ_A_n0_p0.1555` | cpu | 2 / 17 | RM240 | 1498 | 796632 | 1171 |
| `va_circ_A_th_p0.1259` | cpu | 8 / 96 | RM240 | 1498 | 796632 | 2318 |
| `va_circ_A_th_p0.1407_a` | cpu | 10 / 120 | RM240 | 1498 | 796632 | 2544 |
| `va_circ_A_th_p0.1407_b` | cpu | 10 / 120 | RM240 | 1498 | 796632 | 2705 |
| `va_circ_A_th_p0.1555` | cpu | 8 / 96 | RM240 | 1498 | 796632 | 2282 |
| `va_circ_B_p0.1407` | cpu | 17 / 102 | RM240 | 1498 | 782161 | 2350 |
| `va_circ_CKTEST_resumed` | cpu | 2 / 17 | RM240 | 1498 | 188861 | 208 |
| `va_circ_CKTEST_straight` | cpu | 2 / 17 | RM240 | 1498 | 188861 | 245 |
| `va_circ_C_n0` | cpu | 7 / 43 | RM240 | 1498 | 1143930 | 1941 |
| `va_circ_C_th4` | cpu | 4 / 36 | RM240 | 1498 | 1129459 | 1788 |
| `va_circ_D_n0_abs` | cpu | 6 / 51 | RM240 | 1705 | 906714 | 1714 |
| `va_circ_D_n0_on` | cpu | 6 / 51 | RM240 | 1705 | 906714 | 1679 |
| `va_circ_D_th4_p0.109086` | cpu | 4 / 48 | RM240 | 1705 | 906714 | 1703 |
| `va_circ_D_th4_p0.115503` | cpu | 4 / 48 | RM240 | 1705 | 906714 | 1638 |
| `va_circ_REG_I1_p0.1407` | cpu | 5 / 33 | RM240 | 1498 | 449334 | 701 |
| `va_cw_D_onset_single_RM240` | cpu | 19 / 19 | RM240 | 1705 | 269909 | 228 |

## 4. The source end with the right number of conditions (`source_end/out`, workstation, 20 December 2026)

Written by the session that made the runs, from the result files (fields `device`, `nsteps`, `seconds`). The workstation is that of section 1, with the versions named there. Jobs of one batch ran together; the time is that of the whole batch and stands in each of its results. With the pressure kept the large batch of each code held one job more than its line names, `ha1_x0.95_f0` (709 rows in all) and `A_n0_p0.1407` (699 rows); these two results are stored from runs of their own. The processor runs shared the machine with each other and with those on the graphics processor, so the times say little about speed. Where a run was stopped and resumed, the time is that of the last piece.

Half adder and check job, first code:

| results in `source_end/out/` | device | rows x cells x slots | grid | time steps | time (s) |
|---|---|---|---|---|---|
| `first/both`: `ha1_x0.95_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 1355 |
| `first/both`: `reg` | cpu | 1 x 3 x 2 | MC99 | 59046 | 89 |
| `first/both/batch`: `check_ha1` | cpu | 17 x 12 x 16 | MC99 | 377821 | 1677 |
| `first/both_end`: `ha1_x0.85_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 2295 |
| `first/both_end`: `ha1_x0.95_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 2280 |
| `first/both_end`: `ha1_x1.05_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 2323 |
| `first/both_end`: `ha1x_x0.95_f0_s12` | cpu | 25 x 12 x 16 | MC99 | 377821 | 2597 |
| `first/both_end`: `ha1x_x1.05_f0_s12` | cpu | 25 x 12 x 16 | MC99 | 377821 | 1536 |
| `first/density`: 21 jobs in one batch: `ha1_x0.85_f0`, `ha1_x0.95_f0`, `ha1_x1.05_f0`, `ha1x_x0.95_f0_s12`, `ha1x_x1.05_f0_s12`, `r11_ha1_x0.85_f0_s64`, `r11_ha1_x0.95_f0_s64`, `r11_ha1_x1.05_f0_s64`, `r11_scan_x0.800_f0`, `r11_scan_x0.825_f0`, `r11_scan_x0.850_f0`, `r11_scan_x0.875_f0`, `r11_scan_x0.900_f0`, `r11_scan_x0.925_f0`, `r11_scan_x0.950_f0`, `r11_scan_x0.975_f0`, `r11_scan_x1.000_f0`, `r11_scan_x1.025_f0`, `r11_scan_x1.050_f0`, `r11_scan_x1.075_f0`, `r11_scan_x1.100_f0` | cuda | 709 x 12 x 16 | MC99 | 377821 | 4474 |
| `first/density`: `r11_ha1long_x0.95_f0` (rows 0 to 16 and 17 to 32 in two processes at the same time; the time is that of the first) | cpu | 33 x 12 x 128 | MC99 | 2812101 | 16332 |
| `first/density`: `ha1_x0.95_f0_MC159_n2_2` and rows 17 to 32 of `r11_ha1_x0.95_f0_MC159_s16` in one batch, rows 0 to 16 of the latter in a process of their own, in part at the same time; the time is that of the batch, the other took 4289 s | cpu | 21 and 17 x 12 x 16 | MC159 | 604513 | 3862 |
| `first/pressure`: 20 jobs in one batch: `ha1_x0.85_f0`, `ha1_x1.05_f0`, `ha1x_x0.95_f0_s12`, `ha1x_x1.05_f0_s12`, `r11_ha1_x0.85_f0_s64`, `r11_ha1_x0.95_f0_s64`, `r11_ha1_x1.05_f0_s64`, `r11_scan_x0.800_f0`, `r11_scan_x0.825_f0`, `r11_scan_x0.850_f0`, `r11_scan_x0.875_f0`, `r11_scan_x0.900_f0`, `r11_scan_x0.925_f0`, `r11_scan_x0.950_f0`, `r11_scan_x0.975_f0`, `r11_scan_x1.000_f0`, `r11_scan_x1.025_f0`, `r11_scan_x1.050_f0`, `r11_scan_x1.075_f0`, `r11_scan_x1.100_f0` | cuda | 692 x 12 x 16 | MC99 | 377821 | 5633 |
| `first/pressure`: `ha1_x0.95_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 3317 |
| `first/pressure`: `r11_ha1long_x0.95_f0` (rows 0 to 16 and 17 to 32 in two processes at the same time; the time is that of the first) | cpu | 33 x 12 x 128 | MC99 | 2812101 | 16882 |
| `first/pressure`: `ha1_x0.95_f0_MC159_n2_2` and rows 17 to 32 of `r11_ha1_x0.95_f0_MC159_s16` in one batch, rows 0 to 16 of the latter in a process of their own, in part at the same time; the time is that of the batch, the other took 5827 s | cpu | 21 and 17 x 12 x 16 | MC159 | 604513 | 5242 |

Half adder and test circuit, second code:

| results in `source_end/out/` | device | cells x slots | grid | time steps | time (s) |
|---|---|---|---|---|---|
| `second/both`: `CKTEST_straight` | cpu | 17 x 2 | RM240 | 188861 | 474 |
| `second/both_end`: 9 jobs in one batch: `A_2th_p0.1407_a`, `A_2th_p0.1555`, `A_n0_p0.1259`, `A_n0_p0.1407`, `A_n0_p0.1555`, `A_th_p0.1259`, `A_th_p0.1407_a`, `A_th_p0.1407_b`, `A_th_p0.1555` | cuda | 699 x 16 | RM240 | 796632 | 1757 |
| `second/both_end`: `A_n0_p0.1407_RM360` | cuda | 17 x 16 | RM360 | 1194948 | 1668 |
| `second/both_final`: `CKTEST_straight` | cpu | 17 x 2 | RM240 | 188861 | 1028 |
| `second/both_gpu`: `A_n0_p0.1407` | cuda | 17 x 16 | RM240 | 796632 | 484 |
| `second/both_gpu`: `CKTEST_straight` | cuda | 17 x 2 | RM240 | 188861 | 118 |
| `second/density`: 9 jobs in one batch: `A_2th_p0.1407_a`, `A_2th_p0.1555`, `A_n0_p0.1259`, `A_n0_p0.1407`, `A_n0_p0.1555`, `A_th_p0.1259`, `A_th_p0.1407_a`, `A_th_p0.1407_b`, `A_th_p0.1555` | cuda | 699 x 16 | RM240 | 796632 | 1741 |
| `second/density`: `A_n0_p0.1407_RM360` | cuda | 17 x 16 | RM360 | 1194948 | 1181 |
| `second/pressure`: 8 jobs in one batch: `A_2th_p0.1407_a`, `A_2th_p0.1555`, `A_n0_p0.1259`, `A_n0_p0.1555`, `A_th_p0.1259`, `A_th_p0.1407_a`, `A_th_p0.1407_b`, `A_th_p0.1555` | cuda | 682 x 16 | RM240 | 796632 | 1830 |
| `second/pressure`: `A_n0_p0.1407` | cuda | 17 x 16 | RM240 | 796632 | 828 |
| `second/pressure`: `A_n0_p0.1407_RM360` | cuda | 17 x 16 | RM360 | 1194948 | 1420 |

Single cells (processor; `cell_first.py`, `cell_second.py`, `cell_third.py`). The name of a result says what was measured and on which grid; `w0.01` and `memory` are explained in `source_end/README.md`.

| result | runs | time (s) |
|---|---|---|
| `first/both/cell_axis_MC99` | 13 | 270 |
| `first/both/cell_onset2_MC159` | 15 | 590 |
| `first/both/cell_onset2_MC99` | 15 | 324 |
| `first/both/cell_onset_MC159` | 8 | 258 |
| `first/both/cell_onset_MC239` | 8 | 680 |
| `first/both/cell_onset_MC99` | 8 | 246 |
| `first/both/cell_states_MC99` | 8 | 596 |
| `first/both_end/cell_onset2_MC159` | 15 | 528 |
| `first/both_end/cell_onset2_MC99` | 15 | 367 |
| `first/both_end/cell_states_MC159` | 8 | 1487 |
| `first/both_end/cell_states_MC99` | 8 | 631 |
| `first/density/cell_axis_MC99` | 13 | 274 |
| `first/density/cell_onset2_MC159` | 15 | 528 |
| `first/density/cell_onset2_MC99` | 15 | 339 |
| `first/density/cell_onset_MC159` | 8 | 316 |
| `first/density/cell_pair_MC99` | 8 | 989 |
| `first/density/cell_states_MC159` | 8 | 1441 |
| `first/density/cell_states_MC99` | 8 | 582 |
| `first/density_memory/cell_states_MC99` | 8 | 889 |
| `first/density_w0.01/cell_onset_MC159` | 8 | 326 |
| `first/density_w0.01/cell_onset_MC99` | 8 | 256 |
| `first/pressure/cell_axis_MC99` | 13 | 312 |
| `first/pressure/cell_onset2_MC159` | 15 | 661 |
| `first/pressure/cell_onset2_MC99` | 15 | 385 |
| `first/pressure/cell_onset_MC159` | 8 | 359 |
| `first/pressure/cell_onset_MC239` | 8 | 774 |
| `first/pressure/cell_onset_MC99` | 8 | 299 |
| `first/pressure/cell_pair_MC99` | 8 | 1120 |
| `first/pressure/cell_states_MC159` | 8 | 1591 |
| `first/pressure/cell_states_MC99` | 8 | 736 |
| `first/pressure_memory/cell_states_MC99` | 8 | 1025 |
| `first/pressure_w0.01/cell_onset_MC159` | 8 | 497 |
| `second/both/cell_onset2_RM240` | 15 | 495 |
| `second/both/cell_onset2_RM360` | 15 | 1256 |
| `second/both/cell_single_RM240` | 19 | 481 |
| `second/both/cell_states_RM240` | 8 | 1717 |
| `second/both_end/cell_onset2_RM240` | 15 | 1121 |
| `second/both_end/cell_onset2_RM360` | 15 | 1766 |
| `second/both_end/cell_states_RM240` | 8 | 2329 |
| `second/both_mirror/cell_onset2_RM240` | 15 | 663 |
| `second/both_mirror/cell_onset2_RM360` | 15 | 1118 |
| `second/density/cell_onset2_RM240` | 15 | 1013 |
| `second/density/cell_onset2_RM360` | 15 | 2084 |
| `second/density/cell_states_RM240` | 8 | 2081 |
| `second/density_w0.01/cell_onset2_RM240` | 15 | 731 |
| `second/pressure/cell_onset2_RM240` | 15 | 771 |
| `second/pressure/cell_onset2_RM360` | 15 | 2088 |
| `second/pressure/cell_pair_RM240` | 8 | 3351 |
| `second/pressure/cell_states_RM240` | 8 | 2320 |
| `third/cell_onset2_N105` | 27 | 213 |
| `third/cell_onset2_N210` | 27 | 1089 |
| `third/cell_onset_N105` | 24 | 104 |
| `third/cell_onset_N105_w0.01` | 24 | 119 |
| `third/cell_onset_N210` | 24 | 669 |
| `third/cell_onset_N210_w0.01` | 24 | 845 |
| `third/cell_states_N105` | 15 | 181 |
| `third/cell_states_N210` | 15 | 666 |
| `third/cell_states_N420` | 15 | 5319 |

## 5. The runs without the smaller errors, more grids, and the speed at x = 0 (`source_end/ends`, workstation, 22 and 23 December 2026)

Written in the same way as section 4, on the same workstation. The runs of the second code are batches: the time is that of the whole batch, with all its forms, and stands in each of its results. The other runs shared the processor with each other, up to about two dozen at a time. Results of the second code in `start/`, `fine/start/` and `fine/as_out/` have the state at x = 0 from the start of each time step, as in `source_end/out` (without the two smaller errors in the first two of these folders); its other results, except the `speed_*`, those in `grids/`, `links_second` and the `front_*` without `middle` in the name, have it at the middle. In the folders `stress/` the two codes' ways to find the stress at x = 0 are exchanged.

Half adder:

| results in `source_end/ends/` | device | rows x cells x slots; second code: cells x slots | grid | time steps | time (s) |
|---|---|---|---|---|---|
| `first/both_end/ha1_x0.95_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 3606 |
| `first/both_end/ha1x_x0.95_f0_s12` | cpu | 25 x 12 x 16 | MC99 | 377821 | 3633 |
| `first/density/ha1_x0.95_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 3673 |
| `first/density/ha1x_x0.95_f0_s12` | cpu | 25 x 12 x 16 | MC99 | 377821 | 4103 |
| `first/pressure/ha1_x0.95_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 3600 |
| `first/pressure/ha1x_x0.95_f0_s12` | cpu | 25 x 12 x 16 | MC99 | 377821 | 3626 |
| `second/both_end/va_circ_A_n0_p0.1407` | cuda | 17 x 16 | RM240 | 796632 | 4679 |
| `second/both_end/va_circ_A_th_p0.1407_a` | cuda | 120 x 16 | RM240 | 796632 | 4679 |
| `second/both_end/va_circ_A_th_p0.1407_b` | cuda | 120 x 16 | RM240 | 796632 | 4679 |
| `second/density/va_circ_A_n0_p0.1407` | cuda | 17 x 16 | RM240 | 796632 | 4679 |
| `second/density/va_circ_A_n0_p0.1555` | cuda | 17 x 16 | RM240 | 796632 | 1827 |
| `second/density/va_circ_A_th_p0.1407_a` | cuda | 120 x 16 | RM240 | 796632 | 4679 |
| `second/density/va_circ_A_th_p0.1407_b` | cuda | 120 x 16 | RM240 | 796632 | 4679 |
| `second/density/va_circ_A_th_p0.1555` | cuda | 96 x 16 | RM240 | 796632 | 1827 |
| `second/pressure/va_circ_A_n0_p0.1407` | cuda | 17 x 16 | RM240 | 796632 | 4679 |
| `second/pressure/va_circ_A_th_p0.1407_a` | cuda | 120 x 16 | RM240 | 796632 | 4679 |
| `second/pressure/va_circ_A_th_p0.1407_b` | cuda | 120 x 16 | RM240 | 796632 | 4679 |
| `start/second/both_end/va_circ_A_n0_p0.1407` | cuda | 17 x 16 | RM240 | 796632 | 2760 |
| `start/second/both_end/va_circ_A_th_p0.1407_a` | cuda | 120 x 16 | RM240 | 796632 | 2760 |
| `start/second/both_end/va_circ_A_th_p0.1407_b` | cuda | 120 x 16 | RM240 | 796632 | 2760 |
| `start/second/density/va_circ_A_n0_p0.1407` | cuda | 17 x 16 | RM240 | 796632 | 2760 |
| `start/second/density/va_circ_A_th_p0.1407_a` | cuda | 120 x 16 | RM240 | 796632 | 2760 |
| `start/second/density/va_circ_A_th_p0.1407_b` | cuda | 120 x 16 | RM240 | 796632 | 2760 |
| `start/second/pressure/va_circ_A_n0_p0.1407` | cuda | 17 x 16 | RM240 | 796632 | 2760 |
| `start/second/pressure/va_circ_A_th_p0.1407_a` | cuda | 120 x 16 | RM240 | 796632 | 2760 |
| `start/second/pressure/va_circ_A_th_p0.1407_b` | cuda | 120 x 16 | RM240 | 796632 | 2760 |
| `stress/first/density/ha1_x0.95_f0` | cpu | 17 x 12 x 16 | MC99 | 377821 | 2505 |
| `stress/first/density/ha1x_x0.95_f0_s12` | cpu | 25 x 12 x 16 | MC99 | 377821 | 2687 |
| `stress/second/density/va_circ_A_n0_p0.1407` | cuda | 17 x 16 | RM240 | 796632 | 1895 |
| `stress/second/density/va_circ_A_th_p0.1407_a` | cuda | 120 x 16 | RM240 | 796632 | 1895 |
| `stress/second/density/va_circ_A_th_p0.1407_b` | cuda | 120 x 16 | RM240 | 796632 | 1895 |

Results of `source_end/out/second` computed again, ends as they were (only the speeds are stored):

| results in `source_end/ends/` | device | cells | time of the batch (s) |
|---|---|---|---|
| `second/both_end/speed_A_2th_p0.1407_a` | cuda | 120 | 3751 |
| `second/both_end/speed_A_n0_p0.1407` | cuda | 17 | 3751 |
| `second/both_end/speed_A_th_p0.1407_a` | cuda | 120 | 3751 |
| `second/both_end/speed_A_th_p0.1407_b` | cuda | 120 | 3751 |
| `second/density/speed_A_2th_p0.1407_a` | cuda | 120 | 3751 |
| `second/density/speed_A_n0_p0.1407` | cuda | 17 | 3751 |
| `second/density/speed_A_th_p0.1407_a` | cuda | 120 | 3751 |
| `second/density/speed_A_th_p0.1407_b` | cuda | 120 | 3751 |
| `second/pressure/speed_A_2th_p0.1407_a` | cuda | 120 | 3751 |
| `second/pressure/speed_A_n0_p0.1407` | cuda | 17 | 3751 |
| `second/pressure/speed_A_th_p0.1407_a` | cuda | 120 | 3751 |
| `second/pressure/speed_A_th_p0.1407_b` | cuda | 120 | 3751 |
| `second/density/speed_A_2th_p0.1555` | cuda | 96 | 1146 |
| `second/density/speed_A_n0_p0.1259` | cuda | 17 | 1146 |
| `second/density/speed_A_n0_p0.1555` | cuda | 17 | 1146 |
| `second/density/speed_A_th_p0.1259` | cuda | 96 | 1146 |
| `second/density/speed_A_th_p0.1555` | cuda | 96 | 1146 |

Single cells (processor); those in `grids/` and `fine/as_out/` have their ends as in `source_end/out`; those in `fine/` are at pump depths 0.0005 apart, around the onsets; those in `rounding/` too, with the wave at the start changed by the part of itself that the path names; those in `fine_end/` are of the third program, on grids that are finer next to the source end:

| result | runs | time (s) |
|---|---|---|
| `fine/as_out/first/both/cell_onset2_MC159` | 11 | 701 |
| `fine/as_out/first/both/cell_onset2_MC99` | 11 | 437 |
| `fine/as_out/first/both_end/cell_onset2_MC159` | 11 | 1503 |
| `fine/as_out/first/both_end/cell_onset2_MC239` | 11 | 764 |
| `fine/as_out/first/both_end/cell_onset2_MC59` | 6 | 183 |
| `fine/as_out/first/both_end/cell_onset2_MC99` | 6 | 901 |
| `fine/as_out/first/density/cell_onset2_MC159` | 6 | 567 |
| `fine/as_out/first/density/cell_onset2_MC99` | 6 | 325 |
| `fine/as_out/first/pressure/cell_onset2_MC159` | 11 | 1368 |
| `fine/as_out/first/pressure/cell_onset2_MC59` | 6 | 191 |
| `fine/as_out/first/pressure/cell_onset2_MC99` | 6 | 1034 |
| `fine/as_out/second/both/cell_onset2_RM240` | 6 | 867 |
| `fine/as_out/second/both/cell_onset2_RM360` | 6 | 1430 |
| `fine/as_out/second/both_end/cell_onset2_RM160` | 6 | 645 |
| `fine/as_out/second/both_end/cell_onset2_RM240` | 11 | 2866 |
| `fine/as_out/second/both_end/cell_onset2_RM360` | 11 | 3581 |
| `fine/as_out/second/both_end/cell_onset2_RM480` | 6 | 1581 |
| `fine/as_out/second/both_mirror/cell_onset2_RM160` | 6 | 384 |
| `fine/as_out/second/both_mirror/cell_onset2_RM240` | 6 | 765 |
| `fine/as_out/second/both_mirror/cell_onset2_RM360` | 11 | 1091 |
| `fine/as_out/second/density/cell_onset2_RM240` | 6 | 1118 |
| `fine/as_out/second/density/cell_onset2_RM360` | 11 | 1864 |
| `fine/as_out/second/density_w0.01/cell_onset2_RM240` | 6 | 926 |
| `fine/as_out/second/pressure/cell_onset2_RM160` | 6 | 679 |
| `fine/as_out/second/pressure/cell_onset2_RM240` | 11 | 2085 |
| `fine/as_out/second/pressure/cell_onset2_RM360` | 11 | 3228 |
| `fine/first/both_end/cell_onset2_MC159` | 6 | 699 |
| `fine/first/both_end/cell_onset2_MC239` | 6 | 1178 |
| `fine/first/both_end/cell_onset2_MC99` | 6 | 421 |
| `fine/first/density/cell_onset2_MC159` | 6 | 512 |
| `fine/first/density/cell_onset2_MC239` | 6 | 802 |
| `fine/first/density/cell_onset2_MC99` | 6 | 361 |
| `fine/first/density_w0.01/cell_onset2_MC159` | 6 | 1683 |
| `fine/first/density_w0.01/cell_onset2_MC239` | 11 | 1021 |
| `fine/first/density_w0.01/cell_onset2_MC99` | 6 | 925 |
| `fine/first/pressure/cell_onset2_MC159` | 6 | 907 |
| `fine/first/pressure/cell_onset2_MC99` | 6 | 904 |
| `fine/second/both_end/cell_onset2_RM240` | 6 | 3470 |
| `fine/second/both_end/cell_onset2_RM360` | 6 | 4695 |
| `fine/second/both_end/cell_onset2_RM480` | 6 | 3720 |
| `fine/second/density/cell_onset2_RM240` | 6 | 1618 |
| `fine/second/density/cell_onset2_RM360` | 11 | 2757 |
| `fine/second/density/cell_onset2_RM480` | 6 | 3748 |
| `fine/second/density_w0.01/cell_onset2_RM240` | 6 | 3743 |
| `fine/second/density_w0.01/cell_onset2_RM360` | 11 | 2365 |
| `fine/second/density_w0.01/cell_onset2_RM480` | 11 | 3322 |
| `fine/second/pressure/cell_onset2_RM240` | 6 | 3607 |
| `fine/second/pressure/cell_onset2_RM360` | 6 | 5104 |
| `fine/start/second/both_end/cell_onset2_RM240` | 6 | 1166 |
| `fine/start/second/both_end/cell_onset2_RM360` | 6 | 1801 |
| `fine/start/second/density/cell_onset2_RM240` | 11 | 1313 |
| `fine/start/second/density/cell_onset2_RM360` | 6 | 1941 |
| `fine/start/second/density_w0.01/cell_onset2_RM240` | 11 | 993 |
| `fine/start/second/pressure/cell_onset2_RM240` | 6 | 1340 |
| `fine/start/second/pressure/cell_onset2_RM360` | 6 | 1697 |
| `fine/start/stress/second/density/cell_onset2_RM240` | 11 | 1464 |
| `fine/start/stress/second/density/cell_onset2_RM360` | 11 | 2017 |
| `fine/stress/first/density/cell_onset2_MC159` | 6 | 610 |
| `fine/stress/first/density/cell_onset2_MC239` | 6 | 880 |
| `fine/stress/first/density/cell_onset2_MC99` | 6 | 394 |
| `fine/stress/second/density/cell_onset2_RM240` | 6 | 2024 |
| `fine/stress/second/density/cell_onset2_RM360` | 6 | 2650 |
| `fine/stress/second/density/cell_onset2_RM480` | 6 | 3105 |
| `fine/third/cell_onset2_N105` | 33 | 245 |
| `fine/third/cell_onset2_N105_w0.01` | 33 | 290 |
| `fine/third/cell_onset2_N210` | 33 | 688 |
| `fine/third/cell_onset2_N210_w0.01` | 33 | 869 |
| `fine/third/cell_onset2_N420` | 33 | 1901 |
| `fine/third/cell_onset2_N420_w0.01` | 33 | 2289 |
| `fine_end/cell_onset2_N105_r10_both` | 9 | 1369 |
| `fine_end/cell_onset2_N105_r10_equation` | 11 | 1863 |
| `fine_end/cell_onset2_N105_r10_inside` | 11 | 1881 |
| `fine_end/cell_onset2_N105_r10_pressure` | 9 | 1401 |
| `fine_end/cell_onset2_N105_r1_both` | 9 | 350 |
| `fine_end/cell_onset2_N105_r1_equation` | 11 | 364 |
| `fine_end/cell_onset2_N105_r1_inside` | 11 | 372 |
| `fine_end/cell_onset2_N105_r1_pressure` | 9 | 366 |
| `fine_end/cell_onset2_N105_r4_both` | 9 | 715 |
| `fine_end/cell_onset2_N105_r4_equation` | 11 | 770 |
| `fine_end/cell_onset2_N105_r4_inside` | 11 | 778 |
| `fine_end/cell_onset2_N105_r4_pressure` | 9 | 805 |
| `fine_end/cell_onset2_N210_r4_both` | 9 | 1397 |
| `fine_end/cell_onset2_N210_r4_equation` | 11 | 1604 |
| `fine_end/cell_onset2_N210_r4_inside` | 11 | 1608 |
| `fine_end/cell_onset2_N210_r4_pressure` | 9 | 1323 |
| `first/both_end/cell_onset2_MC159` | 15 | 721 |
| `first/both_end/cell_onset2_MC239` | 15 | 1525 |
| `first/both_end/cell_onset2_MC99` | 15 | 358 |
| `first/both_end/cell_onset_MC159` | 8 | 886 |
| `first/density/cell_onset2_MC159` | 15 | 708 |
| `first/density/cell_onset2_MC239` | 15 | 1499 |
| `first/density/cell_onset2_MC99` | 15 | 359 |
| `first/density_w0.01/cell_onset2_MC159` | 15 | 796 |
| `first/density_w0.01/cell_onset2_MC99` | 15 | 386 |
| `first/density_w0.01/cell_onset_MC159` | 8 | 792 |
| `first/density_w0.01/cell_onset_MC99` | 8 | 397 |
| `first/pressure/cell_onset2_MC159` | 15 | 822 |
| `first/pressure/cell_onset2_MC99` | 15 | 400 |
| `grids/first/both_end/cell_onset2_MC239` | 15 | 528 |
| `grids/first/both_end/cell_onset2_MC59` | 15 | 104 |
| `grids/first/pressure/cell_onset2_MC59` | 15 | 120 |
| `grids/second/both_end/cell_onset2_RM160` | 15 | 394 |
| `grids/second/both_end/cell_onset2_RM480` | 15 | 1926 |
| `grids/second/both_mirror/cell_onset2_RM160` | 15 | 359 |
| `grids/second/pressure/cell_onset2_RM160` | 15 | 578 |
| `grids/third/cell_onset2_N420` | 27 | 3675 |
| `rounding/1e-11/second/density/cell_onset2_RM480` | 6 | 2967 |
| `rounding/1e-11/stress/second/density/cell_onset2_RM480` | 6 | 3128 |
| `rounding/1e-12/first/both_end/cell_onset2_MC159` | 3 | 548 |
| `rounding/1e-12/first/both_end/cell_onset2_MC239` | 3 | 756 |
| `rounding/1e-12/first/density/cell_onset2_MC159` | 4 | 533 |
| `rounding/1e-12/first/density/cell_onset2_MC239` | 3 | 798 |
| `rounding/1e-12/second/both_end/cell_onset2_RM240` | 4 | 1462 |
| `rounding/1e-12/second/both_end/cell_onset2_RM360` | 4 | 1890 |
| `rounding/1e-12/second/both_end/cell_onset2_RM480` | 4 | 2279 |
| `rounding/1e-12/second/density/cell_onset2_RM240` | 5 | 1472 |
| `rounding/1e-12/second/density/cell_onset2_RM360` | 4 | 1900 |
| `rounding/1e-12/second/density/cell_onset2_RM480` | 6 | 2958 |
| `rounding/1e-12/stress/first/density/cell_onset2_MC159` | 4 | 578 |
| `rounding/1e-12/stress/first/density/cell_onset2_MC239` | 3 | 897 |
| `rounding/1e-12/stress/second/density/cell_onset2_RM240` | 4 | 1538 |
| `rounding/1e-12/stress/second/density/cell_onset2_RM360` | 4 | 1951 |
| `rounding/1e-12/stress/second/density/cell_onset2_RM480` | 6 | 3133 |
| `rounding/1e-12/third/cell_onset2_N105` | 9 | 152 |
| `rounding/1e-12/third/cell_onset2_N210` | 9 | 339 |
| `rounding/1e-12/third/cell_onset2_N420` | 9 | 800 |
| `rounding/1e-13/second/density/cell_onset2_RM480` | 6 | 2970 |
| `rounding/1e-13/stress/second/density/cell_onset2_RM480` | 6 | 3118 |
| `rounding/1e-14/second/both_end/cell_onset2_RM480` | 4 | 2923 |
| `rounding/1e-14/second/density/cell_onset2_RM480` | 6 | 2964 |
| `rounding/1e-14/stress/second/density/cell_onset2_RM480` | 6 | 3119 |
| `rounding/3e-14/second/density/cell_onset2_RM480` | 6 | 2969 |
| `rounding/3e-14/stress/second/density/cell_onset2_RM480` | 6 | 3114 |
| `second/both_end/cell_onset2_RM240` | 15 | 1226 |
| `second/both_end/cell_onset2_RM360` | 15 | 1824 |
| `second/both_end/cell_onset2_RM480` | 15 | 2079 |
| `second/density/cell_onset2_RM240` | 15 | 1226 |
| `second/density/cell_onset2_RM360` | 15 | 1816 |
| `second/density/cell_onset2_RM480` | 15 | 2064 |
| `second/density_w0.01/cell_onset2_RM240` | 15 | 966 |
| `second/pressure/cell_onset2_RM240` | 15 | 1354 |
| `second/pressure/cell_onset2_RM360` | 15 | 1967 |
| `start/second/both_end/cell_onset2_RM240` | 15 | 1236 |
| `start/second/both_end/cell_onset2_RM360` | 15 | 2506 |
| `start/second/density/cell_onset2_RM240` | 15 | 1253 |
| `start/second/density/cell_onset2_RM360` | 15 | 2480 |
| `start/second/density_w0.01/cell_onset2_RM240` | 15 | 1453 |
| `start/second/density_w0.01/cell_onset_RM240` | 8 | 1153 |
| `start/second/pressure/cell_onset2_RM240` | 15 | 1749 |
| `start/second/pressure/cell_onset2_RM360` | 15 | 1761 |
| `start/stress/second/density/cell_onset2_RM240` | 15 | 1384 |
| `start/stress/second/density/cell_onset2_RM360` | 15 | 2054 |
| `stress/first/density/cell_onset2_MC159` | 15 | 415 |
| `stress/first/density/cell_onset2_MC239` | 15 | 628 |
| `stress/first/density/cell_onset2_MC99` | 15 | 263 |
| `stress/second/density/cell_onset2_RM240` | 15 | 2082 |
| `stress/second/density/cell_onset2_RM360` | 15 | 2692 |
| `stress/second/density/cell_onset2_RM480` | 15 | 3159 |

`front.py` (processor; four cells for 0.8 of a slot):

| result | time steps kept | time step |
|---|---|---|
| `front_both_end_RM240` | 371 | 0.001349 |
| `front_density_RM240` | 371 | 0.001349 |
| `front_density_RM240_middle` | 370 | 0.001349 |
| `front_density_RM360` | 555 | 0.000900 |
| `front_density_RM360_middle` | 556 | 0.000900 |
| `front_density_RM480` | 741 | 0.000675 |
| `front_density_RM480_middle` | 741 | 0.000675 |
| `front_pressure_RM240` | 371 | 0.001349 |

`sizes.py` (processor; the third program, 105 grid cells, depth 0.1440, ten sizes of the wave in three forms):

| result | runs | time steps in a carrier period | range of fluid speed of the switch | time (s) |
|---|---|---|---|---|
| `sizes_p0.1440_N105_n1_w0.01` | 30 | 1414 | 0.01 | 119 |
| `sizes_p0.1440_N105_n1_w0` | 30 | 1414 | 0 | 117 |
| `sizes_p0.1440_N105_n2_w0.005` | 30 | 2828 | 0.005 | 299 |
| `sizes_p0.1440_N105_n4_w0.01` | 30 | 5656 | 0.01 | 454 |
| `sizes_p0.1440_N105_n4_w0` | 30 | 5656 | 0 | 442 |

`links.py` (processor; the noise-free half adder at depth 0.1407 with three settings, its start only): `links_first` (MC99, first slot) and `links_second` (RM240, up to t = 48).
