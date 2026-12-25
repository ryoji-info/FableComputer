# Notes, recount of the second lane (Part VII, model work, round 1)

Started 2026-12-23 20:10 JST. The folder was empty at the start (no file of a first sitting).

- 20:10 read PLAN.md (both parts), plan_values.json, result_schema.md. Listed the files of ..\second by name only.
- Not opened before the hash of recount_second.json is written: second\result_second.json, second\REPORT.md,
  second\report_text\*, second\logs\tables.md, second\logs\driveb_read*.log, second\logs\result_before_split.json,
  second\logs\failed_rows.md, second\failed_rows.json, second\logs\compare_C.md, second\logs\bridge.md (all of them can hold counts).

- 20:12 to 20:16: rowsio.py, reader.py (from the text of Appendix C, Sections 6.1 and 6.2, PLAN.md 2, 5, A, B), test_reader.py (15 tests; the first run had 1 failed test,
  a mistake of the test itself: noise of arm B was minus that of arm A, so the sum port had none), test_against_part6.py (125 printed numbers, 0 differ).
- Opened before the hash, and to be named in the report: the ten files rows\choice_<set>.json. I printed them with a first look at the folder at 20:12. They hold the driver's clock, read end, axes,
  thresholds and margins of the chosen clock. ROWS.md names them as part of the row folder. My reader does not read them, and it was written from the text. But my recount was not blind to these numbers.
- Also read before the hash: driveb.py lines 1 to 116 and 159 to 182 (how rows are built and stored), cell2.py, cell2b.py, cell2_gpu.py, cell2b_gpu.py (the code that wrote the phasors). Not read: driveb.py 117 to 158 and 183 on.
- Found while looking at the failed rows (look_failed.py, look_failed2.py): 321 of 3540 rows failed. 30 of them ran on after the density had passed through zero; 1035 finite phasors of them end after
  the failure. ROWS.md does not say so. My rule, fixed before step 3: a slot is read only if the read period of both arms ended before the failure.
- 2026-12-23 20:16:32 recount_second.json 5bf20d998af89904b50399c6c312e90d05054243d6a1bfb191677e241ee3b3e7 (recount.log)

## 20:18 JST: step 3 done
- result_second.json opened first at 20:16:40 (after the hash), SHA-256 05833ab714f6adc05c6fdfc34d9054ae9c78e642b7f0bacc902cb7c1bb34c4f1, written 19:51:46. compare.py (compare.log, compare.json): 349 whole numbers,
  63 truth values, 1254 other numbers. All tuning clocks (26; written as 30 at first, corrected 20:41), all thermal test batches (10), all step 4b batches (4): counts equal, other numbers equal within 4.2e-10 (the stored phasors have 12 decimals).
- Differences: only in batches at twice the noise in which rows failed: QB0, QB150, QV150, M50, M220, MC1, MC2, QB0p. The driver leaves out every pair with a failed arm; I read each slot up to the failure.
  With the driver's way my reader gives the driver's numbers exactly, wrong slot by wrong slot (compare_details.log, 0 differences). Wording of why_not differs (6 texts).
- First run of compare_details.py (compare_details_v1.log) showed 32 "differences" that were mistakes of my script: the driver's lists of failed rows are [set, what, clock, scale, pair, arm], and its "other reads" keep the clock frozen.
- Read now: driveb.py in full. The driver's reader is the package's recount/recount.py (loaded as R), so my reading shares nothing with it.

## 20:23 JST (after a cut of the conversation; I went on in the same task)
- Correction: the wordings of why_not differ in 7 places, not 6: M50 0.180, 0.240; M220 0.180, 0.240; MC1 0.175; MC2 0.165, 0.185.
- make_tables.py writes tables.md (tables 1 to 5 of the report) from the two result files. REPORT.md brought up to date with step 3.
- Next: step 4 (check_rows.py: counts, seeds, widths, levels, job files, MC2 rows against rows_wrong_K; proof of contact and form from the held states; a few rows run again on the processor), step 5 (noise), step 6.

## 20:29 JST: step 4, book-keeping and waves
- check_rows.py/.log/.json: 15 tests, 0 failed (3,540 rows in 76 batches as the plan asks; 3,488 different seeds, all by the formula of ROWS.md; widths 0.686/scale^2; job files = row files; lengths, cells, time step;
  mirrored output = (right - left)/2; the rows of MC2 are those of rows_wrong_K, byte for byte the same values; 321 failed rows, all at twice the noise, all while the clock is on).
