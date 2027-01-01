## Tables made by collect8.py (2026-12-27 10:15:06)

**Base.** 8-bit blocks (odd form) against no 8-bit blocks: KL 1.37e-04, same top byte at 99.51 %; Q8_0 form: KL 1.12e-04, 99.56 %; loss 1.9687 nats per byte (with blocks). Entropy of the output 1.067 nats; mean largest probability 0.688.

**Table D1-a. Wrong reads at a rate p** (one valid spacing up or down; 2,048 positions, 20 draws; mean +- standard deviation over the draws)

| version | p | wrong reads counted (of reads) | KL | top byte changed | loss added, nats per byte | signal to error of the sums, dB |
|---|---|---|---|---|---|---|
| A2 | 1.00e-06 | 55717 of 5.50e+10 | 7.8e-05 +- 3e-06 | 0.49 +- 0.11 % | 3.1e-04 +- 2e-04 | - |
| A2 | 1.00e-05 | 550549 of 5.50e+10 | 9.1e-05 +- 3e-06 | 0.54 +- 0.17 % | 3.0e-04 +- 3e-04 | 61.1 |
| A2 | 1.00e-04 | 5501778 of 5.50e+10 | 1.3e-04 +- 6e-06 | 0.59 +- 0.13 % | 2.2e-04 +- 5e-04 | 51.1 |
| A2 (pass line) | 2.03e-04 | 11197427 of 5.50e+10 | 1.6e-04 +- 6e-06 | 0.62 +- 0.12 % | 3.5e-04 +- 4e-04 | 48.1 |
| A2 | 0.001 | 55025919 of 5.50e+10 | 4.0e-04 +- 2e-05 | 0.94 +- 0.16 % | 2.4e-04 +- 8e-04 | 41.1 |
| A2 | 0.01 | 550338447 of 5.50e+10 | 0.0029 +- 1e-04 | 2.36 +- 0.24 % | 0.0012 +- 0.002 | 31.1 |
| D1 | 1.00e-07 | 176561 of 1.76e+12 | 8.7e-05 +- 3e-06 | 0.27 +- 0.08 % | 1.7e-04 +- 3e-04 | - |
| D1 | 1.00e-06 | 1761162 of 1.76e+12 | 1.2e-04 +- 5e-06 | 0.38 +- 0.09 % | 2.9e-04 +- 3e-04 | - |
| D1 (pass line) | 2.54e-06 | 4478587 of 1.76e+12 | 1.6e-04 +- 8e-06 | 0.42 +- 0.12 % | 2.1e-04 +- 3e-04 | 48.1 |
| D1 | 1.00e-05 | 17614424 of 1.76e+12 | 3.5e-04 +- 2e-05 | 0.75 +- 0.17 % | 1.1e-04 +- 6e-04 | 42.1 |
| D1 | 1.00e-04 | 176108641 of 1.76e+12 | 0.0024 +- 9e-05 | 2.10 +- 0.38 % | 0.0013 +- 0.002 | 32.1 |
| D1 | 0.001 | 1760936640 of 1.76e+12 | 0.023 +- 8e-04 | 6.58 +- 0.51 % | 0.0075 +- 0.004 | 22.1 |
| D16 | 1.00e-09 | 103 of 1.10e+11 | 9.4e-07 +- 1e-06 | 0.01 +- 0.03 % | 2.4e-06 +- 3e-05 | - |
| D16 | 1.00e-08 | 1137 of 1.10e+11 | 1.2e-05 +- 5e-06 | 0.08 +- 0.05 % | 6.0e-05 +- 1e-04 | - |
| D16 | 1.00e-07 | 11093 of 1.10e+11 | 5.9e-05 +- 6e-06 | 0.36 +- 0.09 % | 3.7e-04 +- 2e-04 | - |
| D16 | 1.00e-06 | 110084 of 1.10e+11 | 8.5e-05 +- 4e-06 | 0.58 +- 0.12 % | 3.5e-04 +- 3e-04 | - |
| D16 | 3.00e-06 | 330828 of 1.10e+11 | 9.1e-05 +- 4e-06 | 0.51 +- 0.14 % | 3.0e-04 +- 2e-04 | - |
| D16 | 1.00e-05 | 1100903 of 1.10e+11 | 1.1e-04 +- 4e-06 | 0.58 +- 0.16 % | 3.3e-04 +- 3e-04 | 54.1 |
| D16 | 3.00e-05 | 3302360 of 1.10e+11 | 1.4e-04 +- 6e-06 | 0.60 +- 0.10 % | 4.0e-04 +- 4e-04 | 49.3 |
| D16 (pass line) | 4.07e-05 | 4479685 of 1.10e+11 | 1.6e-04 +- 9e-06 | 0.64 +- 0.18 % | 2.6e-04 +- 3e-04 | 48 |
| D16 | 1.00e-04 | 11005737 of 1.10e+11 | 2.5e-04 +- 1e-05 | 0.71 +- 0.11 % | 1.3e-04 +- 5e-04 | 44.1 |
| D16 | 3.00e-04 | 33015916 of 1.10e+11 | 5.4e-04 +- 3e-05 | 1.03 +- 0.22 % | 7.4e-05 +- 7e-04 | 39.4 |
| D16 | 0.001 | 110029677 of 1.10e+11 | 0.0016 +- 8e-05 | 1.74 +- 0.24 % | 6.5e-04 +- 0.001 | 34.1 |
| D16 | 0.003 | 330195909 of 1.10e+11 | 0.0044 +- 2e-04 | 3.02 +- 0.38 % | 8.3e-04 +- 0.002 | 29.4 |
| D16 | 0.01 | 1100612152 of 1.10e+11 | 0.014 +- 6e-04 | 5.13 +- 0.40 % | 0.005 +- 0.003 | 24.1 |
| D16 | 0.03 | 3301756240 of 1.10e+11 | 0.042 +- 0.002 | 9.10 +- 0.36 % | 0.013 +- 0.007 | 19.3 |
| D16 | 0.1 | 11005853860 of 1.10e+11 | 0.15 +- 0.004 | 16.58 +- 0.80 % | 0.063 +- 0.01 | 14 |
| D32 (pass line) | 8.14e-05 | 4478972 of 5.50e+10 | 1.6e-04 +- 8e-06 | 0.65 +- 0.14 % | 1.1e-04 +- 4e-04 | 48 |
| D8 (pass line) | 2.03e-05 | 4481640 of 2.20e+11 | 1.6e-04 +- 7e-06 | 0.67 +- 0.16 % | 2.4e-04 +- 4e-04 | 48.1 |

**Table D1-a2. Sparse large errors against dense small ones of equal power** (A8 values interpolated in its sweep)

| version | p | ratio of equal power, dB | KL, wrong counts | KL, dense noise | top byte changed, counts | dense noise |
|---|---|---|---|---|---|---|
| A2 | 1.00e-04 | 45.6 | 1.28e-04 | 1.37e-04 | 0.59 % | 0.57 % |
| A2 | 2.03e-04 | 42.5 | 1.62e-04 | 1.68e-04 | 0.62 % | 0.62 % |
| A2 | 0.001 | 35.6 | 3.98e-04 | 4.14e-04 | 0.94 % | 0.91 % |
| A2 | 0.01 | 25.6 | 0.00292 | 0.00294 | 2.36 % | 2.42 % |
| D1 | 1.00e-06 | 46.6 | 1.17e-04 | 1.31e-04 | 0.38 % | 0.56 % |
| D1 | 2.54e-06 | 42.5 | 1.59e-04 | 1.68e-04 | 0.42 % | 0.62 % |
| D1 | 1.00e-05 | 36.6 | 3.46e-04 | 3.59e-04 | 0.75 % | 0.88 % |
| D1 | 1.00e-04 | 26.6 | 0.00238 | 0.00239 | 2.10 % | 2.23 % |
| D1 | 0.001 | 16.6 | 0.0231 | 0.0225 | 6.58 % | 6.95 % |
| D16 | 1.00e-05 | 48.6 | 1.08e-04 | 1.18e-04 | 0.58 % | 0.55 % |
| D16 | 3.00e-05 | 43.8 | 1.42e-04 | 1.53e-04 | 0.60 % | 0.60 % |
| D16 | 4.07e-05 | 42.5 | 1.58e-04 | 1.68e-04 | 0.64 % | 0.62 % |
| D16 | 1.00e-04 | 38.6 | 2.55e-04 | 2.66e-04 | 0.71 % | 0.80 % |
| D16 | 3.00e-04 | 33.8 | 5.43e-04 | 5.62e-04 | 1.03 % | 1.08 % |
| D16 | 0.001 | 28.6 | 0.00155 | 0.00155 | 1.74 % | 1.84 % |
| D16 | 0.003 | 23.8 | 0.00438 | 0.00434 | 3.02 % | 3.04 % |
| D16 | 0.01 | 18.6 | 0.014 | 0.0141 | 5.13 % | 5.60 % |
| D16 | 0.03 | 13.8 | 0.0421 | 0.0423 | 9.10 % | 9.36 % |
| D16 | 0.1 | 8.6 | 0.147 | 0.151 | 16.58 % | 17.73 % |
| D32 | 8.14e-05 | 42.5 | 1.61e-04 | 1.68e-04 | 0.65 % | 0.62 % |
| D8 | 2.03e-05 | 42.5 | 1.60e-04 | 1.68e-04 | 0.67 % | 0.62 % |

**Table D1-b. Unrounded reads (A8): normal noise given as lane arch's ratio in dB** (42.5 dB = Part III's pass line)

