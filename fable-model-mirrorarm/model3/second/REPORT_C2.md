# Round 3, stage C part 2, second code: report

Lane B of round 3 of the model work for Part VII. Code: Part VI's second code (Richtmyer two-step scheme) as rounds 2 and 3 (part 1)
extended it. This part: Part II's analogue unit on the arm (PLAN3.md, 2.4) and the stored state (2.3). Two subagents with the same task worked
here one after the other on 24 December 2026 (both Claude Opus 5.6): the first from 12:29:46 to 12:51 JST, when it was cut off; the second took the folder over
at 17:46:42 JST (rule 14). Times are JST, read from the PC's clock.

**State: 19:46 JST. Complete: every row that the brief names is run, counted and checked. No row was lost.**

The full result file is **`c2_result3_second.json`**: everything of part 1 unchanged, and the sets ACC-85, ACC-40, SER-85, SER-40 and the part
"analogue". The rows are described in `c2_ROWS3.md`. Long tables behind this report: `c2_REPORT_TABLES.md`.

## 1. The two tables

**Table 1. The analogue unit.** Q3: wrong symbols of reads (in brackets: the first 8 reads per point). Q2: wrong signs of reads (points with y = 0 not counted; in brackets: wrong at the points with abs(y) below 0.02).

| set | friction (ps) | case | corrected: without noise | corrected: scale 1 | corrected: scale 2 | uncorrected: without noise | uncorrected: scale 1 | uncorrected: scale 2 |
|---|---|---|---|---|---|---|---|---|
| Q3, 5 x 5 points | 0.85 | w = 0.7 | **0** of 25 | **3** of 1000 (2 of 200) | **3** of 200 | **4** of 25 | **153** of 1000 (31 of 200) | **33** of 200 |
| Q3, 5 x 5 points | 0.85 | w = 0.5 | **0** of 25 | **0** of 1000 (0 of 200) | **1** of 200 | **0** of 25 | **20** of 1000 (3 of 200) | **5** of 200 |
| Q3, 9 x 9 points | 0.85 | w = 0.7 | **0** of 81 | **3** of 324 | - | not planned | not planned | not planned |
| Q3 on A85S (strip read), 5 x 5 points | 0.85 | w = 0.7 | **0** of 25 | **3** of 1000 (0 of 200) | **1** of 200 | not planned | not planned | not planned |
| Q2, 11 x 11 points | 0.85 | w = 0.7 | **0** of 120 (0 of 2) | **6** of 960 (4 of 16) | **14** of 960 (8 of 16) | **3** of 120 (1 of 2) | **23** of 960 (6 of 16) | **28** of 960 (7 of 16) |
| Q2, 11 x 11 points | 0.85 | w = 0.7, weight of B negative | **0** of 120 (0 of 2) | **7** of 960 (7 of 16) | **13** of 960 (8 of 16) | **3** of 120 (1 of 2) | **26** of 960 (7 of 16) | **25** of 960 (3 of 16) |
| Q2, 11 x 11 points | 0.85 | w = 0.5 | **0** of 110 | **0** of 880 | **0** of 880 | **2** of 110 | **18** of 880 | **19** of 880 |
| Q3, 5 x 5 points | 0.40 | w = 0.7 | **0** of 25 | **4** of 1000 (3 of 200) | **5** of 200 | **2** of 25 | **64** of 1000 (13 of 200) | **16** of 200 |
| Q3, 5 x 5 points | 0.40 | w = 0.5 | **0** of 25 | **0** of 1000 (0 of 200) | **5** of 200 | **0** of 25 | **3** of 1000 (0 of 200) | **5** of 200 |
| Q3, 9 x 9 points | 0.40 | w = 0.7 | **0** of 81 | **6** of 324 | - | not planned | not planned | not planned |
| Q3 on A85S (strip read), 5 x 5 points | 0.40 | w = 0.7 | **0** of 25 | **8** of 1000 (1 of 200) | **7** of 200 | not planned | not planned | not planned |
| Q2, 11 x 11 points | 0.40 | w = 0.7 | **0** of 120 (0 of 2) | **14** of 960 (9 of 16) | **24** of 960 (7 of 16) | **1** of 120 (0 of 2) | **17** of 960 (3 of 16) | **28** of 960 (4 of 16) |
| Q2, 11 x 11 points | 0.40 | w = 0.7, weight of B negative | **0** of 120 (0 of 2) | **5** of 960 (5 of 16) | **18** of 960 (7 of 16) | **1** of 120 (0 of 2) | **14** of 960 (3 of 16) | **18** of 960 (3 of 16) |
| Q2, 11 x 11 points | 0.40 | w = 0.5 | **0** of 110 | **0** of 880 | **1** of 880 | **0** of 110 | **0** of 880 | **7** of 880 |

Q1 has no wrong or right. Its width and shift (one standard arm, corrected table; in units of x):

| friction (ps) | noise scale | reads | width: standard deviation of u - x | shift: mean of u - x |
|---|---|---|---|---|
| 0.85 | 0 (addition) | 128 | 0.0009 | -0.0002 |
| 0.85 | 1 | 2048 | 0.0207 | -0.0015 |
| 0.85 | 2 | 1024 | 0.0425 | -0.0069 |
| 0.40 | 0 (addition) | 128 | 0.0013 | +0.0001 |
| 0.40 | 1 | 2048 | 0.0300 | -0.0021 |
| 0.40 | 2 | 1024 | 0.0578 | -0.0052 |

**Table 2. The stored state.** Rows with noise; s_stage = 1: the stage adds random numbers as large as the spread of the read.

| set | friction (ps) | s_stage | noise scale | rows | wrong updates | wrong reads against the ideal sequence | wrong sum bits | wrong carries | wrong words | rows lost |
|---|---|---|---|---|---|---|---|---|---|---|
| ACC-85 | 0.85 | 0 | 1 | 32 toggle | **0** of 768 | **0** of 768 | - | - | - | 0 |
| ACC-85 | 0.85 | 0 | 1 | 16 hold | **0** of 384 | **0** of 384 | - | - | - | 0 |
| ACC-85 | 0.85 | 0 | 2 | 32 toggle | **0** of 768 | **0** of 768 | - | - | - | 0 |
| ACC-85 | 0.85 | 0 | 2 | 16 hold | **0** of 384 | **0** of 384 | - | - | - | 0 |
| ACC-85 | 0.85 | 1 | 1 | 32 toggle | **0** of 768 | **0** of 768 | - | - | - | 0 |
| ACC-85 | 0.85 | 1 | 1 | 16 hold | **0** of 384 | **0** of 384 | - | - | - | 0 |
| ACC-85 | 0.85 | 1 | 1 | 4 hold of 96 slots | **0** of 384 | **0** of 384 | - | - | - | 0 |
| ACC-85 | 0.85 | 1 | 2 | 32 toggle | **0** of 768 | **0** of 768 | - | - | - | 0 |
| ACC-85 | 0.85 | 1 | 2 | 16 hold | **0** of 384 | **0** of 384 | - | - | - | 0 |
| ACC-85 | 0.85 | 1 | 2 | 4 hold of 96 slots | **0** of 384 | **0** of 384 | - | - | - | 0 |
| ACC-40 | 0.40 | 0 | 1 | 32 toggle | **0** of 768 | **0** of 768 | - | - | - | 0 |
| ACC-40 | 0.40 | 0 | 1 | 16 hold | **0** of 384 | **0** of 384 | - | - | - | 0 |
| ACC-40 | 0.40 | 0 | 2 | 32 toggle | **0** of 768 | **0** of 768 | - | - | - | 0 |
| ACC-40 | 0.40 | 0 | 2 | 16 hold | **0** of 384 | **0** of 384 | - | - | - | 0 |
| ACC-40 | 0.40 | 1 | 1 | 32 toggle | **0** of 768 | **0** of 768 | - | - | - | 0 |
| ACC-40 | 0.40 | 1 | 1 | 16 hold | **0** of 384 | **0** of 384 | - | - | - | 0 |
| ACC-40 | 0.40 | 1 | 1 | 4 hold of 96 slots | **0** of 384 | **0** of 384 | - | - | - | 0 |
| ACC-40 | 0.40 | 1 | 2 | 32 toggle | **0** of 768 | **0** of 768 | - | - | - | 0 |
| ACC-40 | 0.40 | 1 | 2 | 16 hold | **0** of 384 | **0** of 384 | - | - | - | 0 |
| ACC-40 | 0.40 | 1 | 2 | 4 hold of 96 slots | **0** of 384 | **0** of 384 | - | - | - | 0 |
| SER-85 | 0.85 | 0 | 1 | 64 rows of 2 words | - | - | **0** of 1024 | **0** of 1024 | **0** of 128 | 0 |
| SER-85 | 0.85 | 0 | 2 | 64 rows of 2 words | - | - | **0** of 1024 | **0** of 1024 | **0** of 128 | 0 |
| SER-85 | 0.85 | 1 | 1 | 64 rows of 2 words | - | - | **0** of 1024 | **0** of 1024 | **0** of 128 | 0 |
| SER-85 | 0.85 | 1 | 2 | 64 rows of 2 words | - | - | **0** of 1024 | **0** of 1024 | **0** of 128 | 0 |
| SER-40 | 0.40 | 0 | 1 | 64 rows of 2 words | - | - | **0** of 1024 | **0** of 1024 | **0** of 128 | 0 |
| SER-40 | 0.40 | 0 | 2 | 64 rows of 2 words | - | - | **0** of 1024 | **0** of 1024 | **0** of 128 | 0 |
| SER-40 | 0.40 | 1 | 1 | 64 rows of 2 words | - | - | **0** of 1024 | **0** of 1024 | **0** of 128 | 0 |
| SER-40 | 0.40 | 1 | 2 | 64 rows of 2 words | - | - | **0** of 1024 | **0** of 1024 | **0** of 128 | 0 |

### What the sets say

Numbers from `c2_result3_second.json`; the sums over several entries from `logs\c2_facts.txt` (`scratch\c2_facts.py`). "Spread" is the root mean square of (read with noise - noise-free read of the same point), in units of v_unit.

**The analogue unit**

1. **With the arm's table the ladder is right without noise; without the table it is not.** Corrected: 0 wrong of 312 noise-free reads (four cases of 25 points, the
   grid of 81 points at both friction times, A85S at both). Uncorrected (the level set in proportion to the input): 4 of 25 points wrong at 0.85 ps and 2 of 25 at 0.40 ps
   for w = 0.7, none for w = 0.5. The arm's answer to its level is more bent at 0.85 ps: the level 1/2 gives u = -0.117 there and +0.047 at 0.40 ps.
