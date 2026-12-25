# Recount of the second code's rows with noise

Subagent "recount_second" of the contact test, 23 December 2026 (Claude Opus 5.6). Final version, 16:05 JST.
The first version, written at 15:52 JST before the driver's result was opened, is Section 4; it is unchanged.

**In short**

- **All 14 sets are confirmed.** Both readings have the same chosen clock, the same read end, the same number of wrong outputs in every batch and the same answer to "works" (`compare.log`).
- 782 whole numbers and 77 truth values or empty values were compared. All are equal. The 2,892 single wrong decisions of the test rows stand at the same pair, slot and output in both readings (`compare_details.log`).
- Margins, F, lowest right levels, fluid speeds, noise sizes: equal to 4e-15.
- Four numbers per clock differ a little: the two sizes, the angle and the wave for unequal bits. The largest difference is 0.20 % of the wave and 0.026 degrees. The two readings take two different means, and Appendix C defines neither (Section 2 a). No count, margin or F uses these four numbers.
- The rows are those of the plan: 25 tests, 0 failed (Section 6). 13 of the stored rows with noise, one from each set except `N_100_ruleA`, were run again by me on the processor for three slots each. They come out the same, to 5e-11.
- Part VI's package is unchanged (Section 9).
- To know beside the counts (Section 7, partly inferred): "works" is narrow in `N_57.2`, `D_57.2` and `D_65_law0.5`. The smaller F of SUM and CARRY in their test rows is 3.75, 3.55 and 3.45. The measured spread lets one expect 0.2, 0.6 and 0.8 wrong outputs in such a test, and 0 were counted.

## 1 Per set: confirmed, or differs

One number in a cell means that the recount and the driver have the same number. The program that writes the table (`make_tables.py`) stops if they differ. S / C / O is SUM / CARRY / OR. The numbers that differ are in Section 2.

| set | result | chosen clock, read end | F of the tuning rows, S / C / O | wrong of 128, tuning | wrong of 1,024 at the plain noise size | wrong of 1,024 at twice | other noise sizes | works |
|---|---|---|---|---|---|---|---|---|
| `N_0` | confirmed | 0.120, 38.864 | 13.71 / 13.34 / 13.35 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 3 x: 0 / 0 / 0 of 512; 4 x: 0 / 0 / 0 of 512 | yes |
| `D_0` | confirmed; the note differs, see 2 c | 0.060, 42.864 (only clock) | 12.17 / 10.99 / 10.96 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 3 x: 1 / 0 / 0 of 512; 4 x: 2 / 0 / 3 of 512 | yes |
| `N_20` | confirmed | 0.200, 42.864 | 7.54 / 6.90 / 6.89 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | none | yes |
| `N_57.2` | confirmed | 0.320, 42.864 | 4.25 / 4.07 / 4.06 | 0 / 0 / 0 | 0 / 0 / 0 | 38 / 25 / 21 | none | yes |
| `N_100` | confirmed | 0.400, 38.864 (last clock of the list) | 2.85 / 2.80 / 2.79 | 1 / 0 / 1 | 9 / 2 / 3 | 144 / 65 / 69 | 0.5 x: 0 / 0 / 0; 0.25 x: 0 / 0 / 0 | no |
| `N_150` | confirmed | 0.400, 42.864 (last clock of the list) | 2.03 / 2.04 / 2.04 | 3 / 3 / 1 | 31 / 10 / 11 | 224 / 94 / 116 | 0.5 x: 0 / 0 / 0; 0.25 x: 0 / 0 / 0 | no |
| `N_200` | confirmed | 0.400, 42.864 (last clock of the list) | 1.95 / 1.91 / 1.91 | 6 / 4 / 4 | 44 / 16 / 25 | 265 / 143 / 116 | 0.5 x: 0 / 0 / 0; 0.25 x: 0 / 0 / 0 | no |
| `N_65_law0.5` | confirmed | 0.400, 38.864 (last clock of the list) | 7.46 / 6.62 / 6.63 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 1 / 0 | none | yes |
| `N_150_law0.26` | confirmed | 0.400, 42.864 (last clock of the list) | 2.32 / 2.56 / 2.55 | 4 / 0 / 0 | 11 / 9 / 9 | 177 / 89 / 93 | 0.5 x: 0 / 0 / 0; 0.25 x: 0 / 0 / 0 | no |
| `D_57.2` | confirmed | 0.260, 42.864 (last clock of the list) | 3.55 / 3.76 / 3.76 | 0 / 0 / 0 | 0 / 0 / 0 | 59 / 41 / 43 | none | yes |
| `D_150` | confirmed | 0.320, 42.864 (last clock of the list) | 1.81 / 1.74 / 1.73 | 5 / 3 / 4 | 77 / 37 / 45 | 316 / 158 / 151 | 0.5 x: 0 / 0 / 0; 0.25 x: 0 / 0 / 0 | no |
| `D_65_law0.5` | confirmed | 0.260, 38.864 (last clock of the list) | 3.55 / 3.55 / 3.56 | 0 / 0 / 0 | 0 / 0 / 0 | 37 / 28 / 34 | none | yes |
| `N_57.2_ruleA` | confirmed | 0.320, 42.864 | 9.15 / 9.23 / 9.23 | 0 / 0 / 0 | not run | not run | none | no test rows |
| `N_100_ruleA` | confirmed | 0.400, 42.864 (last clock of the list) | 10.27 / 9.76 / 9.74 | 0 / 0 / 0 | not run | not run | none | no test rows |

57 of 63 clocks admissible in both readings (`make_tables.py`). No noise-free pair of any clock has a wrong output. No row failed.

