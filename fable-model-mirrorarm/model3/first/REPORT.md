# Round 3, stage C, part 1: Part VI's first code (lane A)

Written by the subagent of stage C, part 1 (Claude Opus 5.6) on 24 December 2026; this form 12:40 JST. Work began at
11:38:42 in an empty folder. Every table below is made by `tables4.py` from `result3_first.json` and from the test files
named beside it; `result3_first.json` is made by `rows4.py result` from the stored outputs y of the arm rows alone.
Lengths in nm, speeds in units of 2.33e6 m/s, densities in units of the unbiased sheet, times in units of 0.24735 ps.
"Scale" is the noise scale: 1 is thermal noise, 2 is twice its amplitude.

## 1. All sets

| set | arms | friction (ps) | clock | read end | smallest margin | smallest F: tuning; test rows, scale 1; scale 2 | largest speed, lowest density without noise | scale 1: wrong outputs / wrong levels of the slots read (rows lost) | scale 2: the same | works |
|---|---|---|---|---|---|---|---|---|---|---|
| C0, A85-G-85 at 0.185 | 2 x A85 | 0.85 | 0.185 | 42.864 | 0.3078 | 33.39; 35.69; 18.38 | 0.3499, 0.4663 | 0 / 0 of 1,024 (0) | 0 / 0 of 1,024 (0) | yes |
| C0, A40-G-40 at 0.255 | 2 x A85 | 0.40 | 0.255 | 42.864 | 0.2105 | 24.22; 25.66; 12.49 | 0.3518, 0.4861 | 0 / 0 of 1,024 (0) | 0 / 0 of 1,024 (0) | yes |
| G3-85 | 3 x A85 | 0.85 | 0.185 | 42.864 | 0.3073 | 28.50; 30.02; 15.19 | 0.3500, 0.4663 | 0 / 0 of 2,048 (0) | 0 / 0 of 2,048 (0) | yes |
| G3-40 | 3 x A85 | 0.40 | 0.255 | 42.864 | 0.2101 | 19.92; 19.95; 9.61 | 0.3518, 0.4861 | 0 / 0 of 2,048 (0) | 0 / 0 of 2,048 (0) | yes |
| G7-85 | 7 x A85 | 0.85 | 0.185 | 42.864 | 0.3054 | 16.52; 19.29; 9.66 | 0.3500, 0.4663 | 0 / 0 of 1,024 (0) | 0 / 0 of 1,024 (0) | yes |
| G7-40 | 7 x A85 | 0.40 | 0.255 | 42.864 | 0.2087 | 12.65; 12.93; 6.27 | 0.3518, 0.4861 | 0 / 0 of 1,024 (0) | 0 / 0 of 1,024 (0) | yes |
| HS-85 | 2 x A85S | 0.85 | 0.260 | 42.864 | 0.2887 | 35.66; 33.59; 16.95 | 0.3430, 0.4627 | 0 / 0 of 1,024 (0) | 0 / 0 of 1,024 (0) | yes |
| HS-40 | 2 x A85S | 0.40 | 0.375 | 42.864 | 0.2003 | 24.87; 24.38; 11.91 | 0.3603, 0.4554 | 0 / 0 of 1,024 (0) | 0 / 0 of 1,024 (0) | yes |

Smallest F: from the tuning rows (128 slots), then from the test rows with random bits (1,024 slots per scale).

**What came out.**

- The tests TC1, TC2, TC4 and TC5 passed; TC3 is a list of outputs and has no pass or fail (section 3).
- All eight sets work (C0 counts as two). No level and no output is wrong: not without noise, not in the tuning rows with
  noise, not in the 10,240 test slots at scale 1 and not in the 10,240 at scale 2 (8,192 of each from new rows). No row was
  lost.
- One read takes seven arms at both friction times. The margins hardly change with the number of arms (two, three, seven:
  0.308, 0.307, 0.305 at 0.85 ps and 0.210, 0.210, 0.209 at 0.40 ps). The noise of the arms adds up as independent noise, so F
  falls about as the square root of their number: 35.7, 30.0, 19.3 at 0.85 ps and 25.7, 19.9, 12.9 at 0.40 ps (test rows, scale
  1). The closest right decision with seven arms still kept 0.80 (0.85 ps) and 0.73 (0.40 ps) of its margin at scale 1, and 0.66
  and 0.48 at scale 2.
- The program bit works in both modes: AND while p = 0, OR while p = 1. That includes the first slot after each change of p
  (640 such slots per friction time and scale).
- The half adder with the strip read works at the nominal clocks with F 33.6 (0.85 ps) and 24.4 (0.40 ps) in the test rows at
  scale 1. A85 with the wall read has 35.7 and 25.7 (C0).
- Every level that occurred without noise in the tuning rows lies inside its bounds, in every set (the test of A2).
- HS-40 at its nominal clock 0.375: the largest speed without noise is 0.3603 on this grid. That is 0.0003 above the limit
  0.36 of plan 2. The plan uses the limits for no choice here. I name it because A3 took this clock as one inside them (0.356
  and 0.358 by interpolation, on the two grids of the design program).
- What a count of zero says: no error in 1,024 slots bounds the error rate at about 0.3 % (95 % confidence), in 2,048 slots
  at 0.15 %. How far a set is from an error is said by F and by the lowest right decision, not by the count.

## 2. What was built, and how

Nothing of round 2 was changed. `make4.py` makes four modules from round 2's files by 41 named replacements; each old
text had to be found exactly once. `batch4.py` is a copy of round 2's `batch3.py`. The other files are new.

| file | what it is |
|---|---|
| `cell4.py` (from `cell3.py`) | arm, rows, tables in time, phasors. New: a level lambda per slot (row key `lam`), the clock that ends before the end of the arm, the weights of the strip, two more columns of a record (strip right and left), the reads `S`, `Sr`, `Sl`, `SE` |
| `sim4.py` (from `sim3.py`) | the MacCormack step on the processor, with the strip read and a stop after every chunk of steps |
| `card4.py` (from `card3.py`) | the same step on the graphics processor, with the same additions |
| `lin4.py` (from `lin3.py`) | linear program: thermal noise of the read at rest and answer to a weak clock, for both reads |
| `arms4.py` | the arms A85 and A85S from the plan's values; `row(clock, lam, fr, width, noise, seed)` makes one arm row |
| `ladder4.py` | the ladder read, written from the plan's text; it knows only outputs, bits and widths |
| `rows4.py` | the sets: seeds, bits, runs, frozen cuts, counts, `result3_first.json` |
| `loop4.py` | the loop from the read of a slot to the level of the next one, for the second subagent (no set of this part uses it) |
| `c0.py`, `tests4.py`, `grid4.py`, `changing4.py`, `place4.py` | set C0; TC2 to TC5; the strip arm on finer cells; levels that change in every slot; places of the largest speed and lowest density |
| `check_reader.py`, `row_check4.py`, `twins4.py`, `arms_noise4.py`, `dry4.py`, `lost_row4.py`, `plan_check.py`, `schema_check4.py`, `verify4.py` | checks (sections 4.6 and 9); the last but one compares the keys of `result3_first.json` with the schema |
| `tables4.py`, `batch4.py`, `example4.py`, `final_text4.py`, `final_text4b.py` | tables; several scripts in one hold of the card; the example of the hand-over; last corrections of the texts |

- (a) **Ladder read** (1.1, A1, A2). Thresholds and margins come from the single arms, theta in steps of 0.5 degrees (of
  equal ones the first). `rule_11` gives the margins of 1.1 beside them where every level occurred. The read end is 42.864;
  38.864 and 46.864 have their own axis and thresholds and are only reported.
- (b) **Width** (1.2). A row of width W has the sheet width 0.686 um x W/W0 in the noise's strength, which puts the factor
  sqrt(W0/W) on the random force, the random stress and the random current of the contact. Its contact has
  g_c = 0.5279 W0/W.
- (c) **Levels** (1.3). Slot k has the levels (1 - lambda) x bit 0 + lambda x bit 1 on every S gate. The edge between two
  slots is the plan's, from any level to any level. Lambda = 0 and 1 give round 2's levels to the last digit.
- (d) **Strip** (1.4). The clock's profile on each half has a second 10-nm edge 70 nm before the end. The read of an end is
  the mean of h - h_s over the last 60 nm, with h straight between the nodes (18 weights, sum 1; mean distance from the
  end 30.000 nm). The wall read of the same run is stored beside it.
- (e) **Row files** (`ROWS3.md`): y of every slot at the three read ends, 12 digits.

Readings that I took where the plan leaves a choice (in `notes.md` before the first run):