| ratio, dB | sigma_cell, steps | KL | top byte changed | loss added | signal to error measured, dB |
|---|---|---|---|---|---|
| 50 | 7.80e-04 | 1.1e-04 +- 3e-06 | 0.54 +- 0.11 % | 2.8e-04 +- 3e-04 | 55.6 |
| 45 | 0.00139 | 1.4e-04 +- 5e-06 | 0.57 +- 0.11 % | 4.1e-04 +- 4e-04 | 50.6 |
| 42.5 | 0.00185 | 1.7e-04 +- 6e-06 | 0.62 +- 0.13 % | 4.8e-04 +- 4e-04 | 48.1 |
| 40 | 0.00247 | 2.2e-04 +- 7e-06 | 0.74 +- 0.15 % | 3.4e-04 +- 4e-04 | 45.6 |
| 35 | 0.00438 | 4.5e-04 +- 2e-05 | 0.94 +- 0.21 % | 4.1e-04 +- 8e-04 | 40.6 |
| 30 | 0.0078 | 0.0011 +- 4e-05 | 1.57 +- 0.17 % | 2.1e-04 +- 0.001 | 35.6 |
| 25 | 0.0139 | 0.0033 +- 1e-04 | 2.53 +- 0.28 % | 6.9e-04 +- 0.002 | 30.5 |
| 20 | 0.0247 | 0.01 +- 3e-04 | 4.67 +- 0.38 % | 0.0024 +- 0.005 | 25.5 |
| 15 | 0.0438 | 0.032 +- 0.001 | 7.98 +- 0.51 % | 0.011 +- 0.009 | 20.5 |
| 10 | 0.078 | 0.1 +- 0.004 | 13.85 +- 0.72 % | 0.037 +- 0.01 | 15.5 |
| 5 | 0.139 | 0.39 +- 0.01 | 27.66 +- 0.71 % | 0.21 +- 0.02 | 10.3 |

**Table D1-c. The cases** (source and label in result_err.json, D1.cases)

