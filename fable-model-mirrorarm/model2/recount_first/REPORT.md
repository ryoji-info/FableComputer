# Recount of the first code's rows with noise, round 2 (stage A, stage B part B1), and check of the growth rates of stage B

Written by the recount subagent (Claude Opus 5.6), 24 December 2026. First form 09:54:50 JST; last change of this form 12:08:56 JST.
Everything here is a check of stored results of a cell model. Nothing was built or measured. Nothing is published.
"Driver" means the two subagents that ran the rows in `..\first`. "Wrong" is given for SUM / CARRY / OR. Rates are natural logarithms of the growth per ps. "Noise-free" rows are rows without thermal noise.

## 1. The verdict, per set

| set | what was compared | my numbers | driver's numbers | verdict |
|---|---|---|---|---|
| M220-M-85 | wrong of 1,024 at scale 1; at scale 2; rows lost; F SUM/CARRY at scale 1; clock; works | 0/0/0; 0/0/0; 0; 7.56/7.75; 0.140; yes | the same | **confirmed** |
| MC2-M-85, clock 0.130 (nominal) | the same | 0/0/0; 0/0/0; 0; 13.05/12.66; yes | the same | **confirmed** |
| MC2-M-85, clock 0.150 (own choice) | the same | 0/0/0; 0/0/0; 0; 14.19/14.46 | the same | **confirmed** |
| M220-G-85 | the same | 0/0/0; 0/0/0; 0; 14.92/14.40; 0.140; yes | the same | **confirmed** |
| MC2-G-85 | the same | 0/0/0; 0/0/0; 0; 21.69/20.88; 0.190; yes | the same | **confirmed** |
| A85-G-85 | the same | 0/0/0; 0/0/0; 0; 36.27/34.79; 0.185; yes | the same | **confirmed** |
| A40-G-40 (and A85-G-40: the same rows) | the same | 0/0/0; 0/0/0; 0; 24.84/25.66; 0.255; yes | the same | **confirmed** |
| MC2-G-40 | the same | 0/0/0; 0/0/0; 0; 16.56/16.61; 0.270; yes | the same | **confirmed** |
| P6N-M | wrong of 1,024 at scale 1; rows lost; F; works | 0/0/0; 0; 10.60/10.80; yes | the same | **confirmed** |
| P6N-G | the same | 0/0/0 of 1,008 read slots; **1 row lost** (16 slots); 13.42/13.51; **no** | the same | **confirmed** |
| P6D-M | the same | 0/0/0; 0; 11.11/10.93; yes at 0.060. Clock chosen by the rule: **none** (speed without noise 0.3616, limit 0.36) | the same counts and F. Clock chosen: **0.060** | **confirmed; differs in one label** (section 4) |
| P6D-G | the same | 0/0/0; 0; 10.24/9.68; yes | the same | **confirmed** |
| B2, growth rates (180 rows) | slope of ln of the size over the carrier periods 20 to 39 | 180 rates | equal within 5e-15 | **confirmed** |
| B2, onsets | see section 9 | from the nine pumps of the table 0.1431, 0.2820, 0.2547, 0.2691 (density kept) | refined with more pumps 0.1425, 0.2823, 0.2542, 0.2694 | **confirmed** within 0.0006; the difference is the spacing of the pumps |
| B3, growth rates (18; 12 on twice the cells; 6 with the load) | the same slope, or two powers per period | 36 rates | equal within 0.0001 | **confirmed** |
| B3, gains of one slot (20; 20 with input 0.002; 14 on twice the cells; 16 with the load) | singular values of the answers | 70 pairs | equal within 1e-14 | **confirmed** |

No count of the driver is wrong. No number of its result files differs from mine by more than rounding, except where a definition differs (section 4).

## 2. What else the session should know

