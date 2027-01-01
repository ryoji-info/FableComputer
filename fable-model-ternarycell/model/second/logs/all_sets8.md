### Wrong reads at thermal noise (noise scale 1), test groups

Sign input (SG): wrong with the parity decoding; wrong with the plain decoding, of the reads. Bursts on or off (OO): plain decoding. -85: friction time 0.85 ps, -40: 0.40 ps.

| set | K = 1 | K = 2 | K = 4 | K = 8 | K = 16 | K = 32 | K = 64 | works up to |
|---|---|---|---|---|---|---|---|---|
| R-SG-85 | 0; 0 of 16,384 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 0 of 512 | 0; 0 of 256 | K = 64 (the largest counted) |
| R-SG-40 | 0; 0 of 16,384 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 0 of 512 | 0; 2 of 256 | K = 64 (the largest counted) |
| R-OO-85 | 0 of 16,384 | 0 of 8,192 | 0 of 4,096 | 0 of 2,048 | 0 of 1,024 | 0 of 512 | 0 of 256 | K = 64 (the largest counted) |
| R-OO-40 | 0 of 16,384 | 0 of 8,192 | 0 of 4,096 | 0 of 2,048 | 0 of 1,024 | 0 of 512 | 1 of 256 | K = 32 |
| U-85 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 4 of 512 | 0; 14 of 256 | - | - |
| U-40 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 2 of 1,024 | 0; 15 of 512 | 0; 27 of 256 | - | - |
| S-SG-85 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 0 of 512 | 0; 0 of 256 | 0; 0 of 128 | K = 64 (the largest counted) |
| S-SG-40 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 0 of 512 | 0; 0 of 256 | 0; 0 of 128 | K = 64 (the largest counted) |
| B2-SG-85 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 4 of 512 | - | - | K = 16 (the largest counted) |
| B2-SG-40 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 4 of 1,024 | 0; 26 of 512 | - | - | K = 16 (the largest counted) |
| B2-OO-85 | 0 of 4,096 | 0 of 2,048 | 0 of 1,024 | 0 of 512 | 5 of 256 | - | - | K = 8 |
| B2-OO-40 | 0 of 4,096 | 0 of 2,048 | 0 of 1,024 | 5 of 512 | 6 of 256 | - | - | K = 4 |

### Wrong reads at twice the thermal noise (noise scale 2)

| set | K = 1 | K = 2 | K = 4 | K = 8 | K = 16 | K = 32 | K = 64 | arm rows, lost |
|---|---|---|---|---|---|---|---|---|
| R-SG-85 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 0 of 512 | 0; 0 of 256 | 0; 5 of 128 | 1024, 0 |
| R-SG-40 | 0; 0 of 8,184 | 0; 0 of 4,088 | 0; 0 of 2,040 | 0; 0 of 1,016 | 0; 0 of 504 | 0; 5 of 248 | 0; 14 of 120 | 1024, 2 |
| R-OO-85 | 0 of 8,192 | 0 of 4,096 | 0 of 2,048 | 0 of 1,024 | 0 of 512 | 4 of 256 | 8 of 128 | 1024, 0 |
| R-OO-40 | 0 of 8,166 | 0 of 4,070 | 0 of 2,022 | 0 of 998 | 0 of 486 | 5 of 230 | 14 of 114 | 1024, 2 |
| S-SG-85 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 0 of 512 | 0; 0 of 256 | 0; 0 of 128 | 0; 0 of 64 | 512, 0 |
| S-SG-40 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 0 of 512 | 0; 0 of 256 | 0; 3 of 128 | 0; 4 of 64 | 512, 0 |

### Step, F and Gaussian estimates

F: distance from a count to the threshold over the spread of the read (plain 0.5 steps, parity 1 step; B2 sets in thirds of a step). The estimates take the spread of the test reads of one cell, normal noise and a variance that grows with K. They are not counts.

