| result | what (0.85 ps / 0.40 ps) | the record | the same program here | lane design's own program | reproduced |
|---|---|---|---|---|---|
| 1 | largest difference between gate = 1 and the package's program | 0.0 | 0.0e+00 / 0.0e+00 | 4e-16 (leap8 against Part VII's leap) | yes |
| 2 | step of a cell | 0.5873 / 0.4067 | 0.5873 / 0.4067 | 0.5873 / 0.4067 | yes |
| 2 | burst on or off in any history of three slots: largest error, steps | 0.0000 / 0.0000 | 0.0000 / 0.0000 | 0.00000 / 0.00001 | yes |
| 2 | a weight changed between slots: what is left in the next read, steps along | 0.0014 / 0.0016 | 0.0014 / 0.0016 | 0.0014 / 0.0020 (all nine pairs of trits) | yes |
| 2 | weight on the inner gate alone, outer gates at 0.20, 0.60, 1.00: share of the step | 0.980, 0.970, 0.944 / 0.957, 0.954, 0.935 | 0.980, 0.970, 0.944 / 0.957, 0.954, 0.935 | 0.980, 0.970, 0.944 / 0.957, 0.954, 0.935 | yes |
| 3 | read at 0.25, 1/3, 0.5, 2/3, 0.75 of the clock, steps | 0.323, 0.424, 0.610, 0.770, 0.839 / 0.299, 0.395, 0.577, 0.741, 0.815 | 0.323, 0.424, 0.610, 0.770, 0.839 / 0.299, 0.395, 0.577, 0.741, 0.815 | 0.323, 0.424, 0.610, 0.770, 0.839 / 0.299, 0.395, 0.577, 0.741, 0.815 | yes |
| 3 | largest part across the axis at a smaller clock, steps | 0.09 (at most) | 0.081 / 0.091 | 0.081 / 0.091 | yes |
| 3 | sizes that change from slot to slot: largest difference from the held table, steps | 0.0000 / 0.0000 | 0.0000 / 0.0000 | 0.00000 / 0.00001 | yes |
| 4 | one arm 1 % longer or shorter: a zero reads, steps along | 0.025 to 0.038 | 0.025 to 0.038 | 0.023 to 0.040 | yes |
| 4 | one arm 2 % longer or shorter: a zero reads, steps along | 0.047 to 0.080 | 0.047 to 0.080 | 0.044 to 0.083 | yes |
| 4 | the outer S gates cannot trim an arm (within 0.10 of level) | no zero found | no zero found in 4 of 4 cases | not run | yes |
| 4 | shift of the inner gate of the arm that is 1 % longer that nulls a zero, mV (H, L) | +27, +37 / +29, +19 | +27, +37 / +29, +19 | +26, +38 / +29, +19 | yes |
| 5 | noise scale 1: F of a cell, burst on | 34.5 / 24.5 | 34.5 / 24.5 | 34.0 / 24.9 (own rows, sign input) | yes |
| 5 | noise scale 1: F of a row of 4, bursts on or off, 4,000 drawn rows | 16.2 / 11.5 | 16.2 / 11.5 | 16.9 / 11.5 (own rows) | yes |
| 5 | noise scale 1: F of a row of 8, bursts on or off, 4,000 drawn rows | 11.9 / 8.2 | 11.9 / 8.2 | 11.9 / 8.2 (own rows) | yes |
| 5 | noise scale 1: F of a row of 16, bursts on or off, 4,000 drawn rows | 8.1 / 5.8, 0 and 0 wrong | 8.1 / 5.8, 0 and 0 wrong | 8.5 / 5.8 (own rows) | yes |
| 5 | noise scale 1: F of a row of 32, bursts on or off, 4,000 drawn rows | 5.8 / 4.1, 0 and 0 wrong | 5.8 / 4.1, 0 and 0 wrong | 6.1 / 4.1 (own rows) | yes |
| 5 | noise scale 1: F of a row of 64, bursts on or off, 4,000 drawn rows | 4.1 / 2.9, 0 and 13 wrong | 4.1 / 2.9, 0 and 13 wrong | 4.4 / 2.9 (own rows) | yes |
| 5 | noise scale 2: F of a cell, burst on | 16.2 / 11.9 | 16.2 / 11.9 | - / 12.3 (own rows, sign input) | yes |
| 5 | noise scale 2: F of a row of 16, bursts on or off, 4,000 drawn rows | 4.0 / 2.9, 1 and 13 wrong | 4.0 / 2.9, 1 and 13 wrong | - / 2.6 (own rows) | yes |
| 6 | input as the sign of the burst: largest distance from +1, -1 or 0, steps, eight sequences | 0.0000 | 0.0000 | 0.00000 / 0.00000 (all eight histories of three slots) | yes |
