# Notes of lane A (first code), Part VII model work, round 1

Started 2026-12-23 16:22 JST. Own folder only. Times are JST.

- 16:27 read PLAN.md, plan_values.json, result_schema.md, first2 (REPORT, ROWS, contact_first.py, held.py, rows2_first.py), first/REPORT.md, the package's
  g_engine.py, g_lib.py, g3_row.py, ha_engine.py.
- 16:40 read the reference's report on noise (contact\ref\REPORT.md, section 4), noise_fdt.py, noise_equi.py, third_swing.py, clock_noise2.py, recount.py.

## Decisions made before any run of this lane (16:42)

(The heading first said 16:55. That was a wrong time: the file was written at 16:42 to 16:43, test 1 started at 16:45. Corrected at 17:00.)

**Noise.** Energy of the linear cell: E = sum over cells of [ m K dh^2/2 + m q^2/(2 h) + m tau_ee P^2/(2 nu0 h) ] dx. Temperature in model units
theta = k T/(n0 LU W m* SU^2). Losses: friction (m/h) q^2/tau, viscosity (m/(nu0 h)) P^2, series contact Z_s q0^2, shunt G_c phi^2. From that, with random numbers
xi of size 1 that are drawn anew every T_h:
- force on q at a node: sqrt(2 theta h/(m tau dx T_h)) xi (node at the source end: half a cell, so dx/2);
- rate of the stress P at a node: sqrt(2 theta nu0 h/(m tau_ee^2 dx T_h)) xi; none at the end nodes, where the read stands (below);
- voltage in series with the source contact: sqrt(2 theta Z_s/T_h) xi, as a density v/(m K) added to h_ref(0,t);
- current of the shunt at a node: sqrt(2 theta G_c(x)/(dx T_h)) xi.
All times the noise scale n. The contact strength g_c does not change with n (the plan: n multiplies the noise amplitudes).
T_h = 8 time steps = 0.0404 units: white up to about 12 per time unit, 50 times the carrier frequency. The loss at the carrier is 0.03 % in power.
h and m are those of the node at the start of each interval of 8 steps.
- No random stress at the end nodes. Reason: a random stress right at a wall changes the density of that one grid node by an amount that grows on finer grids; it is
  not a wave (contact\ref\REPORT.md, section 4.4). Without it the density at the wall is the one that belongs to the wave, which is the reference's reading "wave".

**Random numbers.** Counter-based generator Philox 4x32-10 (public algorithm; own program). Key = seed of the row, counter = (number of the interval of 8 steps, node).
One seed per row. The numbers do not depend on the batch, the chunk or the device. 32 bits -> normal by a table of the inverse normal distribution.

**Seeds** = 700,000,000 + 10,000,000 set + 1,000,000 kind + 10,000 clock + 1,000 scale + 500 arm + pair
- set: QB0 0, QB150 1, QV150 2, M50 3, M220 4, MC1 5, MC2 6, tests at rest and test 6: 9
- kind: 0 tuning, 1 test rows, 2 step 4b; clock: place in the set's list; scale: 0 for n = 1, 1 for n = 2, 2 for n = 0.5; arm: A 0, B 1; pair: 0 ... 63
- all above every seed used before (largest: 100,071,563).

**Source end of the quarter cell with noise in the fluid.** The contact test's form keeps the density while fluid flows out ("density"). The reference found that random stress in the
fluid then does work at the open end and the noise comes out 2.4 to 2.9 times too large (R = 0), growing on finer grids; with the pressure kept (K h^2/2 - P = K Hc^2/2) it is right.
So: test 5 is run with both forms. If "density" fails and "pressure" passes, all rows with noise of the quarter cell (their noise-free pairs too) use "pressure", which the
contact test had as its second form. The held states are given in both.

**Fluid speed for rule 9.** With noise in every grid cell the speed |q/h| of one node has a random part that has no limit on finer grids (rest, 0.686 um: 0.044 rms per node of 3.6 nm by
equipartition). Part VI's rule was made for a smooth noise wave. Two speeds are stored for every row: (a) node by node, as Part VI's code takes it; (b) mean of q over 50 nm divided by the
mean of h over 50 nm (14 grid cells), taken every 8 steps. The fluid model does not hold on shorter lengths anyway (v_F tau_ee = 83 nm). Rule 9 uses (b); (a) and the choice it would give are reported too, and if
the two choices differ the test rows are run at both clocks.

## Log and later decisions