## 2 Every difference between the two readings

**a) Sizes, angle and wave for unequal bits: two definitions.** The recount takes the means over the counted slots of both arms: the size is the mean of |Z| over all counted slots with that bit, the angle is the phase of the mean Z of bit 1 against the mean Z of bit 0, the wave is the mean of |Z_A - Z_B| over the slots with unequal bits. The driver takes arm B alone: the mean Z of bit 0, the mean Z of bit 1, and the size of their difference (`second2/drive2.py`, line 250). The package does the same in `control/run_control.py`, line 98, and `control/source_rows.py`, line 131.

Which one follows Appendix C? Appendix C gives no rule for these four numbers, and `result_schema.md` gives none either. The caption of Table 5 says "means over the counted slots without noise" and names no arm. So neither reading breaks a rule. With the driver's definition my program gives the driver's numbers exactly (difference 0 at all 63 clocks, `compare_details.log`). At the digits that Part VI prints, both definitions give the same Table 5 (`test_against_part6.py`). For a comparison with Part VI I would keep the driver's numbers, because the package takes them in the same way.

Largest differences over all 63 clocks (all 315 single differences are in `differences.csv`):

| number | clocks at which it differs | largest difference | where; recount / driver | largest relative difference | typical (median) relative difference |
|---|---|---|---|---|---|
| size of the wave, bit 0 | 63 of 63 | 0.00037 | `N_20`, clock 0.400; 0.8023174 / 0.8019445 | 0.047 % (`N_20`, 0.400) | 0.0015 % |
| size of the wave, bit 1 | 63 of 63 | 0.00051 | `N_20`, clock 0.400; 0.8475125 / 0.8480217 | 0.06 % (`N_20`, 0.400) | 0.00065 % |
| angle between the bits, degrees | 63 of 63 | 0.026 | `N_20`, clock 0.400; 12.88894 / 12.86304 | 0.26 % (`N_200`, 0.400) | 0.031 % |
| wave for unequal bits | 63 of 63 | 0.00037 | `N_20`, clock 0.320; 0.1861826 / 0.1865568 | 0.2 % (`N_20`, 0.320) | 0.01 % |
| slowest wave against the drift | 63 of 63 | 2.2e-07 | `D_65_law0.5`, clock 0.260; 0.5078224 / 0.5078227 | 4.3e-05 % (`D_0`, 0.060) | 3.8e-05 % |

At the chosen clocks:

| set, clock | size, bit 0: recount / driver | size, bit 1 | angle, degrees | wave for unequal bits | wave, difference |
|---|---|---|---|---|---|
| `N_0`, 0.120 | 0.47003 / 0.47006 | 0.50007 / 0.50006 | 33.098 / 33.097 | 0.27782 / 0.27781 | +0.01 % |
| `D_0`, 0.060 | 0.42365 / 0.42360 | 0.35468 / 0.35462 | 60.076 / 60.084 | 0.39418 / 0.39415 | +0.01 % |
| `N_20`, 0.200 | 0.50956 / 0.50948 | 0.50046 / 0.50049 | 17.791 / 17.798 | 0.15637 / 0.15649 | -0.08 % |
| `N_57.2`, 0.320 | 0.56172 / 0.56166 | 0.52459 / 0.52461 | 7.674 / 7.682 | 0.08155 / 0.08162 | -0.08 % |
| `N_100`, 0.400 | 0.58215 / 0.58218 | 0.53793 / 0.53791 | 3.395 / 3.392 | 0.05526 / 0.05529 | -0.05 % |
| `N_150`, 0.400 | 0.52340 / 0.52339 | 0.48430 / 0.48430 | 1.394 / 1.397 | 0.04097 / 0.04097 | -0.01 % |
| `N_200`, 0.400 | 0.49341 / 0.49341 | 0.45884 / 0.45884 | 0.693 / 0.695 | 0.03504 / 0.03504 | -0.00 % |
| `N_65_law0.5`, 0.400 | 0.63722 / 0.63725 | 0.65843 / 0.65838 | 11.156 / 11.151 | 0.12776 / 0.12762 | +0.11 % |
| `N_150_law0.26`, 0.400 | 0.51656 / 0.51656 | 0.49396 / 0.49396 | 4.253 / 4.256 | 0.04376 / 0.04379 | -0.09 % |
| `D_57.2`, 0.260 | 0.50908 / 0.50904 | 0.43927 / 0.43927 | 7.089 / 7.094 | 0.09105 / 0.09106 | -0.01 % |
| `D_150`, 0.320 | 0.41154 / 0.41154 | 0.37608 / 0.37607 | -0.320 / -0.320 | 0.03552 / 0.03553 | -0.02 % |
| `D_65_law0.5`, 0.260 | 0.45331 / 0.45333 | 0.44800 / 0.44799 | 10.691 / 10.690 | 0.08413 / 0.08413 | +0.01 % |
| `N_57.2_ruleA`, 0.320 | 0.56172 / 0.56166 | 0.52459 / 0.52461 | 7.674 / 7.682 | 0.08155 / 0.08162 | -0.08 % |
| `N_100_ruleA`, 0.400 | 0.58212 / 0.58209 | 0.53795 / 0.53796 | 3.401 / 3.407 | 0.05526 / 0.05527 | -0.02 % |

**b) Slowest wave against the drift: 2.2e-7.** The recount works it out from the rounded constants of Table A2 and `MODEL.md`. The driver uses the package's `phase/code/r3_read.py`. Both give 0.5823 (N) and 0.5078 (D); the limit is 0.429. This is rounding.

