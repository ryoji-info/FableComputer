# Recount of the rows with noise of Part VI's first code with a contact at the source end

| design | contact in ohm um | noise rule | result of the recount | chosen clock, read end | wrong SUM / CARRY / OR of 1,024, noise x 1 | noise x 2 | other noise sizes | works | what differs between the two readings |
|---|---|---|---|---|---|---|---|---|---|
| N | none | B | confirmed | 0.120, 38.864 | 0 / 0 / 0 | 0 / 0 / 0 | x 3: 0 / 0 / 0 of 512; x 4: 1 / 0 / 0 of 512 | yes | late digits of sizes, angle and wave; wave at the chosen clock: driver 0.2794151, recount 0.2794157 |
| D | none | B | confirmed; one note differs | 0.060, 42.864 | 0 / 0 / 0 | 0 / 0 / 0 | x 3: 0 / 0 / 0 of 512; x 4: 2 / 3 / 0 of 512 | yes | the note: driver "", recount "at the end of the list"; late digits of sizes, angle and wave; wave at the chosen clock: driver 0.3980717, recount 0.3980870 |
| N | 20 | B | confirmed | 0.200, 38.864 | 0 / 0 / 0 | 0 / 0 / 0 | - | yes | sizes, angle and wave from the 8th digit on |
| N | 57.2 | B | confirmed | 0.320, 38.864 | 0 / 0 / 0 | 39 / 29 / 24 | - | yes | nothing |
| N | 100 | B | confirmed | 0.400 (end of the list), 38.864 | 2 / 3 / 0 | 126 / 57 / 45 | x 0.5: 0 / 0 / 0 of 1,024; x 0.25: 0 / 0 / 0 of 1,024 | no | nothing |
| N | 150 | B | confirmed | 0.400 (end of the list), 42.864 | 27 / 17 / 15 | 214 / 99 / 118 | x 0.5: 0 / 0 / 0 of 1,024; x 0.25: 0 / 0 / 0 of 1,024 | no | nothing |
| N | 200 | B | confirmed | 0.400 (end of the list), 42.864 | 37 / 19 / 24 | 241 / 108 / 134 | x 0.5: 0 / 0 / 0 of 1,024; x 0.25: 0 / 0 / 0 of 1,024 | no | sizes, angle and wave from the 8th digit on |
| N | 65, law 0.5 | B | confirmed | 0.400 (end of the list), 42.864 | 0 / 0 / 0 | 0 / 0 / 1 | - | yes | nothing |
| N | 150, law 0.26 | B | confirmed | 0.400 (end of the list), 42.864 | 19 / 12 / 10 | 196 / 81 / 99 | x 0.5: 0 / 0 / 0 of 1,024; x 0.25: 0 / 0 / 0 of 1,024 | no | nothing |
| D | 57.2 | B | confirmed | 0.260 (end of the list), 42.864 | 0 / 0 / 2 | 42 / 22 / 30 | x 0.5: 0 / 0 / 0 of 1,024; x 0.25: 0 / 0 / 0 of 1,024 | no | nothing |
| D | 150 | B | confirmed | 0.320 (end of the list), 38.864 | 73 / 29 / 40 | 291 / 141 / 149 | x 0.5: 0 / 0 / 0 of 1,024; x 0.25: 0 / 0 / 0 of 1,024 | no | nothing |
| D | 65, law 0.5 | B | confirmed | 0.260 (end of the list), 42.864 | 0 / 0 / 0 | 70 / 39 / 38 | - | yes | nothing |
| N | 57.2 | A | confirmed | 0.320, 42.864 | no test rows planned | no test rows planned | - | not tested | nothing |
| N | 100 | A | confirmed | 0.400 (end of the list), 38.864 | no test rows planned | no test rows planned | - | not tested | nothing |

- N is the design without drift, D the design with drift. "Law" is the exponent of a contact that follows the density under it.
- The numbers of a cell are the same in both readings: the driver's `first2/result_first.json` and my `recount_first.json`. Where the two are not the same, the last column gives both.
- "Works" is the plan's word: no wrong output without noise at the chosen clock, and none in the 1,024 slots with the noise x 1.

## 1. In short

- **All 14 sets are confirmed.** Every count of wrong outputs, every read end, every chosen clock, every "admissible" and every "works" is the same in both readings (`c1_compare.log`). All 2,768 wrong slots are the same slots (`c3_slots_and_frozen.log`).
- The margins, F, axes, thresholds, spreads, lowest right levels and fluid speeds are equal to the last bit.
- 29 of 3,690 entries differ. One is a note without effect. The other 28 are late digits of four quantities that Appendix C does not define. The largest difference is 3.8e-5 of the value (section 5).
- The rows are what the plan asks for: 5,998 rows, no failed row, every seed used once, every noise size, contact and law as planned (section 6). From the stored phasors themselves I tested that each of the 5,872 rows with noise carries the noise of its own seed.
- With thermal noise it works without a contact (N, D), for N at 20 and at 57.2 ohm um, and for N and D at 65 ohm um with the exponent 0.5. It does not work for N at 100, 150, 200 ohm um and at 150 with the exponent 0.26, and for D at 57.2 and 150 ohm um. For two sets with rule A there are no test rows.
- The results at 57.2 ohm um depend on single slots (section 7). N passes, but its lowest right SUM is only 0.024 of a margin away from the threshold. D fails by two ORs, one of them only 0.010 of a margin on the wrong side.

## 2. Record of the data files

Written before the driver's result was opened:

- `recount_first.json`, SHA-256 `382248941ae341342626641ffb3c6305b44d0b06e05d56a5de0db1579ee708a1`,
  written 23 December 2026, 15:24:54 (clock of the PC).
- `recount_first_details.json` (all five read ends, axes, thresholds, spreads, every wrong slot), SHA-256
  `a5fb959994f8544d00263fddaaaabff80d7a0acc3532feba92db81cf25cd6da5`, written at the same time.
- This line was written at 15:26. At this time `first2/result_first.json`, `first2/REPORT.md` and all other files of
  `first2` that hold readings of the driver had not been opened. What I had read of `first2`: `ROWS.md` and the ten
  row files.

