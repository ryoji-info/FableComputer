# Round 3, stage C, part 2: Part VI's first code (lane A): the analogue unit (2.4) and the stored state (2.3)

Written by the subagents of lane A, part 2 (Claude Opus 5.6) on 24 December 2026; this form 2026-12-24 19:00:33 JST. Two subagents had
this task. The first one worked from 12:41:22 and was cut off by a restart of the PC (12:54:45). The second one (who writes this)
began at 17:46:41 and took its folder over (rule 14; section 8 says what was taken over and how it was checked). Every table is made
by `c2_report.py` from the result files. "Scale" is the noise scale: 1 is thermal noise, 2 is twice its amplitude. "Corrected" means
that the levels are set through the table of each arm, "uncorrected" that lambda = (x + 1)/2.

**The full result file is `c2_result3_first.json`.** It holds everything of part 1's `result3_first.json` unchanged, the sets ACC and SER, and the
part "analogue". `result3_first.json` itself is as part 1 left it.

## 1. The analogue unit: wrong reads of all reads

| what is counted | friction (ps) | corrected: no noise | corrected: scale 1 | corrected: scale 2 | uncorrected: no noise | uncorrected: scale 1 | uncorrected: scale 2 |
|---|---|---|---|---|---|---|---|
| Q3, 2-bit ladder, 5 x 5 points, w = 0.7: wrong symbols | 0.85 | **0** of 25 | **1** of 1,000 (0 of 200) | **2** of 200 | **4** of 25 | **156** of 1,000 (33 of 200) | **28** of 200 |
| Q3, 2-bit ladder, 5 x 5 points, w = 0.7: wrong symbols | 0.40 | **0** of 25 | **5** of 1,000 (2 of 200) | **3** of 200 | **2** of 25 | **67** of 1,000 (13 of 200) | **15** of 200 |
| Q3, 2-bit ladder, 5 x 5 points, w = 0.5: wrong symbols | 0.85 | **0** of 25 | **0** of 1,000 (0 of 200) | **0** of 200 | **0** of 25 | **10** of 1,000 (2 of 200) | **10** of 200 |
| Q3, 2-bit ladder, 5 x 5 points, w = 0.5: wrong symbols | 0.40 | **0** of 25 | **0** of 1,000 (0 of 200) | **2** of 200 | **0** of 25 | **1** of 1,000 (1 of 200) | **6** of 200 |
| Q3, 9 x 9 points, w = 0.7: wrong symbols | 0.85 | **0** of 81 | **4** of 324 | not planned | not planned | not planned | not planned |
| Q3, 9 x 9 points, w = 0.7: wrong symbols | 0.40 | **0** of 81 | **7** of 324 | not planned | not planned | not planned | not planned |
| Q3 on strip-read arms A85S, 5 x 5, w = 0.7: wrong symbols | 0.85 | **0** of 25 | **3** of 1,000 (0 of 200) | **3** of 200 | not planned | not planned | not planned |
| Q3 on strip-read arms A85S, 5 x 5, w = 0.7: wrong symbols | 0.40 | **0** of 25 | **7** of 1,000 (0 of 200) | **6** of 200 | not planned | not planned | not planned |
| Q2, sign of the sum, 11 x 11 points, w = 0.7, both weights positive: wrong signs | 0.85 | **0** of 120 | **1** of 960 | **11** of 960 | **3** of 120 | **19** of 960 | **25** of 960 |
| Q2, sign of the sum, 11 x 11 points, w = 0.7, both weights positive: wrong signs | 0.40 | **0** of 120 | **9** of 960 | **25** of 960 | **1** of 120 | **17** of 960 | **23** of 960 |
| Q2, sign of the sum, 11 x 11 points, w = 0.7, weight of B negative: wrong signs | 0.85 | **0** of 120 | **8** of 960 | **14** of 960 | **3** of 120 | **24** of 960 | **27** of 960 |
| Q2, sign of the sum, 11 x 11 points, w = 0.7, weight of B negative: wrong signs | 0.40 | **0** of 120 | **10** of 960 | **33** of 960 | **1** of 120 | **16** of 960 | **22** of 960 |
| Q2, sign of the sum, 11 x 11 points, w = 0.5, both positive: wrong signs | 0.85 | **0** of 110 | **0** of 880 | **0** of 880 | **2** of 110 | **19** of 880 | **18** of 880 |
| Q2, sign of the sum, 11 x 11 points, w = 0.5, both positive: wrong signs | 0.40 | **0** of 110 | **0** of 880 | **3** of 880 | **0** of 110 | **1** of 880 | **2** of 880 |

Q3 on 25 points at scale 1 has 40 reads per point; in brackets the first 8 reads per point (200 reads) counted apart. In Q2 the points with y = 0 are left out;
the two points with |y| = 0.006 are counted here and apart in section 5.2.

Q1, one standard arm as comparator, corrected (definition of A4, in units of M):

| friction (ps) | noise scale | rows | reads | width: standard deviation of u - x | shift: mean of u - x | largest \|u - x\| | width at one x: smallest to largest | shift at one x: smallest to largest | rows lost |
|---|---|---|---|---|---|---|---|---|---|
| 0.85 | no noise | 192 | 3,072 | 0.00092 | -0.00033 | 0.0032 | 0.0001 to 0.0010 | -0.0016 to +0.0003 | 0 |
| 0.85 | 1 | 128 | 2,048 | 0.02098 | -0.00297 | 0.0837 | 0.0166 to 0.0247 | -0.0070 to +0.0010 | 0 |
| 0.85 | 2 | 64 | 1,024 | 0.04076 | -0.00676 | 0.1427 | 0.0319 to 0.0497 | -0.0206 to +0.0053 | 0 |
| 0.40 | no noise | 192 | 3,072 | 0.00107 | -0.00023 | 0.0034 | 0.0002 to 0.0010 | -0.0018 to +0.0005 | 0 |
| 0.40 | 1 | 128 | 2,048 | 0.02967 | -0.00202 | 0.1113 | 0.0243 to 0.0349 | -0.0062 to +0.0048 | 0 |
| 0.40 | 2 | 64 | 1,024 | 0.05721 | -0.00686 | 0.1595 | 0.0440 to 0.0647 | -0.0187 to +0.0121 | 0 |

## 2. The stored state

| set | s_stage | noise scale | groups | wrong updates | reads that differ from the ideal sequence | wrong sum bits | wrong carries | wrong words | rows lost |
|---|---|---|---|---|---|---|---|---|---|
| ACC-85 | 0 | 1 | 32 toggle + 16 hold | **0** of 1,152 | **0** of 1,152 | - | - | - | 0 |
| ACC-85 | 0 | 2 | 32 toggle + 16 hold | **0** of 1,152 | **0** of 1,152 | - | - | - | 0 |
| ACC-85 | 1 | 1 | 32 toggle + 16 hold + 4 hold of 96 slots | **0** of 1,536 | **0** of 1,536 | - | - | - | 0 |
| ACC-85 | 1 | 2 | 32 toggle + 16 hold + 4 hold of 96 slots | **0** of 1,536 | **0** of 1,536 | - | - | - | 0 |
| ACC-40 | 0 | 1 | 32 toggle + 16 hold | **0** of 1,152 | **0** of 1,152 | - | - | - | 0 |
| ACC-40 | 0 | 2 | 32 toggle + 16 hold | **0** of 1,152 | **0** of 1,152 | - | - | - | 0 |
| ACC-40 | 1 | 1 | 32 toggle + 16 hold + 4 hold of 96 slots | **0** of 1,536 | **0** of 1,536 | - | - | - | 0 |
| ACC-40 | 1 | 2 | 32 toggle + 16 hold + 4 hold of 96 slots | **0** of 1,536 | **0** of 1,536 | - | - | - | 0 |
| SER-85 | 0 | 1 | 64 rows of two words | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 | 0 |
| SER-85 | 0 | 2 | 64 rows of two words | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 | 0 |
| SER-85 | 1 | 1 | 64 rows of two words | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 | 0 |
| SER-85 | 1 | 2 | 64 rows of two words | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 | 0 |
| SER-40 | 0 | 1 | 64 rows of two words | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 | 0 |
| SER-40 | 0 | 2 | 64 rows of two words | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 | 0 |
| SER-40 | 1 | 1 | 64 rows of two words | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 | 0 |
| SER-40 | 1 | 2 | 64 rows of two words | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 | 0 |

Wrong updates: the bit that the stage decided in a counted slot is not the XOR of the bits that the two arms held in that slot. Reads:
SUM as read in slot k against the next value of the ideal sequence. Sum bits, carries (8 per word) and words of SER: against the true
sum of the two words. Without noise (4 groups of ACC and 8 of SER at each friction time) nothing is wrong either. By kind of row: section 6.

## 3. What came out

**Stored state** (`c2_loops.json`)

- All four sets work: nothing is wrong without noise and at scale 1, and no row was lost. At scale 2 nothing is wrong either.
- Each noise scale has 5,376 updates of the accumulators and 4,096 sum bits, 4,096 carries and 512 words of the serial adders (both friction
  times together). None is wrong. A count of zero in 4,096 bounds the error rate at 0.07 % (95 % confidence), not lower.
- The distance from an error is said by F and by the closest right decision. With the stage's own random number in the spread, the
  smallest F at scale 1 is 25 to 26 (ACC-85), 17 to 18 (ACC-40), 22 (SER-85) and 14 (SER-40). Without that number it is 34 to 37, 24 to
  25, 29 to 30 and 19 to 20. The closest right decision kept 0.76 of its margin at scale 1 and 0.60 at scale 2 (both in SER-40).
- The stage's random number has the size of the read's own noise (s_stage = 1), so it lowers F by about sqrt(2) at scale 1.
- The bit does not fade. The stage writes the full level anew in every slot. In the hold of 96 slots F is that of the short rows (36.0
  against 34.5 to 36.8 at 0.85 ps, 24.0 against 23.8 to 24.8 at 0.40 ps, scale 1).

**The analogue unit with its tables** (`c2_analogue.json`)

- Without noise every symbol and every sign is right: at both friction times, for both weights, on the grids of 5 x 5, 9 x 9 and 11 x 11,
  and on the arms A85S. The read misses y by at most 0.0076.
- At scale 1 the ladder with equal weights (w = 0.5) reads no symbol wrong in 1,000 at either friction time. With w = 0.7 it reads 1 of 1,000 wrong
  at 0.85 ps and 5 of 1,000 at 0.40 ps. In the first 8 reads per point that is 0 and 2 of 200.
- Where the misses are. At w = 0.7 the two points (0.5, 0) and (-0.5, 0) have |y| = 0.4183, and the threshold stands at 0.4615. The
  noise of the read is 0.021 in y at 0.85 ps and 0.030 at 0.40 ps. So these two points lie only 2.0 and 1.4 noise widths from a threshold. They
  take 5 of the 6 misses of the arms A85 on 25 points at scale 1. At w = 0.5 the closest points lie 5.6 and 4.0 noise widths away.
- The counts are those that Gaussian noise of the measured size gives. For the eight corrected cases of Q3 at scale 1 together it gives 22.3 wrong
  symbols; 27 were counted (chance about 5).
- The grid of 9 x 9 has points twice as close to a threshold (0.022): 4 of 324 and 7 of 324 are wrong at scale 1.
- The arms A85S do the same as A85 within chance: 3 and 7 of 1,000 at w = 0.7.
- Signs. At 0.85 ps and scale 1 every wrong sign belongs to the two points with |y| = 0.006 (9 of their 32 reads). All 2,768 reads at larger |y|
  are right. At 0.40 ps 6 of 2,768 are wrong, all at |y| below 0.06.

**Without the tables**

- With w = 0.7 the unit is wrong already without noise: 4 of 25 symbols at 0.85 ps and 2 of 25 at 0.40 ps. At scale 1 it reads 156 and 67 of 1,000 wrong.
  With w = 0.5 no symbol is wrong without noise, but 10 and 1 of 1,000 at scale 1.
- The read misses y by up to 0.26 (0.85 ps) and 0.13 (0.40 ps) without noise. So the table is needed, above all at 0.85 ps.

**One arm as comparator (Q1)**

- The width is 0.0210 M at 0.85 ps and 0.0297 M at 0.40 ps at scale 1, and 0.041 and 0.057 M at scale 2. Without noise the same rows have 0.0009
  and 0.0011 M; that is what a table of held levels misses when the level changes in every slot (at most 0.0034 M; A7 names 0.007 M).
- The mean output lies a little too low with noise: the shift is -0.0030 and -0.0020 M at scale 1, and -0.007 M at scale 2 at both friction times.
  Without noise it is -0.0003 and -0.0002 M. So the noise itself makes this shift. It is a seventh of the width at 0.85 ps and a fifteenth at
  0.40 ps. Nothing was corrected for it.
- The noise is larger at the lower end of x than at the upper end: 0.023 against 0.018 M at 0.85 ps, scale 1 (section 5).

**One count that is off its expectation.** Uncorrected, w = 0.5, 0.85 ps, scale 1: 10 wrong symbols were counted, and the noise around the reads without noise
gives 23. The points (0, 0.5) and (0.5, 0) lie there only 0.011 and 0.012 from the threshold, that is half a noise width. Their mean reads with noise are 0.007 and
0.011 lower than the read without noise (chance 0.003 each). Q1 gives a shift of 0.004 to 0.005 for two arms at such levels, which would make it about 17. I take the rest
for chance (about two standard deviations); this is inferred.

## 4. The tables of 2.4: definition and hash