**c) The note of `D_0`.** The recount says "at the end of the list", the driver says nothing. The list of this set has one clock only, 0.060. By the words of the plan ("If the best clock is the last of the list") the note belongs there. The driver's rule asks for more than one clock in the list. The driver's way is the more useful one. Nothing depends on it.

**d) The words of `why_not`** at the six clocks that are not admissible, for example "largest fluid speed of the thermal tuning rows 0.4057, limit 0.386" (recount) and "fluid speed 0.4057 above 0.386" (driver). Same reason, same numbers.

**e) `made_by`,** as it should be, and fields that only the driver's file has (axes, spreads, places of the wrong decisions, speed at x = 0, smallest density). I compared those with my file of details: axes equal to 6e-14 degrees, the others to 2e-16 or exactly (`compare_details.log`).

Third reading: the driver reads with the functions `ports`, `proj`, `choose` and `count` of the package's `recount/recount.py` (`drive2.py`, lines 39, 234, 249, 306, 313). My comparison is therefore already one between my reader and `recount.py`. I read both codes. Both follow rules 1 to 9.

## 3 The numbers that are equal in both readings

At the chosen clock, from the noise-free pair, the 8 tuning pairs and the test rows:

| set | margins S / C / O | thermal tuning rows: largest speed | wrong without noise | test rows, plain noise size: F S / C / O | lowest right level S / C / O | largest speed | twice: F S / C / O | lowest right level S / C / O | largest speed |
|---|---|---|---|---|---|---|---|---|---|
| `N_0` | 0.1388 / 0.1386 / 0.1386 | 0.3574 | 0 / 0 / 0 | 13.27 / 13.27 / 13.28 | 0.7349 / 0.7802 / 0.7554 | 0.3661 | 6.50 / 6.80 / 6.81 | 0.4864 / 0.4886 / 0.4097 | 0.3789 |
| `D_0` | 0.1969 / 0.1970 / 0.1968 | 0.3727 | 0 / 0 / 0 | 11.81 / 12.06 / 12.03 | 0.7067 / 0.7712 / 0.7578 | 0.3766 | 5.54 / 6.13 / 6.12 | 0.4225 / 0.4899 / 0.4363 | 0.3976 |
| `N_20` | 0.0781 / 0.0781 / 0.0780 | 0.3690 | 0 / 0 / 0 | 7.66 / 7.27 / 7.26 | 0.5505 / 0.5787 / 0.5287 | 0.3705 | 3.57 / 3.47 / 3.46 | 0.0101 / 0.1239 / 0.0738 | 0.3950 |
| `N_57.2` | 0.0407 / 0.0407 / 0.0406 | 0.3509 | 0 / 0 / 0 | 3.75 / 3.85 / 3.85 | 0.0728 / 0.2851 / 0.0802 | 0.3534 | 1.94 / 1.95 / 1.95 | 0.0002 / 0.0331 / 0.0008 | 0.3762 |
| `N_100` | 0.0276 / 0.0276 / 0.0275 | 0.2964 | 0 / 0 / 0 | 2.65 / 2.75 / 2.74 | 0.0058 / 0.0193 / 0.0243 | 0.2985 | 1.32 / 1.33 / 1.33 | 0.0057 / 0.0007 / 0.0088 | 0.3297 |
| `N_150` | 0.0205 / 0.0204 / 0.0204 | 0.2134 | 0 / 0 / 0 | 2.02 / 2.16 / 2.16 | 0.0085 / 0.0135 / 0.0032 | 0.2196 | 1.04 / 1.08 / 1.08 | 0.0013 / 0.0042 / 0.0094 | 0.2454 |
| `N_200` | 0.0175 / 0.0175 / 0.0175 | 0.1686 | 0 / 0 / 0 | 1.91 / 1.95 / 1.94 | 0.0003 / 0.0118 / 0.0010 | 0.1711 | 0.90 / 0.93 / 0.93 | 0.0019 / 0.0007 / 0.0105 | 0.1923 |
| `N_65_law0.5` | 0.0638 / 0.0632 / 0.0635 | 0.3679 | 0 / 0 / 0 | 7.34 / 7.07 / 7.09 | 0.6071 / 0.6220 / 0.4948 | 0.3744 | 3.49 / 3.33 / 3.34 | 0.0424 / 0.0564 / 0.0925 | 0.3980 |
| `N_150_law0.26` | 0.0219 / 0.0219 / 0.0218 | 0.2033 | 0 / 0 / 0 | 2.35 / 2.29 / 2.29 | 0.0018 / 0.0081 / 0.0293 | 0.2075 | 1.15 / 1.16 / 1.16 | 0.0005 / 0.0016 / 0.0059 | 0.2290 |
| `D_57.2` | 0.0455 / 0.0455 / 0.0454 | 0.3789 | 0 / 0 / 0 | 3.55 / 3.55 / 3.55 | 0.0555 / 0.2152 / 0.1254 | 0.3832 | 1.81 / 1.67 / 1.67 | 0.0070 / 0.0102 / 0.0253 | 0.4028 |
| `D_150` | 0.0178 / 0.0177 / 0.0177 | 0.2578 | 0 / 0 / 0 | 1.62 / 1.62 / 1.62 | 0.0012 / 0.0065 / 0.0021 | 0.2601 | 0.83 / 0.84 / 0.84 | 0.0095 / 0.0190 / 0.0022 | 0.2818 |
| `D_65_law0.5` | 0.0420 / 0.0419 / 0.0420 | 0.3340 | 0 / 0 / 0 | 3.45 / 3.49 / 3.51 | 0.0342 / 0.0425 / 0.1477 | 0.3386 | 1.81 / 1.74 / 1.74 | 0.0031 / 0.0039 / 0.0223 | 0.3575 |
| `N_57.2_ruleA` | 0.0407 / 0.0407 / 0.0406 | 0.3366 | 0 / 0 / 0 | - | - | - | - | - | - |
| `N_100_ruleA` | 0.0276 / 0.0276 / 0.0275 | 0.2803 | 0 / 0 / 0 | - | - | - | - | - | - |