Written later:

- The driver's `result_first.json` was opened at 15:28:37. It is from 15:19:06, SHA-256 `b9a30583a33716ddd7970bc7c33ad833717add637aaad1becf6f408531fdd7ee`.
- My two files were not changed after 15:24:54. At the end their hashes are still the ones above (`p1_package_check.log`).
- **My choice of the clock was not blind.** `ROWS.md` names the clock of the test rows of each set. It also names the sets that got step 4b, and these are the sets with a wrong output at x 1. I knew no count before my own.

## 3. How the recount was made

- `reader.py` is my own reader. I wrote it from the text of Appendix C, rules 1 to 9. I had not opened any reading code of the package or of the driver. `m1_recount.py` reads the ten row files with it. It pairs the rows by their fields, not by their names.
- `m2_plain_python.py` is a second reader without numpy and without `reader.py`. 2,000 numbers against `recount_first.json`: no count differs, the others differ by at most 1.1e-14 (`m2_plain_python.log`).
- Appendix C leaves one point a little open. Rule 7 takes the spread of v. For SUM this could be the signed v or its size. Part VI's printed F of the final design is 11.96. The signed v gives 11.964, the size gives 11.973. So I took the signed v (`t1_reader_on_part6.log`).

Tests of the reader on Part VI's own stored rows, made before it read the new rows:

| test | file | result |
|---|---|---|
| Table 5 (five clocks), Table B8, Section 6.4 (axes, thresholds, margins, F): 80 printed numbers | `t1_reader_on_part6.log` | passed, all 80 agree |
| Tables B4 and B5 with their wrong slots and levels, Table B10 (first code, corrected source end): 51 numbers | `t2_reader_wrong_slots.log` | passed, none differs |

## 4. The numbers of the recount

Everything is in `recount_first.json` (layout of `result_schema.md`, part 3) and in `m1_recount.log`.

### Test rows (steps 4 and 4b)

Axes, thresholds and read end are frozen from the tuning rows of the chosen clock. The lowest right level is in units of the margin.