- 16:45 to 16:50 test 1 (contact test's held states again): passed on the processor and on the card.
- 16:51 tests 2, 3, 4 on the card: 2 and 4 passed; 3 failed as a complex distance (2.0 to 2.4 %; sizes within 0.9 %, angle 1.2 degrees).
- 16:52 to 16:54 cause of test 3 looked for: own linear solution (lin_answer.py: mirror and quarter cell agree to 0.02 %, the 10-nm cut at x = 0 does not matter), finer grids (t3_grids.py: the distance does not
  shrink), both forms of the source end (t3_ends.py: with the pressure kept while fluid flows out the distance is 0.02 to 0.04 %). So the 2 % are the contact test's "density kept" form of the ideal source end.
- 16:54 test 6, 2 slots: passed (1e-15). 16:55 to 16:57 test 5, first run with 64 copies: passed with both forms of the source end. Its chance errors were printed wrongly (divided by the rms in place of the mean square);
  test 5 was rewritten with more copies and right chance errors and run again from 16:59.

**Source end of the quarter cell with noise (17:00, before any row of a set).** By the rule fixed at 16:42 the contact test's form ("density" kept while fluid flows out) stays the main form if it passes test 5. It passes
(1.0 to 1.2 % above the reference with 256 copies). Because test 3 shows that the pressure-kept form is the one that repeats the mirrored arm, the three quarter-cell sets are run a second time with "pressure"; these go into extra keys, not
into the main result.

**Speed for rule 9, changed at 16:57 to 17:00, before any row of a set and before any F or count was seen** (seen by then: the speeds of the short test rows of test 6 and of the fluid at rest).
- The second speed (b) is no longer the mean over 50 nm but the mean over 32 time steps (0.1617 units = 40 fs = 1/25 of the clock period) at every single node: |sum of q / sum of h|, blocks of 32 steps. Reason: the mean over 50 nm also lowers
  the speed of the wave itself (0.345 to 0.327 in a row without noise), so it is not the same quantity as Part VI's; a mean over 1/25 of the period lowers a wave at the carrier by 0.3 % only and takes out the same short waves
  (period 0.16 units: about 55 nm long).
- Rule 9 is applied by the letter of the plan with (a), the largest |q/h| at any node and any step, as Part VI's code takes it and as a recount would take it. (The notes of 16:42 had (b) for it. The plan is fixed and says "largest fluid speed";
  so (a) decides.) The choice that (b) would give is reported next to it, and if the two choices differ the test rows are run at both clocks. Reason to look at (b) at all: (a) has a random part that grows on finer grids.

# Second sitting

Started 2026-12-23 18:07 JST by a new subagent with the same task. Everything above this line is the first sitting's and was not changed.

- 18:07 to 18:09 read PLAN.md with its added part (A to D, 18:05), plan_values.json, result_schema.md, these notes, all modules and all logs of the first sitting.
- 18:08 checked hashes.log: all 25 files listed there have the hash of the list. The four files of rows_extra are not in that list; grid_check.log shows that their run ended (exit code 0).
  mirror\fdt_mirror.json is there now (written 16:33); mirror\design_choice.json is not.
- Names. The first sitting's rows, choice and results stay where they are and are called the FIRST VERSION. New rows go to rows2\, new modules and logs get new names.
- 18:09 to 18:11 second_sitting_checks\why_grid.py, on the stored rows of the first version: on the finer grid the SCATTER of the phasors about their mean stays the same (within 10 %), but the MEAN of the noisy phasors moves away
  from the noise-free phasor: M220 bit 0 by 0.0016 on 198 cells and 0.0101 on 396; QB0 bit 0 by 0.0051 on 99 cells and 0.0193 on 198. Rule 7 takes the spread against the noise-free value, so the shift counts as spread, and it adds up in
  the sum port. So the fall of F on the finer grid is (at least for the most part) not made at the wall. It has to be looked at with the read of part A too. Plan: write the new read, then run the same rows on both grids (a) with random
  numbers of their own in every fine cell, (b) with the random numbers of the coarse cells, interpolated linearly, so that both grids see the same noise.

## Second sitting: decisions made before any new row of a set (18:20)

**Modules.** cell2.py (set-up, read of part A, no random stress within 15 nm of x = 0), card2.py (made from card.py by make_card2.py: 12 named changes, the step itself unchanged), msim2.py (processor), rows2.py (driver), t_second.py (tests).