- check_physics.py, first version (kept: check_physics_v1.py/.log): 5 tests, 4 "failed". The mistakes were in my tests: (1) a held bit 1 compared at read ends where the clock's window closes (slot 13 starts at another
  carrier phase); (2) the reference's sizes are Part VI's y, not the plan's read, which holds the clock's own swing at the wall as well (4 % of the size at clock 0.400); (3) single rows at twice the noise cannot separate
  M50 from M220; (4) the noise shifts the mean wave a little. Second version: 8 tests, 0 failed.
- rerun.py (processor, driver's module cell2b.py, rows built from the plan's numbers, first three slots): quarter and M0 started 20:26:30, then MC1, MC2.

## 20:31 JST: step 5, first pass (noise.py, noise.log, noise.json): 9 tests, 1 failed
- Spread of the ports at the thermal noise over the value at rest: 0.990 to 1.134 (10 sets, SUM and CARRY; chance 0.02). Half the noise: ratio 0.491 to 0.517 (+- 0.016). Twice the noise, sets with at most 2 failed rows: 1.94 to 2.16
  (+- 0.06). Sets with many failed rows, read up to the failures: 1.96 to 2.31.
- Independence: arms, slots, rows of a batch, rows of the whole lane (3,167 rows, 5.0 million pairs, largest correlation 0.62 of 64 numbers, chance 0.69): all fine.
- 69 counts of wrong outputs fit a normal distribution with the measured spread (largest deviation 2.0 standard deviations).
- FAILED: noise of one arm under the clock against lane C's own program (mir3.py, nr_M.npz, nr_C.npz, 100 cells per half): mean ratio second code / lane C 0.927 +- 0.009, single values 0.78 to 1.06. At weak clocks equal, at strong
  clocks lane C has more. Lane C's own later runs (loss_100_30.log) show that smoothing the random force over 30 nm lowers its noise of the read by 11 to 26 %. Guess, to be tested: the two-step scheme of the second code damps
  waves shorter than some 25 nm, lane C's scheme keeps them.
- Read for this: mirror\notes.md, nr_*.log, loss_*.log, cellnoise.*, lossgrid2.py, noisy2.py; second\gridcheck_read.json (after step 3).

## 20:34 JST: step 4, single rows, designs, K, first re-runs
- check_rerun.py: M50 and M220, 20 rows run again on the processor (first three slots) from the plan's numbers: 253 phasors, largest difference 6.2e-13; 4 rows failed at the same time step as stored. The 8 phasors of arm B at the end of
  slot 2 (read end 54.864) differ by construction: the read period reaches into the switching edge and my short rows do not go on to the bit of slot 3.
- check_scale.py: noise of every complete row over that of its label 0.79 to 1.31, so no row ran with another width. First version tested also the form of M50 and M220 with the batch means and "failed" (check_scale_v1.log): the noise
  itself moves the mean wave by 0.002 to 0.003, forms P and V differ by 0.005 only, so this way cannot decide it. The re-run decides it.
- check_design.py: designs_C.json = design_choice.json (0 differences). K of the time step: quarter and M0 5.8e-7, MC2 1.5e-6, MC1 8.4e-6 (with Part VI's polynomial it would have been off by 50 %; those rows were thrown away).
- The driver's logs\failed_rows.md (read after step 3) gives the counts up to the failures: the same as mine (QB0 0/0/0 of 685, QB150 236/114/129 of 1,017, QV150 459/267/245 of 1,002, M50 15/5/15 of 926, M220 0/0/0 of 287, QB0p 0/0/0 of 830,
  MC2 0/0/0 of 802). So both readings are known to the driver; result_second.json holds the one without the pairs of failed rows.
- Side remark: held_more.py of the driver uses g_c = 0.1662 for the contact of 50 nm, the plan 0.1650. Only a side table; to be looked at.

## 20:40 JST: all re-runs done; short waves; finer grid started
- check_rerun.log: 80 rows of all ten sets run again on the processor (first three slots) from the plan's numbers and design_choice.json: 1,077 phasors, largest difference 6.7e-13. 10 of them failed there: 9 at the same step as stored, 1 (QB0,
  test, x 2, pair 15, arm A) at 159.4792 in place of 159.7378 (7 records of 32 steps earlier). Looked at in look_fail15.py. The check is therefore marked FAILED for the failure times.
- short_waves.py 480 1751 16 (at rest, W = 0.686 um): energy of the waves in the density over the thermal one: 200 to 800 nm 0.93, 100 to 200 nm 0.88, 60 to 100 nm 0.86, 40 to 60 nm 0.82, 20 to 24 nm 0.72, 13 to 16 nm 0.42, 10 to 13 nm 0.23,
  6 to 8 nm 0.06, 3 to 4 nm 0.01. Scatter of the density of one cell 0.0505, thermal value on this grid 0.1118: ratio 0.45.