| design | contact | clock | noise | pairs | slots | wrong SUM / CARRY / OR | lowest right level | F SUM / CARRY / OR | largest fluid speed | failed rows |
|---|---|---|---|---|---|---|---|---|---|---|
| N | none | 0.120 | x 1 | 64 | 1,024 | 0 / 0 / 0 | 0.702 / 0.796 / 0.796 | 13.09 / 13.34 / 13.34 | 0.3626 | 0 |
| N | none | 0.120 | x 2 | 64 | 1,024 | 0 / 0 / 0 | 0.478 / 0.583 / 0.476 | 6.75 / 6.71 / 6.71 | 0.3850 | 0 |
| N | none | 0.120 | x 3 | 32 | 512 | 0 / 0 / 0 | 0.321 / 0.438 / 0.316 | 4.67 / 4.60 / 4.60 | 0.3946 | 0 |
| N | none | 0.120 | x 4 | 32 | 512 | 1 / 0 / 0 | 0.225 / 0.234 / 0.026 | 3.33 / 3.41 / 3.41 | 0.4169 | 0 |
| D | none | 0.060 | x 1 | 64 | 1,024 | 0 / 0 / 0 | 0.737 / 0.753 / 0.692 | 12.02 / 12.46 / 12.45 | 0.3815 | 0 |
| D | none | 0.060 | x 2 | 64 | 1,024 | 0 / 0 / 0 | 0.430 / 0.494 / 0.410 | 6.32 / 6.34 / 6.34 | 0.4035 | 0 |
| D | none | 0.060 | x 3 | 32 | 512 | 0 / 0 / 0 | 0.092 / 0.121 / 0.173 | 4.02 / 3.91 / 3.91 | 0.4155 | 0 |
| D | none | 0.060 | x 4 | 32 | 512 | 2 / 3 / 0 | 0.047 / 0.115 / 0.104 | 3.05 / 3.03 / 3.03 | 0.4384 | 0 |
| N | 20 | 0.200 | x 1 | 64 | 1,024 | 0 / 0 / 0 | 0.520 / 0.597 / 0.572 | 7.28 / 7.14 / 7.14 | 0.3733 | 0 |
| N | 20 | 0.200 | x 2 | 64 | 1,024 | 0 / 0 / 0 | 0.166 / 0.214 / 0.069 | 3.68 / 3.67 / 3.67 | 0.3988 | 0 |
| N | 57.2 | 0.320 | x 1 | 64 | 1,024 | 0 / 0 / 0 | 0.024 / 0.138 / 0.098 | 3.89 / 3.91 / 3.91 | 0.3568 | 0 |
| N | 57.2 | 0.320 | x 2 | 64 | 1,024 | 39 / 29 / 24 | 0.009 / 0.011 / 0.014 | 1.88 / 1.89 / 1.89 | 0.3824 | 0 |
| N | 100 | 0.400 | x 1 | 64 | 1,024 | 2 / 3 / 0 | 0.078 / 0.057 / 0.013 | 2.94 / 2.76 / 2.76 | 0.3045 | 0 |
| N | 100 | 0.400 | x 2 | 64 | 1,024 | 126 / 57 / 45 | 0.002 / 0.001 / 0.011 | 1.38 / 1.40 / 1.40 | 0.3242 | 0 |
| N | 100 | 0.400 | x 0.5 | 64 | 1,024 | 0 / 0 / 0 | 0.427 / 0.438 / 0.457 | 5.52 / 5.52 / 5.52 | 0.2884 | 0 |
| N | 100 | 0.400 | x 0.25 | 64 | 1,024 | 0 / 0 / 0 | 0.705 / 0.739 / 0.641 | 11.01 / 11.37 / 11.37 | 0.2811 | 0 |
| N | 150 | 0.400 | x 1 | 64 | 1,024 | 27 / 17 / 15 | 0.001 / 0.010 / 0.027 | 2.14 / 2.05 / 2.05 | 0.2200 | 0 |
| N | 150 | 0.400 | x 2 | 64 | 1,024 | 214 / 99 / 118 | 0.002 / 0.003 / 0.017 | 1.11 / 1.05 / 1.05 | 0.2430 | 0 |
| N | 150 | 0.400 | x 0.5 | 64 | 1,024 | 0 / 0 / 0 | 0.141 / 0.289 / 0.182 | 4.47 / 4.29 / 4.29 | 0.2060 | 0 |
| N | 150 | 0.400 | x 0.25 | 64 | 1,024 | 0 / 0 / 0 | 0.598 / 0.684 / 0.671 | 8.95 / 8.95 / 8.95 | 0.2011 | 0 |
| N | 200 | 0.400 | x 1 | 64 | 1,024 | 37 / 19 / 24 | 0.005 / 0.003 / 0.009 | 2.01 / 1.92 / 1.92 | 0.1710 | 0 |
| N | 200 | 0.400 | x 2 | 64 | 1,024 | 241 / 108 / 134 | 0.000 / 0.001 / 0.008 | 0.97 / 0.98 / 0.98 | 0.1986 | 0 |
| N | 200 | 0.400 | x 0.5 | 64 | 1,024 | 0 / 0 / 0 | 0.091 / 0.175 / 0.273 | 3.98 / 3.97 / 3.97 | 0.1645 | 0 |
| N | 200 | 0.400 | x 0.25 | 64 | 1,024 | 0 / 0 / 0 | 0.603 / 0.538 / 0.629 | 7.76 / 7.82 / 7.82 | 0.1559 | 0 |
| N | 65, law 0.5 | 0.400 | x 1 | 64 | 1,024 | 0 / 0 / 0 | 0.434 / 0.584 / 0.520 | 7.10 / 7.07 / 7.07 | 0.3794 | 0 |
| N | 65, law 0.5 | 0.400 | x 2 | 64 | 1,024 | 0 / 0 / 1 | 0.022 / 0.033 / 0.191 | 3.45 / 3.61 / 3.61 | 0.4041 | 0 |
| N | 150, law 0.26 | 0.400 | x 1 | 64 | 1,024 | 19 / 12 / 10 | 0.009 / 0.011 / 0.027 | 2.28 / 2.28 / 2.28 | 0.2093 | 0 |
| N | 150, law 0.26 | 0.400 | x 2 | 64 | 1,024 | 196 / 81 / 99 | 0.003 / 0.001 / 0.002 | 1.16 / 1.19 / 1.19 | 0.2289 | 0 |
| N | 150, law 0.26 | 0.400 | x 0.5 | 64 | 1,024 | 0 / 0 / 0 | 0.148 / 0.324 / 0.419 | 4.49 / 4.54 / 4.54 | 0.1973 | 0 |
| N | 150, law 0.26 | 0.400 | x 0.25 | 64 | 1,024 | 0 / 0 / 0 | 0.634 / 0.636 / 0.682 | 9.19 / 9.29 / 9.29 | 0.1918 | 0 |
| D | 57.2 | 0.260 | x 1 | 64 | 1,024 | 0 / 0 / 2 | 0.027 / 0.107 / 0.220 | 3.62 / 3.69 / 3.69 | 0.3825 | 0 |
| D | 57.2 | 0.260 | x 2 | 64 | 1,024 | 42 / 22 / 30 | 0.004 / 0.009 / 0.006 | 1.85 / 1.83 / 1.83 | 0.4187 | 0 |
| D | 57.2 | 0.260 | x 0.5 | 64 | 1,024 | 0 / 0 / 0 | 0.512 / 0.498 / 0.545 | 7.44 / 7.47 / 7.47 | 0.3734 | 0 |
| D | 57.2 | 0.260 | x 0.25 | 64 | 1,024 | 0 / 0 / 0 | 0.771 / 0.760 / 0.708 | 14.61 / 14.69 / 14.69 | 0.3675 | 0 |
| D | 150 | 0.320 | x 1 | 64 | 1,024 | 73 / 29 / 40 | 0.004 / 0.006 / 0.003 | 1.64 / 1.70 / 1.70 | 0.2616 | 0 |
| D | 150 | 0.320 | x 2 | 64 | 1,024 | 291 / 141 / 149 | 0.000 / 0.019 / 0.013 | 0.82 / 0.82 / 0.82 | 0.2962 | 0 |
| D | 150 | 0.320 | x 0.5 | 64 | 1,024 | 0 / 0 / 0 | 0.108 / 0.113 / 0.060 | 3.36 / 3.57 / 3.57 | 0.2474 | 0 |
| D | 150 | 0.320 | x 0.25 | 64 | 1,024 | 0 / 0 / 0 | 0.493 / 0.535 / 0.459 | 6.75 / 6.82 / 6.82 | 0.2452 | 0 |
| D | 65, law 0.5 | 0.260 | x 1 | 64 | 1,024 | 0 / 0 / 0 | 0.165 / 0.271 / 0.226 | 3.62 / 3.58 / 3.58 | 0.3419 | 0 |
| D | 65, law 0.5 | 0.260 | x 2 | 64 | 1,024 | 70 / 39 / 38 | 0.001 / 0.014 / 0.006 | 1.70 / 1.68 / 1.68 | 0.3610 | 0 |

### Tuning rows (step 3)

One pair without noise and 8 pairs with thermal noise per clock, 128 counted slots. No clock has a wrong output without noise. The slowest wave is 0.582 for N and 0.508 for D (limit 0.429). No row failed. So the only reason that puts a clock aside is the fluid speed (limit 0.386).