**Read of part A** as the plan writes it: Z = phasor of [m K (h - h_ref) - (m/h_s) P] / [m (K + nu^ s)] with m, K, h_s of the rest state at that end. The stress P relaxes with nu0 h du/dx, that is with -dh/dt at a wall. The density h moves with
the clock's swing too, while y = h - h_ref does not. So without noise this read is y + a nu^ s/(K + nu^ s), a = the swing at the wall: 0.0573 of the clock, the same for both bits. It changes sizes and angles a little, not the wave for
unequal bits, no margin and no count. (First look, s2_look.log.) I keep the plan's formula and report the difference.

**What the first look showed (s2_look.log, 18:12 to 18:15).** At rest and with a clock this read and Part VI's read of this code (end node, no random stress there) have the same noise within 1 %. So part A changes little in this code.
The fall of F on the finer grid is not made at the wall. It is a mean shift of the phasors, made in the bulk by the random numbers of the finest cells: with the SAME noise on both grids (random numbers of the coarse cells, linear between them) the
phasors agree slot by slot and no shift appears; with own random numbers in every fine cell the shift is 4 times larger. Looked at further in s2_shift.py.

**Grid check, two forms, both for every set**: "same" = twice the cells, half the time step, the same noise (nint = 2): tests the scheme. "own" = twice the cells, random numbers of their own in every fine cell: tests the plan's noise.

**Seeds of the second version** = 800,000,000 + 10,000,000 set + 1,000,000 kind + 10,000 clock + 1,000 scale + 500 arm + pair
- set: QB0 0, QB150 1, QV150 2, M50 3, M220 4, MC1 5, MC2 6; kind: 0 tuning, 1 test, 2 step 4b, + 3 for the sets with the pressure kept; 6 and 7: the 8 and the 64 pairs of the grid check "own" (8 and 9 with the pressure kept)
- clock: place in the set's list; scale: 0 for n = 1, 1 for n = 2, 2 for n = 0.5; arm: A 0, B 1; pair 0 ... 63. The grid check "same" has the seeds of the rows it repeats, on purpose.
- looks and tests of this sitting: 780,000,000 ... 780,099,999 and 795,000,000 ... 796,999,999. First version: 700,000,000 ... 769,999,999, its tests 790,000,000 ... 791,999,999.

**Rule 9** as part B states it: no wrong output without noise, no failed row, largest |q/h| of the noise-free pair at most 0.36; then the largest smaller F of SUM and CARRY. Beside it the largest |q/h| with noise at any node and step, the largest
40-fs mean (blocks of 32 steps at every node, |sum q / sum h|), and the clocks these two would choose with the limit 0.386.

## Where the mean shift comes from (second sitting, 18:32 JST)

s2_shift_M220.log (18:22 to 18:25): the shift comes from the random stress, not from the random force; it grows about as 1/dx^2 at a fixed dt/dx (stress alone 0.0026, 0.0108 on 198 and 396 cells); with half the time step on the same cells it is gone (0.00132 -> 0.00005);
with random numbers that belong to cells of 11 or 32 nm it is small on both grids.
Explanation (second_sitting_checks\noise_friction.py, a calculation for the scheme, not a run of the model): the scheme takes the pressure force as (h/m) dphi/dx with a forward difference in one stage and a backward one in the other. With noise h' in the
shortest waves the mean of h' dh'/dx does not cancel over a pair of steps when the sheet flows. The noise then brakes the flow: an extra friction rate r = 0.0024 on the base grid (0.8 % of 1/tau), 0.0166 (5.7 %) on twice and 0.039 (13.5 %) on three times
the cells at the same dt/dx; half of it from waves shorter than 8, 4 and 3 nm. Ratios of the measured shifts to r are 0.5 to 0.6 in all cases with the full noise. It is an error of the time step: r falls with dt.
The pressure of the noise (noise_pressure.py) is 50 times too small to matter.
PREDICTION, written before those rows ran: M220 on 396 cells with 1/4 and 1/8 of the base time step (fine_own_dt2, fine_own_dt4): r = 0.0075 and 0.0030, that is imaginary shifts of bit 0 near 0.0044 and 0.0017 in place of 0.0098.
So the grid check of stage 3 gets a fourth form, "fine": twice the cells, own random numbers in every fine cell, 1/8 of the time step, where r is as small as on the base grid (rows2.py, GRID).

18:38 JST: the predicted rows ran (s2_shift_dt.log). Imaginary shift of bit 0 on 396 cells: +0.00465 at 1/4 and +0.00192 at 1/8 of the base time step (predicted 0.0044 and 0.0017; at 1/2 it was 0.00984). On 198 cells at 1/4: -0.00045.
So the fall of F on finer grids is an error of the time step together with the noise of the shortest waves. The rows without noise with a larger friction (second_sitting_checks\friction_rows.log) give shifts of the right sign and 0.8 to 1.7 times
the measured size. Tests 1, 2, 4 passed with the new modules, test 3 as before: failed with the density kept (2.2, 2.3 %), passed with the pressure kept (0.05 %) (t_second_card.log).