2. **At noise scale 1 the table takes the wrong symbols of the 5 x 5 grid from 240 to 7 of 4,000 reads** (both friction times, both weights). For w = 0.5 the corrected ladder has 0 wrong of
   1,000 at both friction times. For w = 0.7 it has 3 (0.85 ps) and 4 (0.40 ps) of 1,000. All seven are at the two points (-0.5, 0) and (+0.5, 0). There abs(y) = 0.4183,
   and Part II's threshold is T = 0.4615. The distance, 0.043, is 2.0 (0.85 ps) and 1.6 (0.40 ps) spreads.
3. **At noise scale 2** (an arm a quarter as wide) the corrected ladder has 3 and 1 wrong of 200 at 0.85 ps (w = 0.7, 0.5) and 5 and 5 of 200 at 0.40 ps.
4. **The grid of 9 x 9 points** (w = 0.7, corrected): 0 of 81 without noise at both friction times; at scale 1 3 of 324 (0.85 ps) and 6 of 324 (0.40 ps). Its nearest points lie 0.022 from
   a threshold, which is 1.0 and 0.7 spreads.
5. **The arm with the strip read (A85S)** gives nearly the same: 0 of 25 without noise, 3 (0.85 ps) and 8 (0.40 ps) of 1,000 at scale 1. Its v_unit is 6 % (0.85 ps) and 5 % (0.40 ps) smaller than that of
   A85, and its spread 3 % and 7 % larger (the chance of each spread is about 2 %).
6. **The sign of a weighted sum** (Q2). Corrected: 0 wrong of 700 noise-free reads. At scale 1 32 wrong of 5,600: 25 of the 64 reads at the points with abs(y) = 0.006, whose sign is almost
   left to chance, and 7 of the other 5,536; the largest abs(y) of a miss is 0.064. At scale 2 70 of 5,600: 30 of 64, and 40 of 5,536 (largest abs(y) 0.141). Uncorrected: 10 of 700 without noise, 98 and 125
   of 5,600 at scales 1 and 2 (79 and 108 of the 5,536), largest abs(y) 0.213. A negative weight, made by reading the table at -x, is as good as a positive one: 12 against 20 wrong of 1,920
   at scale 1, 31 against 38 at scale 2 (w = 0.7, corrected).
7. **The comparator** (Q1): the noise of one arm's read is 0.0207 (0.85 ps) and 0.0300 (0.40 ps) wide in units of the input x at scale 1, and 0.0425 and 0.0578 at scale 2. The mean moves by -0.0015 to -0.0069.
   The range of x is 2, so it is 97 and 67 widths long at scale 1. Inferred, not run: with levels six widths apart one read of one arm could tell 17 levels at 0.85 ps and 12 at 0.40 ps at scale 1, 8 and 6 at scale 2.
8. **All misses come from the noise-free reads and a normal noise.** Over all 46 entries of Q2 and Q3 with noise 673 misses were counted; a normal noise of the measured spread about the noise-free
   reads gives 666 on average (`logs\c2_facts.txt`). There is no sign of rare large errors.

**The stored state**

9. **The accumulator and the serial adder make no error in this code.** 0 wrong of 18,944 counted decisions (5,376 in each ACC set, 4,096 in each SER set), at both friction times, at noise scales 1 and 2, with and
   without noise of the stage. In words: 0 wrong updates of 10,752, 0 wrong reads against the ideal sequence, 0 wrong words of 1,024. The 400 decisions of slot 0, which are written into slot 1, are right too. The holds of
   96 slots (1.39 ns) keep their bit. All four sets work.
10. **The margins.** Smallest F of the tuning rows: 34.8 (ACC-85), 23.2 (ACC-40), 32.2 (SER-85), 21.1 (SER-40). The right decision that lay closest to a threshold was still 0.66 of the margin away from it (SER-40, scale 2, s_stage 1).
11. **How noisy may the stage be?** Not in the plan and not run; inferred from the stored reads (`c2_REPORT_TABLES.md`, section 2). Less than one wrong decision in 1,000 slots is expected as long as the stage's
    random number is smaller than about 10 (0.85 ps) or 6 to 7 (0.40 ps) times the set's spread. s_stage = 1 is far below that.
12. **Two rows came close to an empty cell**, both at 0.40 ps and noise scale 2: lowest density 0.012 (ACC-40, toggle, s_stage 1, group 6, arm a, seed 7,074,000,060) and 0.064 (ACC-40, hold of 96 slots, group 2, arm b, seed
    7,079,100,021). They went on and were read right. The next lowest is 0.173. At scale 1 no row of part 2 fell below 0.381. So a lost row is possible at scale 2 in longer tests.
13. Beside it, from Part V's text (Section 6.2, one code, another model and another noise): Part V's accumulator had 0 wrong of 736 updates with thermal noise and 15 of 736 with twice thermal noise on the same
    toggling input. Here it is 0 of 1,536 at each noise scale and friction time (s_stage 0 and 1 together).

## 2. The tables Lambda(x), frozen before any analogue row was run

**What was measured.** For an arm of one width at one friction time: 41 rows, each held at one level lambda = 0, 0.025 ... 1 for three slots, no
noise. The output y of the third slot (slot 2) at the read end 42.864 is the arm's held output. P0 and P1 are the outputs at lambda = 0 and 1;
theta = arg(P1 - P0); M = |P1 - P0| / 2; u(lambda) = Re((y - (P0 + P1)/2) exp(-i theta)) / M. Every width has its own contact, g_c = 0.5279 W0/W.

**The inverse.** Lambda(x) is the piecewise cubic Hermite interpolation of the 41 points (u, lambda) with u as the abscissa and the slopes of
Fritsch and Carlson (`scipy.interpolate.PchipInterpolator`). It is monotone between monotone points and passes through all of them. u rises with
lambda at every step in all ten tables.

| file | what | frozen at | SHA-256 |
|---|---|---|---|
| `c2_tables.json` | the six tables: arm A85, widths 1.0000, 1.2088, 0.7912 W0, 0.85 and 0.40 ps | 24 December 2026, 12:34:31 | `e72a16be5aaba3b161cb806c16befc91c5300de822626484481bf9792d44c364` |
| `c2_tables_A85S.json` | four more: arm A85S (for Q3 with the strip read), widths 1.2088, 0.7912 W0, both friction times | 24 December 2026, 12:34:31 | `605ebcad46b533d6517884e8c136c02eb6c210bb4de100e4709dfb30bd61fdd2` |
| `c2_cases.json` | theta, G_A, G_B, v_unit, g_A, g_B, v0, T and the thresholds of every case | 24 December 2026, 12:38:14 | `badd8794fe9fd8a0ebaedb116a469c6e33896868128c32f9b685fc572d8267d9` |

The hashes of the tables were written into this report at 12:34:51. The first analogue row (v0) was started at 12:37:39, the first row of a grid at
12:38:15 (`logs\c2_job1.log`). None of the three files was changed afterwards (section 5).

| arm | friction (ps) | width / W0 | theta (deg) | M | smallest and largest step of u per 0.025 of lambda | lambda for x = -1, -0.5, 0, 0.5, 1 | largest distance across the axis (of M) | Lambda from every second point against all points: largest difference in lambda, in u | largest speed | lowest density |
|---|---|---|---|---|---|---|---|---|---|---|
| A85 | 0.85 | 1.0000 | -34.0336 | 0.30644 | 0.0183, 0.0670 | -0.0000, 0.3428, 0.5442, 0.7350, 1.0000 | 0.644 | 0.0005, 0.0005 | 0.3553 | 0.4679 |
| A85 | 0.85 | 1.2088 | -34.0301 | 0.31106 | 0.0180, 0.0670 | 0.0000, 0.3436, 0.5447, 0.7354, 1.0000 | 0.646 | 0.0005, 0.0004 | 0.3609 | 0.4644 |
| A85 | 0.85 | 0.7912 | -34.0217 | 0.29967 | 0.0188, 0.0670 | -0.0000, 0.3412, 0.5431, 0.7339, 1.0000 | 0.643 | 0.0004, 0.0005 | 0.3466 | 0.4731 |
| A85 | 0.40 | 1.0000 | -41.5529 | 0.20965 | 0.0318, 0.0587 | 0.0000, 0.2631, 0.4799, 0.7028, 1.0000 | 0.513 | 0.0001, 0.0001 | 0.3479 | 0.4878 |
| A85 | 0.40 | 1.2088 | -41.5250 | 0.21211 | 0.0318, 0.0588 | -0.0000, 0.2637, 0.4803, 0.7030, 1.0000 | 0.515 | 0.0001, 0.0001 | 0.3523 | 0.4844 |
| A85 | 0.40 | 0.7912 | -41.5839 | 0.20602 | 0.0318, 0.0587 | 0.0000, 0.2621, 0.4792, 0.7024, 1.0000 | 0.511 | 0.0001, 0.0001 | 0.3412 | 0.4926 |
| A85S | 0.85 | 1.2088 | -33.5335 | 0.29088 | 0.0152, 0.0682 | 0.0000, 0.3509, 0.5479, 0.7359, 1.0000 | 0.669 | 0.0007, 0.0005 | 0.3401 | 0.4765 |
| A85S | 0.85 | 0.7912 | -33.6627 | 0.28072 | 0.0162, 0.0680 | 0.0000, 0.3476, 0.5454, 0.7338, 1.0000 | 0.666 | 0.0006, 0.0004 | 0.3281 | 0.5046 |
| A85S | 0.40 | 1.2088 | -45.5813 | 0.20119 | 0.0318, 0.0587 | 0.0000, 0.2623, 0.4790, 0.7023, 1.0000 | 0.539 | 0.0001, 0.0001 | 0.3583 | 0.4786 |
| A85S | 0.40 | 0.7912 | -45.6785 | 0.19587 | 0.0318, 0.0586 | 0.0000, 0.2609, 0.4779, 0.7017, 1.0000 | 0.535 | 0.0001, 0.0001 | 0.3465 | 0.4816 |

(`logs\c2_tables_look.md`.) At 0.85 ps the output does not follow the level in proportion: x = 0 needs lambda = 0.544 (standard arm), and a step of 0.025 in
lambda moves u by 0.018 next to bit 0 and by 0.067 at the steepest place (lambda 0.575 to 0.600). At 0.40 ps the curve is closer to a straight line (0.032 to 0.059;
x = 0 at lambda = 0.480). The largest speed in a held row is 0.3609 (A85, wide arm, 0.85 ps, at lambda = 0.775), a little above the 0.36 of plan 2's rule 1.6; at the
bits themselves the wide arm stays at 0.3491 and 0.3413. The plan reports this limit and does not use it for a choice.