| design | contact | rule | clock | read end | sizes bit 0, bit 1 | angle | wave for unequal bits | margin SUM / CARRY / OR | F SUM / CARRY / OR | wrong of 128 | fluid speed, thermal (noise-free) | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N | none | B | 0.120 chosen | 38.864 | 0.4705, 0.5014 | +33.22 | 0.2794 | 0.1397 / 0.1397 / 0.1397 | 13.92 / 13.88 / 13.88 | 0 / 0 / 0 | 0.3596 (0.3460) | yes |
| N | none | B | 0.140 | 38.864 | 0.5168, 0.5638 | +31.13 | 0.2934 | 0.1467 / 0.1467 / 0.1467 | 16.68 / 14.60 / 14.60 | 0 / 0 / 0 | 0.4009 (0.3879) | no, fluid speed |
| D | none | B | 0.060 chosen | 42.864 | 0.4278, 0.3570 | +60.16 | 0.3981 | 0.1989 / 0.1990 / 0.1988 | 11.89 / 11.42 / 11.41 | 0 / 0 / 0 | 0.3724 (0.3609) | yes |
| N | 20 | B | 0.140 | 42.864 | 0.3826, 0.3585 | +17.94 | 0.1180 | 0.0590 / 0.0590 / 0.0590 | 5.44 / 5.56 / 5.56 | 0 / 0 / 0 | 0.2748 (0.2577) | yes |
| N | 20 | B | 0.200 chosen | 38.864 | 0.5099, 0.5009 | +17.87 | 0.1573 | 0.0786 / 0.0786 / 0.0786 | 7.51 / 7.59 / 7.59 | 0 / 0 / 0 | 0.3664 (0.3517) | yes |
| N | 20 | B | 0.260 | 38.864 | 0.6134, 0.6266 | +16.57 | 0.1792 | 0.0896 / 0.0896 / 0.0896 | 9.23 / 9.50 / 9.50 | 0 / 0 / 0 | 0.4594 (0.4430) | no, fluid speed |
| N | 20 | B | 0.320 | 38.864 | 0.7018, 0.7327 | +14.97 | 0.1893 | 0.0947 / 0.0947 / 0.0947 | 10.46 / 10.26 / 10.26 | 0 / 0 / 0 | 0.5586 (0.5388) | no, fluid speed |
| N | 20 | B | 0.400 | 38.864 | 0.8062, 0.8505 | +13.17 | 0.1951 | 0.0975 / 0.0975 / 0.0975 | 13.43 / 13.06 / 13.06 | 0 / 0 / 0 | 0.7053 (0.6808) | no, fluid speed |
| N | 57.2 | B | 0.140 | 42.864 | 0.2577, 0.2317 | +6.39 | 0.0377 | 0.0189 / 0.0189 / 0.0189 | 1.78 / 1.77 / 1.77 | 7 / 3 / 3 | 0.1643 (0.1455) | yes |
| N | 57.2 | B | 0.200 | 42.864 | 0.3643, 0.3304 | +6.84 | 0.0535 | 0.0267 / 0.0267 / 0.0267 | 2.45 / 2.36 / 2.36 | 1 / 0 / 0 | 0.2268 (0.2074) | yes |
| N | 57.2 | B | 0.260 | 38.864 | 0.4662, 0.4282 | +7.32 | 0.0685 | 0.0342 / 0.0342 / 0.0342 | 3.36 / 3.18 / 3.18 | 0 / 0 / 0 | 0.2894 (0.2683) | yes |
| N | 57.2 | B | 0.320 chosen | 38.864 | 0.5618, 0.5245 | +7.73 | 0.0821 | 0.0411 / 0.0411 / 0.0411 | 3.97 / 4.07 / 4.07 | 0 / 0 / 0 | 0.3544 (0.3290) | yes |
| N | 57.2 | B | 0.400 | 38.864 | 0.6778, 0.6490 | +7.87 | 0.0955 | 0.0478 / 0.0478 / 0.0478 | 5.14 / 5.38 / 5.38 | 0 / 0 / 0 | 0.4334 (0.4119) | no, fluid speed |
| N | 100 | B | 0.140 | 38.864 | 0.2074, 0.1886 | +2.52 | 0.0207 | 0.0104 / 0.0104 / 0.0104 | 0.99 / 1.04 / 1.04 | 28 / 18 / 9 | 0.1153 (0.0945) | yes |
| N | 100 | B | 0.200 | 42.864 | 0.2956, 0.2693 | +2.66 | 0.0294 | 0.0147 / 0.0147 / 0.0147 | 1.46 / 1.33 / 1.33 | 13 / 6 / 12 | 0.1555 (0.1359) | yes |
| N | 100 | B | 0.260 | 42.864 | 0.3831, 0.3500 | +2.85 | 0.0378 | 0.0189 / 0.0189 / 0.0189 | 1.75 / 1.80 / 1.80 | 9 / 1 / 4 | 0.1960 (0.1775) | yes |
| N | 100 | B | 0.320 | 42.864 | 0.4695, 0.4306 | +3.09 | 0.0458 | 0.0229 / 0.0229 / 0.0229 | 2.40 / 2.60 / 2.60 | 2 / 0 / 1 | 0.2383 (0.2193) | yes |
| N | 100 | B | 0.400 chosen | 38.864 | 0.5820, 0.5376 | +3.43 | 0.0556 | 0.0278 / 0.0278 / 0.0278 | 2.66 / 2.90 / 2.90 | 0 / 0 / 0 | 0.3027 (0.2758) | yes |
| N | 150 | B | 0.140 | 42.864 | 0.1838, 0.1693 | +1.06 | 0.0149 | 0.0074 / 0.0074 / 0.0074 | 0.73 / 0.76 / 0.76 | 43 / 17 / 22 | 0.0889 (0.0670) | yes |
| N | 150 | B | 0.200 | 42.864 | 0.2625, 0.2419 | +1.11 | 0.0212 | 0.0106 / 0.0106 / 0.0106 | 1.16 / 1.25 / 1.25 | 26 / 6 / 8 | 0.1160 (0.0963) | yes |
| N | 150 | B | 0.260 | 42.864 | 0.3410, 0.3145 | +1.17 | 0.0274 | 0.0137 / 0.0137 / 0.0137 | 1.53 / 1.39 / 1.39 | 13 / 4 / 9 | 0.1459 (0.1258) | yes |
| N | 150 | B | 0.320 | 38.864 | 0.4193, 0.3871 | +1.26 | 0.0334 | 0.0167 / 0.0167 / 0.0167 | 1.92 / 1.87 / 1.87 | 3 / 2 / 5 | 0.1744 (0.1555) | yes |
| N | 150 | B | 0.400 chosen | 42.864 | 0.5232, 0.4839 | +1.41 | 0.0412 | 0.0206 / 0.0206 / 0.0206 | 2.21 / 2.20 / 2.20 | 2 / 1 / 4 | 0.2149 (0.1959) | yes |
| N | 200 | B | 0.140 | 38.864 | 0.1728, 0.1603 | +0.54 | 0.0125 | 0.0063 / 0.0063 / 0.0063 | 0.73 / 0.72 / 0.72 | 43 / 31 / 22 | 0.0691 (0.0525) | yes |
| N | 200 | B | 0.200 | 38.864 | 0.2468, 0.2291 | +0.56 | 0.0179 | 0.0089 / 0.0089 / 0.0089 | 1.00 / 1.07 / 1.07 | 36 / 15 / 12 | 0.0913 (0.0751) | yes |
| N | 200 | B | 0.260 | 42.864 | 0.3208, 0.2979 | +0.59 | 0.0231 | 0.0116 / 0.0116 / 0.0116 | 1.20 / 1.28 / 1.28 | 22 / 12 / 8 | 0.1154 (0.0980) | yes |
| N | 200 | B | 0.320 | 42.864 | 0.3947, 0.3667 | +0.64 | 0.0284 | 0.0142 / 0.0142 / 0.0142 | 1.65 / 1.64 / 1.64 | 12 / 8 / 3 | 0.1406 (0.1210) | yes |
| N | 200 | B | 0.400 chosen | 42.864 | 0.4932, 0.4585 | +0.70 | 0.0352 | 0.0176 / 0.0176 / 0.0176 | 2.05 / 1.90 / 1.90 | 4 / 4 / 2 | 0.1687 (0.1520) | yes |
| N | 65, law 0.5 | B | 0.140 | 38.864 | 0.2336, 0.2356 | +11.35 | 0.0464 | 0.0232 / 0.0232 / 0.0232 | 1.93 / 2.00 / 2.00 | 3 / 1 / 3 | 0.1403 (0.1220) | yes |
| N | 65, law 0.5 | B | 0.200 | 42.864 | 0.3319, 0.3359 | +11.39 | 0.0664 | 0.0332 / 0.0332 / 0.0332 | 2.87 / 2.93 / 2.93 | 0 / 0 / 0 | 0.1923 (0.1748) | yes |
| N | 65, law 0.5 | B | 0.260 | 38.864 | 0.4279, 0.4352 | +11.42 | 0.0862 | 0.0431 / 0.0431 / 0.0431 | 4.16 / 4.22 / 4.22 | 0 / 0 / 0 | 0.2458 (0.2274) | yes |
| N | 65, law 0.5 | B | 0.320 | 42.864 | 0.5205, 0.5327 | +11.40 | 0.1053 | 0.0527 / 0.0527 / 0.0527 | 5.41 / 5.41 / 5.41 | 0 / 0 / 0 | 0.2969 (0.2798) | yes |
| N | 65, law 0.5 | B | 0.400 chosen | 42.864 | 0.6372, 0.6582 | +11.24 | 0.1286 | 0.0643 / 0.0643 / 0.0643 | 7.39 / 7.27 / 7.27 | 0 / 0 / 0 | 0.3707 (0.3511) | yes |
| N | 150, law 0.26 | B | 0.140 | 38.864 | 0.1813, 0.1727 | +4.12 | 0.0153 | 0.0077 / 0.0077 / 0.0077 | 0.77 / 0.79 / 0.79 | 37 / 25 / 18 | 0.0818 (0.0637) | yes |
| N | 150, law 0.26 | B | 0.200 | 42.864 | 0.2589, 0.2468 | +4.14 | 0.0219 | 0.0110 / 0.0110 / 0.0110 | 1.11 / 1.26 / 1.26 | 25 / 7 / 9 | 0.1082 (0.0914) | yes |
| N | 150, law 0.26 | B | 0.260 | 38.864 | 0.3364, 0.3208 | +4.17 | 0.0285 | 0.0143 / 0.0143 / 0.0143 | 1.59 / 1.47 / 1.47 | 10 / 8 / 4 | 0.1365 (0.1195) | yes |
| N | 150, law 0.26 | B | 0.320 | 38.864 | 0.4137, 0.3949 | +4.21 | 0.0352 | 0.0176 / 0.0176 / 0.0176 | 2.17 / 1.97 / 1.97 | 1 / 3 / 2 | 0.1692 (0.1477) | yes |
| N | 150, law 0.26 | B | 0.400 chosen | 42.864 | 0.5163, 0.4936 | +4.28 | 0.0441 | 0.0220 / 0.0220 / 0.0220 | 2.35 / 2.57 / 2.57 | 1 / 2 / 2 | 0.2023 (0.1860) | yes |
| D | 57.2 | B | 0.060 | 42.864 | 0.1235, 0.1015 | +3.69 | 0.0231 | 0.0116 / 0.0116 / 0.0116 | 0.83 / 0.90 / 0.90 | 40 / 13 / 21 | 0.1720 (0.1456) | yes |
| D | 57.2 | B | 0.100 | 42.864 | 0.2053, 0.1696 | +4.18 | 0.0382 | 0.0191 / 0.0191 / 0.0191 | 1.57 / 1.42 / 1.42 | 12 / 8 / 5 | 0.2196 (0.1911) | yes |
| D | 57.2 | B | 0.140 | 42.864 | 0.2857, 0.2375 | +4.77 | 0.0529 | 0.0265 / 0.0265 / 0.0265 | 1.68 / 2.06 / 2.06 | 9 / 3 / 1 | 0.2561 (0.2348) | yes |
| D | 57.2 | B | 0.200 | 38.864 | 0.4019, 0.3389 | +5.86 | 0.0734 | 0.0367 / 0.0367 / 0.0367 | 2.81 / 3.02 / 3.02 | 0 / 0 / 0 | 0.3207 (0.2996) | yes |
| D | 57.2 | B | 0.260 chosen | 42.864 | 0.5097, 0.4395 | +6.94 | 0.0906 | 0.0453 / 0.0453 / 0.0453 | 3.99 / 4.00 / 4.00 | 0 / 0 / 0 | 0.3792 (0.3628) | yes |
| D | 150 | B | 0.100 | 38.864 | 0.1283, 0.1172 | -0.69 | 0.0112 | 0.0056 / 0.0056 / 0.0056 | 0.50 / 0.57 / 0.57 | 53 / 29 / 29 | 0.1420 (0.1255) | yes |
| D | 150 | B | 0.140 | 42.864 | 0.1797, 0.1641 | -0.66 | 0.0157 | 0.0079 / 0.0079 / 0.0079 | 0.83 / 0.69 / 0.69 | 41 / 19 / 27 | 0.1632 (0.1461) | yes |
| D | 150 | B | 0.200 | 42.864 | 0.2569, 0.2346 | -0.58 | 0.0224 | 0.0112 / 0.0112 / 0.0112 | 1.06 / 1.09 / 1.09 | 26 / 11 / 17 | 0.1963 (0.1772) | yes |
| D | 150 | B | 0.260 | 42.864 | 0.3341, 0.3051 | -0.49 | 0.0290 | 0.0145 / 0.0145 / 0.0145 | 1.36 / 1.42 / 1.42 | 13 / 8 / 6 | 0.2227 (0.2086) | yes |
| D | 150 | B | 0.320 chosen | 38.864 | 0.4113, 0.3758 | -0.37 | 0.0356 | 0.0178 / 0.0178 / 0.0178 | 1.87 / 1.71 / 1.71 | 5 / 4 / 6 | 0.2574 (0.2407) | yes |
| D | 65, law 0.5 | B | 0.060 | 38.864 | 0.1066, 0.1036 | +9.62 | 0.0179 | 0.0089 / 0.0089 / 0.0089 | 0.71 / 0.67 / 0.67 | 44 / 19 / 23 | 0.1540 (0.1326) | yes |
| D | 65, law 0.5 | B | 0.100 | 38.864 | 0.1776, 0.1731 | +9.82 | 0.0304 | 0.0152 / 0.0152 / 0.0152 | 1.26 / 1.22 / 1.22 | 22 / 14 / 10 | 0.1921 (0.1704) | yes |
| D | 65, law 0.5 | B | 0.140 | 42.864 | 0.2482, 0.2424 | +9.99 | 0.0431 | 0.0216 / 0.0216 / 0.0216 | 1.56 / 1.54 / 1.54 | 8 / 8 / 3 | 0.2271 (0.2073) | yes |
| D | 65, law 0.5 | B | 0.200 | 42.864 | 0.3526, 0.3459 | +10.31 | 0.0631 | 0.0316 / 0.0316 / 0.0316 | 2.75 / 2.41 / 2.41 | 0 / 0 / 2 | 0.2838 (0.2614) | yes |
| D | 65, law 0.5 | B | 0.260 chosen | 42.864 | 0.4537, 0.4483 | +10.67 | 0.0840 | 0.0420 / 0.0420 / 0.0420 | 3.50 / 3.39 / 3.39 | 0 / 0 / 0 | 0.3353 (0.3181) | yes |
| N | 57.2 | A | 0.140 | 38.864 | 0.2577, 0.2317 | +6.39 | 0.0377 | 0.0189 / 0.0189 / 0.0189 | 4.17 / 3.94 / 3.94 | 0 / 0 / 0 | 0.1535 (0.1455) | yes |
| N | 57.2 | A | 0.200 | 42.864 | 0.3643, 0.3304 | +6.84 | 0.0535 | 0.0267 / 0.0267 / 0.0267 | 5.87 / 6.56 / 6.56 | 0 / 0 / 0 | 0.2150 (0.2074) | yes |
| N | 57.2 | A | 0.260 | 42.864 | 0.4662, 0.4282 | +7.32 | 0.0685 | 0.0342 / 0.0342 / 0.0342 | 8.41 / 7.58 / 7.58 | 0 / 0 / 0 | 0.2768 (0.2683) | yes |
| N | 57.2 | A | 0.320 chosen | 42.864 | 0.5618, 0.5245 | +7.73 | 0.0821 | 0.0411 / 0.0411 / 0.0411 | 9.76 / 9.99 / 9.99 | 0 / 0 / 0 | 0.3365 (0.3290) | yes |
| N | 57.2 | A | 0.400 | 38.864 | 0.6778, 0.6490 | +7.87 | 0.0955 | 0.0478 / 0.0478 / 0.0478 | 12.75 / 11.85 / 11.85 | 0 / 0 / 0 | 0.4186 (0.4119) | no, fluid speed |
| N | 100 | A | 0.140 | 38.864 | 0.2074, 0.1886 | +2.52 | 0.0207 | 0.0104 / 0.0104 / 0.0104 | 3.66 / 3.52 / 3.52 | 0 / 0 / 0 | 0.0999 (0.0945) | yes |
| N | 100 | A | 0.200 | 38.864 | 0.2956, 0.2693 | +2.66 | 0.0294 | 0.0147 / 0.0147 / 0.0147 | 5.32 / 5.59 / 5.59 | 0 / 0 / 0 | 0.1412 (0.1359) | yes |
| N | 100 | A | 0.260 | 38.864 | 0.3831, 0.3500 | +2.85 | 0.0378 | 0.0189 / 0.0189 / 0.0189 | 6.19 / 6.10 / 6.10 | 0 / 0 / 0 | 0.1828 (0.1775) | yes |
| N | 100 | A | 0.320 | 38.864 | 0.4695, 0.4306 | +3.09 | 0.0458 | 0.0229 / 0.0229 / 0.0229 | 8.06 / 7.64 / 7.64 | 0 / 0 / 0 | 0.2254 (0.2193) | yes |
| N | 100 | A | 0.400 chosen | 38.864 | 0.5820, 0.5376 | +3.43 | 0.0556 | 0.0278 / 0.0278 / 0.0278 | 9.88 / 10.39 / 10.39 | 0 / 0 / 0 | 0.2824 (0.2758) | yes |

