# Notes, round 3, first code (stage C, part 1)

- 2026-12-24 11:38:42 JST: started. The folder did not exist; nothing to take over. Reading PLAN3.md, plan3_values.json,
  result_schema3.md, PLAN2.md, then round 2's folder model2\first (read only).
- 2026-12-24 11:40:40 read so far: PLAN3.md (with A1 to A8), plan3_values.json, result_schema3.md, PLAN2.md, result_schema2.md; of model2\first:
  HANDOVER.md, REPORT.md, ROWS.md, notes.md, cell3.py, card3.py, sim3.py, rows3.py, arms3.py, lin3.py, batch3.py, held3.py,
  row_check.py, t7_card_cpu.py, lin_arms.py, verify.py, make_rows_md.py, choice files and result_first.json of A85-G-85 and
  A40-G-40, design_taken.json; model2\common\with_gpu.py; Part VI's recount.py; Part V's text, Section 6.1 and Appendix A.9
  (program bit: "Mode 1: P alternates TRUE, FALSE every slot and (a, b) changes every second slot. Mode 2: P switches every
  4 slots and (a, b) changes every slot").

## Plan of the build (before any run)

New files, all in this folder: cell4.py (from cell3.py: levels per slot, width, clock profile that ends before the end, strip
read), sim4.py (processor), card4.py (graphics processor), lin4.py (linear program: noise at rest and the answer to a weak clock,
wall and strip read), arms4.py (arms A85 and A85S of any width), ladder4.py (the ladder read from stored y), rows4.py (sets),
tests4.py (TC2 to TC5). With the new things switched off the step is round 2's.

## Readings of the plan (before any run)

1. h_ref of the strip read is the rest density h_s of the levels; the tail of the clock's 10-nm edge under the strip (1.2 % of
   the clock at the strip's inner edge, 0.05 % in the mean over the strip) is not taken off ("no term for the clock's own swing").
2. Mean over the last 60 nm: h is taken as straight between the nodes and integrated from L - 60 nm to L.
3. Warm-up slot 0 has random bits like every other slot. In the program rows slot 0 has the other value of p than slot 1, so
   slot 1 is a first slot after a change. Mode 1: a, b are held in the slots (1,2), (3,4) ... (15,16). Mode 2: p is held in the
   slots 1-4, 5-8, 9-12, 13-16. Groups with an even number start with p = 1 in slot 1 (Part V's order TRUE, FALSE), odd ones with p = 0.
4. F and spread of the test rows need v without noise of the same slots. The bits of the test rows are random, so every test
   group is run once more without noise ("twin", same levels). The twins are not used for any choice.

- 11:42 make4.py makes cell4.py, sim4.py, card4.py, lin4.py from round 2's files (41 named replacements, each old text found exactly once). arms4.py, ladder4.py written; their self-checks pass.
- 11:45:18 C0 = TC1 done (c0.py, c0.log, c0_first.json, SHA-256 6b11949d...dfe175). Ladder read at 42.864: A85-G-85 margins 0.30830, 0.30784, F 33.44, 33.39 (tuning), 35.74, 35.69 (scale 1), 18.41, 18.38 (scale 2), 0 wrong; A40-G-40 margins 0.21073, 0.21045, F 24.25, 24.22; 25.69, 25.66; 12.50, 12.49; 0 wrong. Part VI's read on the same rows at 42.864: margins 0.30786 / 0.30785 / 0.30831 and 0.21049 / 0.21047 / 0.21074.
- 2026-12-24 11:46:22 While I looked at the running processes for the card, the command lines of the other code's jobs were on the screen (names of its sets, no number). From now on I list only my own processes.

## Seeds (written before the first row with noise)

Sets, one generator seed per arm row (Philox, key = seed, as in round 2):
  seed = 5,000,000,000 + 100,000,000 set + 10,000,000 kind + 1,000,000 clock + 100,000 scale + 100 group + arm
  set: G3-85 1, G3-40 2, G7-85 3, G7-40 4, HS-85 5, HS-40 6;  kind: tuning 0, random (test) 1, program mode 1 2, program mode 2 3;
  clock: place in the set's list of clocks (0 where there is one);  scale: 0 for noise scale 1, 1 for 2;  group 0 ... 63;  arm 0 ... 6.
Bits of a group: numpy.random.default_rng(b), b = 6,000,000,000 + 100,000,000 set + 10,000,000 kind + 100,000 scale + group.
  random rows and tuning: rng.integers(0, 2, (arms, 17)); the tuning groups have the same bits with and without noise and at every clock;
  mode 1: ab = rng.integers(0, 2, (2, 9)), a and b of slot k are ab[:, (k+1)//2];  p[k] = (k + group) mod 2;
  mode 2: ab = rng.integers(0, 2, (2, 17));  p[k] = 1 - ((k-1)//4 + group) mod 2 for k = 1 ... 16, p[0] = 1 - p[1].
Tests: 5,900,000,000 + 1,000,000 test + 1,000 job + row (TC4: test 4, TC5: test 5).
Round 2 of this code used 3,000,000,000 to 3,900,000,999, so no seed is the same.

- 11:48:38 TC2 on the processor (tc2_cpu.json; 8 stored rows of round 2, first 3 slots, given as bits and as levels 0 and 1): largest difference of a phasor 6.7e-13. 11:50:40 TC2 on the card (tc2_card.json; the same 8 rows, all 17 slots): 7.0e-13; largest speed and lowest density the same to the stored digits. The stored numbers have 12 digits.
- 11:50:47 TC3 (tc3.json). 11:52:49 TC4 (tc4.json). 11:53:51 TC5 (tc5.json): card against processor at most 6.3e-15 (charge) and 9.2e-16 (outputs) for five rows of three slots with strip, levels, widths and noise.
  Weak clock: on 214 cells the answer in bit 1 is 3.8 % (0.85 ps) and 2.3 % (0.40 ps) off the linear program, in bit 0 0.6 to 1.0 %; it falls with the square of the cells. The strip read and the wall read have the same difference, so it is the grid and not the read.
- plan_check.py (no run): 8,192 rows planned, 4,096 with noise, all seeds different.
- loop4.py: a stop at the read end of every slot (after in card4.run and sim4.run), for the second subagent; test on the processor passes for A85 (outputs the same to the last bit).
- 11:54:18 loop4.py on the processor: both arms (A85, A85S), rows without noise and at scales 1 and 2: outputs and state the same to the last bit (loop_test_cpu.json).
- 11:58 example4.py (for the hand-over) runs on the processor (example_cpu.log). 12:00:13 dry4.py: the chain store, freeze, count, second reader on MADE-UP outputs (folder dry\, no real number in it): pushed slots and the lost row are found exactly, the second reader (check_reader.py) gives the same counts in 10 of 10 made-up tests.
- 12:00:34 verify4.py tried once: packages, round 1's folder, round 2's folder first\ as before.
- first_sets1 waits for the card since 11:54:15 (held by the other code). Nothing of the sets has run yet.
- 12:04 changing4.py (processor, changing4.json): levels drawn from 0, 0.25, 0.5, 0.75, 1 that change in every slot, 32 slots per friction time, against the held outputs of TC3: at 42.864 at most 0.0035 M (rms 0.0015 to 0.0016 M), at 38.864 at most 0.0057 M. At 46.864 up to 0.13 M (0.85 ps) and 0.26 M (0.40 ps): that read period lies on the falling edge of the window, and a slot is 14.490 carrier periods long, so the carrier's phase against that edge moves by 3.7 degrees per slot; the held output was taken in the third slot only (inferred, not run apart).
- 12:06:25 to 12:16:28 job first_sets1 (604 s of the card, exit code 0): G3-85, G3-40, G7-85 tuned, frozen, tested. No row lost. No wrong level, no wrong output at scale 1 or 2 in any of the three (result by rows4.py result; second reader check_reader.py the same counts, numbers within 2e-15).
  Smallest margin and F in the tuning rows: G3-85 0.3073, 28.50; G3-40 0.2101, 19.92; G7-85 0.3054, 16.52. Smallest F in the test rows, scale 1 / 2: 28.8 / 13.8; 19.5 / 9.6; 19.3 / 9.7.
- 12:14 place4.py G3-85 G3-40 (processor, 70 s): the four rows give the card's outputs within 6.8e-13. Largest speed at x = -7 nm (over the contact), lowest density at x = 219 nm on either side (20 nm inside the edge of the inner S gate), all in slots with bit 0.
- 12:17 twins4.py: test groups without noise lie outside the bounds of A2 by at most 5e-8 (2e-7 of a margin) in G3-85 random1 and random2, nowhere else. arms_noise4.py: spread of G7-85's tuning rows 0.0185, of its test rows 0.0158; single arms 0.00621 and 0.00601; quotient sum / (sqrt(7) x one arm) 1.125 in 128 slots (chance 0.062), 0.996 and 0.976 in 1,024 slots (chance 0.022): the arms add like independent noise, the tuning rows are high by chance.
- 12:16:30 job first_sets2 (HS-85, G7-40, HS-40, loop4 card, example4 card) waits for the card.
- 12:19 row_check4.py on the three A85 rows that were there: 6.8e-13. Round 2's REPORT.md, section 6: at the working clock the wave of A85 between the bits is 1.1 to 1.3 % (0.85 ps) and 1.0 to 1.2 % (0.40 ps) larger on 214 cells than on 428 and 642.
- 12:23:46 to 12:30:50 job first_sets2 (427 s of the card, exit code 0): HS-85, G7-40, HS-40 tuned, frozen, tested; loop4 on the card (outputs and state the same to the last bit, both arms); example4 on the card (the same digits as on the processor). No row lost.
- 12:31:17 all sets counted (rows4.py result; result3_first.json): 0 wrong levels and 0 wrong outputs in every tuning and test file at scale 1 and 2. All 4,096 seeds different. Freezing again gives the same cut files. check_reader.py: the same counts in all test files, numbers within 1.6e-15.
  Smallest margin, F (tuning; test 1; test 2): G7-40 0.2087, 12.65; 12.93; 6.27. HS-85 at 0.260 0.2887, 35.66; 33.59; 16.95. HS-40 at 0.375 0.2003, 24.87; 24.38; 11.91.
  HS-40 at its nominal clock 0.375: largest speed without noise 0.3603, that is 0.0003 above the limit 0.36 of plan 2 (reported, not used). HS-85 at 0.267: lowest density 0.4452, below 0.45. HS-40 at 0.380: 0.3641 and 0.4475, both outside.
- rows4.py changed after the runs in one place: the twins' largest distance from the bounds is written into result3_first.json (no other number changed).
- 12:31:44 job first_grid (19 s of the card): grid4.py, held bits of the strip arm on 214, 428 and 642 cells (grid4.json). The wave between the bits is 1.8 to 2.0 % larger on 214 cells than carried on to fine cells. At 0.375 the largest speed is 0.3598, 0.3556, 0.3553.
- 12:35:25 place4.py, all sets (place4.json, 20 rows on the processor): values and outputs are the card's within 7e-13. Largest speed always within 11 nm of the middle, bit 0; lowest density of A85 at 219 nm, bit 0; of A85S at the nominal and larger clocks at the end wall, bit 1 after bit 0.
- 12:35:36 row_check4.py, seven stored rows of all sets (row_check4.json): largest difference 6.8e-13.
- 12:35:59 verify4.py: both packages, round 1's folder and round 2's folder first\ as before; no __pycache__.
- 12:36 ROWS3.md written. schema_check4.py: result3_first.json has every key of result_schema3.md for the sets of this part, no NaN.
- 12:38 final_text4.py: last corrections of report_text4.md and HANDOVER3.md (a damaged word "batch4.py" in the hand-over was repaired). batch4.py is a copy of round 2's batch3.py.
- 12:40:02 lost_row4.py (processor, lost_row4.json): a row lost on purpose (clock 1.2, lost 2.7 units after the start of slot 0) gives NaN to the loop's decide in every slot; the other row is as when run alone (4.9e-16). A NaN decodes as level 0. The hand-over had claimed the NaN without a test; it now says what was tested and names r["dead_t"] as the sure sign.
- 12:40 final_text4b.py: second pass of corrections of report_text4.md and HANDOVER3.md.

# Part 2 (second subagent: analogue unit 2.4 = C4, stored state 2.3 = C3)

- 2026-12-24 12:41:22 JST: started (first command). Read so far (2026-12-24 12:44:43): PLAN3.md with A1 to A8, plan3_values.json, result_schema3.md, PLAN2.md, HANDOVER3.md, REPORT.md, notes.md, ROWS3.md; the code arms4.py, cell4.py,
  card4.py, sim4.py, loop4.py, ladder4.py, rows4.py, tests4.py, example4.py, batch4.py, tables4.py, check_reader.py, row_check4.py, verify4.py; model2\common\with_gpu.py; Part V's text, Section 6 and Appendix A.9, and of its
  package recount\recount.py and ha\ha_jobs.py.
- Part V's sequence of b (24 slots): Appendix A.9 says 0 0 1 0 1 1 0 0 0 1 0 1 0 0 1 1 0 1 0 0 0 0 1 0. The package has the same 24 values as -1/+1 in ha\ha_jobs.py (list tog of the job r11x and of acc4). It is the one that
  A6 quotes (001011000101001101000010). It is NOT the reserve sequence of the plan's 2.3 (110100111010001101100101), which is therefore not used.
- How Part V counted its rows (recount.py): reads of the register against the ideal sequence a_(k+1) = a_k XOR b_k from the written start, 24 per row; updates against the register's own read in the slot before, 23 per row.
- New files of this part start with c2_; row files go into the new folder c2_rows, so that part 1's scripts, which list rows\, still see only their own files.

# Part 2, continued (third subagent, same task: C4 and C3; takes over from the one that began at 12:41:22)

- 2026-12-24 17:46:41 JST: started (first command). The PC was restarted at 12:54:45 (LastBootUpTime); the subagent before me was cut off by that.
  What it left: scripts c2_*.py, the tables c2_tables.json (frozen 12:51:40) and c2_tables_strip.json (frozen 12:51:51), their raw rows, and a folder
  c2_dry with made-up numbers. Its last log line is the start of "c2_tables.py zero" at 12:51:53; no c2_cases.json, so that step did not end.
  No python process of this folder was running when I started (noted at 2026-12-24 17:47:04).
- 17:48:45 first form of my report written (REPORT_C2.md; the first subagent's form is kept as c2_report_form_of_1251.md). Read: PLAN3.md, plan3_values.json, result_schema3.md, PLAN2.md, HANDOVER3.md, REPORT.md, ROWS3.md, notes.md, all
  c2_*.py, cell4.py, card4.py, sim4.py, arms4.py, loop4.py, ladder4.py, rows4.py, batch4.py, verify4.py, row_check4.py, model2\common\with_gpu.py.
- 17:49:34 to 17:50:01 c2_dry2.py: the whole chain (tables, cases, Q1 to Q3S, ACC, SER, counts) on a made-up arm, folder c2_dry2 (log c2_dry2.log). It runs through; no number of it is a result.
- 17:49:0x c2_check_tables.py (processor): tables made again from the raw rows differ by at most 3.3e-16; held rows once more on the processor: running.
- 2026-12-24 17:50:45 job first_c2_run1 queued (card held by another job): zeros of the cases, c2_cases.json, Q3 at 0.85 ps, ACC-85, SER-85.

## Readings of the plan (part 2; from the scripts of the first subagent, which I keep; written before any row with noise)

1. Inverse Lambda(x): monotone cubic interpolation (PCHIP of scipy) through the 41 points (u_k, lambda_k). Uncorrected: lambda = (x + 1)/2.
2. v0 is measured with held rows (third slot, no noise) at lambda = Lambda_i(0) for the corrected cases, and at lambda = 1/2 for the uncorrected ones, because there x = 0 means lambda = 1/2. So an uncorrected case has its own v0 and the
   v_unit of the corrected one.
3. A negative weight of B: the table is read at -g_B x_B (uncorrected: lambda = (1 - x_B)/2). Axis, gains and v_unit are those of the positive weight.
4. Reads of a noise scale lie one after the other in slots 1 to 16 of the groups. They are made of repetitions; a repetition holds every point of the grid once in a random order, so the first 8 reads of a point are the first 8 repetitions.
   Two neighbouring slots of a row (slot 0 included) differ in both inputs, so every arm changes its level in every slot. Slots left over in the last group carry further points and are stored but not counted.
5. Q1: every slot draws one of the 20 inputs that differ from the slot before. The same rows without noise run beside them (used for no choice).
6. ACC: an update is the stage's decision at the read of a counted slot (24 per row) against the XOR of the bits held in that slot. The decision of the last slot is made but written nowhere. The decision of slot 0 (which writes a of slot 1)
   is counted apart as "first write". "Reads against the ideal sequence": SUM read in slot k against a_(k+1) of the ideal sequence.
7. SER: sum bits and carries are compared with the true sum of the two words (not with the carry that the register happened to hold); that count is given beside it.
8. The spread of the stage's random number is the spread of the set's tuning rows (A6), one number per set.
- 17:52:06 c2_reader.py (second reader, written from the plan's text, imports nothing of the driver) on the made-up rows of c2_dry2: every count and number the driver's (34 entries of Q3, 36 of Q2, 6 of Q1, 34 loop tests; largest difference 3.8e-15).
  17:52:50 the same with 14 times the noise in the loop rows, 4 times in the analogue rows, and a lost row in every loop file (c2_dry2\big): all the same again, with hundreds of made-up errors to count.
- 17:54:00 c2_check_tables.py ended (c2_check_tables.json): (a) tables from the raw rows: 3.3e-16; (b) 26 held rows on the processor against the card: 9.6e-16; (c) u at lambda 0.25, 0.5, 0.75 of the standard arm = part 1's TC3 to four digits, both
  friction times; (d) 38 held rows at Lambda(x) with x between the points: largest |u - x| 6.2e-6. The frozen tables stand.
- c2_row_check.py (stored rows on the processor), c2_full.py (full result file), c2_report.py (tables of the report) written; no result yet. 2026-12-24 17:55:03 the card job still waits.
- 18:00:55 to 18:08:06 job first_c2_run1 (432 s of the card, exit code 0; log c2_run1.log). 18:01:09 zeros measured (c2_held_x.json: held at Lambda(x) the read is x within 4.8e-6). 18:01:11 c2_cases.json frozen (before the first analogue row).
  18:01:37 to 18:02:37 Q3 at 0.85 ps, four cases. 18:02:47 cut of ACC-85 frozen, 18:05:08 that of SER-85. Test of the loop passed for both (10 rows each, outputs the same to the last bit, also with made-up wrong decisions and with noise). Loop rows and twins of both sets. No row lost.
- 18:06:32 / 18:08:14 counted (c2_analogue.py count, c2_loop.py count; second reader the same):
  Q3 at 0.85 ps, wrong symbols without noise / scale 1 / scale 2: w 0.7 corrected 0 of 25 / 1 of 1000 (first 8: 0 of 200) / 2 of 200; w 0.7 uncorrected 4 / 156 (33) / 28; w 0.5 corrected 0 / 0 (0) / 0; w 0.5 uncorrected 0 / 10 (2) / 10.
  ACC-85: 0 wrong updates, 0 wrong reads in all rows (768 toggle and 384 hold slots per scale and s_stage, 384 slots of the long hold per scale). SER-85: 0 wrong of 1,024 sum bits, 1,024 carries, 128 words per scale and s_stage.
- In w 0.5 uncorrected at scale 1 the count is 10 where one noise number for all points would give 23: at the two points next to the threshold ((0, 0.5) and (0.5, 0)) the mean read with noise is 0.007 and 0.011 lower (in units of y; chance 0.003) than the one read without noise.
- 2026-12-24 18:08:31 job first_c2_run2 is queued: Q3 at 0.40 ps, Q2 at both friction times, ACC-40.
- 18:13 c2_row_check.py 85 (c2_row_check_85.json): six stored rows of the card once more on the processor (Q3 widths 1.2088, 0.7912 and 1, scales 1 and 2; a carry row of SER-85, two register rows of ACC-85): largest difference of an output 6.6e-13 (the files hold 12 digits).
- 18:08:38 c2_extra.py (c2_extra.json), first look: noise of an arm x sqrt(W/W0) / scale 0.00636, 0.00637, 0.00643 at the widths 1.2088, 1, 0.7912. Uncorrected cases read with the zero of the corrected case instead of their own: w 0.7 3 / 104 / 18 wrong,
  w 0.5 2 / 80 / 16 (their own zero: 4 / 156 / 28 and 0 / 10 / 10). The plan's reading (own measured zero) stays the count.
- 2026-12-24 18:13:34 c2_loop_cpu.py started on the processor (one group of ACC-85, one of SER-85, with real decisions). The card job first_c2_run2 still waits (card held by the other code since about 18:08).
- 18:17:50 c2_loop_cpu.py (processor, c2_loop_cpu.json): ACC-85 toggle scale 2 s_stage 1 group 3 and SER-85 words scale 1 s_stage 1 group 5 with their real decisions: levels written and decisions as on the card, v within 1.1e-15, outputs within 6.7e-13.
- 18:22:0x job first_c2_run2 got the card. 18:28:14 counted so far: Q3 at 0.40 ps, wrong without noise / scale 1 / scale 2: w 0.7 corrected 0 of 25 / 5 of 1000 (first 8: 2 of 200) / 3 of 200; w 0.7 uncorrected 2 / 67 (13) / 15; w 0.5 corrected 0 / 0 (0) / 2;
  w 0.5 uncorrected 0 / 1 (1) / 6. Q2 at 0.85 ps, right signs, corrected: w 0.7 + 120 of 120 / 959 of 960 / 949; w 0.7 - 120 / 952 / 946; w 0.5 110 of 110 / 880 of 880 / 880. Uncorrected: 117 / 941 / 935; 117 / 936 / 933; 108 / 861 / 862.
  At scale 1 and 0.85 ps every wrong sign of the corrected unit is at the two points with |y| = 0.006.
- 2026-12-24 18:28:26 row check of four more rows (0.40 ps, a negative weight) started on the processor.
- 18:22:08 to 18:32:19 job first_c2_run2 (610 s of the card, exit code 0; log c2_run2.log): Q3 at 0.40 ps, Q2 at both friction times, ACC-40 (cut frozen 18:30:07, test of the loop passed). No row lost. (The line above says "18:22:0x"; the log has 18:22:08.)
- 18:31 c2_row_check.py 40 (c2_row_check_40.json): four more stored rows on the processor, two of 0.40 ps with widths 1.2088 and 0.7912, one without noise, one with a negative weight: largest difference of an output 6.8e-13.
- 18:32:33 counted, second reader the same (24 entries of Q3, 36 of Q2, 29 loop tests): Q2 at 0.40 ps, right signs without noise / 1 / 2, corrected: w 0.7 + 120 of 120 / 951 of 960 / 935; w 0.7 - 120 / 950 / 927; w 0.5 110 of 110 / 880 of 880 / 877.
  Uncorrected: 119 / 943 / 937; 119 / 944 / 938; 110 / 879 / 878. ACC-40: 0 wrong updates and 0 wrong reads in all rows.
- 2026-12-24 18:32:41 job first_c2_run3 queued: SER-40, Q1, grid of 9 x 9, Q3 on A85S. That is the last planned one.
- 18:52:53 job first_c2_run3 ended (370 s of the card, exit code 0; log c2_run3.log): SER-40, Q1, grid of 9 x 9, Q3 on A85S. No row lost. ALL PLANNED RUNS ARE DONE. The card was held four times by this part's jobs with the first subagent's (c2_tables): the later three took 432 + 610 + 370 s.
- 18:53:40 all counted (c2_analogue.json, c2_loops.json); second reader (c2_reader.json) the same in all 34 entries of Q3, 36 of Q2, 6 of Q1, 34 loop tests, numbers within 7.8e-16.
  SER-40: 0 wrong of 1,024 sum bits, 1,024 carries, 128 words per scale and s_stage. Grid of 9 x 9 corrected: 0.85 ps 0 of 81 / 4 of 324; 0.40 ps 0 of 81 / 7 of 324. Q3 on A85S, w 0.7 corrected: 0.85 ps 0 of 25 / 3 of 1000 (first 8: 0) / 3 of 200;
  0.40 ps 0 of 25 / 7 of 1000 (0) / 6 of 200. Q1 width / shift: 0.85 ps 0.02098 / -0.00297 (scale 1), 0.04076 / -0.00676 (scale 2); 0.40 ps 0.02967 / -0.00202, 0.05721 / -0.00686; without noise 0.00092 / -0.00033 and 0.00107 / -0.00023.
- 2026-12-24 18:53:52 c2_row_check.py last is running on the processor (five rows: strip read, Q1, 9 x 9, SER-40).
- 18:53:54 c2_result3_first.json written (the full result file: part 1's eight sets unchanged, ACC and SER, analogue part; every key of the schema is there). 18:53:5x c2_ROWS3.md, REPORT_C2.md, c2_verify.py: all as it should be (42 row files, 7 frozen files, 7,332 different seeds, order
  of freezing and running).
- 18:54 Q1: the noise lowers the mean output by 0.0028(5) M at 0.85 ps and 0.0018(6) M at 0.40 ps at scale 1 (0.0065(12) and 0.0062(17) at scale 2); no dependence on x beyond chance (chi2 17.8, 24.0, 16.9, 17.7 for 20). With this shift the count that was off
  (w 0.5 uncorrected, 0.85 ps, scale 1) has an expectation of about 17 in place of 23; 10 were counted.
- 18:57 c2_row_check.py last (c2_row_check_last.json): five more rows on the processor (A85S at both friction times, Q1, 9 x 9, SER-40): 6.8e-13. In all 15 rows, largest 6.8e-13.
- 18:58:14 verify4.py: both packages, round 1's folder and round 2's folder first\ as before; no __pycache__.
- 2026-12-24 18:58:31 the numbers of the report's prose were made again from the files and corrected in three places.

## Seeds of part 2 (written into these notes at 2026-12-24 18:59:15, after the runs; before the runs they stood only in the head of c2_common.py, 12:46:43; not changed since)

Row with noise (Philox, key = seed): 8,000,000,000 + 100,000,000 part + 50,000,000 (if 0.40 ps) + 1,000,000 case + 200,000 scale + 10 group + arm.  part: Q1 1, Q2 2, Q3 3, Q3n (9 x 9) 4, Q3S 5, ACC 6, SER 7, tests 9.
  case: Q2 w0.7p_cor 0, w0.7p_unc 1, w0.7m_cor 2, w0.7m_unc 3, w0.5p_cor 4, w0.5p_unc 5; Q3 w0.7_cor 0, w0.7_unc 1, w0.5_cor 2, w0.5_unc 3; loops: tuning 0, toggle or words with s_stage 0 1, with s_stage 1 2, hold with s_stage 0 3, with s_stage 1 4, hold of 96 slots 5.
Order of the points, bits, words, the stage's numbers: numpy.random.default_rng(the same + 1,000,000,000 with arm = 0).  Tuning bits: rng.integers(0, 2, (arms, 17)) with scale 0; words: rng.integers(0, 2, (2, 2, 8)) = [word][operand][bit, lowest first]; the stage's numbers: rng.standard_normal(slots), drawn after the words.

- 18:59:53 everything counted and compared once more after the last change of the texts; c2_result3_first.json (full result file, SHA-256 aadc9704...6c494e) and c2_ROWS3.md written for the last time. 18:59:57 c2_verify.py and 18:59:58 verify4.py: all as it should be.
- 2026-12-24 19:00:09 last build of REPORT_C2.md. Nothing of the task's list is open. No process of mine is running.
- 2026-12-24 19:00:33 corrections of times that I had typed without reading them: c2_loop_cpu.py ended at 18:18:03 (not 18:17:50); c2_check_tables.py was started after 17:49:32, the time of its file (not "17:49:0x"); job first_c2_run2 got the card at 18:22:08 (not "18:22:0x");
  c2_row_check_40.json is of 18:30:39 (not 18:31). REPORT_C2.md built again after this.
