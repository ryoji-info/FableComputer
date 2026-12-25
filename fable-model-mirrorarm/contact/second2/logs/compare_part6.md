**Tuning rows (128 slots each)**

| set, clock | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margin of SUM | F of SUM, CARRY | wrong SUM / CARRY / OR | largest fluid speed |
|---|---|---|---|---|---|---|---|
| N, no drift, 0.120: this run (corrected ends) | 0.470, 0.500 | 33.1 | 0.278 | 0.139 | 13.7, 13.3 | 0 / 0 / 0 | 0.357 |
| Part VI, Table B10, density kept (Section 7.9) | - | - | - | 0.138 | smaller one 13.3 | none wrong | 0.356 |
| Part VI, Table 5, both conditions at all times (Sections 6, 7) | 0.437, 0.480 | 32 | 0.254 | 0.127 | 13.4, 13.0 | none wrong | 0.292 |
| N, no drift, 0.140: this run (corrected ends) | 0.516, 0.562 | 31.1 | 0.292 | 0.146 | 15.3, 15.5 | 0 / 0 / 0 | 0.406 |
| Part VI, Table B10, density kept (Section 7.9) | - | - | - | 0.145 | smaller one 15.1 | none wrong | 0.405 |
| Part VI, Table 5, both conditions at all times (Sections 6, 7) | 0.479, 0.538 | 30 | 0.266 | 0.133 | 15.1, 15.6 | none wrong | 0.318 |
| D, 0.5 of the threshold, 0.060: this run (corrected ends) | 0.424, 0.355 | 60.1 | 0.394 | 0.197 | 12.2, 11.0 | 0 / 0 / 0 | 0.373 |
| Part VI, Table B10, density kept (Section 7.9) | - | - | - | 0.196 | smaller one 10.9 | none wrong | 0.371 |
| Part VI, Table 5, both conditions at all times (Sections 6, 7) | 0.415, 0.347 | 58 | 0.372 | 0.186 | 12.2, 11.0 | none wrong | 0.355 |

**Test rows (1,024 slots at 1 and 2 times, 512 at 3 and 4 times the thermal noise).** "Density kept": Part VI's rows with the same seeds and the density kept at x = 0 while fluid flows out, but the published drain end (counts: Table B10 of the text; the split, F and the speed: the package's own reading, control/source_rows/read.json). "Both": Part VI's published rows, both conditions at all times (final design: Tables 4 and B4, clock 0.060; control: Table B8, clock 0.140, because Part VI has no test rows of that kind at 0.120).

| set, clock, noise | wrong SUM / CARRY / OR: this run | density kept | both | F SUM / CARRY / OR: this run | density kept | both | lowest right level: this run | density kept | both | fluid speed: this run, density kept, both |
|---|---|---|---|---|---|---|---|---|---|---|
| D, 0.060, 1 x | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 11.81 / 12.06 / 12.03 | 11.71 / 11.94 / 11.92 | 11.82 / 12.06 / 12.04 | 0.71 / 0.77 / 0.76 | 0.70 / 0.77 / 0.76 | 0.72 / 0.77 / 0.75 | 0.377, 0.374, 0.357 |
| D, 0.060, 2 x | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 5.54 / 6.13 / 6.12 | 5.49 / 6.08 / 6.07 | 5.57 / 6.16 / 6.15 | 0.42 / 0.49 / 0.44 | 0.42 / 0.49 / 0.44 | 0.44 / 0.47 / 0.44 | 0.398, 0.396, 0.375 |
| D, 0.060, 3 x | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 | 3.88 / 3.66 / 3.66 | 3.84 / 3.63 / 3.63 | 3.87 / 3.65 / 3.65 | 0.22 / 0.27 / 0.11 | 0.21 / 0.26 / 0.10 | 0.20 / 0.24 / 0.11 | 0.406, 0.404, 0.383 |
| D, 0.060, 4 x | 2 / 0 / 3 | 4 / 0 / 3 | 2 / 0 / 3 | 2.97 / 2.92 / 2.91 | 2.94 / 2.89 / 2.88 | 2.99 / 2.93 / 2.93 | 0.00 / 0.25 / 0.08 | 0.05 / 0.25 / 0.07 | 0.01 / 0.24 / 0.09 | 0.433, 0.431, 0.402 |
| N, 0.120, 1 x | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 (0.140) | 13.27 / 13.27 / 13.28 | 13.26 / 13.23 / 13.24 | 14.79 / 15.06 / 15.04 (0.140) | 0.73 / 0.78 / 0.76 | 0.73 / 0.78 / 0.76 | 0.73 / 0.78 / 0.78 (0.140) | 0.366, 0.365, 0.318 (0.140) |
| N, 0.120, 2 x | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 (0.140) | 6.50 / 6.80 / 6.81 | 6.50 / 6.79 / 6.79 | 7.19 / 7.34 / 7.33 (0.140) | 0.49 / 0.49 / 0.41 | 0.49 / 0.48 / 0.41 | 0.52 / 0.56 / 0.55 (0.140) | 0.379, 0.378, 0.326 (0.140) |
| N, 0.120, 3 x | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 (0.140) | 4.28 / 4.36 / 4.37 | 4.28 / 4.36 / 4.36 | 4.91 / 4.89 / 4.89 (0.140) | 0.26 / 0.45 / 0.42 | 0.25 / 0.45 / 0.42 | 0.46 / 0.55 / 0.34 (0.140) | 0.397, 0.396, 0.336 (0.140) |
| N, 0.120, 4 x | 0 / 0 / 0 | 0 / 0 / 1 | 0 / 0 / 0 (0.140) | 3.45 / 3.31 / 3.31 | 3.45 / 3.30 / 3.30 | 3.98 / 3.84 / 3.84 (0.140) | 0.12 / 0.08 / 0.00 | 0.12 / 0.08 / 0.23 | 0.26 / 0.25 / 0.12 (0.140) | 0.419, 0.418, 0.344 (0.140) |
