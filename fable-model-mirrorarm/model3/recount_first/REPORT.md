# Recount of the first code's rows, round 3 (stage C)

Written by the recount subagent (Claude Opus 5.6), 24 December 2026. First form 19:08:37 JST; this form 20:30:13 JST.
Everything here is a check of stored results of a cell model. Nothing was built or measured. Nothing is published.
"Driver" means the two subagents that ran the rows in `..\first`. "Scale" is the noise scale: 1 is thermal noise, 2 is twice its size. "Lost" counts arm rows.
"The plan" is `PLAN3.md` with its amendments A1 to A6.

## 1. The verdict, per set and case

| set or case | what was counted | my numbers | driver's numbers | verdict |
|---|---|---|---|---|
| C0 A85-G-85 | wrong levels / wrong outputs of the slots read, rows lost, at scale 1; at scale 2; smallest margin; smallest F of the tuning and of the random test rows; works | 0 / 0 of 1,024, lost 0; 0 / 0 of 1,024, lost 0; margin 0.3078; F 33.39, 35.69; works: yes | the same | **confirmed** |
| C0 A40-G-40 | the same | 0 / 0 of 1,024, lost 0; 0 / 0 of 1,024, lost 0; margin 0.2105; F 24.22, 25.66; works: yes | the same | **confirmed** |
| HS-85 | the same | 0 / 0 of 1,024, lost 0; 0 / 0 of 1,024, lost 0; margin 0.2887; F 35.66, 33.59; works: yes | the same | **confirmed** |
| HS-40 | the same | 0 / 0 of 1,024, lost 0; 0 / 0 of 1,024, lost 0; margin 0.2003; F 24.87, 24.38; works: yes | the same | **confirmed** |
| G3-85 | the same | 0 / 0 of 2,048, lost 0; 0 / 0 of 2,048, lost 0; margin 0.3073; F 28.50, 30.02; works: yes | the same | **confirmed** |
| G3-40 | the same | 0 / 0 of 2,048, lost 0; 0 / 0 of 2,048, lost 0; margin 0.2101; F 19.92, 19.95; works: yes | the same | **confirmed** |
| G7-85 | the same | 0 / 0 of 1,024, lost 0; 0 / 0 of 1,024, lost 0; margin 0.3054; F 16.52, 19.29; works: yes | the same | **confirmed** |
| G7-40 | the same | 0 / 0 of 1,024, lost 0; 0 / 0 of 1,024, lost 0; margin 0.2087; F 12.65, 12.93; works: yes | the same | **confirmed** |
| G3-85, program bit | wrong AND of the slots with p = 0, wrong OR of those with p = 1, wrong in the first slots after a change | mode 1 scale 1: 0 of 256, 0 of 256, first slots 0 of 512; mode 1 scale 2: 0 of 256, 0 of 256, first slots 0 of 512; mode 2 scale 1: 0 of 256, 0 of 256, first slots 0 of 128; mode 2 scale 2: 0 of 256, 0 of 256, first slots 0 of 128 | the same | **confirmed** |
| G3-40, program bit | the same | mode 1 scale 1: 0 of 256, 0 of 256, first slots 0 of 512; mode 1 scale 2: 0 of 256, 0 of 256, first slots 0 of 512; mode 2 scale 1: 0 of 256, 0 of 256, first slots 0 of 128; mode 2 scale 2: 0 of 256, 0 of 256, first slots 0 of 128 | the same | **confirmed** |
| ACC-85 | wrong updates, reads that differ from the ideal sequence, per noise scale and s_stage | scale 1, s 0: 0 of 1,152, 0 of 1,152; scale 1, s 1: 0 of 1,536, 0 of 1,536; scale 2, s 0: 0 of 1,152, 0 of 1,152; scale 2, s 1: 0 of 1,536, 0 of 1,536; works: yes | the same | **confirmed** |
| ACC-40 | the same | scale 1, s 0: 0 of 1,152, 0 of 1,152; scale 1, s 1: 0 of 1,536, 0 of 1,536; scale 2, s 0: 0 of 1,152, 0 of 1,152; scale 2, s 1: 0 of 1,536, 0 of 1,536; works: yes | the same | **confirmed** |
| SER-85 | wrong sum bits, wrong carries (8 per word), wrong words | scale 1, s 0: 0 of 1,024, 0 of 1,024, 0 of 128; scale 1, s 1: 0 of 1,024, 0 of 1,024, 0 of 128; scale 2, s 0: 0 of 1,024, 0 of 1,024, 0 of 128; scale 2, s 1: 0 of 1,024, 0 of 1,024, 0 of 128; works: yes | the same | **confirmed** |
| SER-40 | the same | scale 1, s 0: 0 of 1,024, 0 of 1,024, 0 of 128; scale 1, s 1: 0 of 1,024, 0 of 1,024, 0 of 128; scale 2, s 0: 0 of 1,024, 0 of 1,024, 0 of 128; scale 2, s 1: 0 of 1,024, 0 of 1,024, 0 of 128; works: yes | the same | **confirmed** |
| Q1, 0.85 ps | reads, width and shift of u - x in M (scale 0: without noise) | scale 0: 3,072 reads, width 0.00092, shift -0.00033; scale 1: 2,048 reads, width 0.02098, shift -0.00297; scale 2: 1,024 reads, width 0.04076, shift -0.00676 | the same | **confirmed** |
| Q1, 0.40 ps | the same | scale 0: 3,072 reads, width 0.00107, shift -0.00023; scale 1: 2,048 reads, width 0.02967, shift -0.00202; scale 2: 1,024 reads, width 0.05721, shift -0.00686 | the same | **confirmed** |
| Q2, 0.85 ps, w 0.7, B +, corrected | right signs without noise; scale 1; scale 2 | 120 of 120 (near zero 2 of 2); 959 of 960 (near zero 15 of 16); 949 of 960 (near zero 10 of 16) | the same | **confirmed** |
| Q2, 0.85 ps, w 0.7, B +, uncorrected | the same | 117 of 120 (near zero 1 of 2); 941 of 960 (near zero 11 of 16); 935 of 960 (near zero 12 of 16) | the same | **confirmed** |
| Q2, 0.85 ps, w 0.7, B -, corrected | the same | 120 of 120 (near zero 2 of 2); 952 of 960 (near zero 8 of 16); 946 of 960 (near zero 9 of 16) | the same | **confirmed** |
| Q2, 0.85 ps, w 0.7, B -, uncorrected | the same | 117 of 120 (near zero 1 of 2); 936 of 960 (near zero 9 of 16); 933 of 960 (near zero 10 of 16) | the same | **confirmed** |
| Q2, 0.85 ps, w 0.5, B +, corrected | the same | 110 of 110; 880 of 880; 880 of 880 | the same | **confirmed** |
| Q2, 0.85 ps, w 0.5, B +, uncorrected | the same | 108 of 110; 861 of 880; 862 of 880 | the same | **confirmed** |
| Q2, 0.40 ps, w 0.7, B +, corrected | the same | 120 of 120 (near zero 2 of 2); 951 of 960 (near zero 9 of 16); 935 of 960 (near zero 7 of 16) | the same | **confirmed** |
| Q2, 0.40 ps, w 0.7, B +, uncorrected | the same | 119 of 120 (near zero 2 of 2); 943 of 960 (near zero 13 of 16); 937 of 960 (near zero 12 of 16) | the same | **confirmed** |
| Q2, 0.40 ps, w 0.7, B -, corrected | the same | 120 of 120 (near zero 2 of 2); 950 of 960 (near zero 10 of 16); 927 of 960 (near zero 9 of 16) | the same | **confirmed** |
| Q2, 0.40 ps, w 0.7, B -, uncorrected | the same | 119 of 120 (near zero 2 of 2); 944 of 960 (near zero 14 of 16); 938 of 960 (near zero 9 of 16) | the same | **confirmed** |
| Q2, 0.40 ps, w 0.5, B +, corrected | the same | 110 of 110; 880 of 880; 877 of 880 | the same | **confirmed** |
| Q2, 0.40 ps, w 0.5, B +, uncorrected | the same | 110 of 110; 879 of 880; 878 of 880 | the same | **confirmed** |
| Q3, 0.85 ps, w 0.7, 5 x 5, corrected | wrong symbols without noise; scale 1; scale 2 | 0 of 25; 1 of 1,000 (first 8: 0 of 200); 2 of 200 | the same | **confirmed** |
| Q3, 0.85 ps, w 0.7, 5 x 5, uncorrected | the same | 4 of 25; 156 of 1,000 (first 8: 33 of 200); 28 of 200 | the same | **confirmed** |
| Q3, 0.85 ps, w 0.5, 5 x 5, corrected | the same | 0 of 25; 0 of 1,000 (first 8: 0 of 200); 0 of 200 | the same | **confirmed** |
| Q3, 0.85 ps, w 0.5, 5 x 5, uncorrected | the same | 0 of 25; 10 of 1,000 (first 8: 2 of 200); 10 of 200 | the same | **confirmed** |
| Q3, 0.40 ps, w 0.7, 5 x 5, corrected | the same | 0 of 25; 5 of 1,000 (first 8: 2 of 200); 3 of 200 | the same | **confirmed** |
| Q3, 0.40 ps, w 0.7, 5 x 5, uncorrected | the same | 2 of 25; 67 of 1,000 (first 8: 13 of 200); 15 of 200 | the same | **confirmed** |
| Q3, 0.40 ps, w 0.5, 5 x 5, corrected | the same | 0 of 25; 0 of 1,000 (first 8: 0 of 200); 2 of 200 | the same | **confirmed** |
| Q3, 0.40 ps, w 0.5, 5 x 5, uncorrected | the same | 0 of 25; 1 of 1,000 (first 8: 1 of 200); 6 of 200 | the same | **confirmed** |
| Q3, 0.85 ps, w 0.7, 9 x 9, corrected | the same | 0 of 81; 4 of 324 | the same | **confirmed** |
| Q3, 0.40 ps, w 0.7, 9 x 9, corrected | the same | 0 of 81; 7 of 324 | the same | **confirmed** |
| Q3 on A85S, 0.85 ps, w 0.7, 5 x 5, corrected | the same | 0 of 25; 3 of 1,000 (first 8: 0 of 200); 3 of 200 | the same | **confirmed** |
| Q3 on A85S, 0.40 ps, w 0.7, 5 x 5, corrected | the same | 0 of 25; 7 of 1,000 (first 8: 0 of 200); 6 of 200 | the same | **confirmed** |