The other noise sizes:

| set | noise | wrong S / C / O | F S / C / O | lowest right level S / C / O | largest speed |
|---|---|---|---|---|---|
| `N_0` | 3 x | 0 / 0 / 0 of 512 | 4.28 / 4.36 / 4.37 | 0.2554 / 0.4504 / 0.4209 | 0.3971 |
| `N_0` | 4 x | 0 / 0 / 0 of 512 | 3.45 / 3.31 / 3.31 | 0.1200 / 0.0832 / 0.0006 | 0.4186 |
| `D_0` | 3 x | 1 / 0 / 0 of 512 | 3.88 / 3.66 / 3.66 | 0.2212 / 0.2660 / 0.1123 | 0.4062 |
| `D_0` | 4 x | 2 / 0 / 3 of 512 | 2.97 / 2.92 / 2.91 | 0.0003 / 0.2480 / 0.0813 | 0.4332 |
| `N_100` | 0.5 x | 0 / 0 / 0 of 1,024 | 5.31 / 5.48 / 5.47 | 0.4125 / 0.4842 / 0.3734 | 0.2880 |
| `N_100` | 0.25 x | 0 / 0 / 0 of 1,024 | 10.85 / 10.97 / 10.95 | 0.7028 / 0.6661 / 0.7196 | 0.2809 |
| `N_150` | 0.5 x | 0 / 0 / 0 of 1,024 | 4.30 / 4.31 / 4.31 | 0.1895 / 0.3574 / 0.2152 | 0.2058 |
| `N_150` | 0.25 x | 0 / 0 / 0 of 1,024 | 8.58 / 8.23 / 8.23 | 0.6551 / 0.6837 / 0.5833 | 0.2004 |
| `N_200` | 0.5 x | 0 / 0 / 0 of 1,024 | 3.91 / 3.87 / 3.86 | 0.1142 / 0.1627 / 0.1540 | 0.1611 |
| `N_200` | 0.25 x | 0 / 0 / 0 of 1,024 | 7.77 / 7.69 / 7.69 | 0.5454 / 0.6396 / 0.5638 | 0.1566 |
| `N_150_law0.26` | 0.5 x | 0 / 0 / 0 of 1,024 | 4.71 / 4.54 / 4.53 | 0.1758 / 0.1740 / 0.2646 | 0.1972 |
| `N_150_law0.26` | 0.25 x | 0 / 0 / 0 of 1,024 | 9.03 / 9.67 / 9.65 | 0.6004 / 0.6832 / 0.7200 | 0.1909 |
| `D_150` | 0.5 x | 0 / 0 / 0 of 1,024 | 3.33 / 3.21 / 3.21 | 0.1147 / 0.0932 / 0.0884 | 0.2504 |
| `D_150` | 0.25 x | 0 / 0 / 0 of 1,024 | 6.59 / 6.54 / 6.53 | 0.5502 / 0.4550 / 0.4644 | 0.2484 |

The six clocks that are not admissible, all because of the fluid speed (limit 0.386):

| set | clock | largest speed of the thermal tuning rows | wrong of 128, S / C / O |
|---|---|---|---|
| `N_0` | 0.140 | 0.4057 | 0 / 0 / 0 |
| `N_20` | 0.260 | 0.4614 | 0 / 0 / 0 |
| `N_20` | 0.320 | 0.5550 | 0 / 0 / 0 |
| `N_20` | 0.400 | 0.6936 | 0 / 0 / 0 |
| `N_57.2` | 0.400 | 0.4299 | 0 / 0 / 0 |
| `N_57.2_ruleA` | 0.400 | 0.4176 | 0 / 0 / 0 |

All 63 clocks with all their numbers: `recount_second_tables.md`.

## 4 My own reading, stored before the driver's result was opened

- `recount_second.json`, complete for the first time on 2026-12-23 at 15:51:52 JST.
  SHA-256 `7fc496188f6c9a7e6ba6fd759460da458d638f7d230c2e86d8e99e8a1e8f2ebc`
- `recount_second_details.json` (axes, thresholds, spreads, F at all five read ends, place of every wrong decision), 15:51:53 JST.
  SHA-256 `81096bf353a666a33b91a9444fc16d7002afcca9ba25edc25e207d8b71f34374`
- This paragraph was written at 15:52 JST. At this time I had not opened `result_second.json`, the driver's `REPORT.md`, `rows/choice.json`,
  any log or any reading function of `second2`, nor `recount/recount.py` of the package. I had read `ROWS.md`, as the brief says; it names the
  driver's chosen clocks and read ends and for which sets step 4b was run.

Added later: `result_second.json` was opened for the first time at 15:52:32 JST (SHA-256 `7019c407c9f8e46525dbce2e28244751561d33f747aebc618d6b3f28b926ceea`, written 15:41:56). At the end of this work `recount_second.json`, `recount_second_details.json`, `reader.py` and `recount.py` still have the hashes from before that moment. `control/source_rows.py` of the package, which has a reading part of its own, was opened before step 3 but after `reader.py` was finished.