| case | kind | size of the error | wrong reads counted | KL | top byte changed | loss added |
|---|---|---|---|---|---|---|
| D1 0.85 ps cold arms, design program | reads | sigma of a read 0.0151 steps, rate 1.88e-241 (normal estimate) | not run: rate below 1e-9, 3.31e-229 wrong reads expected in 20 passes | - | - | - |
| D1 0.85 ps hot arms | reads | sigma of a read 0.0208 steps, rate 2.78e-127 (normal estimate) | not run: rate below 1e-9, 4.90e-115 wrong reads expected in 20 passes | - | - | - |
| D16 0.85 ps cold arms, design program | reads | sigma of a read 0.058 steps, rate 1.16e-66 (normal estimate) | not run: rate below 1e-9, 1.27e-55 wrong reads expected in 20 passes | - | - | - |
| D16 0.85 ps hot arms | reads | sigma of a read 0.0833 steps, rate 3.55e-33 (normal estimate) | not run: rate below 1e-9, 3.91e-22 wrong reads expected in 20 passes | - | - | - |
| D16-SG-plain 0.85 ps cold arms, design program | reads | sigma of a read 0.058 steps, rate 6.46e-18 (normal estimate) | not run: rate below 1e-9, 7.11e-07 wrong reads expected in 20 passes | - | - | - |
| D16-SG-plain 0.85 ps hot arms | reads | sigma of a read 0.0833 steps, rate 1.97e-09 (normal estimate) | 214 of 1.10e+11 | 2.2e-06 +- 3e-06 | 0.01 +- 0.03 % | 2.8e-05 +- 7e-05 |
| D16-OO 0.85 ps cold arms, design program | reads | sigma of a read 0.0603 steps, rate 1.08e-16 (normal estimate) | not run: rate below 1e-9, 1.19e-05 wrong reads expected in 20 passes | - | - | - |
| D16-OO 0.85 ps hot arms | reads | sigma of a read 0.0833 steps, rate 1.97e-09 (normal estimate) | 224 of 1.10e+11 | 3.7e-06 +- 4e-06 | 0.01 +- 0.02 % | 1.6e-05 +- 7e-05 |
| A2 0.85 ps cold arms, design program | reads | sigma of a read 0.174 steps, rate 8.96e-09 (normal estimate) | 458 of 5.50e+10 | 6.1e-06 +- 4e-06 | 0.05 +- 0.06 % | 4.0e-05 +- 9e-05 |
| A2 0.85 ps hot arms | reads | sigma of a read 0.25 steps, rate 6.33e-05 (normal estimate) | 3484502 of 5.50e+10 | 1.1e-04 +- 5e-06 | 0.56 +- 0.11 % | 3.5e-04 +- 3e-04 |
| A8 0.85 ps cold arms, design program | analogue | sigma_cell 0.0153, 24.2 dB | 0 of 6.88e+09 | 0.0041 +- 1e-04 | 2.80 +- 0.32 % | 0.0014 +- 0.002 |
| A8 0.85 ps hot arms | analogue | sigma_cell 0.0208, 21.5 dB | 0 of 6.88e+09 | 0.0073 +- 2e-04 | 3.72 +- 0.33 % | 0.0023 +- 0.004 |
| D1 0.40 ps cold arms, design program | reads | sigma of a read 0.0215 steps, rate 2.42e-119 (normal estimate) | not run: rate below 1e-9, 4.26e-107 wrong reads expected in 20 passes | - | - | - |
| D1 0.40 ps hot arms | reads | sigma of a read 0.0312 steps, rate 1.28e-57 (normal estimate) | not run: rate below 1e-9, 2.25e-45 wrong reads expected in 20 passes | - | - | - |
| D16 0.40 ps cold arms, design program | reads | sigma of a read 0.0816 steps, rate 1.53e-34 (normal estimate) | not run: rate below 1e-9, 1.69e-23 wrong reads expected in 20 passes | - | - | - |
| D16 0.40 ps hot arms | reads | sigma of a read 0.125 steps, rate 1.24e-15 (normal estimate) | not run: rate below 1e-9, 1.37e-04 wrong reads expected in 20 passes | - | - | - |
| D16-SG-plain 0.40 ps cold arms, design program | reads | sigma of a read 0.0816 steps, rate 8.86e-10 (normal estimate) | not run: rate below 1e-9, 97.5 wrong reads expected in 20 passes | - | - | - |
| D16-SG-plain 0.40 ps hot arms | reads | sigma of a read 0.125 steps, rate 6.33e-05 (normal estimate) | 6969589 of 1.10e+11 | 1.2e-04 +- 5e-06 | 0.61 +- 0.10 % | 2.6e-04 +- 3e-04 |
| D16-OO 0.40 ps cold arms, design program | reads | sigma of a read 0.0861 steps, rate 6.37e-09 (normal estimate) | 738 of 1.10e+11 | 9.8e-06 +- 4e-06 | 0.07 +- 0.06 % | 2.5e-05 +- 1e-04 |
| D16-OO 0.40 ps hot arms | reads | sigma of a read 0.125 steps, rate 6.33e-05 (normal estimate) | 6971835 of 1.10e+11 | 1.9e-04 +- 1e-05 | 0.53 +- 0.12 % | 2.1e-04 +- 5e-04 |
| A2 0.40 ps cold arms, design program | reads | sigma of a read 0.245 steps, rate 4.39e-05 (normal estimate) | 2418457 of 5.50e+10 | 1.1e-04 +- 4e-06 | 0.55 +- 0.13 % | 3.1e-04 +- 4e-04 |
| A2 0.40 ps hot arms | reads | sigma of a read 0.375 steps, rate 0.00766 (normal estimate) | 421576467 of 5.50e+10 | 0.0023 +- 1e-04 | 2.20 +- 0.24 % | 6.6e-04 +- 0.002 |
| A8 0.40 ps cold arms, design program | analogue | sigma_cell 0.0218, 21.1 dB | 0 of 6.88e+09 | 0.008 +- 3e-04 | 3.95 +- 0.41 % | 0.0023 +- 0.003 |
| A8 0.40 ps hot arms | analogue | sigma_cell 0.0312, 17.9 dB | 0 of 6.88e+09 | 0.016 +- 6e-04 | 5.55 +- 0.53 % | 0.0062 +- 0.005 |
| D1 0.85 ps published parts, one slot per read, 0.5 fF | reads | sigma of a read 0.116 steps, rate 1.53e-05 (normal estimate) | 26856615 of 1.76e+12 | 4.7e-04 +- 2e-05 | 0.89 +- 0.15 % | 4.5e-04 +- 8e-04 |
| D2 0.85 ps published parts, one slot per read, 0.5 fF | reads | sigma of a read 0.17 steps, rate 4.47e-09 (normal estimate) | 3994 of 8.80e+11 | 3.7e-05 +- 5e-06 | 0.25 +- 0.09 % | 2.2e-04 +- 1e-04 |
| D4 0.85 ps published parts, one slot per read, 0.5 fF | reads | sigma of a read 0.28 steps, rate 3.54e-04 (normal estimate) | 155957373 of 4.40e+11 | 0.0022 +- 9e-05 | 2.06 +- 0.20 % | 8.8e-04 +- 0.001 |
| D8 0.85 ps published parts, one slot per read, 0.5 fF | reads | sigma of a read 0.499 steps, rate 0.045 (normal estimate) | 9897554160 of 2.20e+11 | 0.13 +- 0.004 | 15.91 +- 0.69 % | 0.056 +- 0.01 |
| D16 0.85 ps published parts, one slot per read, 0.5 fF | reads | sigma of a read 0.936 steps, rate 0.286 (normal estimate) | not run: rate above 5e-2, D16 at 0.286 by equal power | - | - | - |
| A8 0.85 ps published parts, one slot per read, 0.5 fF | analogue | sigma_cell 0.234, 0.45 dB | 0 of 6.88e+09 | 1.7 +- 0.03 | 62.11 +- 1.14 % | 1.3 +- 0.04 |
| D1 0.40 ps published parts, one slot per read, 0.5 fF | reads | sigma of a read 0.17 steps, rate 0.00324 (normal estimate) | 5705476120 of 1.76e+12 | 0.074 +- 0.003 | 11.78 +- 0.45 % | 0.024 +- 0.01 |
| D2 0.40 ps published parts, one slot per read, 0.5 fF | reads | sigma of a read 0.249 steps, rate 6.10e-05 (normal estimate) | 53693571 of 8.80e+11 | 8.1e-04 +- 3e-05 | 1.30 +- 0.20 % | 1.7e-04 +- 0.001 |
| D4 0.40 ps published parts, one slot per read, 0.5 fF | reads | sigma of a read 0.408 steps, rate 0.0142 (normal estimate) | 6272874540 of 4.40e+11 | 0.082 +- 0.002 | 12.28 +- 0.56 % | 0.032 +- 0.009 |
| D8 0.40 ps published parts, one slot per read, 0.5 fF | reads | sigma of a read 0.725 steps, rate 0.168 (normal estimate) | not run: rate above 5e-2, D16 at 0.335 by equal power | - | - | - |
| D16 0.40 ps published parts, one slot per read, 0.5 fF | reads | sigma of a read 1.36 steps, rate 0.461 (normal estimate) | not run: rate above 5e-2, D16 at 0.461 by equal power | - | - | - |
| A8 0.40 ps published parts, one slot per read, 0.5 fF | analogue | sigma_cell 0.339, -2.78 dB | 0 of 6.88e+09 | 5.5 +- 0.1 | 93.98 +- 0.33 % | 4.8 +- 0.1 |
| D2 0.85 ps physics reader A, 1 slot per read | reads | sigma of a read 0.196 steps, rate 3.40e-07 (normal estimate) | 299045 of 8.80e+11 | 9.2e-05 +- 4e-06 | 0.57 +- 0.08 % | 3.3e-04 +- 3e-04 |
| D4 0.85 ps physics reader A, 1 slot per read | reads | sigma of a read 0.333 steps, rate 0.0027 (normal estimate) | 1188521432 of 4.40e+11 | 0.015 +- 5e-04 | 5.28 +- 0.44 % | 0.005 +- 0.005 |
| D8 0.85 ps physics reader A, 1 slot per read | reads | sigma of a read 0.625 steps, rate 0.11 (normal estimate) | not run: rate above 5e-2, D16 at 0.219 by equal power | - | - | - |
| D8 0.85 ps physics reader A, 10 slots per read | reads | sigma of a read 0.2 steps, rate 5.73e-07 (normal estimate) | 125734 of 2.20e+11 | 8.6e-05 +- 3e-06 | 0.52 +- 0.12 % | 2.5e-04 +- 3e-04 |
| D16 0.85 ps physics reader A, 1 slot per read | reads | sigma of a read 1.11 steps, rate 0.368 (normal estimate) | not run: rate above 5e-2, D16 at 0.368 by equal power | - | - | - |
| D16 0.85 ps physics reader A, 10 slots per read | reads | sigma of a read 0.37 steps, rate 0.00693 (normal estimate) | 763125943 of 1.10e+11 | 0.0099 +- 4e-04 | 4.37 +- 0.47 % | 0.0038 +- 0.003 |
| D16 0.85 ps physics reader A, 100 slots per read | reads | sigma of a read 0.135 steps, rate 1.36e-13 (normal estimate) | not run: rate below 1e-9, 0.015 wrong reads expected in 20 passes | - | - | - |
| D32 0.85 ps physics reader A, 1 slot per read | reads | sigma of a read 2.5 steps, rate 0.689 (normal estimate) | not run: rate above 5e-2, D16 at 0.345 by equal power | - | - | - |
| D32 0.85 ps physics reader A, 10 slots per read | reads | sigma of a read 0.714 steps, rate 0.162 (normal estimate) | not run: rate above 5e-2, D16 at 0.0808 by equal power | - | - | - |
| D32 0.85 ps physics reader A, 100 slots per read | reads | sigma of a read 0.244 steps, rate 4.13e-05 (normal estimate) | 2273574 of 5.50e+10 | 1.3e-04 +- 9e-06 | 0.54 +- 0.14 % | 2.4e-04 +- 5e-04 |
| D1-SG 0.40 ps physics reader A, 1 slot per read | reads | sigma of a read 0.189 steps, rate 1.16e-07 (normal estimate) | 204400 of 1.76e+12 | 9.0e-05 +- 4e-06 | 0.50 +- 0.09 % | 2.6e-04 +- 2e-04 |
| D2 0.40 ps physics reader A, 1 slot per read | reads | sigma of a read 0.286 steps, rate 4.65e-04 (normal estimate) | 409648058 of 8.80e+11 | 0.0054 +- 2e-04 | 3.29 +- 0.33 % | 0.0025 +- 0.003 |
| D4 0.40 ps physics reader A, 1 slot per read | reads | sigma of a read 0.5 steps, rate 0.0455 (normal estimate) | 20030769760 of 4.40e+11 | 0.29 +- 0.008 | 23.75 +- 0.69 % | 0.14 +- 0.02 |
| D4 0.40 ps physics reader A, 10 slots per read | reads | sigma of a read 0.159 steps, rate 2.98e-10 (normal estimate) | not run: rate below 1e-9, 131 wrong reads expected in 20 passes | - | - | - |
| D8 0.40 ps physics reader A, 1 slot per read | reads | sigma of a read 0.909 steps, rate 0.271 (normal estimate) | not run: rate above 5e-2, D16 at 0.543 by equal power | - | - | - |
| D8 0.40 ps physics reader A, 10 slots per read | reads | sigma of a read 0.286 steps, rate 4.65e-04 (normal estimate) | 102410669 of 2.20e+11 | 0.0014 +- 6e-05 | 1.73 +- 0.20 % | 1.8e-04 +- 0.001 |
| D16 0.40 ps physics reader A, 1 slot per read | reads | sigma of a read 1.67 steps, rate 0.549 (normal estimate) | not run: rate above 5e-2, D16 at 0.549 by equal power | - | - | - |
| D16 0.40 ps physics reader A, 10 slots per read | reads | sigma of a read 0.556 steps, rate 0.0719 (normal estimate) | not run: rate above 5e-2, D16 at 0.0719 by equal power | - | - | - |
| D16 0.40 ps physics reader A, 100 slots per read | reads | sigma of a read 0.185 steps, rate 6.66e-08 (normal estimate) | 7490 of 1.10e+11 | 5.2e-05 +- 5e-06 | 0.34 +- 0.10 % | 3.8e-04 +- 2e-04 |
| D32 0.40 ps physics reader A, 1 slot per read | reads | sigma of a read 3.33 steps, rate 0.764 (normal estimate) | not run: rate above 5e-2, D16 at 0.382 by equal power | - | - | - |
| D32 0.40 ps physics reader A, 10 slots per read | reads | sigma of a read 1.11 steps, rate 0.368 (normal estimate) | not run: rate above 5e-2, D16 at 0.184 by equal power | - | - | - |
| D32 0.40 ps physics reader A, 100 slots per read | reads | sigma of a read 0.345 steps, rate 0.00373 (normal estimate) | 205364424 of 5.50e+10 | 0.0028 +- 8e-05 | 2.21 +- 0.29 % | 0.0013 +- 0.002 |
| D8 0.85 ps code first, set R-SG-85 | reads | sigma of a read 0.0408 steps, rate 8.33e-133 (normal estimate) | not run: rate below 1e-9, 1.83e-121 wrong reads expected in 20 passes | - | - | - |
| D16 0.85 ps code first, set R-SG-85 | reads | sigma of a read 0.0581 steps, rate 2.03e-66 (normal estimate) | not run: rate below 1e-9, 2.24e-55 wrong reads expected in 20 passes | - | - | - |
| D16-SG-plain 0.85 ps code first, set R-SG-85 | reads | sigma of a read 0.0581 steps, rate 7.45e-18 (normal estimate) | not run: rate below 1e-9, 8.20e-07 wrong reads expected in 20 passes | - | - | - |
| D32 0.85 ps code first, set R-SG-85 | reads | sigma of a read 0.0779 steps, rate 9.29e-38 (normal estimate) | not run: rate below 1e-9, 5.11e-27 wrong reads expected in 20 passes | - | - | - |
| D8 0.40 ps code first, set R-SG-40 | reads | sigma of a read 0.0526 steps, rate 1.64e-80 (normal estimate) | not run: rate below 1e-9, 3.62e-69 wrong reads expected in 20 passes | - | - | - |
| D16 0.40 ps code first, set R-SG-40 | reads | sigma of a read 0.0748 steps, rate 9.97e-41 (normal estimate) | not run: rate below 1e-9, 1.10e-29 wrong reads expected in 20 passes | - | - | - |
| D16-SG-plain 0.40 ps code first, set R-SG-40 | reads | sigma of a read 0.0748 steps, rate 2.37e-11 (normal estimate) | not run: rate below 1e-9, 2.6 wrong reads expected in 20 passes | - | - | - |
| D32 0.40 ps code first, set R-SG-40 | reads | sigma of a read 0.0952 steps, rate 8.50e-26 (normal estimate) | not run: rate below 1e-9, 4.68e-15 wrong reads expected in 20 passes | - | - | - |
| D1 0.85 ps code first, set R-OO-85 | reads | sigma of a read 0.0154 steps, rate 5.78e-230 (normal estimate) | not run: rate below 1e-9, 1.02e-217 wrong reads expected in 20 passes | - | - | - |
| D16-OO 0.85 ps code first, set R-OO-85 | reads | sigma of a read 0.0561 steps, rate 5.08e-19 (normal estimate) | not run: rate below 1e-9, 5.59e-08 wrong reads expected in 20 passes | - | - | - |
| D1 0.40 ps code first, set R-OO-40 | reads | sigma of a read 0.0219 steps, rate 2.68e-115 (normal estimate) | not run: rate below 1e-9, 4.71e-103 wrong reads expected in 20 passes | - | - | - |
| D16-OO 0.40 ps code first, set R-OO-40 | reads | sigma of a read 0.0811 steps, rate 7.07e-10 (normal estimate) | not run: rate below 1e-9, 77.8 wrong reads expected in 20 passes | - | - | - |
| D8 0.85 ps code first, set S-SG-85 | reads | sigma of a read 0.0388 steps, rate 7.94e-147 (normal estimate) | not run: rate below 1e-9, 1.75e-135 wrong reads expected in 20 passes | - | - | - |
| D16 0.85 ps code first, set S-SG-85 | reads | sigma of a read 0.0482 steps, rate 1.18e-95 (normal estimate) | not run: rate below 1e-9, 1.30e-84 wrong reads expected in 20 passes | - | - | - |
| D16-SG-plain 0.85 ps code first, set S-SG-85 | reads | sigma of a read 0.0482 steps, rate 3.19e-25 (normal estimate) | not run: rate below 1e-9, 3.52e-14 wrong reads expected in 20 passes | - | - | - |
| D32 0.85 ps code first, set S-SG-85 | reads | sigma of a read 0.0613 steps, rate 8.26e-60 (normal estimate) | not run: rate below 1e-9, 4.54e-49 wrong reads expected in 20 passes | - | - | - |
| D8 0.40 ps code first, set S-SG-40 | reads | sigma of a read 0.0578 steps, rate 4.86e-67 (normal estimate) | not run: rate below 1e-9, 1.07e-55 wrong reads expected in 20 passes | - | - | - |
| D16 0.40 ps code first, set S-SG-40 | reads | sigma of a read 0.0849 steps, rate 4.73e-32 (normal estimate) | not run: rate below 1e-9, 5.21e-21 wrong reads expected in 20 passes | - | - | - |
| D16-SG-plain 0.40 ps code first, set S-SG-40 | reads | sigma of a read 0.0849 steps, rate 3.82e-09 (normal estimate) | 420 of 1.10e+11 | 5.1e-06 +- 4e-06 | 0.03 +- 0.04 % | 3.0e-05 +- 9e-05 |
| D32 0.40 ps code first, set S-SG-40 | reads | sigma of a read 0.107 steps, rate 8.71e-21 (normal estimate) | not run: rate below 1e-9, 4.79e-10 wrong reads expected in 20 passes | - | - | - |
| A2-K4 0.85 ps code first, set B2-SG-85 | reads | sigma of a read 0.0911 steps, rate 5.10e-28 (normal estimate) | not run: rate below 1e-9, 1.12e-16 wrong reads expected in 20 passes | - | - | - |
| A2-K8 0.85 ps code first, set B2-SG-85 | reads | sigma of a read 0.116 steps, rate 4.93e-18 (normal estimate) | not run: rate below 1e-9, 5.43e-07 wrong reads expected in 20 passes | - | - | - |
| A2 0.85 ps code first, set B2-SG-85 | reads | sigma of a read 0.171 steps, rate 5.08e-09 (normal estimate) | 275 of 5.50e+10 | 4.0e-06 +- 2e-06 | 0.04 +- 0.05 % | 2.8e-05 +- 8e-05 |
| A2-K4 0.40 ps code first, set B2-SG-40 | reads | sigma of a read 0.136 steps, rate 1.87e-13 (normal estimate) | not run: rate below 1e-9, 0.0411 wrong reads expected in 20 passes | - | - | - |
| A2-K8 0.40 ps code first, set B2-SG-40 | reads | sigma of a read 0.183 steps, rate 4.55e-08 (normal estimate) | 4950 of 1.10e+11 | 4.0e-05 +- 8e-06 | 0.25 +- 0.10 % | 2.0e-04 +- 2e-04 |
| A2 0.40 ps code first, set B2-SG-40 | reads | sigma of a read 0.241 steps, rate 3.24e-05 (normal estimate) | 1784327 of 5.50e+10 | 1.0e-04 +- 4e-06 | 0.58 +- 0.12 % | 2.4e-04 +- 3e-04 |
| A2-OO-K4 0.85 ps code first, set B2-OO-85 | reads | sigma of a read 0.0956 steps, rate 1.69e-07 (normal estimate) | 36880 of 2.20e+11 | 7.3e-05 +- 3e-06 | 0.29 +- 0.09 % | 1.2e-04 +- 2e-04 |
| A2-OO-K4 0.40 ps code first, set B2-OO-40 | reads | sigma of a read 0.14 steps, rate 3.55e-04 (normal estimate) | 78225716 of 2.20e+11 | 5.2e-04 +- 2e-05 | 0.97 +- 0.13 % | 4.0e-05 +- 8e-04 |
| A8 0.85 ps code first, set A8-85, K = 16 | analogue | sigma_cell 0.0162, 23.6 dB | 0 of 6.88e+09 | 0.0045 +- 2e-04 | 3.09 +- 0.35 % | 0.0016 +- 0.003 |
| A8 0.85 ps code first, set A8-85, K = 64 | analogue | sigma_cell 0.0153, 24.1 dB | 0 of 6.88e+09 | 0.004 +- 1e-04 | 2.92 +- 0.29 % | 0.0018 +- 0.002 |
| A8 0.40 ps code first, set A8-40, K = 16 | analogue | sigma_cell 0.0206, 21.5 dB | 0 of 6.88e+09 | 0.0072 +- 3e-04 | 3.82 +- 0.43 % | 0.003 +- 0.003 |
| A8 0.40 ps code first, set A8-40, K = 64 | analogue | sigma_cell 0.0199, 21.8 dB | 0 of 6.88e+09 | 0.0068 +- 3e-04 | 3.78 +- 0.32 % | 0.0024 +- 0.003 |
| D8 0.85 ps code second, set R-SG-85 | reads | sigma of a read 0.0477 steps, rate 1.07e-97 (normal estimate) | not run: rate below 1e-9, 2.36e-86 wrong reads expected in 20 passes | - | - | - |
| D16 0.85 ps code second, set R-SG-85 | reads | sigma of a read 0.0735 steps, rate 4.13e-42 (normal estimate) | not run: rate below 1e-9, 4.55e-31 wrong reads expected in 20 passes | - | - | - |
| D16-SG-plain 0.85 ps code second, set R-SG-85 | reads | sigma of a read 0.0735 steps, rate 1.05e-11 (normal estimate) | not run: rate below 1e-9, 1.16 wrong reads expected in 20 passes | - | - | - |
| D32 0.85 ps code second, set R-SG-85 | reads | sigma of a read 0.107 steps, rate 9.71e-21 (normal estimate) | not run: rate below 1e-9, 5.34e-10 wrong reads expected in 20 passes | - | - | - |
| D8 0.40 ps code second, set R-SG-40 | reads | sigma of a read 0.052 steps, rate 1.90e-82 (normal estimate) | not run: rate below 1e-9, 4.19e-71 wrong reads expected in 20 passes | - | - | - |
| D16 0.40 ps code second, set R-SG-40 | reads | sigma of a read 0.0655 steps, rate 1.22e-52 (normal estimate) | not run: rate below 1e-9, 1.35e-41 wrong reads expected in 20 passes | - | - | - |
| D16-SG-plain 0.40 ps code second, set R-SG-40 | reads | sigma of a read 0.0655 steps, rate 2.26e-14 (normal estimate) | not run: rate below 1e-9, 0.00249 wrong reads expected in 20 passes | - | - | - |
| D32 0.40 ps code second, set R-SG-40 | reads | sigma of a read 0.0944 steps, rate 3.10e-26 (normal estimate) | not run: rate below 1e-9, 1.70e-15 wrong reads expected in 20 passes | - | - | - |
| D16 0.85 ps arms 0.5 % unequal, no trim | fixed | arms 0.5 % unequal (rms), no trim, noise of hot arms | 0 of 5.50e+10 | 0 +- 0 | 0.00 +- 0.00 % | 0 +- 0 |
| A8 0.85 ps arms 0.5 % unequal, no trim | fixed | arms 0.5 % unequal (rms), no trim, noise of hot arms | 0 of 3.44e+09 | 0.005 +- 3e-04 | 3.26 +- 0.34 % | 0.005 +- 0.003 |
| A8 0.85 ps arms 2.0 % unequal, no trim | fixed | arms 2.0 % unequal (rms), no trim, noise of hot arms | 0 of 3.44e+09 | 0.012 +- 7e-04 | 4.99 +- 0.47 % | 0.011 +- 0.004 |
| A8 0.40 ps arms 2.0 % unequal, no trim | fixed | arms 2.0 % unequal (rms), no trim, noise of hot arms | 0 of 3.44e+09 | 0.021 +- 0.001 | 6.81 +- 0.81 % | 0.018 +- 0.007 |
| A8 0.85 ps code first, set U | fixed | arms with length errors of 1.0 % (rms) as in set U, no trim, noise of cold arms, code first | 0 of 3.44e+09 | 0.0042 +- 2e-04 | 2.92 +- 0.35 % | 0.0027 +- 0.003 |
| A8 0.40 ps code first, set U | fixed | arms with length errors of 1.0 % (rms) as in set U, no trim, noise of cold arms, code first | 0 of 3.44e+09 | 0.0062 +- 4e-04 | 3.71 +- 0.39 % | 0.0055 +- 0.004 |
| A8 0.85 ps arms 1.0 % unequal, no trim | fixed | arms 1.0 % unequal (rms), no trim, noise of hot arms | 0 of 3.44e+09 | 0.0063 +- 3e-04 | 3.88 +- 0.45 % | 0.0056 +- 0.004 |
| A8 0.40 ps arms 1.0 % unequal, no trim | fixed | arms 1.0 % unequal (rms), no trim, noise of hot arms | 0 of 3.44e+09 | 0.013 +- 6e-04 | 5.38 +- 0.68 % | 0.011 +- 0.003 |
| A8 0.40 ps arms 0.5 % unequal, no trim | fixed | arms 0.5 % unequal (rms), no trim, noise of hot arms | 0 of 3.44e+09 | 0.011 +- 4e-04 | 4.56 +- 0.47 % | 0.0086 +- 0.004 |
| A8 0.85 ps budget middle, no trim | fixed | whole budget of lane design, middle tolerances, no trim, noise of hot arms | 0 of 3.44e+09 | 0.0068 +- 4e-04 | 3.84 +- 0.49 % | 0.0068 +- 0.003 |
| A8 0.85 ps budget middle, trimmed | fixed | whole budget of lane design, middle tolerances, trimmed, noise of hot arms | 0 of 3.44e+09 | 0.0048 +- 3e-04 | 3.23 +- 0.43 % | 0.0039 +- 0.003 |
| A8 0.85 ps budget loose, no trim | fixed | whole budget of lane design, loose tolerances, no trim, noise of hot arms | 0 of 3.44e+09 | 0.013 +- 7e-04 | 5.33 +- 0.43 % | 0.011 +- 0.005 |
| A8 0.85 ps budget loose, trimmed | fixed | whole budget of lane design, loose tolerances, trimmed, noise of hot arms | 0 of 3.44e+09 | 0.0061 +- 3e-04 | 3.65 +- 0.38 % | 0.0063 +- 0.004 |
| A8 0.40 ps budget middle, no trim | fixed | whole budget of lane design, middle tolerances, no trim, noise of hot arms | 0 of 3.44e+09 | 0.013 +- 5e-04 | 5.15 +- 0.66 % | 0.013 +- 0.006 |
| A8 0.40 ps budget middle, trimmed | fixed | whole budget of lane design, middle tolerances, trimmed, noise of hot arms | 0 of 3.44e+09 | 0.011 +- 6e-04 | 4.63 +- 0.50 % | 0.0085 +- 0.004 |
| A8 0.40 ps budget loose, no trim | fixed | whole budget of lane design, loose tolerances, no trim, noise of hot arms | 0 of 3.44e+09 | 0.022 +- 8e-04 | 6.99 +- 0.57 % | 0.017 +- 0.005 |
| A8 0.40 ps budget loose, trimmed | fixed | whole budget of lane design, loose tolerances, trimmed, noise of hot arms | 0 of 3.44e+09 | 0.012 +- 8e-04 | 5.12 +- 0.54 % | 0.011 +- 0.004 |
| D16 0.85 ps arms 2.0 % unequal, no trim | fixed | arms 2.0 % unequal (rms), no trim, noise of hot arms | 80836459 of 2.75e+10 | 0.0023 +- 1e-04 | 2.27 +- 0.56 % | 0.0019 +- 0.003 |
| D16 0.40 ps arms 2.0 % unequal, no trim | fixed | arms 2.0 % unequal (rms), no trim, noise of hot arms | 358853057 of 2.75e+10 | 0.0097 +- 6e-04 | 5.01 +- 0.77 % | 0.0071 +- 0.009 |
| D16 0.85 ps code first, set U | fixed | arms with length errors of 1.0 % (rms) as in set U, no trim, noise of cold arms, code first | 306 of 2.75e+10 | 1.0e-05 +- 8e-06 | 0.11 +- 0.15 % | 1.2e-04 +- 3e-04 |
| D16 0.40 ps code first, set U | fixed | arms with length errors of 1.0 % (rms) as in set U, no trim, noise of cold arms, code first | 25355 of 2.75e+10 | 6.0e-05 +- 4e-06 | 0.45 +- 0.20 % | 2.5e-04 +- 3e-04 |
| D1 0.85 ps code second, set R-OO-85 | reads | sigma of a read 0.0146 steps, rate 3.22e-256 (normal estimate) | not run: rate below 1e-9, 5.68e-244 wrong reads expected in 20 passes | - | - | - |
| D16-OO 0.85 ps code second, set R-OO-85 | reads | sigma of a read 0.0567 steps, rate 1.12e-18 (normal estimate) | not run: rate below 1e-9, 1.23e-07 wrong reads expected in 20 passes | - | - | - |
| D1 0.40 ps code second, set R-OO-40 | reads | sigma of a read 0.0205 steps, rate 1.97e-131 (normal estimate) | not run: rate below 1e-9, 3.47e-119 wrong reads expected in 20 passes | - | - | - |
| D16-OO 0.40 ps code second, set R-OO-40 | reads | sigma of a read 0.0711 steps, rate 2.04e-12 (normal estimate) | not run: rate below 1e-9, 0.225 wrong reads expected in 20 passes | - | - | - |
| D8 0.85 ps code second, set S-SG-85 | reads | sigma of a read 0.0438 steps, rate 2.14e-115 (normal estimate) | not run: rate below 1e-9, 4.70e-104 wrong reads expected in 20 passes | - | - | - |
| D16 0.85 ps code second, set S-SG-85 | reads | sigma of a read 0.0587 steps, rate 4.41e-65 (normal estimate) | not run: rate below 1e-9, 4.85e-54 wrong reads expected in 20 passes | - | - | - |
| D16-SG-plain 0.85 ps code second, set S-SG-85 | reads | sigma of a read 0.0587 steps, rate 1.62e-17 (normal estimate) | not run: rate below 1e-9, 1.78e-06 wrong reads expected in 20 passes | - | - | - |
| D32 0.85 ps code second, set S-SG-85 | reads | sigma of a read 0.0946 steps, rate 4.15e-26 (normal estimate) | not run: rate below 1e-9, 2.28e-15 wrong reads expected in 20 passes | - | - | - |
| D8 0.40 ps code second, set S-SG-40 | reads | sigma of a read 0.0623 steps, rate 6.16e-58 (normal estimate) | not run: rate below 1e-9, 1.36e-46 wrong reads expected in 20 passes | - | - | - |
| D16 0.40 ps code second, set S-SG-40 | reads | sigma of a read 0.0967 steps, rate 4.64e-25 (normal estimate) | not run: rate below 1e-9, 5.11e-14 wrong reads expected in 20 passes | - | - | - |
| D16-SG-plain 0.40 ps code second, set S-SG-40 | reads | sigma of a read 0.0967 steps, rate 2.34e-07 (normal estimate) | 25788 of 1.10e+11 | 6.7e-05 +- 3e-06 | 0.40 +- 0.10 % | 3.6e-04 +- 2e-04 |
| D32 0.40 ps code second, set S-SG-40 | reads | sigma of a read 0.156 steps, rate 1.45e-10 (normal estimate) | not run: rate below 1e-9, 7.98 wrong reads expected in 20 passes | - | - | - |
| A2-K4 0.85 ps code second, set B2-SG-85 | reads | sigma of a read 0.0878 steps, rate 4.85e-30 (normal estimate) | not run: rate below 1e-9, 1.07e-18 wrong reads expected in 20 passes | - | - | - |
| A2-K8 0.85 ps code second, set B2-SG-85 | reads | sigma of a read 0.129 steps, rate 8.58e-15 (normal estimate) | not run: rate below 1e-9, 9.45e-04 wrong reads expected in 20 passes | - | - | - |
| A2 0.85 ps code second, set B2-SG-85 | reads | sigma of a read 0.195 steps, rate 3.05e-07 (normal estimate) | 17072 of 5.50e+10 | 6.4e-05 +- 3e-06 | 0.37 +- 0.10 % | 3.8e-04 +- 3e-04 |
| A2-K4 0.40 ps code second, set B2-SG-40 | reads | sigma of a read 0.138 steps, rate 4.88e-13 (normal estimate) | not run: rate below 1e-9, 0.107 wrong reads expected in 20 passes | - | - | - |
| A2-K8 0.40 ps code second, set B2-SG-40 | reads | sigma of a read 0.161 steps, rate 5.66e-10 (normal estimate) | not run: rate below 1e-9, 62.3 wrong reads expected in 20 passes | - | - | - |
| A2 0.40 ps code second, set B2-SG-40 | reads | sigma of a read 0.247 steps, rate 5.31e-05 (normal estimate) | 2922962 of 5.50e+10 | 1.1e-04 +- 4e-06 | 0.56 +- 0.09 % | 1.8e-04 +- 2e-04 |
| A2-OO-K4 0.85 ps code second, set B2-OO-85 | reads | sigma of a read 0.0922 steps, rate 5.94e-08 (normal estimate) | 13081 of 2.20e+11 | 6.0e-05 +- 4e-06 | 0.29 +- 0.10 % | 1.2e-04 +- 2e-04 |
| A2-OO-K4 0.40 ps code second, set B2-OO-40 | reads | sigma of a read 0.127 steps, rate 8.64e-05 (normal estimate) | 19004898 of 2.20e+11 | 2.0e-04 +- 9e-06 | 0.57 +- 0.12 % | 2.5e-04 +- 6e-04 |
| A8 0.85 ps code second, set A8-85, K = 1 | analogue | sigma_cell 0.0157, 23.9 dB | 0 of 6.88e+09 | 0.0043 +- 1e-04 | 2.99 +- 0.28 % | 0.0014 +- 0.003 |
| A8 0.85 ps code second, set A8-85, K = 16 | analogue | sigma_cell 0.0165, 23.5 dB | 0 of 6.88e+09 | 0.0047 +- 2e-04 | 3.05 +- 0.41 % | 0.0027 +- 0.003 |
| A8 0.85 ps code second, set A8-85, K = 64 | analogue | sigma_cell 0.0151, 24.3 dB | 0 of 6.88e+09 | 0.004 +- 1e-04 | 2.91 +- 0.31 % | 0.0022 +- 0.002 |
| A8 0.40 ps code second, set A8-40, K = 1 | analogue | sigma_cell 0.0215, 21.2 dB | 0 of 6.88e+09 | 0.0078 +- 3e-04 | 3.94 +- 0.36 % | 0.0023 +- 0.003 |
| A8 0.40 ps code second, set A8-40, K = 16 | analogue | sigma_cell 0.0199, 21.9 dB | 0 of 6.88e+09 | 0.0068 +- 3e-04 | 3.74 +- 0.35 % | 9.0e-04 +- 0.003 |
| A8 0.40 ps code second, set A8-40, K = 64 | analogue | sigma_cell 0.0226, 20.8 dB | 0 of 6.88e+09 | 0.0085 +- 3e-04 | 4.03 +- 0.45 % | 0.0015 +- 0.004 |
| A8 0.85 ps code second, set U | fixed | arms with length errors of 1.0 % (rms) as in set U, no trim, noise of cold arms, code second | 0 of 3.44e+09 | 0.0055 +- 3e-04 | 3.41 +- 0.51 % | 0.003 +- 0.004 |
| A8 0.40 ps code second, set U | fixed | arms with length errors of 1.0 % (rms) as in set U, no trim, noise of cold arms, code second | 0 of 3.44e+09 | 0.0053 +- 2e-04 | 3.29 +- 0.54 % | 0.005 +- 0.003 |
| D16 0.85 ps code second, set U | fixed | arms with length errors of 1.0 % (rms) as in set U, no trim, noise of cold arms, code second | 683 of 2.75e+10 | 1.9e-05 +- 1e-05 | 0.16 +- 0.15 % | 7.1e-05 +- 2e-04 |
| D16 0.40 ps code second, set U | fixed | arms with length errors of 1.0 % (rms) as in set U, no trim, noise of cold arms, code second | 18525 of 2.75e+10 | 5.8e-05 +- 5e-06 | 0.57 +- 0.23 % | 3.9e-04 +- 4e-04 |
| D16 0.85 ps budget middle, no trim | fixed | whole budget of lane design, middle tolerances, no trim, noise of hot arms | 9116 of 2.75e+10 | 5.4e-05 +- 4e-06 | 0.51 +- 0.23 % | 3.7e-04 +- 3e-04 |
| D16 0.85 ps budget middle, trimmed | fixed | whole budget of lane design, middle tolerances, trimmed, noise of hot arms | 0 of 2.75e+10 | 0 +- 0 | 0.00 +- 0.00 % | 0 +- 0 |

