# Notes, lane B (Part VI's second code), model work of Part VII, round 3, stage C part 1

Subagent "second" of round 3 (Claude Opus 5.6). Times are JST, read from the PC's clock.

## Log

- 11:01:22 start (24 December 2026). The folder model3\second did not exist; I made it. Nobody worked here before.
- 11:01:36 read so far: PLAN3.md (with the amendments A1 to A8), plan3_values.json, result_schema3.md, PLAN2.md, model2\second (HANDOVER.md, ROWS.md, notes.md, REPORT.md). Nothing run yet.
- 11:04 read Part V, Section 6.1 and Appendix A.9 (program bit): mode 1 = P alternates every slot, (a, b) changes every second slot; mode 2 = P switches every 4 slots, (a, b) changes every slot. "Alternates", so p is not random; a and b are drawn at random here (PLAN3.md 2: bits random unless said).
- 11:05 make4.py: makes cell4.py, cell4_gpu.py, lin4.py from round 2's cell3.py, cell3_gpu.py, lin3.py; one replacement per change. 11:08 scratch\compile_check.py: with no strip the machine code of the kernel is byte for byte that of round 2 (75,056 bytes, law G, 518 cells).
- 11:05 scratch\ref_check.py: the bit of a slot and the two bits before it fix the noise-free output only to 0.0008 (0.85 ps) and 0.0005 (0.40 ps), because the slot is 14.49 carrier periods long, so the clock's phase in the slot differs from slot to slot. So the noise-free value of a test slot needs the slot number too: see "reference rows" below.
- 11:09:24 TC1 done (tc1.py, c0.json, logs\tc1.md): the ladder read has no wrong output on round 2's 2 x 2 x 1,024 test slots; its smallest margin is 0.17 % (0.85 ps) and 0.14 % (0.40 ps) below the smaller margin of Part VI's read at the same read end 42.864. Part VI's read worked out again by tc1.py repeats round 2's result file exactly.

## Seeds and bits (written 11:09:45, before any row with noise of this round was run)

