## Tables

All numbers are those of the blind recount (`blind\recount8_first.json`); the driver's are the same. F is given twice: **plan** = 0.5 (parity: 1.0) over the spread of the tuning rows, as the plan's Section 1.3 defines it;
**test** = the same over the rms of v - c of the test rows at noise scale 1, which the driver's answers use. In brackets: the chance error of the plan's F in per cent.

### Table 1. Sign input and bursts on or off, held and changing weights

| set | K | step units: spread (tuning reads) | F plain: plan; test | F parity: plan; test | scale 1: reads; wrong plain; parity | scale 2: reads; wrong plain; parity | works by the plan's rule |
|---|---|---|---|---|---|---|---|
| R-SG-85 | 1 | 0.0148 (1024) | 33.74 (2); 33.83 | 67.49; 67.65 | 16,384; 0; 0 | 8,192; 0; 0 | yes |
| R-SG-85 | 2 | 0.0211 (512) | 23.75 (3); 23.91 | 47.49; 47.82 | 8,192; 0; 0 | 4,096; 0; 0 | yes |
| R-SG-85 | 4 | 0.0300 (256) | 16.68 (4); 16.60 | 33.36; 33.20 | 4,096; 0; 0 | 2,048; 0; 0 | yes |
| R-SG-85 | 8 | 0.0408 (128) | 12.26 (6); 11.74 | 24.52; 23.47 | 2,048; 0; 0 | 1,024; 0; 0 | yes |
| R-SG-85 | 16 | 0.0581 (64) | 8.61 (9); 8.12 | 17.22; 16.25 | 1,024; 0; 0 | 512; 0; 0 | yes |
| R-SG-85 | 32 | 0.0779 (32) | 6.42 (12); 5.92 | 12.84; 11.83 | 512; 0; 0 | 256; 1; 0 | yes |
| R-SG-85 | 64 | 0.1078 (16) | 4.64 (18); 4.51 | 9.27; 9.02 | 256; 0; 0 | 128; 4; 0 | yes |
| R-SG-40 | 1 | 0.0202 (1024) | 24.77 (2); 24.18 | 49.53; 48.36 | 16,384; 0; 0 | 8,192; 0; 0 | yes |
| R-SG-40 | 2 | 0.0291 (512) | 17.16 (3); 17.17 | 34.32; 34.34 | 8,192; 0; 0 | 4,096; 0; 0 | yes |
| R-SG-40 | 4 | 0.0399 (256) | 12.54 (4); 12.12 | 25.08; 24.24 | 4,096; 0; 0 | 2,048; 0; 0 | yes |
| R-SG-40 | 8 | 0.0526 (128) | 9.50 (6); 8.57 | 19.00; 17.14 | 2,048; 0; 0 | 1,024; 0; 0 | yes |
| R-SG-40 | 16 | 0.0748 (64) | 6.68 (9); 5.98 | 13.36; 11.95 | 1,024; 0; 0 | 512; 1; 0 | yes |
| R-SG-40 | 32 | 0.0952 (32) | 5.25 (12); 4.12 | 10.50; 8.24 | 512; 0; 0 | 256; 5; 0 | yes |
| R-SG-40 | 64 | 0.1165 (16) | 4.29 (18); 2.93 | 8.58; 5.87 | 256; 1; 0 | 128; 15; 0 | yes |
| R-OO-85 | 1 | 0.0154 (1024) | 32.38 (2); 32.79 | - | 16,384; 0; - | 8,192; 0; - | yes |
| R-OO-85 | 2 | 0.0214 (512) | 23.40 (3); 23.03 | - | 8,192; 0; - | 4,096; 0; - | yes |
| R-OO-85 | 4 | 0.0297 (256) | 16.83 (4); 16.32 | - | 4,096; 0; - | 2,048; 0; - | yes |
| R-OO-85 | 8 | 0.0409 (128) | 12.21 (6); 11.54 | - | 2,048; 0; - | 1,024; 0; - | yes |
| R-OO-85 | 16 | 0.0561 (64) | 8.91 (9); 8.04 | - | 1,024; 0; - | 512; 0; - | yes |
| R-OO-85 | 32 | 0.0896 (32) | 5.58 (12); 5.79 | - | 512; 0; - | 256; 0; - | yes |
| R-OO-85 | 64 | 0.1299 (16) | 3.85 (18); 3.92 | - | 256; 1; - | 128; 5; - | **no** |
| R-OO-40 | 1 | 0.0219 (1024) | 22.82 (2); 23.09 | - | 16,384; 0; - | 8,192; 0; - | yes |
| R-OO-40 | 2 | 0.0299 (512) | 16.70 (3); 16.40 | - | 8,192; 0; - | 4,096; 0; - | yes |
| R-OO-40 | 4 | 0.0430 (256) | 11.64 (4); 11.45 | - | 4,096; 0; - | 2,048; 0; - | yes |
| R-OO-40 | 8 | 0.0568 (128) | 8.80 (6); 8.10 | - | 2,048; 0; - | 1,024; 0; - | yes |
| R-OO-40 | 16 | 0.0811 (64) | 6.16 (9); 5.86 | - | 1,024; 0; - | 512; 2; - | yes |
| R-OO-40 | 32 | 0.1110 (32) | 4.50 (12); 4.07 | - | 512; 0; - | 256; 13; - | yes |
| R-OO-40 | 64 | 0.1537 (16) | 3.25 (18); 3.03 | - | 256; 1; - | 128; 23; - | **no** |
| S-SG-85 | 1 | 0.0141 (512) | 35.36 (3); 33.14 | 70.72; 66.28 | 8,192; 0; 0 | 4,096; 0; 0 | yes |
| S-SG-85 | 2 | 0.0205 (256) | 24.36 (4); 23.29 | 48.73; 46.58 | 4,096; 0; 0 | 2,048; 0; 0 | yes |
| S-SG-85 | 4 | 0.0293 (128) | 17.04 (6); 16.64 | 34.07; 33.28 | 2,048; 0; 0 | 1,024; 0; 0 | yes |
| S-SG-85 | 8 | 0.0388 (64) | 12.90 (9); 11.52 | 25.80; 23.04 | 1,024; 0; 0 | 512; 0; 0 | yes |
| S-SG-85 | 16 | 0.0482 (32) | 10.38 (12); 7.88 | 20.75; 15.76 | 512; 0; 0 | 256; 0; 0 | yes |
| S-SG-85 | 32 | 0.0613 (16) | 8.16 (18); 5.39 | 16.31; 10.78 | 256; 0; 0 | 128; 1; 0 | yes |
| S-SG-85 | 64 | - (0) | -; 3.75 | -; 7.50 | 128; 1; 0 | 64; 3; 0 | not decided (no noise-free read) |
| S-SG-40 | 1 | 0.0203 (512) | 24.66 (3); 24.11 | 49.31; 48.22 | 8,192; 0; 0 | 4,096; 0; 0 | yes |
| S-SG-40 | 2 | 0.0288 (256) | 17.38 (4); 17.15 | 34.75; 34.31 | 4,096; 0; 0 | 2,048; 0; 0 | yes |
| S-SG-40 | 4 | 0.0406 (128) | 12.33 (6); 12.29 | 24.66; 24.58 | 2,048; 0; 0 | 1,024; 0; 0 | yes |
| S-SG-40 | 8 | 0.0578 (64) | 8.65 (9); 8.77 | 17.30; 17.53 | 1,024; 0; 0 | 512; 0; 0 | yes |
| S-SG-40 | 16 | 0.0849 (32) | 5.89 (12); 6.08 | 11.78; 12.15 | 512; 0; 0 | 256; 0; 0 | yes |
| S-SG-40 | 32 | 0.1069 (16) | 4.68 (18); 4.41 | 9.35; 8.82 | 256; 0; 0 | 128; 1; 0 | yes |
| S-SG-40 | 64 | - (0) | -; 3.19 | -; 6.39 | 128; 0; 0 | 64; 8; 0 | not decided (no noise-free read) |

