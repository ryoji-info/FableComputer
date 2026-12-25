# notes.md - recount of the second code's rows, round 3, stage C (independent check)

Started 2026-12-24 19:47:35 JST (PC clock). The folder was empty: nobody worked here before me.

19:48:25  Read: PLAN3.md with A1 to A8, PLAN2.md, plan3_values.json, result_schema3.md, ROWS3.md, c2_ROWS3.md, Appendix C of part6.md, round 2's recount_second (REPORT.md, recount.py, hread.py, rowfiles.py), model2\second\ROWS.md.

Files of model3\second that I do NOT open before my own count is stored (step 3), because they hold or may hold results:
  result3_second.json, c2_result3_second.json, REPORT.md, REPORT_C2.md, notes.md, HANDOVER3.md, report_parts.md, report_text.md, c2_report_text*.md, c2_REPORT_TABLES.md,
  rows\choice_*.json, rows\c2_choice_*.json, c2_cases.json, logs\*, raw\*, scratch\*, and the reading programs read4.py, c2_count.py, c2_recheck.py.
Opened before step 3: ROWS3.md, c2_ROWS3.md, the row files, c2_tables.json and c2_tables_A85S.json (input of the rows; my own tables are made first from the stored table rows).

Readings I take (fixed before any count):
  R1  A slot of a group counts if its read end (slot number x slot length + read end) lies before lost_at of every arm of the group. Slots after a loss are lost, not wrong.
  R2  Axis by A2: theta = 0, 0.5 ... 359.5 degrees, the angle with the largest smallest margin; the first one if two are equal.
  R3  Axis of the rule of 1.1: the same scan, with the levels that occurred; only where every level occurred.
  R4  Decoded level = number of thresholds c_j below v.
  R5  Spread of a batch of test rows: Appendix C, rule 7, wants noisy v minus noise-free v of the same slot. Test rows have no noise-free twin in the plan. See R6.
  R6  Two estimates for test rows are possible: (a) with the 32 reference rows (an addition of this code), (b) from the test rows alone. To be fixed when I have seen the reference rows' layout.

19:51:33  Layout seen (look_layout.log): 84 row files. y is rounded to 12 digits. A row carries y of the two ends too; y must be (right - left)/2.
Part V, Appendix A.9 (part5.md, line 634), looked up by me: b = 0 0 1 0 1 1 0 0 0 1 0 1 0 0 1 1 0 1 0 0 0 0 1 0; hold rows b = 0. This is the sequence of A6.

Readings, continued (fixed before any count):
  R5  Noise-free twin of a slot with noise. Tuning rows: the noise-free row of the same group and arm. Test and loop rows have no twin of their own. There the noise-free output of an arm is looked up among ALL stored noise-free rows of the same arm type, width, friction time and clock by (slot number, bit held in this slot, in the slot before, in the slot before that). If rows give the same key more than once, they must agree (a test). A slot whose key is not there is left out of the spread and counted ("slots_without_a_twin"). The wrong outputs do not use the twins.
  R6  Spread of a batch = rms over its counted slots of (v with noise - v of the twin), axis frozen (A2). F_j = m_j / spread.
  R7  Lowest right: over the slots whose decoded level is the true one, |v - c_j| of the nearest threshold, divided by the margin m_j of that threshold. Where a stage number was added, v is the number that the stage decided on (v + stage number).
  R8  G3: MAJ and CARRY = level at least 2, SUM = level 1 or 3. Program rows: gate output = MAJ; wrong_AND = wrong gate outputs in slots with p = 0, against a AND b; wrong_OR = the same with p = 1, against a OR b. First slot after a change of p: counted slot k with p[k] not equal p[k-1] (slot 0 counts as the slot before slot 1).
      HS and C0: SUM = level 1, CARRY = level 2, OR = level at least 1. G7: the three binary digits of the level.
  R9  ACC: decision of a slot = level of (stored read by my axis + stored stage number) by my thresholds; bit written = (level is 1). Updates counted: the decisions of the counted slots (1 to 24, or 1 to 96); wrong if not a XOR b of the bits HELD in that slot. The decision of slot 0 (it is written into slot 1, but slot 0 is not counted) and the last decision (not written) are listed apart. Reads against the ideal sequence: the same decisions against the ideal course from the start value. Rows with an error: groups with a wrong update in any slot or a read that differs from the ideal course.
  R10 SER: slots 1 to 16; sum bit = level 1 or 3, carry = level at least 2. Wrong sum bits and wrong carries: against the bits HELD (as my task says), and beside it against the exact addition. Carries: 8 decided per word, 7 written. A word is wrong if one of its 8 sum bits or its last carry is not that of the exact sum of its two numbers.
  R11 works: no wrong output in the noise-free tuning rows, none at noise scale 1 (all batches of the set, all s_stage), no row lost at noise scale 1.
  R12 Analogue: weights w_i = W_over_W0 as stored (1.2088, 0.7912, 1); nominal weights a = sqrt(w), sqrt(1-w). theta, M, G, v_unit, g from my own tables; v0 from the held rows at x = 0 (third slot), of the same variant. y = a_A x_A + sign_B a_B x_B; thresholds -+T v_unit on v - v0. Q2: a read is right if v - v0 and y have the same sign; points with y = 0 exactly (rational arithmetic) are not counted.
  R13 Q1: u = Re((y - (P0+P1)/2) exp(-i theta))/M; width = standard deviation (divided by N) of u - x, shift = mean. Share above threshold r: v - v0 > r M. Fit only with at least three inputs with a share from 0.02 to 0.98; my fit is the binomial maximum likelihood of the normal distribution function.