All 40 lines are confirmed. No count differs. "Works" is confirmed for all twelve sets.

## 2. What else the session should know

1. **Nothing in the driver's result files is wrong.** 4,897 counts, words and yes/no entries are equal. 6,393 other numbers differ by at most 4.6e-10 (section 4).
2. **The rows are what their labels say.** I ran 399 of them again on the processor (325 with noise), from every one of the 68 row files, with inputs that I typed from the plan. They come out to
   the last stored digit (largest difference 7e-13; section 5.2). Every other row was tested against these by its output and its noise (section 5.3).
3. **How close the digital sets came to an error.** The lowest right level at scale 1 is 0.726 of a margin (G7-40); at scale 2 it is 0.482 (G7-40), 0.604 (SER-40 with the stage's noise) and 0.657 (G7-85).
4. **What the zeros say.** At scale 1 the new sets hold 17,664 decisions of a level (8,192 test slots, 5,376 updates of ACC, 4,096 slots of SER), none wrong. One set of 1,024 slots
   alone bounds the error rate at 0.3 % (95 %), not lower. F says more than the count.
5. **HS-40 at its nominal clock 0.375 is 0.0003 above the speed limit** of plan 2 without noise (0.3603, limit 0.36), on this grid. The plan reports the limits and does not use them.
6. **Q3 at w = 0.7 counts two points.** On 25 points (A85, corrected, both scales and friction times) 11 symbols are wrong. 9 of them belong to the points (0.5, 0) and (-0.5, 0), which lie 0.043 from a
   threshold. The counts agree with Gaussian noise of the measured size (22.3 expected in the eight corrected cases at scale 1, 27 counted).
7. **What is new in the model of this round is right in the first code**: the strip read, the shorter clock gate, the other widths. On fine cells my own program gives the wave of the strip arm as 0.5686
   (0.85 ps) and 0.3951 (0.40 ps), the same four digits as the driver's (section 5.4). On the cells of the sets the wave, and with it the margins and F, is 1.8 % too large (A85S) and 1.4 to 1.5 % (A85). No count hangs
   on this.
8. The noise of the read is 3 to 11 % smaller while the clock runs than at rest (section 5.5), as in round 2.

## 3. My recount and how it was made (steps 1 and 2)

- Reader: `reader3.py` (SHA-256 `2cf8d08458624e4ed2f4f251c42d369cf2538cf04695e60625c68a1f9dfbcfcd`) and `recount3.py`
  (`4fd3d66e2c1dfd22bee7a8bcbc9d482d29c42e6e2bf10a6ffb5f938c97d4d10f`), written from the plan's text. They share nothing with the driver's readers.
- **`recount3_first.json`**: 314,085 bytes, written 19:10:57 JST, SHA-256 `460e6a00347122d7b7db190c47d46cf641019a8b66257261d41ff3e03650bbba`. The hash stood in this report at
  19:11:18 JST. The driver's result files were opened for the first time after that, in the next command, at 19:11:18 JST.
- What I knew of the driver's results before my count: (1) A search for the seed rule in `first\notes.md` showed me the sentence that part 1 has no wrong output. (2) The head of the loop
  files (`job.stage`) shows the axis and the thresholds that the stage used. So for part 1 I was not fully blind. For Q1 to Q3 I knew nothing.
- All my numbers as tables: `recount3_first.txt`.

| test of my reader | result | passed |
|---|---|---|
| Rule A2, decoding and "lowest right" on a small example worked out by hand | equal | yes |
| Part VI's read on round 2's rows against the numbers of round 2's recount | F 36.27 / 34.79 and 24.84 / 25.66, lowest right 0.804 and 0.735: equal | yes |
| Stored noise made 5, 10 and 15 times larger (G3-85, G7-40, HS-40): does the reader find the errors? | up to 364 wrong levels, always equal to a direct count and close to the Gaussian expectation | yes |
| One label turned over; one row cut short; one stage number changed; one carry turned over | found exactly | yes |
| My inverse of the tables against scipy's PCHIP | 3e-16 | yes |
| A second reader of mine in plain Python (`reader_plain3.py`), written in another form | 498 counts equal, 326 other numbers within 1.6e-13 | yes |

20 of 20 single tests passed (`test_reader3.log`).

## 4. Comparison with the driver (step 3)

Files: `result3_first.json` (SHA-256 `09f39d30dded7d54964d63845360e21680573898e9d5d44358aea45e5ddd17b3`), `c2_result3_first.json`
(`aadc9704c3d5c2e9c71b9b74aad42ccce26eb8a78cf62d2d7f9487693c6c494e`). The second file holds the first one unchanged; I checked that.

- `compare3.py`: 4,897 counts, words and yes/no entries, none different. 6,393 other numbers (axes, thresholds, margins, bounds, spreads, F, lowest right levels, speeds, densities, tables,
  gains, widths, shifts): none different by more than 1e-9. The largest differences: 4.6e-10 and 4.0e-10 in the place and the width of the one fit of Q1 (0.40 ps, scale 2, r = 0), 4.6e-11 in
  F values that round 2 stored with fewer digits. All else is below 5e-13.
- `compare3b.py`: the driver's extra numbers of the analogue unit (noise in y, mean shift by the noise, expected wrong reads, how a missed symbol was read, largest |u - x|, speed and
  density of Q1): 372 compared, none different.