1. h_ref of the strip read is the rest density h_s of the levels. The tail of the clock's edge under the strip is not
   taken off (1.2 % of the clock at the strip's inner edge, 0.06 % in the mean over the strip).
2. Slot 0 has random bits like every other slot and is not counted.
3. Program rows: slot 0 has the other value of p than slot 1, so slot 1 is a first slot after a change. Mode 1 holds a and
   b in the slots (1, 2), (3, 4) ... (15, 16); mode 2 holds p in the slots 1-4, 5-8, 9-12, 13-16. Half of the groups start
   with p = 1 (Part V's order), half with p = 0.
4. F and spread need v of the same slot without noise. The bits of the test rows are random, so every test group ran once
   more without noise ("twin"). The twins are used for no choice.
5. Seeds: one per arm row, all 4,096 different and none of round 2's. The formula stands in `notes.md` and `ROWS3.md`.

## 3. Tests

**TC1 = C0, the ladder read on round 2's rows: passed** (`c0.py`, `c0_first.json`, 11:45:18, no new run). The four row files
have the hashes of round 2's report.

| rows | part | ladder: margins of thresholds 1, 2 | ladder: F of thresholds 1, 2 | ladder: wrong SUM / CARRY / OR | Part VI's read at 42.864: margins SUM / CARRY / OR | its F | its wrong | as stored in round 2 (its read end) |
|---|---|---|---|---|---|---|---|---|
| A85-G-85 at 0.185 | tuning (8 pairs) | 0.30830, 0.30784 | 33.44, 33.39 | 0 / 0 / 0 | 0.30786 / 0.30785 / 0.30831 | 35.86 / 33.39 / 33.44 | 0 / 0 / 0 | 0.30720 / 0.30718 / 0.30796; 35.25 / 34.89 / 34.98 (38.864) |
| A85-G-85 at 0.185 | test, scale 1 (64 pairs) |  | 35.74, 35.69 | 0 / 0 / 0 |  | 34.99 / 35.69 / 35.74 | 0 / 0 / 0 | 36.27 / 34.79 / 34.88, wrong 0 / 0 / 0 (38.864) |
| A85-G-85 at 0.185 | test, scale 2 (64 pairs) |  | 18.41, 18.38 | 0 / 0 / 0 |  | 17.49 / 18.38 / 18.41 | 0 / 0 / 0 | 17.90 / 17.54 / 17.59, wrong 0 / 0 / 0 (38.864) |
| A40-G-40 at 0.255 | tuning (8 pairs) | 0.21073, 0.21045 | 24.25, 24.22 | 0 / 0 / 0 | 0.21049 / 0.21047 / 0.21074 | 26.49 / 24.22 / 24.25 | 0 / 0 / 0 | 0.21049 / 0.21047 / 0.21074; 26.49 / 24.22 / 24.25 (42.864) |
| A40-G-40 at 0.255 | test, scale 1 (64 pairs) |  | 25.69, 25.66 | 0 / 0 / 0 |  | 24.84 / 25.66 / 25.69 | 0 / 0 / 0 | 24.84 / 25.66 / 25.69, wrong 0 / 0 / 0 (42.864) |
| A40-G-40 at 0.255 | test, scale 2 (64 pairs) |  | 12.50, 12.49 | 0 / 0 / 0 |  | 12.24 / 12.49 / 12.50 | 0 / 0 / 0 | 12.24 / 12.49 / 12.50, wrong 0 / 0 / 0 (42.864) |

At the same read end the ladder's two margins are Part VI's margins of OR and CARRY within 0.01 %, and Part VI's margin of
SUM lies at most 0.15 % from them. The F of the two thresholds are Part VI's F of OR and CARRY to two digits after the
point. Part VI's SUM reads the difference of the two arms, so it sees other noise; its F is 2 to 9 % from the ladder's
smaller one. For A85-G-85 round 2 read at 38.864; its stored numbers differ from those at 42.864 by up to 5 % in F and by
0.1 to 0.2 % in the margins. No output is wrong with either read.

**TC2, every new thing off: passed.** Eight stored rows of round 2 (both friction times, noise scales 0, 1 and 2) ran
again, once with their bits and once with the bits given as levels 0 and 1. Largest difference of any stored phasor:
7.0e-13 on the card (all 17 slots, five read ends, `tc2_card.json`) and 6.7e-13 on the processor (the first 3 slots,
`tc2_cpu.json`). The stored numbers have 12 digits, so this is their rounding.

**TC3, levels between the bits** (`tc3.json`; held level, no noise, third slot, read end 42.864, 214 cells; reported):

| friction (ps) | clock | lambda | size | phase (deg) | u, along P1 - P0 | across, in units of M | largest speed | lowest density |
|---|---|---|---|---|---|---|---|---|
| 0.85 | 0.185 | 0.00 | 0.6177 | -147.03 | -1.0000 | +0.0000 | 0.3471 | 0.4663 |
| 0.85 | 0.185 | 0.25 | 0.7186 | -135.68 | -0.6876 | -0.4372 | 0.3289 | 0.6239 |
| 0.85 | 0.185 | 0.50 | 0.7672 | -121.76 | -0.1193 | -0.6399 | 0.3324 | 0.5571 |
| 0.85 | 0.185 | 0.75 | 0.7537 | -106.13 | +0.5324 | -0.4792 | 0.3534 | 0.5155 |
| 0.85 | 0.185 | 1.00 | 0.6826 | -90.58 | +1.0000 | -0.0000 | 0.3359 | 0.5047 |
| 0.40 | 0.255 | 0.00 | 0.6301 | -146.66 | -1.0000 | +0.0000 | 0.3518 | 0.4861 |
| 0.40 | 0.255 | 0.25 | 0.6949 | -136.94 | -0.5313 | -0.3950 | 0.3212 | 0.6598 |
| 0.40 | 0.255 | 0.50 | 0.7181 | -127.08 | +0.0424 | -0.5088 | 0.2995 | 0.6069 |
| 0.40 | 0.255 | 0.75 | 0.7042 | -117.42 | +0.5914 | -0.3524 | 0.2776 | 0.5747 |
| 0.40 | 0.255 | 1.00 | 0.6610 | -108.55 | +1.0000 | +0.0000 | 0.2637 | 0.5627 |

u is the plan's u(lambda) of 2.4; "across" is the part at right angles to P1 - P0. The output does not run along a
straight line from bit 0 to bit 1: at half the step it is 0.64 M (0.85 ps) and 0.51 M (0.40 ps) off the line, and its size is
larger than at either bit. u rises with lambda in all five points at both friction times.

**TC4, arms of another width: passed** (`tc4.json`, `lin_first.json`). Noise of the read at rest: no clock, held bit, 64 rows
of 70 reads for every case. The five cases of a block have the same 64 seeds, so chance nearly cancels in their quotients.

| friction (ps) | held bit | W / W0 | g_c | rms per quadrature | over the linear program (chance) | over the standard arm (chance) | sqrt(W0 / W) | quotient of the last two | the same from the linear program (what g_c changes) |
|---|---|---|---|---|---|---|---|---|---|
| 0.85 | 0 | 1.0000 | 0.5279 | 0.006540 | 1.0067 (0.0084) | 1.0000 (0.0000) | 1.0000 | 1.0000 | 1.0000 |
| 0.85 | 0 | 0.7912 | 0.6672 | 0.007333 | 1.0052 (0.0084) | 1.1214 (0.0003) | 1.1242 | 0.9975 | 0.9989 |
| 0.85 | 0 | 1.2088 | 0.4367 | 0.005958 | 1.0075 (0.0084) | 0.9110 (0.0002) | 0.9095 | 1.0016 | 1.0007 |
| 0.85 | 0 | 0.7912 | 0.5279 (the standard arm's) | 0.007348 | 1.0061 (0.0084) | 1.1236 (0.0000) | 1.1242 | 0.9994 | 1.0000 |
| 0.85 | 0 | 1.2088 | 0.5279 (the standard arm's) | 0.005950 | 1.0071 (0.0084) | 0.9099 (0.0000) | 0.9095 | 1.0004 | 1.0000 |
| 0.85 | 1 | 1.0000 | 0.5279 | 0.006045 | 1.0170 (0.0072) | 1.0000 (0.0000) | 1.0000 | 1.0000 | 1.0000 |
| 0.85 | 1 | 0.7912 | 0.6672 | 0.006787 | 1.0161 (0.0072) | 1.1227 (0.0002) | 1.1242 | 0.9986 | 0.9994 |
| 0.85 | 1 | 1.2088 | 0.4367 | 0.005503 | 1.0175 (0.0072) | 0.9103 (0.0001) | 0.9095 | 1.0009 | 1.0003 |
| 0.85 | 1 | 0.7912 | 0.5279 (the standard arm's) | 0.006795 | 1.0168 (0.0072) | 1.1240 (0.0000) | 1.1242 | 0.9998 | 1.0000 |
| 0.85 | 1 | 1.2088 | 0.5279 (the standard arm's) | 0.005499 | 1.0171 (0.0072) | 0.9097 (0.0000) | 0.9095 | 1.0001 | 1.0000 |
| 0.40 | 0 | 1.0000 | 0.5279 | 0.006325 | 0.9949 (0.0081) | 1.0000 (0.0000) | 1.0000 | 1.0000 | 1.0000 |
| 0.40 | 0 | 0.7912 | 0.6672 | 0.007094 | 0.9940 (0.0081) | 1.1216 (0.0002) | 1.1242 | 0.9977 | 0.9986 |
| 0.40 | 0 | 1.2088 | 0.4367 | 0.005761 | 0.9955 (0.0081) | 0.9109 (0.0001) | 0.9095 | 1.0015 | 1.0009 |
| 0.40 | 0 | 0.7912 | 0.5279 (the standard arm's) | 0.007108 | 0.9945 (0.0081) | 1.1238 (0.0000) | 1.1242 | 0.9996 | 1.0000 |
| 0.40 | 0 | 1.2088 | 0.5279 (the standard arm's) | 0.005754 | 0.9952 (0.0081) | 0.9098 (0.0000) | 0.9095 | 1.0003 | 1.0000 |
| 0.40 | 1 | 1.0000 | 0.5279 | 0.006171 | 1.0247 (0.0082) | 1.0000 (0.0000) | 1.0000 | 1.0000 | 1.0000 |
| 0.40 | 1 | 0.7912 | 0.6672 | 0.006926 | 1.0241 (0.0081) | 1.1224 (0.0001) | 1.1242 | 0.9984 | 0.9990 |
| 0.40 | 1 | 1.2088 | 0.4367 | 0.005619 | 1.0251 (0.0082) | 0.9105 (0.0001) | 0.9095 | 1.0011 | 1.0007 |
| 0.40 | 1 | 0.7912 | 0.5279 (the standard arm's) | 0.006936 | 1.0245 (0.0082) | 1.1241 (0.0000) | 1.1242 | 0.9999 | 1.0000 |
| 0.40 | 1 | 1.2088 | 0.5279 (the standard arm's) | 0.005613 | 1.0248 (0.0082) | 0.9096 (0.0000) | 0.9095 | 1.0001 | 1.0000 |

How the two effects are separated: every width ran twice, with its own g_c and with the g_c of the standard arm. With the
standard g_c the quotient is sqrt(W0/W) within 0.06 %. With its own g_c it is off by -0.25 to +0.16 %, and the linear program
gives -0.14 to +0.09 % for what g_c changes. So the width gives sqrt(W0/W), and the other g_c changes the noise by less
than 0.3 %. Against the linear program itself the noise is right within 0.8 % for bit 0 and 1.6 to 2.5 % too large for bit 1,
where chance is 0.7 to 0.8 %. The weak clock of TC5 shows an error of the same sign on 214 cells in bit 1 (3.8 and 2.3 %), so
I take it for the grid; I did not run the noise on finer cells.

Outputs of the held bits without noise:

| friction (ps) | clock | W / W0 | g_c | bit 0: size, phase | bit 1: size, phase | P1 - P0: size, phase | largest speed, lowest density |
|---|---|---|---|---|---|---|---|
| 0.85 | 0.185 | 1.0000 | 0.5279 | 0.6177, -147.03 | 0.6826, -90.58 | 0.6176, -34.11 | 0.3471, 0.4663 |
| 0.85 | 0.185 | 0.7912 | 0.6672 | 0.6109, -146.54 | 0.6756, -90.79 | 0.6042, -34.10 | 0.3408, 0.4712 |
| 0.85 | 0.185 | 1.2088 | 0.4367 | 0.6225, -147.37 | 0.6871, -90.44 | 0.6268, -34.11 | 0.3512, 0.4629 |
| 0.40 | 0.255 | 1.0000 | 0.5279 | 0.6301, -146.66 | 0.6610, -108.55 | 0.4225, -41.58 | 0.3518, 0.4861 |
| 0.40 | 0.255 | 0.7912 | 0.6672 | 0.6258, -146.43 | 0.6566, -108.73 | 0.4153, -41.60 | 0.3449, 0.4906 |
| 0.40 | 0.255 | 1.2088 | 0.4367 | 0.6330, -146.82 | 0.6640, -108.43 | 0.4274, -41.55 | 0.3562, 0.4829 |

**TC5, the strip read: passed** (`tc5.json`).

Card against processor, five rows of three slots with strip, levels between the bits, both widths, both friction times and
noise scales 0, 1 and 2, largest differences: S 7.4e-16, Sr 9.2e-16, Sl 7.6e-16, SE 3.0e-16, Z 7.4e-16, Zr 7.8e-16, Zl 8.5e-16, Y 6.5e-16, state 3.1e-15, umax 6.1e-16, hmin 6.1e-16, qin 6.3e-15.

Weak clock (0.002, held bit, no noise), size and phase of the answer per unit clock, on three grids, against the linear
program (a program of its own, carried on to fine cells):

| arm | read | friction (ps) | bit | 214 cells | 428 cells | 642 cells | carried on to fine cells | linear program | difference of the last two |
|---|---|---|---|---|---|---|---|---|---|
| A85S | strip | 0.85 | 0 | 2.8625, -142.84 | 2.8453, -142.62 | 2.8415, -142.58 | 2.8385, -142.54 | 2.8387, -142.54 | 0.00009 |
| A85S | wall | 0.85 | 0 | 2.8903, -142.97 | 2.8728, -142.76 | 2.8689, -142.71 | 2.8658, -142.67 | 2.8661, -142.67 | 0.00009 |
| A85S | strip | 0.85 | 1 | 2.8821, -80.43 | 2.8094, -80.83 | 2.7938, -80.92 | 2.7813, -80.99 | 2.7809, -80.99 | 0.00016 |
| A85S | wall | 0.85 | 1 | 2.9142, -80.59 | 2.8405, -80.99 | 2.8247, -81.08 | 2.8121, -81.15 | 2.8117, -81.15 | 0.00016 |
| A85 | wall | 0.85 | 0 | 4.1202, -142.19 | 4.0972, -142.05 | 4.0921, -142.02 | 4.0880, -142.00 | 4.0886, -142.00 | 0.00014 |
| A85 | wall | 0.85 | 1 | 4.0881, -81.10 | 3.9854, -81.60 | 3.9634, -81.71 | 3.9459, -81.80 | 3.9453, -81.81 | 0.00015 |
| A85S | strip | 0.40 | 0 | 2.0152, -142.50 | 2.0038, -142.47 | 2.0013, -142.47 | 1.9993, -142.47 | 1.9993, -142.46 | 0.00003 |
| A85S | wall | 0.40 | 0 | 2.0347, -142.75 | 2.0231, -142.72 | 2.0206, -142.72 | 2.0185, -142.72 | 2.0185, -142.71 | 0.00003 |
| A85S | strip | 0.40 | 1 | 1.9700, -103.42 | 1.9394, -103.69 | 1.9328, -103.75 | 1.9275, -103.80 | 1.9273, -103.80 | 0.00012 |
| A85S | wall | 0.40 | 1 | 1.9918, -103.72 | 1.9608, -103.99 | 1.9541, -104.05 | 1.9488, -104.09 | 1.9486, -104.10 | 0.00012 |
| A85 | wall | 0.40 | 0 | 2.9335, -140.97 | 2.9201, -141.01 | 2.9171, -141.02 | 2.9148, -141.03 | 2.9149, -141.03 | 0.00004 |
| A85 | wall | 0.40 | 1 | 2.8371, -103.16 | 2.7946, -103.51 | 2.7855, -103.59 | 2.7781, -103.66 | 2.7778, -103.66 | 0.00011 |

The error falls nearly with the square of the cell. Carried on to fine cells the two programs agree within 0.02 %. On the
grid of the sets the answer in bit 1 is 3.8 % (0.85 ps) and 2.3 % (0.40 ps) off, in bit 0 0.6 to 1.0 %. The strip read and the
wall read have the same error, so it belongs to the grid and not to the read.

Strip read against the wall read of the same run (held bits, no noise, 214 cells):

| friction (ps) | clock | strip read: sizes, bit 0 and 1 | wall read | strip over wall | phase, strip less wall (deg) | wave between the bits: strip, wall, quotient | largest speed | lowest density |
|---|---|---|---|---|---|---|---|---|
| 0.85 | 0.002 (per unit clock) | 2.8625, 2.8821 | 2.8903, 2.9142 | 0.9904, 0.9890 | 0.13, 0.16 | 2.9764, 3.0061, 0.9901 | 0.0031 | 0.7969 |
| 0.85 | 0.236 | 0.5380, 0.5763 | 0.5430, 0.5813 | 0.9908, 0.9914 | 0.11, -0.01 | 0.5498, 0.5558, 0.9893 | 0.3141 | 0.5198 |
| 0.85 | 0.260 | 0.5725, 0.6178 | 0.5778, 0.6228 | 0.9909, 0.9920 | 0.11, -0.07 | 0.5791, 0.5856, 0.9888 | 0.3374 | 0.4807 |
| 0.85 | 0.267 | 0.5819, 0.6293 | 0.5872, 0.6343 | 0.9909, 0.9922 | 0.11, -0.09 | 0.5864, 0.5932, 0.9886 | 0.3443 | 0.4620 |
| 0.40 | 0.002 (per unit clock) | 2.0152, 1.9700 | 2.0347, 1.9918 | 0.9904, 0.9890 | 0.25, 0.30 | 1.3335, 1.3455, 0.9910 | 0.0021 | 0.7979 |
| 0.40 | 0.338 | 0.5444, 0.5664 | 0.5493, 0.5714 | 0.9910, 0.9913 | 0.25, 0.26 | 0.3757, 0.3790, 0.9915 | 0.3309 | 0.5047 |
| 0.40 | 0.375 | 0.5836, 0.6108 | 0.5889, 0.6158 | 0.9911, 0.9919 | 0.25, 0.25 | 0.4021, 0.4055, 0.9916 | 0.3598 | 0.4727 |
| 0.40 | 0.380 | 0.5886, 0.6166 | 0.5939, 0.6215 | 0.9911, 0.9920 | 0.25, 0.25 | 0.4054, 0.4088, 0.9916 | 0.3633 | 0.4688 |

The strip read is 0.8 to 1.1 % smaller than the wall read, and its wave between the bits 0.8 to 1.1 % smaller. What the
strip arm loses against A85 is lost by its shorter clock gate: at a weak clock its wall read is 0.69 to 0.71 of that of A85
over both bits and both friction times (table before), so it needs the larger clocks of A3.

Addition, the strip arm at its working clocks on finer cells (`grid4.py`, `grid4.json`; held bits, no noise; no set uses it):

| friction (ps) | clock | wave between the bits on 214, 428, 642 cells | carried on to fine cells | 214 cells over it | largest speed, held bits | lowest density, held bits |
|---|---|---|---|---|---|---|
| 0.85 | 0.236 | 0.5498, 0.5417, 0.5402 | 0.5389 | +2.0 % | 0.3141, 0.3121, 0.3119 | 0.5198, 0.5195, 0.5193 |
| 0.85 | 0.260 | 0.5791, 0.5713, 0.5698 | 0.5686 | +1.8 % | 0.3374, 0.3354, 0.3352 | 0.4807, 0.4892, 0.4903 |
| 0.85 | 0.267 | 0.5864, 0.5788, 0.5773 | 0.5761 | +1.8 % | 0.3443, 0.3419, 0.3416 | 0.4620, 0.4702, 0.4708 |
| 0.40 | 0.338 | 0.3757, 0.3706, 0.3696 | 0.3688 | +1.9 % | 0.3309, 0.3283, 0.3278 | 0.5047, 0.5077, 0.5082 |
| 0.40 | 0.375 | 0.4021, 0.3969, 0.3959 | 0.3951 | +1.8 % | 0.3598, 0.3556, 0.3553 | 0.4727, 0.4766, 0.4771 |
| 0.40 | 0.380 | 0.4054, 0.4002, 0.3992 | 0.3984 | +1.8 % | 0.3633, 0.3591, 0.3587 | 0.4688, 0.4724, 0.4729 |

On the grid of the sets the wave between the bits is 1.8 to 2.0 % larger than on fine cells. Round 2 found 1.0 to 1.3 % for A85
on 428 and 642 cells. The largest speed is 0.002 to 0.005 smaller on 642 cells; at the clock 0.375 it is 0.3553 for held bits.

## 4. The sets

### 4.1 Axis, thresholds, margins

| set | clock | theta (deg) | thresholds | margins, rule of A2 | margins, rule of 1.1 (its theta) | bit 0: smallest, largest v of one arm | bit 1: smallest, largest | spread | F of the thresholds (tuning rows) |
|---|---|---|---|---|---|---|---|---|---|
| C0, A85-G-85 at 0.185 | 0.185 | 326.0 | -0.1750, 0.4421 | 0.3083, 0.3078 | 0.3083, 0.3079 (326.0) | -0.2417, -0.2417 | 0.3750, 0.3760 | 0.00922 | 33.44, 33.39 |
| C0, A40-G-40 at 0.255 | 0.255 | 318.5 | -0.1184, 0.3037 | 0.2107, 0.2105 | 0.2107, 0.2105 (318.5) | -0.1647, -0.1646 | 0.2571, 0.2578 | 0.00869 | 24.25, 24.22 |
| G3-85 | 0.185 | 325.5 | -0.4018, 0.2153, 0.8325 | 0.3083, 0.3078, 0.3073 | 0.3083, 0.3078, 0.3074 (325.5) | -0.2368, -0.2367 | 0.3799, 0.3809 | 0.01078 | 28.59, 28.54, 28.50 |
| G3-40 | 0.255 | 318.5 | -0.2831, 0.1390, 0.5611 | 0.2106, 0.2104, 0.2101 | 0.2107, 0.2104, 0.2101 (318.5) | -0.1647, -0.1646 | 0.2571, 0.2578 | 0.01054 | 19.98, 19.95, 19.92 |
| G7-85 | 0.185 | 325.5 | -1.3487, -0.7316, -0.1144, 0.5028, 1.1199, 1.7371, 2.3543 | 0.3081, 0.3077, 0.3072, 0.3068, 0.3063, 0.3059, 0.3054 | not all levels occurred | -0.2368, -0.2367 | 0.3799, 0.3809 | 0.01849 | 16.67, 16.64, 16.62, 16.59, 16.57, 16.54, 16.52 |
| G7-40 | 0.255 | 318.5 | -0.9417, -0.5196, -0.0976, 0.3245, 0.7466, 1.1686, 1.5907 | 0.2103, 0.2100, 0.2097, 0.2095, 0.2092, 0.2089, 0.2087 | 0.2110, 0.2102, 0.2100, 0.2097, 0.2097, 0.2105, 0.2105 (318.5) | -0.1647, -0.1646 | 0.2571, 0.2578 | 0.01649 | 12.75, 12.74, 12.72, 12.70, 12.69, 12.67, 12.65 |
| HS-85 | 0.260 | 326.0 | -0.1911, 0.3876 | 0.2891, 0.2887 | 0.2891, 0.2887 (326.0) | -0.2402, -0.2401 | 0.3382, 0.3390 | 0.00810 | 35.71, 35.66 |
| HS-40 | 0.375 | 314.5 | -0.1223, 0.2794 | 0.2006, 0.2003 | 0.2006, 0.2003 (314.5) | -0.1616, -0.1614 | 0.2399, 0.2405 | 0.00805 | 24.90, 24.87 |

Seven arms, margins of the seven thresholds: they fall from the first to the last one by 0.9 % (0.85 ps) and 0.8 % (0.40 ps),
because the outputs of bit 1 spread more than those of bit 0. In G7-85 level 0 did not occur in the noise-free tuning rows,
as A2 foresaw, so the rule of 1.1 gives nothing there.

Levels without noise and their bounds (the test of A2):

| set | level | bounds L, U | smallest and largest v that occurred | slots | inside |
|---|---|---|---|---|---|
| C0, A85-G-85 at 0.185 | 0 | -0.4835, -0.4833 | -0.4835, -0.4833 | 4 | yes |
| C0, A85-G-85 at 0.185 | 1 | 0.1333, 0.1343 | 0.1333, 0.1343 | 8 | yes |
| C0, A85-G-85 at 0.185 | 2 | 0.7500, 0.7519 | 0.7500, 0.7519 | 4 | yes |
| C0, A40-G-40 at 0.255 | 0 | -0.3295, -0.3291 | -0.3295, -0.3292 | 4 | yes |
| C0, A40-G-40 at 0.255 | 1 | 0.0923, 0.0932 | 0.0923, 0.0932 | 8 | yes |
| C0, A40-G-40 at 0.255 | 2 | 0.5141, 0.5155 | 0.5141, 0.5155 | 4 | yes |
| G3-85 | 0 | -0.7103, -0.7101 | -0.7102, -0.7101 | 13 | yes |
| G3-85 | 1 | -0.0936, -0.0925 | -0.0935, -0.0925 | 49 | yes |
| G3-85 | 2 | 0.5231, 0.5252 | 0.5232, 0.5252 | 47 | yes |
| G3-85 | 3 | 1.1398, 1.1428 | 1.1399, 1.1428 | 19 | yes |
| G3-40 | 0 | -0.4942, -0.4937 | -0.4942, -0.4939 | 15 | yes |
| G3-40 | 1 | -0.0724, -0.0714 | -0.0724, -0.0714 | 50 | yes |
| G3-40 | 2 | 0.3494, 0.3510 | 0.3494, 0.3510 | 49 | yes |
| G3-40 | 3 | 0.7712, 0.7733 | 0.7712, 0.7733 | 14 | yes |
| G7-85 | 0 | -1.6573, -1.6569 | did not occur | 0 | - |
| G7-85 | 1 | -1.0406, -1.0393 | -1.0404, -1.0393 | 6 | yes |
| G7-85 | 2 | -0.4239, -0.4216 | -0.4237, -0.4217 | 23 | yes |
| G7-85 | 3 | 0.1928, 0.1960 | 0.1930, 0.1959 | 33 | yes |
| G7-85 | 4 | 0.8095, 0.8136 | 0.8105, 0.8135 | 29 | yes |
| G7-85 | 5 | 1.4262, 1.4312 | 1.4273, 1.4303 | 20 | yes |
| G7-85 | 6 | 2.0429, 2.0489 | 2.0442, 2.0479 | 16 | yes |
| G7-85 | 7 | 2.6596, 2.6665 | 2.6627, 2.6627 | 1 | yes |
| G7-40 | 0 | -1.1532, -1.1520 | -1.1526, -1.1526 | 1 | yes |
| G7-40 | 1 | -0.7314, -0.7296 | -0.7306, -0.7300 | 4 | yes |
| G7-40 | 2 | -0.3096, -0.3073 | -0.3096, -0.3075 | 21 | yes |
| G7-40 | 3 | 0.1122, 0.1150 | 0.1124, 0.1148 | 30 | yes |
| G7-40 | 4 | 0.5340, 0.5374 | 0.5342, 0.5373 | 45 | yes |
| G7-40 | 5 | 0.9558, 0.9597 | 0.9567, 0.9590 | 23 | yes |
| G7-40 | 6 | 1.3776, 1.3821 | 1.3799, 1.3800 | 3 | yes |
| G7-40 | 7 | 1.7994, 1.8044 | 1.8009, 1.8009 | 1 | yes |
| HS-85 | 0 | -0.4804, -0.4802 | -0.4804, -0.4802 | 36 | yes |
| HS-85 | 1 | 0.0979, 0.0989 | 0.0979, 0.0989 | 60 | yes |
| HS-85 | 2 | 0.6763, 0.6780 | 0.6763, 0.6780 | 32 | yes |
| HS-40 | 0 | -0.3232, -0.3229 | -0.3232, -0.3229 | 24 | yes |
| HS-40 | 1 | 0.0783, 0.0791 | 0.0783, 0.0791 | 61 | yes |
| HS-40 | 2 | 0.4798, 0.4810 | 0.4798, 0.4810 | 43 | yes |

### 4.2 The other two read ends (reported, not used)

| set | read end | theta (deg) | smallest margin | spread | smallest F (tuning rows) | smallest F, test rows at scale 1 |
|---|---|---|---|---|---|---|
| C0, A85-G-85 at 0.185 | 38.864 | 325.5 | 0.3072 | 0.00880 | 34.89 | - |
| C0, A85-G-85 at 0.185 | 42.864 | 326.0 | 0.3078 | 0.00922 | 33.39 | 35.69 |
| C0, A85-G-85 at 0.185 | 46.864 | 327.0 | 0.2852 | 0.00804 | 35.47 | - |
| C0, A40-G-40 at 0.255 | 38.864 | 318.5 | 0.2099 | 0.00969 | 21.67 | - |
| C0, A40-G-40 at 0.255 | 42.864 | 318.5 | 0.2105 | 0.00869 | 24.22 | 25.66 |
| C0, A40-G-40 at 0.255 | 46.864 | 327.5 | 0.1742 | 0.00891 | 19.54 | - |
| G3-85 | 38.864 | 325.5 | 0.3063 | 0.01065 | 28.75 | 29.17 |
| G3-85 | 42.864 | 325.5 | 0.3073 | 0.01078 | 28.50 | 30.02 |
| G3-85 | 46.864 | 324.0 | 0.2760 | 0.01048 | 26.33 | 25.31 |
| G3-40 | 38.864 | 318.5 | 0.2093 | 0.01031 | 20.29 | 19.48 |
| G3-40 | 42.864 | 318.5 | 0.2101 | 0.01054 | 19.92 | 19.95 |
| G3-40 | 46.864 | 328.0 | 0.1651 | 0.01118 | 14.77 | 15.13 |
| G7-85 | 38.864 | 325.5 | 0.3030 | 0.01419 | 21.35 | 19.07 |
| G7-85 | 42.864 | 325.5 | 0.3054 | 0.01849 | 16.52 | 19.29 |
| G7-85 | 46.864 | 322.5 | 0.2479 | 0.01686 | 14.70 | 15.47 |
| G7-40 | 38.864 | 318.5 | 0.2069 | 0.01499 | 13.79 | 13.03 |
| G7-40 | 42.864 | 318.5 | 0.2087 | 0.01649 | 12.65 | 12.93 |
| G7-40 | 46.864 | 328.0 | 0.1288 | 0.01740 | 7.40 | 7.72 |
| HS-85 | 38.864 | 326.0 | 0.2881 | 0.00761 | 37.86 | 33.44 |
| HS-85 | 42.864 | 326.0 | 0.2887 | 0.00810 | 35.66 | 33.59 |
| HS-85 | 46.864 | 330.5 | 0.2685 | 0.00831 | 32.31 | 29.31 |
| HS-40 | 38.864 | 314.5 | 0.1998 | 0.00825 | 24.23 | 24.22 |
| HS-40 | 42.864 | 314.5 | 0.2003 | 0.00805 | 24.87 | 24.38 |
| HS-40 | 46.864 | 326.0 | 0.1609 | 0.00917 | 17.53 | 17.91 |

38.864 and 42.864 are equal within chance (about 3 %) in the test rows of the six new sets. At 46.864 F is 13 to 40 % smaller
there. A1 says the same of the design program (12 to 39 %). The read period that ends at 46.864 lies wholly on the falling edge of the window (42.864 to 46.864). There the output also
hangs on the number of the slot: levels that change miss the held output by up to 0.13 M (0.85 ps) and 0.26 M (0.40 ps)
(`changing4.json`). A slot is 14.49 carrier periods long, so the carrier meets that edge in another phase in every slot; that
this is the cause is inferred.

### 4.3 Counts

| set | rows | noise scale | groups | slots read of planned | rows lost | wrong levels | wrong outputs | smallest F | spread | lowest right | largest speed, lowest density with noise | the same groups without noise: wrong levels; inside the bounds of the tuning rows |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C0, A85-G-85 at 0.185 | random | 1 | 64 | 1024 of 1024 | 0 | 0 | SUM 0, CARRY 0, OR 0 | 35.69 | 0.00863 | 0.905 | 0.3943, 0.4112 | one pair for all |
| C0, A85-G-85 at 0.185 | random | 2 | 64 | 1024 of 1024 | 0 | 0 | SUM 0, CARRY 0, OR 0 | 18.38 | 0.01675 | 0.785 | 0.4187, 0.3492 | one pair for all |
| C0, A40-G-40 at 0.255 | random | 1 | 64 | 1024 of 1024 | 0 | 0 | SUM 0, CARRY 0, OR 0 | 25.66 | 0.00820 | 0.883 | 0.3994, 0.4251 | one pair for all |
| C0, A40-G-40 at 0.255 | random | 2 | 64 | 1024 of 1024 | 0 | 0 | SUM 0, CARRY 0, OR 0 | 12.49 | 0.01686 | 0.751 | 0.4242, 0.3428 | one pair for all |
| G3-85 | random | 1 | 64 | 1024 of 1024 | 0 | 0 | MAJ 0, SUM 0, CARRY 0 | 30.02 | 0.01024 | 0.889 | 0.3908, 0.4094 | 0; outside by at most 3e-08 |
| G3-85 | random | 2 | 64 | 1024 of 1024 | 0 | 0 | MAJ 0, SUM 0, CARRY 0 | 15.19 | 0.02023 | 0.794 | 0.4195, 0.3180 | 0; outside by at most 5e-08 |
| G3-85 | program, mode 1 | 1 | 32 | 512 of 512 | 0 | 0 | MAJ 0, SUM 0, CARRY 0 | 28.77 | 0.01068 | 0.870 | 0.3865, 0.4111 | 0; yes |
| G3-85 | program, mode 1 | 2 | 32 | 512 of 512 | 0 | 0 | MAJ 0, SUM 0, CARRY 0 | 13.84 | 0.02220 | 0.751 | 0.4161, 0.3433 | 0; yes |
| G3-85 | program, mode 2 | 1 | 32 | 512 of 512 | 0 | 0 | MAJ 0, SUM 0, CARRY 0 | 28.88 | 0.01064 | 0.885 | 0.3923, 0.4034 | 0; yes |
| G3-85 | program, mode 2 | 2 | 32 | 512 of 512 | 0 | 0 | MAJ 0, SUM 0, CARRY 0 | 13.92 | 0.02208 | 0.763 | 0.4190, 0.3113 | 0; yes |
| G3-40 | random | 1 | 64 | 1024 of 1024 | 0 | 0 | MAJ 0, SUM 0, CARRY 0 | 19.95 | 0.01053 | 0.852 | 0.4010, 0.4286 | 0; yes |
| G3-40 | random | 2 | 64 | 1024 of 1024 | 0 | 0 | MAJ 0, SUM 0, CARRY 0 | 9.61 | 0.02187 | 0.690 | 0.4230, 0.3643 | 0; yes |
| G3-40 | program, mode 1 | 1 | 32 | 512 of 512 | 0 | 0 | MAJ 0, SUM 0, CARRY 0 | 19.53 | 0.01076 | 0.816 | 0.3945, 0.4224 | 0; yes |
| G3-40 | program, mode 1 | 2 | 32 | 512 of 512 | 0 | 0 | MAJ 0, SUM 0, CARRY 0 | 10.03 | 0.02095 | 0.713 | 0.4216, 0.3532 | 0; yes |
| G3-40 | program, mode 2 | 1 | 32 | 512 of 512 | 0 | 0 | MAJ 0, SUM 0, CARRY 0 | 19.78 | 0.01062 | 0.803 | 0.3945, 0.4310 | 0; yes |
| G3-40 | program, mode 2 | 2 | 32 | 512 of 512 | 0 | 0 | MAJ 0, SUM 0, CARRY 0 | 9.86 | 0.02131 | 0.670 | 0.4199, 0.3564 | 0; yes |
| G7-85 | random | 1 | 64 | 1024 of 1024 | 0 | 0 | bit0 0, bit1 0, bit2 0 | 19.29 | 0.01583 | 0.799 | 0.3956, 0.4013 | 0; yes |
| G7-85 | random | 2 | 64 | 1024 of 1024 | 0 | 0 | bit0 0, bit1 0, bit2 0 | 9.66 | 0.03163 | 0.657 | 0.4197, 0.3279 | 0; yes |
| G7-40 | random | 1 | 64 | 1024 of 1024 | 0 | 0 | bit0 0, bit1 0, bit2 0 | 12.93 | 0.01613 | 0.726 | 0.3976, 0.4220 | 0; yes |
| G7-40 | random | 2 | 64 | 1024 of 1024 | 0 | 0 | bit0 0, bit1 0, bit2 0 | 6.27 | 0.03327 | 0.482 | 0.4265, 0.3445 | 0; yes |
| HS-85 | random | 1 | 64 | 1024 of 1024 | 0 | 0 | SUM 0, CARRY 0, OR 0 | 33.59 | 0.00860 | 0.890 | 0.3851, 0.3797 | 0; outside by at most 5e-11 |
| HS-85 | random | 2 | 64 | 1024 of 1024 | 0 | 0 | SUM 0, CARRY 0, OR 0 | 16.95 | 0.01703 | 0.801 | 0.4172, 0.3044 | 0; yes |
| HS-40 | random | 1 | 64 | 1024 of 1024 | 0 | 0 | SUM 0, CARRY 0, OR 0 | 24.38 | 0.00822 | 0.868 | 0.4034, 0.3643 | 0; yes |
| HS-40 | random | 2 | 64 | 1024 of 1024 | 0 | 0 | SUM 0, CARRY 0, OR 0 | 11.91 | 0.01682 | 0.730 | 0.4261, 0.2679 | 0; yes |

"Lowest right": distance of the closest right decision from its threshold, in units of the margin. Last column: the test
groups once more without noise; no level is wrong there, and v leaves the bounds of the tuning rows by at most 5e-8.

Program bit (G3):

| set | mode | noise scale | wrong AND of the slots with p = 0 | wrong OR of the slots with p = 1 | first slots after a change of p | wrong outputs there | wrong levels there |
|---|---|---|---|---|---|---|---|
| G3-85 | 1 | 1 | 0 of 256 | 0 of 256 | 512 | 0 | 0 |
| G3-85 | 1 | 2 | 0 of 256 | 0 of 256 | 512 | 0 | 0 |
| G3-85 | 2 | 1 | 0 of 256 | 0 of 256 | 128 | 0 | 0 |
| G3-85 | 2 | 2 | 0 of 256 | 0 of 256 | 128 | 0 | 0 |
| G3-40 | 1 | 1 | 0 of 256 | 0 of 256 | 512 | 0 | 0 |
| G3-40 | 1 | 2 | 0 of 256 | 0 of 256 | 512 | 0 | 0 |
| G3-40 | 2 | 1 | 0 of 256 | 0 of 256 | 128 | 0 | 0 |
| G3-40 | 2 | 2 | 0 of 256 | 0 of 256 | 128 | 0 | 0 |

### 4.4 The strip read at its three clocks

| set | clock | sizes, bit 0 and 1 | angle (deg) | wave between the bits | margins | margins, rule of 1.1 | spread | F of the thresholds (tuning rows) | wrong levels, no noise / scale 1 | largest speed, lowest density without noise | inside 0.36 and 0.45 | with noise |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HS-85 | 0.236 | 0.5382, 0.5763 | 59.0 | 0.5495 | 0.2744, 0.2741 | 0.2744, 0.2741 | 0.00905 | 30.32, 30.28 | 0 / 0 | 0.3197, 0.5179 | yes | 0.3576, 0.4524 |
| HS-85 | 0.260 (nominal) | 0.5728, 0.6178 | 58.0 | 0.5788 | 0.2891, 0.2887 | 0.2891, 0.2887 | 0.00810 | 35.71, 35.66 | 0 / 0 | 0.3430, 0.4627 | yes | 0.3868, 0.3948 |
| HS-85 | 0.267 | 0.5821, 0.6292 | 57.7 | 0.5861 | 0.2927, 0.2924 | 0.2927, 0.2924 | 0.00892 | 32.82, 32.78 | 0 / 0 | 0.3498, 0.4452 | no | 0.3813, 0.3583 |
| HS-40 | 0.338 | 0.5446, 0.5663 | 39.4 | 0.3754 | 0.1874, 0.1872 | 0.1874, 0.1872 | 0.00703 | 26.66, 26.63 | 0 / 0 | 0.3318, 0.5047 | yes | 0.3772, 0.4433 |
| HS-40 | 0.375 (nominal) | 0.5838, 0.6107 | 39.2 | 0.4018 | 0.2006, 0.2003 | 0.2006, 0.2003 | 0.00805 | 24.90, 24.87 | 0 / 0 | 0.3603, 0.4554 | no | 0.3990, 0.3749 |
| HS-40 | 0.380 | 0.5889, 0.6165 | 39.2 | 0.4050 | 0.2022, 0.2020 | 0.2022, 0.2020 | 0.00838 | 24.14, 24.11 | 0 / 0 | 0.3641, 0.4475 | no | 0.4028, 0.3691 |

At the nominal clocks the smallest margins are 0.2887 (0.85 ps) and 0.2003 (0.40 ps). The plan's interpolation, written before
any run and for cells of 1.9 nm, says 0.2855 and 0.1983; these are 1.1 and 1.0 % larger here, about what the grid adds. F: the
plan's linear noise gives 32.4 and 22.9; here 35.7 and 24.9 in the tuning rows, 33.6 and 24.4 in 1,024 test slots.

"Inside 0.36 and 0.45" are the limits of plan 2's rule 1.6, reported and not used. The clocks 0.267 and 0.380 lie outside, as
A3 says. The nominal clock 0.375 lies outside by 0.0003 of speed. Held bits have 0.3598 there on 214 cells and 0.3556 on 428
(section 3), so I expect the tuning rows to be inside on 428 cells; that is inferred, not run. The lowest densities at the
nominal clocks, 0.4627 and 0.4554 on cells of 3.6 nm, lie between A3's interpolated values for cells of 1.9 nm (0.470, 0.463) and
of 3.85 nm (0.457, 0.452).

### 4.5 Largest speed and lowest density of the noise-free tuning rows, with their places

The card keeps only the two values of a row. The row that holds an extreme ran once more on the processor, with place and
time kept (`place4.py`, `place4.json`). Values and outputs are those of the card within 7e-13.

| set | clock | extreme of the noise-free tuning rows | value | place x (nm from the middle) | where | slot; time in the slot | bit of the arm | density; rest density there | same extreme at -x | arm row |
|---|---|---|---|---|---|---|---|---|---|---|
| G3-85 | 0.185 | largest speed | 0.3500 | -7.2 | under the inner S gate, over the contact | 1; 11.00 | 0 | 0.6850; 0.8000 | 0.3495 | G3-85_c0.185_tune_nf_g0_p |
| G3-85 | 0.185 | lowest density | 0.4663 | +219.5 | under the inner S gate | 1; 10.13 | 0 | 0.4663; 0.8000 | 0.4664 | G3-85_c0.185_tune_nf_g1_b |
| G3-40 | 0.255 | largest speed | 0.3518 | -7.2 | under the inner S gate, over the contact | 0; 8.82 | 0 | 0.5676; 0.8000 | 0.3517 | G3-40_c0.255_tune_nf_g0_a |
| G3-40 | 0.255 | lowest density | 0.4861 | -219.5 | under the inner S gate | 1; 7.99 | 0 | 0.4861; 0.8000 | 0.4861 | G3-40_c0.255_tune_nf_g0_a |
| G7-85 | 0.185 | largest speed | 0.3500 | -7.2 | under the inner S gate, over the contact | 1; 11.00 | 0 | 0.6850; 0.8000 | 0.3498 | G7-85_c0.185_tune_nf_g0_a4 |
| G7-85 | 0.185 | lowest density | 0.4663 | +219.5 | under the inner S gate | 1; 10.13 | 0 | 0.4663; 0.8000 | 0.4664 | G7-85_c0.185_tune_nf_g0_a1 |
| G7-40 | 0.255 | largest speed | 0.3518 | -7.2 | under the inner S gate, over the contact | 0; 8.82 | 0 | 0.5676; 0.8000 | 0.3517 | G7-40_c0.255_tune_nf_g0_a4 |
| G7-40 | 0.255 | lowest density | 0.4861 | -219.5 | under the inner S gate | 1; 7.99 | 0 | 0.4861; 0.8000 | 0.4861 | G7-40_c0.255_tune_nf_g0_a6 |
| HS-85 | 0.236 | largest speed | 0.3197 | -10.8 | under the inner S gate, over the contact | 16; 9.48 | 0 | 0.6589; 0.8000 | 0.3193 | HS-85_c0.236_tune_nf_g7_b |
| HS-85 | 0.236 | lowest density | 0.5179 | +277.1 | in the gap | 5; 13.78 | 1 | 0.5179; 1.0000 | 0.5179 | HS-85_c0.236_tune_nf_g4_a |
| HS-85 | 0.260 | largest speed | 0.3430 | -10.8 | under the inner S gate, over the contact | 16; 9.49 | 0 | 0.6313; 0.8000 | 0.3430 | HS-85_c0.260_tune_nf_g7_b |
| HS-85 | 0.260 | lowest density | 0.4627 | +385.0 | under the outer S gate, under the strip | 15; 14.68 | 1 | 0.4627; 1.2000 | 0.4635 | HS-85_c0.260_tune_nf_g2_a |
| HS-85 | 0.267 | largest speed | 0.3498 | +7.2 | under the inner S gate, over the contact | 13; 9.37 | 0 | 0.6221; 0.8000 | 0.3495 | HS-85_c0.267_tune_nf_g4_b |
| HS-85 | 0.267 | lowest density | 0.4452 | -385.0 | under the outer S gate, under the strip | 16; 14.74 | 1 | 0.4452; 1.2000 | 0.4453 | HS-85_c0.267_tune_nf_g1_a |
| HS-40 | 0.338 | largest speed | 0.3318 | +10.8 | under the inner S gate, over the contact | 1; 8.72 | 0 | 0.5828; 0.8000 | 0.3316 | HS-40_c0.338_tune_nf_g1_a |
| HS-40 | 0.338 | lowest density | 0.5047 | +7.2 | under the inner S gate, over the contact | 0; 6.73 | 0 | 0.5047; 0.8000 | 0.5069 | HS-40_c0.338_tune_nf_g1_b |
| HS-40 | 0.375 | largest speed | 0.3603 | +7.2 | under the inner S gate, over the contact | 16; 7.32 | 0 | 0.5555; 0.8000 | 0.3601 | HS-40_c0.375_tune_nf_g4_b |
| HS-40 | 0.375 | lowest density | 0.4554 | +385.0 | under the outer S gate, under the strip | 16; 8.78 | 1 | 0.4554; 1.2000 | 0.4567 | HS-40_c0.375_tune_nf_g2_b |
| HS-40 | 0.380 | largest speed | 0.3641 | +7.2 | under the inner S gate, over the contact | 16; 7.32 | 0 | 0.5497; 0.8000 | 0.3639 | HS-40_c0.380_tune_nf_g4_b |
| HS-40 | 0.380 | lowest density | 0.4475 | +385.0 | under the outer S gate, under the strip | 16; 8.78 | 1 | 0.4475; 1.2000 | 0.4487 | HS-40_c0.380_tune_nf_g2_b |

- **Largest speed**: in every set and at every clock within 11 nm of the middle of the arm, over the contact, in a slot with
  bit 0 (rest density 0.80 there), 7 to 11 units after the start of the slot. The window is fully open after 4 units.
- **Lowest density, A85**: 219 nm from the middle, 20 nm inside the edge of the inner S gate, in a slot with bit 0, 8 to 10
  units after the start of the slot.
- **Lowest density, A85S at the nominal clocks and at the larger ones**: at the end wall itself (385 nm, under the strip), in a
  slot with bit 1 that follows a bit 0. The rest density there is 1.20. At the smallest clocks it stands elsewhere: in the
  gap (0.236) and 7 nm from the middle (0.338).
- Some extremes stand in the warm-up slot 0. It is not counted, but the row's two values include it, as in round 2.

### 4.6 Checks of the counts and of the rows

- **Second reader** (`check_reader.py`, `check_reader.json`): I wrote it apart from the driver's reader, with plain loops, from
  the plan's text. It makes axis, thresholds and margins anew from the tuning files and counts every test file. All counts of
  the 20 test files are the driver's; no number differs by more than 2e-15.
- **Rows once more on the processor** (`row_check4.py`, `row_check4.json`): seven stored rows, at least one of every
  set, with noise scales 1 and 2 and one without noise, all 17 slots, built only from what the row file says. Largest
  difference of an output 6.8e-13; largest speed and lowest density are the same to the stored digits.
- **A dry run of the counting** (`dry4.py`, folder `dry`, made-up outputs only): slots pushed over a threshold and a row
  lost on purpose were found exactly, by both readers.
- **The bounds of A2 on the test groups without noise** (`twins4.py`; not asked for by the plan): in three of the 20 files up to
  two slots lie outside, by at most 5e-8, that is 2e-7 of a margin. A test row can hold a history of bits that no tuning row has.
- **Levels that change in every slot** (`changing4.py`, processor, 32 slots per friction time, levels 0, 0.25, 0.5, 0.75 and 1 at
  random): at 42.864 the output misses the held output of TC3 by at most 0.0035 M at both friction times (rms 0.0015 to
  0.0016 M). A7 names 0.007 M.
- **The loop** (`loop4.py`): rows whose levels are written slot by slot, after the read of the slot before, against the same
  rows with their levels known from the start (both arms, noise scales 0, 1 and 2, five slots). Outputs and end state are the
  same to the last bit, on the processor and on the card. A row that was lost on purpose gave NaN to the loop and left the other
  row as it is when run alone, within 5e-16 (`lost_row4.py`, processor).
- **Noise of the arms** (`arms_noise4.py`). "Sum" is the spread of the set. For independent arms sum / (sqrt(n) x one arm) is 1:

| set | rows | clock | noise scale | slots | one arm: rms along the axis (bit 0; bit 1) | sum of the arms | sum / (sqrt(n) x one arm) (chance) | mean shift of v (chance) |
|---|---|---|---|---|---|---|---|---|
| G3-85 | tune | 0.185 | 1 | 128 | 0.00606 (0.00683; 0.00525) | 0.01078 | 1.028 (0.062) | +0.00030 (0.00095) |
| G3-85 | random1 | 0.185 | 1 | 1024 | 0.00594 (0.00642; 0.00541) | 0.01024 | 0.996 (0.022) | -0.00025 (0.00032) |
| G3-85 | random2 | 0.185 | 2 | 1024 | 0.01194 (0.01306; 0.01072) | 0.02023 | 0.978 (0.022) | -0.00212 (0.00063) |
| G3-85 | mode1_1 | 0.185 | 1 | 512 | 0.00611 (0.00664; 0.00557) | 0.01068 | 1.009 (0.031) | -0.00014 (0.00047) |
| G3-85 | mode1_2 | 0.185 | 2 | 512 | 0.01210 (0.01301; 0.01110) | 0.02220 | 1.059 (0.031) | -0.00173 (0.00098) |
| G3-85 | mode2_1 | 0.185 | 1 | 512 | 0.00605 (0.00660; 0.00543) | 0.01064 | 1.015 (0.031) | -0.00049 (0.00047) |
| G3-85 | mode2_2 | 0.185 | 2 | 512 | 0.01211 (0.01348; 0.01049) | 0.02208 | 1.053 (0.031) | -0.00207 (0.00098) |
| G3-40 | tune | 0.255 | 1 | 128 | 0.00585 (0.00618; 0.00550) | 0.01054 | 1.040 (0.062) | -0.00190 (0.00093) |
| G3-40 | random1 | 0.255 | 1 | 1024 | 0.00586 (0.00623; 0.00548) | 0.01053 | 1.037 (0.022) | -0.00089 (0.00033) |
| G3-40 | random2 | 0.255 | 2 | 1024 | 0.01223 (0.01300; 0.01137) | 0.02187 | 1.032 (0.022) | -0.00494 (0.00068) |
| G3-40 | mode1_1 | 0.255 | 1 | 512 | 0.00608 (0.00626; 0.00590) | 0.01076 | 1.021 (0.031) | -0.00164 (0.00048) |
| G3-40 | mode1_2 | 0.255 | 2 | 512 | 0.01205 (0.01241; 0.01167) | 0.02095 | 1.003 (0.031) | -0.00479 (0.00093) |
| G3-40 | mode2_1 | 0.255 | 1 | 512 | 0.00611 (0.00641; 0.00581) | 0.01062 | 1.004 (0.031) | -0.00120 (0.00047) |
| G3-40 | mode2_2 | 0.255 | 2 | 512 | 0.01196 (0.01238; 0.01153) | 0.02131 | 1.029 (0.031) | -0.00251 (0.00094) |
| G7-85 | tune | 0.185 | 1 | 128 | 0.00621 (0.00666; 0.00577) | 0.01849 | 1.125 (0.062) | -0.00358 (0.00163) |
| G7-85 | random1 | 0.185 | 1 | 1024 | 0.00601 (0.00654; 0.00545) | 0.01583 | 0.996 (0.022) | -0.00144 (0.00049) |
| G7-85 | random2 | 0.185 | 2 | 1024 | 0.01225 (0.01330; 0.01103) | 0.03163 | 0.976 (0.022) | -0.00734 (0.00099) |
| G7-40 | tune | 0.255 | 1 | 128 | 0.00598 (0.00610; 0.00586) | 0.01649 | 1.042 (0.062) | -0.00351 (0.00146) |
| G7-40 | random1 | 0.255 | 1 | 1024 | 0.00610 (0.00645; 0.00574) | 0.01613 | 0.999 (0.022) | -0.00219 (0.00050) |
| G7-40 | random2 | 0.255 | 2 | 1024 | 0.01210 (0.01269; 0.01147) | 0.03327 | 1.039 (0.022) | -0.00865 (0.00104) |
| HS-85 | tune | 0.236 | 1 | 128 | 0.00606 (0.00656; 0.00548) | 0.00905 | 1.056 (0.062) | +0.00137 (0.00080) |
| HS-85 | tune | 0.260 | 1 | 128 | 0.00592 (0.00647; 0.00528) | 0.00810 | 0.967 (0.062) | +0.00095 (0.00072) |
| HS-85 | tune | 0.267 | 1 | 128 | 0.00603 (0.00660; 0.00537) | 0.00892 | 1.045 (0.062) | +0.00052 (0.00079) |
| HS-85 | random1 | 0.260 | 1 | 1024 | 0.00610 (0.00659; 0.00550) | 0.00860 | 0.997 (0.022) | -0.00022 (0.00027) |
| HS-85 | random2 | 0.260 | 2 | 1024 | 0.01199 (0.01288; 0.01108) | 0.01703 | 1.005 (0.022) | -0.00154 (0.00053) |
| HS-40 | tune | 0.338 | 1 | 128 | 0.00542 (0.00571; 0.00520) | 0.00703 | 0.916 (0.062) | -0.00079 (0.00062) |
| HS-40 | tune | 0.375 | 1 | 128 | 0.00582 (0.00625; 0.00548) | 0.00805 | 0.979 (0.062) | -0.00145 (0.00071) |
| HS-40 | tune | 0.380 | 1 | 128 | 0.00585 (0.00646; 0.00536) | 0.00838 | 1.012 (0.062) | -0.00183 (0.00074) |
| HS-40 | random1 | 0.375 | 1 | 1024 | 0.00588 (0.00605; 0.00570) | 0.00822 | 0.989 (0.022) | -0.00088 (0.00026) |
| HS-40 | random2 | 0.375 | 2 | 1024 | 0.01180 (0.01235; 0.01120) | 0.01682 | 1.008 (0.022) | -0.00356 (0.00053) |

  All quotients are 1 within about two chances. The spread of G7-85's tuning rows is 17 % larger than that of its test rows; its
  single arms are normal, and the sum of seven is 2 chances high in these 128 slots. So F = 16.5 there is low by chance, and
  19.3 is the better number. The last column shows a small shift: in the test rows v lies lower on average with noise. With seven
  arms it is 0.5 and 1.0 % of a margin at scale 1 and 2.4 and 4.1 % at scale 2 (0.85 and 0.40 ps). It has the same sign in all
  arms, so it grows with their number, while the noise grows with the square root. The spread contains it, because the spread is
  the rms distance from the same slot without noise.

## 5. Times on the card

| file | rows | with noise | cells | slots | seconds on the card | rows lost |
|---|---|---|---|---|---|---|
| mode1_1_G3-40.json | 192 | 96 | 214 | 17 | 21.7 | 0 |
| mode1_1_G3-85.json | 192 | 96 | 214 | 17 | 21.7 | 0 |
| mode1_2_G3-40.json | 192 | 96 | 214 | 17 | 21.7 | 0 |
| mode1_2_G3-85.json | 192 | 96 | 214 | 17 | 21.7 | 0 |
| mode2_1_G3-40.json | 192 | 96 | 214 | 17 | 21.6 | 0 |
| mode2_1_G3-85.json | 192 | 96 | 214 | 17 | 21.7 | 0 |
| mode2_2_G3-40.json | 192 | 96 | 214 | 17 | 21.7 | 0 |
| mode2_2_G3-85.json | 192 | 96 | 214 | 17 | 21.7 | 0 |
| random1_G3-40.json | 384 | 192 | 214 | 17 | 43.3 | 0 |
| random1_G3-85.json | 384 | 192 | 214 | 17 | 43.2 | 0 |
| random1_G7-40.json | 896 | 448 | 214 | 17 | 98.8 | 0 |
| random1_G7-85.json | 896 | 448 | 214 | 17 | 96.9 | 0 |
| random1_HS-40.json | 256 | 128 | 214 | 17 | 31.9 | 0 |
| random1_HS-85.json | 256 | 128 | 214 | 17 | 31.6 | 0 |
| random2_G3-40.json | 384 | 192 | 214 | 17 | 43.1 | 0 |
| random2_G3-85.json | 384 | 192 | 214 | 17 | 43.2 | 0 |
| random2_G7-40.json | 896 | 448 | 214 | 17 | 98.9 | 0 |
| random2_G7-85.json | 896 | 448 | 214 | 17 | 98.3 | 0 |
| random2_HS-40.json | 256 | 128 | 214 | 17 | 32.0 | 0 |
| random2_HS-85.json | 256 | 128 | 214 | 17 | 31.7 | 0 |
| tune_G3-40.json | 48 | 24 | 214 | 17 | 7.4 | 0 |
| tune_G3-85.json | 48 | 24 | 214 | 17 | 7.4 | 0 |
| tune_G7-40.json | 112 | 56 | 214 | 17 | 14.8 | 0 |
| tune_G7-85.json | 112 | 56 | 214 | 17 | 14.5 | 0 |
| tune_HS-40.json | 96 | 48 | 214 | 17 | 12.2 | 0 |
| tune_HS-85.json | 96 | 48 | 214 | 17 | 12.2 | 0 |

Together 935 s of running. The card was held four times by this part's jobs: `first_tests2` 214 s (TC2 to TC5 and a
timing batch), `first_sets1` 604 s (G3-85, G3-40, G7-85), `first_sets2` 427 s (HS-85, G7-40, HS-40, loop test, example),
`first_grid` 19 s. More than 100 rows of 17 slots take 0.11 s per row (A85) and 0.12 s per row (A85S). A job `first_tests1` never
had the card: I stopped it at 11:48:57 (ids 29144 and 30100, both mine) while it waited, and `first_tests2` took its place.

## 6. Data files

| file | time | SHA-256 |
|---|---|---|
| rows\mode1_1_G3-40.json | 12:11:42 | f03481bb669a189ad3f06f58cd2ad557dfdb2cd9e9dcd1efdf86aa002c20fdb8 |
| rows\mode1_1_G3-85.json | 12:08:30 | 13c3f7d4deadf59bd97904edaa4077cc95fed67df2dd9465807ef1e1adcfcbfa |
| rows\mode1_2_G3-40.json | 12:12:04 | d99b1aeea6f91e2ac3c1b14b1df75dfce83245c8736f9c1872a28b3664e9a223 |
| rows\mode1_2_G3-85.json | 12:08:52 | c4482dc8d75cea4dc5b975e6ec3d7aa7bfbbda4427ac4da1fd8885383c7cde0e |
| rows\mode2_1_G3-40.json | 12:12:27 | b0b5869b105420df44956250a97e499e9bb030c464f08e85d75d6de595ae2b59 |
| rows\mode2_1_G3-85.json | 12:09:15 | eff1fd4dfc9e19045b9e1c49a4d1436880801a58cdcc2711d17de69f8a253b01 |
| rows\mode2_2_G3-40.json | 12:12:49 | a1fc2535cd836bd6a1a47a7be085d292ecb5a446fa3a30f4f692a03c5b5e4fbb |
| rows\mode2_2_G3-85.json | 12:09:37 | ae92e4c22230dc411adb23179723b29fe50c9bd3c3dde090312332741c1e73c8 |
| rows\random1_G3-40.json | 12:10:36 | a6df98c3fe4857724b575d2e8e7a19b4a524e3d4cf13ea402b35202a89f5a5ad |
| rows\random1_G3-85.json | 12:07:24 | 1b01f3beb49ca614b612d963219216a232e4c810033be1775a57635db43f3214 |
| rows\random1_G7-40.json | 12:27:20 | 197f857aec4dc82cecb25094131fa4dc3ce89bcc798bd266d6ecfdd7ae401fe0 |
| rows\random1_G7-85.json | 12:14:49 | b090550ca84661003f100cbad3d974fed854afffa4f6b26bb0a7a190feedc070 |
| rows\random1_HS-40.json | 12:29:57 | 18fc1d7b35533c224f314659f3672bdcd5c03636c675e049398d88b696e1b9f7 |
| rows\random1_HS-85.json | 12:24:41 | badf6568707976ebc9564be6680640a20c836eb30c5f3563f999817f24fd0abb |
| rows\random2_G3-40.json | 12:11:20 | 867a0546002ec3383dcfffa66c64eb41310ed7380182aa2b297da9784d84addf |
| rows\random2_G3-85.json | 12:08:08 | fe23b047a29c9efb83faedf611a07bd584b2f2b2b4634e6dc34094d8f363cc10 |
| rows\random2_G7-40.json | 12:29:01 | fdef56e79fdd63484afef20abbf2ef0aad9765b05e91a0624bad8d5cee40811b |
| rows\random2_G7-85.json | 12:16:28 | d22c8d9401e5a5b63c54a865cefdb3dc769bbfec6e48b69f4673252c65b0cf17 |
| rows\random2_HS-40.json | 12:30:30 | 5077bcec73f55f699775f499c136ab60310e9823dd32c8752954ebc0030b7368 |
| rows\random2_HS-85.json | 12:25:14 | 72b6691dd1184e650ae9755cc34d6511c88024ade42f7ebc0c663a3158e9a14a |
| rows\tune_G3-40.json | 12:09:48 | b6bad83d0954f8c4ac5a869f5ebe6a98b2ad82bbd53a1c61a015ff9f48331800 |
| rows\tune_G3-85.json | 12:06:36 | 31bab6f1c7177d743ebf23c19bb46cd7603b247cd2a5f5af377fac58ef8280f9 |
| rows\tune_G7-40.json | 12:25:35 | 120d70a2a653d8a41a10ac30f8443c442f422b3a9876da0c75db158ccfe8aca6 |
| rows\tune_G7-85.json | 12:13:07 | ac0136bc0ac171174c42818fd3cf7f8303725ab63d887b87fd6a4a1423a3b299 |
| rows\tune_HS-40.json | 12:29:19 | 37209cc3f59644a0fd98b229a11a81be69a819e3d6f0c0de5682b9ede97fab68 |
| rows\tune_HS-85.json | 12:24:03 | 306fe4682a83352a11dd09ba207215fb414ae9350035d83fcc75dec662d684b4 |
| result3_first.json | 12:31:08 | 09f39d30dded7d54964d63845360e21680573898e9d5d44358aea45e5ddd17b3 |
| c0_first.json | 11:45:18 | 6b11949dd088b76bed74c1ff56b7c9d42e2f496f243600564b041c4f69dfe175 |
| cut_G3-40.json | 12:09:49 | a78a6a43238bed3f384f58c68d852599e2facc25357bfbe6ca76600ca68baa9f |
| cut_G3-85.json | 12:06:37 | 46c0846f6353e453767f8de80df862b5a18b69aaa7aebdd0c7ab125d600118a3 |
| cut_G7-40.json | 12:25:36 | d76b2d6ffb82727e8d2c8601f698ced5a0716c655e12e853b5002ac6a5a97ac9 |
| cut_G7-85.json | 12:13:08 | 408ab5f9561a63bde41cbad79399dd3165dd3fdd6f740566d469ef75e0df9fa6 |
| cut_HS-40.json | 12:29:20 | 8c97f5b3bb49b3e86020b8b231c5b75d08ccab98c0cc932767ccd7acc8feb519 |
| cut_HS-85.json | 12:24:04 | 40b549f0100ed15aa8cd7cfb64b0f3c0361b2441fe8a38cf0fa646d591975636 |
| tc2_cpu.json | 11:48:38 | 9ec077225db15f3f6189a56f53591dae8e6d743efd9b32879f0959dbdb72a393 |
| tc2_card.json | 11:50:40 | fd4b278ae4aec27120e12dd25cf93c4f5057fe38131039f6fa370978b8881e1c |
| tc3.json | 11:50:47 | a6c8e5d59b378c1d444fcf72fea05316e358096a55491be8e5cfcdff8a920787 |
| tc4.json | 11:52:49 | 139eb63f127e89ded86b05b28b6a3293f01bf5d078d82216837548cd5e508499 |
| tc5.json | 11:53:51 | b0a8697488ef4190a099e0b9eafefbf480a04e6b4ecb8f48ae5f11e957617e0d |
| tc5_cpu.npz | 11:47:00 | 25c2dd97c2d3034d1f7d9161bf26f238e1e7c45db6918f0214176de454bd4f0b |
| lin_first.json | 11:48:17 | 5806f98f1187d8e20b35422bce6559fd1c0a880fe7e1eec72d0e4e89f1455cbe |
| loop_test_cpu.json | 11:54:18 | 61a29f2646f29788c652cbf02c2a1191dc35edeb4a128ddce3651558db2f93f4 |
| loop_test_card.json | 12:30:45 | 03d935e13f72ae2d7ed1318e37ec27982c8ff1aa11650051e4249e514c872627 |
| changing4.json | 12:04:28 | 2e566de94a61bdaaefc235040488f46c941b076730d700e28d75450dedf0ef40 |
| grid4.json | 12:31:44 | 4a8d45ca04e0f05392d396095d90a70d4034aaaf351fec544a18f796adcb2de5 |
| place4.json | 12:35:25 | a9b6b53c30cc42df45ac7826968f2d29e7eac13796f5cf86c95760222407341d |
| lost_row4.json | 12:40:02 | 4df57d5770cf2cb83c4f1e354940b13e3c7cac8edcc16cce1a5997c8e9ffaeb8 |
| check_reader.json | 12:31:13 | 810611bff40e7b587ad4255f540dc1d1814703b678e579fdfbe56a358b9164ee |
| row_check4.json | 12:35:36 | 6f5f325004b0f0def738097114a7c4d232ee9bd1c44e8142fdea48dc74aa819e |
| twins4.json | 12:31:14 | 5fcac84f9266d379b431519a98ee9ac9a6c7cb22f5274f34abcffa79c7a57666 |
| arms_noise4.json | 12:31:16 | f5bd3a0099c589579f6fc288db4196a5a158ef9f5a44411c7732f9cd145db00a |

## 7. Points of the plan that I would change

1. **F from the test rows.** The spread of a set comes from 8 tuning groups, that is 128 slots, so F has a chance of 6 %. G7-85
   shows it: 16.5 from the tuning rows, 19.3 from 1,024 test slots at the same noise. For numbers that will be printed I would
   take the spread of the test rows at scale 1 (chance 2 %) and keep the tuning rows for axis and thresholds. In 2.3 the spread
   of the tuning rows also scales the stage's random number, so its chance goes into s_stage.
2. **The clock 0.375.** If the limit of 0.36 is to hold on the grid of the codes too, 0.370 would be the step inside it
   (0.356 by interpolation between 0.338 and 0.375, not run).
3. **Finer cells for the numbers that will be printed.** On 214 cells the wave between the bits is 1.0 to 1.3 % (A85, round 2) and
   1.8 to 2.0 % (A85S) too large, and so are the margins, about. The counts do not hang on this.
4. **Widths of w = 0.7.** The plan types 1.2088 and 0.7912; its rule gives 1.208712 and 0.791288. I used the typed ones. The
   difference is below 0.01 % and far below every other error here, but all programs should use the same ones.

I changed nothing of the plan because of these points.

## 8. Not done

- Nothing of the brief is missing: C0, the six sets and TC1 to TC5 are done. The analogue part of `result3_first.json` is empty, as
  the brief says (second subagent).
- The noise at rest was not run on finer cells (TC4), so that its excess in bit 1 belongs to the grid is inferred.
- The tuning rows of the strip arm were not run on finer cells; only held bits were.
- The loop was tested with levels known beforehand, not with a real decision.
- The numbers were not compared with the design subagent's predictions; I may not open them.

## 9. Rule breaks

- **Rule 9, one guessed time.** The first form of this report, written at 11:40:40, gave its own time as 11:50. I had not read the
  clock. It is replaced.
- **Rule 7, near to it.** While my card jobs waited for the lock I looked at their logs again and again, with single waits of
  20 to 115 s in the foreground. No script looped, but it comes near to polling.
- **Rule 5, near to it.** At 12:31 my counting scripts (about 20 s) ran while two processor checks of mine (`place4.py`,
  `row_check4.py`) were at work.
- **Beside the rules.** At 11:41 I listed all running Python processes with their command lines. The names of the other code's
  jobs were on the screen (names of its sets, no number). Since then I listed only my own processes. The common lock also
  shows the tag of the job that holds the card.
- No folder that is closed to me was opened.

**End checks of rule 3** (`verify4.py`, `verify4.log`, last run 12:40:43). Part VI's package: 601 files, Part V's package: 665 files;
none changed, none missing, none new against the two lists. Round 1's folder: 1,900 files, the newest of 24 December 2026,
03:39:11 JST, so none later than 03:50. Round 2's folder of this code: 308 files, the newest of 09:50:11, before I began. No
`__pycache__` in any of them or in my folder.