No set was without an admissible clock.

## 5. Comparison with the driver (step 3)

### What is equal

- 1,129 entries that must be equal (counts, slots, pairs, read ends, chosen clocks, admissible, works, failed rows): all equal, but for one note (`c1_compare.log`).
- 2,561 other numbers: 28 differ by more than 1e-9 of the value. They are listed below.
- The 2,768 wrong slots: same pair, slot, inputs, output and level (`c3_slots_and_frozen.log`).

### Every difference

| what | driver | recount | which one follows the text |
|---|---|---|---|
| D without a contact, `chosen_note` | "" | "at the end of the list" | The recount, by the letter. PLAN.md says: if the best clock is the last of the list, the result says so. This list has one clock. The driver sets the note only for lists with more than one clock (`rows2_first.py`, line 246). The note says nothing here, and no number depends on it. |
| N without a contact, clock 0.120: size 0, size 1, wave, angle | 0.4704770, 0.5014206, 0.2794151, 33.22183 | 0.4704770, 0.5014207, 0.2794157, 33.22179 | Appendix C does not define these four quantities. See below. |
| N without a contact, clock 0.140: size 0, size 1, wave, angle | 0.5167748, 0.5637709, 0.2934266, 31.12655 | 0.5167748, 0.5637706, 0.2934274, 31.12650 | the same |
| D without a contact, clock 0.060: size 0, size 1, wave, angle | 0.4277872, 0.3570188, 0.3980717, 60.15687 | 0.4277878, 0.3570175, 0.3980870, 60.15847 | the same |
| N at 20 ohm um, five clocks: 12 of these numbers | waves 0.1179601410, 0.1572751821, 0.1792034871, 0.1893084058, 0.1950661226 | waves 0.1179601416, 0.1572751834, 0.1792034895, 0.1893084103, 0.1950661228; all these numbers at most 2.4e-08 of the value and 7.5e-07 degrees apart | the same |
| N at 200 ohm um, clocks 0.140 and 0.200: 4 of these numbers | waves 0.0125258572, 0.0178564151 | waves 0.0125258571, 0.0178564150; all these numbers at most 4.7e-09 of the value and 8.2e-09 degrees apart | the same |