- What was compared where the driver gives more than the schema asks for: my own value was worked out from the rows. Not compared are only labels
  (names, grids, times of freezing); `coverage3b.log` lists the places.
- `schema3.py`: no NaN or Infinity in the driver's 68 row files and 8 other data files; no key that the schema asks for is missing.
- `tables3.py`, `tables3b.py`: the printed tables of `REPORT.md` and `REPORT_C2.md`: 5,009 numbers read by a program and compared after rounding, and 188 missed points with y, count and symbols. None is
  wrong. Not covered: the tables of the driver's own tests (TC2 to TC5, loop test, grid, places of the extremes) and the lists of files.
- **One caption says too little.** The table "Q1 by parts of x" (`REPORT_C2.md`, section 5.4, from `c2_extra.json`) calls its numbers mean and width. They are a mean weighted with reads over variance for each x, and
  the width inside each x. With this rule all its 80 numbers are right. The plain mean and standard deviation are up to 0.0008 M different (for example -0.0067 in place of -0.0059 at 0.85 ps, scale 2,
  x 0.6 to 1.0), which is less than the chance. No count and no number of the result files hangs on it.
- The driver's frozen cut files hold my axes, thresholds and spreads to the last bit, and the hash of the tuning file that I read (`cuts3.log`). The stage of the loops used these numbers.