**Table D1-d. One wrong read of D16** (two counts in one slot; total KL over the rest of the window)

| place | mean total KL | median | 99th percentile | share that changes a top byte |
|---|---|---|---|---|
| 2^0 | 2.78e-04 +- 6e-05 | 2.25e-13 | 0.0079 | 0.014 |
| 2^1 | 3.14e-04 +- 6e-05 | 3.53e-13 | 0.00755 | 0.020 |
| 2^2 | 4.80e-04 +- 7e-05 | 1.27e-12 | 0.00784 | 0.039 |
| 2^3 | 4.22e-04 +- 6e-05 | 3.77e-12 | 0.00702 | 0.041 |
| 2^4 | 7.52e-04 +- 8e-05 | 2.97e-06 | 0.00922 | 0.047 |
| 2^5 | 0.0013 +- 2e-04 | 5.50e-05 | 0.0167 | 0.082 |
| 2^6 | 0.00156 +- 1e-04 | 8.30e-05 | 0.014 | 0.092 |
| 2^7 | 0.00185 +- 1e-04 | 1.74e-04 | 0.0151 | 0.111 |
| any | 8.80e-04 +- 5e-05 | 3.81e-08 | 0.0137 | 0.056 |

By matrix: q 8.87e-04; k 0.00227; v 0.0017; o 0.00102; gate 4.42e-04; up 4.68e-04; down 6.60e-04; head 1.68e-06. By block: 0 0.00279; 1 6.62e-04; 2 8.91e-05; 3 4.96e-06.

