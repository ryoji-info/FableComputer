# Provenance of the stored results

For every stored result of the package: the job, where it ran (machine and device), the number of time steps and the run time. Written on 19 December 2026 by the AI agent that assembled the package, from the result files themselves (fields `device`, `nsteps`, `seconds`) and, for `ha/r11_out`, from the study's run logs of each job (`<job>.log`, one progress line every 18,000 steps). The logs are not in the package because their last line ends with a local path; nothing else in them is left out here. Run time is wall-clock time in seconds; a job that was stopped and resumed from its checkpoint ran in several pieces, and the time given is the sum of the pieces (each piece counts from its own start).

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