**Definition.** One table belongs to one arm: a width W with its own g_c = 0.5279 W0/W, a friction time, the nominal clock. For each
of the 41 levels lambda = 0, 0.025 ... 1 one row of three slots runs without noise, with this level in all three slots. y(lambda) is the
output of the third slot at the read end 42.864 (odd part of the two ends). P0 = y(0), P1 = y(1), theta_i = arg(P1 - P0),
M_i = |P1 - P0|/2, u(lambda) = Re((y - (P0 + P1)/2) exp(-i theta_i))/M_i. **The inverse** Lambda_i(x) is the monotone cubic
interpolation (PCHIP of scipy: derivatives by Fritsch and Butland's weighted harmonic mean) through the 41 points (u_k, lambda_k).
Uncorrected: lambda = (x + 1)/2. A negative weight is the table read at -x.

**Frozen.** The six tables are one file, `c2_tables.json`, SHA-256 `4927dcd182ddf9136633446cb5fd64a55c376c8263efad4279d16bb9c6041b00`, frozen 12:51:40 JST.
The four tables of the arms A85S (last line of 2.4) are `c2_tables_strip.json`, frozen 12:51:51. The first analogue row ran at 18:01:17. Neither file
was changed afterwards (`c2_verify.py`).

| arm | friction (ps) | clock | W / W0 | g_c | P0 (re, im) | P1 (re, im) | theta (deg) | M | u at lambda 0.25, 0.5, 0.75 | steps of u: smallest, largest | largest part across the line (M) | largest speed, lowest density |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A85 | 0.85 | 0.185 | 1.0000 | 0.5279 | -0.518231, -0.336138 | -0.006873, -0.682531 | -34.1137 | 0.308819 | -0.6876, -0.1193, +0.5324 | 0.0183, 0.0667 | 0.641 | 0.3536, 0.4663 |
| A85 | 0.85 | 0.185 | 1.2088 | 0.4367 | -0.524226, -0.335618 | -0.005238, -0.687093 | -34.1071 | 0.313402 | -0.6891, -0.1202, +0.5315 | 0.0180, 0.0668 | 0.642 | 0.3593, 0.4629 |
| A85 | 0.85 | 0.185 | 0.7912 | 0.6672 | -0.509616, -0.336814 | -0.009319, -0.675551 | -34.1008 | 0.302093 | -0.6847, -0.1166, +0.5346 | 0.0187, 0.0667 | 0.640 | 0.3450, 0.4712 |
| A85 | 0.40 | 0.255 | 1.0000 | 0.5279 | -0.526367, -0.346327 | -0.210294, -0.626708 | -41.5754 | 0.211256 | -0.5313, +0.0424, +0.5914 | 0.0323, 0.0586 | 0.510 | 0.3518, 0.4861 |
| A85 | 0.40 | 0.255 | 1.2088 | 0.4367 | -0.529739, -0.346444 | -0.209869, -0.629968 | -41.5529 | 0.213719 | -0.5325, +0.0417, +0.5912 | 0.0323, 0.0587 | 0.512 | 0.3562, 0.4829 |
| A85 | 0.40 | 0.255 | 0.7912 | 0.6672 | -0.521411, -0.346096 | -0.210878, -0.621785 | -41.5984 | 0.207626 | -0.5294, +0.0439, +0.5919 | 0.0323, 0.0585 | 0.508 | 0.3449, 0.4906 |
| A85S | 0.85 | 0.26 | 1.2088 | 0.4367 | -0.494787, -0.296368 | -0.005900, -0.621570 | -33.6314 | 0.293584 | -0.7055, -0.1315, +0.5301 | 0.0153, 0.0679 | 0.665 | 0.3485, 0.4698 |
| A85S | 0.85 | 0.26 | 0.7912 | 0.6672 | -0.482263, -0.296986 | -0.010772, -0.611933 | -33.7421 | 0.283502 | -0.6994, -0.1254, +0.5346 | 0.0162, 0.0678 | 0.661 | 0.3323, 0.4965 |
| A85S | 0.40 | 0.375 | 1.2088 | 0.4367 | -0.515791, -0.277521 | -0.231272, -0.567711 | -45.5653 | 0.203200 | -0.5297, +0.0444, +0.5919 | 0.0324, 0.0586 | 0.535 | 0.3644, 0.4716 |
| A85S | 0.40 | 0.375 | 0.7912 | 0.6672 | -0.509487, -0.278119 | -0.232803, -0.561096 | -45.6442 | 0.197882 | -0.5267, +0.0464, +0.5926 | 0.0324, 0.0584 | 0.530 | 0.3526, 0.4748 |

**Measured zero, axis, gains, thresholds** (`c2_cases.json`, frozen 18:01:11, before the first analogue row). v0 comes from held rows without noise
at x = 0. For the corrected cases that is lambda = Lambda_i(0); for the uncorrected ones it is lambda = 1/2, because there x = 0 means
lambda = 1/2. v_unit is the same for both. A negative weight of B has the axis, the gains, the zero and the thresholds of the
positive one. Nothing was fitted to rows with noise.

| arm | friction (ps) | w | table | widths | theta (deg) | v0 | G_A, G_B | v_unit | g_A, g_B | T | thresholds (on v) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A85 | 0.85 | 0.7 | corrected | 1.2088, 0.7912 | -34.1047 | +0.136189 | 0.452801, 0.436381 | 0.436381 | 0.96374, 1.00000 | 0.46146 | -0.065184, +0.337562 |
| A85 | 0.85 | 0.7 | uncorrected | 1.2088, 0.7912 | -34.1047 | +0.062795 | 0.452801, 0.436381 | 0.436381 | 1.00000, 1.00000 | 0.46146 | -0.138578, +0.264168 |
| A85 | 0.85 | 0.5 | corrected | 1.0000, 1.0000 | -34.1137 | +0.136557 | 0.436736, 0.436736 | 0.436736 | 1.00000, 1.00000 | 0.47140 | -0.069322, +0.342436 |
| A85 | 0.85 | 0.5 | uncorrected | 1.0000, 1.0000 | -34.1137 | +0.062896 | 0.436736, 0.436736 | 0.436736 | 1.00000, 1.00000 | 0.47140 | -0.142983, +0.268776 |
| A85S | 0.85 | 0.7 | corrected | 1.2088, 0.7912 | -33.6743 | +0.092837 | 0.424168, 0.409526 | 0.409526 | 0.96548, 1.00000 | 0.46146 | -0.096144, +0.281817 |
| A85 | 0.40 | 0.7 | corrected | 1.2088, 0.7912 | -41.5706 | +0.094490 | 0.308779, 0.299922 | 0.299922 | 0.97131, 1.00000 | 0.46146 | -0.043912, +0.232892 |
| A85 | 0.40 | 0.7 | uncorrected | 1.2088, 0.7912 | -41.5706 | +0.112486 | 0.308779, 0.299922 | 0.299922 | 1.00000, 1.00000 | 0.46146 | -0.025916, +0.250888 |
| A85 | 0.40 | 0.5 | corrected | 1.0000, 1.0000 | -41.5754 | +0.094628 | 0.298761, 0.298761 | 0.298761 | 1.00000, 1.00000 | 0.47140 | -0.046209, +0.235465 |
| A85 | 0.40 | 0.5 | uncorrected | 1.0000, 1.0000 | -41.5754 | +0.112556 | 0.298761, 0.298761 | 0.298761 | 1.00000, 1.00000 | 0.47140 | -0.028281, +0.253393 |
| A85S | 0.40 | 0.7 | corrected | 1.2088, 0.7912 | -45.5960 | +0.080747 | 0.293582, 0.285846 | 0.285846 | 0.97365, 1.00000 | 0.46146 | -0.051160, +0.212654 |

Q1:

| friction (ps) | theta (deg) | v0 (held at x = 0) | v0 in units of M from the middle of the bits | M | thresholds v0 + r M for r = -2/3, -1/3, 0, 1/3, 2/3 |
|---|---|---|---|---|---|
| 0.85 | -34.1137 | +0.068278 | -4.1e-06 | 0.308819 | -0.13760, -0.03466, +0.06828, +0.17122, +0.27416 |
| 0.40 | -41.5754 | +0.047314 | +2.0e-06 | 0.211256 | -0.09352, -0.02310, +0.04731, +0.11773, +0.18815 |

The six tables, u against lambda:

| lambda | 0.85 ps, W 1.0000 | 0.85 ps, W 1.2088 | 0.85 ps, W 0.7912 | 0.40 ps, W 1.0000 | 0.40 ps, W 1.2088 | 0.40 ps, W 0.7912 |
|---|---|---|---|---|---|---|
| 0.000 | -1.00000 | -1.00000 | -1.00000 | -1.00000 | -1.00000 | -1.00000 |
| 0.025 | -0.98173 | -0.98205 | -0.98125 | -0.96096 | -0.96122 | -0.96055 |
| 0.050 | -0.96063 | -0.96122 | -0.95971 | -0.91995 | -0.92043 | -0.91920 |
| 0.075 | -0.93665 | -0.93748 | -0.93535 | -0.87705 | -0.87772 | -0.87602 |
| 0.100 | -0.90976 | -0.91080 | -0.90812 | -0.83235 | -0.83317 | -0.83107 |
| 0.125 | -0.87996 | -0.88116 | -0.87802 | -0.78593 | -0.78686 | -0.78444 |
| 0.150 | -0.84723 | -0.84856 | -0.84504 | -0.73787 | -0.73889 | -0.73622 |
| 0.175 | -0.81159 | -0.81302 | -0.80919 | -0.68827 | -0.68935 | -0.68649 |
| 0.200 | -0.77307 | -0.77457 | -0.77049 | -0.63725 | -0.63837 | -0.63537 |
| 0.225 | -0.73171 | -0.73325 | -0.72899 | -0.58489 | -0.58604 | -0.58296 |
| 0.250 | -0.68757 | -0.68912 | -0.68474 | -0.53134 | -0.53248 | -0.52936 |
| 0.275 | -0.64073 | -0.64227 | -0.63782 | -0.47669 | -0.47782 | -0.47471 |
| 0.300 | -0.59128 | -0.59279 | -0.58832 | -0.42109 | -0.42219 | -0.41911 |
| 0.325 | -0.53933 | -0.54079 | -0.53636 | -0.36465 | -0.36572 | -0.36269 |
| 0.350 | -0.48502 | -0.48642 | -0.48205 | -0.30750 | -0.30853 | -0.30559 |
| 0.375 | -0.42850 | -0.42982 | -0.42555 | -0.24979 | -0.25077 | -0.24793 |
| 0.400 | -0.36993 | -0.37117 | -0.36701 | -0.19165 | -0.19258 | -0.18986 |
| 0.425 | -0.30951 | -0.31066 | -0.30664 | -0.13322 | -0.13409 | -0.13150 |
| 0.450 | -0.24744 | -0.24851 | -0.24462 | -0.07464 | -0.07545 | -0.07299 |
| 0.475 | -0.18394 | -0.18494 | -0.18118 | -0.01604 | -0.01679 | -0.01448 |
| 0.500 | -0.11927 | -0.12020 | -0.11657 | +0.04243 | +0.04174 | +0.04391 |
| 0.525 | -0.05366 | -0.05454 | -0.05102 | +0.10065 | +0.10001 | +0.10203 |
| 0.550 | +0.01260 | +0.01175 | +0.01520 | +0.15846 | +0.15788 | +0.15975 |
| 0.575 | +0.07925 | +0.07842 | +0.08181 | +0.21574 | +0.21522 | +0.21693 |
| 0.600 | +0.14600 | +0.14518 | +0.14852 | +0.27236 | +0.27189 | +0.27346 |
| 0.625 | +0.21256 | +0.21173 | +0.21505 | +0.32819 | +0.32777 | +0.32919 |
| 0.650 | +0.27865 | +0.27780 | +0.28111 | +0.38311 | +0.38274 | +0.38402 |
| 0.675 | +0.34397 | +0.34310 | +0.34638 | +0.43700 | +0.43667 | +0.43781 |
| 0.700 | +0.40823 | +0.40733 | +0.41060 | +0.48974 | +0.48946 | +0.49046 |
| 0.725 | +0.47114 | +0.47023 | +0.47345 | +0.54123 | +0.54099 | +0.54186 |
| 0.750 | +0.53243 | +0.53151 | +0.53464 | +0.59136 | +0.59116 | +0.59190 |
| 0.775 | +0.59180 | +0.59089 | +0.59390 | +0.64004 | +0.63988 | +0.64049 |
| 0.800 | +0.64899 | +0.64811 | +0.65095 | +0.68717 | +0.68705 | +0.68754 |
| 0.825 | +0.70373 | +0.70291 | +0.70553 | +0.73268 | +0.73258 | +0.73297 |
| 0.850 | +0.75579 | +0.75503 | +0.75738 | +0.77647 | +0.77641 | +0.77669 |
| 0.875 | +0.80491 | +0.80424 | +0.80627 | +0.81849 | +0.81845 | +0.81865 |
| 0.900 | +0.85089 | +0.85033 | +0.85200 | +0.85867 | +0.85865 | +0.85878 |
| 0.925 | +0.89353 | +0.89310 | +0.89438 | +0.89696 | +0.89695 | +0.89702 |
| 0.950 | +0.93269 | +0.93239 | +0.93324 | +0.93330 | +0.93330 | +0.93333 |
| 0.975 | +0.96821 | +0.96806 | +0.96848 | +0.96766 | +0.96766 | +0.96767 |
| 1.000 | +1.00000 | +1.00000 | +1.00000 | +1.00000 | +1.00000 | +1.00000 |

The inverse, Lambda(x), and (in brackets) u - x of a row held at it (`c2_held_x.json`, no noise):

| x | 0.85 ps, W 1.0000 | 0.85 ps, W 1.2088 | 0.85 ps, W 0.7912 | 0.40 ps, W 1.0000 | 0.40 ps, W 1.2088 | 0.40 ps, W 0.7912 |
|---|---|---|---|---|---|---|
| -1.0 | 0.00000 (+0e+00) | 0.00000 (+9e-16) | 0.00000 (-2e-15) | 0.00000 (+1e-16) | 0.00000 (+4e-16) | 0.00000 (-1e-15) |
| -0.9 | 0.10846 (+3e-06) | 0.10940 (+3e-06) | 0.10699 (+3e-06) | 0.06176 (+6e-07) | 0.06210 (+7e-07) | 0.06125 (+7e-07) |
| -0.8 | 0.18272 (+3e-06) | 0.18368 (+3e-06) | 0.18111 (+3e-06) | 0.11752 (-2e-06) | 0.11800 (-2e-06) | 0.11675 (-1e-06) |
| -0.7 | 0.24311 (-2e-06) | 0.24398 (-2e-06) | 0.24155 (-1e-06) | 0.16915 (-2e-06) | 0.16969 (-2e-06) | 0.16828 (-2e-06) |
| -0.6 | 0.29568 (-3e-06) | 0.29643 (-3e-06) | 0.29422 (-2e-06) | 0.21785 (-2e-06) | 0.21839 (-2e-06) | 0.21694 (-1e-06) |
| -0.5 | 0.34321 (-3e-06) | 0.34385 (-3e-06) | 0.34185 (-2e-06) | 0.26439 (-8e-07) | 0.26491 (-1e-06) | 0.26349 (-4e-07) |
| -0.4 | 0.38727 (+6e-07) | 0.38781 (+3e-07) | 0.38601 (+2e-06) | 0.30938 (+1e-06) | 0.30987 (+1e-06) | 0.30851 (+2e-06) |
| -0.3 | 0.42887 (+3e-06) | 0.42934 (+4e-06) | 0.42771 (+2e-06) | 0.35326 (+2e-06) | 0.35371 (+2e-06) | 0.35243 (+2e-06) |
| -0.2 | 0.46872 (-4e-06) | 0.46912 (-4e-06) | 0.46764 (-4e-06) | 0.39642 (-2e-06) | 0.39682 (-2e-06) | 0.39564 (-2e-06) |
| -0.1 | 0.50738 (+5e-06) | 0.50773 (+4e-06) | 0.50635 (+4e-06) | 0.43918 (-8e-07) | 0.43954 (-9e-07) | 0.43846 (-4e-07) |
| +0.0 | 0.54526 (-4e-06) | 0.54558 (-5e-06) | 0.54428 (-4e-06) | 0.48185 (+2e-06) | 0.48216 (+2e-06) | 0.48119 (+2e-06) |
| +0.1 | 0.58277 (+3e-06) | 0.58308 (+3e-06) | 0.58182 (+5e-06) | 0.52472 (-2e-07) | 0.52499 (-5e-09) | 0.52413 (-7e-07) |
| +0.2 | 0.62027 (-5e-06) | 0.62058 (-4e-06) | 0.61933 (-5e-06) | 0.56810 (-2e-06) | 0.56834 (-2e-06) | 0.56757 (-2e-06) |
| +0.3 | 0.65813 (+4e-06) | 0.65846 (+3e-06) | 0.65720 (+4e-06) | 0.61233 (-2e-08) | 0.61253 (-1e-07) | 0.61186 (+2e-07) |
| +0.4 | 0.69677 (-4e-06) | 0.69712 (-4e-06) | 0.69584 (-4e-06) | 0.65778 (+2e-06) | 0.65795 (+2e-06) | 0.65738 (+2e-06) |
| +0.5 | 0.73668 (+9e-08) | 0.73706 (-5e-07) | 0.73576 (+2e-06) | 0.70493 (+2e-06) | 0.70506 (+2e-06) | 0.70459 (+2e-06) |
| +0.6 | 0.77853 (+5e-06) | 0.77892 (+4e-06) | 0.77763 (+3e-06) | 0.75438 (+2e-06) | 0.75448 (+2e-06) | 0.75412 (+2e-06) |
| +0.7 | 0.82325 (-3e-06) | 0.82364 (-2e-06) | 0.82241 (-4e-06) | 0.80696 (+1e-06) | 0.80702 (+1e-06) | 0.80677 (+1e-06) |
| +0.8 | 0.87243 (-4e-06) | 0.87278 (-4e-06) | 0.87170 (-5e-06) | 0.86386 (-8e-07) | 0.86389 (-8e-07) | 0.86375 (-7e-07) |
| +0.9 | 0.92898 (+4e-06) | 0.92923 (+4e-06) | 0.92848 (+3e-06) | 0.92704 (+9e-07) | 0.92704 (+9e-07) | 0.92700 (+9e-07) |
| +1.0 | 1.00000 (-2e-16) | 1.00000 (+0e+00) | 1.00000 (+4e-16) | 1.00000 (+0e+00) | 1.00000 (-1e-15) | 1.00000 (+2e-16) |
| lambda = 1/2: u | -0.11927 | -0.12020 | -0.11657 | +0.04243 | +0.04174 | +0.04391 |

**Frozen files.** Written into this table by the programs themselves, at the moment when a file was made.

| file | what | time | SHA-256 |
|---|---|---|---|
| `c2_tables.json` | the 6 tables, arms A85 | 2026-12-24 12:51:40 | `4927dcd182ddf9136633446cb5fd64a55c376c8263efad4279d16bb9c6041b00` |
| `c2_tables_strip.json` | the 4 tables, arms A85S | 2026-12-24 12:51:51 | `54368357e018c0d01387ec2f2feb95b01943e748a1698160ec631e1662ca5a6e` |
| `c2_cases.json` | axis, zero, gains, thresholds of every case | 2026-12-24 18:01:11 | `d9606fcfd9d0eb90b16499b5489aba0b9d3213e7a21f6eac29b5e75a5667c408` |
| `c2_cut_ACC-85.json` | axis, thresholds, margins, spread of ACC-85 | 2026-12-24 18:02:47 | `3bb8ad22fc9e0e57b01712e776faae1263bd460ae7389dfe48a014140565724f` |
| `c2_cut_SER-85.json` | axis, thresholds, margins, spread of SER-85 | 2026-12-24 18:05:08 | `ad9ff17eb674ea7e83521eff5111dcfef07298d7ca126115a56340cbb957087b` |
| `c2_cut_ACC-40.json` | axis, thresholds, margins, spread of ACC-40 | 2026-12-24 18:30:07 | `e31c3a29c8f828cce72bcdf3c9c767fef9f4d8f13a8fa391799de4afa0847c88` |
| `c2_cut_SER-40.json` | axis, thresholds, margins, spread of SER-40 | 2026-12-24 18:46:57 | `9d1e9934838d59b04b6ced08e9efa4e80c9988b7c4760c05b5985de0b04364e7` |
<!-- frozen files above -->

## 5. The analogue unit in detail

**How the reads lie in the rows.** A row has 17 slots; slot 0 is the warm-up and is not counted. The reads of one noise scale lie one after
the other in the slots 1 to 16 of group 0, group 1 and so on. They are made of repetitions. One repetition holds every point of the grid
once, in a random order of its own. So the first 8 reads of a point are the first 8 repetitions. Two neighbouring slots of a row
(slot 0 included) always differ in both inputs, so every arm changes its level in every slot. Slots that are left over in the last
group carry further points; they are stored with `counted` = 0 and not counted. Every arm row has its own seed; its noise has the
factor sqrt(W0/W). In Q1 every slot draws one of the 20 inputs that differ from the slot before.

### 5.1 Q3, the 2-bit ladder

| arm | friction (ps) | w | grid | table | no noise: wrong symbols | scale 1: wrong symbols | scale 2: wrong symbols |
|---|---|---|---|---|---|---|---|
| A85 | 0.85 | 0.7 | 5 x 5 | corrected | **0** of 25 | **1** of 1,000 (first 8 per point: 0 of 200) | **2** of 200 |
| A85 | 0.85 | 0.7 | 5 x 5 | uncorrected | **4** of 25 | **156** of 1,000 (first 8 per point: 33 of 200) | **28** of 200 |
| A85 | 0.85 | 0.5 | 5 x 5 | corrected | **0** of 25 | **0** of 1,000 (first 8 per point: 0 of 200) | **0** of 200 |
| A85 | 0.85 | 0.5 | 5 x 5 | uncorrected | **0** of 25 | **10** of 1,000 (first 8 per point: 2 of 200) | **10** of 200 |
| A85 | 0.40 | 0.7 | 5 x 5 | corrected | **0** of 25 | **5** of 1,000 (first 8 per point: 2 of 200) | **3** of 200 |
| A85 | 0.40 | 0.7 | 5 x 5 | uncorrected | **2** of 25 | **67** of 1,000 (first 8 per point: 13 of 200) | **15** of 200 |
| A85 | 0.40 | 0.5 | 5 x 5 | corrected | **0** of 25 | **0** of 1,000 (first 8 per point: 0 of 200) | **2** of 200 |
| A85 | 0.40 | 0.5 | 5 x 5 | uncorrected | **0** of 25 | **1** of 1,000 (first 8 per point: 1 of 200) | **6** of 200 |
| A85 | 0.85 | 0.7 | 9 x 9 | corrected | **0** of 81 | **4** of 324 | not planned |
| A85 | 0.40 | 0.7 | 9 x 9 | corrected | **0** of 81 | **7** of 324 | not planned |
| A85S | 0.85 | 0.7 | 5 x 5 | corrected | **0** of 25 | **3** of 1,000 (first 8 per point: 0 of 200) | **3** of 200 |
| A85S | 0.40 | 0.7 | 5 x 5 | corrected | **0** of 25 | **7** of 1,000 (first 8 per point: 0 of 200) | **6** of 200 |

| arm | friction (ps) | w | grid | table | g_A, g_B | v_unit | read less y without noise: mean, rms, largest | noise of the read in y, scale 1 | scale 2 | wrong, scale 1: expected from the noise; counted | scale 2: the same | largest speed, lowest density of all rows | rows lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A85 | 0.85 | 0.7 | 5 x 5 | corrected | 0.9637, 1.0000 | 0.4364 | -0.0013, 0.0029, 0.0065 | 0.0210 | 0.0432 | 1.5; 1 | 3.0; 2 | 0.4158, 0.3589 | 0 |
| A85 | 0.85 | 0.7 | 5 x 5 | uncorrected | 1.0000, 1.0000 | 0.4364 | +0.0895, 0.1296, 0.2242 | 0.0204 | 0.0435 | 158.0; 156 | 29.4; 28 | 0.4149, 0.3444 | 0 |
| A85 | 0.85 | 0.5 | 5 x 5 | corrected | 1.0000, 1.0000 | 0.4367 | -0.0009, 0.0015, 0.0032 | 0.0208 | 0.0412 | 0.0; 0 | 0.1; 0 | 0.4171, 0.3316 | 0 |
| A85 | 0.85 | 0.5 | 5 x 5 | uncorrected | 1.0000, 1.0000 | 0.4367 | +0.0902, 0.1230, 0.2139 | 0.0204 | 0.0433 | 23.1; 10 | 7.6; 10 | 0.4168, 0.3630 | 0 |
| A85 | 0.40 | 0.7 | 5 x 5 | corrected | 0.9713, 1.0000 | 0.2999 | -0.0009, 0.0031, 0.0076 | 0.0302 | 0.0562 | 5.7; 5 | 5.1; 3 | 0.4183, 0.3597 | 0 |
| A85 | 0.40 | 0.7 | 5 x 5 | uncorrected | 1.0000, 1.0000 | 0.2999 | -0.0317, 0.0609, 0.1175 | 0.0283 | 0.0589 | 65.3; 67 | 14.2; 15 | 0.4223, 0.3798 | 0 |
| A85 | 0.40 | 0.5 | 5 x 5 | corrected | 1.0000, 1.0000 | 0.2988 | -0.0004, 0.0014, 0.0031 | 0.0292 | 0.0618 | 0.0; 0 | 1.8; 2 | 0.4173, 0.3848 | 0 |
| A85 | 0.40 | 0.5 | 5 x 5 | uncorrected | 1.0000, 1.0000 | 0.2988 | -0.0316, 0.0527, 0.1026 | 0.0288 | 0.0649 | 1.1; 1 | 4.6; 6 | 0.4175, 0.3473 | 0 |
| A85 | 0.85 | 0.7 | 9 x 9 | corrected | 0.9637, 1.0000 | 0.4364 | -0.0007, 0.0024, 0.0061 | 0.0218 | - | 2.8; 4 | - | 0.3815, 0.4187 | 0 |
| A85 | 0.40 | 0.7 | 9 x 9 | corrected | 0.9713, 1.0000 | 0.2999 | -0.0006, 0.0027, 0.0061 | 0.0295 | - | 5.2; 7 | - | 0.3919, 0.4433 | 0 |
| A85S | 0.85 | 0.7 | 5 x 5 | corrected | 0.9655, 1.0000 | 0.4095 | -0.0009, 0.0028, 0.0061 | 0.0227 | 0.0417 | 1.6; 3 | 2.5; 3 | 0.4119, 0.3158 | 0 |
| A85S | 0.40 | 0.7 | 5 x 5 | corrected | 0.9737, 1.0000 | 0.2858 | -0.0007, 0.0028, 0.0054 | 0.0299 | 0.0627 | 5.5; 7 | 6.0; 6 | 0.4256, 0.2872 | 0 |

"Read less y": (v - v0)/v_unit less y, over the reads without noise. "Noise": rms distance of the reads with noise from the
read without noise at the same point, in units of y. "Expected": the wrong symbols that Gaussian noise of this size makes, starting
from the reads without noise.

Every miss (symbols: 0 below -T, 1 between, 2 above +T):

| case | noise scale | missed points (x_A, x_B) with their y: wrong reads of all reads of the point; the right symbol (0, 1, 2) and what was read |
|---|---|---|
| A85, 0.85 ps, w = 0.7, 5 x 5, corrected | 1 | (-0.5, 0) y = -0.4183: 1 of 40, symbol 1 read as 0 |
| A85, 0.85 ps, w = 0.7, 5 x 5, corrected | 2 | (-0.5, 0) y = -0.4183: 1 of 8, symbol 1 read as 0; (0.5, 0) y = +0.4183: 1 of 8, symbol 1 read as 2 |
| A85, 0.85 ps, w = 0.7, 5 x 5, uncorrected | 0 | (-1, 0.5) y = -0.5628: 1 of 1, symbol 0 read as 1; (-0.5, 0) y = -0.4183: 1 of 1, symbol 1 read as 0; (0.5, 0) y = +0.4183: 1 of 1, symbol 1 read as 2; (1, -1) y = +0.2889: 1 of 1, symbol 1 read as 2 |
| A85, 0.85 ps, w = 0.7, 5 x 5, uncorrected | 1 | (-1, 0.5) y = -0.5628: 40 of 40, symbol 0 read as 1; (0.5, 0) y = +0.4183: 40 of 40, symbol 1 read as 2; (-0.5, 0) y = -0.4183: 39 of 40, symbol 1 read as 0; (1, -1) y = +0.2889: 34 of 40, symbol 1 read as 2; (0, -1) y = -0.5477: 3 of 40, symbol 0 read as 1 |
| A85, 0.85 ps, w = 0.7, 5 x 5, uncorrected | 2 | (0.5, 0) y = +0.4183: 8 of 8, symbol 1 read as 2; (-1, 0.5) y = -0.5628: 7 of 8, symbol 0 read as 1; (-0.5, 0) y = -0.4183: 7 of 8, symbol 1 read as 0; (1, -1) y = +0.2889: 5 of 8, symbol 1 read as 2; (0, -1) y = -0.5477: 1 of 8, symbol 0 read as 1 |
| A85, 0.85 ps, w = 0.5, 5 x 5, uncorrected | 1 | (0, 0.5) y = +0.3536: 7 of 40, symbol 1 read as 2; (0.5, 0) y = +0.3536: 3 of 40, symbol 1 read as 2 |
| A85, 0.85 ps, w = 0.5, 5 x 5, uncorrected | 2 | (0, 0.5) y = +0.3536: 4 of 8, symbol 1 read as 2; (0.5, 0) y = +0.3536: 3 of 8, symbol 1 read as 2; (0, -0.5) y = -0.3536: 2 of 8, symbol 1 read as 0; (-0.5, 0) y = -0.3536: 1 of 8, symbol 1 read as 0 |
| A85, 0.40 ps, w = 0.7, 5 x 5, corrected | 1 | (-0.5, 0) y = -0.4183: 3 of 40, symbol 1 read as 0; (0, 1) y = +0.5477: 1 of 40, symbol 2 read as 1; (0.5, 0) y = +0.4183: 1 of 40, symbol 1 read as 2 |
| A85, 0.40 ps, w = 0.7, 5 x 5, corrected | 2 | (-0.5, 0) y = -0.4183: 1 of 8, symbol 1 read as 0; (0.5, 0) y = +0.4183: 1 of 8, symbol 1 read as 2; (1, -0.5) y = +0.5628: 1 of 8, symbol 2 read as 1 |
| A85, 0.40 ps, w = 0.7, 5 x 5, uncorrected | 0 | (-0.5, 0) y = -0.4183: 1 of 1, symbol 1 read as 0; (0.5, 0) y = +0.4183: 1 of 1, symbol 1 read as 2 |
| A85, 0.40 ps, w = 0.7, 5 x 5, uncorrected | 1 | (-0.5, 0) y = -0.4183: 39 of 40, symbol 1 read as 0; (0.5, 0) y = +0.4183: 26 of 40, symbol 1 read as 2; (1, -0.5) y = +0.5628: 2 of 40, symbol 2 read as 1 |
| A85, 0.40 ps, w = 0.7, 5 x 5, uncorrected | 2 | (0.5, 0) y = +0.4183: 6 of 8, symbol 1 read as 2; (-0.5, 0) y = -0.4183: 5 of 8, symbol 1 read as 0; (1, -0.5) y = +0.5628: 2 of 8, symbol 2 read as 1; (-1, 1) y = -0.2889: 1 of 8, symbol 1 read as 0; (0, 1) y = +0.5477: 1 of 8, symbol 2 read as 1 |
| A85, 0.40 ps, w = 0.5, 5 x 5, corrected | 2 | (0, -0.5) y = -0.3536: 1 of 8, symbol 1 read as 0; (0.5, -1) y = -0.3536: 1 of 8, symbol 1 read as 0 |
| A85, 0.40 ps, w = 0.5, 5 x 5, uncorrected | 1 | (-0.5, 0) y = -0.3536: 1 of 40, symbol 1 read as 0 |
| A85, 0.40 ps, w = 0.5, 5 x 5, uncorrected | 2 | (0, -0.5) y = -0.3536: 2 of 8, symbol 1 read as 0; (-1, 0.5) y = -0.3536: 1 of 8, symbol 1 read as 0; (-0.5, 0) y = -0.3536: 1 of 8, symbol 1 read as 0; (0, 0.5) y = +0.3536: 1 of 8, symbol 1 read as 2; (0.5, 0) y = +0.3536: 1 of 8, symbol 1 read as 2 |
| A85, 0.85 ps, w = 0.7, 9 x 9, corrected | 1 | (0.75, -0.25) y = +0.4906: 2 of 4, symbol 2 read as 1; (-0.75, 0.25) y = -0.4906: 1 of 4, symbol 0 read as 1; (0, -0.75) y = -0.4108: 1 of 4, symbol 1 read as 0 |
| A85, 0.40 ps, w = 0.7, 9 x 9, corrected | 1 | (-0.75, 0.25) y = -0.4906: 2 of 4, symbol 0 read as 1; (-0.5, 0) y = -0.4183: 2 of 4, symbol 1 read as 0; (-0.25, -0.5) y = -0.4830: 1 of 4, symbol 0 read as 1; (0, -0.75) y = -0.4108: 1 of 4, symbol 1 read as 0; (0, 0.75) y = +0.4108: 1 of 4, symbol 1 read as 2 |
| A85S, 0.85 ps, w = 0.7, 5 x 5, corrected | 1 | (-0.5, 0) y = -0.4183: 3 of 40, symbol 1 read as 0 |
| A85S, 0.85 ps, w = 0.7, 5 x 5, corrected | 2 | (-0.5, 0) y = -0.4183: 2 of 8, symbol 1 read as 0; (0.5, 0) y = +0.4183: 1 of 8, symbol 1 read as 2 |
| A85S, 0.40 ps, w = 0.7, 5 x 5, corrected | 1 | (0.5, 0) y = +0.4183: 4 of 40, symbol 1 read as 2; (-0.5, 0) y = -0.4183: 2 of 40, symbol 1 read as 0; (0, -1) y = -0.5477: 1 of 40, symbol 0 read as 1 |
| A85S, 0.40 ps, w = 0.7, 5 x 5, corrected | 2 | (-0.5, 0) y = -0.4183: 4 of 8, symbol 1 read as 0; (0.5, 0) y = +0.4183: 2 of 8, symbol 1 read as 2 |

The point that lies closest to a threshold, without noise (`c2_extra.json`):

| arm | friction (ps) | w | grid | table | T | noise in y, scale 1 | closest read without noise: point, y, read | its distance from the threshold | in units of the noise | smallest distance of an exact unit |
|---|---|---|---|---|---|---|---|---|---|---|
| A85 | 0.85 | 0.7 | 5 x 5 | corrected | 0.4615 | 0.0210 | (-0.5, 0), -0.4183, -0.4196 | 0.0419 | 1.99 | 0.0431 |
| A85 | 0.85 | 0.7 | 5 x 5 | uncorrected | 0.4615 | 0.0204 | (0, -1), -0.5477, -0.4855 | 0.0240 | 1.17 | 0.0431 |
| A85 | 0.85 | 0.5 | 5 x 5 | corrected | 0.4714 | 0.0208 | (0.5, -1), -0.3536, -0.3555 | 0.1159 | 5.56 | 0.1179 |
| A85 | 0.85 | 0.5 | 5 x 5 | uncorrected | 0.4714 | 0.0204 | (0, 0.5), +0.3536, +0.4606 | 0.0108 | 0.53 | 0.1179 |
| A85 | 0.40 | 0.7 | 5 x 5 | corrected | 0.4615 | 0.0302 | (-0.5, 0), -0.4183, -0.4194 | 0.0421 | 1.39 | 0.0431 |
| A85 | 0.40 | 0.7 | 5 x 5 | uncorrected | 0.4615 | 0.0283 | (0.5, 0), +0.4183, +0.4751 | 0.0136 | 0.48 | 0.0431 |
| A85 | 0.40 | 0.5 | 5 x 5 | corrected | 0.4714 | 0.0292 | (0, 0.5), +0.3536, +0.3554 | 0.1160 | 3.98 | 0.1179 |
| A85 | 0.40 | 0.5 | 5 x 5 | uncorrected | 0.4714 | 0.0288 | (0, -0.5), -0.3536, -0.4071 | 0.0643 | 2.23 | 0.1179 |
| A85 | 0.85 | 0.7 | 9 x 9 | corrected | 0.4615 | 0.0218 | (-0.25, -0.5), -0.4830, -0.4800 | 0.0185 | 0.85 | 0.0216 |
| A85 | 0.40 | 0.7 | 9 x 9 | corrected | 0.4615 | 0.0295 | (-0.25, -0.5), -0.4830, -0.4810 | 0.0195 | 0.66 | 0.0216 |
| A85S | 0.85 | 0.7 | 5 x 5 | corrected | 0.4615 | 0.0227 | (-0.5, 0), -0.4183, -0.4161 | 0.0454 | 2.00 | 0.0431 |
| A85S | 0.40 | 0.7 | 5 x 5 | corrected | 0.4615 | 0.0299 | (-0.5, 0), -0.4183, -0.4195 | 0.0420 | 1.40 | 0.0431 |

The 25 reads without noise, (v - v0)/v_unit, beside y:

w = 0.7, T = 0.4615:

| x_A, x_B | y | 0.85 ps, corrected | 0.85 ps, uncorrected | 0.40 ps, corrected | 0.40 ps, uncorrected |
|---|---|---|---|---|---|
| -1, -1 | -1.3844 | -1.3842 | -1.2478 | -1.3832 | -1.4673 |
| -1, -0.5 | -1.1105 | -1.1103 | -1.0751 | -1.1100 | -1.2098 |
| -1, 0 | -0.8367 | -0.8363 | -0.7638 | -0.8344 | -0.8954 |
| -1, 0.5 | -0.5628 | -0.5624 | -0.4074 (wrong) | -0.5607 | -0.5963 |
| -1, 1 | -0.2889 | -0.2891 | -0.1525 | -0.2870 | -0.3730 |
| -0.5, -1 | -0.9661 | -0.9635 | -0.9757 | -0.9637 | -1.0650 |
| -0.5, -0.5 | -0.6922 | -0.6934 | -0.8030 | -0.6912 | -0.8097 |
| -0.5, 0 | -0.4183 | -0.4196 | -0.4933 (wrong) | -0.4194 | -0.4961 (wrong) |
| -0.5, 0.5 | -0.1445 | -0.1423 | -0.1369 | -0.1458 | -0.1955 |
| -0.5, 1 | +0.1294 | +0.1317 | +0.1181 | +0.1326 | +0.0313 |
| 0, -1 | -0.5477 | -0.5510 | -0.4855 | -0.5461 | -0.5733 |
| 0, -0.5 | -0.2739 | -0.2708 | -0.3079 | -0.2752 | -0.3122 |
| 0, 0 | +0.0000 | -0.0032 | +0.0016 | +0.0037 | -0.0019 |
| 0, 0.5 | +0.2739 | +0.2748 | +0.3534 | +0.2755 | +0.3038 |
| 0, 1 | +0.5477 | +0.5488 | +0.6126 | +0.5443 | +0.5254 |
| 0.5, -1 | -0.1294 | -0.1324 | +0.0779 | -0.1324 | -0.1023 |
| 0.5, -0.5 | +0.1445 | +0.1430 | +0.2567 | +0.1429 | +0.1575 |
| 0.5, 0 | +0.4183 | +0.4153 | +0.5676 (wrong) | +0.4133 | +0.4751 (wrong) |
| 0.5, 0.5 | +0.6922 | +0.6904 | +0.9163 | +0.6903 | +0.7752 |
| 0.5, 1 | +0.9661 | +0.9603 | +1.1730 | +0.9642 | +0.9986 |
| 1, -1 | +0.2889 | +0.2846 | +0.4868 (wrong) | +0.2838 | +0.2463 |
| 1, -0.5 | +0.5628 | +0.5599 | +0.6548 | +0.5606 | +0.5096 |
| 1, 0 | +0.8367 | +0.8325 | +0.9672 | +0.8312 | +0.8183 |
| 1, 0.5 | +1.1105 | +1.1040 | +1.3243 | +1.1030 | +1.1217 |
| 1, 1 | +1.3844 | +1.3811 | +1.5771 | +1.3821 | +1.3433 |

w = 0.5, T = 0.4714:

| x_A, x_B | y | 0.85 ps, corrected | 0.85 ps, uncorrected | 0.40 ps, corrected | 0.40 ps, uncorrected |
|---|---|---|---|---|---|
| -1, -1 | -1.4142 | -1.4145 | -1.2457 | -1.4137 | -1.4731 |
| -1, -0.5 | -1.0607 | -1.0601 | -1.0248 | -1.0605 | -1.1429 |
| -1, 0 | -0.7071 | -0.7076 | -0.6232 | -0.7058 | -0.7374 |
| -1, 0.5 | -0.3536 | -0.3554 | -0.1639 | -0.3535 | -0.3504 |
| -1, 1 | +0.0000 | -0.0011 | +0.1663 | -0.0009 | -0.0605 |
| -0.5, -1 | -1.0607 | -1.0605 | -1.0243 | -1.0608 | -1.1414 |
| -0.5, -0.5 | -0.7071 | -0.7078 | -0.8029 | -0.7062 | -0.8097 |
| -0.5, 0 | -0.3536 | -0.3529 | -0.4013 | -0.3549 | -0.4050 |
| -0.5, 0.5 | +0.0000 | -0.0016 | +0.0581 | -0.0008 | -0.0166 |
| -0.5, 1 | +0.3536 | +0.3520 | +0.3877 | +0.3535 | +0.2699 |
| 0, -1 | -0.7071 | -0.7063 | -0.6233 | -0.7073 | -0.7375 |
| 0, -0.5 | -0.3536 | -0.3536 | -0.4024 | -0.3519 | -0.4071 |
| 0, 0 | +0.0000 | +0.0019 | +0.0000 | +0.0001 | +0.0000 |
| 0, 0.5 | +0.3536 | +0.3527 | +0.4606 | +0.3554 | +0.3886 |
| 0, 1 | +0.7071 | +0.7050 | +0.7908 | +0.7059 | +0.6770 |
| 0.5, -1 | -0.3536 | -0.3555 | -0.1627 | -0.3535 | -0.3507 |
| 0.5, -0.5 | +0.0000 | -0.0008 | +0.0597 | +0.0013 | -0.0175 |
| 0.5, 0 | +0.3536 | +0.3540 | +0.4594 | +0.3515 | +0.3864 |
| 0.5, 0.5 | +0.7071 | +0.7044 | +0.9210 | +0.7049 | +0.7757 |
| 0.5, 1 | +1.0607 | +1.0583 | +1.2499 | +1.0579 | +1.0641 |
| 1, -1 | +0.0000 | -0.0011 | +0.1669 | -0.0005 | -0.0603 |
| 1, -0.5 | +0.3536 | +0.3523 | +0.3876 | +0.3539 | +0.2705 |
| 1, 0 | +0.7071 | +0.7065 | +0.7913 | +0.7044 | +0.6742 |
| 1, 0.5 | +1.0607 | +1.0575 | +1.2523 | +1.0597 | +1.0630 |
| 1, 1 | +1.4142 | +1.4121 | +1.5784 | +1.4111 | +1.3512 |

### 5.2 Q2, the sign of a weighted sum

Right signs; in brackets first the two points with |y| below 0.02, then all others.

| friction (ps) | w | sign of B | table | no noise: right signs | scale 1: right signs | scale 2: right signs | largest \|y\| of a miss: no noise / 1 / 2 |
|---|---|---|---|---|---|---|---|
| 0.85 | 0.7 | + | corrected | **120** of 120 (2 of 2; 118 of 118) | **959** of 960 (15 of 16; 944 of 944) | **949** of 960 (10 of 16; 939 of 944) | none / 0.0060 / 0.0578 |
| 0.85 | 0.7 | + | uncorrected | **117** of 120 (1 of 2; 116 of 118) | **941** of 960 (11 of 16; 930 of 944) | **935** of 960 (12 of 16; 923 of 944) | 0.1035 / 0.1035 / 0.2131 |
| 0.85 | 0.7 | - | corrected | **120** of 120 (2 of 2; 118 of 118) | **952** of 960 (8 of 16; 944 of 944) | **946** of 960 (9 of 16; 937 of 944) | none / 0.0060 / 0.1095 |
| 0.85 | 0.7 | - | uncorrected | **117** of 120 (1 of 2; 116 of 118) | **936** of 960 (9 of 16; 927 of 944) | **933** of 960 (10 of 16; 923 of 944) | 0.1035 / 0.1035 / 0.2131 |
| 0.85 | 0.5 | + | corrected | **110** of 110 | **880** of 880 | **880** of 880 | none / none / none |
| 0.85 | 0.5 | + | uncorrected | **108** of 110 | **861** of 880 | **862** of 880 | 0.1414 / 0.1414 / 0.1414 |
| 0.40 | 0.7 | + | corrected | **120** of 120 (2 of 2; 118 of 118) | **951** of 960 (9 of 16; 942 of 944) | **935** of 960 (7 of 16; 928 of 944) | none / 0.0457 / 0.2131 |
| 0.40 | 0.7 | + | uncorrected | **119** of 120 (2 of 2; 117 of 118) | **943** of 960 (13 of 16; 930 of 944) | **937** of 960 (12 of 16; 925 of 944) | 0.0457 / 0.1035 / 0.1035 |
| 0.40 | 0.7 | - | corrected | **120** of 120 (2 of 2; 118 of 118) | **950** of 960 (10 of 16; 940 of 944) | **927** of 960 (9 of 16; 918 of 944) | none / 0.0578 / 0.1216 |
| 0.40 | 0.7 | - | uncorrected | **119** of 120 (2 of 2; 117 of 118) | **944** of 960 (14 of 16; 930 of 944) | **938** of 960 (9 of 16; 929 of 944) | 0.0457 / 0.0518 / 0.1734 |
| 0.40 | 0.5 | + | corrected | **110** of 110 | **880** of 880 | **877** of 880 | none / none / 0.1414 |
| 0.40 | 0.5 | + | uncorrected | **110** of 110 | **879** of 880 | **878** of 880 | none / 0.1414 / 0.1414 |

| friction (ps) | w | sign of B | table | points with y not zero | read less y without noise: mean, rms, largest | noise of the read in y, scale 1 | scale 2 | wrong signs, scale 1: expected from the noise; counted | scale 2: the same | largest speed, lowest density of all rows | rows lost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.85 | 0.7 | + | corrected | 120 | -0.0008, 0.0023, 0.0065 | 0.0211 | 0.0443 | 6.9; 1 | 14.7; 11 | 0.4126, 0.3390 | 0 |
| 0.85 | 0.7 | + | uncorrected | 120 | +0.0763, 0.1256, 0.2610 | 0.0200 | 0.0419 | 22.1; 19 | 26.3; 25 | 0.4143, 0.3455 | 0 |
| 0.85 | 0.7 | - | corrected | 120 | -0.0007, 0.0023, 0.0066 | 0.0205 | 0.0420 | 6.4; 8 | 13.5; 14 | 0.4158, 0.3335 | 0 |
| 0.85 | 0.7 | - | uncorrected | 120 | +0.0761, 0.1257, 0.2630 | 0.0210 | 0.0428 | 22.2; 24 | 26.4; 27 | 0.4194, 0.3369 | 0 |
| 0.85 | 0.5 | + | corrected | 110 | -0.0006, 0.0011, 0.0031 | 0.0217 | 0.0423 | 0.0; 0 | 0.1; 0 | 0.4153, 0.3534 | 0 |
| 0.85 | 0.5 | + | uncorrected | 110 | +0.0768, 0.1159, 0.2384 | 0.0205 | 0.0416 | 19.6; 19 | 21.3; 18 | 0.4150, 0.3698 | 0 |
| 0.40 | 0.7 | + | corrected | 120 | -0.0006, 0.0027, 0.0067 | 0.0300 | 0.0620 | 8.8; 9 | 21.7; 25 | 0.4188, 0.3436 | 0 |
| 0.40 | 0.7 | + | uncorrected | 120 | -0.0261, 0.0611, 0.1265 | 0.0290 | 0.0580 | 14.4; 17 | 23.3; 23 | 0.4206, 0.3701 | 0 |
| 0.40 | 0.7 | - | corrected | 120 | -0.0006, 0.0027, 0.0071 | 0.0294 | 0.0611 | 8.7; 10 | 21.5; 33 | 0.4229, 0.3457 | 0 |
| 0.40 | 0.7 | - | uncorrected | 120 | -0.0264, 0.0610, 0.1275 | 0.0288 | 0.0572 | 14.2; 16 | 22.9; 22 | 0.4214, 0.3543 | 0 |
| 0.40 | 0.5 | + | corrected | 110 | -0.0004, 0.0013, 0.0035 | 0.0295 | 0.0604 | 0.0; 0 | 1.6; 3 | 0.4190, 0.3680 | 0 |
| 0.40 | 0.5 | + | uncorrected | 110 | -0.0260, 0.0518, 0.1116 | 0.0298 | 0.0600 | 0.5; 1 | 4.3; 2 | 0.4194, 0.3877 | 0 |

Every miss:

| case | noise scale | missed points (x_A, x_B), y, wrong reads (of 8; without noise of 1) |
|---|---|---|
| 0.85 ps, w = 0.7, B +, corrected | 1 | (-0.4, 0.6) y = -0.0060: 1 |
| 0.85 ps, w = 0.7, B +, corrected | 2 | (-0.4, 0.6) y = -0.0060: 3; (0.4, -0.6) y = +0.0060: 3; (-0.2, 0.2) y = -0.0578: 2; (-0.2, 0.4) y = +0.0518: 2; (-0.6, 1) y = +0.0457: 1 |
| 0.85 ps, w = 0.7, B +, uncorrected | 0 | (-0.4, 0.6) y = -0.0060: 1; (0.4, -0.8) y = -0.1035: 1; (0.6, -1) y = -0.0457: 1 |
| 0.85 ps, w = 0.7, B +, uncorrected | 1 | (0.6, -1) y = -0.0457: 8; (-0.4, 0.6) y = -0.0060: 5; (0.4, -0.8) y = -0.1035: 5; (0.2, -0.4) y = -0.0518: 1 |
| 0.85 ps, w = 0.7, B +, uncorrected | 2 | (0.6, -1) y = -0.0457: 8; (0.4, -0.8) y = -0.1035: 6; (-0.4, 0.6) y = -0.0060: 4; (-0.6, 1) y = +0.0457: 3; (0.4, -1) y = -0.2131: 3; (-0.2, 0.4) y = +0.0518: 1 |
| 0.85 ps, w = 0.7, B -, corrected | 1 | (0.4, 0.6) y = +0.0060: 5; (-0.4, -0.6) y = -0.0060: 3 |
| 0.85 ps, w = 0.7, B -, corrected | 2 | (0.4, 0.6) y = +0.0060: 5; (-0.2, -0.4) y = +0.0518: 3; (-0.4, -0.6) y = -0.0060: 2; (-0.6, -1) y = +0.0457: 1; (0, -0.2) y = +0.1095: 1; (0.6, 0.8) y = +0.0638: 1; (0.6, 1) y = -0.0457: 1 |
| 0.85 ps, w = 0.7, B -, uncorrected | 0 | (-0.4, -0.6) y = -0.0060: 1; (0.4, 0.8) y = -0.1035: 1; (0.6, 1) y = -0.0457: 1 |
| 0.85 ps, w = 0.7, B -, uncorrected | 1 | (0.4, 0.8) y = -0.1035: 8; (0.6, 1) y = -0.0457: 8; (-0.4, -0.6) y = -0.0060: 7; (-0.6, -0.8) y = -0.0638: 1 |
| 0.85 ps, w = 0.7, B -, uncorrected | 2 | (0.6, 1) y = -0.0457: 8; (-0.4, -0.6) y = -0.0060: 6; (0.4, 0.8) y = -0.1035: 4; (0.2, 0.4) y = -0.0518: 3; (-0.6, -1) y = +0.0457: 2; (-0.6, -0.8) y = -0.0638: 2; (0.2, 0.2) y = +0.0578: 1; (0.4, 1) y = -0.2131: 1 |
| 0.85 ps, w = 0.5, B +, uncorrected | 0 | (-1, 0.8) y = -0.1414: 1; (0.8, -1) y = -0.1414: 1 |
| 0.85 ps, w = 0.5, B +, uncorrected | 1 | (-1, 0.8) y = -0.1414: 8; (0.8, -1) y = -0.1414: 8; (0.6, -0.8) y = -0.1414: 3 |
| 0.85 ps, w = 0.5, B +, uncorrected | 2 | (0.8, -1) y = -0.1414: 8; (-1, 0.8) y = -0.1414: 7; (-0.8, 0.6) y = -0.1414: 2; (0.6, -0.8) y = -0.1414: 1 |
| 0.40 ps, w = 0.7, B +, corrected | 1 | (-0.4, 0.6) y = -0.0060: 4; (0.4, -0.6) y = +0.0060: 3; (-0.6, 1) y = +0.0457: 2 |
| 0.40 ps, w = 0.7, B +, corrected | 2 | (0.4, -0.6) y = +0.0060: 6; (-0.4, 0.6) y = -0.0060: 3; (0.6, -1) y = -0.0457: 3; (-0.6, 1) y = +0.0457: 2; (-0.4, 0.4) y = -0.1156: 2; (-0.2, 0.2) y = -0.0578: 2; (0.2, -0.2) y = +0.0578: 2; (0.6, -0.8) y = +0.0638: 2; (-0.6, 0.8) y = -0.0638: 1; (-0.4, 1) y = +0.2131: 1; (0.8, -1) y = +0.1216: 1 |
| 0.40 ps, w = 0.7, B +, uncorrected | 0 | (-0.6, 1) y = +0.0457: 1 |
| 0.40 ps, w = 0.7, B +, uncorrected | 1 | (-0.6, 1) y = +0.0457: 8; (0.4, -0.6) y = +0.0060: 3; (-0.2, 0.4) y = +0.0518: 2; (0.6, -1) y = -0.0457: 2; (-0.4, 0.8) y = +0.1035: 1; (0.2, -0.2) y = +0.0578: 1 |
| 0.40 ps, w = 0.7, B +, uncorrected | 2 | (-0.6, 1) y = +0.0457: 7; (0.4, -0.6) y = +0.0060: 3; (0.6, -1) y = -0.0457: 3; (-0.4, 0.8) y = +0.1035: 2; (0.6, -0.8) y = +0.0638: 2; (-0.4, 0.6) y = -0.0060: 1; (-0.2, 0.2) y = -0.0578: 1; (-0.2, 0.4) y = +0.0518: 1; (0.2, -0.4) y = -0.0518: 1; (0.2, -0.2) y = +0.0578: 1; (0.4, -0.8) y = -0.1035: 1 |
| 0.40 ps, w = 0.7, B -, corrected | 1 | (-0.4, -0.6) y = -0.0060: 5; (-0.6, -1) y = +0.0457: 2; (-0.2, -0.4) y = +0.0518: 1; (0.2, 0.2) y = +0.0578: 1; (0.4, 0.6) y = +0.0060: 1 |
| 0.40 ps, w = 0.7, B -, corrected | 2 | (-0.6, -1) y = +0.0457: 4; (0.4, 0.6) y = +0.0060: 4; (-0.4, -0.6) y = -0.0060: 3; (-0.2, -0.4) y = +0.0518: 3; (0.2, 0.2) y = +0.0578: 3; (0.2, 0.4) y = -0.0518: 3; (0.6, 1) y = -0.0457: 3; (-0.6, -0.8) y = -0.0638: 2; (0, -0.2) y = +0.1095: 2; (-0.4, -0.8) y = +0.1035: 1; (-0.4, -0.4) y = -0.1156: 1; (-0.2, -0.2) y = -0.0578: 1; (0.4, 0.4) y = +0.1156: 1; (0.6, 0.8) y = +0.0638: 1; (0.8, 1) y = +0.1216: 1 |
| 0.40 ps, w = 0.7, B -, uncorrected | 0 | (-0.6, -1) y = +0.0457: 1 |
| 0.40 ps, w = 0.7, B -, uncorrected | 1 | (-0.6, -1) y = +0.0457: 8; (0.6, 1) y = -0.0457: 3; (-0.2, -0.4) y = +0.0518: 2; (0.4, 0.6) y = +0.0060: 2; (0.2, 0.4) y = -0.0518: 1 |
| 0.40 ps, w = 0.7, B -, uncorrected | 2 | (-0.6, -1) y = +0.0457: 8; (0.4, 0.6) y = +0.0060: 6; (-0.4, -0.8) y = +0.1035: 1; (-0.4, -0.6) y = -0.0060: 1; (-0.2, -0.4) y = +0.0518: 1; (0.2, 0.2) y = +0.0578: 1; (0.2, 0.4) y = -0.0518: 1; (0.6, 0.6) y = +0.1734: 1; (0.6, 0.8) y = +0.0638: 1; (0.6, 1) y = -0.0457: 1 |
| 0.40 ps, w = 0.5, B +, corrected | 2 | (-0.8, 1) y = +0.1414: 2; (0, 0.2) y = +0.1414: 1 |
| 0.40 ps, w = 0.5, B +, uncorrected | 1 | (-0.8, 1) y = +0.1414: 1 |
| 0.40 ps, w = 0.5, B +, uncorrected | 2 | (-0.8, 1) y = +0.1414: 1; (0.8, -0.6) y = +0.1414: 1 |

### 5.3 The other reading of the zero, uncorrected cases

The plan subtracts the value "with all inputs at x = 0 (measured)". For the uncorrected cases I took it at lambda = 1/2. Whoever takes the zero of the
corrected case gets other counts from the same rows (no new run; `c2_extra.json`):

| set | friction (ps) | w | sign of B | wrong with the case's own zero (lambda = 1/2): no noise / 1 / 2 | wrong with the zero of the corrected case: no noise / 1 / 2 | reads |
|---|---|---|---|---|---|---|
| Q2 | 0.85 | 0.7 | + | 3 / 19 / 25 | 7 / 52 / 61 | 120 / 960 / 960 |
| Q2 | 0.85 | 0.7 | - | 3 / 24 / 27 | 7 / 53 / 55 | 120 / 960 / 960 |
| Q2 | 0.85 | 0.5 | + | 2 / 19 / 18 | 0 / 8 / 11 | 110 / 880 / 880 |
| Q2 | 0.40 | 0.7 | + | 1 / 17 / 23 | 4 / 17 / 25 | 120 / 960 / 960 |
| Q2 | 0.40 | 0.7 | - | 1 / 16 / 22 | 4 / 20 / 19 | 120 / 960 / 960 |
| Q2 | 0.40 | 0.5 | + | 0 / 1 / 2 | 0 / 0 / 4 | 110 / 880 / 880 |
| Q3 | 0.85 | 0.7 | + | 4 / 156 / 28 | 3 / 104 / 18 | 25 / 1,000 / 200 |
| Q3 | 0.85 | 0.5 | + | 0 / 10 / 10 | 2 / 80 / 16 | 25 / 1,000 / 200 |
| Q3 | 0.40 | 0.7 | + | 2 / 67 / 15 | 1 / 46 / 11 | 25 / 1,000 / 200 |
| Q3 | 0.40 | 0.5 | + | 0 / 1 / 6 | 0 / 16 / 6 | 25 / 1,000 / 200 |

### 5.4 Q1, comparator and noise width

| x | 0.85 ps, scale 1: reads; mean u; mean u - x; std u | 0.85 ps, scale 2: reads; mean u; mean u - x; std u | 0.40 ps, scale 1: reads; mean u; mean u - x; std u | 0.40 ps, scale 2: reads; mean u; mean u - x; std u |
|---|---|---|---|---|
| -1.0 | 91; -1.0017; -0.0017; 0.0201 | 46; -1.0032; -0.0032; 0.0336 | 98; -0.9961; +0.0039; 0.0310 | 57; -1.0042; -0.0042; 0.0646 |
| -0.9 | 95; -0.9030; -0.0030; 0.0247 | 49; -0.8947; +0.0053; 0.0461 | 95; -0.8952; +0.0048; 0.0293 | 38; -0.8879; +0.0121; 0.0624 |
| -0.8 | 88; -0.8012; -0.0012; 0.0233 | 40; -0.8142; -0.0142; 0.0453 | 110; -0.7976; +0.0024; 0.0269 | 40; -0.8120; -0.0120; 0.0647 |
| -0.7 | 106; -0.6990; +0.0010; 0.0234 | 43; -0.7034; -0.0034; 0.0497 | 96; -0.7020; -0.0020; 0.0302 | 39; -0.7042; -0.0042; 0.0623 |
| -0.6 | 91; -0.6022; -0.0022; 0.0214 | 52; -0.6045; -0.0045; 0.0490 | 97; -0.6043; -0.0043; 0.0348 | 38; -0.6035; -0.0035; 0.0577 |
| -0.5 | 101; -0.5003; -0.0003; 0.0234 | 39; -0.5019; -0.0019; 0.0361 | 95; -0.5041; -0.0041; 0.0321 | 42; -0.5058; -0.0058; 0.0629 |
| -0.4 | 83; -0.4017; -0.0017; 0.0216 | 59; -0.4030; -0.0030; 0.0487 | 102; -0.4023; -0.0023; 0.0338 | 49; -0.4187; -0.0187; 0.0565 |
| -0.3 | 103; -0.3024; -0.0024; 0.0202 | 47; -0.3156; -0.0156; 0.0361 | 100; -0.3020; -0.0020; 0.0291 | 46; -0.3020; -0.0020; 0.0599 |
| -0.2 | 98; -0.2051; -0.0051; 0.0217 | 40; -0.2142; -0.0142; 0.0388 | 96; -0.1998; +0.0002; 0.0266 | 58; -0.2060; -0.0060; 0.0550 |
| -0.1 | 99; -0.1031; -0.0031; 0.0215 | 55; -0.1061; -0.0061; 0.0392 | 76; -0.1016; -0.0016; 0.0349 | 59; -0.1044; -0.0044; 0.0561 |
| +0.0 | 96; -0.0025; -0.0025; 0.0232 | 44; -0.0046; -0.0046; 0.0422 | 112; -0.0053; -0.0053; 0.0302 | 48; -0.0145; -0.0145; 0.0601 |
| +0.1 | 105; +0.0959; -0.0041; 0.0236 | 50; +0.0888; -0.0112; 0.0379 | 90; +0.0960; -0.0040; 0.0311 | 58; +0.0831; -0.0169; 0.0617 |
| +0.2 | 91; +0.1942; -0.0058; 0.0205 | 63; +0.1850; -0.0150; 0.0396 | 87; +0.1997; -0.0003; 0.0275 | 45; +0.1867; -0.0133; 0.0596 |
| +0.3 | 91; +0.2971; -0.0029; 0.0221 | 52; +0.2995; -0.0005; 0.0404 | 111; +0.2996; -0.0004; 0.0328 | 65; +0.2914; -0.0086; 0.0559 |
| +0.4 | 101; +0.3937; -0.0063; 0.0166 | 55; +0.3898; -0.0102; 0.0393 | 94; +0.3962; -0.0038; 0.0260 | 53; +0.4001; +0.0001; 0.0502 |
| +0.5 | 111; +0.4953; -0.0047; 0.0174 | 47; +0.5008; +0.0008; 0.0414 | 90; +0.4973; -0.0027; 0.0291 | 43; +0.4862; -0.0138; 0.0536 |
| +0.6 | 99; +0.5970; -0.0030; 0.0202 | 46; +0.5794; -0.0206; 0.0415 | 98; +0.5938; -0.0062; 0.0284 | 55; +0.5873; -0.0127; 0.0539 |
| +0.7 | 116; +0.6993; -0.0007; 0.0196 | 51; +0.6937; -0.0063; 0.0319 | 108; +0.6946; -0.0054; 0.0243 | 55; +0.7075; +0.0075; 0.0490 |
| +0.8 | 98; +0.7930; -0.0070; 0.0170 | 50; +0.7955; -0.0045; 0.0322 | 99; +0.7979; -0.0021; 0.0244 | 44; +0.7958; -0.0042; 0.0507 |
| +0.9 | 87; +0.8978; -0.0022; 0.0168 | 47; +0.8937; -0.0063; 0.0338 | 99; +0.8957; -0.0043; 0.0270 | 47; +0.8953; -0.0047; 0.0440 |
| +1.0 | 98; +0.9963; -0.0037; 0.0181 | 49; +0.9968; -0.0032; 0.0350 | 95; +0.9974; -0.0026; 0.0288 | 45; +0.9889; -0.0111; 0.0487 |

At one x the standard deviation of u - x is that of u. Thresholds (at v0 + r M; the fit only where at least three inputs lie on the slope, A4):

| friction (ps) | noise scale | threshold r | inputs x with a share above r that is neither 0 nor 1: share | inputs with a share between 0.02 and 0.98 | x* | fitted width | reads on the wrong side of r (x = r left out) |
|---|---|---|---|---|---|---|---|
| 0.85 | 1 | -0.667 | -0.7: 0.075 | 1 | no fit | no fit | 8 of 2,048 |
| 0.85 | 1 | -0.333 | -0.3: 0.961 | 1 | no fit | no fit | 4 of 2,048 |
| 0.85 | 1 | +0.000 | +0.0: 0.458 | 1 | no fit | no fit | 0 of 1,952 |
| 0.85 | 1 | +0.333 | +0.3: 0.022 | 1 | no fit | no fit | 2 of 2,048 |
| 0.85 | 1 | +0.667 | +0.7: 0.966 | 1 | no fit | no fit | 4 of 2,048 |
| 0.85 | 2 | -0.667 | -0.7: 0.256; -0.6: 0.904 | 2 | no fit | no fit | 16 of 1,024 |
| 0.85 | 2 | -0.333 | -0.4: 0.034; -0.3: 0.723 | 2 | no fit | no fit | 15 of 1,024 |
| 0.85 | 2 | +0.000 | +0.0: 0.500 | 1 | no fit | no fit | 0 of 980 |
| 0.85 | 2 | +0.333 | +0.3: 0.212; +0.4: 0.909 | 2 | no fit | no fit | 16 of 1,024 |
| 0.85 | 2 | +0.667 | +0.7: 0.804 | 1 | no fit | no fit | 10 of 1,024 |
| 0.40 | 1 | -0.667 | -0.7: 0.125; -0.6: 0.969 | 2 | no fit | no fit | 15 of 2,048 |
| 0.40 | 1 | -0.333 | -0.4: 0.020; -0.3: 0.900 | 1 | no fit | no fit | 12 of 2,048 |
| 0.40 | 1 | +0.000 | +0.0: 0.402 | 1 | no fit | no fit | 0 of 1,936 |
| 0.40 | 1 | +0.333 | +0.3: 0.162 | 1 | no fit | no fit | 18 of 2,048 |
| 0.40 | 1 | +0.667 | +0.7: 0.861 | 1 | no fit | no fit | 15 of 2,048 |
| 0.40 | 2 | -0.667 | -0.7: 0.231; -0.6: 0.816 | 2 | no fit | no fit | 16 of 1,024 |
| 0.40 | 2 | -0.333 | -0.4: 0.082; -0.3: 0.674 | 2 | no fit | no fit | 19 of 1,024 |
| 0.40 | 2 | +0.000 | -0.1: 0.051; +0.0: 0.438; +0.1: 0.931 | 3 | +0.0074 | 0.0631 | 7 of 976 |
| 0.40 | 2 | +0.333 | +0.3: 0.215; +0.4: 0.887 | 2 | no fit | no fit | 20 of 1,024 |
| 0.40 | 2 | +0.667 | +0.6: 0.091; +0.7: 0.745 | 2 | no fit | no fit | 19 of 1,024 |

The shift that the noise makes (mean of u - x with noise less that without), and the width, by parts of x (`c2_extra.json`):

| friction (ps) | noise scale | x | reads | shift that the noise makes (chance) | width |
|---|---|---|---|---|---|
| 0.85 | 1 | all | 2,048 | -0.0028 (0.0004) | 0.0209 |
| 0.85 | 1 | -1.0 to -0.7 | 380 | -0.0013 (0.0012) | 0.0229 |
| 0.85 | 1 | -0.6 to -0.1 | 575 | -0.0028 (0.0009) | 0.0217 |
| 0.85 | 1 | 0 to 0.5 | 595 | -0.0042 (0.0008) | 0.0207 |
| 0.85 | 1 | 0.6 to 1.0 | 498 | -0.0022 (0.0008) | 0.0185 |
| 0.85 | 2 | all | 1,024 | -0.0065 (0.0012) | 0.0403 |
| 0.85 | 2 | -1.0 to -0.7 | 178 | -0.0035 (0.0032) | 0.0440 |
| 0.85 | 2 | -0.6 to -0.1 | 292 | -0.0082 (0.0024) | 0.0423 |
| 0.85 | 2 | 0 to 0.5 | 311 | -0.0071 (0.0023) | 0.0401 |
| 0.85 | 2 | 0.6 to 1.0 | 243 | -0.0059 (0.0022) | 0.0350 |
| 0.40 | 1 | all | 2,048 | -0.0018 (0.0006) | 0.0295 |
| 0.40 | 1 | -1.0 to -0.7 | 399 | +0.0018 (0.0015) | 0.0293 |
| 0.40 | 1 | -0.6 to -0.1 | 566 | -0.0025 (0.0013) | 0.0319 |
| 0.40 | 1 | 0 to 0.5 | 584 | -0.0024 (0.0012) | 0.0296 |
| 0.40 | 1 | 0.6 to 1.0 | 499 | -0.0028 (0.0012) | 0.0266 |
| 0.40 | 2 | all | 1,024 | -0.0062 (0.0017) | 0.0567 |
| 0.40 | 2 | -1.0 to -0.7 | 174 | -0.0027 (0.0048) | 0.0636 |
| 0.40 | 2 | -0.6 to -0.1 | 292 | -0.0073 (0.0034) | 0.0578 |
| 0.40 | 2 | 0 to 0.5 | 312 | -0.0098 (0.0032) | 0.0570 |
| 0.40 | 2 | 0.6 to 1.0 | 246 | -0.0032 (0.0031) | 0.0495 |

### 5.5 Noise of the single arms

Rows of Q2 and Q3: distance of an arm's output from its mean output without noise at the same x, along the axis of the set. It goes with
sqrt(W0/W) as planned: on A85 within 0.5 % at scale 1 and 2.5 % at scale 2 (chance 1.2 and 1.5 %).

| arm | friction (ps) | noise scale | W / W0 | slots | rms along the set's axis | over the standard arm's | sqrt(W0 / W) | rms x sqrt(W / W0) / scale |
|---|---|---|---|---|---|---|---|---|
| A85 | 0.85 | 1 | 1.2088 | 6,256 | 0.00588 | 0.9136 | 0.9095 | 0.00646 |
| A85 | 0.85 | 1 | 1.0000 | 7,936 | 0.00643 | 1.0000 | 1.0000 | 0.00643 |
| A85 | 0.85 | 1 | 0.7912 | 6,256 | 0.00722 | 1.1227 | 1.1242 | 0.00642 |
| A85 | 0.85 | 2 | 1.2088 | 4,320 | 0.01190 | 0.9205 | 0.9095 | 0.00654 |
| A85 | 0.85 | 2 | 1.0000 | 4,736 | 0.01293 | 1.0000 | 1.0000 | 0.00646 |
| A85 | 0.85 | 2 | 0.7912 | 4,320 | 0.01489 | 1.1519 | 1.1242 | 0.00662 |
| A85 | 0.40 | 1 | 1.2088 | 6,256 | 0.00564 | 0.9138 | 0.9095 | 0.00620 |
| A85 | 0.40 | 1 | 1.0000 | 7,936 | 0.00617 | 1.0000 | 1.0000 | 0.00617 |
| A85 | 0.40 | 1 | 0.7912 | 6,256 | 0.00697 | 1.1294 | 1.1242 | 0.00620 |
| A85 | 0.40 | 2 | 1.2088 | 4,320 | 0.01129 | 0.9030 | 0.9095 | 0.00621 |
| A85 | 0.40 | 2 | 1.0000 | 4,736 | 0.01251 | 1.0000 | 1.0000 | 0.00625 |
| A85 | 0.40 | 2 | 0.7912 | 4,320 | 0.01410 | 1.1274 | 1.1242 | 0.00627 |
| A85S | 0.85 | 1 | 1.2088 | 1,008 | 0.00578 | - | 0.9095 | 0.00635 |
| A85S | 0.85 | 1 | 0.7912 | 1,008 | 0.00730 | - | 1.1242 | 0.00649 |
| A85S | 0.85 | 2 | 1.2088 | 208 | 0.01096 | - | 0.9095 | 0.00603 |
| A85S | 0.85 | 2 | 0.7912 | 208 | 0.01292 | - | 1.1242 | 0.00575 |
| A85S | 0.40 | 1 | 1.2088 | 1,008 | 0.00565 | - | 0.9095 | 0.00621 |
| A85S | 0.40 | 1 | 0.7912 | 1,008 | 0.00641 | - | 1.1242 | 0.00570 |
| A85S | 0.40 | 2 | 1.2088 | 208 | 0.01140 | - | 0.9095 | 0.00627 |
| A85S | 0.40 | 2 | 0.7912 | 208 | 0.01517 | - | 1.1242 | 0.00675 |

### 5.6 Speed and density

Without noise the largest speed of the analogue rows on A85 is 0.3597 (0.85 ps) and 0.3562 (0.40 ps), and the lowest density 0.4634 and 0.4829. These are
inside plan 2's limits of 0.36 and 0.45. On A85S they are 0.3475 and 0.4517 at 0.85 ps, and 0.3627 and 0.4597 at 0.40 ps. The speed 0.3627 is 0.0027
above the limit; the held rows of the A85S tables reach 0.3644 there (part 1 found 0.3603 with bits at this clock). The plan uses the limits for no choice here.

## 6. The stored state in detail

**The stage.** After the read end of slot k (42.864) the program stops at the first end of a chunk of 800 steps, that is before the edge of
the levels (51.0). It forms v from the outputs of all arms of a group, adds s_stage x spread x a Gaussian number, counts the thresholds
below the sum, and writes the level of the register for slot k + 1. The spread is that of the set's tuning rows at scale 1 (A6), one number
per set, also for the rows at scale 2.

**The input sequence of ACC** is Part V's. Its text, Appendix A.9, and its package (`ha\ha_jobs.py`, list `tog`, as -1 and +1) both give
0 0 1 0 1 1 0 0 0 1 0 1 0 0 1 1 0 1 0 0 0 0 1 0. It is the one that A6 quotes. The reserve sequence of the plan is not used. Part V judged its
updates against the register's own read in the slot before; here they are judged as the plan says, against the bits that the arms held.

Axis, thresholds and margins (tuning rows, frozen before the loop rows):

| set | theta (deg) | thresholds | margins (rule A2) | margins (rule of 1.1; its theta) | spread | F of the thresholds | wrong levels: no noise; scale 1 | levels inside the bounds | largest speed, lowest density without noise |
|---|---|---|---|---|---|---|---|---|---|
| ACC-85 | 326.0 | -0.17504, +0.44214 | 0.30830, 0.30784 | 0.30830, 0.30784 (326.0) | 0.00864 | 35.69, 35.64 | 0 of 128; 0 of 128 | yes | 0.3500, 0.4663 |
| ACC-40 | 318.5 | -0.11841, +0.30365 | 0.21072, 0.21045 | 0.21073, 0.21045 (318.5) | 0.00857 | 24.60, 24.57 | 0 of 128; 0 of 128 | yes | 0.3518, 0.4861 |
| SER-85 | 325.5 | -0.40183, +0.21534, +0.83250 | 0.30826, 0.30780, 0.30735 | 0.30827, 0.30781, 0.30739 (325.5) | 0.00970 | 31.79, 31.74, 31.69 | 0 of 128; 0 of 128 | yes | 0.3500, 0.4663 |
| SER-40 | 318.5 | -0.28306, +0.13900, +0.56106 | 0.21063, 0.21036, 0.21009 | 0.21064, 0.21037, 0.21010 (318.5) | 0.01060 | 19.87, 19.84, 19.82 | 0 of 128; 0 of 128 | yes | 0.3518, 0.4861 |

The other two read ends (tuning rows; reported, not used):

| set | read end | theta (deg) | smallest margin | spread | smallest F (tuning rows) |
|---|---|---|---|---|---|
| ACC-85 | 38.864 | 325.5 | 0.3072 | 0.00807 | 38.07 |
| ACC-85 | 42.864 | 326.0 | 0.3078 | 0.00864 | 35.64 |
| ACC-85 | 46.864 | 326.5 | 0.2835 | 0.00898 | 31.57 |
| ACC-40 | 38.864 | 318.5 | 0.2099 | 0.00837 | 25.07 |
| ACC-40 | 42.864 | 318.5 | 0.2104 | 0.00857 | 24.57 |
| ACC-40 | 46.864 | 327.5 | 0.1742 | 0.00851 | 20.48 |
| SER-85 | 38.864 | 325.5 | 0.3063 | 0.00978 | 31.31 |
| SER-85 | 42.864 | 325.5 | 0.3073 | 0.00970 | 31.69 |
| SER-85 | 46.864 | 324.0 | 0.2760 | 0.01019 | 27.07 |
| SER-40 | 38.864 | 318.5 | 0.2093 | 0.01028 | 20.36 |
| SER-40 | 42.864 | 318.5 | 0.2101 | 0.01060 | 19.82 |
| SER-40 | 46.864 | 328.0 | 0.1651 | 0.01027 | 16.07 |

All loop rows:

| set | rows | noise scale | s_stage | groups | slots read of planned (rows lost) | wrong levels | wrong updates | reads that differ from the ideal sequence | wrong sum bits | wrong carries (8 per word) | wrong words |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ACC-85 | toggle | no noise | 0 | 2 | 48 of 48 (0) | 0 | **0** of 48 | **0** of 48 | - | - | - |
| ACC-85 | hold | no noise | 0 | 2 | 48 of 48 (0) | 0 | **0** of 48 | **0** of 48 | - | - | - |
| ACC-85 | toggle | 1 | 0 | 32 | 768 of 768 (0) | 0 | **0** of 768 | **0** of 768 | - | - | - |
| ACC-85 | hold | 1 | 0 | 16 | 384 of 384 (0) | 0 | **0** of 384 | **0** of 384 | - | - | - |
| ACC-85 | toggle | 1 | 1 | 32 | 768 of 768 (0) | 0 | **0** of 768 | **0** of 768 | - | - | - |
| ACC-85 | hold | 1 | 1 | 16 | 384 of 384 (0) | 0 | **0** of 384 | **0** of 384 | - | - | - |
| ACC-85 | toggle | 2 | 0 | 32 | 768 of 768 (0) | 0 | **0** of 768 | **0** of 768 | - | - | - |
| ACC-85 | hold | 2 | 0 | 16 | 384 of 384 (0) | 0 | **0** of 384 | **0** of 384 | - | - | - |
| ACC-85 | toggle | 2 | 1 | 32 | 768 of 768 (0) | 0 | **0** of 768 | **0** of 768 | - | - | - |
| ACC-85 | hold | 2 | 1 | 16 | 384 of 384 (0) | 0 | **0** of 384 | **0** of 384 | - | - | - |
| ACC-85 | hold, 96 slots | 1 | 1 | 4 | 384 of 384 (0) | 0 | **0** of 384 | **0** of 384 | - | - | - |
| ACC-85 | hold, 96 slots | 2 | 1 | 4 | 384 of 384 (0) | 0 | **0** of 384 | **0** of 384 | - | - | - |
| ACC-40 | toggle | no noise | 0 | 2 | 48 of 48 (0) | 0 | **0** of 48 | **0** of 48 | - | - | - |
| ACC-40 | hold | no noise | 0 | 2 | 48 of 48 (0) | 0 | **0** of 48 | **0** of 48 | - | - | - |
| ACC-40 | toggle | 1 | 0 | 32 | 768 of 768 (0) | 0 | **0** of 768 | **0** of 768 | - | - | - |
| ACC-40 | hold | 1 | 0 | 16 | 384 of 384 (0) | 0 | **0** of 384 | **0** of 384 | - | - | - |
| ACC-40 | toggle | 1 | 1 | 32 | 768 of 768 (0) | 0 | **0** of 768 | **0** of 768 | - | - | - |
| ACC-40 | hold | 1 | 1 | 16 | 384 of 384 (0) | 0 | **0** of 384 | **0** of 384 | - | - | - |
| ACC-40 | toggle | 2 | 0 | 32 | 768 of 768 (0) | 0 | **0** of 768 | **0** of 768 | - | - | - |
| ACC-40 | hold | 2 | 0 | 16 | 384 of 384 (0) | 0 | **0** of 384 | **0** of 384 | - | - | - |
| ACC-40 | toggle | 2 | 1 | 32 | 768 of 768 (0) | 0 | **0** of 768 | **0** of 768 | - | - | - |
| ACC-40 | hold | 2 | 1 | 16 | 384 of 384 (0) | 0 | **0** of 384 | **0** of 384 | - | - | - |
| ACC-40 | hold, 96 slots | 1 | 1 | 4 | 384 of 384 (0) | 0 | **0** of 384 | **0** of 384 | - | - | - |
| ACC-40 | hold, 96 slots | 2 | 1 | 4 | 384 of 384 (0) | 0 | **0** of 384 | **0** of 384 | - | - | - |
| SER-85 | words | no noise | 0 | 8 | 128 of 128 (0) | 0 | - | - | **0** of 128 | **0** of 128 | **0** of 16 |
| SER-85 | words | 1 | 0 | 64 | 1,024 of 1,024 (0) | 0 | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 |
| SER-85 | words | 1 | 1 | 64 | 1,024 of 1,024 (0) | 0 | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 |
| SER-85 | words | 2 | 0 | 64 | 1,024 of 1,024 (0) | 0 | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 |
| SER-85 | words | 2 | 1 | 64 | 1,024 of 1,024 (0) | 0 | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 |
| SER-40 | words | no noise | 0 | 8 | 128 of 128 (0) | 0 | - | - | **0** of 128 | **0** of 128 | **0** of 16 |
| SER-40 | words | 1 | 0 | 64 | 1,024 of 1,024 (0) | 0 | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 |
| SER-40 | words | 1 | 1 | 64 | 1,024 of 1,024 (0) | 0 | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 |
| SER-40 | words | 2 | 0 | 64 | 1,024 of 1,024 (0) | 0 | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 |
| SER-40 | words | 2 | 1 | 64 | 1,024 of 1,024 (0) | 0 | - | - | **0** of 1,024 | **0** of 1,024 | **0** of 128 |

| set | rows | noise scale | s_stage | spread of v (rows less the same levels without noise) | smallest F | smallest F with the stage's number | rms of the stage's number | lowest right | mean shift of v | slots at level 0/1/2(/3) | largest speed, lowest density | stored decisions are those of the stored reads, and were written | v stored less v from y |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ACC-85 | toggle | no noise | 0 | - | - | - | 0.00000 | 1.000 | 0.00000 | 15/24/9 | 0.3502, 0.4658 | yes | 1e-12 |
| ACC-85 | hold | no noise | 0 | - | - | - | 0.00000 | 1.000 | 0.00000 | 24/24/0 | 0.3480, 0.4657 | yes | 9e-13 |
| ACC-85 | toggle | 1 | 0 | 0.00892 | 34.52 | 34.52 | 0.00000 | 0.897 | -0.00036 | 240/384/144 | 0.3903, 0.4119 | yes | 1e-12 |
| ACC-85 | hold | 1 | 0 | 0.00836 | 36.84 | 36.84 | 0.00000 | 0.922 | 0.00060 | 192/192/0 | 0.3887, 0.3948 | yes | 1e-12 |
| ACC-85 | toggle | 1 | 1 | 0.00863 | 35.67 | 25.93 | 0.00856 | 0.869 | -0.00050 | 240/384/144 | 0.3929, 0.4151 | yes | 1e-12 |
| ACC-85 | hold | 1 | 1 | 0.00893 | 34.48 | 25.18 | 0.00850 | 0.880 | -0.00124 | 192/192/0 | 0.3891, 0.4080 | yes | 1e-12 |
| ACC-85 | toggle | 2 | 0 | 0.01811 | 17.00 | 17.00 | 0.00000 | 0.773 | -0.00178 | 240/384/144 | 0.4201, 0.3109 | yes | 1e-12 |
| ACC-85 | hold | 2 | 0 | 0.01833 | 16.79 | 16.79 | 0.00000 | 0.809 | -0.00046 | 192/192/0 | 0.4190, 0.3401 | yes | 1e-12 |
| ACC-85 | toggle | 2 | 1 | 0.01826 | 16.86 | 15.49 | 0.00859 | 0.784 | -0.00235 | 240/384/144 | 0.4207, 0.3393 | yes | 1e-12 |
| ACC-85 | hold | 2 | 1 | 0.01600 | 19.24 | 17.55 | 0.00817 | 0.797 | 0.00132 | 192/192/0 | 0.4204, 0.3341 | yes | 1e-12 |
| ACC-85 | hold, 96 slots | 1 | 1 | 0.00856 | 35.95 | 25.26 | 0.00824 | 0.853 | 0.00030 | 192/192/0 | 0.3890, 0.4179 | yes | 1e-12 |
| ACC-85 | hold, 96 slots | 2 | 1 | 0.01704 | 18.07 | 15.97 | 0.00801 | 0.815 | -0.00039 | 192/192/0 | 0.4185, 0.3492 | yes | 9e-13 |
| ACC-40 | toggle | no noise | 0 | - | - | - | 0.00000 | 1.000 | 0.00000 | 15/24/9 | 0.3519, 0.4861 | yes | 1e-12 |
| ACC-40 | hold | no noise | 0 | - | - | - | 0.00000 | 1.001 | 0.00000 | 24/24/0 | 0.3520, 0.4861 | yes | 1e-12 |
| ACC-40 | toggle | 1 | 0 | 0.00881 | 23.90 | 23.90 | 0.00000 | 0.885 | -0.00102 | 240/384/144 | 0.3999, 0.4276 | yes | 1e-12 |
| ACC-40 | hold | 1 | 0 | 0.00882 | 23.86 | 23.86 | 0.00000 | 0.868 | -0.00040 | 192/192/0 | 0.3962, 0.4225 | yes | 1e-12 |
| ACC-40 | toggle | 1 | 1 | 0.00847 | 24.85 | 17.68 | 0.00851 | 0.809 | -0.00078 | 240/384/144 | 0.4018, 0.4227 | yes | 1e-12 |
| ACC-40 | hold | 1 | 1 | 0.00886 | 23.75 | 16.99 | 0.00858 | 0.798 | -0.00008 | 192/192/0 | 0.3961, 0.4277 | yes | 1e-12 |
| ACC-40 | toggle | 2 | 0 | 0.01753 | 12.00 | 12.00 | 0.00000 | 0.724 | -0.00289 | 240/384/144 | 0.4209, 0.3334 | yes | 1e-12 |
| ACC-40 | hold | 2 | 0 | 0.01720 | 12.24 | 12.24 | 0.00000 | 0.775 | -0.00272 | 192/192/0 | 0.4251, 0.3626 | yes | 1e-12 |
| ACC-40 | toggle | 2 | 1 | 0.01682 | 12.51 | 11.40 | 0.00867 | 0.732 | -0.00143 | 240/384/144 | 0.4215, 0.3507 | yes | 1e-12 |
| ACC-40 | hold | 2 | 1 | 0.01709 | 12.32 | 11.07 | 0.00821 | 0.774 | -0.00127 | 192/192/0 | 0.4211, 0.3235 | yes | 1e-12 |
| ACC-40 | hold, 96 slots | 1 | 1 | 0.00877 | 24.01 | 16.84 | 0.00826 | 0.818 | 0.00010 | 192/192/0 | 0.3952, 0.4240 | yes | 1e-12 |
| ACC-40 | hold, 96 slots | 2 | 1 | 0.01857 | 11.33 | 9.96 | 0.00882 | 0.732 | -0.00338 | 192/192/0 | 0.4214, 0.3602 | yes | 1e-12 |
| SER-85 | words | no noise | 0 | - | - | - | 0.00000 | 1.000 | 0.00000 | 18/44/57/9 | 0.3500, 0.4663 | yes | 1e-12 |
| SER-85 | words | 1 | 0 | 0.01056 | 29.11 | 29.11 | 0.00000 | 0.891 | -0.00124 | 153/374/393/104 | 0.3964, 0.4064 | yes | 1e-12 |
| SER-85 | words | 1 | 1 | 0.01009 | 30.47 | 22.10 | 0.00963 | 0.854 | -0.00031 | 163/416/348/97 | 0.3958, 0.4054 | yes | 1e-12 |
| SER-85 | words | 2 | 0 | 0.02048 | 15.01 | 15.01 | 0.00000 | 0.779 | -0.00395 | 152/434/336/102 | 0.4199, 0.3351 | yes | 1e-12 |
| SER-85 | words | 2 | 1 | 0.02010 | 15.29 | 13.59 | 0.00999 | 0.718 | -0.00220 | 146/392/373/113 | 0.4200, 0.3338 | yes | 1e-12 |
| SER-40 | words | no noise | 0 | - | - | - | 0.00000 | 1.000 | 0.00000 | 24/50/45/9 | 0.3518, 0.4861 | yes | 2e-12 |
| SER-40 | words | 1 | 0 | 0.01042 | 20.16 | 20.16 | 0.00000 | 0.826 | -0.00094 | 178/397/346/103 | 0.3983, 0.4240 | yes | 2e-12 |
| SER-40 | words | 1 | 1 | 0.01078 | 19.48 | 13.59 | 0.01068 | 0.763 | -0.00118 | 158/407/373/86 | 0.3984, 0.4233 | yes | 1e-12 |
| SER-40 | words | 2 | 0 | 0.02122 | 9.90 | 9.90 | 0.00000 | 0.659 | -0.00326 | 160/390/376/98 | 0.4254, 0.3491 | yes | 2e-12 |
| SER-40 | words | 2 | 1 | 0.02185 | 9.61 | 8.56 | 0.01093 | 0.604 | -0.00368 | 169/396/356/103 | 0.4237, 0.3540 | yes | 2e-12 |

**What is counted.** A row of ACC has 24 updates, one decision per counted slot; the last one is decided but no slot follows that could hold it. A word of SER has 8 carries;
7 are written into c and the last one is only decided (A6), so of 1,024 carries 896 are written.
The stage's first decision (at the read of slot 0, it writes a of slot 1) is not counted by the plan. It was right in all 408 groups of ACC-85 and ACC-40.
"Smallest F": smallest margin over the spread of these rows. "With the stage's number": the same with the stage's random number in the
spread, which is what the decision sees. "Lowest right": distance of the closest right decision from its threshold, in margins.

## 7. Test of the loop

Before any count (`c2_loop_test_<set>.json`). Ten groups per set ran in the loop. The bits that the register must get were worked out
beforehand by logic alone, and the same rows ran once more without the loop with these bits given from the start. Six groups are
without noise and with s_stage = 0. In two of them one or two whole levels are added to the decision in one slot, so that a wrong bit is
decided on purpose; the later slots must then follow it (or stay as they were, where the decision is the same bit after all). Four groups have noise at scale 1 or 2 and s_stage = 1. **Passed in all four sets: the levels
are the same, and the outputs are the same to the last bit.**

| set | row | what | noise scale | s_stage | made-up levels added to the decision | register, slot by slot | levels written = those worked out beforehand | largest difference of an output y | v in the loop less v after the run |
|---|---|---|---|---|---|---|---|---|---|
| ACC-85 | toggle | start 1 | 0 | 0 | - | 1111001000011000100111110 | yes | 0 | 0e+00 |
| ACC-85 | toggle | start 0 | 0 | 0 | - | 0000110111100111011000001 | yes | 0 | 0e+00 |
| ACC-85 | hold | start 1 | 0 | 0 | - | 1111111111111111111111111 | yes | 0 | 0e+00 |
| ACC-85 | hold | start 0 | 0 | 0 | - | 0000000000000000000000000 | yes | 0 | 0e+00 |
| ACC-85 | hold | start 0 | 0 | 0 | slot 5: +1 | 0000001111111111111111111 | yes | 0 | 0e+00 |
| ACC-85 | toggle | start 1 | 0 | 0 | slot 11: +1 | 1111001000010111011000001 | yes | 0 | 0e+00 |
| ACC-85 | toggle | start 0 | 1 | 1 | - | 0000110111100111011000001 | yes | 0 | 0e+00 |
| ACC-85 | toggle | start 1 | 1 | 1 | - | 1111001000011000100111110 | yes | 0 | 0e+00 |
| ACC-85 | toggle | start 0 | 1 | 1 | - | 0000110111100111011000001 | yes | 0 | 0e+00 |
| ACC-85 | toggle | start 1 | 2 | 1 | - | 1111001000011000100111110 | yes | 0 | 0e+00 |
| SER-85 | words | words 234 + 224; 59 + 174 | 0 | 0 | - | 00000001100111110 | yes | 0 | 0e+00 |
| SER-85 | words | words 233 + 248; 231 + 3 | 0 | 0 | - | 00000111101110000 | yes | 0 | 0e+00 |
| SER-85 | words | words 83 + 84; 88 + 100 | 0 | 0 | - | 00000010100000001 | yes | 0 | 0e+00 |
| SER-85 | words | words 255 + 1; 255 + 1 | 0 | 0 | - | 00111111101111111 | yes | 0 | 0e+00 |
| SER-85 | words | words 0 + 0; 0 + 0 | 0 | 0 | slot 3: +1 | 00000000000000000 | yes | 0 | 0e+00 |
| SER-85 | words | words 0 + 0; 0 + 0 | 0 | 0 | slot 3: +2 | 00001000000000000 | yes | 0 | 0e+00 |
| SER-85 | words | words 92 + 231; 243 + 139 | 1 | 1 | - | 00001111101100000 | yes | 0 | 0e+00 |
| SER-85 | words | words 136 + 252; 233 + 21 | 1 | 1 | - | 00000111101000000 | yes | 0 | 0e+00 |
| SER-85 | words | words 169 + 3; 89 + 171 | 1 | 1 | - | 00110000001101111 | yes | 0 | 0e+00 |
| SER-85 | words | words 243 + 91; 32 + 204 | 2 | 1 | - | 00110011100000000 | yes | 0 | 0e+00 |
| ACC-40 | toggle | start 1 | 0 | 0 | - | 1111001000011000100111110 | yes | 0 | 0e+00 |
| ACC-40 | toggle | start 0 | 0 | 0 | - | 0000110111100111011000001 | yes | 0 | 0e+00 |
| ACC-40 | hold | start 1 | 0 | 0 | - | 1111111111111111111111111 | yes | 0 | 0e+00 |
| ACC-40 | hold | start 0 | 0 | 0 | - | 0000000000000000000000000 | yes | 0 | 0e+00 |
| ACC-40 | hold | start 0 | 0 | 0 | slot 5: +1 | 0000001111111111111111111 | yes | 0 | 0e+00 |
| ACC-40 | toggle | start 1 | 0 | 0 | slot 11: +1 | 1111001000010111011000001 | yes | 0 | 0e+00 |
| ACC-40 | toggle | start 0 | 1 | 1 | - | 0000110111100111011000001 | yes | 0 | 0e+00 |
| ACC-40 | toggle | start 1 | 1 | 1 | - | 1111001000011000100111110 | yes | 0 | 0e+00 |
| ACC-40 | toggle | start 0 | 1 | 1 | - | 0000110111100111011000001 | yes | 0 | 0e+00 |
| ACC-40 | toggle | start 1 | 2 | 1 | - | 1111001000011000100111110 | yes | 0 | 0e+00 |
| SER-40 | words | words 60 + 199; 134 + 150 | 0 | 0 | - | 00001111100110000 | yes | 0 | 0e+00 |
| SER-40 | words | words 145 + 216; 218 + 96 | 0 | 0 | - | 00000010000000001 | yes | 0 | 0e+00 |
| SER-40 | words | words 94 + 246; 220 + 112 | 0 | 0 | - | 00011111100000111 | yes | 0 | 0e+00 |
| SER-40 | words | words 255 + 1; 255 + 1 | 0 | 0 | - | 00111111101111111 | yes | 0 | 0e+00 |
| SER-40 | words | words 0 + 0; 0 + 0 | 0 | 0 | slot 3: +1 | 00000000000000000 | yes | 0 | 0e+00 |
| SER-40 | words | words 0 + 0; 0 + 0 | 0 | 0 | slot 3: +2 | 00001000000000000 | yes | 0 | 0e+00 |
| SER-40 | words | words 169 + 48; 227 + 34 | 1 | 1 | - | 00000001000100011 | yes | 0 | 0e+00 |
| SER-40 | words | words 92 + 159; 133 + 255 | 1 | 1 | - | 00001110001111111 | yes | 0 | 0e+00 |
| SER-40 | words | words 239 + 229; 36 + 139 | 1 | 1 | - | 00111101100000000 | yes | 0 | 0e+00 |
| SER-40 | words | words 108 + 53; 81 + 143 | 2 | 1 | - | 00001111101111100 | yes | 0 | 0e+00 |

## 8. Checks

**What I took over and how I checked it.** The first subagent left the frozen tables with their raw rows and the programs `c2_common.py`, `c2_tables.py`,
`c2_analogue.py`, `c2_loop.py`, `c2_fake.py`. I read all of them and the modules of part 1 below them. I ran them as they were; I changed none.

- **The tables** (`c2_check_tables.py`, `c2_check_tables.json`, 17:54:00, processor). Made again from the raw rows by other code: largest difference 3.3e-16. 26 held rows once
  more on the processor against the card: 9.6e-16. u at lambda = 0.25, 0.5 and 0.75 of the standard arm is part 1's TC3 to four digits. 38 rows held at Lambda(x)
  with x between the points gave u = x within 6.2e-6.
- **Dry runs** (`c2_dry2.py`, folder `c2_dry2`, made-up outputs only): the whole chain from the tables to the counts; once more with 14 times the noise in the loops, 4 times
  in the analogue rows, and a lost row in every loop file.
- **Second reader** (`c2_reader.py`, `c2_reader.json`). I wrote it from the plan's text with plain loops; it uses nothing of the driver. It makes tables, inverse,
  axes, zeros, gains, thresholds and cuts anew, recomputes every level that was run, repeats every decision of the stage from the stored outputs, and
  counts. All 34 entries of Q3, 36 of Q2, 6 of Q1 and 34 loop tests are the driver's; no number differs by more than 1e-15. On the made-up rows
  with hundreds of errors both agreed too.
- **Rows once more on the processor** (`c2_row_check.py`, three files `c2_row_check_*.json`): 15 stored rows, of every kind of set, all widths, both friction times, scales 0, 1 and 2,
  both reads. Largest difference of an output 6.8e-13 (the files hold 12 digits).
- **The loop with real decisions on the processor** (`c2_loop_cpu.py`, `c2_loop_cpu.json`): one group of ACC-85 (scale 2) and one of SER-85 (scale 1), both with s_stage = 1. Levels and
  decisions are those of the card, v within 1.1e-15.
- **Order and hashes** (`c2_verify.py`): tables and cases are older than the first analogue row; every cut and every test of the loop is older than the loop rows of its set;
  all 42 row files and 7 frozen files have the hashes of the logs; 7,332 rows with noise have 7,332 different seeds, none of part 1's; part 1's 51 data files are unchanged.

## 9. Files

`c2_ROWS3.md` (continuation of `ROWS3.md`) says how to read every row without the driver, and gives the seeds.

Programs: `c2_common.py` (seeds, tables, row files), `c2_tables.py` (tables, zeros, cases), `c2_analogue.py` (rows and counts of Q1 to Q3), `c2_loop.py` (stage, loops, counts), all four of the
first subagent; `c2_reader.py` (second reader), `c2_extra.py` (further looks), `c2_full.py` (full result file), `c2_report.py` with `c2_report_text.md` and `c2_extra_tables.py` (this report),
`c2_make_rows_md.py`, `c2_check_tables.py`, `c2_row_check.py`, `c2_loop_cpu.py`, `c2_verify.py` (checks); `c2_fake.py`, `c2_dry*.py` (dry runs).

Row files, in the order in which they were made:

| file | rows | with noise | slots | rows lost | seconds on the card | time | SHA-256 |
|---|---|---|---|---|---|---|---|
| c2_rows\c2_Q3_85_w0.7_cor.json | 156 | 152 | 17 | 0 | 19.1 | 18:01:37 | aa7ef00f418798e18c07eca96e2fcc456a3b036c1028a9f772b918419b85eb1c |
| c2_rows\c2_Q3_85_w0.7_unc.json | 156 | 152 | 17 | 0 | 18.8 | 18:01:57 | 1184867e4b42e5ee94fab34d71937a5dca971e1dd89295da257f5cca71e37076 |
| c2_rows\c2_Q3_85_w0.5_cor.json | 156 | 152 | 17 | 0 | 18.8 | 18:02:17 | f558105d7130b2bb9c60ef89ccd199a7725f4f56a0060b9ab2c4d396ad5c4c4a |
| c2_rows\c2_Q3_85_w0.5_unc.json | 156 | 152 | 17 | 0 | 18.8 | 18:02:37 | 58249c364cd69efd9e1e94bef354cfcc17b37c955e1b44633e3ec3e150c02ba9 |
| c2_rows\c2_tune_ACC-85.json | 32 | 16 | 17 | 0 | 4.1 | 18:02:47 | 9fa88ee9314a22aedc4b7076e72fbaaf954f7dd0f5db4804d17763fedc0d723d |
| c2_rows\c2_loop_ACC-85.json | 392 | 384 | 25 | 0 | 62.7 | 18:04:05 | 31ff31e153114fd32dbe0db322afe5e5bfaffd6fd1582beb334d3c7b0d7f21c7 |
| c2_rows\c2_loop96_ACC-85.json | 16 | 16 | 97 | 0 | 20.9 | 18:04:29 | b73f167e12d6845211bd12915cfe7aa0d647c6b55d58a84c71d4685f05763a22 |
| c2_rows\c2_twin_ACC-85.json | 5 | 0 | 25 | 0 | 5.2 | 18:04:35 | be6a5bf22ff49f8d4d5238e287f901804ce70c9bff26b5d95f8be255e34631ab |
| c2_rows\c2_twin96_ACC-85.json | 2 | 0 | 97 | 0 | 18.4 | 18:04:55 | 9dee2feeba158a2fbfd105ecb9a62b2a5d03d0a3afe79bbbc63a9c7c47699a5a |
| c2_rows\c2_tune_SER-85.json | 48 | 24 | 17 | 0 | 7.6 | 18:05:08 | 072ff6ded6e175f18d0ff779d3dc601c0179adbe2b739321ca8d04a724ec9127 |
| c2_rows\c2_loop_SER-85.json | 792 | 768 | 17 | 0 | 87.8 | 18:06:48 | dd1190c89e3de99152495b18efe891922f1ff2bfefc34387a79714cb7902732b |
| c2_rows\c2_twin_SER-85.json | 758 | 0 | 17 | 0 | 76.2 | 18:08:06 | fee3def1e7c5727160ba8834dc6eab859039751d562a0e04fc4d61b28ecb3762 |
| c2_rows\c2_Q3_40_w0.7_cor.json | 156 | 152 | 17 | 0 | 18.8 | 18:22:33 | bcff2d5e3f9e0a4205938a0a322137841bd4b2fc4859fc82a43707c10ca449cd |
| c2_rows\c2_Q3_40_w0.7_unc.json | 156 | 152 | 17 | 0 | 18.9 | 18:22:54 | b37e3ea90c60fefc7a7bc21858b73258a1d5aab14885ac56fe12fd3933ed02fd |
| c2_rows\c2_Q3_40_w0.5_cor.json | 156 | 152 | 17 | 0 | 18.8 | 18:23:14 | aa7eedb53a969583dc7ecfc43bbf29bb3ba4e19e85990306cfc51bd868fb3ddb |
| c2_rows\c2_Q3_40_w0.5_unc.json | 156 | 152 | 17 | 0 | 18.8 | 18:23:34 | a92118ed3d6c267565dd611360c9bb8687ea2353f583190a727ceef9784bdbfd |
| c2_rows\c2_Q2_85_w0.7p_cor.json | 260 | 244 | 17 | 0 | 29.7 | 18:24:10 | 57866a2683a1c9645023c5a1647dbac5679eedbcf91a30221b76bc306cd80f7a |
| c2_rows\c2_Q2_85_w0.7p_unc.json | 260 | 244 | 17 | 0 | 29.7 | 18:24:41 | ab23dad9aa4a87ed7974c5be67fc1b4af8a142e037825021f81e608b6e663f19 |
| c2_rows\c2_Q2_85_w0.7m_cor.json | 260 | 244 | 17 | 0 | 29.8 | 18:25:13 | 5ab7529c43935b89e6eb252e7edf09e7fb924f7d18cdcb321d316df9abee98ac |
| c2_rows\c2_Q2_85_w0.7m_unc.json | 260 | 244 | 17 | 0 | 29.8 | 18:25:44 | afee0f45f91b6372849f1962554272d8c3b4cfe3c1bc85b2a4a6bb56c422aa70 |
| c2_rows\c2_Q2_85_w0.5p_cor.json | 260 | 244 | 17 | 0 | 29.8 | 18:26:15 | eccd687b436c673951758598a2f428e46b72149568911b2ce689f357803153bb |
| c2_rows\c2_Q2_85_w0.5p_unc.json | 260 | 244 | 17 | 0 | 29.8 | 18:26:46 | 55c2dbe5fd074042fa6a1c7cf149338382e7454147b410ba1090a6638d6a75c7 |
| c2_rows\c2_Q2_40_w0.7p_cor.json | 260 | 244 | 17 | 0 | 29.8 | 18:27:17 | 155972caa2bcdb47357b789b8cd61620911334a2032bd127d18ea25f7a06c034 |
| c2_rows\c2_Q2_40_w0.7p_unc.json | 260 | 244 | 17 | 0 | 29.7 | 18:27:49 | b25b623606fbd392e23a088e75337226112e872e7ead6f2d8ee395f132a60baa |
| c2_rows\c2_Q2_40_w0.7m_cor.json | 260 | 244 | 17 | 0 | 29.8 | 18:28:20 | c8f6eba4d5c7363bac98126e314c1b715fa4898f1241d1a12580335032b084a2 |
| c2_rows\c2_Q2_40_w0.7m_unc.json | 260 | 244 | 17 | 0 | 29.8 | 18:28:51 | d36737ed84b231695c22a0e629a48b9269f3bd6a821787ef20df83408d6dcb7c |
| c2_rows\c2_Q2_40_w0.5p_cor.json | 260 | 244 | 17 | 0 | 30.1 | 18:29:24 | efdeb3c088d502df483a689d3b83c6fb56e013ba59bf26bb06700e9fcbee5f95 |
| c2_rows\c2_Q2_40_w0.5p_unc.json | 260 | 244 | 17 | 0 | 30.1 | 18:29:56 | 11357063a914c068f9356f4cf619ee06018c584071e42b7dfe3a8fc7eb4bf99d |
| c2_rows\c2_tune_ACC-40.json | 32 | 16 | 17 | 0 | 4.3 | 18:30:07 | b4252d5450ef4fcc287082943a996efcf8786631fbc4801ff6d10c0f71e54142 |
| c2_rows\c2_loop_ACC-40.json | 392 | 384 | 25 | 0 | 63.1 | 18:31:27 | 08e477aa1c637c5ec8e8f1272184931bc6504ba7b2917497239eba196aa622d5 |
| c2_rows\c2_loop96_ACC-40.json | 16 | 16 | 97 | 0 | 21.0 | 18:31:51 | 4f3f882f5e2c3f83d7519ad86f7b99fbfb136125ebd59f7c39d3dce74d00dda6 |
| c2_rows\c2_twin_ACC-40.json | 5 | 0 | 25 | 0 | 5.3 | 18:31:58 | 3811756809e23006991200ae4ff5f24b486df1fd8ca0ee36657ed74d9de1158c |
| c2_rows\c2_twin96_ACC-40.json | 2 | 0 | 97 | 0 | 18.6 | 18:32:18 | 1555b6b9acc1a9d58436a4d2c94c3921d008202bdef077f4b8c95a892b2f5a38 |
| c2_rows\c2_tune_SER-40.json | 48 | 24 | 17 | 0 | 7.8 | 18:46:57 | 0c3d483db84f819ab172899b54978d61206780afac59621cb618a98fb887bb23 |
| c2_rows\c2_loop_SER-40.json | 792 | 768 | 17 | 0 | 88.7 | 18:48:38 | 033059ceff51b048e7418d0274eb8807953f6b5d0ed68c10c91d9cac10076718 |
| c2_rows\c2_twin_SER-40.json | 749 | 0 | 17 | 0 | 76.9 | 18:49:57 | e52b2a9856098bdb93530caabab71fe83225e75f75a7c30867cb307669904057 |
| c2_rows\c2_Q1_85.json | 384 | 192 | 17 | 0 | 44.5 | 18:50:49 | e92eb2607f5072ce8b9f4d459cbb6ced714e39de07f97aa464ce69b334b694e2 |
| c2_rows\c2_Q1_40.json | 384 | 192 | 17 | 0 | 44.7 | 18:51:36 | 4a5ec7f9d3fe2192fd46f58f3dcb92bfcbc4f72428dadb187d289582dc22a2d3 |
| c2_rows\c2_Q3n_85_w0.7_cor.json | 54 | 42 | 17 | 0 | 7.7 | 18:51:52 | 20154eac830f2a0e0d81588f583971f7edf0c3145b6651b44258cd99e3ea63d3 |
| c2_rows\c2_Q3n_40_w0.7_cor.json | 54 | 42 | 17 | 0 | 7.9 | 18:52:01 | e9f14d79c3842c30195e98c2c3527bdc75049604b9fd817f8386dd75c4a9a09e |
| c2_rows\c2_Q3S_85_w0.7_cor.json | 156 | 152 | 17 | 0 | 20.1 | 18:52:29 | 61e018e142e7fb3e0b4320ea585ad208f3754512a87fe8aaf058a4fc6a52cb19 |
| c2_rows\c2_Q3S_40_w0.7_cor.json | 156 | 152 | 17 | 0 | 20.2 | 18:52:52 | f3367f91c8c5eb9a4f5eee77884fd25c975f944644def342f0f26aff2e380652 |

| file | time | SHA-256 |
|---|---|---|
| c2_result3_first.json | 2026-12-24 18:59:53 | aadc9704c3d5c2e9c71b9b74aad42ccce26eb8a78cf62d2d7f9487693c6c494e |
| c2_analogue.json | 2026-12-24 18:59:49 | 43c9aa47d479616f24d839ae116828a11a51c5ec40a798c24a84211356a757e6 |
| c2_loops.json | 2026-12-24 18:59:50 | d68c6725a20307a3e2497dd6871e353b1f09b401065bff22169a1ca882885f53 |
| c2_reader.json | 2026-12-24 18:59:53 | ccd89a4cb9287d3f67e86323b2165c5d04b6e8c9b8d406ae5f9d0b3dfd6377ea |
| c2_extra.json | 2026-12-24 18:56:08 | dd3562563443095275b396c35d1d65e9845e795aec6835949314779e64e07676 |
| c2_held_raw.json | 2026-12-24 12:51:40 | fcdd5b4fff6d8d144675421ec6ccd510f013432b6c3509174fcaa89636077043 |
| c2_held_raw_strip.json | 2026-12-24 12:51:51 | 2ae7ae8c9aaa80d8d5da405b577b1c2deb04c93663e54a42f03d19ebfc1e278c |
| c2_held_x.json | 2026-12-24 18:01:08 | 9064c6328fee0019d05fb3337c9cc11fc6a2a242defbbbfd7161adedd406f4b5 |
| c2_loop_test_ACC-85.json | 2026-12-24 18:03:01 | 9ce8567203c13f78736f0bc46dcd0311a99398e5146fc9571ccf8eb99f2fe013 |
| c2_loop_test_SER-85.json | 2026-12-24 18:05:19 | 95116e369ac62e3481c078a10e5c916accab1c0c547300ef958417cb684f6e4a |
| c2_loop_test_ACC-40.json | 2026-12-24 18:30:21 | da47836c3974c82d6bcc93901b79cd5a5ca4b6bac572ade86b61d1a349e6f030 |
| c2_loop_test_SER-40.json | 2026-12-24 18:47:07 | 64ba5f0ea597786737dd81f8c2107d03de48f3c02b337a507965d8570a376b1d |
| c2_check_tables.json | 2026-12-24 17:54:00 | 7354eeb8b5939f7e23f00ae0494a81ce9be1d0ec6c4be26a9568e4c3de789bad |
| c2_loop_cpu.json | 2026-12-24 18:18:03 | a08dc1d78e83f0c63c50b2ce6e960a75403ac38782d9f403f4984b8c3eb8c585 |
| c2_ROWS3.md | 2026-12-24 18:59:54 | 9ba7ea725168f4a1e6721ce23ce872d92950dd208a53d7016abf90bd10e643cd |
| c2_row_check_40.json | 2026-12-24 18:30:39 | 7df145d5c37883a9fe6252e8ae75f536cd9998cca820e26d035752c5c349f77b |
| c2_row_check_85.json | 2026-12-24 18:13:23 | cf6d964d6dbf09aa31f4a51c55dee4bd883a1a037a7e075a00ebffde44a49764 |
| c2_row_check_last.json | 2026-12-24 18:57:40 | 17829d4a13e2fcbb66ac68536d491a03ef107bfd9f02314d7c40166bceb8e858 |

9,637 arm rows in the row files, 7,332 with noise, none lost; besides them 630 held rows of three slots for the tables and the zeros. The card was held four times: `first_c2_tables` (first subagent, from 12:51:28, cut off by the restart), `first_c2_run1` 432 s,
`first_c2_run2` 610 s, `first_c2_run3` 370 s (logs `c2_tables.log`, `c2_run1.log` to `c2_run3.log`).

## 10. Points of the plan that I would change

1. **The zero of the uncorrected unit.** The plan does not say it in so many words, and the count hangs on it (section 5.3: 156 or 104 wrong symbols of 1,000 in the same
   rows). All programs should use the same one.
2. **Q3 at w = 0.7 counts two points.** Its misses come almost only from (0.5, 0) and (-0.5, 0), 0.043 from the threshold. The count says how often the noise crosses this one
   distance, not how good the unit is elsewhere. I would print the noise of the read in y (0.021 and 0.030) and the closest distance beside every count.
3. **Q1's inputs.** With steps of 0.1 the fit of A4 is possible for one threshold of twenty only. Seven inputs 0.01 to 0.02 apart around one threshold would give place and width
   directly.
4. **Tables with noise.** The noise lowers the mean output by 0.002 to 0.003 M at scale 1. A table averaged over many reads with noise would take this in. It would change little here.

I changed nothing of the plan because of these points.

## 11. Not done

- Nothing of the task's list is missing.
- Everything ran on 214 cells. On this grid the wave between the bits of A85 is 1.0 to 1.3 % larger than on finer cells (round 2, quoted in part 1's `REPORT.md`, sections 3 and 7). Tables and rows share
  the grid. How a table moves on finer cells was not run.
- The numbers were not compared with the design subagent's predictions and not with the earlier study's; I may not open them.
- With real decisions only two groups of the loop ran on the processor.

## 12. Rule breaks

- **Rule 9, times in `notes.md` that I had not read.** I wrote "17:49:0x" (start of `c2_check_tables.py`), "18:22:0x" (start of the second card job) and "18:17:50" (end of `c2_loop_cpu.py`)
  without having read the clock. The logs and files say 17:49:32 or a little later, 18:22:08 and 18:18:03. All three are corrected at the end of the notes. Times in this report come from logs and files.
- **Plan, section 2, the seeds.** The plan wants generator and seed formula in the notes before the first row. For this part they stood only in the head of `c2_common.py` (12:46:43, before the
  first row with noise at 18:01). I wrote them into `notes.md` after the runs. The formula was not changed in between.
- **Rule 7, near to it.** While my card jobs waited or ran I waited for them in the foreground with single waits of up to 585 s on my own process id. No script looped.
- **Beside the rules.** The common lock shows the tag of the job that holds the card, so I saw names of the other code's jobs (`second_c2_3` and the like), no number.
- `REPORT_C2.md` of the first subagent (first form, no result in it) was replaced by this one; a copy is `c2_report_form_of_1251.md`. Its other files are as it left them, but `c2_frozen.md` and
  `notes.md` go on in the same files.
- No folder that is closed to me was opened.

**End checks of rule 3** (`verify4.py` of part 1, run at 18:58:14 and again at 18:59:58). Part VI's package: 601 files, Part V's package: 665 files; none changed, none missing, none new
against the two lists. Round 1's folder: 1,900 files, the newest of 24 December 2026, 03:39:11 JST, so none later than 03:50. Round 2's folder of this code:
308 files, the newest of 09:50:11. No `__pycache__` in any of them or in my folder.