## 5 How the reader was made and tested

`reader.py` is written from the text of Appendix C, rules 1 to 9, and Sections 6.1 and 6.2 of Part VI. No line is taken from another reader. `recount.py` finds the rows of a set by their design, contact, law and noise rule, not by the name of the set.

- `test_reader.py`: 15 tests on made-up phasors with known answers, 0 failed. One of them is a second version of the rules, written slot by slot; on 60 random readings with 1,071 wrong decisions the counts were equal and the other numbers equal to 1.8e-15 (`test_reader.log`).
- `test_against_part6.py`: the reader on the second code's rows that the package stores. 193 numbers printed in Part VI (Sections 6.4 and 6.5, Tables 5, B4, B8, B10) were compared, 0 differ. The wrong slots of Table B5 come out at the same places (`test_against_part6.log`).

## 6 The rows themselves

`check_rows.py` builds the list of expected rows from `common/plan_values.json` and, without a contact, from the rows that the package stores. It does not use the driver's functions. 25 tests, 0 failed (`check_rows.log`):

| no. | test | result | detail |
|---|---|---|---|
| 1 | hashes of the row files | passed | 11 files, SHA-256 as in ROWS.md |
| 2 | rows as asked for | passed | 5742 rows; every stored row carries the values of the job file, 0 differ; all batches 240 cells, 1751 steps per half period, step short enough |
| 3 | order in time | passed | last tuning file finished 2026-12-23 12:52:15, choice.json written 2026-12-23 12:52:35, first test file finished 2026-12-23 13:24:40, last one 2026-12-23 14:57:46, first file of step 4b 2026-12-23 15:13:55 |
| 4 | no row twice | passed | 5742 rows, 5742 different names |
| 5 | rows of the plan | passed | 5742 rows expected (tuning 1134, test 3328, step 4b 1280), 5742 stored; missing 0, not in the plan 0; the test rows stand at the clock that my own reading chooses, step 4b at exactly the 5 sets with a wrong output at the plain noise size |
| 6 | seed of every row | passed | 5616 noisy rows against the formulas of the plan or the package's stored seeds, 0 differ |
| 7 | noise size of every row | passed | 5742 rows against scale x A_n of plan_values.json, 0 differ |
| 8 | drift of every row | passed | J = 0 or 0.059611, 0 differ |
| 9 | rows per set, clock and noise scale | passed | less 0.25 x: 128 rows in each of 5 groups; less 0.5 x: 128 rows in each of 5 groups; test 1 x: 128 rows in each of 12 groups; test 2 x: 128 rows in each of 12 groups; test 3 x: 64 rows in each of 2 groups; test 4 x: 64 rows in each of 2 groups; tune 0 x: 2 rows in each of 63 groups; tune 1 x: 16 rows in each of 63 groups |
| 10 | every seed once | passed | 5616 noisy rows, 5616 different seeds; the 126 rows without noise have none |
| 11 | tuning and test seeds apart | passed | 1008 tuning seeds, 4608 seeds of test rows and step 4b, common: 0 |
| 12 | new seeds are new | passed | 4800 seeds of rows with a contact against every whole number of 100,000 or more in the 345 .json files of the package (5727 numbers): 0 common; against the 144 seeds of step 2: 0 common |
| 13 | failed rows | passed | 0 rows marked as failed; all numbers finite: True; smallest density of any row 0.2606 (N_20, clock 0.400, noise 1 x) |
| 14 | largest fluid speed of a row | passed | equals the largest of its 17 slots in all rows (largest difference 0.0e+00); the short piece after slot 16 raises it in 0 rows |
| 15 | bits of the noise-free rows | passed | 126 rows: the wave of every counted slot lies at the mean wave of its own bit; largest distance 0.023 of the distance between the two bit states (read ends 38.864 and 42.864) |
| 16 | arms of the noisy rows | passed | 0 of 5616 noisy rows lie nearer to the noise-free wave of the other arm; mean of (distance to the other arm - to the own arm) over the distance between the arms 1.000 (expected 1), smallest 0.14 |
| 17 | contact of the noise-free rows | passed | 124 rows compared with the held states of the same code (2 without a held state at the clock): the held state with the nearest waves among 20 contacts and laws is the row's own in 124; largest distance to it 0.0039 of the wave (('N', 20, 0, 'B', 0.4, 'B')); the second nearest is at least 25.8 times as far |
| 18 | contact of the noisy rows | passed | 5616 noisy rows: largest mean deviation of a bit state from the noise-free pair of the same set and clock is 3.38 times its chance (about 3.05 expected as the largest of so many) |
| 19 | noise of the single rows | passed | size of the noise in the wave, row by row, over that of its group: 0.60 to 1.46 |
| 20 | noise in the wave against the noise size | passed | wave noise per unit of source noise at the chosen clock, over all noise scales of a set: largest over smallest at most 1.074 (('N', 65, 0.5, 'B')) |
| 21 | noise rule A against rule B | passed | wave noise per unit of source noise on the tuning rows, rule A over rule B: 57.2 ohm um 1.027, 100 ohm um 0.958 |
| 22 | noise-free pairs of rule A and rule B | passed | the same contact and clock run twice: largest difference of a phasor 0.0e+00 |
| 23 | no noise used twice | passed | 5616 noisy rows, every two compared (15766920 pairs): largest overlap of their noise in the wave 0.548 (1 = the same noise); arm A against arm B of one pair: mean 0.130, largest 0.402 in 2808 pairs |
| 24 | rows without a contact | passed | 816 noisy rows against the package's rows with the same seed (source_rows, density kept): overlap of the noise in the wave 0.9972 to 1.0000; same noise size, bits, levels and drift; largest fluid speed +0.13 to +0.81 %; largest difference of a phasor 0.0098 |
| 25 | test rows read with the frozen axes | passed | 38 batches of test rows: the driver's wrong outputs, F and lowest right levels come out with the axes, thresholds and read end of the tuning rows in 38, with those of another read end in 0 of 152 tries |