19:55:32  reader3.py written and tested (test_reader3.log: 652 tests, 0 failed, 19:52:17). recount3_ladder.py run (recount3_ladder.log, 19:54:07): sets G3, G7, HS, C0, ACC, SER at both friction times.
  All of them: no wrong level, no wrong output, no lost row, in the noise-free rows, in the tuning rows with noise, in every batch at noise scale 1 and 2, with and without the stage's number.
  part_ladder.json, SHA-256 603eca6f4df4de83fcf27d10293d06fbcc140e9b985b316afdaf4a89898fb0d9. Still blind: none of the closed files opened.

2026-12-24 19:56:21  recount3_analogue.py run (19:55:36). make_recount3.py: 12,644 rows, no row lost, uncounted slots only slot 0 and the tail of the last group of a batch. recount3_second.json written 2026-12-24 19:56:06, SHA-256 ee913805c494d60aceeeabad46624bfbe633e3988328c3276e3c6f2b5f064d2a. Written into REPORT.md before step 3. Step 3 begins now.

2026-12-24 19:57:41  Step 3, first pass (compare3.py, compare3.log, 19:57:15). Opened now: result3_second.json (SHA-256 4fc588f39d4e4633afda2ef52f8831feda7eea37260c8e0f07dfd74a2c4570fe), c2_result3_second.json (SHA-256 2078e2c5b7856664422c937abd874e47504f2816578b2fda0fecf8cc2ed28648).
  2,636 whole numbers: all equal. 70 lists of misses: all equal. 5,477 other numbers, 475 texts and yes/no.
  60 entries differ, in three groups:
   (a) 18: F of the loop rows WITHOUT noise. Margin over rounding error (10^9 to 10^12); no meaning in either file.
   (b) 18 (12 in Q2, 6 in Q3): g of arm A in the UNCORRECTED cases with w = 0.7: driver 1.0, my file 0.9632 / 0.9711. The plan says "Uncorrected: g_i = 1". So the driver's entry follows the plan and MY entry is wrong (I stored the gain of the corrected case). g does not enter any count of mine (it enters only the levels that are set). The frozen file is not changed.
   (c) 24: first_8_per_point where the plan does not ask for it (no noise, scale 2, 9 x 9 grid): driver gives all reads, my file leaves it empty.
  Largest difference of the other numbers: 1.7e-8 (F of ACC-85, hold, scale 2, s_stage 1), else at most 2.1e-9.
  Still to do in step 3: the numbers that only the driver's file has (sizes, angles, per-point means, spread with the stage, expected wrong ...), the choice files and the frozen tables.

2026-12-24 20:00:01  compare3_rest.py (second run 19:59:22, 0 differ; the first run is kept as compare3_rest_v1.log: 29 differences, all from my comparison: reads with x exactly on the threshold, and thresholds of rule 1.1 at other read ends that I had not stored). Step 4 begins.