- scheme_linear.py: the step made linear by hand gives the same for waves shorter than 16 nm (0.41, 0.18, 0.09, 0.05), but MORE than the thermal energy between 20 and 100 nm (up to 1.42). The run shows less there. Guess: waves of 5 % of
  the density act on each other and hand their energy to the shortest waves, which the scheme damps. Test: the same run with 100 times weaker noise (W = 68.6 um), running.
- Driver's and lane C's losses of MC1 at 0.140 and x 1 follow the scatter of one cell: 0.0505 (second code, 240 cells per half) 0 of 128 rows; 0.074 (lane C, 100 per half) 3 of 64; 0.104 (lane C, 200 per half) 16 of 16.
- Running: finer.py MC1 960 16 2 (second code on twice the cells).

## 20:44 JST: grid and clock dependence of the noise (grid_noise.log), own phasors prepared
- One arm, this code over lane C's program: weakest clock of each set 0.980 +- 0.020, chosen clocks 0.944 +- 0.017, strongest compared clock 0.872 +- 0.018. So the gap opens with the clock.
- Driver's grid check, my arithmetic: spread on 480 cells over 240: mirrored arms 1.039 +- 0.014, quarter cell 1.011 +- 0.016 (read of part A). With Part VI's y in the last cell 1.254 +- 0.017 and 1.170 +- 0.018: that read depends on the grid, as
  part A of the plan says.
- Corrected: the number of tuning clocks is 26, not 30.
- report_text.md, report_parts.md, build_report.py: the report is now put together by program; REPORT.md of 20:40:56 has all of steps 1 to 5 except the runs under way.
- own_phasor.py is ready (phasors by my own integral from the time series, 11 rows, first slot); to be run when a slot is free.
- The rule "a pair with a failed arm is left out" is the driver's own; neither PLAN.md nor result_schema.md has it.