**Table D1-e. Error over signal of the residual stream after each block** (20 draws)

| errors | put into | after block 0 | 1 | 2 | 3 | after the last norm | logits | KL |
|---|---|---|---|---|---|---|---|---|
| D16 p=1e-3 | all blocks | 0.00141 | 9.64e-04 | 0.00107 | 0.00174 | 0.00213 | 4.37e-04 | 0.0014 +- 7e-05 |
| D16 p=1e-3 | block 0 | 0.00141 | 5.30e-04 | 3.79e-04 | 3.19e-04 | 4.19e-04 | 1.03e-04 | 4.5e-04 +- 2e-05 |
| D16 p=1e-3 | block 1 | 0 | 4.46e-04 | 3.15e-04 | 2.69e-04 | 3.39e-04 | 8.45e-05 | 3.3e-04 +- 2e-05 |
| D16 p=1e-3 | block 2 | 0 | 0 | 4.22e-04 | 3.21e-04 | 3.95e-04 | 9.64e-05 | 3.6e-04 +- 1e-05 |
| D16 p=1e-3 | block 3 | 0 | 0 | 0 | 0.00101 | 0.00118 | 2.38e-04 | 4.7e-04 +- 2e-05 |
| analogue 25 dB | all blocks | 0.00322 | 0.00218 | 0.00238 | 0.00385 | 0.00471 | 9.53e-04 | 0.003 +- 1e-04 |
| analogue 25 dB | block 0 | 0.00323 | 0.0012 | 8.21e-04 | 6.26e-04 | 8.32e-04 | 1.91e-04 | 8.8e-04 +- 5e-05 |
| analogue 25 dB | block 1 | 0 | 0.00102 | 6.84e-04 | 5.19e-04 | 6.60e-04 | 1.53e-04 | 6.2e-04 +- 2e-05 |
| analogue 25 dB | block 2 | 0 | 0 | 9.50e-04 | 6.57e-04 | 8.12e-04 | 1.86e-04 | 7.1e-04 +- 3e-05 |
| analogue 25 dB | block 3 | 0 | 0 | 0 | 0.00228 | 0.00267 | 5.19e-04 | 0.001 +- 5e-05 |
| analogue 15 dB | all blocks | 0.032 | 0.0214 | 0.0231 | 0.0372 | 0.0453 | 0.00909 | 0.028 +- 0.001 |
| analogue 15 dB | block 0 | 0.0319 | 0.0117 | 0.00776 | 0.00535 | 0.00721 | 0.00155 | 0.0075 +- 4e-04 |
| analogue 15 dB | block 1 | 0 | 0.00999 | 0.00645 | 0.00434 | 0.00558 | 0.00118 | 0.0051 +- 2e-04 |
| analogue 15 dB | block 2 | 0 | 0 | 0.00935 | 0.00592 | 0.00738 | 0.00157 | 0.0063 +- 2e-04 |
| analogue 15 dB | block 3 | 0 | 0 | 0 | 0.0225 | 0.0259 | 0.00498 | 0.0099 +- 3e-04 |