The points of the brief, one by one:

- **Number of rows per set, clock and noise size:** tests 5 and 9. All 5,742 rows of the plan are there, and no others.
- **Every seed once:** tests 6, 10, 11, 12.
- **Noise size of every row:** test 7 from the stored values, tests 19 to 21 from the waves.
- **Contact and law of every row:** tests 2 and 5 from the stored values, tests 17 and 18 from the waves. In addition, slot 2 of arm A without noise must be the held state of bit 0, which was run in other jobs with the reference engine of the same code (the rows used the faster engine; entry `engine` of the files). It is, to 5.9e-11, in all 62 rows that have a held state; the held state of the nearest other contact or law is at least 3.5e-3 away (`check_held.log`). The 13 rows run again (below) were made with the contact and the law of their set, and come out the same.
- **Rows that failed:** test 13. None.
- **Frozen thresholds, axes and read end, and the chosen clock:** tests 3, 5 and 25. `choice.json` was written 12:52:35, after the last tuning row and before the first test row, and has the hash that `ROWS.md` gives. Its clocks and read ends are the ones that my reading gives. Its axes equal mine to 6e-14 degrees, its thresholds and margins exactly (`compare_details.log`). The driver's counts, F and lowest levels of all 38 batches come out with the values of the tuning rows, and with no other read end.

**Rows run again (not asked for).** `rerun.py` drew 13 noisy rows with a fixed random number: one test row or row of step 4b from each of the 12 sets that have them, and one tuning row of `N_57.2_ruleA`. It ran their first three slots on the processor, with the reference engine of the morning (`second/contact_second.py`, read only) and with the seed, noise size, contact, law, clock, drift and arm of the row. The graphics card had used the faster engine `contact_fast.py`. The phasor is my own fit: mean, first and second harmonic by least squares over the carrier period that ends at the read end. The noise moves these phasors by up to 0.0043 to 0.1123, row by row, so another seed, size or contact would show at once. Largest difference of a phasor 4.8e-11, of the largest speed of a slot 2.5e-12; limit 1e-6 (`rerun.log`):

| set | clock | row | noise | pair, arm | seed | largest difference of a phasor | of a speed |
|---|---|---|---|---|---|---|---|
| `N_0` | 0.120 | test | 4 x | 311, B | 6203111 | 4.2e-11 | 4.5e-13 |
| `D_0` | 0.060 | test | 3 x | 213, B | 3102131 | 3.9e-11 | 6.3e-13 |
| `N_20` | 0.200 | test | 1 x | 18, B | 10022181 | 2.4e-11 | 4.9e-13 |
| `N_57.2` | 0.320 | test | 1 x | 27, A | 10052270 | 4.1e-11 | 6.0e-14 |
| `N_100` | 0.400 | less | 0.25 x | 52, B | 22062521 | 4.1e-11 | 4.3e-13 |
| `N_150` | 0.400 | less | 0.25 x | 61, A | 22072610 | 3.9e-11 | 1.9e-13 |
| `N_200` | 0.400 | less | 0.5 x | 22, B | 16082221 | 3.4e-11 | 4.4e-14 |
| `N_65_law0.5` | 0.400 | test | 2 x | 7, A | 50094070 | 4.8e-11 | 2.2e-14 |
| `N_150_law0.26` | 0.400 | less | 0.25 x | 15, A | 102072150 | 3.8e-11 | 1.8e-13 |
| `D_57.2` | 0.260 | test | 2 x | 24, A | 10154240 | 3.6e-11 | 2.5e-12 |
| `D_150` | 0.320 | less | 0.25 x | 24, A | 22172240 | 3.1e-11 | 1.9e-13 |
| `D_65_law0.5` | 0.260 | test | 2 x | 13, B | 50194131 | 3.0e-11 | 4.8e-13 |
| `N_57.2_ruleA` | 0.140 | tune | 1 x | 7, B | 9152071 | 1.6e-11 | 5.2e-14 |

## 7 Beside the counts

None of this was asked for. It changes no verdict above.

**a) How sure is "works"?** By the plan a set "works" when no output is wrong without noise and none in the test rows with the plain noise size, here 1,024 slots. The spread of a batch lets one estimate how many wrong outputs to expect: slot by slot, from the noise-free level, the threshold and the spread, for noise with a normal distribution (inferred, `expected.py`). The noise in the 36,864 test slots is normal as far as one can count: beyond 3 spreads 112 SUM and 109 CARRY values against 99.5 expected, beyond 3.5 spreads 15 and 18 against 17.2 (`normal.log`). The estimate agrees with the counts: for the 37 counts with an expectation above 3, the difference between counted and expected is 0.81 times the square root of the expected number (root mean square; about 1 is what chance alone gives; `expected.log`). The table has the batches with the plain and with half the noise where at least 0.05 wrong outputs are expected; the other batches are in `expected.log`.