### Table 2. Two bits per slot (v, c and spread in thirds of a step; noise scale 1)

| set | K | spread (tuning reads) | F plain: plan; test | F parity: plan; test | reads | wrong plain | wrong parity | without the table, no noise: wrong | works |
|---|---|---|---|---|---|---|---|---|---|
| B2-SG-85 | 1 | 0.0440 (512) | 11.37; 10.84 | 22.75; 21.69 | 8,192 | 0 | 0 | 0 | yes |
| B2-SG-85 | 2 | 0.0651 (256) | 7.68; 7.74 | 15.35; 15.49 | 4,096 | 0 | 0 | 0 | yes |
| B2-SG-85 | 4 | 0.0911 (128) | 5.49; 5.47 | 10.97; 10.93 | 2,048 | 0 | 0 | 2 | yes |
| B2-SG-85 | 8 | 0.1155 (64) | 4.33; 3.87 | 8.65; 7.74 | 1,024 | 0 | 0 | 38 | yes |
| B2-SG-85 | 16 | 0.1711 (32) | 2.92; 2.74 | 5.84; 5.49 | 512 | 4 | 0 | 75 | yes |
| B2-SG-40 | 1 | 0.0633 (512) | 7.89; 7.75 | 15.79; 15.50 | 8,192 | 0 | 0 | 0 | yes |
| B2-SG-40 | 2 | 0.0933 (256) | 5.36; 5.57 | 10.71; 11.13 | 4,096 | 0 | 0 | 0 | yes |
| B2-SG-40 | 4 | 0.1359 (128) | 3.68; 3.97 | 7.36; 7.94 | 2,048 | 1 | 0 | 0 | yes |
| B2-SG-40 | 8 | 0.1829 (64) | 2.73; 2.75 | 5.47; 5.51 | 1,024 | 2 | 0 | 2 | yes |
| B2-SG-40 | 16 | 0.2406 (32) | 2.08; 2.00 | 4.16; 3.99 | 512 | 24 | 0 | 10 | yes |
| B2-OO-85 | 1 | 0.0467 (512) | 10.71; 10.74 | - | 4,096 | 0 | - | 0 | yes |
| B2-OO-85 | 2 | 0.0674 (256) | 7.42; 7.64 | - | 2,048 | 0 | - | 105 | yes |
| B2-OO-85 | 4 | 0.0956 (128) | 5.23; 5.39 | - | 1,024 | 0 | - | 182 | yes |
| B2-OO-85 | 8 | 0.1402 (64) | 3.57; 3.76 | - | 512 | 1 | - | 170 | **no** |
| B2-OO-85 | 16 | 0.2026 (32) | 2.47; 2.68 | - | 256 | 1 | - | 124 | **no** |
| B2-OO-40 | 1 | 0.0674 (512) | 7.42; 7.67 | - | 4,096 | 0 | - | 0 | yes |
| B2-OO-40 | 2 | 0.0937 (256) | 5.34; 5.42 | - | 2,048 | 0 | - | 0 | yes |
| B2-OO-40 | 4 | 0.1400 (128) | 3.57; 3.85 | - | 1,024 | 0 | - | 26 | yes |
| B2-OO-40 | 8 | 0.2023 (64) | 2.47; 2.85 | - | 512 | 0 | - | 57 | yes |
| B2-OO-40 | 16 | 0.2708 (32) | 1.85; 2.19 | - | 256 | 6 | - | 77 | **no** |

