# Notes of the recount of round 3, first code

- 2026-12-24 19:01:30 JST: start. The folder did not exist, so nobody worked here before me.
- (between 19:01:30 and 19:03:39 JST) read PLAN3.md, plan3_values.json, result_schema3.md, PLAN2.md, ROWS3.md, c2_ROWS3.md, Part VI Appendix C in full.
- (the same minutes) a search for the word "seed" in first\notes.md (a file that the brief does not forbid) also showed me two lines of the
  driver: "all sets counted ... 0 wrong levels and 0 wrong outputs in every tuning and test file at scale 1 and 2" (part 1) and that all seeds
  are different. So for part 1 I am not fully blind. I open first\notes.md no more before step 3.
- 19:03:47 JST: corrected: the two lines above first said 19:06, a guess of mine. The clock said 19:03:39 after them. From here on every time is read from the clock.
- 2026-12-24 19:08:37 JST: reader3.py and recount3.py run on all files (recount3_try1.json, .txt). REPORT.md, first form, written. Printing the head of the loop files also showed me the axis and thresholds that the stage used (job.stage).
- 2026-12-24 19:11:18 JST: recount3_first.json frozen (written 19:10:57, SHA-256 460e6a00347122d7b7db190c47d46cf641019a8b66257261d41ff3e03650bbba), hash in REPORT.md. test_reader3.py 20 of 20; reader_plain3.py 0 differences.
- 2026-12-24 19:13:59 JST: driver's result files opened for the first time at 19:11:18 (after the hash of my recount stood in REPORT.md at 19:11:18; the line in REPORT.md was
  written by the command before). result3_first.json 09f39d30..., c2_result3_first.json aadc9704....
- compare3.py: 4,897 exact things (counts, words, yes/no) 0 different; 6,393 other numbers, 0 different by more than 1e-9; largest difference 4.6e-10 (the one fit of Q1).
  coverage3.py: only labels and 5 extra kinds of numbers of the driver not touched yet -> compare3b.py.