Every one of the 29 differences stands with all its digits in `c1_compare.log`.

The 28 numbers are the two sizes, the angle and the wave for unequal bits without noise. The two codes take them in two ways:

- The driver takes the mean phasor of the counted slots of arm B only, then its size (`rows2_first.py`, line 224). The package does the same in `control/source_rows.py`.
- I take the counted slots of both arms. The sizes are means of the sizes. The wave for unequal bits is the mean size of Z_A - Z_B over the slots with unequal bits.
- The caption of Part VI's Table 5 says only: means over the counted slots without noise. Mine uses all counted slots, so it is nearer to these words. Both ways give the printed digits of Table 5 (`t3_two_ways.log`, 40 numbers).
- The two ways are equal only if the drain wave of a slot does not depend on the slot before. Without a contact it depends on it a little: slots with the same bit differ from their mean by up to 4.2e-4 of the wave for unequal bits (D, `t3_two_ways.log`). So the differences are largest there: 3.8e-5 of the wave, 0.0016 degrees. No margin, F, count or choice uses these numbers.

Two differences between the codes change no number:

- The driver tests the slowest wave only for D (`rows2_first.py`, line 230), as PLAN.md says. I test it for both designs, because rule 9 names no exception. For N it is 0.582, far above the limit.
- The driver would read a row that failed as zero (`rows2_first.py`, lines 206 and 207). My reader has no such step; it only counts such rows. No row failed.