**Readings of the plan.** Where the plan leaves a choice, the driver took the same one as I did, or gives both:

| point | my reading, and why | other reading | does a count change? |
|---|---|---|---|
| zero of the uncorrected cases of Q2 and Q3 | value with all levels at 1/2. The plan says "with all inputs at x = 0 (measured)", and uncorrected x = 0 means lambda = 1/2 | zero of the corrected case | yes. Q3, w = 0.7, 0.85 ps, scale 1: 156 or 104 wrong of 1,000; w = 0.5: 10 or 80. All cases: driver's section 5.3, confirmed |
| updates of ACC | the decision of every counted slot (24 per row); the last one is decided but not written | the 24 bits really written (decisions of the slots 0 to 23) | no: 0 wrong in both |
| sum bits of SER | against the true sum of the two words | against the levels held | no: 0 wrong in both |
| lowest right with a stage number | distance of v + number, which is what the stage sees | v alone | no count; both are in my file |
| h_ref of the strip read | rest density of the levels | with the tail of the clock's edge under the strip | no count; at most 0.06 % in the mean over the strip (driver's number) |

## 5. The rows themselves (step 4)

### 5.1 Numbers of rows, seeds, bits, inputs, times (`check_rows3.log`)

68 row files, 17,829 arm rows: 11,428 with noise and 6,401 without. 270,684 values looked at. **None differs from the plan.** The plan's values were typed by me, not taken from the files.

- Rows per set, kind, noise scale and s_stage: as planned, in every set. Every analogue point has its planned number of reads, and every repetition holds every point once. The points come in a
  random order, and both inputs change in every slot.
- Seeds: 11,428 rows with noise, 11,428 different seeds, all as the two rules in `ROWS3.md` and `c2_ROWS3.md` say. None lies in the range of round 2 (3.0e9 to 3.9e9). No output of a row with noise
  appears twice. No tuning set holds a row twice.