- 2026-12-24 19:14:48 JST: compare3b.py: the driver's extra analogue numbers. A first form had a slip of mine in the expected wrong reads (22 false differences); repaired. The sequence of 24 bits stands in Part V's text, Appendix A.9 (part5.md, line 634), and is the one the driver used.
- 2026-12-24 19:16:56 JST: check_rows3.py: 68 row files, 17,829 arm rows (11,428 with noise, all seeds different), 270,684 values looked at, 0 wrong. Next: rows run again on the processor (driver's module, inputs from the plan), then with a program of my own, then the noise at rest.
- 2026-12-24 19:18:09 JST: rerun3.py short 0 2 and short 1 2 started in the background (318 rows from all 68 files, first 5 slots, driver's processor module, inputs typed from the plan, seeds and levels from the rows). Logs rerun3_short_0.log, rerun3_short_1.log; data rerun3_short_0.json, rerun3_short_1.json.
- 2026-12-24 19:18:50 JST: read the driver's REPORT.md and REPORT_C2.md in full (after my numbers were frozen and compared). Points to use in my report: the driver names the same
  readings (zero of the uncorrected cases, updates of the counted slots, h_ref of the strip read = rest density); HS-40's nominal clock 0.375 has a speed of 0.3603 without
  noise (limit 0.36, reported only); widths typed 1.2088 / 0.7912, rule gives 1.208712 / 0.791288.
- 2026-12-24 19:22:17 JST: own3.py (my own program, from own2.py of round 2's recount; new: width, levels between the bits, strip) and own3_nf.py written. A first try of 30 s on two rows
  (19:20:16 to 19:20:46) ran beside my two heavy runs: a third processor job for half a minute (rule 5). Result: stored rows within 0.85 %.
- every_row3.py (light): A. all 5,761 noise-free rows with bits agree with each other within 1.4e-12 for the same slot and the same last four bits. B. 640 noise-free rows with
  levels between the bits lie within 0.0086 M of the held tables of their own width. C. 11,428 rows with noise: no mean deviation above 3.4 standard errors; rms of a row
  over the expected one 0.60 to 1.48 (standard deviation 0.128). To do: run the most unusual rows again exactly.
- 2026-12-24 19:28:09 JST: rerun3 short 0 and 1 ended at 19:27:53: 318 rows (all 68 files; every kind, clock, noise scale, width) run again on the processor with inputs typed from the plan: largest
  difference of an output 7.00e-13. tables3.py: 4,531 printed numbers of the driver's two reports, 0 wrong. pairs3.py: no two rows share their noise (largest correlation 0.85, chance 0.82).
  verdict3.py: first table of the report (verdict3.md), 40 lines, 40 confirmed.
- started: rerun3.py list (83 most unusual rows) and own3_nf.py cases A85S 214.
- 2026-12-24 19:34:35 JST: rerun3 list ended 19:34:24: 83 unusual rows, largest difference 7.00e-13 (so 401 rows repeated exactly). Started rerun3.py wrong as process 8576. own3_nf.py A85S 214 still runs (22 cases, about 64 s each).
- 2026-12-24 19:36:04 JST: rerun3 wrong stopped at 19:35:53 after the first table (a slip of mine: levels not cut to 3 slots); repaired and started again as process 3352, log rerun3_wrong2.log. own3_noise.py written.
- 2026-12-24 19:42:48 JST: rerun3 wrong ended 19:42:08 (rerun3_wrong2.log): plan's inputs 3e-13 to 6e-13; the smallest wrong input tried moves an output by 3e-5 (smoothing 14.5 nm) or 6e-5 (noise 1 % larger). Two lanes started (queue3.py): lane 1 (process 6644): noise_rest3, rerun3 long 17, 25, 97; lane 2 (process 6868) waits for own3_nf A85S 214 (process 19364), then own3_nf A85 214, own3_noise A85S, own3_nf A85S 428.
- 2026-12-24 19:47:51 JST: noise_rest3 and noise3 done: stored noise over my value at rest (42.864, clock on, levels between the bits) 0.946, 0.947, 0.944 for W/W0 1, 1.2088, 0.7912 at 0.85 ps and
  0.937, 0.945, 0.938 at 0.40 ps; scale 2 over scale 1: 2.008, 1.990 (A85). cuts3.py: the driver's ten cut files hold my axes, thresholds and spreads to the last bit.
- tables3b.py: four more printed tables. "Q1 by parts of x" (REPORT_C2, 5.4) uses weights (reads over variance per x) that its caption does not name; with them its 80 numbers are right; the
  plain means differ by up to 0.0008, less than the chance. Closest points 108, 25 reads 250, printed misses 188: all right. Noise of single arms (5.5): 20 lines equal by eye.
- end3.py written (end checks, to be run last).
- 2026-12-24 19:53:23 JST: rerun3 long 17 ended 19:51:48: 34 rows over all 17 slots, largest difference 6.93e-13. own3_nf A85S 214 ended 19:52:38: stored rows within 0.79 % (0.85 ps) and 0.54 % (0.40 ps) at 42.864. Order of lane 2 changed: I stopped my own queue manager (process 7532; its running job own3_nf A85 214, process 12468, goes on) and started lane 2b (process 16532): own3_grid 214,428,642, then own3_noise A85S. The job own3_nf A85S 428 is dropped.
- 2026-12-24 19:55:20 JST: rerun3 long 25 ended 19:54:44: 6 rows over all 25 slots, largest difference 6.64e-13. schema3.py: no NaN or Infinity in 76 files; no key of the schema missing. REPORT.md renewed.
- 2026-12-24 19:56:24 JST: coverage3b.py: place by place, only labels are not compared; compare3b.py now also compares Q1's speed, density, axis and lost rows: 372 compared, 0 different. 399 different rows repeated exactly (325 with noise). REPORT.md renewed.
- 2026-12-24 20:05:04 JST: rerun3 long 97 ended 20:02:31: 4 rows over all 97 slots, largest difference 7.02e-13. own3_nf A85 214 ended 20:04:25: stored rows within 0.79 % and 0.56 % at 42.864. Own queue manager 2b stopped (its job own3_grid goes on), own3_noise A85S started as process 7024.
- 2026-12-24 20:06:36 JST: memory of the last level (noise-free analogue rows less the table of held levels, along the axis, corrected): 0.0083 / 0.0034 / 0.0008 M for W/W0 1.2088 / 1 / 0.7912 at 0.40 ps, 0.0075 / 0.0032 / 0.0008 at 0.85 ps; goes as exp(-10 g_c).
- 2026-12-24 20:24:51 JST: own3_noise A85S ended 20:21:13 (160 slots per case, agrees with the stored noise within chance). rerun3_held.py: held rows of the tables and of the zeros run again, see rerun3_held.log.
- 2026-12-24 20:29:25 JST: rerun3_held: 110 held rows and zeros, largest difference 9.6e-16. own3_grid ended 20:29:09: strip arm on fine cells 0.5686 and 0.3951 (driver 0.5686, 0.3951), A85 0.6085 and 0.4168 (round 2: 0.6087, 0.4168); widths: wide over narrow 1.0375/1.0294 mine, 1.0374/1.0293 stored. Now the end checks and the final form of REPORT.md.
- 2026-12-24 20:30:13 JST: end checks good (end3.log), REPORT.md in its final form. All 40 lines of the verdict table confirmed. No process of mine is running.