1. **P6N-G does not work by the plan's rule**, because one of 128 rows at scale 1 was lost. No output that was read is wrong. The driver says the same.
2. **The waves are 0.4 to 1.5 % too large on the usual grid of 3.6 nm**, most for the final arm at 0.85 ps (1.5 %). The driver found this. For the five sets with law G I confirm it with a program of my own that shares no code with it (section 6c).
3. **Lane C's expected waves are 0.9 to 2.8 % too large.** The first code and my own program agree within 0.13 % on a very fine grid; lane C's fast program lies above both. The driver had left this open.
4. **The noise of the read is the thermal noise at rest when the clock is off.** While the clock runs it is up to 14 % smaller. With the drift of Part VI's published cell it is up to 1.5 times the noise at rest (section 7).
5. The closest call among the counts is M220-M-85 at noise scale 2: no wrong output, but the lowest right level of OR is 0.030 of the margin. For the final arm at scale 2 the lowest one is 0.804 (0.85 ps) and 0.735 (0.40 ps).
6. No wrong output in 1,024 slots means a rate below 0.3 % (95 % range), not zero. The chance of an F from 1,024 slots is 2.2 %, of an F of a tuning batch (128 slots) 6 %.

## 3. My recount and how it was made (steps 1 and 2)

- Reader: `reader2.py` (SHA-256 `c77445733b84af6658203631b97494c6e59aa69fcd6032e6bd22c14a527219ef`), written from the text of Part VI's Appendix C and the plan's sections 1.5 and 1.6. It shares nothing with the driver's reader, which uses the functions of `recount.py` of Part VI's package.
- `recount_first.json`: 252,355 bytes, written 09:54:27 JST, SHA-256 `05b9aeb674ce7c0db54e38e76015912a060d8a639aa614b316856ee2c78291d4`. The hash was put into this report at 09:54:50 JST. `result_first.json` was opened for the first time after 09:55:41 JST.
- `stageB_recount.json` (B2 and B3): written 10:01:21 JST, SHA-256 `ce72f6c43aa92b4a2935b702d69c9430b3de6905ed3385e33b2cd4d8cf253b82`. The hash was put here at 10:01:57 JST. B2 and B3 of `stageB_first.json` were opened for the first time at 10:02:08 JST.
- Before my count I knew of the driver's results only what `ROWS.md` and `ROWS_B.md` say: the clocks of its test rows and the numbers of rows lost. That also tells which clocks the driver chose.
- All clocks with sizes, angle, wave, margins, F, speeds, densities and reasons: `recount2.log`.

| test of my reader | result | passed |
|---|---|---|
| Part VI's stored rows of the first code against its printed numbers: Table 5 (five control clocks and the final design), B8 (4 noise levels), B4 (3 and 4 times the noise), axes of Section 6.4, the four wrong slots of B5 (`test_reader2.log`) | 0 differences after rounding | yes |
| A second reader of mine in plain Python, without numpy, on all 64 clocks and test batches (`reader_plain.log`) | counts, slots and read ends equal, F within 5e-10 | yes |

## 4. Comparison with the driver (step 3)

Files: `result_first.json` (SHA-256 `515bfb40f096a0553447462a6c8c6ae812bfd483c9d1eb27069a2bd7c850d5d8`), `stageB_first.json` (`55b2a6905a7ac7c72d4aeeec83b3b383616f905425061873ab817a60cf7f5ef5`). Logs: `compare2.log`, `compare2b.log`, `tables2.log`.

- 1,000 counts and words that must be equal: 14 differ, none of them a count. Nine are a label only ("published clock" where I write "nominal"), four are kappa for the quarter cell, which has no side contact (null and 0.0), one is the chosen clock of P6D-M.
- **P6D-M, chosen clock.** The driver writes 0.060. Its own file marks this clock as not admissible (0.3616 without noise, limit 0.36). By the plan's 1.6 no clock is chosen then; mine says so. The plan gives this set only this one published clock, so the rows and the counts are the same. The driver's report says it in words.
- 1,505 other numbers (F, margins, thresholds, axes, spreads, lowest right levels, speeds, densities): equal within 5e-11.
- **Sizes, angle and wave for unequal bits** differ by at most 8.1e-6, 0.0033 degrees and 6.3e-5. The driver takes the mean phasors of arm B alone (I get its numbers to 5e-13 that way). I take the mean over both arms, as the caption of Part VI's Table 5 says. No verdict depends on it.
- **The printed tables.** 1,465 numbers of the tables in the driver's `REPORT.md` and `REPORT_B.md` were read by a program and compared with mine after rounding: 1 differs. It is the wave of P6D-M, printed 0.3986, mine 0.3987 (0.39865), from the definition above.