- The noises of the rows are independent (`pairs3.log`): 65 million pairs of rows, largest correlation 0.85, where chance gives about 0.82; 5 pairs above 0.80, chance 3.
- Labels of every row (friction time, clock, electrodes, contact, exchange, levels of the bits, width, g_c = 0.5279 W0/W): as planned.
- Random bits: share of ones 0.471 to 0.513; the largest deviation is 2.7 standard errors (HS-85, scale 1), one of 36 such tests. Fine.
- Program bit: mode 1 changes p in every slot and holds a and b for two slots; mode 2 changes p every 4 slots. All eight combinations occur.
- ACC: b is Part V's sequence 001011000101001101000010 in all toggle rows and 0 in all hold rows. I found it in Part V's text (Appendix A.9, `part5.md`, line 634) and in its package
  (`ha\ha_jobs.py`, line 183). Half of the rows start with a = 1.
- SER: the levels of a and b are the two words, c is 0 in the slots 0, 1 and 9.
- **Every level that the stage wrote is the decision that the stored read gives** (decision = thresholds below v from y plus the stored random number): 936 groups, no exception. v as stored by
  the stage is v from y within 1.7e-12. The stage's number is s_stage x spread x a normal number exactly.
- The stage's normal numbers: 19,856, mean +0.001 (chance 0.007), standard deviation 0.992 (chance 0.005), fourth moment 3.00; no row of them is used twice.
- **The analogue rows were run with the levels of the frozen tables.** Every stored level is Lambda_i(g_i x) of my own table within 6e-16. The tables were written at 12:51:40 (A85) and 12:51:51 (A85S), the
  zeros and gains at 18:01:11, and the first analogue rows started at 18:01:18. All 26 files name the hash of these tables.
- Thresholds were frozen before use: every cut file is older than the test or loop rows of its set.

### 5.2 Rows run again exactly (`rerun3.py`)

The driver's module makes its random numbers from the seed, the step and the place alone, and it has a version for the processor. I typed the physical input from the plan (clock, friction time, width,
g_c, noise scale, exchange, smoothing, lengths) and took only the seed and the levels of the slots from the row files. A row with noise then comes out the same if, and only if, it was run like that.

| rows | how many | slots | largest difference of an output from the stored one |
|---|---|---|---|
| a sample from every file: every kind, clock, noise scale, width, variant, s_stage | 318 rows from 68 files | first 5 | 7.0e-13 |
| the 83 most unusual rows (lowest and highest noise, largest mean deviation; section 5.3) | 83 | first 5 | 7.0e-13 |
| rows over all their 17 slots | 34 (16 with noise) | 17 | 6.9e-13; largest speed 5e-13, lowest density 5e-13 |
| rows over all their 25 slots | 6 (2 with noise) | 25 | 6.6e-13; largest speed 4e-13, lowest density 5e-13 |
| rows over all their 97 slots | 4 (2 with noise) | 97 | 7.0e-13; largest speed 5e-13, lowest density 3e-13 |
| held rows: 9 of the 41 levels of every table, and all measured zeros (`rerun3_held.log`) | 110 (without noise) | third of 3 | 9.6e-16 (these files hold all digits) |

The files hold 12 digits, so 7e-13 is their rounding. The sample holds loop rows too. I gave them their levels from the start, and they came out the same. So the stage's writing at the stop after the
read did what the plan says: it acted at the edge of the levels and not before.

What 7e-13 means shows the next table (`rerun3_wrong2.log`):

| one wrong input at a time (six rows with noise: widths 1, 1.2088, 0.7912, both reads, scales 1 and 2) | how far an output moves (smallest and largest of the six rows) |
|---|---|
| none: the plan's inputs | 3.4e-13 to 5.9e-13 |
| smoothing length 14.5 nm in place of 15 | 2.7e-5 to 1.2e-4 |
| noise 1 % larger | 6e-5 to 1.6e-4 |
| noise of a width 21 % larger | 5e-4 to 1.5e-3 |
| g_c 1 % larger | 1.6e-4 to 4.4e-4 |
| exchange kappa 0.50 in place of 0.45 | 1.4e-3 to 3.6e-3 |
| clock 0.5 % larger | 2.4e-3 to 3.1e-3 |
| friction time 1 % longer | 2.5e-3 to 4.0e-3 |
| level of one slot off by 0.01 | 4.3e-3 to 7.9e-3 |
| strip 59 nm, or slit 11 nm (A85S) | 3.7e-3 to 4.1e-3 |
| the next seed | 1.6e-2 to 4.6e-2 |

### 5.3 Tests that look at every row (`every_row3.log`)

- 5,761 noise-free rows with bits: the output of a slot can hang only on the slot number and on the bits before it. I laid all rows on top of each other for the same last four bits. All 98,465
  outputs per read end agree within 1.4e-12 (638 of them have no partner with the same slot and bits). So these rows have the same clock, width and friction time as the ones that I ran again.
- 640 noise-free rows with levels between the bits: every output lies within 0.0086 M of the table of held levels of its own width. The tables of two widths are 0.018 M or more apart.
- 11,428 rows with noise against their reference without noise: no row has a mean deviation above 3.4 standard errors. The noise of a single row is 0.60 to 1.48 of the expected one (standard
  deviation 0.128, as chance gives). The rows at the edges of this range were run again exactly (section 5.2).