The widths: the plan's rule W_A = c sqrt(w) W0, W_B = c sqrt(1-w) W0 gives 1.20871 and 0.79129 for w = 0.7; the plan's text and its values file say 1.2088 and
0.7912, and these are the widths that were run. The gains G_i take the real widths, so the weights of the corrected unit are exact.

## 3. The analogue unit, details

**Noise.** Every arm row has its own seed. The noise of an arm of width W is multiplied by sqrt(W0/W): 0.9095 for the wide arm of w = 0.7 and
1.1242 for the narrow one. The seed formula was written into `notes.md` at 12:34:51, before the first row with noise.

**Layout of the reads of a grid.** A grid is run in passes. A pass is a random order of all points of the grid in which two neighbours differ in
both inputs, also from one pass to the next. So each of the two arms changes its level at every slot. The passes stand one behind the other and
are cut into rows of 16 counted slots (slots 1 to 16). Slot 0 of a row holds a random point that differs from the point of slot 1 in both inputs;
it is not counted. Free slots at the end of the last row of a case hold further points; they are not counted. Read number r of a point is its
pass, so "the first 8 reads per point" are the first 8 passes.

**Layout of Q1.** One arm per row. The x of a slot is drawn at random among the 20 values that differ from the slot before. 16 reads per row. Eight rows without noise per friction time are an addition.

**v0** is the read of the third slot of a held row with all inputs at x = 0 (`rows\c2_zero_01.json`, 17 slots, no noise): corrected with
lambda_i = Lambda_i(0), uncorrected with lambda = 1/2. Over the 16 counted slots of these held rows v moves by at most 0.0029 v_unit (A85) and
0.0042 v_unit (A85S), because the slot is not a whole number of carrier periods long.

**Held and changing levels** (amendment A7). Without noise the read of a pair whose levels change in every slot differs from the read of the held levels by at most 0.0089 v_unit; the output of one arm by at most
0.0098 M (A7 expected at most 0.007 M). The noise is two to seven times larger (`logs\c2_held_changing.md`).

### The frozen numbers of the cases (`c2_cases.json`)

| friction (ps) | arm | w, sign of B | variant | theta (deg) | G_A, G_B | v_unit | g_A, g_B | v0 (range over the counted slots of the held row) | T | thresholds |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.85 | A85 | Q1, one arm | corrected | -34.0336 | M = 0.30644 | - | 1 | 0.06531 (0.06504 to 0.06554) | - | -0.13899, -0.03684, 0.06531, 0.16746, 0.26961 |
| 0.85 | A85 | 0.7, + | corrected | -34.0268 | 0.44942, 0.43289 | 0.43289 | 0.96322, 1.00000 | 0.13031 (0.12979 to 0.13077) | 0.46146 | -0.06945, 0.33007 |
| 0.85 | A85 | 0.7, + | uncorrected | -34.0268 | 0.44942, 0.43289 | 0.43289 | 1.00000, 1.00000 | 0.05885 (0.05834 to 0.05927) | 0.46146 | -0.14091, 0.25861 |
| 0.85 | A85 | 0.7, - | corrected | -34.0268 | 0.44942, 0.43289 | 0.43289 | 0.96322, 1.00000 | 0.13031 (0.12979 to 0.13077) | 0.46146 | -0.06945, 0.33007 |
| 0.85 | A85 | 0.7, - | uncorrected | -34.0268 | 0.44942, 0.43289 | 0.43289 | 1.00000, 1.00000 | 0.05885 (0.05834 to 0.05927) | 0.46146 | -0.14091, 0.25861 |
| 0.85 | A85 | 0.5, + | corrected | -34.0336 | 0.43338, 0.43338 | 0.43338 | 1.00000, 1.00000 | 0.13062 (0.13009 to 0.13108) | 0.47140 | -0.07368, 0.33492 |
| 0.85 | A85 | 0.5, + | uncorrected | -34.0336 | 0.43338, 0.43338 | 0.43338 | 1.00000, 1.00000 | 0.05888 (0.05838 to 0.05930) | 0.47140 | -0.14542, 0.26318 |
| 0.85 | A85S | 0.7, + | corrected | -33.5835 | 0.42026, 0.40550 | 0.40550 | 0.96488, 1.00000 | 0.08737 (0.08678 to 0.08792) | 0.46146 | -0.09975, 0.27450 |
| 0.40 | A85 | Q1, one arm | corrected | -41.5529 | M = 0.20965 | - | 1 | 0.04477 (0.04457 to 0.04498) | - | -0.09500, -0.02512, 0.04477, 0.11465, 0.18453 |
| 0.40 | A85 | 0.7, + | corrected | -41.5479 | 0.30645, 0.29760 | 0.29760 | 0.97112, 1.00000 | 0.08939 (0.08899 to 0.08983) | 0.46146 | -0.04794, 0.22672 |
| 0.40 | A85 | 0.7, + | uncorrected | -41.5479 | 0.30645, 0.29760 | 0.29760 | 1.00000, 1.00000 | 0.10917 (0.10876 to 0.10962) | 0.46146 | -0.02816, 0.24650 |
| 0.40 | A85 | 0.7, - | corrected | -41.5479 | 0.30645, 0.29760 | 0.29760 | 0.97112, 1.00000 | 0.08939 (0.08899 to 0.08983) | 0.46146 | -0.04794, 0.22672 |
| 0.40 | A85 | 0.7, - | uncorrected | -41.5479 | 0.30645, 0.29760 | 0.29760 | 1.00000, 1.00000 | 0.10917 (0.10876 to 0.10962) | 0.46146 | -0.02816, 0.24650 |
| 0.40 | A85 | 0.5, + | corrected | -41.5529 | 0.29649, 0.29649 | 0.29649 | 1.00000, 1.00000 | 0.08953 (0.08913 to 0.08997) | 0.47140 | -0.05023, 0.22930 |
| 0.40 | A85 | 0.5, + | uncorrected | -41.5529 | 0.29649, 0.29649 | 0.29649 | 1.00000, 1.00000 | 0.10925 (0.10883 to 0.10970) | 0.47140 | -0.03052, 0.24901 |
| 0.40 | A85S | 0.7, + | corrected | -45.6191 | 0.29067, 0.28294 | 0.28294 | 0.97341, 1.00000 | 0.07613 (0.07554 to 0.07672) | 0.46146 | -0.05443, 0.20670 |

### The 2-bit ladder Q3: wrong symbols

| friction (ps) | w, grid, arm | variant | without noise | noise scale 1 | the first 8 reads per point (scale 1) | noise scale 2 |
|---|---|---|---|---|---|---|
| 0.85 | 0.7, 5x5, A85 | corrected | 0 of 25 | 3 of 1000 | 2 of 200 | 3 of 200 |
| 0.85 | 0.7, 5x5, A85 | uncorrected | 4 of 25 | 153 of 1000 | 31 of 200 | 33 of 200 |
| 0.85 | 0.5, 5x5, A85 | corrected | 0 of 25 | 0 of 1000 | 0 of 200 | 1 of 200 |
| 0.85 | 0.5, 5x5, A85 | uncorrected | 0 of 25 | 20 of 1000 | 3 of 200 | 5 of 200 |
| 0.85 | 0.7, 9x9, A85 | corrected | 0 of 81 | 3 of 324 | - | - |
| 0.85 | 0.7, 5x5, A85S | corrected | 0 of 25 | 3 of 1000 | 0 of 200 | 1 of 200 |
| 0.40 | 0.7, 5x5, A85 | corrected | 0 of 25 | 4 of 1000 | 3 of 200 | 5 of 200 |
| 0.40 | 0.7, 5x5, A85 | uncorrected | 2 of 25 | 64 of 1000 | 13 of 200 | 16 of 200 |
| 0.40 | 0.5, 5x5, A85 | corrected | 0 of 25 | 0 of 1000 | 0 of 200 | 5 of 200 |
| 0.40 | 0.5, 5x5, A85 | uncorrected | 0 of 25 | 3 of 1000 | 0 of 200 | 5 of 200 |
| 0.40 | 0.7, 9x9, A85 | corrected | 0 of 81 | 6 of 324 | - | - |
| 0.40 | 0.7, 5x5, A85S | corrected | 0 of 25 | 8 of 1000 | 1 of 200 | 7 of 200 |

### Q3: every miss (point, y, true symbol, times of its reads)