## 5. The rows themselves (step 4)

`check_rows2.log`: 34 row files, 70,105 values looked at (law, friction time, kappa, smoothing length, width, lengths, stack, contact, levels, clock electrodes and voltages, bits, numbers of rows, phasors after a loss, output = odd part of the two ends). **None differs from the plan.**

- Rows per set: one noise-free pair and 8 pairs per tuning clock; 64 pairs at scale 1, and at scale 2 for the sets of stage A, at the clock that the rule chooses and at the nominal clock; the extra batches (noise of round 1, kappa 1, twice the cells, half the time step) 64 pairs each.
- Seeds: 4,608 rows with noise, 4,320 different seeds. The 288 seeds that appear twice belong to P6N-G with a smaller time step, on purpose (the same noise). No seed of a tuning row appears in a test row.
- The random numbers are independent as far as the rows show it (`noise2.log`): the largest correlation of two rows is 0.48 to 0.59 per batch, where chance gives about 0.53; arms A and B rms 0.16 to 0.20 (chance 0.18); neighbouring slots 0.003 to 0.044.
- **Test rows used the axes, thresholds and read end of the tuning rows of their clock.** The driver's stored axes and thresholds of each batch are those I get from the noise-free pair of that clock, and the read end is the one with the largest smaller F of the 8 tuning pairs. Exceptions, as the plan wants them: kappa 1, twice the cells and half the time step have their own noise-free pair, and the last two their own tuning rows.
- Rows lost: P6N-G test row B 14 at t = 161.0168 (slot 0, so all 16 counted slots of the pair); twice the cells B 36 at t = 1098.97 (slot 16); twice the cells and half the step B 36 at 1098.93 and A 39 at 233.515. Lost slots are counted apart, by the plan's 1.6.

## 6. Proof of the law, the friction time, kappa and the noise settings (step 4)

**a) With the driver's module.** I set up the noise-free rows from the plan's values, not from the row files, and ran them with the driver's module on the processor.

- With the plan's values, all 17 slots, five read ends, all clocks (`rerun_nf_all.log`): 66 noise-free rows of the 11 sets, largest difference of a phasor 7e-13, of the largest speed and the lowest density 5e-13. That is the rounding of the stored numbers.
- The noise-free pairs of the extra batches too (kappa 1, twice the cells, half the time step; nine pairs, four slots run, slots 1 and 2 compared; `rerun_nf_extra2.log`): largest difference of a phasor 4e-12 of its size. A first form of this test (`rerun_nf_extra.log`) showed 1 to 3 %. That was my mistake: in a run of three slots the bit change at the end of the last slot is missing, and I had compared the read end 54.864 of that slot.
- With one wrong value at a time (nominal clock, slots 1 and 2; `rerun_nf_wrong_part1.log`, `rerun_nf_wrong_part2.log`), largest change of a phasor in per cent of its size:

| set | plan's values | other law | other friction time | kappa 0 | kappa 1 | no contact | contact 50 nm | clock in the other form | sharp edge of K | round 1's rule for the leaving fluid |
|---|---|---|---|---|---|---|---|---|---|---|
| M220-M-85 | 1e-10 | 29.5 | 29.7 | 4.7 | 5.3 | 48.7 | 5.7 | 2.2 | 0.37 | 3.1 |
| MC2-M-85 | 1e-10 | 20.5 | 28.0 | 4.2 | 4.7 | 59.1 | 11.4 | 3.9 | 0.43 | 2.0 |
| M220-G-85 | 1e-10 | 24.7 | 34.5 | 5.7 | 6.2 | 24.9 | 10.8 | 3.0 | 0.33 | 3.4 |
| MC2-G-85 | 1e-10 | 25.5 | 28.5 | 4.9 | 5.4 | 28.9 | 11.7 | 4.2 | 0.30 | 1.3 |
| A85-G-85 | 1e-10 | 27.0 | 35.5 | 3.3 | 3.9 | 40.4 | 5.3 | 7.7 | 0.80 | 1.3 |
| A40-G-40 | 1e-10 | 15.7 | 37.5 | 2.2 | 2.5 | 34.2 | 3.4 | 7.5 | 0.41 | 0.47 |
| MC2-G-40 | 1e-10 | 13.4 | 31.6 | 2.8 | 3.2 | 22.3 | 6.7 | 4.4 | 0.25 | 0.59 |
| P6N-M | 1e-10 | 11.8 | 37.8 | - | - | - | - | 3.2 | 0.28 | - |
| P6N-G | 1e-10 | 11.3 | 39.9 | - | - | - | - | 4.3 | 0.32 | - |
| P6D-M | 1e-10 | 14.6 | 50.5 | - | - | - | - | 4.0 | 0.32 | - |
| P6D-G | 1e-10 | 17.1 | 50.4 | - | - | - | - | 4.7 | 0.33 | - |

For the quarter cells also: the drift taken in or out 24 to 40 %, 20 ohm um in the path 44 to 58 %.

So the stored noise-free rows have the law, the friction time, the kappa, the contact, the form of the clock and the 10-nm edge that their labels say. The rows with noise carry the same settings in their files; for them the proof is the noise in section 7, and that their mean lies on the noise-free row (moved by 0.0007 to 0.0024 at scale 1).

**b) With a program of my own** (`own2.py`: staggered grid, central differences, Runge-Kutta; nothing imported from the driver). It proves the equations too, and not only the settings. Largest difference from the stored phasors, usual grid, nominal clock, slots 1 and 2 (`own2_nf2_wrong.log`), in per cent:

| set | plan's values | other law | other friction time | kappa 0 | kappa 1 |
|---|---|---|---|---|---|
| A85-G-85 | 0.81 | 28.3 | 35.0 | 4.2 | 3.4 |
| A40-G-40 | 0.57 | 16.1 | 38.4 | 2.7 | 2.0 |
| M220-G-85 | 0.43 | 25.5 | 34.3 | 5.9 | 6.1 |
| MC2-G-85 | 0.25 | 26.1 | 28.3 | 5.2 | 5.2 |
| MC2-G-40 | 0.18 | 13.5 | 31.9 | 2.9 | 3.0 |
| M220-M-85 | 0.92 | 29.7 | 29.5 | 4.8 | 5.4 |
| MC2-M-85 | 0.26 | 20.8 | 27.8 | 4.4 | 4.5 |

**c) Which wave is right on a fine grid.** Wave for unequal bits, third slot, read end 42.864, nominal clock (`own2_nf2_grid.log`; first code: section 6 of its report):

| set | first code, usual cells / twice / very fine | my own program, usual / twice / very fine | lane C |
|---|---|---|---|
| A85-G-85 | 0.6176 / 0.6109 / 0.6087 | 0.6225 / 0.6116 / 0.6080 | 0.6252 |
| A40-G-40 | 0.4225 / 0.4182 / 0.4168 | 0.4249 / 0.4184 / 0.4162 | 0.4266 |
| M220-G-85 | 0.2523 / 0.2506 / 0.2500 | 0.2539 / 0.2510 / 0.2500 | 0.2539 |
| MC2-G-85 | 0.3230 / 0.3218 / 0.3214 | 0.3238 / 0.3220 / 0.3214 | 0.3246 |
| MC2-G-40 | 0.2555 / 0.2547 / 0.2544 | 0.2560 / 0.2548 / 0.2544 | 0.2566 |

"Very fine" is inferred from the two grids (the error falls with the square of the cell), not run. My finest run of A85-G-85 has 642 cells and gives 0.6090; the first code gives 0.6095 there. The two programs agree within 0.13 %. Lane C's numbers are 0.9 to 2.8 % larger than both. I did not open lane C's program; its excess is about as large as the grid error of my own program on 3.6-nm cells (0.6 to 2.4 %), so a coarse grid may be the cause (inferred). Lane C's largest speeds and lowest densities agree with the first code within 0.003 and 0.007 (`compare_lane_c.log`, 25 clocks).