| set | step | angle (deg) | F of one cell, plain: tuning reads; test reads | F of 16 cells, plain: tuning reads; test reads | largest K with an estimated rate below 1e-6: plain; parity | below 1e-9: plain; parity |
|---|---|---|---|---|---|---|
| R-SG-85 | 0.57354 | -33.519 | 33.4; 34.0 | 6.80; 8.61 | 48; 192 | 30; 123 |
| R-SG-40 | 0.39795 | -45.558 | 25.7; 24.9 | 7.63; 6.23 | 25; 103 | 16; 66 |
| R-OO-85 | 0.57355 | -33.519 | 34.2; 32.9 | 8.82; 8.17 | 45; - | 29; - |
| R-OO-40 | 0.39796 | -45.557 | 24.4; 23.5 | 7.03; 5.86 | 23; - | 14; - |
| S-SG-85 | 0.57319 | -33.511 | 35.0; 33.6 | 8.52; 8.52 | 47; 188 | 30; 120 |
| S-SG-40 | 0.39754 | -45.515 | 25.0; 24.5 | 5.17; 6.07 | 25; 100 | 16; 64 |
| B2-SG-85 | 0.57354 | -33.519 | 10.6; 10.9 | 2.56; 2.73 | 4; 19 | 3; 12 |
| B2-SG-40 | 0.39795 | -45.558 | 7.8; 7.9 | 2.02; 2.00 | 2; 10 | 1; 6 |
| B2-OO-85 | 0.57355 | -33.519 | 11.2; 10.7 | 2.37; 2.57 | 4; - | 3; - |
| B2-OO-40 | 0.39796 | -45.557 | 7.8; 7.8 | 2.07; 2.15 | 2; - | 1; - |

### Found and expected from the noise: wrong reads of the plain decoding at K = 16, 32 and 64

Estimate: reads x erfc(threshold / (sqrt 2 x spread)), with the spread of the test reads of that K.

| set | noise scale | K | reads | wrong plain: found; estimate | wrong parity: found; estimate |
|---|---|---|---|---|---|
| R-SG-85 | 1 | 16 | 1024 | 0; 7.2e-15 | 0; 1.6e-63 |
| R-SG-85 | 1 | 32 | 512 | 0; 4.3e-07 | 0; 6.6e-32 |
| R-SG-85 | 1 | 64 | 256 | 0; 0.0062 | 0; 7.7e-15 |
| R-SG-85 | 2 | 16 | 512 | 0; 0.014 | 0; 2.7e-14 |
| R-SG-85 | 2 | 32 | 256 | 0; 0.61 | 0; 3.2e-07 |
| R-SG-85 | 2 | 64 | 128 | 5; 3.9 | 0; 0.0019 |
| R-SG-40 | 1 | 16 | 1024 | 0; 4.7e-07 | 0; 1.2e-32 |
| R-SG-40 | 1 | 32 | 512 | 0; 0.0083 | 0; 3.4e-15 |
| R-SG-40 | 1 | 64 | 256 | 2; 0.59 | 0; 2.8e-07 |
| R-SG-40 | 2 | 16 | 504 | 0; 0.53 | 0; 2.9e-08 |
| R-SG-40 | 2 | 32 | 248 | 5; 4.5 | 0; 0.00056 |
| R-SG-40 | 2 | 64 | 120 | 14; 12 | 0; 0.11 |
| R-OO-85 | 1 | 16 | 1024 | 0; 3.2e-13 | - |
| R-OO-85 | 1 | 32 | 512 | 0; 5e-06 | - |
| R-OO-85 | 1 | 64 | 256 | 0; 0.015 | - |
| R-OO-85 | 2 | 16 | 512 | 0; 0.011 | - |
| R-OO-85 | 2 | 32 | 256 | 4; 0.91 | - |
| R-OO-85 | 2 | 64 | 128 | 8; 4.5 | - |
| R-OO-40 | 1 | 16 | 1024 | 0; 4.8e-06 | - |
| R-OO-40 | 1 | 32 | 512 | 0; 0.013 | - |
| R-OO-40 | 1 | 64 | 256 | 1; 0.97 | - |
| R-OO-40 | 2 | 16 | 486 | 0; 1.2 | - |
| R-OO-40 | 2 | 32 | 230 | 5; 6.1 | - |
| R-OO-40 | 2 | 64 | 114 | 14; 15 | - |
| S-SG-85 | 1 | 16 | 512 | 0; 8.2e-15 | 0; 2.2e-62 |
| S-SG-85 | 1 | 32 | 256 | 0; 1.5e-06 | 0; 7.4e-29 |
| S-SG-85 | 1 | 64 | 128 | 0; 0.0065 | 0; 6.9e-14 |
| S-SG-85 | 2 | 16 | 256 | 0; 0.0027 | 0; 3e-16 |
| S-SG-85 | 2 | 32 | 128 | 0; 0.2 | 0; 3e-08 |
| S-SG-85 | 2 | 64 | 64 | 0; 1.1 | 0; 0.00011 |
| S-SG-40 | 1 | 16 | 512 | 0; 6.6e-07 | 0; 3.5e-31 |
| S-SG-40 | 1 | 32 | 256 | 0; 0.0023 | 0; 1.6e-16 |
| S-SG-40 | 1 | 64 | 128 | 0; 0.38 | 0; 3.6e-07 |
| S-SG-40 | 2 | 16 | 256 | 0; 0.7 | 0; 5.4e-07 |
| S-SG-40 | 2 | 32 | 128 | 3; 4.6 | 0; 0.0035 |
| S-SG-40 | 2 | 64 | 64 | 4; 5.8 | 0; 0.044 |
| B2-SG-85 | 1 | 16 | 512 | 4; 3.3 | 0; 2.5e-05 |
| B2-SG-40 | 1 | 16 | 512 | 26; 24 | 0; 0.034 |
| B2-OO-85 | 1 | 16 | 256 | 5; 2.6 | - |
| B2-OO-40 | 1 | 16 | 256 | 6; 8 | - |