## 20:47 JST: finer grid, short waves, and a row that did not run out of density
- finer_MC1_960.log: MC1 at 0.140 and x 1 on 960 cells (second code, processor, 16 new rows, two slots with bit 0): 0 of 16 rows failed. Smallest density of one cell 0.026 (on the plan's 480 cells, 128 rows of 17 slots: 0.083). Averaged over
  50 nm it stays at 0.314 or more. Largest speed 1.47 in one cell, 0.42 in the 40-fs average.
- short_waves_480_W68.log: the same arm at rest with 100 times weaker noise: energy over thermal 1.04 (100 to 200 nm), 1.09, 1.13, 1.19, 1.25 (24 to 30 nm), 1.13, 0.82, 0.44, 0.20, 0.10, 0.05: close to the linear theory of the step. At the
  thermal noise 0.88, 0.86, 0.82, 0.83, 0.79, 0.72, 0.61, 0.42, 0.23, 0.11, 0.06. So the guess holds: at the thermal noise the waves act on each other, energy goes to the shortest waves, and the scheme takes it out there.
- look_fail15.log: QB0, x 2, pair 15, arm A. The smallest density one record (32 steps) before the failure is 0.51. Then everything is "not a number". So this row did NOT run out of density, it broke down within 32 steps. The largest speed
  before it was 0.70. The time does not depend on rounding (levels changed by 1e-13 and 1e-12: same record). On the card the row is marked 7 records later: the kernel and the array version take a "not a number" differently.
- how_failed.py runs: early failures watched step by step (quarter cell 5 rows, M220 6, MC1 6, MC2 6).

## 20:49 JST: MC1 on both grids, same number of rows (16) and slots (2), clock 0.140, x 1
- Smallest density of one cell: 0.102 on 480 cells, 0.026 on 960. Averaged over 50 nm: 0.312 and 0.314. So the average over 50 nm does not depend on the grid, the single cell does. No row failed on either grid.
- own_phasor.py running (phasors by my own integral). how_failed.py running (quarter cell first).

## 20:53 JST: the quarter cell does not run out of density, it breaks down in its first grid cell
- how_failed_quarter.log: the 5 earliest failed rows of the quarter cell (QB0 pairs 63 B and 6 B, QB0p 25 A and 60 B, QV150 46 A; all x 2), every step watched. In all 5 the first bad cell is the first one, 1 nm from the source end. Its
  density falls from 0.5 to 0.9 down to 0.3 within 5 to 20 steps (1 to 6 fs) and then is "not a number" (4 rows) or below zero (1 row). The rest of the channel is fine. So it is the condition at the source end that breaks down, not the
  density under the clock. The driver's section 8 says otherwise. Lane C found the same kind of loss in its own program.
- The files give the failure 0.02 to 0.31 time units too late (time in which the "not a number" travels to the wall, one cell per step; the card's fmin and fmax pass over it). No phasor is touched: what is read at the wall before that is right.
- own_phasor.log (quarter cell): my own integral against the stored phasors: 3e-6 to 5e-4, at the read end 46.864 up to 2e-3 (there the clock's window closes and the fit and the integral differ).

## 20:55 JST: how the mirrored rows fail; own phasors done
- how_failed_M220.log (6 earliest rows), how_failed_MC.log (6 of MC1, 6 of MC2): in all 18 one grid cell inside the arm runs out of density. It falls from 0.2 or 0.3 to below 0.02 within 10 to 20 steps (3 to 6 fs), at places all over the S
  stretches. So for the mirrored arms the driver's words are right.
- own_phasor.log: 11 rows, 55 phasors: largest difference 2.0e-3 (read end 46.864), at the other four read ends at most 6.7e-4.
- A mistake of mine: a wrong edit of how_failed.py; two runs (jobs "quarter2" and "M50") started with the wrong rows. Stopped after half a minute by their process ids (5112, 30876, 18588, 18436, all mine), script put right, started again 20:55.

## 20:59 JST: M50's failures, room of the sets, report nearly complete
- how_failed_M50.log: the 3 earliest failed rows: one grid cell in the outer S stretches (327, -334, -331 nm) runs out of density, in slots with bit 1.
- room.log: expected wrong outputs of M50 in 1,024 slots at x 1: 0.24 with a common shift (none at all in 79 %), 0.41 in noise.log with a shift per slot (66 %); driver 0.26 (77 %). With 10 % more noise 0.62 (53 %), with 25 % more 1.9 (15 %). The other
  working sets: below 2e-4 even with 25 % more noise.
- how_failed.py quarter2 (9 more rows of QB0 and QB0p, up to t = 210) is running.

## 21:04 JST: one more look at the source end
- look_when_failed.log: in all 321 failed rows the clock is on when they fail. By bit: M220 79 in bit 0 and 14 in bit 1, M50 0 / 11, MC1 128 / 0, MC2 22 / 0, QB0 12 / 32, QB0p 9 / 11, QB150 1 / 0, QV150 2 / 0.
- how_failed.py quarter2 (9 rows, up to t = 210) still running since 20:54:49.
- source_end.py started: which number breaks down in the first cell of the quarter cell (3 failed rows), and how near do 5 complete rows at x 1 come to it.
- Report text corrected: MC1 and MC2 fail under the middle S gate (all 12 watched rows within 233 nm of the middle; the gate reaches to 255 nm).

## 21:06 JST: correction: the quarter cell fails in two ways
- how_failed_quarter2.log (9 more rows of QB0 and QB0p, t = 133 to 204): 4 rows break down in the first cell at the source end, 5 rows run out of density in one cell near the wall (303 to 354 nm; the wall is at 357 nm). With the first run: 14 rows,
  9 at the source end, all in slots with bit 0, and 5 near the wall, all in slots with bit 1. So my words of 20:53 ("the quarter cell does not run out of density") were too general. Report corrected.
- By the bit in the slot of the failure 24 of the 67 failed quarter-cell rows would have broken down at the source end (12 QB0, 9 QB0p, 2 QV150, 1 QB150), 43 near the wall. Inferred.
- Lane C's notes (19:41 to 19:52) name the same two causes in its own program (5 of 8 losses of QB0 at noise 2 at x = 0).

## 21:07 JST: why the first cell breaks down
- source_end.log: in all 3 failed rows the density at the face x = 0, which the code extrapolates from the first two cells (1.5 h0 - 0.5 h1), falls to zero (-0.043, -0.037, 0.002), while the cells themselves held 0.655 / 1.255, 0.308 / 0.606 and
  0.372 / 0.677 one step before. Then the wave speeds are "not a number". In QB0p 25 A the fluid flows in with 1.7 to 2.4 for the last steps before that.
- 5 complete test rows at x 1 (up to t = 66): that number stays at 0.566 or above. So the rows at the thermal noise are not touched.
- No run of mine is left. Next: end checks, last build of the report, final answer.

## 21:07 JST: last build
- Text of section 3 made more careful: "leave out the pair" is the driver's own rule (neither the plan nor the schema has it); its effect on F is not visible beyond chance.
- End checks 21:07:02: 6 tests, 0 failed. Report built after that. No job of mine runs any more.