My own program had two faults, both found by tests and repaired. (1) Under law M its plain central differences grew a ripple of two cells; it now has a small damping of such ripples (`own2_diag.log`, `own2_diag2.log`). On much finer cells it still does not converge under law M, so I use it for law M on the usual grid only. (2) It calculated the random stress and did not add it; the formula at rest showed it (`local_noise.log`, repaired `local_noise_2.log`). No number of this report comes from the faulty versions.

**d) Smoothing and width of the noise.** For a sheet at rest the density at one place has the variance theta/(m_s K) / (2 sqrt(pi) sigma). With sigma = 15 nm and 0.686 um the driver's module gives 0.928 to 0.970 of the root of it with the clock off, my program 0.940 to 0.982; with the clock on 0.909 to 0.973 and 0.925 to 0.998 (32 rows each, arm A40, `local_noise_2.log`). So the module has the smoothing and the width that the labels say. The stored rows were run on the graphics card; for them see section 7.

**e) Rows with noise from my own program**, own random numbers, the final arm at its nominal clocks, scale 1, 16 pairs of 17 slots each (`own2_noise_A40.log`, `own2_noise_A85.log`), beside the 64 stored pairs:

| | A85-G-85, 0.185: mine | stored | A40-G-40, 0.255: mine | stored |
|---|---|---|---|---|
| wrong SUM / CARRY / OR | 0 / 0 / 0 of 256 | 0 / 0 / 0 of 1,024 | 0 / 0 / 0 of 256 | 0 / 0 / 0 of 1,024 |
| F SUM / CARRY / OR (chance: mine 4.4 %, stored 2.2 %) | 36.04 / 37.44 / 37.53 | 36.27 / 34.79 / 34.88 | 24.13 / 24.47 / 24.50 | 24.84 / 25.66 / 25.69 |
| noise of the read, clock on (mean of three read ends and both bits), over the noise at rest | 0.932 | 0.956 | 0.940 | 0.938 |
| the same after the clock (two read ends) | 1.011 | 0.991 | 1.030 | 1.000 |
| lowest density of a row, median | 0.4312 | 0.4345 | 0.4440 | 0.4476 |
| largest speed of a row, median | 0.3811 | 0.3766 | 0.3916 | 0.3864 |

The two agree within chance, except the medians of density and speed, which differ by 0.003 to 0.005. The lowest density depends strongly on the smoothing: without it the stored rows of the two law M sets fall to 0.29 and 0.35 instead of 0.45 and 0.47. So the stored rows of the final arm have the 15-nm smoothing. (These ratios contain the small shift of the mean; those of section 7 do not. That makes up to 0.01.)

## 7. The noise of the read (step 5)

My own linear calculation of the thermal noise of a sheet at rest (`noise_rest.py`, frequency domain, own grid, nothing imported from the driver). Test: quarter cell without smoothing 0.00824 per quadrature for 1 um (plan 0.008232); with the 15-nm smoothing 0.008005, 0.972 of it (plan 0.95 to 0.99). For the arms it agrees with lane C's values within 0.5 %.

Spread of the rows (deviation from the noise-free row, slot by slot, per quadrature) over the noise at rest, test rows at scale 1, at the read end used; "after" = read ends 50.864 and 54.864, where the clock is off (`noise2.log`):