### Why the other numbers are equal to the last bit

- The driver's reader is the package's own `recount/recount.py`. Its program loads that file and calls its functions (`rows2_first.py`, line 38 and lines 221 to 263). So the driver's result is Part VI's own reading of the new rows. It is not a new reading.
- `recount.py` and `reader.py` follow the same rules with the same numpy steps in the same order. All 618 margins, F and lowest right levels are equal to the last bit (`c2_exact.log`). The plain Python reader adds in another order and differs at 1e-14.
- For this reason I did not run `recount.py` as a third reading. It would have repeated the driver's. The plain Python reader takes its place.

### The printed tables of the driver's `REPORT.md`

I compared table 0, the tables of section 3, the four tables of section 6 and the columns "here" of section 7 with my own numbers: 3,342 numbers and words, 11 differ (`c4_report_tables.log`).

- One is the note above.
- Two are the share 12.9 % of N at 57.2 ohm um and 0.140 (rules B and A). Mine is 12.84998 %, the driver's is just above 12.85 %. This comes from the late digits above.
- Eight are expected numbers of wrong outputs below 1e-15 (section 6 there). They are too small by a factor of about 2.5, for example 9e-37 in place of 2e-36. The cause is the subtraction 1 - phi with numbers of 16 digits. With this subtraction I get the printed number in 6 of 6 cases (`c5_tails.log`). The zeros printed for CARRY and OR there have the same cause. No conclusion depends on them.
- The driver's count with the 20 and 10 stored pairs of Part VI alone (section 7 there) is confirmed: no wrong output for N and D at x 1 (320 slots) and x 2 (160 slots).
- The driver's factor of the noise at the drain, its expected counts and its counts of large noise values (section 6 there) are confirmed with my reader (`c4_report_tables.log`, `c7_large_values.log`).

## 6. The rows themselves (step 4)