One generator seed per arm row:

    seed = 7,000,000,000 + 10,000,000 x S + 1,000,000 x K + 100,000 x C + 10 x group + arm
    S (set): G3-85 0, G3-40 1, G7-85 2, G7-40 3, HS-85 4, HS-40 5
    K (kind of row): 0 tuning (noise scale 1), 1 random bits scale 1, 2 random bits scale 2, 3 program mode 1 scale 1, 4 program mode 1 scale 2, 5 program mode 2 scale 1, 6 program mode 2 scale 2
    C (index of the clock in the set's list: G sets 0; HS sets 0, 1, 2), group 0 to 63, arm 0 to 6 (a, b, p or a ... g)

- Noise: numpy.random.default_rng(seed) gives the first states of the program's generator (one per lane), as in round 2.
- Bits: numpy.random.default_rng([seed, 3]), a stream of its own from the same seed. Random rows and tuning rows: integers(0, 2, 17), slot 0 included. The noise-free tuning row has the bits of the noisy tuning row with the same group and arm.
- Program mode 1: a and b: integers(0, 2, 9), the first for slot 0, then one for the slots (1,2), (3,4) ... (15,16). p: s = integers(0, 2); p in slot k is (s + k) mod 2. So p changes at the start of every slot, 16 first slots per row, and every input set meets both programs.
- Program mode 2: a and b random in every slot. p: s as above; p = s in slots 1 to 4 and 9 to 12, 1 - s in slot 0, 5 to 8 and 13 to 16. So p changes at the slots 1, 5, 9, 13: 4 first slots per row.
- Seeds of tests: 6,900,000,000 + number.
- Second subagent (sets of 2.3 and 2.4): S = 6 and above are free.

## Reference rows (an addition of mine, not in the plan; used only for spread and F of the test rows)

For every arm type, friction time and clock 8 noise-free rows with the bits D[(k + s) mod 8], D = 0 0 0 1 0 1 1 1, s = 0 ... 7: in every slot k all 8 combinations of (bit two slots before, bit before, bit) occur once. They give the noise-free output of a single arm for every slot number and bit history, so the noise-free v of every test slot. No count uses them.
- 11:13:05 written: read4.py (counts), drive4.py (sets G3, G7, HS), tests4.py (TC2 to TC5). drive4.py check: 4,352 arm rows and 32 reference rows planned; 4,096 seeds, all different, none of them among the 3,616 seeds of round 2's stored rows (5,000,000,000 to 5,221,000,631).
- TC4, noise at rest: the five cases (standard arm; the two widths with the standard g_c; the two widths with their own g_c) use the same 34 seeds per bit and friction time on purpose, so that the ratios hold little chance. Seeds 6,900,001,000 to 6,900,004,033. TC5 card against processor: 6,900,000,001 to 4.
- 11:12:55 background jobs started: tests4.py cpu (processor), tests4.py linear (processor), tests4.py run short (card, tag second_tc_1).
- 11:13:40 card job second_tc_1 ended (46 s): TC2, TC3, outputs of TC4, card's side of TC5. 11:16:24 processor's side of TC5; card and processor agree to 1.0e-14. 11:19 linear answers done; TC5's weak clock: same first-order grid error as round 2's wall read.
- 11:14:11 card job second_g385_1 began: reference rows, tuning, frozen thresholds (11:15:29, rows\choice_G3-85.json), test rows of G3-85.
- 11:20:04 report refreshed (make_report.py puts it together from report_text.md, report_parts.md and the tables in logs\).
- 11:23:59 second_g385_1 ended (588 s, exit code 0). G3-85: no wrong level, MAJ, SUM, CARRY, AND, OR in 2,048 slots at scale 1 and 2,048 at scale 2, no row lost; smallest F 28.94 (tuning). scratch\recheck.py (plain loops, own reader) finds the same counts, thresholds, margins, spread.
- 11:24 card job second_tc4_g340_1 started (waits for the card): tests4.py run noise, drive4.py go 480 tune/freeze/test G3-40, loop4.py (jobs4.py runs them one after the other in one hold).
- 11:28:56 TC4's noise done (680 rows, 10 slots, 266 s): strength alone sqrt(W0/W) within 0.08 %, the other g_c changes the noise by less than 0.2 %. TC1 to TC5 are complete.
- 11:25 read4.Data takes the weights W_i/W0 of the read from the rows (all 1 in this part's sets); scratch\weights_check.py: sum with weights right to 2e-16, slots after a loss are left out.
- 11:36:06 second_tc4_g340_1 ended (696 s, exit code 0): TC4's noise, tuning and 544 of 768 test rows of G3-40 (thresholds frozen 11:29:38), test of loop4.py: loop and plain run the same to the last digit (32 rows, 6 slots).
- 11:36:19 card job second_g340_g785 started: rest of G3-40, then G7-85.
- 11:39:16 last test rows of G3-40 stored. G3-40: no wrong level, MAJ, SUM, CARRY, AND, OR in 2,048 slots at scale 1 and 2,048 at scale 2, no row lost; F of the test rows 20.5 (random, scale 1); the tuning rows give 17.6 (128 slots; noise of a single arm in them 0.00652 against 0.00594 in the test rows, 2.7 deviations: chance).
- One row of G3-40 at scale 2 (program mode 2, group 16, arm a, seed 7,016,000,160) came down to a density of 0.0044 in slot 8 and went on; not lost. Next lowest: 0.163, 0.207, 0.216.
- scratch\spread_check.py: spread of a set = sqrt(n) x spread of one arm within chance, noise of following slots not correlated.
- 11:50:26 second_g340_g785 ended (828 s, exit code 0). G7-85 (thresholds frozen 11:40:30): no wrong level and no wrong bit in 1,024 slots at scale 1 and 1,024 at scale 2, no row lost; smallest F 18.46 (tuning), 18.60 (test rows, scale 1), 8.77 (scale 2); level 7 did not occur in the noise-free tuning groups (so no margins by the rule of 1.1). recheck.py: the same counts.
- 11:50:31 card job second_g740_hs85 started: G7-40, tuning of HS-85.
- 12:06:23 second_g740_hs85 ended (739 s, exit code 0). G7-40: no wrong level and no wrong bit in 1,024 slots at scale 1 and 1,024 at scale 2, no row lost; smallest F 12.87 (tuning), 13.05 (test rows, scale 1), 6.31 (scale 2). HS-85 tuned at 0.236, 0.260, 0.267 (frozen 12:06:23): smallest margins 0.2707, 0.2853, 0.2890, F 31.99, 31.89, 35.15.
- 12:06:26 card job second_hs started: test rows of HS-85, tuning, thresholds and test rows of HS-40.
- scratch\hs_wall.py: the same tuning rows read at the wall have margins 1.1 % larger than the strip read.
- 12:23:41 second_hs ended (431 s, exit code 0). HS-85 and HS-40: no wrong SUM, CARRY, OR or level in 1,024 slots at scale 1 and 1,024 at scale 2 each, no row lost. HS-40 frozen 12:20:42 (smallest margins 0.1848, 0.1977, 0.1993 at 0.338, 0.375, 0.380).
- 12:23:53 result3_second.json with all 8 sets. 12:24 recheck.py: 0 differences; rows_check.py: no fault. 12:24:56 closing checks: packages unchanged, nothing new in round 1's and round 2's folders.
- 12:25 scratch\mean_shift.py: the noise moves the mean output of an arm (second order in the noise); small beside the margins, but it adds up over the arms.
- 12:26:24 report complete in a first full form.
- 12:27:05 result3_second.json written again: for HS-85 and HS-40 it now holds the wrong outputs at every tuning clock and whether the limits of rule 1.6 (speed, density, lost rows) are met there. Counts, thresholds, margins and F are unchanged (recheck.py: 0 differences).
- After that: scratch\text_check.py and scratch\slot_check.py check single statements of the report. The slot number alone moves the noise-free output of an arm by up to 0.0007 (0.0005 on the read axis); the two bits before it by up to 0.0005 (logs\slot_check.md).
- 12:28:26 last closing checks (logs\closing.txt) and last build of REPORT.md follow. No process of mine is running.
- 12:29:14 scratch\schema_check.py: result3_second.json holds every key of result_schema3.md. ROWS3.md: a warning for the blind recount added. Then the last closing checks and the last build of REPORT.md. End of this part.

# Part 2 (stage C part 2: sets of PLAN3.md 2.4 and 2.3), started 12:29:46 (24 December 2026)

Subagent "second, part 2" of round 3 (Claude Opus 5.6). Files of part 1 are not changed, except this file, which goes on below this line. New files have names that start with c2_.

- 12:30:07 read so far: PLAN3.md with A1 to A8, plan3_values.json, result_schema3.md, HANDOVER3.md, REPORT.md, ROWS3.md, PLAN2.md, arms4.py, ladder.py, read4.py, loop4.py, drive4.py, with_gpu.py. No process of part 1 is running (its last file is of 12:29:15).
- 12:32:39 Part V's sequence for b found in Part V's text (Appendix A.9, line 634) and in its package (ha\ha_jobs.py line 213; ha\r11_jobs\r11_acc_x0.95_s32.json, 65 rows): 001011000101001101000010, the one of amendment A6. First form of REPORT_C2.md written.
- 12:33:32 to 12:34:15 card job second_c2_tables (43 s): 246 held rows of A85 and 164 of A85S (41 levels, 3 slots; rows\c2_table_A85_01.json, rows\c2_table_A85S_01.json). u rises with lambda at every step in all ten tables. The 18 held rows that part 1 had run for TC3 to TC5 come out again without any difference.
- 12:34:31 **tables frozen**: c2_tables.json (six, A85) SHA-256 e72a16be5aaba3b161cb806c16befc91c5300de822626484481bf9792d44c364; c2_tables_A85S.json (four, for Q3 on A85S) SHA-256 605ebcad46b533d6517884e8c136c02eb6c210bb4de100e4709dfb30bd61fdd2. Written into REPORT_C2.md at 12:34:51, before any analogue row.

## Seeds, order of the points, stage's random numbers (written 12:34:51, before any row with noise of part 2)

One generator seed per arm row, the formula of part 1 with new set numbers:

    seed = 7,000,000,000 + 10,000,000 x S + 1,000,000 x K + 100,000 x C + 10 x group + arm
    S (set): ACC-85 6, ACC-40 7, SER-85 8, SER-40 9, Q1-85 10, Q1-40 11, Q2-85 12, Q2-40 13, Q3-85 14, Q3-40 15, Q3G-85 (grid of 9 x 9) 16, Q3G-40 17, Q3S-85 (A85S) 18, Q3S-40 19
    analogue sets: K = noise scale (1, 2; 0 for the order of the points of the rows without noise), C = 2 x case + variant; case: Q2 0 = w 0.7 both weights positive, 1 = w 0.7 weight of B negative, 2 = w 0.5; Q3 0 = w 0.7, 1 = w 0.5; variant 0 corrected, 1 uncorrected; Q1, Q3G, Q3S: C = 0
    ACC: K 0 tuning; 1 to 4 toggle rows: 1 + 2 x (scale - 1) + s_stage; 5 to 8 hold rows: the same + 4; 9 hold of 96 slots with C = scale - 1
    SER: K 0 tuning; 1 to 4: 1 + 2 x (scale - 1) + s_stage
    arm: 0, 1, 2 (A, B; a, b; a, b, c)

- Noise: default_rng(seed) gives the first states of the program's generator, as before. Bits of the tuning rows: default_rng([seed, 3]).integers(0, 2, 17). Words of SER (arms a and b): default_rng([seed, 3]).integers(0, 2, 16) for the slots 1 to 16.
- Order of the points (Q2, Q3): one generator per set, K and C: default_rng([seed of group 0 and arm 0, 4]). Q1: default_rng([seed, 4]) per row; for the noise-free rows of Q1 (an addition) the x of the rows of scale 1.
- Stage: default_rng([seed of the group's arm 0, 5]).standard_normal(number of slots), one number per slot, times s_stage x spread of the set's tuning rows at noise scale 1.
- 12:37:38 written: c2_tables.py, c2_analogue.py (rows of Q1 to Q3), c2_state.py (tuning, thresholds, loops of ACC and SER), c2_go.py (runs steps inside one hold of the card, stores after every part). c2_state.py check: 2,504 arm rows, 2,416 seeds with noise, all different.
- 12:37:38 card job second_c2_1 started: v0 rows, frozen cases, Q3-85, tuning rows of the four sets of 2.3, frozen thresholds, loop test, then ACC-85 and SER-85 as far as 870 s go (log logs\c2_job1.log).

## Readings taken before the rows were run

- v0 is measured with a held row (17 slots, all inputs at x = 0): v of its third slot (slot 2), read end 42.864, the same slot as in the tables. For "uncorrected" v0 is measured with lambda = 1/2, which is x = 0 there.
- A grid is run in passes; each pass is a random order of all points in which neighbours differ in both inputs, so that every arm changes its level at every slot (brief), also from slot 0 to slot 1. Slot 0 is not counted; free slots at the end of the last row get further points, not counted. The first 8 reads of a point are the first 8 passes.
- Q1: x of a slot is drawn at random among the 20 values that differ from the slot before. 8 rows without noise are added (not in the plan).
- ACC: even groups start with a = 1, odd ones with a = 0 (Part V: alternate rows).
- Updates of ACC: the decisions in the counted slots 1 to 24 (the last one has no slot to be written into), and apart the decision in slot 0, which is written into slot 1.
- 12:38:14 **cases frozen** (theta, G, v_unit, g, v0, T, thresholds of Q1, Q2, Q3, Q3S) in c2_cases.json, SHA-256 badd8794fe9fd8a0ebaedb116a469c6e33896868128c32f9b685fc572d8267d9, before any row of a grid. v0 comes from rows\c2_zero_01.json.
- 12:41:11 written: c2_count.py (counts), c2_recheck.py (second count with plain loops, own formulas), c2_ROWS3.md.
- 12:44:08 parts 1 and 2 of Q3-85 stored (544 of 624 arm rows). Q3 at 0.85 ps, w = 0.7, corrected: 0 wrong of 25 without noise, 3 of 1,000 at scale 1 (2 of the first 200), 3 of 200 at scale 2; all misses at the points (+-0.5, 0), y = 0.4183 against T = 0.4615.
- 12:44:27 written: c2_closing.py, c2_make_report.py (puts REPORT_C2.md together from c2_report_text.md and the tables in logs\c2_*.md). REPORT_C2.md refreshed.
- 12:45:15 **Q3-85 complete** (624 arm rows in c2_Q3-85_01, 02, 03.json; no row lost). Wrong symbols without noise / scale 1 / scale 2: w = 0.7 corrected 0 of 25 / 3 of 1,000 (first 8 reads per point: 2 of 200) / 3 of 200; w = 0.7 uncorrected 4 / 153 (31) / 33; w = 0.5 corrected 0 / 0 / 1; w = 0.5 uncorrected 0 / 20 (3) / 5. c2_recheck.py: 0 differences.
- scratch\c2_held_changing.py: reads of changing levels against held levels (no noise): pair at most 0.0072 v_unit. scratch\c2_other_threshold.py (not in the plan): the same reads with thresholds in the middle between the neighbouring grid points.
- 12:46:52 tuning rows of ACC-85, ACC-40, SER-85, SER-40 stored (160 arm rows, no row lost); 12:46:53 **thresholds frozen** (rows\c2_choice_<set>.json, SHA-256 in logs\c2_job1.log): ACC-85 axis 326.0 deg, thresholds -0.1771, 0.4354, margins 0.3055, 0.3048, spread 0.00875, F 34.89, 34.82; ACC-40 318.5 deg, -0.1215, 0.2973, 0.2088, 0.2084, 0.00897, F 23.28, 23.23; SER-85 326.0 deg, -0.4185, 0.1939, 0.8063, margins 0.3053, 0.3046, 0.3040, 0.00945, F 32.31, 32.24, 32.17; SER-40 318.5 deg, -0.2868, 0.1320, 0.5508, margins 0.2087, 0.2083, 0.2078, 0.00984, F 21.21, 21.16, 21.12.
- 12:47:38 and 12:48:09 **loop test passed** (before any row that is counted): noise off, s_stage = 0: 16 arm rows of ACC (25 slots) and 24 of SER (17 slots): the stage wrote the ideal levels, and loop rows and plain rows with the same bits differ by 0.0 in y, speed and density.
- 12:48:09 first loop rows with noise (ACC-85, scale 1, s_stage 0).
- 12:51:26 second_c2_1 ended (829 s, exit code 0). ACC-85 at noise scale 1 stored (toggle and hold, s_stage 0 and 1): no wrong update of 2 x 768 (toggle) and 2 x 384 (hold), no wrong read against the ideal sequence, no row lost. c2_recheck.py: 0 differences; it makes the stage's random numbers again from their seeds and every decision again.
- 12:51:28 card job second_c2_2 started (waits for the card): loop4.py (part 1's loop test again), then c2_go.py 830 with all steps in the order of importance (stored parts are left out).

## Taken over at 17:47:15 (24 December 2026) by a new subagent with the same task (Claude Opus 5.6), rule 14

- 17:46:42 start. The earlier subagent of part 2 was cut off after 12:51:45; the PC was started again at 12:54:45 (Windows, LastBootUpTime), so its waiting job second_c2_2 (process 22260) is gone; it never got the card (logs\c2_job2.log holds only the line that it waits for first_c2_tables). No Python process is running, no gpu.lock.
- State found: tables, cases, thresholds frozen; Q3-85 complete; loop test passed; ACC-85 at noise scale 1 complete. Open: ACC-85 at scale 2 and the hold of 96 slots, SER-85, Q3-40, Q2, ACC-40, SER-40, Q1, grid 9 x 9, Q3 on A85S.
- 17:47:50 card job second_c2_3 has the card: jobs4.py loop4.py (part 1's loop test again, my repeat of a test), then c2_go.py 830 with ACC-85 SER-85 Q3-40 Q2-85 Q2-40 ACC-40 SER-40 Q1-85 Q1-40 Q3G-85 Q3G-40 Q3S-85 Q3S-40 replay (log logs\c2_job3.log).
- 17:48:10 copies of the earlier subagent's report, result file and generated logs as they stood at 12:51 are in scratch\c2_state_1251 (the counting programs write these files anew).
- 17:49:10 (by then) read: PLAN3.md with A1 to A8, plan3_values.json, result_schema3.md, PLAN2.md, HANDOVER3.md, REPORT.md (part 1), ROWS3.md, c2_ROWS3.md, all programs c2_*.py, arms4.py, loop4.py, ladder.py, read4.py. The readings that the earlier subagent wrote down are kept. Part V, Appendix A.9, line 634: the sequence of b is the one of amendment A6 (looked up again).
- 17:48:41 loop4.py's test repeated: 32 rows, largest difference 0.0. 17:49:25 scratch\c2_own_check.py (written from the plan's text, imports no module of this folder): the same counts as c2_result3_second.json for Q3-85 and ACC-85 at scale 1; c2_recheck.py: 0 differences.
- The plan's rule for the widths gives 1.20871 and 0.79129; the plan, its values file and the brief say 1.2088 and 0.7912; the runs use 1.2088 and 0.7912 (G_i takes the real width, so the weights of the corrected variant are exact).
- 17:50:08 REPORT_C2.md built by my own builder (c2_build_report.py from c2_report_text2.md); the earlier text c2_report_text.md and builder stay as they were.
- 17:50:23 and 17:52:02 ACC-85 at scale 2 stored (s_stage 0 and 1; 0 rows lost).
- 17:51:52 scratch\c2_arms_independent.py: the noises of two arms of a group are independent (14 correlations, root mean square 0.94 of chance). Looked at because one read of Q3-85 has both arms far off on the same side (4.7 deviations of the pair, no miss).
- 17:52:37 scratch\c2_rows_check.py: every stored row agrees with the plan and c2_ROWS3.md.
- 18:00:52 second_c2_3 ended (782 s, exit code 0). **ACC-85 complete** (17:54: hold of 96 slots): no wrong update and no wrong read against the ideal sequence in any of its 10 entries (toggle 4 x 768, hold 4 x 384, hold of 96 slots 2 x 384 decisions), no row lost. SER-85: scale 1 (s_stage 0, 1) and scale 2 (s_stage 0) stored: no wrong sum bit, carry or word (3 x 1,024 bits, 3 x 128 words), no row lost.
- 18:01:11 card job second_c2_4 started (waits behind first_c2_run1): c2_repeat.py (stored rows of 12:33 to 12:51 run again), then c2_go.py 800 with SER-85 2:1, Q3-40, Q2-85, ...
- 18:01:16 c2_recheck.py: 0 differences; scratch\c2_own_check.py ACC-85 SER-85: the same counts; scratch\c2_rows_check.py: no fault.
- 18:02:07 closing checks run once as a first pass (c2_closing.py): packages unchanged, nothing new in the frozen folders, part 1's files unchanged.
- 18:08:11 second_c2_4 has the card. 18:09:41 c2_repeat.py: 68 rows of 17 slots, 24 held rows and 8 loop rows that were stored before the restart of the PC come out again to the last stored digit (difference 0.0; logs\c2_repeat.txt); the stage's reads, numbers, decisions and written levels too.
- 18:11:59 **SER-85 complete**: no wrong sum bit, carry or word in 4 x 64 rows (4 x 1,024 bits, 4 x 128 words; scale 1 and 2, s_stage 0 and 1), no row lost.
- 18:19:05 **Q3-40 complete** (624 arm rows, no row lost). Wrong symbols without noise / scale 1 (first 8 reads per point) / scale 2: w = 0.7 corrected 0 of 25 / 4 of 1,000 (3 of 200) / 5 of 200; w = 0.7 uncorrected 2 / 64 (13) / 16; w = 0.5 corrected 0 / 0 (0) / 5; w = 0.5 uncorrected 0 / 3 (0) / 5. c2_count.py, c2_recheck.py and scratch\c2_own_check.py agree (18:20:35).
- 18:22:34 the seven frozen files (tables, cases, four choices) still have the SHA-256 written down when they were frozen.
- 18:32:22 second_c2_5 has the card (Q2-85 goes on). 18:43 Q2-85 corrected complete: wrong signs without noise / scale 1 / scale 2: w = 0.7 both positive 0 of 120 / 6 of 960 (4 of 16 at abs(y) = 0.006) / 14 of 960 (8 of 16); w = 0.7 B negative 0 / 7 (7) / 13 (8); w = 0.5 0 of 110 / 0 of 880 / 0 of 880.
- 18:46:36 **Q2-85 complete** (1,560 arm rows, no row lost). Uncorrected, wrong signs without noise / scale 1 / scale 2: w = 0.7 both positive 3 of 120 / 23 of 960 / 28 of 960; w = 0.7 B negative 3 / 26 / 25; w = 0.5 2 of 110 / 18 of 880 / 19 of 880. Three programs agree.
- 18:46:45 card job second_c2_6 started (waits behind first_c2_run3): Q2-40, ACC-40, SER-40, Q1, grid 9 x 9, A85S, replay.
- 18:52:56 to 19:04:58 card job second_c2_6: 4 x 272 arm rows of Q2-40, no row lost. Corrected complete, wrong signs without noise / scale 1 / scale 2: w = 0.7 both positive 0 of 120 / 14 of 960 (9 of 16 at abs(y) = 0.006) / 24 of 960 (7 of 16); w = 0.7 B negative 0 / 5 (5) / 18 (7); w = 0.5 0 of 110 / 0 of 880 / 1 of 880. Three programs agree (19:05:29).
- 19:05:16 card job second_c2_7 started: rest of Q2-40, ACC-40.
- 19:10:51 **Q2-40 complete** (1,560 arm rows, no row lost). Uncorrected, wrong signs without noise / scale 1 / scale 2: w = 0.7 both positive 1 of 120 / 17 of 960 / 28 of 960; w = 0.7 B negative 1 / 14 / 18; w = 0.5 0 of 110 / 0 of 880 / 7 of 880. Three programs agree (19:17:43).
- 19:06:11 a statement of the earlier report text was wrong and is corrected in c2_report_text2.md: the largest speed of a held row (0.3609, wide arm, 0.85 ps) stands at lambda = 0.775, not at level 1.
- 19:17:43 ACC-40: toggle and hold rows at both scales counted, no wrong update or read; one row at scale 2 (toggle, s_stage 1) went down to a density of 0.012 and was not lost.
- 19:19:36 **ACC-40 complete**: no wrong update and no wrong read in any of its 10 entries (the same numbers of decisions as ACC-85), no row lost. Lowest densities: 0.012 (toggle, scale 2, s_stage 1, group 6, arm a, seed 7,074,000,060) and 0.064 (hold of 96 slots, scale 2, group 2, arm b, seed 7,079,100,021); both rows went on and were read right.
- 19:19:49 card job second_c2_8 started: SER-40, Q1, grid 9 x 9.
- 19:20:03 scratch\c2_stage_noise.py (not in the plan, no run): from the stored reads, a stage with random numbers of about 10 (0.85 ps) and 7 (0.40 ps) times the spread would still decide less than 1 slot in 1,000 wrongly.
- 19:23:27 the report is split: REPORT_C2.md (results, definitions, details) and c2_REPORT_TABLES.md (long tables), both built by c2_build_report.py from c2_report_text2.md and c2_report_text3.md. c2_final.py makes everything anew from the stored rows; its finishing step (written before any row of Q1 was run) takes the reads with x = 0 out of the additional key wrong_side of the threshold r = 0, because they lie on the threshold.
- 19:29:03 **SER-40 stored completely** (4 x 192 arm rows). 19:31:18 Q1-85 stored (200 rows).
- 19:33:30 **Q1 complete** at both friction times (128 + 64 rows each, and 8 without noise as an addition; no row lost): width (standard deviation of u - x) / shift (mean of u - x) at scale 1 and 2: 0.85 ps 0.0207 / -0.0015 and 0.0425 / -0.0069; 0.40 ps 0.0300 / -0.0021 and 0.0578 / -0.0052. Only three thresholds have three inputs on the slope (all at scale 2); the fits there (0.067; 0.080, 0.066) are wider than the noise, because the rule picks thresholds with a stray read; a fit to all five thresholds together (not in the plan) gives 0.049 and 0.064.
- 19:33:40 ACC and SER: all four sets counted by three programs, no wrong decision (2 x 5,376 and 2 x 4,096 decisions at scales 1 and 2 together).
- 19:34:15 Q3G-85 stored: 0 wrong of 81 without noise, 3 of 324 at scale 1.
- 19:34:43 last card job second_c2_9: Q3G-40, Q3S-85, Q3S-40, replay.
- 19:40:14 second_c2_9 ended (331 s, exit code 0): Q3G-40, Q3S-85, Q3S-40 stored, no row lost; replay test: 62 loop rows with noise (32 of ACC, 30 of SER) run again as plain rows with the levels that the stage wrote: largest difference 0.0. **All rows of the plan are stored.** No process of mine is running on the card.
- 19:40:56 c2_final.py over all rows: c2_count.py, c2_recheck.py (0 differences), scratch\c2_own_check.py, row check, schema check: no fault. New: Q3G-40 0 of 81 / 6 of 324; Q3S-85 (A85S) 0 of 25 / 3 of 1,000 / 1 of 200; Q3S-40 0 / 8 / 7.
- 19:41 scratch\c2_frozen_check.py: 61 row files and 7 frozen files are as the runs wrote them (SHA-256 in the logs), the order in time is right.
- 19:42 c2_ROWS3.md: section 4 added (list of the files; no counts in it).
- 19:44:34 scratch\c2_text_check.py: 80 numbers of the report's text worked out again, all agree.
- Closing checks and the last build of the report follow. No process of mine is running.
- 19:45:36 (by then) read cell4.py (array version of the scheme) and drive4.Reference as well; the report now says exactly what was read. Final closing checks and final build follow; after that nothing in this folder is changed by me.
- 19:46:09 eight times in my own lines above (17:49:10, 18:01:11, 18:11:59, 19:05:16, 19:10:51, 19:19:49, 19:34:43, 19:45:36) are corrected from the outputs and logs of the jobs; I had first written them without reading the clock (wrong by 1 to 84 s; rule 9). End of part 2.
- 19:46:45 scratch\c2_own_compare.py: every line of the third count compared with the result file by program: 98 entries, 0 differences. Last build of the report.