**Table D1-f. Greedy runs of 512 bytes from 8 held-out prompts (one per Part), 20 runs each**, each compared with the clean run of the same batch (errors in every read, also of the prompt)

| run | runs that leave the clean run within 512 bytes | median first difference | chance to leave per byte | runs in a loop | distinct 8-grams | log-probability per byte, clean network | the same, full-precision network |
|---|---|---|---|---|---|---|---|
| clean greedy, 8 prompts, batch of 160 | - | - | - | 0.375 | 0.232 | -0.464 | -0.529 |
| clean greedy, batch of 8 against batch of 160 (rounding of the arithmetic only) | - | - | - | - | - | - | - |
| greedy rate D16 p=1e-06 | 0.713 | 188 | 0.0028 | 0.306 | 0.228 | -0.473 | -0.541 |
| greedy rate D16 p=1e-04 | 0.919 | 148 | 0.00499 | 0.256 | 0.234 | -0.476 | -0.545 |
| greedy rate D16 p=1e-03 | 0.988 | 107 | 0.0091 | 0.175 | 0.26 | -0.485 | -0.542 |
| greedy rate D16 p=1e-02 | 1 | 18 | 0.0341 | 0.0312 | 0.335 | -0.511 | -0.553 |
| greedy analogue 40.0 dB | 0.856 | 161 | 0.00425 | 0.287 | 0.224 | -0.47 | -0.544 |
| greedy analogue 30.0 dB | 0.994 | 107 | 0.00874 | 0.194 | 0.248 | -0.481 | -0.548 |
| greedy analogue 20.0 dB | 1 | 22 | 0.0273 | 0.0563 | 0.323 | -0.513 | -0.552 |
| greedy analogue 10.0 dB | 1 | 5 | 0.112 | 0 | 0.591 | -0.559 | -0.614 |
| sampler T=0.3 | 1 | 6 | 0.112 | 0 | 0.702 | -0.557 | -0.623 |
| sampler T=0.5 | 1 | 4 | 0.169 | 0 | 0.87 | -0.64 | -0.723 |
| sampler T=1.0 | 1 | 1 | 0.331 | 0 | 0.988 | -1.06 | -1.26 |
| seed: same again | - | - | - | - | - | - | - |
| seed: another seed | - | - | - | - | - | - | - |
| noise again 30 dB | - | - | - | - | - | - | - |
| noise again 20 dB | - | - | - | - | - | - | - |

**Table D2-a. Only the last read noisy, largest output taken, against sampling at temperature T** (2,048 positions; exact integrals)

| T | filter | equal normal noise: sigma | KL(sampler, noisy) | total variation | unit's noise (A8): sigma_cell | dB | KL | total variation |
|---|---|---|---|---|---|---|---|---|
| 0.25 | no filter | 0.369 | 0.00366 | 0.0117 | 0.13 | 5.57 | 0.00982 | 0.0198 |
| 0.25 | top-k 20, top-p 0.95 | 0.328 | 6.38e-04 | 0.00514 | 0.122 | 6.09 | 0.00331 | 0.0125 |
| 0.5 | no filter | 0.789 | 0.00992 | 0.0266 | 0.263 | -0.575 | 0.026 | 0.0434 |
| 0.5 | top-k 20, top-p 0.95 | 0.712 | 0.00271 | 0.015 | 0.256 | -0.343 | 0.0104 | 0.0298 |
| 0.7 | no filter | 1.16 | 0.0159 | 0.0396 | 0.347 | -2.98 | 0.051 | 0.0604 |
| 0.7 | top-k 20, top-p 0.95 | 1.04 | 0.00465 | 0.0231 | 0.36 | -3.29 | 0.0167 | 0.0432 |
| 1 | no filter | 1.77 | 0.0278 | 0.0607 | 0.429 | -4.81 | 0.148 | 0.0996 |
| 1 | top-k 20, top-p 0.95 | 1.55 | 0.00691 | 0.0334 | 0.506 | -6.25 | 0.023 | 0.0576 |
| 1.5 | no filter | 2.94 | 0.0477 | 0.0965 | 0.528 | -6.61 | 0.558 | 0.236 |
| 1.5 | top-k 20, top-p 0.95 | 2.44 | 0.00966 | 0.0443 | 0.727 | -9.4 | 0.0352 | 0.0776 |

**Table D2-b. The unit's own noise in the last read, as it is: which temperature it stands for**