2026-12-24 20:03:11  Step 4, by the books: check_rows3.py, check_rows3.log (20:01:55): 49 tests, 0 failed, all 12,644 rows. Numbers of rows, names, 11,428 seeds (each once, by the written formula, none of round 2's), bits, inputs, lambda of 88,196 analogue slots (2.2e-16 against my own tables and gains, smooth monotone inverse), the stage's 20,580 decisions, the loops, loop = plain = replay to the last digit.
  Next: what the outputs themselves prove about width, friction time, clock, arm type and noise factor (prove_labels3.py); then own runs.

2026-12-24 20:06:46  prove_labels3.py, prove_labels3.log (20:03:22). 744 noise-free rows: own label (arm type, width, friction time, clock) nearest in all 744; the next label is 3.5 to 16 times as far. 11,428 rows with noise: own label the likeliest in every one of the batches (smallest sum of log ratios 9, for 26 rows); single rows cannot decide between neighbouring widths (9,274 of 11,428 nearest to their own).
  Noise: scale 2 over scale 1 1.96 to 2.11 (2 expected). Over the standard arm at scale 1: wide arm 0.924 +- 0.008 and 0.920 +- 0.007 (0.910 expected), narrow arm 1.124 +- 0.009 and 1.126 +- 0.009 (1.124); at scale 2 1.79, 1.83 (1.82) and 2.25, 2.24 (2.25). No row of scale 1 has the noise of scale 2 or the other way round.
  Running: rerun3.py test (sample rows again with the driver's time step, my numbers, my read), own_model3.py (own program of the arm: widths, levels, strip, linear noise), two processor jobs.

2026-12-24 20:11:18  check_text3.py, check_text3.log (20:11:10): 23 groups of statements in the text of the driver's REPORT.md and REPORT_C2.md worked out again from my counts and the rows: 0 differ.
  own_model3.py, first six states (A85, 0.85 ps, standard width): outputs 0.6178 and 0.6823 against 0.6160 and 0.6778 stored (cells of 2.98 nm); noise per quadrature under the clock 0.005877 and 0.005847 (bit 0, 1) against 0.00588 and 0.00584 in the rows.
  Written meanwhile: noise3.py (rows against my program), make_report3.py (builds REPORT.md from report_text3.md and the files), end_checks3.py.

2026-12-24 20:12:22  rerun3.py test ended (20:11:28, 365 s): 12 rows built from the plan's numbers, first three slots, 216 outputs: largest difference to the stored ones 2.6e-6 (two ways of fitting); largest speed and lowest density of the whole table rows equal to 1.3e-15; the two controls (contact not scaled with the width) differ by 4.0e-3 and 6.3e-3.
  Started: rerun3.py A85, then A85S (one lane); own_model3.py goes on in the other lane. report_text3.md written in a first form.

2026-12-24 20:17:04  Tests of the check itself:
  test_compare3.py, test_compare3.log (20:16:10): 15 single wrong numbers planted in a copy of the driver's result file: each seen once by the table's verdict and once by compare3.py; the file as it is: 80 lines confirmed, 60 entries that differ.
  test_planted3.py, test_planted3.log (20:16:54): 7 errors planted in the rows in memory (wrong outputs, a wrong held level, a lost row, a wrong analogue read): my recount gives exactly the counts written down beforehand.
  make_corrected3.py: recount3_second_corrected.json (SHA-256 5f459a0af104258fe34457f0a262144c5723cf1711b109c9c923d2914b9ae48f): the frozen recount with g = [1, 1] in the uncorrected cases and without F in loop rows without noise. The frozen file is unchanged.
  noise3_first.log: first part of my own program against the rows (A85, 0.85 ps). own_model3b.py: the same arm in the 1st, 8th, 16th, 24th slot (other phase of the clock), to test why the noise ellipse of the rows is rounder than that of slot 0. Not run yet (both lanes are busy).
  The levels that change in every slot miss the held level by at most 0.0097 M (wide arm, 0.40 ps), 0.0099 M (wide arm A85S, 0.40 ps); A7 expected at most 0.007 M.

2026-12-24 20:24:13  rerun3.py A85 ended (20:23:35, 664 s): 64 rows built from the plan's numbers (every kind of row of the sets on A85, both friction times, three widths, both noise scales), 1,152 outputs, largest difference 2.6e-6; 16 controls, smallest of their largest differences 1.5e-3 (noise width of the standard arm for the wide arm).

2026-12-24 20:35:53  rerun3.py A85S ended (20:30:49, 426 s): 36 rows built from the plan's numbers, 648 outputs, largest difference 7.0e-13; 8 controls, smallest of their largest differences 1.7e-3.
  The 2.6e-6 of the A85 job is at the read end 46.864 only: there the clock's window falls inside the read period, and the phasor of the clock's swing depends a little on the number of points (2,000 in rerun3.py, 1,200 in the driver's read; the exact integral is 6.5e-6 from the driver's outputs). At 38.864 and 42.864 my read gives the stored outputs to 7e-13 (rerun3_read.log, 20:34:55). My first explanation (two ways of fitting) was wrong; rerun3_read_v1.log is the first form of that check, it compared two things that are the same.
  own_model3.py ended (80 held states). noise3.log (20:33:29): outputs of all widths, levels, clocks and of the strip arm agree with the stored ones to 0.2 to 0.8 % in size and 0.3 deg (my cells are twice as large); noise under the clock: rows over my program 24 values, weighted mean 0.997; noise at rest (driver's test rows TC4, read again): 0.97 to 0.995 of mine, chance 1.4 % each.
  Running: own_model3b.py (later slots, A85 and A85S).

2026-12-24 20:47:10  End. own_model3b.py (later slots) ended 20:41:29; noise3.log second form 20:41:37; mean_shift3.log: 24 spreads of the test rows over my linear noise, weighted mean 1.0099 +- 0.0036, without the shift of the mean 1.0012 +- 0.0036 (chi-square 29 for 24).
  test_compare3.py once more with the first table of the report (20:46:39): 15 planted errors, 0 missed (first form of the log: test_compare3_v1.log).
  Closing checks (end_checks3.log, 20:47:07): packages unchanged, round 1's folder unchanged, no __pycache__, row files and the frozen recount unchanged. REPORT.md built by make_report3.py. No process of mine is running.