### Table 3. One slot per activation, not rounded (A8; error e = v - sum of t x, in steps)

| set | K | reads | rms of e without noise; with | rms of the sum | ratio in dB without noise; with |
|---|---|---|---|---|---|
| A8-85 | 16 | 256 | 0.000027; 0.0654 | 1.844 | 96.7; 29.0 |
| A8-85 | 64 | 64 | 0.000054; 0.1208 | 3.349 | 95.9; 28.9 |
| A8-40 | 16 | 256 | 0.000019; 0.0861 | 1.950 | 100.2; 27.1 |
| A8-40 | 64 | 64 | 0.000038; 0.1759 | 3.947 | 100.4; 27.0 |

### Table 4. Unequal arms (length errors with a standard deviation of 1 %, no trim, noise scale 1)

| set | K | reads (rows with different arms) | with noise: wrong plain; parity | from the table, no noise: wrong plain; parity | rms of v - c with noise; from the table; noise alone | mean of v - c |
|---|---|---|---|---|---|---|
| U-85 | 1 | 8,192 (512) | 0; 0 | 0; 0 | 0.043; 0.041; 0.015 | -0.0007 |
| U-85 | 2 | 4,096 (256) | 0; 0 | 0; 0 | 0.061; 0.058; 0.021 | -0.0014 |
| U-85 | 4 | 2,048 (128) | 0; 0 | 0; 0 | 0.087; 0.081; 0.030 | -0.0028 |
| U-85 | 8 | 1,024 (64) | 0; 0 | 0; 0 | 0.124; 0.116; 0.043 | -0.0057 |
| U-85 | 16 | 512 (32) | 0; 0 | 0; 0 | 0.169; 0.161; 0.062 | -0.0114 |
| U-85 | 32 | 256 (16) | 9; 0 | 8; 0 | 0.237; 0.222; 0.088 | -0.0228 |
| U-40 | 1 | 8,192 (512) | 0; 0 | 0; 0 | 0.051; 0.047; 0.021 | +0.0013 |
| U-40 | 2 | 4,096 (256) | 0; 0 | 0; 0 | 0.072; 0.066; 0.029 | +0.0027 |
| U-40 | 4 | 2,048 (128) | 0; 0 | 0; 0 | 0.102; 0.093; 0.042 | +0.0054 |
| U-40 | 8 | 1,024 (64) | 0; 0 | 0; 0 | 0.145; 0.134; 0.059 | +0.0108 |
| U-40 | 16 | 512 (32) | 8; 0 | 3; 0 | 0.205; 0.191; 0.084 | +0.0216 |
| U-40 | 32 | 256 (16) | 16; 0 | 14; 0 | 0.273; 0.264; 0.113 | +0.0431 |