### 5.4 My own program (`own3.py`, `own3_nf.py`)

`own3.py` shares nothing with the driver: another grid, central differences, Runge-Kutta. It has what is new in round 3: the width, levels between the bits, the clock that ends 70 nm before the end, the
strip read. It proves the equations and not only the settings. Noise-free stored rows, slots 1 to 4, read end 42.864; largest difference in per cent of the size of the output (in brackets the root mean square):

| case | A85, 0.85 ps | A85, 0.40 ps | A85S, 0.85 ps | A85S, 0.40 ps |
|---|---|---|---|---|
| as the plan says | 0.79 (0.56) | 0.56 (0.40) | 0.79 (0.59) | 0.54 (0.45) |
| other friction time | 34.57 (29.39) | 37.91 (30.50) | 36.64 (28.68) | 36.71 (28.73) |
| clock 2 % larger | 2.40 (2.05) | 2.14 (1.93) | 2.29 (1.90) | 1.94 (1.79) |
| contact of the standard arm for every width | 1.83 (0.89) | 1.28 (0.60) | 1.94 (0.88) | 1.10 (0.58) |
| contact g_c the other way round (0.5279 W/W0) | 3.03 (1.37) | 1.93 (0.88) | 3.19 (1.35) | 1.73 (0.79) |
| levels taken as (x + 1)/2 instead of the table | 10.76 (4.35) | 3.83 (1.48) | 12.58 (3.75) | 4.09 (1.18) |
| clock ends 60 nm before the end | - | - | 6.57 (5.08) | 5.97 (5.15) |
| clock ends 80 nm before the end | - | - | 6.29 (5.07) | 6.01 (5.40) |
| mean over the last 50 nm | - | - | 1.02 (0.85) | 0.72 (0.67) |
| clock over the whole arm, wall read (A85) | - | - | 49.39 (38.46) | 48.50 (42.99) |
| wall read of the strip arm | - | - | 1.64 (1.45) | 1.35 (1.27) |

Both programs use cells of 3.6 nm here. The 0.5 to 0.9 % that remain are the errors of the two grids, as in round 2.

The wave between the held bits (|P1 - P0|), third slot, on 214 / 428 / 642 cells and carried on to fine cells (`own3_grid.log`), so that the grids do not hide a difference:

| arm | friction (ps) | W/W0 | my program | carried on | driver, the same three grids (its section 3) | carried on |
|---|---|---|---|---|---|---|
| A85S, strip read | 0.85 | 1 | 0.5847 / 0.5729 / 0.5705 | 0.5686 | 0.5791 / 0.5713 / 0.5698 | 0.5686 |
| A85S, strip read | 0.40 | 1 | 0.4050 / 0.3977 / 0.3963 | 0.3951 | 0.4021 / 0.3969 / 0.3959 | 0.3951 |
| A85, wall read | 0.85 | 1 | 0.6235 / 0.6126 / 0.6103 | 0.6085 | 0.6176 on 214 cells | 0.6087 (round 2's recount) |
| A85, wall read | 0.40 | 1 | 0.4257 / 0.4191 / 0.4178 | 0.4168 | 0.4225 on 214 cells | 0.4168 (round 2's recount) |

The width: wave of the wide arm (1.2088) over that of the narrow one (0.7912): A85 0.85 ps: mine 1.0381, stored 1.0374; A85 0.40 ps: mine 1.0296, stored 1.0293; A85S 0.85 ps: mine 1.0364, stored 1.0356; A85S 0.40 ps: mine 1.0273, stored 1.0269.

### 5.5 The noise against the thermal noise at rest (`noise_rest3.py`, `noise3.py`)

My own linear calculation of the thermal noise of an arm at rest, for each width, level and read. For the standard arm it gives round 2's numbers (0.00648 for bit 0, 0.00596 for bit 1 at 0.85 ps, per quadrature).
Stored rows over it, read end 42.864, clock on, both noise scales, levels between the bits:

| arm | friction (ps) | W/W0 1.0000 | 1.2088 | 0.7912 | scale 2 over scale 1 (2 expected) |
|---|---|---|---|---|---|
| A85 | 0.85 | 0.946 (0.008) | 0.947 (0.009) | 0.944 (0.009) | 2.008 (0.012) |
| A85 | 0.40 | 0.937 (0.008) | 0.945 (0.009) | 0.938 (0.009) | 1.990 (0.012) |
| A85S | 0.85 | 0.90 for bit 0, 0.96 for bit 1 | 0.924 (0.024) | 0.950 (0.032) | 1.971 (0.042) |
| A85S | 0.40 | 0.90 for bit 0, 0.95 for bit 1 | 0.947 (0.024) | 0.891 (0.031) | 2.025 (0.042) |

In brackets the chance. A85S of the standard width was run with bits only, so its two bits stand there.

- **The width is in the noise as the plan says.** The noise goes with sqrt(W0/W) times the small change that the other g_c makes (0.1 % at rest). The three widths agree within 1 % on A85.
- While the clock runs, the noise is smaller than at rest: 0.89 to 0.92 for bit 0 and 0.95 to 0.97 for bit 1 on both arms. Round 2 found the same. On the falling edge of the clock (46.864) it is 0.93 to 0.98.
- The strip read has the noise of the wall read within 0.3 to 1 % at rest.

Rows with noise from my own program, own random numbers, held bits, strip read (`own3_noise_A85S.log`); rms per quadrature at 42.864 over my value at rest, beside the stored rows:

| friction (ps) | bit | my program (chance) | stored rows, scale 1 |
|---|---|---|---|
| 0.85 | 0 | 0.929 (0.067) | 0.912 (0.024) |
| 0.85 | 1 | 0.990 (0.067) | 0.970 (0.026) |
| 0.40 | 0 | 0.931 (0.067) | 0.903 (0.025) |
| 0.40 | 1 | 0.915 (0.067) | 0.947 (0.025) |

## 6. What I would change in the plan, and why

I followed the plan.

1. **The zero of the uncorrected unit** should be named in one sentence. The count hangs on it (section 4). The driver says the same.
2. **Widths of w = 0.7.** The rule gives 1.20871 and 0.79129, the plan prints 1.2088 and 0.7912. All rows use the printed ones. The difference is 0.0001 and has no effect that can be seen.
3. **"Width" of Q1.** It is the standard deviation around the mean, so it leaves the shift out. The root mean square of u - x is 0.02119 and 0.02974 M at scale 1 (0.85 and 0.40 ps). The difference is small.
4. **F from the test rows.** The tuning rows give the spread of a set from 128 slots only (chance 6 %). G7-85 shows it: F 16.5 from the tuning rows, 19.3 from 1,024 test slots. The driver says the same.
5. **Mode 1 of the program bit** changes p in every slot, so every counted slot is a first slot after a change. The count apart says something in mode 2 only (128 slots per file).
6. **A7's 0.007 M** (what a table of held levels misses when the level changes in every slot) belongs to the wide arm, and it is a little more in this code. Along the read axis, corrected cases, noise-free rows:
   up to 0.0083 M for the width 1.2088 (g_c 0.437), 0.0034 M for the standard arm (0.528) and 0.0008 M for the width 0.7912 (0.667). The three values go as exp(-10 g_c), as the charge of the last level
   does when it leaves through the contact (inferred). It is small beside the noise here (0.019 to 0.027 M). For a much wider arm it would not be: at 1.5 W0 the same rule gives about 0.02 M (inferred, not
   run). Weights far from one half would need this said.

## 7. Files of this folder

| file | what | written | SHA-256 |
|---|---|---|---|
| `recount3_first.json` | my recount of all sets (result_schema3.md, "made_by": "recount") | 19:10:57 | `460e6a00347122d7b7db190c47d46cf641019a8b66257261d41ff3e03650bbba` |
| `compare3.json` | largest differences from the driver, per kind of number | 19:55:53 | `971cfb9d81e50c6e7761d56bdc0585b9f56159d56f7dbc7369377548be68e88d` |
| `every_row3.json` | list of the 83 most unusual rows | 19:24:54 | `8593b91dc5161b57aea8c5a46a1972fd3a287c4615e9b47e6f8fb5b1eaed37e9` |
| `rerun3_short_0.json` | sample of rows run again, part 1 | 19:27:53 | `5e7e22ff49f5b1541fb0ea6f6a7ca57bc6604d8fce2204347a9f707770fdf8ba` |
| `rerun3_short_1.json` | the same, part 2 | 19:27:49 | `7e3b7f9c764e8b6bf6082edd841c1d852522c4a7dd3ac5957e25d92d5fd4b6c6` |
| `rerun3_list.json` | the 83 unusual rows run again | 19:34:24 | `8b4ab462905f101de9791b5e7a7d2c91b9c2eeb56980a1473b2908f724f38f51` |
| `rerun3_long_17.json` | rows run again over all 17 slots | 19:51:48 | `dec69655d8e707f53b586295d31c5150f808cd7c84bca349fbc3973ddcfe168e` |
| `rerun3_long_25.json` | rows of 25 slots | 19:54:44 | `83de1155a130d1f48a5bdccc0d55797c124822970660f6e8795b0563e0bb5cd1` |
| `rerun3_long_97.json` | rows of 97 slots | 20:02:31 | `70f28f6d44f2bcf1a46d223e58b626980e3a03c0c05bf5246ecca5da7514943e` |
| `rerun3_held.json` | held rows of the tables and the zeros run again | 20:24:51 | `ec8d21b0e60214f2f91078d6d7bca78e04e15bf1cfa268d4d071bfb57553b14d` |
| `own3_nf_A85_214.json` | my own program against stored rows, A85 | 20:04:25 | `9e742bfe91bfdac5419b60945938f9b277c40e5a7ef31f3f55b458cf8e94097a` |
| `own3_nf_A85S_214.json` | the same, A85S | 19:52:38 | `dbc2b8d31ce14d7e0dc7ec9e2b7e940e8ecff567ecee60be74a916f57ec51617` |
| `own3_grid.json` | held bits on three grids, my own program | 20:29:09 | `d215a2c8fa3921907ec7d6361f429a17e6e85eb8ef9aabb762f2dfc2a0f09e78` |
| `noise_rest3.json` | my linear value of the noise at rest | 19:44:35 | `2bb497617cca0798f67224ba627b33341f32d77bf6504fe4cd7ec68108c9a0e7` |
| `noise3.json` | noise of the stored rows over it | 19:44:58 | `2901b62a37b84008b16bd13b963e65a1f518191e461a4c844c57a687c4e0627c` |
| `own3_noise_A85S.json` | rows with noise from my own program, A85S | 20:21:13 | `bbef3f2203f23a0f0a6b66a0202dbe9d490ecaf4c0940267f648009a1063f0c5` |

Programs with their logs: `reader3.py`, `recount3.py`, `show3.py`, `test_reader3`, `reader_plain3`, `compare3`, `compare3b`, `coverage3`, `tables3`, `tables3b`, `verdict3`, `cuts3`, `schema3`, `check_rows3`, `every_row3`, `pairs3`,
`rerun3` (`rerun3_short_0`, `_1`, `_list`, `_long_*`, `_wrong2`), `rerun3_held`, `own3.py`, `own3_nf`, `own3_grid`, `own3_noise`, `noise_rest3`, `noise3`, `queue3`, `look_layout3.py`, `look_driver.py`, `make_report3.py` with `pieces3.py`, `report_text3.md`,
`verdict3.md`; `notes.md`. `recount3_try1.json` is my first trial; the frozen file differs from it only by an empty "first 8 per point" where a point is read fewer than 8 times. `rerun3_wrong.log` is a run
that stopped on a slip of mine.

## 8. End checks of rule 3

`end3.py`, 20:30:13 JST (`end3.log`): everything as it should be.

- Part VI's package: 601 files in the list, 601 on disk; changed 0, missing 0, new 0.
- Part V's package: 665 files in the list, 665 on disk; changed 0, missing 0, new 0.
- Round 1's folder: 1,900 files, the newest from 24 December 2026, 03:39:11 JST (`RESULT_ROUND1.md`). Later than 03:50 JST: none.
- No `__pycache__` in both packages, round 1's folder, round 2's `first` and `recount_first`, round 3's `first` and this folder.
- The 75 files that I counted from and the driver's two result files still have the hashes of my count. `recount3_first.json` still has the hash of section 3: yes.

## Not done

- 17,430 of the 17,829 rows were not run again. For them the proof is their label, their output and their noise (sections 5.1, 5.3, 5.5), and that they were made in the same jobs as the repeated ones.
- The exact repetition uses the driver's own module (its processor version). It proves the settings of the rows, not the equations. The equations are proven by my own program (section 5.4) for noise-free rows, and the noise by my linear calculation at rest (section 5.5).
- The decisions of the stage were checked from the stored reads. The loop itself was not run again with live decisions.
- The rows of set C0 are round 2's. I read them again and did not run them again; round 2's recount did that for the noise-free ones.
- Not checked: the driver's own tests (TC2 to TC5, the loop test, the places of the largest speed and lowest density) and its statements on finer cells, except the wave of the strip arm (section 5.4).
- The numbers were not compared with the design subagent's predictions, the second code or the earlier study. I may not open them.
- The reason for the small mean shift that the noise makes was not looked for. The shift itself is confirmed.

## Rule breaks

- **Rule 9.** Two lines of `notes.md` first carried the time 19:06, which I had guessed. The clock said 19:03:39. I corrected them at 19:03:47.
- **Rule 5.** A test of my own program (30 s, 19:20:16 to 19:20:46) ran beside two heavy jobs of mine. Counting and comparing programs of up to about 15 s also ran beside them. Some of these light programs I
  started without setting OMP_NUM_THREADS.
- **Rule 7.** `rerun3_held.py` ran for 3.4 minutes in the foreground. For my background jobs I waited with single blocking waits of up to 9 minutes on my own process ids; no script looped.
- **Near to the blindness that the brief asks for:** what I saw before my count stands in section 3.
- No other rule was broken as far as I know: no network, no git, no graphics processor; nothing was written outside this folder; no closed folder was opened. The processes that I stopped (19:53:23 and 20:04) were my own queue managers.