| set | at rest, 0.686 um, bit 0 / 1 | measured / at rest, bit 0 / 1 | after the clock, bit 0 | after, bit 1 | scale 2 over scale 1 (2 expected, chance 0.044), bit 0 / 1 |
|---|---|---|---|---|---|
| M220-M-85, 0.140 | 0.00652 / 0.00651 | 0.900 / 0.960 | 0.985, 0.997 | 1.021, 0.985 | 1.969 / 1.857 |
| MC2-M-85, 0.130 | 0.00597 / 0.00620 | 0.986 / 0.978 | 0.978, 0.999 | 0.965, 0.976 | 1.993 / 1.995 |
| MC2-M-85, 0.150 | 0.00597 / 0.00620 | 0.968 / 0.960 | 0.978, 1.050 | 0.994, 0.964 | 2.005 / 2.057 |
| M220-G-85, 0.140 | 0.00652 / 0.00651 | 0.923 / 0.940 | 0.982, 1.004 | 1.006, 1.003 | 1.938 / 2.048 |
| MC2-G-85, 0.190 | 0.00597 / 0.00620 | 0.922 / 0.958 | 0.951, 1.030 | 1.004, 0.989 | 2.011 / 1.967 |
| A85-G-85, 0.185 | 0.00648 / 0.00596 | 0.904 / 1.001 | 0.988, 0.980 | 0.972, 1.016 | 1.994 / 1.936 |
| A40-G-40, 0.255 | 0.00634 / 0.00603 | 0.880 / 0.942 | 0.976, 0.994 | 1.018, 1.010 | 2.073 / 2.036 |
| MC2-G-40, 0.270 | 0.00585 / 0.00606 | 0.948 / 0.954 | 0.997, 1.011 | 0.995, 0.977 | 1.961 / 2.009 |
| P6N-M, 0.120 | 0.00919 / 0.00914 | 0.949 / 1.010 | 1.007, 1.048 | 1.037, 1.012 | - |
| P6N-G, 0.120 | 0.00919 / 0.00914 | 0.863 / 0.999 | 1.023, 1.038 | 1.052, 1.006 | - |
| P6D-M, 0.060 (drift) | 0.00919 / 0.00914 (without a drift) | 1.499 / 1.221 | 1.666, 1.826 | 1.239, 1.208 | - |
| P6D-G, 0.060 (drift) | 0.00919 / 0.00914 (without a drift) | 1.244 / 1.110 | 1.322, 1.303 | 1.130, 1.157 | - |

The chance of one ratio is 0.016.

- **Without a drift the noise is the thermal noise at rest** at the two read ends where the clock is off: ratios 0.95 to 1.05. This also proves the width of the stored rows. While the clock runs it is up to 14 % smaller, more for bit 0 than for bit 1. My own program has the same with its own random numbers (section 6e: 6 to 7 % smaller on average), so this belongs to the model and not to the driver's code.
- **It scales with the noise scale as it should**: 16 ratios between 1.857 and 2.073. The lowest one (M220-M-85, bit 1) is 3 times its chance below 2; one such value among 16 has a probability of about 2 %.
- **With the drift (P6D) the noise is larger than at rest**, by 1.11 to 1.50 at the read end used. I explain it by the drift, which amplifies the thermal waves too; this is inferred and not calculated. My value at rest has no drift in it.
- The noise of round 1 (not smoothed) in the two bridge sets: 0.92 to 1.00 of my value without the smoothing.
- The clock makes the noise unequal in the two quadratures: |<DD>|/<|D|^2> is up to 0.31 without and 0.40 with the drift, where the sheet at rest has 0.14 at most. The rules use the spread along the port axes, so F contains this.

## 8. The lost row of P6N-G

By the rule a set works only if no row is lost at scale 1. One of 128 test rows is lost, so P6N-G does not work. All 1,008 slots that were read are right. With half the time step the same noise loses no row; on twice the cells one, and on twice the cells with half the step two rows are lost. I confirm these counts from the row files.

The driver explains the loss: the fluid leaves through the source end faster than small waves can run back into it, and the end loses its hold on the density. I calculated that speed myself for law G (`critical_speed.log`): 0.370 for bit 0 and 0.376 for bit 1, as the driver writes (0.368 to 0.372 and 0.375 to 0.377). The three times of loss in its table are those of the row files. That the outflow of these rows passes this speed just before the loss is the driver's own result; the row files hold no speed at the source end, so I could not check it.

## 9. Stage B, parts B2 and B3 (step 6)

Logs: `growth2.log`, `compare_b.log`, `compare_b2.log`.