### One slot per activation, not rounded (A8): error of the read e = v - sum of t x

| set | K | reads | root mean square of e in steps: without noise; with noise (chance error) | ratio of the mean squares of the sum and of e: without noise; with noise | the same with the mean square that the sum has on average |
|---|---|---|---|---|---|
| A8-85 | 1 | 4,096 | 0.00016; 0.0157 (0.0002) | 70.1 dB; 30.0 dB | 29.6 dB |
| A8-85 | 16 | 256 | 0.00067; 0.0661 (0.0029) | 70.3 dB; 30.4 dB | 29.1 dB |
| A8-85 | 64 | 64 | 0.00120; 0.1209 (0.0107) | 70.4 dB; 30.4 dB | 29.9 dB |
| A8-40 | 1 | 4,096 | 0.00020; 0.0215 (0.0002) | 67.2 dB; 26.7 dB | 26.9 dB |
| A8-40 | 16 | 256 | 0.00090; 0.0795 (0.0035) | 66.7 dB; 27.7 dB | 27.5 dB |
| A8-40 | 64 | 64 | 0.00177; 0.1807 (0.0160) | 66.6 dB; 26.4 dB | 26.4 dB |

### Unequal arms (U), standard deviation of the lengths 1.0 %, no trim: size of the error

| set | K | reads (rows) | root mean square of v - c: with noise; without noise (from the table) | noise alone | wrong plain: with noise; without | wrong parity: with noise; without | smallest distance of a right parity read from its threshold (1 = none used up) |
|---|---|---|---|---|---|---|---|
| U-85 | 1 | 8,192 (512) | 0.0473; 0.0445 | 0.0148 | 0 (0.0 %); 0 | 0; 0 | 0.838; 0.869 |
| U-85 | 2 | 4,096 (256) | 0.0666; 0.0623 | 0.0211 | 0 (0.0 %); 0 | 0; 0 | 0.770; 0.805 |
| U-85 | 4 | 2,048 (128) | 0.0934; 0.0879 | 0.0291 | 0 (0.0 %); 0 | 0; 0 | 0.665; 0.706 |
| U-85 | 8 | 1,024 (64) | 0.1333; 0.1252 | 0.0408 | 0 (0.0 %); 0 | 0; 0 | 0.597; 0.609 |
| U-85 | 16 | 512 (32) | 0.1888; 0.1790 | 0.0585 | 4 (0.8 %); 3 | 0; 0 | 0.397; 0.443 |
| U-85 | 32 | 256 (16) | 0.2667; 0.2518 | 0.0839 | 14 (5.5 %); 7 | 0; 0 | 0.225; 0.340 |
| U-40 | 1 | 8,192 (512) | 0.0533; 0.0494 | 0.0200 | 0 (0.0 %); 0 | 0; 0 | 0.816; 0.846 |
| U-40 | 2 | 4,096 (256) | 0.0748; 0.0685 | 0.0288 | 0 (0.0 %); 0 | 0; 0 | 0.723; 0.789 |
| U-40 | 4 | 2,048 (128) | 0.1051; 0.0965 | 0.0408 | 0 (0.0 %); 0 | 0; 0 | 0.665; 0.665 |
| U-40 | 8 | 1,024 (64) | 0.1519; 0.1412 | 0.0586 | 2 (0.2 %); 0 | 0; 0 | 0.459; 0.526 |
| U-40 | 16 | 512 (32) | 0.2206; 0.2036 | 0.0821 | 15 (2.9 %); 9 | 0; 0 | 0.231; 0.323 |
| U-40 | 32 | 256 (16) | 0.2978; 0.2771 | 0.1115 | 27 (10.5 %); 20 | 0; 0 | 0.089; 0.236 |