- 0.85 ps, w = 0.7, 5x5, A85, corrected, scale 1: (-0.5, +0) y = -0.4183, symbol 1 read as 0, 2 of 40; (+0.5, +0) y = +0.4183, symbol 1 read as 2, 1 of 40
- 0.85 ps, w = 0.7, 5x5, A85, corrected, scale 2: (-0.5, +0) y = -0.4183, symbol 1 read as 0, 2 of 8; (+0.5, +0) y = +0.4183, symbol 1 read as 2, 1 of 8
- 0.85 ps, w = 0.7, 5x5, A85, uncorrected, scale 0: (-1, +0.5) y = -0.5628, symbol 0 read as 1, 1 of 1; (-0.5, +0) y = -0.4183, symbol 1 read as 0, 1 of 1; (+0.5, +0) y = +0.4183, symbol 1 read as 2, 1 of 1; (+1, -1) y = +0.2889, symbol 1 read as 2, 1 of 1
- 0.85 ps, w = 0.7, 5x5, A85, uncorrected, scale 1: (-1, +0.5) y = -0.5628, symbol 0 read as 1, 40 of 40; (-0.5, +0) y = -0.4183, symbol 1 read as 0, 36 of 40; (+0, -1) y = -0.5477, symbol 0 read as 1, 3 of 40; (+0.5, +0) y = +0.4183, symbol 1 read as 2, 40 of 40; (+1, -1) y = +0.2889, symbol 1 read as 2, 34 of 40
- 0.85 ps, w = 0.7, 5x5, A85, uncorrected, scale 2: (-1, +0.5) y = -0.5628, symbol 0 read as 1, 8 of 8; (-0.5, +0) y = -0.4183, symbol 1 read as 0, 7 of 8; (+0, -1) y = -0.5477, symbol 0 read as 1, 3 of 8; (+0.5, +0) y = +0.4183, symbol 1 read as 2, 8 of 8; (+1, -1) y = +0.2889, symbol 1 read as 2, 7 of 8
- 0.85 ps, w = 0.5, 5x5, A85, corrected, scale 2: (-0.5, +0) y = -0.3536, symbol 1 read as 0, 1 of 8
- 0.85 ps, w = 0.5, 5x5, A85, uncorrected, scale 1: (+0, +0.5) y = +0.3536, symbol 1 read as 2, 9 of 40; (+0.5, +0) y = +0.3536, symbol 1 read as 2, 11 of 40
- 0.85 ps, w = 0.5, 5x5, A85, uncorrected, scale 2: (-0.5, +0) y = -0.3536, symbol 1 read as 0, 1 of 8; (+0, -0.5) y = -0.3536, symbol 1 read as 0, 1 of 8; (+0, +0.5) y = +0.3536, symbol 1 read as 2, 2 of 8; (+0.5, +0) y = +0.3536, symbol 1 read as 2, 1 of 8
- 0.85 ps, w = 0.7, 9x9, A85, corrected, scale 1: (-1, +0.75) y = -0.4259, symbol 1 read as 0, 1 of 4; (+0.25, +0.5) y = +0.4830, symbol 2 read as 1, 1 of 4; (+0.75, -0.25) y = +0.4906, symbol 2 read as 1, 1 of 4
- 0.85 ps, w = 0.7, 5x5, A85S, corrected, scale 1: (-0.5, +0) y = -0.4183, symbol 1 read as 0, 2 of 40; (+0.5, +0) y = +0.4183, symbol 1 read as 2, 1 of 40
- 0.85 ps, w = 0.7, 5x5, A85S, corrected, scale 2: (-0.5, +0) y = -0.4183, symbol 1 read as 0, 1 of 8
- 0.40 ps, w = 0.7, 5x5, A85, corrected, scale 1: (-0.5, +0) y = -0.4183, symbol 1 read as 0, 4 of 40
- 0.40 ps, w = 0.7, 5x5, A85, corrected, scale 2: (-0.5, +0) y = -0.4183, symbol 1 read as 0, 3 of 8; (+0, -1) y = -0.5477, symbol 0 read as 1, 1 of 8; (+0.5, +0) y = +0.4183, symbol 1 read as 2, 1 of 8
- 0.40 ps, w = 0.7, 5x5, A85, uncorrected, scale 0: (-0.5, +0) y = -0.4183, symbol 1 read as 0, 1 of 1; (+0.5, +0) y = +0.4183, symbol 1 read as 2, 1 of 1
- 0.40 ps, w = 0.7, 5x5, A85, uncorrected, scale 1: (-0.5, +0) y = -0.4183, symbol 1 read as 0, 36 of 40; (+0.5, +0) y = +0.4183, symbol 1 read as 2, 25 of 40; (+1, -0.5) y = +0.5628, symbol 2 read as 1, 3 of 40
- 0.40 ps, w = 0.7, 5x5, A85, uncorrected, scale 2: (-1, +0.5) y = -0.5628, symbol 0 read as 1, 1 of 8; (-0.5, +0) y = -0.4183, symbol 1 read as 0, 5 of 8; (+0, +1) y = +0.5477, symbol 2 read as 1, 2 of 8; (+0.5, +0) y = +0.4183, symbol 1 read as 2, 4 of 8; (+1, -0.5) y = +0.5628, symbol 2 read as 1, 4 of 8
- 0.40 ps, w = 0.5, 5x5, A85, corrected, scale 2: (-1, +0.5) y = -0.3536, symbol 1 read as 0, 1 of 8; (-0.5, +0) y = -0.3536, symbol 1 read as 0, 1 of 8; (-0.5, +1) y = +0.3536, symbol 1 read as 2, 2 of 8; (+0.5, -1) y = -0.3536, symbol 1 read as 0, 1 of 8
- 0.40 ps, w = 0.5, 5x5, A85, uncorrected, scale 1: (+0, -0.5) y = -0.3536, symbol 1 read as 0, 3 of 40
- 0.40 ps, w = 0.5, 5x5, A85, uncorrected, scale 2: (-0.5, +0) y = -0.3536, symbol 1 read as 0, 1 of 8; (+0, -0.5) y = -0.3536, symbol 1 read as 0, 3 of 8; (+0.5, +0) y = +0.3536, symbol 1 read as 2, 1 of 8
- 0.40 ps, w = 0.7, 9x9, A85, corrected, scale 1: (-1, +0.75) y = -0.4259, symbol 1 read as 0, 1 of 4; (-0.75, +0.25) y = -0.4906, symbol 0 read as 1, 2 of 4; (+0, +0.75) y = +0.4108, symbol 1 read as 2, 2 of 4; (+0.25, +0.5) y = +0.4830, symbol 2 read as 1, 1 of 4
- 0.40 ps, w = 0.7, 5x5, A85S, corrected, scale 1: (-0.5, +0) y = -0.4183, symbol 1 read as 0, 6 of 40; (+0, -1) y = -0.5477, symbol 0 read as 1, 1 of 40; (+0.5, +0) y = +0.4183, symbol 1 read as 2, 1 of 40
- 0.40 ps, w = 0.7, 5x5, A85S, corrected, scale 2: (-0.5, +0) y = -0.4183, symbol 1 read as 0, 4 of 8; (+0, +1) y = +0.5477, symbol 2 read as 1, 2 of 8; (+1, -0.5) y = +0.5628, symbol 2 read as 1, 1 of 8

### The sign of a weighted sum Q2: right signs (apart: points with |y| below 0.02; the others)

| friction (ps) | w, sign of B | variant | without noise | noise scale 1 | noise scale 2 | largest abs(y) of a miss: no noise, scale 1, scale 2 |
|---|---|---|---|---|---|---|
| 0.85 | 0.7, + | corrected | 120 of 120 (2 of 2; 118 of 118) | 954 of 960 (12 of 16; 942 of 944) | 946 of 960 (8 of 16; 938 of 944) | -, 0.0457, 0.1095 |
| 0.85 | 0.7, + | uncorrected | 117 of 120 (1 of 2; 116 of 118) | 937 of 960 (10 of 16; 927 of 944) | 932 of 960 (9 of 16; 923 of 944) | 0.1035, 0.2131, 0.2131 |
| 0.85 | 0.7, - | corrected | 120 of 120 (2 of 2; 118 of 118) | 953 of 960 (9 of 16; 944 of 944) | 947 of 960 (8 of 16; 939 of 944) | -, 0.0060, 0.1095 |
| 0.85 | 0.7, - | uncorrected | 117 of 120 (1 of 2; 116 of 118) | 934 of 960 (9 of 16; 925 of 944) | 935 of 960 (13 of 16; 922 of 944) | 0.1035, 0.2131, 0.2131 |
| 0.85 | 0.5, + | corrected | 110 of 110 (0 of 0; 110 of 110) | 880 of 880 (0 of 0; 880 of 880) | 880 of 880 (0 of 0; 880 of 880) | -, -, - |
| 0.85 | 0.5, + | uncorrected | 108 of 110 (0 of 0; 108 of 110) | 862 of 880 (0 of 0; 862 of 880) | 861 of 880 (0 of 0; 861 of 880) | 0.1414, 0.1414, 0.1414 |
| 0.40 | 0.7, + | corrected | 120 of 120 (2 of 2; 118 of 118) | 946 of 960 (7 of 16; 939 of 944) | 936 of 960 (9 of 16; 927 of 944) | -, 0.0638, 0.1216 |
| 0.40 | 0.7, + | uncorrected | 119 of 120 (2 of 2; 117 of 118) | 943 of 960 (13 of 16; 930 of 944) | 932 of 960 (12 of 16; 920 of 944) | 0.0457, 0.1035, 0.1035 |
| 0.40 | 0.7, - | corrected | 120 of 120 (2 of 2; 118 of 118) | 955 of 960 (11 of 16; 944 of 944) | 942 of 960 (9 of 16; 933 of 944) | -, 0.0060, 0.1216 |
| 0.40 | 0.7, - | uncorrected | 119 of 120 (2 of 2; 117 of 118) | 946 of 960 (13 of 16; 933 of 944) | 942 of 960 (13 of 16; 929 of 944) | 0.0457, 0.0518, 0.1035 |
| 0.40 | 0.5, + | corrected | 110 of 110 (0 of 0; 110 of 110) | 880 of 880 (0 of 0; 880 of 880) | 879 of 880 (0 of 0; 879 of 880) | -, -, 0.1414 |
| 0.40 | 0.5, + | uncorrected | 110 of 110 (0 of 0; 110 of 110) | 880 of 880 (0 of 0; 880 of 880) | 873 of 880 (0 of 0; 873 of 880) | -, -, 0.1414 |

### Comparator Q1: width and shift in units of x

| friction (ps) | noise scale | reads | width (standard deviation of u - x) | shift (mean of u - x) | per x: smallest and largest width | per x: smallest and largest shift | thresholds: inputs on the slope; fitted x*, width |
|---|---|---|---|---|---|---|---|
| 0.85 | 0 | 128 | 0.00093 | -0.00019 | 0.00000, 0.00145 | -0.00198, +0.00100 | -0.667: 0, no fit; -0.333: 0, no fit; +0.000: 1, no fit; +0.333: 0, no fit; +0.667: 0, no fit |
| 0.85 | 1 | 2048 | 0.02070 | -0.00153 | 0.01601, 0.02414 | -0.00465, +0.00334 | -0.667: 1, no fit; -0.333: 1, no fit; +0.000: 1, no fit; +0.333: 1, no fit; +0.667: 1, no fit |
| 0.85 | 2 | 1024 | 0.04246 | -0.00693 | 0.03361, 0.05156 | -0.02272, +0.00603 | -0.667: 2, no fit; -0.333: 3, -0.3217, 0.0674; +0.000: 1, no fit; +0.333: 2, no fit; +0.667: 2, no fit |
| 0.40 | 0 | 128 | 0.00129 | +0.00007 | 0.00026, 0.00133 | -0.00168, +0.00130 | -0.667: 0, no fit; -0.333: 0, no fit; +0.000: 0, no fit; +0.333: 0, no fit; +0.667: 0, no fit |
| 0.40 | 1 | 2048 | 0.03001 | -0.00212 | 0.02508, 0.03483 | -0.00790, +0.00282 | -0.667: 1, no fit; -0.333: 1, no fit; +0.000: 1, no fit; +0.333: 2, no fit; +0.667: 1, no fit |
| 0.40 | 2 | 1024 | 0.05776 | -0.00521 | 0.03970, 0.07334 | -0.01949, +0.01491 | -0.667: 3, -0.6623, 0.0797; -0.333: 2, no fit; +0.000: 2, no fit; +0.333: 2, no fit; +0.667: 3, +0.6733, 0.0664 |