- **B2.** The slope of ln of the size over the periods 20 to 39 is the driver's `rate_from_phasors_periods_20_to_39` in all 180 rows within 5e-15. The driver's main number `rate_per_ps` comes from the matrix of one pump period. In 158 of the 180 rows my slope equals it within 0.0004, in 4 more within 0.00041. In the other 18 rows the slope is off by 0.0025 to 0.047, because the wave is not in step with the pump or two waves are present. There two powers per period, fitted to the stored phasors, give the matrix number within 4e-8 in 17 rows. In the last row (law M, 0.85 ps, 150 ohm um, p 0.36) three powers are needed: slope -4.595, two powers -4.627, three powers -4.6005, matrix -4.6005.
- **Onsets.** The refined onsets of the driver rest on matrix rates at pumps for which no phasors are stored. My interpolation of those stored rates gives the same onsets. From the phasors of the nine pumps of the table alone:

| law, friction, R | density kept: mine (nine pumps); driver (refined) | both conditions: mine; driver |
|---|---|---|
| M, 0.85 ps, 0 | 0.1431; 0.1425 | 0.1453; 0.1453 |
| M, 0.85 ps, 20 | 0.2820; 0.2823 | 0.2820; 0.2821 |
| G, 0.85 ps, 0 | 0.2691; 0.2694 | 0.2728; 0.2728 |
| M, 0.40 ps, 0 | 0.2547; 0.2542 | 0.2579; 0.2576 |
| G, 0.40 ps, 0 | none up to 0.36; 0.3905 with stronger pumps | none up to 0.36; 0.3997 |
| 57.2 and 150 ohm um, both laws; 20 ohm um, law G | none; none | none; none |

- **Known case** (Part V, 0.1463): from the stored phasors, periods 49 to 77, I get 0.1465 (both conditions, 159 cells), 0.1462 (pressure kept), 0.1424 (density kept), as the driver does.
- **B3.** All rates and gains of run B, cell W, the law G cell and the loaded cell are confirmed, also on twice the cells and with the input 0.002. For the input 0.002 only the answers are stored, not the phasors; the gains follow from the answers. The rate of the loaded cell without a pump (-0.899) comes from the periods 2 to 14; later the wave is at the level of rounding.
- **Against the plan's expected values for law M** the first code is lower: run B -0.136 and -0.098 (expected -0.11 to -0.13 and -0.07 to -0.08), gains 4.39 and 4.90 (4.66 and 5.30); cell W -0.060, -0.020, +0.018, +0.054 (-0.049, +0.003, +0.048, +0.088), gains 8.03 and 10.60 (8.18 and 11.24). These differences are in the runs and not in the reading. The driver reports this comparison as failed and explains it with the form of the pressure force; I did not check that explanation.
- **The driver's second program** differs from its table by more than 0.05 per ps in 12 of 37 rows that can be compared, 11 of them at p 0.24 or more (largest 2.02: law M, 57.2 ohm um, p 0.28). The driver says so. Two of them lie close to an onset: law M, 20 ohm um, p 0.28, just below the onset 0.282, where the second program has +0.23 (density kept) and +0.19 (both) and the table -0.014. So this onset is less sure than the others. The driver gives its range: 0.275 to 0.284 in its own program, 0.255 to 0.274 in the second one.
- In `compare_b.log` the block "loaded cell" pairs the wrong rows (my mistake); its last two differences (4.79 and 2.66) mean nothing. `compare_b2.log` does it right.

## 10. What I would change in the plan, and why

I followed the plan. Readings I took: a clock that is not admissible is not chosen, also if it is the only one; "works" is false when a row at scale 1 is lost, also if no read output is wrong.

1. The plan should say what "chosen clock" means when no clock is admissible (P6D-M).
2. It should say how sizes and wave are averaged (one arm or both). The two ways differ by less than 0.0001 here.
3. One lost row in 128 decides "works" for P6N-G. It means a rate of losses between 0.02 % and 4.3 % (95 % range), so the rate is hardly known. More rows would be needed for a statement about losses.
4. Waves that are printed with three digits should come from twice the cells, or the grid should stand beside them (section 6c). The driver proposes the same.
5. For the refined onsets the phasors should be stored too, not only the matrix rates.
6. The plan compares the noise with the noise at rest. With the clock on, it is up to 14 % smaller, and with the drift larger. Either the comparison is made at a read end after the clock, or the calculation should have the clock in it.