| set | noise | counted S / C / O | expected S / C / O | expected, sum | chance that no output at all is wrong |
|---|---|---|---|---|---|
| `N_57.2` | 1 x | 0 / 0 / 0 | 0.13 / 0.04 / 0.04 | 0.22 | about 80 % |
| `N_100` | 1 x | 9 / 2 / 3 | 6.20 / 2.25 / 2.26 | 10.71 | under 1 % |
| `N_150` | 1 x | 31 / 10 / 11 | 33.16 / 11.76 / 11.77 | 56.69 | under 1 % |
| `N_200` | 1 x | 44 / 16 / 25 | 43.39 / 19.75 / 19.76 | 82.90 | under 1 % |
| `N_200` | 0.5 x | 0 / 0 / 0 | 0.07 / 0.04 / 0.04 | 0.15 | about 86 % |
| `N_150_law0.26` | 1 x | 11 / 9 / 9 | 14.57 / 8.29 / 8.35 | 31.21 | under 1 % |
| `D_57.2` | 1 x | 0 / 0 / 0 | 0.29 / 0.14 / 0.14 | 0.57 | about 56 % |
| `D_150` | 1 x | 77 / 37 / 45 | 80.06 / 40.18 / 40.15 | 160.39 | under 1 % |
| `D_150` | 0.5 x | 0 / 0 / 0 | 0.67 / 0.49 / 0.49 | 1.66 | about 19 % |
| `D_65_law0.5` | 1 x | 0 / 0 / 0 | 0.43 / 0.18 / 0.17 | 0.78 | about 46 % |

So the sets fall into three groups at the plain noise size (smaller F of SUM and CARRY in the test rows, `beside.log`):

- `N_0`, `D_0`, `N_20`, `N_65_law0.5`: F 7.07 to 13.27, no wrong output, and none expected.
- `N_57.2`, `D_57.2`, `D_65_law0.5`: F 3.45 to 3.75, no wrong output counted, 0.2, 0.6 and 0.8 expected. The same test with new seeds would show at least one wrong output with a chance of about 20, 44 and 54 % (inferred). One more sign of how narrow it is: read at the read end 38.864 instead of 42.864, the same test rows of `N_57.2` have 1 wrong SUM (`beside.log`). At the read end of rule 8 there is none.
- `N_100`, `N_150`, `N_200`, `N_150_law0.26`, `D_150`: F 1.62 to 2.65, 14 to 159 wrong outputs.

The count of `D_150` at half the noise is uncertain in the same way: 0 counted, 1.7 expected.

**b) The end of the list.** In all five sets that do not work, the chosen clock is the last one of the list (0.400 for N, 0.320 for D). The largest fluid speed there is 0.169 to 0.296, below the limit 0.386. So the list ended the choice there, not the speed limit. The counts are those of the last clock of the list. Whether a stronger clock would do better was not run.

**c) Fluid speed of the test rows.** The limit 0.386 is a rule for the tuning rows. Test rows with more noise pass it: `N_0` at 3 and 4 times, `D_0`, `N_20`, `N_65_law0.5` and `D_57.2` at 2 times the noise and `D_0` also at 3 and 4 times (0.395 to 0.433, `beside.log`). The velocity ceiling 0.429 is passed only by `D_0` at 4 times the noise, in 2 of 64 rows, largest speed 0.4332. That batch, with 2 / 0 / 3 wrong outputs, lies in part where Part VI calls the model not credible.

**d) Speed at x = 0 itself.** The rule takes the speed in the grid cells. Taken at x = 0 itself, the largest speed is higher without drift, by at most 0.001 at the chosen clocks and by at most 0.018 anywhere (`N_20`, clock 0.400, not admissible anyway). With drift it is 0.002 to 0.077 lower. No clock would change from admissible to not admissible or back (`beside.log`).

## 8 What I would change in the plan, and why

I followed the plan. These points are for the next time and for the text of the paper.

1. **Define the two sizes, the angle and the wave for unequal bits** in `result_schema.md`: which arm, and mean of what. Two correct readings differ here by up to 0.20 % in the wave. A paper that prints these numbers should say "arm B".
2. **Print the expected number of wrong outputs, or F, next to "works".** Or run more test rows for the three narrow sets. 1,024 slots with 0 wrong show only that the rate is below about 0.3 % per output (95 % confidence, 3 / 1,024).
3. **The note "at the end of the list"** should be given only where the list has more than one clock. For the five sets that do not work, the text should say that the list ended there and not the speed limit.
4. **`ROWS.md` should not name the chosen clocks and read ends** if a recount has to start with it. I saw them before my own reading. My program does not use them, and it chose the same ones.

## 9 Part VI's package

`check_package.py` compared the package with `common/package_before.sha256` at the end of the work (16:05:06, after the last program of mine that reads from it):
601 files in the list, 601 files in the package, 0 missing, 0 new, 0 changed in size or hash, no folder `__pycache__` (`check_package.log`). **The package is unchanged.**

## 10 Files in this folder