| case | sigma_cell | best T | KL at best T | total variation | share of the clean top byte |
|---|---|---|---|---|---|
| 0.85 ps, cold arms, reads averaged 1, clock size 1.00 | 0.0153 | 0.0316 | 7.80e-04 | 0.00216 | 0.989 |
| 0.85 ps, cold arms, reads averaged 4, clock size 1.00 | 0.0153 | 0.02 | 9.01e-04 | 0.00117 | 0.995 |
| 0.85 ps, cold arms, reads averaged 16, clock size 1.00 | 0.0153 | 0.02 | 0.0117 | 0.00317 | 0.997 |
| 0.85 ps, cold arms, reads averaged 1, clock size 0.50 | 0.0153 | 0.0616 | 0.00163 | 0.00424 | 0.978 |
| 0.85 ps, cold arms, reads averaged 1, clock size 0.25 | 0.0153 | 0.119 | 0.00385 | 0.00914 | 0.956 |
| 0.85 ps, hot arms, reads averaged 1, clock size 1.00 | 0.0208 | 0.0427 | 0.00103 | 0.00284 | 0.985 |
| 0.85 ps, hot arms, reads averaged 4, clock size 1.00 | 0.0208 | 0.0219 | 5.59e-04 | 0.00156 | 0.993 |
| 0.85 ps, hot arms, reads averaged 16, clock size 1.00 | 0.0208 | 0.02 | 0.00455 | 0.00222 | 0.996 |
| 0.85 ps, hot arms, reads averaged 1, clock size 0.50 | 0.0208 | 0.0827 | 0.00244 | 0.00601 | 0.97 |
| 0.85 ps, hot arms, reads averaged 1, clock size 0.25 | 0.0208 | 0.159 | 0.00552 | 0.0128 | 0.94 |
| 0.85 ps, published parts 0.2 fF, reads averaged 1, clock size 1.00 | 0.225 | 0.411 | 0.0201 | 0.0383 | 0.84 |
| 0.85 ps, published parts 0.2 fF, reads averaged 4, clock size 1.00 | 0.225 | 0.212 | 0.00802 | 0.0178 | 0.919 |
| 0.85 ps, published parts 0.5 fF, reads averaged 1, clock size 1.00 | 0.234 | 0.426 | 0.0212 | 0.04 | 0.834 |
| 0.85 ps, published parts 0.5 fF, reads averaged 4, clock size 1.00 | 0.234 | 0.219 | 0.00842 | 0.0185 | 0.916 |
| 0.40 ps, cold arms, reads averaged 1, clock size 1.00 | 0.0218 | 0.0446 | 0.00108 | 0.00297 | 0.984 |
| 0.40 ps, cold arms, reads averaged 4, clock size 1.00 | 0.0218 | 0.0229 | 5.82e-04 | 0.00162 | 0.992 |
| 0.40 ps, cold arms, reads averaged 16, clock size 1.00 | 0.0218 | 0.02 | 0.00387 | 0.00205 | 0.996 |
| 0.40 ps, cold arms, reads averaged 1, clock size 0.50 | 0.0218 | 0.0863 | 0.00259 | 0.00632 | 0.968 |
| 0.40 ps, cold arms, reads averaged 1, clock size 0.25 | 0.0218 | 0.166 | 0.00583 | 0.0134 | 0.937 |
| 0.40 ps, hot arms, reads averaged 1, clock size 1.00 | 0.0312 | 0.063 | 0.00168 | 0.00434 | 0.977 |
| 0.40 ps, hot arms, reads averaged 4, clock size 1.00 | 0.0312 | 0.0323 | 7.95e-04 | 0.0022 | 0.989 |
| 0.40 ps, hot arms, reads averaged 16, clock size 1.00 | 0.0312 | 0.02 | 8.11e-04 | 0.00116 | 0.994 |
| 0.40 ps, hot arms, reads averaged 1, clock size 0.50 | 0.0312 | 0.121 | 0.00395 | 0.00937 | 0.955 |
| 0.40 ps, hot arms, reads averaged 1, clock size 0.25 | 0.0312 | 0.233 | 0.00917 | 0.0199 | 0.91 |
| 0.40 ps, published parts 0.2 fF, reads averaged 1, clock size 1.00 | 0.327 | 0.596 | 0.0391 | 0.0606 | 0.768 |
| 0.40 ps, published parts 0.2 fF, reads averaged 4, clock size 1.00 | 0.327 | 0.3 | 0.013 | 0.0267 | 0.884 |
| 0.40 ps, published parts 0.5 fF, reads averaged 1, clock size 1.00 | 0.339 | 0.62 | 0.0434 | 0.0644 | 0.758 |
| 0.40 ps, published parts 0.5 fF, reads averaged 4, clock size 1.00 | 0.339 | 0.312 | 0.0137 | 0.0279 | 0.879 |

**Table D2-c. Noise inside the network (all matrices but the head), 64 draws**

| errors | mean distribution: best T | KL at T = 1 | KL at best T | KL with a best T for every position | largest output: best T | its total variation | total variation of 64 true samples |
|---|---|---|---|---|---|---|---|
| analogue 30 dB | 1.002 | 8.59e-05 | 8.43e-05 | 7.24e-05 | 0.0327 | 0.00794 | 0.00209 |
| analogue 25 dB | 1.004 | 1.57e-04 | 1.45e-04 | 1.18e-04 | 0.0592 | 0.0125 | 0.00407 |
| analogue 20 dB | 1.013 | 5.07e-04 | 3.97e-04 | 2.83e-04 | 0.0938 | 0.0207 | 0.00657 |
| analogue 15 dB | 1.043 | 0.00336 | 0.00221 | 0.00138 | 0.167 | 0.0377 | 0.0116 |
| analogue 10 dB | 1.139 | 0.0269 | 0.0146 | 0.0085 | 0.283 | 0.0735 | 0.0207 |
| rate D16 p=1e-04 | 1 | 5.24e-05 | 5.24e-05 | 4.67e-05 | 0.0162 | 0.00504 | 9.92e-04 |
| rate D16 p=1e-03 | 1.002 | 9.52e-05 | 9.26e-05 | 7.78e-05 | 0.0397 | 0.009 | 0.00257 |
| rate D16 p=1e-02 | 1.018 | 8.11e-04 | 6.06e-04 | 4.14e-04 | 0.113 | 0.0247 | 0.00782 |

**Table D3-a. Ways of reading a row with the sign input** (wrong results per result; closed forms checked by drawing: 68 compared, largest deviation 2.0 standard errors)

| sigma of a read, steps | plain | parity | detect, repeat | mean of 2 | mean of 3 | mean of 4 | majority of 3 | plain mean of 3 | plain majority of 3 |
|---|---|---|---|---|---|---|---|---|---|
| 0.0833 | 1.9e-09 (1 reads) | 3.4e-33 (1 reads) | 1.7e-72 (1 reads) | 1.2e-64 (2 reads) | 5.0e-96 (3 reads) | 2.2e-127 (4 reads) | 1.7e-65 (3 reads) | 2.6e-25 (3 reads) | 5.7e-18 (3 reads) |
| 0.125 | 6.3e-05 (1 reads) | 1.2e-15 (1 reads) | 3.6e-33 (1 reads) | 1.1e-29 (2 reads) | 1.2e-43 (3 reads) | 1.3e-57 (4 reads) | 2.3e-30 (3 reads) | 4.3e-12 (3 reads) | 6.0e-09 (3 reads) |
| 0.18 | 0.0055 (1 reads) | 2.8e-08 (1 reads) | 7.9e-17 (1.01 reads) | 3.9e-15 (2 reads) | 6.4e-22 (3 reads) | 1.1e-28 (4 reads) | 1.1e-15 (3 reads) | 1.5e-06 (3 reads) | 4.5e-05 (3 reads) |
| 0.25 | 0.046 (1 reads) | 6.3e-05 (1 reads) | 2.1e-09 (1.05 reads) | 1.5e-08 (2 reads) | 4.3e-12 (3 reads) | 1.2e-15 (4 reads) | 6.0e-09 (3 reads) | 5.3e-04 (3 reads) | 0.0031 (3 reads) |
| 0.3 | 0.096 (1 reads) | 8.6e-04 (1 reads) | 6.3e-07 (1.11 reads) | 2.4e-06 (2 reads) | 7.8e-09 (3 reads) | 2.6e-11 (4 reads) | 1.1e-06 (3 reads) | 0.0039 (3 reads) | 0.013 (3 reads) |
| 0.35 | 0.15 (1 reads) | 0.0043 (1 reads) | 2.2e-05 (1.18 reads) | 5.3e-05 (2 reads) | 7.5e-07 (3 reads) | 1.1e-08 (4 reads) | 2.7e-05 (3 reads) | 0.013 (3 reads) | 0.033 (3 reads) |
| 0.4 | 0.21 (1 reads) | 0.012 (1 reads) | 2.2e-04 (1.27 reads) | 4.1e-04 (2 reads) | 1.5e-05 (3 reads) | 5.7e-07 (4 reads) | 2.3e-04 (3 reads) | 0.03 (3 reads) | 0.062 (3 reads) |
| 0.46 | 0.28 (1 reads) | 0.03 (1 reads) | 0.0015 (1.38 reads) | 0.0021 (2 reads) | 1.7e-04 (3 reads) | 1.4e-05 (4 reads) | 0.0013 (3 reads) | 0.06 (3 reads) | 0.1 (3 reads) |
| 0.5 | 0.32 (1 reads) | 0.046 (1 reads) | 0.0039 (1.46 reads) | 0.0047 (2 reads) | 5.3e-04 (3 reads) | 6.3e-05 (4 reads) | 0.0031 (3 reads) | 0.083 (3 reads) | 0.14 (3 reads) |
| 0.6 | 0.4 (1 reads) | 0.096 (1 reads) | 0.02 (1.65 reads) | 0.018 (2 reads) | 0.0039 (3 reads) | 8.6e-04 (4 reads) | 0.013 (3 reads) | 0.15 (3 reads) | 0.21 (3 reads) |
| 0.8 | 0.53 (1 reads) | 0.21 (1 reads) | 0.11 (1.9 reads) | 0.077 (2 reads) | 0.03 (3 reads) | 0.012 (4 reads) | 0.062 (3 reads) | 0.28 (3 reads) | 0.35 (3 reads) |
| 0.9 | 0.58 (1 reads) | 0.27 (1 reads) | 0.18 (1.95 reads) | 0.12 (2 reads) | 0.054 (3 reads) | 0.026 (4 reads) | 0.097 (3 reads) | 0.34 (3 reads) | 0.41 (3 reads) |