## 11. Files of this folder

| file | what | written, SHA-256 |
|---|---|---|
| `recount_first.json` | recount of stage A and B1 | 09:54:27, `05b9aeb674ce7c0db54e38e76015912a060d8a639aa614b316856ee2c78291d4` |
| `stageB_recount.json` | rates, onsets, gains of B2 and B3 | 10:01:21, `ce72f6c43aa92b4a2935b702d69c9430b3de6905ed3385e33b2cd4d8cf253b82` |
| `noise_rest.json` | noise at rest | 10:08:51, `3600442b3166b674745587d6e01c5447d82e68b55cd20d968e90cff5f6f01cb5` |
| `noise2.json` | spread of the rows with noise | 10:11:16, `e74feea0aa71f8699393fa2e5d409d3c9efac484413f977bb3abc9356cb29cd6` |
| `own2_noise_A40-G-40_s15.json` | rows with noise, my own program | 11:50:08, `d95ea515639bee2e46cc986c62fc9e16c31fd914dec056b7594c95f97733be05` |
| `own2_noise_A85-G-85_s15.json` | rows with noise, my own program | 11:50:25, `8984bd05ff746d28856265eb835442c1dfa452defce577e7c394018d42e78e51` |

Programs with their logs: `reader2.py`, `test_reader2`, `recount2`, `reader_plain`, `look_layout`, `compare2`, `compare2b`, `tables2`, `check_rows2`, `rerun_nf`, `rerun_nf_rest`, `rerun_nf_extra`, `rerun_nf_extra2`, `noise_rest`, `noise2`, `growth2`, `growth_fn.py`, `compare_b`, `compare_b2`, `compare_lane_c`, `critical_speed`, `own2` (with `own2_version1.py`, `own2_version2.py`), `own2_nf`, `own2_nf2`, `own2_diag`, `own2_diag2`, `own2_noise`, `local_noise`, `end_checks`; `notes.md`. Not to be used: `own2_nf_1.log`, `own2_nf_2.log`, `own2_nf_law.log`, `own2_nf_tau.log` (first version of my program) and `own2_noise_version2_faulty.log/.json`.

## 12. End checks of rule 3

`end_checks.py`, 12:08:21 JST (`end_checks.log`):

- Part VI's package: 601 files in the list, 601 on disk, none changed, missing or new. Part V's package: 665 and 665, none changed, missing or new.
- Round 1's folder: 1,900 files, the newest from 03:39:11 JST (`RESULT_ROUND1.md`). None is later than 03:50 JST.
- No `__pycache__` in both packages, round 1's folder, `..\first` and this folder.
- `result_first.json` and `stageB_first.json` still have the hashes of section 4, my own data files those of section 11. No process of mine is running.

## Not done

- The rows with noise were not run again: the driver's rows come from the graphics card, which this task does not allow. What proves their settings is the noise in section 7 and the noise-free rows in section 6.
- The noise-free pairs of the extra batches were run again for four slots only, not for all 17.
- The noise with the drift (P6D) was not calculated on its own; that the drift makes it larger is inferred.
- Not checked: the driver's step-by-step runs of the lost rows, its explanation of the difference from the plan's law M values, and the growth rates with a program of my own. Step 6 asks for the reading only, and that is done.
- My own program does not converge under law M on fine cells. For the two law M sets the fine-grid waves rest on the driver's own grid check alone.

## Rule breaks

- **Rule 5** (at most two heavy processor jobs of mine at the same time). For about half a minute, from 10:10:09 to 10:10:38 JST, three ran: the two reruns of the noise-free rows and `noise2.py`. I then stopped one of my reruns and finished it later (`rerun_nf_rest.py`). Beside the same two reruns `noise_rest.py` ran from 10:07:41 to 10:08:51 (one thread), and a test of my own program for about 20 seconds at 10:19 (one thread).
- No other rule was broken as far as I know: no network, no git, no graphics processor; nothing was written outside this folder; only my own processes were stopped.