18:45 JST: held states with the read of part A written at 18:40 (held2.log, held2_first.json); Part VI's read in it is that of the first version to 2.8e-16. Test 6 with the new modules passed (2 slots: 3.1e-15; with random numbers of the coarse cells on twice the cells: 7e-12).
Test 5a (quarter cell, read of part A, 99 and 198 cells) passed: 1.005, 1.008, 1.014 of the reference on 99 cells, 0.992, 0.998, 1.001 on 198 cells (R = 0, 57.2, 150; density kept; chance 0.003 to 0.006). Tests 5b and 5c (mirrored arm) are running.

18:48 JST: tests 5b and 5c (mirrored arm, read of part A) passed: 0.994 to 1.015 of my linear values on 198 cells, 0.968 to 0.993 on 396 cells; the finer grid gives 1.0 to 2.7 % less on average 1.9 % (the extra friction of the scheme at half the time step acts at rest too: an inference).
All tests that must hold are passed except test 3 with the density kept (see above). Stage 3, second version, is queued: tuning, choice, test rows, step 4b, checks "same" and "own" (tag first_rows2a).

19:10 JST: second version of stage 3: tuning rows 18:48 to 18:49, choice 18:49 (choice2.json), test rows 18:49 to 18:51, step 4b 18:51 to 18:52, checks "same" and "own" 18:52 to 18:57 (rows2_*.log, rows2_checks.log). No row failed at noise scale 1. At scale 2 failed: QB0_c0.120_B_n2_54,
M50_c0.100_B_n2_29, M220_c0.140_A_n2_0, _13, _17, and QB0p_c0.120_A_n2_4.
Reading of "a row fails: its clock is then not admissible" (task) together with "frozen clock" (plan, section 5): the choice is made from the tuning rows and stays frozen; the rows that failed at scale 2 are named and counted. Their slots after the failure are read as zero, and the counts are also given without the pairs with a failed row.
As an extra (not in the main result) the test rows are also run at the other admissible clocks of M50 and M220 (rows2.py run more), so that the reader sees whether a weaker clock has no failed row.
F of the test rows agrees with margin/(sqrt 2 x linear noise at rest) within 6 % (linear_F.log): so the numbers of the rows are those of the thermal noise.

19:19 JST: card job first_rows2b 19:09:21 to 19:18:07: check "fine" (twice the cells, own numbers, time step 1/8) of M220, M50, QB150, QB0 (rows2_checks.log) and the six failed rows once more (failed_rows.log, failed_rows.json).
F of the 64 pairs, SUM / CARRY: base grid QB0 9.88 / 10.15, QB150 2.07 / 2.03, M50 4.08 / 4.34, M220 6.70 / 6.51;  twice the cells, own numbers, time step 1/2: 8.05 / 8.48, 2.14 / 2.04, 3.90 / 3.43, 7.15 / 5.13;  time step 1/8: 9.31 / 9.71, 2.13 / 2.02, 3.89 / 4.16, 6.99 / 6.40.  So the fall of F goes away with the time step, as calculated at 18:32.
Failed rows (all at noise scale 2): all six fail again at the same place with a quarter of the time step, so the failure is no time-step error. With the same noise on twice the cells two of the six fail at the same place, four do not (lowest density 0.05 to 0.18).
Queued at 19:18: card job first_checks2c (check "fine" of QV150, "step" of the five sets, "same" and "own" of the extra sets, test rows at the other admissible clocks of M50 and M220, 17-slot rows of test 6 with the new modules).
19:23 JST: correction to 19:10: F of the test rows and margin/(sqrt 2 x linear noise at rest) agree within 8 % (M50 CARRY 4.34 against 4.72), not 6 %. Chance error of F by drawing pairs again: 2 % for 64 pairs, 4 % for 8 pairs (f_chance.log).
File names: the brief says "Delete and overwrite nothing of the first sitting: write new files under new names". So result_first.json and held_first.json stay as the first sitting left them, and the second version stands in result2_first.json and held2_first.json. REPORT.md says so at its beginning.
friction_rows_2.log: shift measured over shift of rows without noise and with the calculated extra friction 0.77 to 1.79 in all seven cases, right sign.
2026-12-23 19:41:08 JST: looked once for mirror\design_choice.json: it is there (copied to lane_C_design_choice_copy.json).
19:42 JST: lane C's file (written 18:24:39, READY) holds two designs, MC1 and MC2: lengths of one half 255 / 50 / 110 nm, contact 250 nm with g_c 0.8248, clock on TL and TR in antiphase, form V; levels MC1 bit 0 Si -0.50, SoL and SoR +1.00, bit 1 Si +1.00, SoL and SoR +0.10; MC2 -0.30 / +0.50 and +0.50 / +0.05;
clocks 0.100, 0.120, 0.140, 0.155, 0.175 and 0.110, 0.130, 0.150, 0.165, 0.185. My code can do all of it. take_design.py makes the sets (designs_lane_C.json); grid 230 cells of 3.609 nm (115 per half; lane C asks for at least 100), time step and all rules as for the other sets.
Read of the designs: the plan's formula, Z = V / [m (K + nu^ s)], stays the read of every row, although the rest density at the ends is not 1 there. Lane C's exact divisor is m K + (m/h_s) nu^ s. I give F with that divisor and with Part VI's y beside it (extra).
Queued: card job first_designs (test 6 for the designs, tuning, choice, test rows, step 4b, checks on twice the cells, the other admissible clocks).