| file | what it is | SHA-256 |
|---|---|---|
| `recount_second.json` | my reading, layout of `result_schema.md` part 3 | `7fc496188f6c9a7e6ba6fd759460da458d638f7d230c2e86d8e99e8a1e8f2ebc` |
| `recount_second_details.json` | my reading: axes, thresholds, spreads, all read ends, places of wrong decisions | `81096bf353a666a33b91a9444fc16d7002afcca9ba25edc25e207d8b71f34374` |
| `recount_second_tables.md` | my reading as tables, all 63 clocks | `4606898bfcbe54c71cd34c07e23ea092ccd25f3b6eced954ca19735834515d55` |
| `reader.py` | the reader, from the text of Appendix C | `08067683bc14d4d4a8568ed61ae9a8d5518284cf7efcd285b8f797a1539871d4` |
| `recount.py` | reads the row files and writes the three files above | `bc01c39994b1e65529764c11d408583a9a6e1f819f84757d36b27569fe49986e` |
| `test_reader.py` | 15 tests of the reader on made-up phasors | `9617b5f60937b965be950f3f3336620d91cdf3b5214164948294340134212fa4` |
| `test_against_part6.py` | the reader on Part VI's stored rows against 193 printed numbers | `6c7ad8e051dc858f7eb1fda31dc76f17f40c2a89bcb5262e76de5989a582fda8` |
| `compare.py` | step 3: every number against `result_second.json` | `31e512c5c66bc4e196e91f66b9b2abef13a025345ff7b8bdb9c8507ba0942d6f` |
| `compare_details.py` | step 3: axes, thresholds, spreads, places, `choice.json` | `fa650b5db6eaa4a01e487d1365c205668479a80faad3753cccd524b0823946ff` |
| `differences.csv` | all 315 numbers that differ by more than 1e-12 | `2c9f2ec704f5919c6587da27651bea01d6f3a37f53d10c5eca65a4df0a2c60b6` |
| `check_rows.py` | step 4: 25 tests of the rows | `a6c6ad45629091d1e4fab0389c2610ae73ad7c7e93d6cbb5d45cef414f4cb318` |
| `check_rows.json` | their results | `93223b95020f6a62de45657b5edb8378a3520b0d3cbe408302bafe1ce508ecc6` |
| `check_held.py` | slot 2 of arm A against the held states | `19e541d6bb79fdc68b27ffc7fcf93f7e74a09590efe6610ba5c3893984838d96` |
| `rerun.py` | 13 rows run again on the processor | `5e156f2bc87de4e6c1dde2a3bccf5bf5ac99187bcde2c5e30cb5d75b521bfe00` |
| `rerun.json` | their results | `e73ac5e1dc083f8ce822eb88ddaa9425181ae0e9b36d5820d0391d8f55b3a43c` |
| `beside.py` | read ends, speeds | `76d447bffd7081268f2782271572770d3d6b7be84c55c084083c61d18ef1003a` |
| `expected.py` | counted against expected wrong outputs | `504dcdaf1dfcaa3fe6ac4a3e9eb45797c7d7b8d9efcb1bb91a0b2d4afcaaec29` |
| `expected.json` | their numbers, all batches | `da6a46876434785e1c0328d3941e9722a5577aa508756556c7d9abeed6b9da64` |
| `normal.py` | is the noise normal far out | `04b610709551d1cf681fcf51b6b28e1c86e5cac86b1c650fe64348ee0b1486b9` |
| `check_package.py` | the package against its list of hashes | `f9ee781f6ca72d8816e5ffa1db9491acf6802750af9662b326b63f07c917e86e` |
| `make_tables.py` | the tables of this report | `c5b813a6491915df2b6837fdb6d0bd2a396dc0ea05043121a7e89e9bc9032745` |
| `make_report.py` | puts this report together from `report_text.md` | `edd3d891f902cd20e7cd39bada350b8b8060e79d8e80f479d6a2b2d27e6170e7` |
| `notes.md` | running notes | `changes with every entry` |

Logs with the same names: `compare.log`, `compare_details.log`, `check_rows.log`, `check_held.log`, `rerun.log`, `beside.log`, `expected.log`, `normal.log`, `check_package.log`, `test_reader.log`, `test_against_part6.log`.

`look.py` and `test_*.py` were written before step 3, `compare*.py` in step 3, the others in step 4 or after it. A throwaway script that showed the layout of the held states (`peek_held.py`) was deleted. Re-running `recount.py` gives the same `recount_second.json`; the file of details holds a time stamp and gets another hash.

One test program had two faults of mine, both corrected before the result above. `check_rows.py` stopped at its first run because I had used a rounded time unit for the length of a slot; the rows have the length of Part VI's own rows. Test 17 at first compared with a mixture of held states, because the file of the morning also holds other forms of the source end at 0 and 57.2 ohm um; it now uses the main form only. It passed before and after.

## Not done

- Only 13 of the 5,742 rows were run again, for 3 of their 17 slots, and with an engine of the same code. The other rows were checked through their stored values and their waves (tests 2 to 24).
- No separate run of the package's `recount/recount.py`. The driver's numbers come from its functions (Section 2).
- The largest fluid speed and the smallest density of a row cannot be worked out from the phasors. I took them as stored. For the 13 rows run again the largest speed of each of the three slots came out the same.
- The words and tables of the driver's `REPORT.md` were not read and not checked. I compared `result_second.json` and `rows/choice.json`.
- The held states without noise (`second2/held2_second.json`, `second/held_second.json`) were not checked themselves. They were used for test 17 and `check_held.py`. `second2/small2_second.json` (small clock with more drift) was not opened.
- The noise sizes were compared with `plan_values.json`. How those were worked out was not checked.
- The factor of point 8 of the plan's addition (how much of the thermal noise rule B brings to the drain with the clock on) was not looked at.

## Rule breaks

- `OMP_NUM_THREADS` was not set to 2 before some short programs of a few seconds: `compare.py`, `compare_details.py`, the second runs of `test_reader.py` and `test_against_part6.py`, the runs of `peek_held.py` and one run of `check_held.py`. The one long job had it set.
- One file outside the named folders was read: the output of my own search in the package, which the program that runs me had stored in its own folder because it was long.
- Nothing else that I know of. No network, no graphics processor, no git command. Nothing was written outside this folder. Python always ran with `-B`; there is no `__pycache__` in the package or here (`check_package.log`).