### Table 5. Trim of arm P's inner S gate (arm N nominal): every zero of v within -0.25 to +0.25

| friction (ps) | length error of P | zero cell | v, w without trim | zeros of v found in the scan of 21 points | shift taken (driver and recount) | w left there |
|---|---|---|---|---|---|---|
| 0.85 | -2 % | zero-high | +0.0512, +0.1307 | -0.1337 | -0.1337 | +0.0156 |
| 0.85 | -2 % | zero-low | +0.0536, -0.0235 | **none** (smallest size of v: 0.0142) | - | - |
| 0.85 | -1 % | zero-high | +0.0292, +0.0654 | -0.0690 | -0.0690 | +0.0063 |
| 0.85 | -1 % | zero-low | +0.0256, -0.0126 | **two:** -0.2443, -0.1371 | -0.1372 | +0.1128 |
| 0.85 | +1 % | zero-high | -0.0364, -0.0642 | +0.0741 | +0.0741 | -0.0030 |
| 0.85 | +1 % | zero-low | -0.0233, +0.0139 | +0.0913 | +0.0913 | -0.0626 |
| 0.85 | +2 % | zero-high | -0.0798, -0.1258 | +0.1542 | +0.1542 | -0.0022 |
| 0.85 | +2 % | zero-low | -0.0443, +0.0288 | +0.1707 | +0.1707 | -0.1092 |
| 0.40 | -2 % | zero-high | +0.0699, +0.1063 | -0.1478 | -0.1478 | +0.0143 |
| 0.40 | -2 % | zero-low | +0.0596, -0.0022 | -0.0882 | -0.0882 | +0.0812 |
| 0.40 | -1 % | zero-high | +0.0367, +0.0522 | -0.0766 | -0.0766 | +0.0057 |
| 0.40 | -1 % | zero-low | +0.0292, -0.0019 | -0.0450 | -0.0450 | +0.0399 |
| 0.40 | +1 % | zero-high | -0.0400, -0.0499 | +0.0825 | +0.0825 | -0.0026 |
| 0.40 | +1 % | zero-low | -0.0281, +0.0034 | +0.0468 | +0.0468 | -0.0382 |
| 0.40 | +2 % | zero-high | -0.0831, -0.0971 | +0.1719 | +0.1719 | -0.0018 |
| 0.40 | +2 % | zero-low | -0.0549, +0.0081 | +0.0952 | +0.0952 | -0.0744 |

### Table 6. T0

| what | 0.85 ps | 0.40 ps |
|---|---|---|
| step; axis (degrees) | 0.57907; -33.679 | 0.40212; -45.600 |
| largest size of y_N + y_P (steps), H; L | 3.9e-10; 3.1e-11 | 7.8e-11; 7.2e-11 |
| histories, along: on or off; sign (steps) | 2.9e-06; 4.4e-07 | 1.3e-05; 1.8e-08 |
| first slot after a change of weight, along; across (steps) | 0.0014; 0.0009 | 0.0020; 0.0012 |
| sizes that change in every slot, largest size of the difference (steps, 4 rows) | 4.1e-06 | 8.8e-06 |
| g_1; g_2 | 0.26073; 0.55924 | 0.28121; 0.59128 |
| weight on the inner gate alone, outer gates at +0.2; +0.6; +1.0: share of the step | 0.9825; 0.9704; 0.9410 | 0.9575; 0.9528; 0.9309 |

### Table 7. Stored rows run again with the code's own engine