Width and shift for every x: `c2_REPORT_TABLES.md`, section 1; `per_x` in the result file has the mean and the standard deviation of u and of u - x.

**On the fits of amendment A4.** Only three thresholds have at least three inputs on the slope, all at scale 2. Their fitted widths (0.067 at 0.85 ps; 0.080 and 0.066 at 0.40 ps) are larger than the standard deviation of u - x
(0.042 and 0.058). The inputs stand 1.7 to 2.4 widths apart there, so a third input lies on the slope only when a read far from the threshold falls on its other side: the rule picks the thresholds with such reads (inferred).
One error function for all five thresholds together (not in the plan) is 0.0213 and 0.0312 wide at scale 1 and 0.0486 and 0.0639 at scale 2. The width to use is the standard deviation of u - x.

### Q1: share of reads above the threshold r, for the inputs where it is neither 0 nor 1 (all inputs below have 0, all above have 1)

| friction (ps) | noise scale | r | x: share (reads) | inputs with a share between 0.02 and 0.98 | fitted x*, width | reads on the wrong side of the threshold (without the reads whose x lies on it: x = 0 at r = 0) |
|---|---|---|---|---|---|---|
| 0.85 | 1 | -0.6667 | -0.7: 0.079 (89) | 1 | no fit | 7 of 2048 |
| 0.85 | 1 | -0.3333 | -0.3: 0.947 (95) | 1 | no fit | 5 of 2048 |
| 0.85 | 1 | +0.0000 | +0.0: 0.518 (112) | 1 | no fit | 0 of 2048 |
| 0.85 | 1 | +0.3333 | +0.3: 0.067 (90) | 1 | no fit | 6 of 2048 |
| 0.85 | 1 | +0.6667 | +0.7: 0.949 (98) | 1 | no fit | 5 of 2048 |
| 0.85 | 2 | -0.6667 | -0.7: 0.236 (55); -0.6: 0.898 (49) | 2 | no fit | 18 of 1024 |
| 0.85 | 2 | -0.3333 | -0.4: 0.146 (48); -0.3: 0.604 (53); -0.2: 0.971 (34) | 3 | -0.3217, 0.0674 | 29 of 1024 |
| 0.85 | 2 | +0.0000 | +0.0: 0.372 (43) | 1 | no fit | 0 of 1024 |
| 0.85 | 2 | +0.3333 | +0.3: 0.083 (36); +0.4: 0.895 (57) | 2 | no fit | 9 of 1024 |
| 0.85 | 2 | +0.6667 | +0.6: 0.057 (53); +0.7: 0.725 (51) | 2 | no fit | 17 of 1024 |
| 0.40 | 1 | -0.6667 | -0.7: 0.126 (103); -0.6: 0.990 (97) | 1 | no fit | 14 of 2048 |
| 0.40 | 1 | -0.3333 | -0.3: 0.883 (103) | 1 | no fit | 12 of 2048 |
| 0.40 | 1 | +0.0000 | +0.0: 0.520 (100); +0.1: 0.991 (106) | 1 | no fit | 1 of 2048 |
| 0.40 | 1 | +0.3333 | +0.3: 0.112 (89); +0.4: 0.953 (106) | 2 | no fit | 15 of 2048 |
| 0.40 | 1 | +0.6667 | +0.6: 0.010 (100); +0.7: 0.840 (81) | 1 | no fit | 14 of 2048 |
| 0.40 | 2 | -0.6667 | -0.8: 0.018 (55); -0.7: 0.429 (35); -0.6: 0.735 (34); -0.5: 0.974 (39) | 3 | -0.6623, 0.0797 | 26 of 1024 |
| 0.40 | 2 | -0.3333 | -0.4: 0.167 (48); -0.3: 0.746 (63) | 2 | no fit | 24 of 1024 |
| 0.40 | 2 | +0.0000 | -0.1: 0.105 (38); +0.0: 0.533 (45); +0.1: 0.983 (58) | 2 | no fit | 5 of 1024 |
| 0.40 | 2 | +0.3333 | +0.3: 0.163 (43); +0.4: 0.837 (49) | 2 | no fit | 15 of 1024 |
| 0.40 | 2 | +0.6667 | +0.6: 0.140 (50); +0.7: 0.667 (51); +0.8: 0.966 (58) | 3 | +0.6733, 0.0664 | 26 of 1024 |

## 4. The stored state, details