19:57 JST: card job first_checks2c 19:31:32 to 19:41:02: "fine" of QV150, "step" of the five sets, "same" and "own" of the extra sets, "more" of M50 and M220, test 6 with 17 slots and the new modules (3.3e-15, passed).
Card job first_designs from 19:49:37: test 6 for the designs passed (1.2e-15). Tuning 19:49 to 19:50 (180 rows, none failed), choice 19:50: MC1 0.155, MC2 0.150; test rows 19:50; "same" and "own" 19:51 to 19:53; "more" 19:53 to 19:55; "fine" is running.
MC1 at 0.155: F 25.66 / 24.69 / 24.70, none wrong at scale 1; at scale 2 all 128 rows failed (density of a node reached zero; 10 of them before slot 0, so without a clock: bit 0 leaves a rest density of 0.5 under the inner S gate). MC2 at 0.150: F 14.47 / 14.25 / 14.26, none wrong at scale 1; 18 / 10 / 8 wrong at scale 2, 3 rows failed.
"rows2.py run half" stopped with an error for MC1 (lowest density of rows that all failed); repaired in rows2.py (min(..., default=None)). No step 4b is needed: scale 1 shows no wrong output.
Against lane C's expected numbers (compare_lane_C.log): wave for unequal bits 0.978 to 1.002 of theirs, largest speed 0.98 to 1.01, linear noise 0.97 to 0.99 (lin_designs.log).
Lane C's list "factor_exact_over_plan_read" stands the other way round than its text says: +1.00: [0.9766, -2.25] is the plan's read over the exact one; the exact one over the plan's read is 1.0239, +2.25 degrees (compare_lane_C.log).

20:09 JST: "fine" for the designs: MC2 F 14.38 / 13.25 / 13.25, no row failed. MC1: 10 of its 144 rows with noise FAILED (scale 1, twice the cells, own numbers, time step 1/8), all while bit 0 was held.
Test 5 for the designs (t5_designs.log, 19:59 to 20:01): passed on 230 cells (0.998 to 1.014 of my linear values). On 460 cells FAILED for MC1, bit 0: 0.956 +- 0.006 of the linear value, 0.943 +- 0.008 of the value on 230 cells. MC1 bit 1 and MC2 passed. The rows of MC1 had been run before I had this test.
rest_fine_step.log (20:01 to 20:05): the 1 to 3 % that twice the cells miss in test 5 goes away with 1/8 of the time step: 0.988, 0.980, 0.975 become 1.001, 0.994, 0.987 (mirrored arm, contacts none, c50, c220).  Queued: t5_designs_fine.py (the same for the designs).

20:13 JST: t5_designs_fine.log (20:08 to 20:10): with 1/8 of the time step MC1 bit 0 gives 0.991 +- 0.006 of the linear value on 460 cells (0.956 at 1/2), MC2 bit 1 0.992 +- 0.006 (1.029). So the failure of test 5 for MC1 is the time step.
failed_bits.log: in the design M0 and the quarter cell every failed row failed while bit 1 was held; in MC1 all while bit 0 was held or before the clock came on.
Final files: result2_first.json, result2.log (20:08), ROWS.md (20:09), REPORT.md; packages unchanged (packages_check_2.log, 20:12); hashes2.log; the 25 files of hashes.log unchanged (first_sitting_files_check.log). No job of mine is running.