| check | file | result |
|---|---|---|
| Number of rows | `r1_check_rows.log` | passed: 5,998 rows in 166 groups. Sets, clocks, noise scales and pair numbers are exactly those of the plan. Step 4b exists exactly where I count a wrong output at x 1 |
| Files | `r1_check_rows.log` | passed: the ten hashes are those of `ROWS.md`; each job file is the job stored in its result |
| Bits, levels, bias, clock of every row | `r1_check_rows.log` | passed |
| Rows that failed | `r1_check_rows.log` | none; every phasor and speed is a finite number |
| Seeds | `r1_check_rows.log`, `r5_second_code_seeds.log` | passed: 5,872 rows with noise, 5,872 different seeds. 5,448 are new and follow the plan's formulas. None of them is used in Part VI's package, in either code. 424 rows without a contact repeat rows of the package with their seed and size, as planned |
| Noise size of every row | `r1_check_rows.log` | passed: scale x size of `plan_values.json`, difference 0 |
| Is this noise really in the rows? | `r4_noise_from_seed.log` | passed. I formed the noise of every row again from its seed and size, and predicted the change of its drain phasors. The prediction explains 95 to 100 % of the change (sum of squares) in each of the 5,872 rows, median 99.4 %. The prediction made for another row leaves at least 65 % unexplained. A prediction fitted on one group gives the size of the other groups of its set within 1.1 % |
| Contact and law | `r2_contact_used.log` | passed: the noise-free rows agree with this morning's and today's held states of the first code within 0.05 %, of the second code within 1.05 %, of the third program within 1.59 %. Another contact or law of the table would differ by at least 3.2 % |
| Contact and law of every single row with noise | `r4_noise_from_seed.log` | passed: without its predicted noise every row lies on the noise-free row of its set. The largest offset is 0.11 of the distance to the nearest other contact or law (5,472 rows). The other 400 rows (N without a contact at 0.120) have no held state to compare; their offset is at most 1.0 % |
| Do the test rows use the chosen clock? | `r1_check_rows.log` | passed: every test row stands at the clock that my recount chose |
| Were thresholds, axes and read end frozen? | `c3_slots_and_frozen.log` | passed: `choice.json` was written at 12:58:43, the first test job at 12:58:52. Its 630 axes, thresholds, margins and read ends equal mine from the tuning rows. The counts follow from them |

## 7. What the counts depend on

- **Not on rounding.** The decision nearest to a threshold is 3.0e-5 of a margin away (D, 150 ohm um, x 2, `c4_report_tables.log`). The rounding error of the reading is about 1e-14 (`m2_plain_python.log`).
- **At 57.2 ohm um on single slots** (`c6_few_wrong.log`). N gives 0 / 0 / 0; its lowest right SUM is 0.024 of a margin away from the threshold. D gives 0 / 0 / 2; the two wrong ORs are 0.010 and 0.086 of a margin on the wrong side. From the spread one expects 0.08 / 0.04 / 0.04 wrong outputs for N and 0.2 / 0.08 / 0.08 for D (an inference, normal noise). So "yes" for N and "no" for D is not a clear difference between the two designs. The driver says the same.
- **A little on the read end** (`c3_slots_and_frozen.log`). For the ten sets with a contact and test rows, the smaller F at the two early read ends differs by 0.02 % to 11 %. At the other one the counts at x 1 would be: N 100 3 / 0 / 1, N 150 25 / 10 / 13, N 200 36 / 17 / 17, N 150 with the exponent 0.26 14 / 12 / 12, D 57.2 1 / 0 / 1, D 150 72 / 23 / 32. No "works" would change. For N at 150 ohm um with the exponent 0.26 the choice between the two ends is decided by 0.02 % of F.
- **The chosen clock is not a close choice.** The smallest lead over the next admissible clock is 10.9 % of F (N, 100 ohm um, 2.66 against 2.40). All others lead by 16 % or more (`c4_report_tables.log`).

## 8. What I would change in the plan

I did what the plan says. These are proposals.

1. Say in `result_schema.md` how the two sizes, the angle and the wave for unequal bits are taken: which arms, and mean of the sizes or size of the mean. Today two readings can differ there without an error.
2. Use the note "at the end of the list" only for lists with more than one clock.
3. Give the expected number of wrong outputs next to "works". For three sets F lies between 3.5 and 4 in the test rows (N and D at 57.2, D at 65 with the exponent 0.5). About 0.2 to 0.4 wrong outputs in 1,024 slots are expected there (an inference). So most tests of this length would show none, and some would show one or two by chance. More slots for these three sets would tell more.
4. Say that the driver reads with Part VI's own `recount.py`. Then it is clear that the recount is the only new reading of the rows besides the driver's own second one (`reread.py`, which I did not check).

## 9. Package of Part VI (rule 3)

    package: 601 files in the list, 601 in the package; new 0, missing 0, changed 0; folders __pycache__ in it 0
    folders inside my own folder: 0 []
    folders __pycache__ in first2: 0 []
    recount_first\recount_first.json: the same as recorded
    recount_first\recount_first_details.json: the same as recorded
    first2\result_first.json: the same as recorded
    row files whose hash stands in ROWS.md: 10 of 10
    checked 2026-12-23 15:43:11

So the package is unchanged. All Python ran with -B.

## 10. Files of this folder

- Result: `recount_first.json`, `recount_first_details.json`, `m1_recount.log`.
- Readers: `reader.py`, `m1_recount.py`, `m2_plain_python.py`. Tests of the reader: `t1_*`, `t2_*`, `t3_*`.
- Rows: `r1_*` to `r5_*`. Comparison: `c1_*` to `c7_*`. Package: `p1_*`. This report is written by `w1_report.py`. Looks at layouts: `s0_*` to `s3_*`. Log of the work: `notes.md`.

## 11. Not done

- The package's `recount/recount.py` was not run as a third reading, for the reason given in section 5.
- No row was run again. The time step and the new source end in the driver's program were not reviewed by me. I read `contact_first.py` and the package's `g3_row.py` only to see how a row gets its noise, its contact and its phasors. What I say about the rows comes from the stored files.
- Not checked in the driver's `REPORT.md`: sections 4 and 5 (held states, small signal), 8 (its tests), 9 (the review), 10 (times), and in section 7 the two columns that quote Part VI's text and Table B10.
- Comparison with held states: the first and the second code have none for N without a contact at 0.120, and the third program has no solution for N at 20 ohm um and 0.400. These two states were compared with the other programs only.
- The rows and results of the second code were not opened, only its held states.

## 12. Rule breaks

- Rule 11 (never put "cd" in front of a command): broken once. The first start of `t1_reader_on_part6.py` had `Set-Location` in front of it. All later commands use absolute paths. Nothing was written outside this folder by it.
- No other rule was broken as far as I know. No graphics processor, no network, no git, nothing written outside this folder, no process stopped.