**Table D3-b. The same ways of reading inside the network** (rows of 16, sign input; 20 draws)

| sigma of a read | way | wrong results | reads per result | KL | top byte changed | loss added |
|---|---|---|---|---|---|---|
| 0.25 | plain | 0.0455 | 1 | 0.016 +- 7e-04 | 5.58 +- 0.35 % | 0.0055 +- 0.004 |
| 0.25 | parity | 6.33e-05 | 1 | 2.0e-04 +- 9e-06 | 0.66 +- 0.17 % | 2.3e-04 +- 4e-04 |
| 0.25 | detect, repeat | 2.07e-09 | 1.05 | 2.5e-06 +- 2e-06 | 0.03 +- 0.04 % | 3.5e-05 +- 5e-05 |
| 0.25 | mean of 2 | 1.54e-08 | 2 | 2.0e-05 +- 6e-06 | 0.15 +- 0.07 % | 1.3e-04 +- 2e-04 |
| 0.25 | mean of 3 | 4.26e-12 | 3 | fewer than one wrong result expected in the 20 draws; not run | - | - |
| 0.25 | mean of 4 | 1.24e-15 | 4 | fewer than one wrong result expected in the 20 draws; not run | - | - |
| 0.25 | majority of 3 | 6.02e-09 | 3 | 8.1e-06 +- 4e-06 | 0.06 +- 0.05 % | 5.6e-05 +- 9e-05 |
| 0.25 | plain mean of 3 | 5.32e-04 | 3 | 3.0e-04 +- 1e-05 | 0.89 +- 0.14 % | 3.3e-04 +- 5e-04 |
| 0.25 | plain majority of 3 | 0.00306 | 3 | 0.0012 +- 4e-05 | 1.60 +- 0.26 % | 8.7e-04 +- 0.001 |
| 0.35 | plain | 0.153 | 1 | more than 5e-2 wrong results: not run (placed on the sweep of d1_sweep.py by equal error power) | - | - |
| 0.35 | parity | 0.00427 | 1 | 0.0061 +- 2e-04 | 3.33 +- 0.33 % | 9.4e-04 +- 0.003 |
| 0.35 | detect, repeat | 2.15e-05 | 1.18 | 1.3e-04 +- 6e-06 | 0.61 +- 0.11 % | 3.5e-04 +- 4e-04 |
| 0.35 | mean of 2 | 5.33e-05 | 2 | 1.8e-04 +- 1e-05 | 0.65 +- 0.11 % | 4.0e-04 +- 5e-04 |
| 0.35 | mean of 3 | 7.47e-07 | 3 | 8.3e-05 +- 3e-06 | 0.47 +- 0.12 % | 3.8e-04 +- 3e-04 |
| 0.35 | mean of 4 | 1.10e-08 | 4 | 1.4e-05 +- 7e-06 | 0.10 +- 0.09 % | 3.5e-05 +- 8e-05 |
| 0.35 | majority of 3 | 2.74e-05 | 3 | 1.4e-04 +- 5e-06 | 0.60 +- 0.10 % | 2.2e-04 +- 3e-04 |
| 0.35 | plain mean of 3 | 0.0133 | 3 | 0.0048 +- 2e-04 | 2.95 +- 0.35 % | 0.0015 +- 0.002 |
| 0.35 | plain majority of 3 | 0.0334 | 3 | 0.012 +- 5e-04 | 4.69 +- 0.41 % | 0.0039 +- 0.005 |
| 0.46 | plain | 0.277 | 1 | more than 5e-2 wrong results: not run (placed on the sweep of d1_sweep.py by equal error power) | - | - |
| 0.46 | parity | 0.0297 | 1 | 0.042 +- 0.001 | 8.98 +- 0.60 % | 0.017 +- 0.007 |
| 0.46 | detect, repeat | 0.00153 | 1.38 | 0.0023 +- 8e-05 | 2.06 +- 0.27 % | 6.7e-04 +- 0.002 |
| 0.46 | mean of 2 | 0.00211 | 2 | 0.0031 +- 1e-04 | 2.44 +- 0.33 % | 4.4e-04 +- 0.002 |
| 0.46 | mean of 3 | 1.66e-04 | 3 | 3.5e-04 +- 2e-05 | 0.81 +- 0.17 % | 1.1e-05 +- 7e-04 |
| 0.46 | mean of 4 | 1.37e-05 | 4 | 1.1e-04 +- 3e-06 | 0.57 +- 0.12 % | 2.3e-04 +- 4e-04 |
| 0.46 | majority of 3 | 0.00131 | 3 | 0.002 +- 8e-05 | 2.04 +- 0.26 % | 7.0e-04 +- 0.002 |
| 0.46 | plain mean of 3 | 0.0597 | 3 | more than 5e-2 wrong results: not run (placed on the sweep of d1_sweep.py by equal error power) | - | - |
| 0.46 | plain majority of 3 | 0.105 | 3 | more than 5e-2 wrong results: not run (placed on the sweep of d1_sweep.py by equal error power) | - | - |
| 0.6 | plain | 0.405 | 1 | more than 5e-2 wrong results: not run (placed on the sweep of d1_sweep.py by equal error power) | - | - |
| 0.6 | parity | 0.0956 | 1 | more than 5e-2 wrong results: not run (placed on the sweep of d1_sweep.py by equal error power) | - | - |
| 0.6 | detect, repeat | 0.0204 | 1.65 | 0.029 +- 8e-04 | 7.28 +- 0.36 % | 0.0085 +- 0.005 |

**Table D3-c. Training with the errors switched on** (250 steps from the trained network; loss in nats per byte on the 2,048 positions; 20 draws)

| network | errors in the test | loss | KL from its own clean output | top byte changed |
|---|---|---|---|---|
| ft_none | none | 1.964 | - | - |
| ft_none | a8 hot arms 0.85 ps (21.5 dB) | 1.966 +- 0.003 | 0.0073 +- 3e-04 | 4.15 +- 0.34 % |
| ft_none | a8 10 dB | 2.005 +- 0.01 | 0.1 +- 0.003 | 15.02 +- 0.42 % |
| ft_none | D16 p=1e-3 | 1.964 +- 0.001 | 0.0015 +- 8e-05 | 1.89 +- 0.26 % |
| ft_none | own chip, arms 2 % unequal, A8 with hot arms | 1.98 +- 0.003 | 0.019 +- 7e-04 | 6.56 +- 0.38 % |
| ft_none | other chips, arms 2 % unequal, A8 with hot arms | 1.969 +- 0.008 | 0.019 +- 6e-04 | 6.68 +- 0.48 % |
| ft_a8_hot | none | 1.976 | - | - |
| ft_a8_hot | a8 hot arms 0.85 ps (21.5 dB) | 1.977 +- 0.003 | 0.0068 +- 2e-04 | 3.60 +- 0.41 % |
| ft_a8_hot | a8 10 dB | 2.008 +- 0.01 | 0.1 +- 0.003 | 14.34 +- 0.62 % |
| ft_a8_hot | D16 p=1e-3 | 1.976 +- 0.001 | 0.0014 +- 5e-05 | 1.45 +- 0.14 % |
| ft_a8_hot | own chip, arms 2 % unequal, A8 with hot arms | 1.993 +- 0.003 | 0.018 +- 7e-04 | 5.86 +- 0.33 % |
| ft_a8_hot | other chips, arms 2 % unequal, A8 with hot arms | 1.979 +- 0.009 | 0.018 +- 5e-04 | 6.16 +- 0.51 % |
| ft_a8_10dB | none | 1.989 | - | - |
| ft_a8_10dB | a8 hot arms 0.85 ps (21.5 dB) | 1.991 +- 0.003 | 0.0061 +- 3e-04 | 3.67 +- 0.34 % |
| ft_a8_10dB | a8 10 dB | 2.016 +- 0.01 | 0.086 +- 0.002 | 13.57 +- 0.65 % |
| ft_a8_10dB | D16 p=1e-3 | 1.99 +- 0.001 | 0.0012 +- 6e-05 | 1.74 +- 0.24 % |
| ft_a8_10dB | own chip, arms 2 % unequal, A8 with hot arms | 1.998 +- 0.003 | 0.015 +- 5e-04 | 5.28 +- 0.36 % |
| ft_a8_10dB | other chips, arms 2 % unequal, A8 with hot arms | 1.993 +- 0.009 | 0.016 +- 6e-04 | 5.82 +- 0.31 % |
| ft_counts | none | 1.976 | - | - |
| ft_counts | a8 hot arms 0.85 ps (21.5 dB) | 1.979 +- 0.003 | 0.0071 +- 3e-04 | 3.99 +- 0.39 % |
| ft_counts | a8 10 dB | 2.012 +- 0.009 | 0.1 +- 0.003 | 14.59 +- 0.52 % |
| ft_counts | D16 p=1e-3 | 1.976 +- 1e-03 | 0.0015 +- 8e-05 | 1.59 +- 0.16 % |
| ft_counts | own chip, arms 2 % unequal, A8 with hot arms | 1.994 +- 0.003 | 0.018 +- 5e-04 | 6.50 +- 0.29 % |
| ft_counts | other chips, arms 2 % unequal, A8 with hot arms | 1.982 +- 0.008 | 0.018 +- 5e-04 | 6.72 +- 0.55 % |
| ft_chip | none | 1.972 | - | - |
| ft_chip | a8 hot arms 0.85 ps (21.5 dB) | 1.975 +- 0.003 | 0.0072 +- 2e-04 | 4.42 +- 0.46 % |
| ft_chip | a8 10 dB | 2.013 +- 0.009 | 0.1 +- 0.003 | 15.07 +- 0.81 % |
| ft_chip | D16 p=1e-3 | 1.973 +- 0.001 | 0.0015 +- 6e-05 | 2.07 +- 0.30 % |
| ft_chip | own chip, arms 2 % unequal, A8 with hot arms | 1.978 +- 0.003 | 0.018 +- 5e-04 | 6.68 +- 0.39 % |
| ft_chip | other chips, arms 2 % unequal, A8 with hot arms | 1.979 +- 0.01 | 0.018 +- 5e-04 | 6.71 +- 0.41 % |