**The loop** (`loop4.py` of part 1, driven by `c2_state.py`). The kernel stops one record block (0.037 units) after the read end 42.864 of
slot k. The stage takes v[k] = Re(exp(-i theta) x sum of the arms' y), adds its random number, counts the thresholds below the sum, and the level of
the named arm for slot k+1 is changed in the table on the card. The run goes on from the stored state. The edge to the new level starts at 51.0,
8.1 units after the read end. Nothing in the kernel is changed. The random number is (standard normal number) x s_stage x (spread of the set's
tuning rows at noise scale 1, read end 42.864); its generator is default_rng([seed of the group's first arm, 5]), one number per slot.
Stored for every slot of a loop row: v, the random number, the decoded level and the level written (`stage_v`, `stage_random`, `stage_level`, `stage_written`).

**What is counted.**

- ACC, wrong updates: the decision of a counted slot (1 to 24; in the long hold 1 to 96) against a XOR b of the levels that the two arms really held
  in that slot. The decision of slot 24 (96) has no slot to be written into; it is counted as a decision. The decision of slot 0, which is written
  into slot 1, is given apart (`update_of_slot_0`).
- ACC, reads against the ideal sequence: the same decision against a_ideal XOR b, where a_ideal follows from the start value and the sequence b alone.
- SER, sum bits (level 1 or 3) and carries (level at least 2): against the exact addition of the two words. All 8 carries of a word are counted; 7 of
  them are written into c. A word is wrong if any of its 8 sum bits or its last carry is wrong.

### Test of the loop (before any row that is counted; noise off, s_stage = 0; loop rows against rows without the loop that are given the same bits)

```text
[12:46:53] loop test ACC: 555 s gone, about 78 s
[12:47:38] LOOP TEST ACC: 16 arm rows; the levels that the stage wrote are the ideal ones: True; largest difference of an output, speed or density between loop and plain rows: 0.0e+00: PASSED (limit 1e-9)
[12:47:38] loop test ACC done in 45 s
[12:47:38] loop test SER: 600 s gone, about 57 s
[12:48:09] LOOP TEST SER: 24 arm rows; the levels that the stage wrote are the ideal ones: True; largest difference of an output, speed or density between loop and plain rows: 0.0e+00: PASSED (limit 1e-9)
[12:48:09] loop test SER done in 31 s
```

A second test, not in the plan: 62 loop rows with noise (scale 1, s_stage 1; 32 of ACC, 30 of SER) were run again as rows without the loop with the levels that the stage had written. Largest difference 0.0 (`logs\c2_replay.txt`).

### Thresholds and margins of the sets (single-arm rule, read end 42.864), and the levels that occurred in the tuning rows without noise

| set | works | axis (deg) | single arm: bit 0 from, to; bit 1 from, to | level: bounds L, U; occurred from, to (slots) | thresholds | margins | spread | F | rule of 1.1: axis, margins | inside the bounds | other read ends: smallest margin, F |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ACC-85 | yes | 326.0 | -0.2417, -0.2413; 0.3701, 0.3718 | 0: -0.4834, -0.4825; -0.4834, -0.4826 (33)<br>1: 0.1284, 0.1305; 0.1288, 0.1302 (64)<br>2: 0.7402, 0.7436; 0.7402, 0.7435 (31) | -0.1771, 0.4354 | 0.3055, 0.3048 | 0.00875 | 34.89, 34.82 | 326.0; 0.3057, 0.3050 | yes | 38.864: 0.3044, 34.84; 46.864: 0.2554, 30.58 |
| ACC-40 | yes | 318.5 | -0.1655, -0.1652; 0.2529, 0.2541 | 0: -0.3310, -0.3303; -0.3310, -0.3303 (30)<br>1: 0.0874, 0.0889; 0.0875, 0.0888 (65)<br>2: 0.5058, 0.5081; 0.5063, 0.5081 (33) | -0.1215, 0.2973 | 0.2088, 0.2084 | 0.00897 | 23.28, 23.23 | 318.5; 0.2089, 0.2087 | yes | 38.864: 0.2079, 24.19; 46.864: 0.1407, 17.54 |
| SER-85 | yes | 326.0 | -0.2417, -0.2413; 0.3701, 0.3718 | 0: -0.7251, -0.7238; -0.7250, -0.7238 (15)<br>1: -0.1133, -0.1107; -0.1126, -0.1113 (43)<br>2: 0.4985, 0.5023; 0.4989, 0.5019 (56)<br>3: 1.1103, 1.1154; 1.1112, 1.1146 (14) | -0.4185, 0.1939, 0.8063 | 0.3053, 0.3046, 0.3040 | 0.00945 | 32.31, 32.24, 32.17 | 326.0; 0.3056, 0.3051, 0.3046 | yes | 38.864: 0.3032, 30.10; 46.864: 0.2361, 22.64 |
| SER-40 | yes | 318.5 | -0.1655, -0.1652; 0.2529, 0.2541 | 0: -0.4965, -0.4955; -0.4963, -0.4955 (14)<br>1: -0.0781, -0.0763; -0.0778, -0.0764 (39)<br>2: 0.3403, 0.3430; 0.3404, 0.3429 (51)<br>3: 0.7586, 0.7622; 0.7590, 0.7622 (24) | -0.2868, 0.1320, 0.5508 | 0.2087, 0.2083, 0.2078 | 0.00984 | 21.21, 21.16, 21.12 | 318.5; 0.2088, 0.2084, 0.2080 | yes | 38.864: 0.2072, 22.25; 46.864: 0.1159, 10.74 |

### The loop rows one by one

| set | rows | s_stage | scale | wrong level | lowest right (of the margin) | spread of v; of v + stage | smallest F of these rows | update of slot 0: wrong of | largest speed, lowest density |
|---|---|---|---|---|---|---|---|---|---|
| ACC-85 | toggle | 0 | 0 | 0 of 48 | 0.999 | 0.00000; 0.00000 | - | 0 of 2 | 0.3483, 0.466 |
| ACC-85 | hold | 0 | 0 | 0 of 48 | 0.998 | 0.00000; 0.00000 | - | 0 of 2 | 0.3456, 0.466 |
| ACC-85 | hold_96 | 0 | 0 | 0 of 192 | 0.998 | 0.00000; 0.00000 | - | 0 of 2 | 0.3456, 0.466 |
| ACC-85 | toggle | 0 | 1 | 0 of 768 | 0.892 | 0.00842; 0.00842 | 36.19 | 0 of 32 | 0.3965, 0.397 |
| ACC-85 | toggle | 1 | 1 | 0 of 768 | 0.876 | 0.00866; 0.01254 | 35.21 | 0 of 32 | 0.3970, 0.394 |
| ACC-85 | toggle | 0 | 2 | 0 of 768 | 0.820 | 0.01696; 0.01696 | 17.98 | 0 of 32 | 0.4202, 0.338 |
| ACC-85 | toggle | 1 | 2 | 0 of 768 | 0.745 | 0.01742; 0.01963 | 17.50 | 0 of 32 | 0.4230, 0.334 |
| ACC-85 | hold | 0 | 1 | 0 of 384 | 0.934 | 0.00882; 0.00882 | 34.55 | 0 of 16 | 0.3932, 0.405 |
| ACC-85 | hold | 1 | 1 | 0 of 384 | 0.866 | 0.00859; 0.01241 | 35.48 | 0 of 16 | 0.4017, 0.406 |
| ACC-85 | hold | 0 | 2 | 0 of 384 | 0.818 | 0.01735; 0.01735 | 17.57 | 0 of 16 | 0.4221, 0.331 |
| ACC-85 | hold | 1 | 2 | 0 of 384 | 0.775 | 0.01727; 0.01922 | 17.65 | 0 of 16 | 0.4235, 0.344 |
| ACC-85 | hold_96 | 1 | 1 | 0 of 384 | 0.895 | 0.00823; 0.01185 | 37.02 | 0 of 4 | 0.3914, 0.406 |
| ACC-85 | hold_96 | 1 | 2 | 0 of 384 | 0.822 | 0.01705; 0.01957 | 17.88 | 0 of 4 | 0.4220, 0.319 |
| ACC-40 | toggle | 0 | 0 | 0 of 48 | 0.999 | 0.00000; 0.00000 | - | 0 of 2 | 0.3486, 0.488 |
| ACC-40 | hold | 0 | 0 | 0 of 48 | 0.999 | 0.00000; 0.00000 | - | 0 of 2 | 0.3486, 0.488 |
| ACC-40 | hold_96 | 0 | 0 | 0 of 192 | 0.999 | 0.00000; 0.00000 | - | 0 of 2 | 0.3486, 0.487 |
| ACC-40 | toggle | 0 | 1 | 0 of 768 | 0.873 | 0.00841; 0.00841 | 24.77 | 0 of 32 | 0.4047, 0.422 |
| ACC-40 | toggle | 1 | 1 | 0 of 768 | 0.797 | 0.00868; 0.01273 | 24.01 | 0 of 32 | 0.4031, 0.423 |
| ACC-40 | toggle | 0 | 2 | 0 of 768 | 0.760 | 0.01729; 0.01729 | 12.05 | 0 of 32 | 0.4249, 0.303 |
| ACC-40 | toggle | 1 | 2 | 0 of 768 | 0.679 | 0.01696; 0.01950 | 12.29 | 0 of 32 | 0.4290, 0.012 |
| ACC-40 | hold | 0 | 1 | 0 of 384 | 0.873 | 0.00882; 0.00882 | 23.63 | 0 of 16 | 0.4081, 0.424 |
| ACC-40 | hold | 1 | 1 | 0 of 384 | 0.778 | 0.00839; 0.01207 | 24.84 | 0 of 16 | 0.4052, 0.422 |
| ACC-40 | hold | 0 | 2 | 0 of 384 | 0.809 | 0.01628; 0.01628 | 12.80 | 0 of 16 | 0.4277, 0.230 |
| ACC-40 | hold | 1 | 2 | 0 of 384 | 0.724 | 0.01679; 0.01869 | 12.41 | 0 of 16 | 0.4254, 0.271 |
| ACC-40 | hold_96 | 1 | 1 | 0 of 384 | 0.795 | 0.00874; 0.01335 | 23.86 | 0 of 4 | 0.4021, 0.429 |
| ACC-40 | hold_96 | 1 | 2 | 0 of 384 | 0.771 | 0.01585; 0.01877 | 13.15 | 0 of 4 | 0.4288, 0.064 |
| SER-85 | words | 0 | 0 | 0 of 64 | 1.001 | 0.00000; 0.00000 | - | - | 0.3482, 0.467 |
| SER-85 | words | 0 | 1 | 0 of 1024 | 0.875 | 0.01047; 0.01047 | 29.04 | - | 0.3908, 0.409 |
| SER-85 | words | 1 | 1 | 0 of 1024 | 0.829 | 0.01046; 0.01390 | 29.05 | - | 0.3953, 0.404 |
| SER-85 | words | 0 | 2 | 0 of 1024 | 0.771 | 0.02171; 0.02171 | 14.00 | - | 0.4228, 0.321 |
| SER-85 | words | 1 | 2 | 0 of 1024 | 0.762 | 0.02118; 0.02332 | 14.35 | - | 0.4268, 0.258 |
| SER-40 | words | 0 | 0 | 0 of 64 | 1.001 | 0.00000; 0.00000 | - | - | 0.3485, 0.488 |
| SER-40 | words | 0 | 1 | 0 of 1024 | 0.828 | 0.01037; 0.01037 | 20.04 | - | 0.4055, 0.418 |
| SER-40 | words | 1 | 1 | 0 of 1024 | 0.780 | 0.01025; 0.01406 | 20.28 | - | 0.4088, 0.424 |
| SER-40 | words | 0 | 2 | 0 of 1024 | 0.726 | 0.02111; 0.02111 | 9.85 | - | 0.4269, 0.245 |
| SER-40 | words | 1 | 2 | 0 of 1024 | 0.663 | 0.02091; 0.02284 | 9.94 | - | 0.4264, 0.234 |

Lost rows: none

Wrong decisions, one by one: none

## 5. Checks

- **What was taken over at 17:46** and how it was checked: the tables, the frozen cases, the frozen thresholds, the rows of Q3-85, the test of the loop, the rows of
  ACC-85 at noise scale 1 (logs that show the end of their runs: `logs\c2_tables.log`, `logs\c2_job1.log`). Read: all programs of part 2; of part 1 `arms4.py`, `loop4.py`, `ladder.py`, `read4.py`, the array version of the
  scheme (`cell4.py`: how the width enters the noise and the contact, the edge between two levels, the read, the rule for a loss) and the reference rows of `drive4.py`. Not read again: the kernel for the card (`cell4_gpu.py`), which agrees with the array
  version to 1.0e-14 in part 1's test TC5, and `lin4.py`, `make4.py`, `tests4.py`. The loop test of part 1
  (`loop4.py`, 32 rows with noise) was repeated at 17:47:50: largest difference 0.0 (`logs\c2_looptest_part1.txt`). One statement of the earlier report text was wrong and is corrected in section 2 (the place of the largest speed).
- **Stored rows run again after the restart of the PC** (`c2_repeat.py`; no count uses these rows):

```text
[18:09:00] v0 rows (8), Q3-85 (44, noise scales 0, 1, 2), tuning rows of ACC-40 and SER-85 (16): 68 rows again; largest difference of an output y 0.0e+00, of the largest speed or the lowest density 0.0e+00: PASSED (the same to the last stored digit)
[18:09:07] held rows of the tables (12 of A85, 12 of A85S): 24 rows again; largest difference of an output y 0.0e+00, of the largest speed or the lowest density 0.0e+00: PASSED (the same to the last stored digit)
[18:09:41] loop rows of ACC-85, noise scale 1, s_stage 1, with the loop closed again (4 groups): 8 rows again; largest difference of an output y 0.0e+00, of the largest speed or the lowest density 0.0e+00: PASSED (the same to the last stored digit)
[18:09:41] the stage's reads, random numbers, decisions and written levels of these 4 groups are the same: True
```

- **Second count** with plain loops (`c2_recheck.py`, written by the first subagent of this part): it makes the tables, cases, thresholds, the stage's random numbers and every
  decision again from the rows and compares all counts with the result file.

```text
stage: 19856 decisions made again; largest difference of the stage's random number from its seed: 4.2e-17, of v: 1.6e-12
0 differences; 4 s; 2026-12-24 19:40:33
```

- **Third count** (`scratch\c2_own_check.py`, written by the second subagent from the plan's text and the raw rows, no module of this folder): the same counts for every set of Q2, Q3, ACC and SER (`logs\c2_own_check.txt`;
  compared with the result file by program, 98 entries, 0 differences, `logs\c2_own_compare.txt`).
- **Every row against the plan** (`scratch\c2_rows_check.py`: number of rows, names, seeds, widths, contacts, noise strengths, order of the points, sequences, records of the stage):

```text
7692 arm rows in the counted sets, 7332 noise seeds, all different: True; none of the 4096 seeds of part 1's rows among them: True; every row name once: True
rows lost: none
points that do not agree with the plan or c2_ROWS3.md: none
```

- **Every file against the SHA-256 of the moment it was written, and the order in time** (`scratch\c2_frozen_check.py`):

```text
frozen files (7): c2_cases.json as frozen; c2_tables.json as frozen; c2_tables_A85S.json as frozen; rows\c2_choice_ACC-40.json as frozen; rows\c2_choice_ACC-85.json as frozen; rows\c2_choice_SER-40.json as frozen; rows\c2_choice_SER-85.json as frozen
row files: 61 in the logs of the runs with number of rows and SHA-256, 61 in the folder; not in a log: none; different now: none; arm rows in all: 8260
order in time: tables frozen 12:34:31 < first analogue row (v0) 12:37:39 < cases frozen 12:38:14 < first row of a grid 12:38:15: True; thresholds of the four sets frozen 12:46:53 <= loop test 12:46:53 < first loop rows that are counted 12:48:09: True
```

- **The noises of the arms of one group are independent** (`scratch\c2_arms_independent.py`):

```text
90 correlations between two arms: in units of their chance (1/sqrt(reads)) mean +0.02, root mean square 1.00, largest 2.66 (independent arms: 0, 1).
```

- **The result file against `result_schema3.md`** (`scratch\c2_schema_check.py`):

```text
part 1's sets and keys unchanged: True | new sets ['ACC-85', 'ACC-40', 'SER-85', 'SER-40'] with [10, 10, 4, 4] tests | tables 10, Q1 6 (planned 4, and 2 without noise), Q2 36 of 36, Q3 34 of 34 | points that do not follow the schema: none
```

- **Closing checks** (rule 3; `c2_closing.py`): both packages against the hash lists of round 3, round 1's folder, and the other folders that are read only:

```text
part6 package: 601 files in the list, 601 files there; different 0, missing 0, new 0; folders __pycache__: 0
part5 package: 665 files in the list, 665 files there; different 0, missing 0, new 0; folders __pycache__: 0
round 1 (part7\model): 1900 files, newer than 24 December 2026 03:50 JST: 0
round 2, this code (part7\model2\second): 376 files, newer than 24 December 2026 11:01 JST: 0
round 2, common files without the lock's state files (part7\model2\common): 7 files, newer than 24 December 2026 11:01 JST: 0
contact test (part7\contact): 883 files, newer than 24 December 2026 11:01 JST: 0
part 1's files in this folder: 55 in the table of REPORT.md, different or missing now: 0 
files of this folder changed after 12:30 JST that are not part 2's (c2_..., REPORT_C2.md, notes.md): 0 
folders __pycache__: my folder 0, round 2's folder of this code 0, contact test 0
checked 2026-12-24 19:46:47
```

## 6. Part V's sequence for b

Found in two places, and it is the one that amendment A6 quotes: `0 0 1 0 1 1 0 0 0 1 0 1 0 0 1 1 0 1 0 0 0 0 1 0` (24 bits).

- Part V's text, Appendix A.9 (`part5\manuscript\part5.md`, line 634; looked up again after the change of the subagent).
- Part V's package: `ha\ha_jobs.py`, line 213 (list `tog`), and the job file of the large batch, `ha\r11_jobs\r11_acc_x0.95_s32.json`: 65 rows with
  this sequence (1 without noise, 32 + 32 with noise) and 32 rows with b = 0 (16 + 16).

How Part V counted its rows (`recount\recount.py`, function `accumulator`): 24 slots per row; every slot's register read against the ideal
sequence a[k+1] = a[k] XOR b[k] from the written start, and 23 updates per row against the register's own read in the slot before. Here 24 updates per row are counted: the decision of the last slot is counted too.

## 7. Readings taken where the plan leaves room

- v0 is the third slot of a held row, the same slot as in the tables. For "uncorrected", x = 0 is the level 1/2, and v0 is measured there.
- "An input changes from slot to slot": in the grids both inputs change at every slot; in Q1 x never repeats.
- ACC: even groups start with a = 1, odd ones with a = 0.
- A row that is lost would let the stage decide level 0. It did not occur.
- Additions that no count of the plan uses: the noise-free rows of Q1, two noise-free groups for the hold of 96 slots, the replay and the repeat.

## 8. What I would change in the plan, and why (everything was run as the plan says)

1. **The thresholds of the ladder.** Part II's T = (sqrt(w) + sqrt(1-w))/3 does not stand in the middle between the neighbouring values of abs(y) on the grid. For w = 0.7 these are 0.4183 and 0.5477, their middle is 0.4830, T is 0.4615.
   The stored reads of the corrected ladder, read again with thresholds in the middle (no new row), have at scale 1 0 wrong in place of 3 (0.85 ps), 4 in place of 4 (0.40 ps), and on A85S 0 in place of 3 and 3 in place of 8, of 1,000 each. For w = 0.5
   (middle 0.5303) even the uncorrected ladder has 0 wrong at scale 1 in place of 20 and 3 (`c2_REPORT_TABLES.md`, section 1).
2. **The rule for a fit in Q1** (A4) picks the thresholds at which a read far from the threshold fell on its other side (section 3). One fit for all thresholds together, or none, would be better.
3. **The noise of the stage.** s_stage = 1 cannot show where the loop begins to fail. Sets with s_stage = 4, 8 and 12 would (point 11 of section 1).
4. **The widths** 1.2088 and 0.7912 should read 1.2087 and 0.7913 by the plan's own rule. It has no effect here (section 2).

## 9. Time on the card

| job (tag) | held the card (s) | exit code | log |
|---|---|---|---|
| second_c2_tables | 43 | 0 | `logs\c2_tables.log` |
| second_c2_1 | 829 | 0 | `logs\c2_job1.log` |
| second_c2_3 | 782 | 0 | `logs\c2_job3.log` |
| second_c2_4 | 834 | 0 | `logs\c2_job4.log` |
| second_c2_5 | 856 | 0 | `logs\c2_job5.log` |
| second_c2_6 | 723 | 0 | `logs\c2_job6.log` |
| second_c2_7 | 845 | 0 | `logs\c2_job7.log` |
| second_c2_8 | 846 | 0 | `logs\c2_job8.log` |
| second_c2_9 | 331 | 0 | `logs\c2_job9.log` |

Together 6089 s = 101.5 minutes in 9 jobs.

## 10. Data files

| file | bytes | last written | SHA-256 |
|---|---|---|---|
| `c2_result3_second.json` | 1295454 | 24 Dec 19:40:29 | `2078e2c5b7856664422c937abd874e47504f2816578b2fda0fecf8cc2ed28648` |
| `c2_tables.json` | 45790 | 24 Dec 12:34:31 | `e72a16be5aaba3b161cb806c16befc91c5300de822626484481bf9792d44c364` |
| `c2_tables_A85S.json` | 30648 | 24 Dec 12:34:31 | `605ebcad46b533d6517884e8c136c02eb6c210bb4de100e4709dfb30bd61fdd2` |
| `c2_cases.json` | 13515 | 24 Dec 12:38:14 | `badd8794fe9fd8a0ebaedb116a469c6e33896868128c32f9b685fc572d8267d9` |
| `c2_ROWS3.md` | 21817 | 24 Dec 19:42:01 | `d5137e2c768b98b0bba1cec8d1125a6bfcd0aea0e41b3094bfc58efea36ef203` |
| `rows\c2_table_A85_01.json` | 350336 | 24 Dec 12:33:54 | `fb4d007bffdb5796b057da1db90ebe58e6a2224df4b73f2b155efd1d780d4e9a` |
| `rows\c2_table_A85S_01.json` | 320774 | 24 Dec 12:34:08 | `971742deb582afbcd1c94fe74afe8f89d53edc2a9abca493237e57b47e4814c2` |
| `rows\c2_zero_01.json` | 114362 | 24 Dec 12:38:14 | `0fdb7f304cb14de441d9b7067f65d1266a8186ea2065af77ca29b24b5e0b2146` |
| `rows\c2_Q3-85_01.json` | 1865905 | 24 Dec 12:41:11 | `f347a2a405e98a1cfa794f79907bb9693acdd0220bd75b1ee87fe41519e0571c` |
| `rows\c2_Q3-85_02.json` | 1819986 | 24 Dec 12:44:08 | `eb0014cc0a7d96f6376b53bb2f4dd2c5e68c39f4a3e49cb2a116b6bc677596a1` |
| `rows\c2_Q3-85_03.json` | 533126 | 24 Dec 12:45:15 | `23ae80f5ea72735c9ea868b94b476b781690044dd4600285e683bffcc1e251c4` |
| `rows\c2_tune_ACC-85_01.json` | 204815 | 24 Dec 12:46:52 | `d82155ca0924bf1f27b8cfaa636d8e4972040f65bdef9113137086d1def314af` |
| `rows\c2_tune_ACC-40_01.json` | 205052 | 24 Dec 12:46:52 | `397dc9e6580161929f50410cbc74ba2b4e98e4e2710312d9ed49bb629fcba9d6` |
| `rows\c2_tune_SER-85_01.json` | 306901 | 24 Dec 12:46:52 | `efaeb9682bd8f49a49e3fe872599a7744bc4d8afab2f7a94b45d3202b33548dd` |
| `rows\c2_tune_SER-40_01.json` | 307287 | 24 Dec 12:46:52 | `f22d0baffe7f2c669efc0c4e74b498e827be04d7c43cdea6ed9e8f485ddd5bd1` |
| `rows\c2_choice_ACC-85.json` | 5221 | 24 Dec 12:46:52 | `cbcd466106499e9d1a6d18123b3ee4d101d19651b2c9718a6bb7241c5e06c000` |
| `rows\c2_choice_ACC-40.json` | 5221 | 24 Dec 12:46:53 | `482314ff76392728b29730f9c8b16c47fbfac49547c9a488202bab8d04d44783` |
| `rows\c2_choice_SER-85.json` | 6245 | 24 Dec 12:46:53 | `cbae362f29e74b72854934a1630aca947f80ad978c22841c867dbd6df7deecb8` |
| `rows\c2_choice_SER-40.json` | 6266 | 24 Dec 12:46:53 | `e0c24af2e2c49d516f3fc1fe3a86fae7f7c88ab3fd7ef6b60b0d24dc1137e602` |
| `rows\c2_loop_ACC-85_01.json` | 77327 | 24 Dec 12:47:38 | `1647eba18c68196b9dbff439826bf51fc1ea25204f7180c3339caebc93b7f7ad` |
| `rows\c2_loop_ACC-40_01.json` | 77371 | 24 Dec 12:47:38 | `9a28bf124acdf49eb9a07bcf372802890e365aafa3c51d4ec89698c57c15de92` |
| `rows\c2_plain_ACC-85_01.json` | 74624 | 24 Dec 12:47:38 | `d2e73181423e86ca97716f95861bdcf28945b7c01073210f638e853e7d490044` |
| `rows\c2_plain_ACC-40_01.json` | 74595 | 24 Dec 12:47:38 | `5de411e2e7f406e216f7f79cffbac0331afb8893a94e11fee97f4dc1e9f8694d` |
| `rows\c2_loop_SER-85_01.json` | 80613 | 24 Dec 12:48:09 | `29c90279a390accc3a497529eb7bf0d0a112a55eb4747c985d91ad6e740b7305` |
| `rows\c2_loop_SER-40_01.json` | 80701 | 24 Dec 12:48:09 | `cd091ea672916f34ba735c72667988580fae66de976789487308dcf0a9b73285` |
| `rows\c2_plain_SER-85_01.json` | 77647 | 24 Dec 12:48:09 | `0fa567982af4a1c8757dfebd49cef48b1cd0e6110a259b1c8c6f856cdc61f33e` |
| `rows\c2_plain_SER-40_01.json` | 77669 | 24 Dec 12:48:09 | `9f16e1674a91b02e5e894439b666ecb7c33aed0418f2e2ccb6d0018b08332424` |
| `rows\c2_ACC-85_01.json` | 923689 | 24 Dec 12:49:47 | `3d1f79e0f55cfe08bd5c389d8744e43ac413568ef8288f012439be6b14b0118f` |
| `rows\c2_ACC-85_02.json` | 966639 | 24 Dec 12:51:26 | `cc14612475d6aac2571211daa6223ed0a762a1ccca9239a3651004aaf97a8a60` |
| `rows\c2_ACC-85_03.json` | 923431 | 24 Dec 17:50:23 | `f252d5ab22769b2654ae595800749fe6a3a952149ba169feb626d5d631add52c` |
| `rows\c2_ACC-85_04.json` | 966747 | 24 Dec 17:52:02 | `0871f10381f44fec911a9d0ec927742bab0abf7538c16747aaf218100128c180` |
| `rows\c2_ACC-85_05.json` | 745837 | 24 Dec 17:54:12 | `d226f0d88036f4c0c43f6dbbf7213d52f9042986401f969856ccec728dd0a047` |
| `rows\c2_SER-85_01.json` | 1284585 | 24 Dec 17:56:25 | `1832513cb0d94dc114436e4d157b80f83f32f3706f51b570a5b02c1d7ae3a8ad` |
| `rows\c2_SER-85_02.json` | 1343283 | 24 Dec 17:58:38 | `cc56eeae583cae0fc17898451e363cd85b8b042d8dd11bc34497428dbb9b1cb8` |
| `rows\c2_SER-85_03.json` | 1284183 | 24 Dec 18:00:51 | `e4ed508f959ee1aa0e311e90f8386eb26ec177cfe629d6ebc6eb999517646ba1` |
| `rows\c2_SER-85_04.json` | 1343029 | 24 Dec 18:11:59 | `400eab74eba0fbada89d5363cd9fc231733b3624dbb9527484028e3886dd5ada` |
| `rows\c2_Q3-40_01.json` | 1863258 | 24 Dec 18:14:59 | `2a551b27408831f469b58d60fc8a48579c703da3506fd67336e7d8eb62d8e44c` |
| `rows\c2_Q3-40_02.json` | 1821032 | 24 Dec 18:17:57 | `839956d255ba903ec8ddfd7ff4252197d44873b9d3b01d8b7640fb7b9c26de3e` |
| `rows\c2_Q3-40_03.json` | 533242 | 24 Dec 18:19:05 | `c1d55cf3195980510225da5293e13c6a3d2ca5cdae9e2e30de0b74c0a016756e` |
| `rows\c2_Q2-85_01.json` | 1879560 | 24 Dec 18:22:04 | `20babb32010e3dfcb27d1f140b14070ee7d927bbf08d648f01dae0d55a532d65` |
| `rows\c2_Q2-85_02.json` | 1878582 | 24 Dec 18:35:26 | `7499c590f7401d47635181bde7600a8e5c5a5b8e21da98f66a6aed9a6b39e83c` |
| `rows\c2_Q2-85_03.json` | 1858236 | 24 Dec 18:38:24 | `5b2501867af30721799a700ad6a7afd13b94e468067a18a3ceb2013e3b894476` |
| `rows\c2_Q2-85_04.json` | 1819866 | 24 Dec 18:41:23 | `b53b302143f004019872e41f7139155a77839d917a013958c749df545baea3bb` |
| `rows\c2_Q2-85_05.json` | 1818773 | 24 Dec 18:44:22 | `c561d9fc3c8bf045bf08997f33aec5b17471d460b1dfcff389221b3cacefc105` |
| `rows\c2_Q2-85_06.json` | 1333956 | 24 Dec 18:46:36 | `279bdf3810ff580921774a8279185e2a4132637bcef8bd67600cfa13b799537f` |
| `rows\c2_Q2-40_01.json` | 1877758 | 24 Dec 18:56:00 | `65823c522cd93adf8652a2dc92525ab5087072beb722d5ec47e3b7805f4971d8` |
| `rows\c2_Q2-40_02.json` | 1876891 | 24 Dec 18:58:59 | `91998505d396c6f3a5c06f84f8d9b4773f02bbca307596856147cb19b4b2a1eb` |
| `rows\c2_Q2-40_03.json` | 1859180 | 24 Dec 19:01:58 | `300e9d3f22e62e009ff79f461b6985dd526e175ff4916c391e069e664e89c1a0` |
| `rows\c2_Q2-40_04.json` | 1820659 | 24 Dec 19:04:57 | `b3f94313b56a88bf13ab21583b3b9e6c490874f17f76e5767ef3d5afccdaa4b9` |
| `rows\c2_Q2-40_05.json` | 1819511 | 24 Dec 19:08:37 | `6cdac3a9fa9713dd3b936d29d17390874a505848cc72d48d6e48ab91cca2c82d` |
| `rows\c2_Q2-40_06.json` | 1334155 | 24 Dec 19:10:51 | `35c1999fc30c0e1b658480e36719bdf093f534aecb32c046fd88dbf83a553a62` |
| `rows\c2_ACC-40_01.json` | 924693 | 24 Dec 19:12:32 | `3581e8f19fd2bd4e122900609914ffe5bd9ebe29c2d113e7902f5e0140ce449d` |
| `rows\c2_ACC-40_02.json` | 967697 | 24 Dec 19:14:10 | `7770cded4796573d9be196f6181f92ae053435371217459f2cfe30747e64225f` |
| `rows\c2_ACC-40_03.json` | 924761 | 24 Dec 19:15:49 | `c9b8e481090f1e0cc8000d80556b003809ed9e60a47eb944d8c522827541b82e` |
| `rows\c2_ACC-40_04.json` | 967924 | 24 Dec 19:17:27 | `bc02639a2a17de9d83181d5821cb5942a1ffac7e72e65de60af67a1491d5f889` |
| `rows\c2_ACC-40_05.json` | 746241 | 24 Dec 19:19:36 | `f48fc4cfbc15af2f79d2ac33168d3e77c85aea9009c082b0ae6e2c0cfef59a39` |
| `rows\c2_SER-40_01.json` | 1286465 | 24 Dec 19:22:26 | `a10b510847a69746479a18279df1f6608052a10fd6141a287ecfa1dba7ec533d` |
| `rows\c2_SER-40_02.json` | 1345055 | 24 Dec 19:24:38 | `86165b1c4aa865369e2da02b046be22ad9b4ee0578a251049c80fc5927827bfd` |
| `rows\c2_SER-40_03.json` | 1286670 | 24 Dec 19:26:51 | `40fc088ccb31349a5858c786feee9c144a93bc9333c9fbde388e12177259d5f4` |
| `rows\c2_SER-40_04.json` | 1345204 | 24 Dec 19:29:03 | `b71c189488082e7adb7dd4ceda52f78098a8e7cbe90863192aca3d9c527f3cf9` |
| `rows\c2_Q1-85_01.json` | 1357883 | 24 Dec 19:31:18 | `64ae5c597b6b63ac4f337be2f4596f6a1fa7ae89d1a6bd931ff8eb90e8d4c7b4` |
| `rows\c2_Q1-40_01.json` | 1358685 | 24 Dec 19:33:30 | `b564196f0ca2ab53795ee09e3c942c0d5d01ac07c42592794c35a5e973257152` |
| `rows\c2_Q3G-85_01.json` | 373764 | 24 Dec 19:34:15 | `629631bfcd6304d16f296bd39e9013752bb7515db3597e62837b529c7f1ada65` |
| `rows\c2_Q3G-40_01.json` | 373065 | 24 Dec 19:35:32 | `7d20382f6088388cc5de6f5a4619a6ffb1110bfd2188576891551e4487fc8bf4` |
| `rows\c2_Q3S-85_01.json` | 1396275 | 24 Dec 19:37:24 | `e5b1ce2971e5ffc4f5bff8547dcdc1cbdc6afeaac114de8f5f9fca160016446b` |
| `rows\c2_Q3S-40_01.json` | 1397883 | 24 Dec 19:39:16 | `ad5452bafa3b950dc5b54b1b4268af90ad47c0e19ddedd9c9156910e9d95f7fa` |
| `rows\c2_replay_ACC-85_01.json` | 147095 | 24 Dec 19:39:50 | `9d4a884289c176af2997186e112d36c3be35e8b79ca08cb3048164803c9d9d54` |
| `rows\c2_replay_ACC-40_01.json` | 147270 | 24 Dec 19:39:50 | `508e2f7c3cb57672152a565fbe48564b3e57bde524e53662b1b1cf722ae3e0c4` |
| `rows\c2_replay_SER-85_01.json` | 96006 | 24 Dec 19:40:13 | `8cf146c5c588999589359c9fd475acb91a32a6102f20d09a650d0aa599a45f49` |
| `rows\c2_replay_SER-40_01.json` | 96120 | 24 Dec 19:40:13 | `b32cba809456714daef0d1cd18ab57ddd5e4b019b302d5746668201b11aa023f` |

## Not done

- Nothing that the brief lists is missing: the tables, C4 with Q1, Q2, Q3, the grid of 9 x 9 and Q3 on A85S, and C3 with ACC and SER are complete at both friction times.
- Not run, because neither the plan nor the brief asks for it: levels between the bits on a finer grid (all rows of this part have 518 cells of 1.49 nm); uncorrected rows on the grid of 9 x 9 and on A85S; the loop on arms A85S; more stage noise than
  s_stage = 1; a stage with a delay, a bandwidth or a finite output.
- The analogue sets are read at 42.864 only, as the plan says. Their rows also hold y at 38.864 and 46.864.

## Rule breaks

- At 17:53 and 18:22 I listed the running Python processes with their command lines, to find my own. The list showed names of programs in the folders of other subagents, also of the other code (for example `first\c2_check_tables.py`), and some of
  their settings (arm, friction time, clock). It showed no result. I opened no file there. Later I looked only for my own processes.
- Rule 14 says that nothing of the earlier subagent is overwritten. The files that the brief names (`REPORT_C2.md`, `c2_result3_second.json`) and the tables in `logs\` that the counting programs write were made anew under the same names. Copies of all of
  them as they stood at 12:51 are in `scratch\c2_state_1251`. A section 4 was added to `c2_ROWS3.md`; its sections 1 to 3 are unchanged. Row files, frozen files and programs of the earlier subagent are unchanged.
- Eight times in my lines of `notes.md` were first written without reading the clock (rule 9; wrong by 1 to 84 s). They are corrected there from the outputs and logs of the jobs. The times in this report are from the clock, the logs or the files.
- No other break is known.