| set | rows run again | kinds of row | largest difference of an output |
|---|---|---|---|
| R-SG-85 | 30 | test_n2 10, test_n1 12, tune_nf 4, tune_n1 4 | 6.9e-13 |
| R-SG-40 | 158 | test_n1 140, test_n2 10, tune_nf 4, tune_n1 4 | 7.0e-13 |
| R-OO-85 | 158 | test_n2 10, test_n1 140, tune_nf 4, tune_n1 4 | 6.9e-13 |
| R-OO-40 | 158 | test_n1 140, test_n2 10, tune_n1 4, tune_nf 4 | 7.0e-13 |
| U-85 | 532 | trim 10, table 6, test_n1 516 | 7.0e-13 |
| U-40 | 725 | trim 10, table 6, test_n1 709 | 7.0e-13 |
| S-SG-85 | 158 | test_n2 10, test_n1 140, tune_nf 4, tune_n1 4 | 7.0e-13 |
| S-SG-40 | 30 | test_n1 12, test_n2 10, tune_nf 4, tune_n1 4 | 6.9e-13 |
| B2-SG-85 | 114 | tune_n1 4, test_n1 106, tune_nf 4 | 7.0e-13 |
| B2-SG-40 | 573 | tune_n1 4, test_n1 565, tune_nf 4 | 7.1e-13 |
| B2-OO-85 | 51 | test_n1 43, tune_nf 4, tune_n1 4 | 6.9e-13 |
| B2-OO-40 | 208 | test_n1 200, tune_nf 4, tune_n1 4 | 7.0e-13 |
| A8-85 | 18 | test_n1 12, twin_nf 6 | 6.9e-13 |
| A8-40 | 18 | test_n1 12, twin_nf 6 | 7.0e-13 |
| T0-85 | 21 | c 4, d 6, a 2, b 5, e 4 | 6.6e-13 |
| T0-40 | 21 | c 4, a 2, b 5, d 6, e 4 | 6.5e-13 |

Samples: A: 394 rows, outputs 7.0e-13, speed 5.0e-13, density 4.7e-12; B: 1575 rows, outputs 7.0e-13, speed 5.0e-13, density 5.0e-13; C: 1004 rows, outputs 7.1e-13, speed 5.0e-13, density 5.0e-13. 105 of 105 batches of the plan are done. The stored outputs have 12 digits, so 5e-13 for the real and for the imaginary part (7.1e-13 for the size) is their rounding. The density difference of 4.7e-12 is one held row without a burst: its lowest density is above 1, so 12 digits leave 11 decimals.

### Table 8. What was compared

| check | program | result |
|---|---|---|
| counts and facts of `result8_first.json` against the blind recount | `compare8.py` | 1,436 compared, 1 different |
| numbers of `result8_first.json` against the blind recount | `compare8.py` | 3,535 compared; largest difference of a spread, F, rms, mean or extreme of v - c 4e-14 |
| rows against the plan (blind) | `check_rows8.py` | 57 checks, 0 failed |
| seeds and draws made anew, frozen axes, base size, additions (not blind) | `compare8b.py` | 29 checks, 0 failed |
| small checks (not blind) | `extra_checks8.py` | 9 checks, 0 failed |
| numbers printed in the tables of the driver's `REPORT.md` | `check_report8.py` | 3,658 checked, 3 not the same (all explained above) |
| statements of `FOR_THE_PAPER.md` and of the answers | `check_claims8.py` | 41 checked, 1 not right as it stands |
| plan 2.7 (i), other stored rows of Part VII's sets HS | `tests_again8.py` | 12 rows, largest difference of an output 6.7e-13 |
| stored rows with noise through `sim8.py`, random numbers drawn by my own lines | `tests_again8.py` | 6 rows, largest difference of an output 7.0e-13 |
| stored rows of the addition `fine` | `tests_again8.py` | 4 rows, largest difference of an output 6.2e-13 |
| plan 2.7 (iii), step on 214, 428, 642 cells, 0.85 ps | `tests_again8.py` | 0.57907, 0.57130, 0.56979; on fine cells 0.56858, so 214 cells give +1.84 %; largest difference from the driver 2e-16 |
| plan 2.7 (iii), step on 214, 428, 642 cells, 0.40 ps | `tests_again8.py` | 0.40212, 0.39691, 0.39591; on fine cells 0.39511, so 214 cells give +1.77 %; largest difference from the driver 4e-16 |
