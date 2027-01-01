# Part VIII, model work, round 1: the ternary cell, the row and the unit; the machine for a ternary language model; what errors do

Written by the orchestrating session (Claude Fable 5.2) on 27 December 2026, from 03:25 JST, before any run of this
round on this computer. Nothing of it is published. Numbers of this plan are also in `common\plan8_values.json`; the
layout of result files is in `common\result_schema8.md`. Rules for every subagent: `..\RULES8.md` (read it first).
Everything in Section 10 is an expectation, not a result.

## 0. Why this round, and what exists

The author asked for Part VIII: a ternary computing unit on the arms of Part VII that can run the language model
Ternary Bonsai 2.5 27B (the upgrade of the model of Part III), with the model's weights loaded into the gates and the
activations as input; an "analogue 2 bit" version; weights swapped into a few units to make the chip small; 3D stacking
with data that move in a zigzag; and, from the request of 25 December, a digital and an analogue architecture and an
answer to the question whether the errors of the analogue version can serve as random seeds or as an error correction.
The author's words are in `..\RULES8.md`.

A cloud task of the author made a first model on 26 and 27 December (`..\cloud\part8-cloud-model`, received here as a
zip file at 03:08 JST, SHA-256 0B85A3E1F9D1575C258865EF34B0CD930ACAAA165A858CE713761670DA57251C). It used ONE program,
the design program of Part VII's package with a clock factor added, and Part VII's kinetic program; an ideal reader; no
second code. Its design, which this plan takes as the starting design and tests:

- **Cell.** Two equal strip-read arms of Part VII on one clock line, read against each other: the second arm has its
  clock halves exchanged, so the strips see the difference of the two arms. The weight +1, 0 or -1 is a held set of
  S-gate levels: +1 = first arm at the bit-1 levels, second at the bit-0 levels; -1 = exchanged; 0 = both equal.
- **Input on the clock.** Each bit of an activation switches the 1-THz burst of its clock line for one slot (8 slots
  for an 8-bit activation): burst on or off, or a burst in every slot whose sign is the bit.
- **Row and unit.** K cells on one strip pair; the read is a count from -K to +K. A unit is 16 clock lines by 16 rows.
- **Weights resident or swapped.** Resident: 25.6e9 cells, 205 cm2 of sheet, the weights stop moving. Swapped: a few
  units, the weights stream from memory as in Part III.
- **3D stacking.** One tier per block of the language model, every second tier turned by a quarter turn, so that
  activations go to and fro between two edges while they climb.

The cloud task's own list of what is NOT in its model: the reader's own noise (33 levels for a row of 16, where Part
VII's published parts reach three), the data-switched burst and its distribution, a second code, thermal noise in the
kinetic program, holding the weights, the drivers for swapped weights, the language model's real weights. The request
of 25 December (two versions, errors as seeds or correction) it did not treat.

Questions of this round:

- **Q-A.** Do Part VII's two codes, each blind to the other, confirm the cell, the row and the count with thermal
  noise, with bursts on or off and with the sign of the burst as input, with resident and with swapped weights? Where
  does a row fail (K, noise, friction time)?
- **Q-B.** What do unequal arms do to a cell and to a row, and what does a trim give?
- **Q-C.** "Analogue 2 bit": what do two bits per input and slot give (four clock sizes), what does an input of one
  slot per activation give (a clock size, read without rounding), and what does Part II's read with two thresholds and
  three symbols give on a cell and on a row?
- **Q-D.** The machine as a whole for Ternary Bonsai 2.5 27B, in a digital and in an analogue version, with resident
  and with swapped weights and with 3D stacking: cells, area, reads, readers, clock power, memory traffic, tokens per
  second, energy per token; against Part III's lane and against published speeds of the model on graphics processors.
- **Q-E.** What real parts would have to do (reader, switched 1-THz burst, held gate levels, drivers, tiers) against
  what is published.
- **Q-F.** What the errors of each version do in a ternary network: damage, random seeds, error correction.

No text of Part VIII is written in this round.

## 1. The model of the two codes

The model of Part VII's round 3, unchanged (`..\part7\model3\PLAN3.md`, section 1 with its
amendments A1 to A8, and `..\..\part7\model2\PLAN2.md`, section 1): graphene's own drift law (law G); every edge 10 nm
wide; the side contact with exchange (kappa = 0.45); thermal noise at 353 K smoothed with 15 nm; friction times 0.85 ps
(tau = 3.4359 units) and 0.40 ps (tau = 1.6169); slot of 58.58 units = 14.49 ps with Part VI's window and switching
edge; the limits for fluid speed and lowest density of plan 2's rule 1.6 (reported, not used for a choice; a lost row
is reported). The arm is **A85S**, the strip-read arm of the drawings (PLAN3, 1.4), at its nominal clocks **0.260
(0.85 ps) and 0.375 (0.40 ps)**. The read end is **42.864** units for every set; every row also stores the output at
38.864 and 46.864. Each code starts from its programs of round 3 (`..\..\part7\model3\first`, `...\second`; read
REPORT.md, REPORT_C2.md and HANDOVER3.md there first) and copies what it needs into its own folder.

New in this round:

### 1.1 The clock factor of a slot (the input)

In slot k the clock voltage of an arm is its nominal burst times a real factor g[k]: g = 1 is the burst of Part VII,
g = 0 no burst, g = -1 the burst with the opposite sign, |g| below 1 a smaller burst. The window and the edges of the
burst are unchanged. g may change from slot to slot.

### 1.2 Arm kinds, level sets, the cell

- **Kind P**: clock electrodes TL = -1, TR = +1 (the arm of Part VII). **Kind N**: TL = +1, TR = -1 (clock halves
  exchanged). Both are run as they are; that N gives minus the output of P is a test, not an assumption.
- **Level sets**: H = Part VII's bit 1 (inner S gate +1.00, both outer S gates +0.20); L = bit 0 (inner -0.20, outer
  +1.00). Levels change between slots with the plan's edge, as bits do in Part VII.
- **Cell j**: one arm P_j and one arm N_j with the same g_j[k]. Its weight t (a trit): t = +1: P at H, N at L;
  t = -1: P at L, N at H; t = 0: both at H ("zero-high") or both at L ("zero-low"). In a row the zero cells alternate
  in the order in which they occur: the first is zero-high, the next zero-low, and so on. The cell's output is
  z_j[k] = y_Pj[k] + y_Nj[k], with y the output of PLAN3, 1.4 (the odd part of the two strip reads, as a phasor over
  the read period), taken in the same way for both kinds.

### 1.3 The row and its read

A row is K cells on one strip pair, each on its own clock line: Z[k] = sum over its cells of z_j[k]. Arms do not act
on each other in the model, so a code may run every arm row alone and add afterwards; no arm row is used twice inside
one read.

- **Step and axis**, from the noise-free tuning rows of a set. For each of the four arm states X = PH, PL, NH, NL:
  a_X = the mean of y[k] / g[k] over the counted slots with |g[k]| = 1 of all noise-free tuning rows in that state.
  S = ( (a_PH + a_NL) - (a_PL + a_NH) ) / 2;  theta = arg S;  s = |S| (the step).  The read of a row in steps:
  **v[k] = Re( Z[k] exp(-i theta) ) / s**, and the part across the axis w[k] = Im( Z[k] exp(-i theta) ) / s.
  Reported beside them: the zeros o_H = (a_PH + a_NH) exp(-i theta) / s and o_L = (a_PL + a_NL) exp(-i theta) / s
  (along and across), and the largest |y| in slots with g = 0.
- **The count** c[k] = sum over the row's cells of t_j q_j[k], where q is the value the input stands for: q = b
  (0 or 1) with bursts on or off, q = 2b - 1 with the sign of the burst.
- **Decoding.** Plain: the decoded count is the integer nearest to v (halves go up). Parity (sign input only): with
  n = the number of cells of the row whose trit is not zero in that slot, the decoded count is the integer of the
  parity of n nearest to v: c_dec = n - 2 round( (n - v) / 2 ). A read is wrong if the decoded count is not c.
- **Spread and F.** For each K: spread_K = root mean square of ( v with noise - v of the same read without noise )
  over all counted reads of the tuning groups with noise. F_plain = 0.5 / spread_K; F_parity = 1.0 / spread_K.
  Also, over the test reads: mean, root mean square and largest size of v - c, and "lowest right": the smallest
  distance of a rightly decoded v from its nearest threshold, in units of half the distance between valid counts.
- **Nothing is fitted to rows with noise.** theta and s are frozen from the noise-free tuning rows before a test row
  is read.

### 1.4 An arm of another length (unequal arms)

An arm with error eps has every length along the arm times (1 + eps): sheet, S gates, gaps, side contact, clock
halves, slit and strip. Edge widths (10 nm), the noise's 15 nm, the width of the sheet and all levels are unchanged.
It has its own rest state. Its output is read with the theta and s of the nominal arms.

## 2. Sets of the two codes

Both friction times, arm A85S at its nominal clocks. An **arm row** has 17 slots; slot 0 is not counted (g[0] = +1, the
levels of slot 1), 16 are counted. A **group** is the 32 arm rows of 16 cells (cells 1 to 16, each with P and N).
Trits are drawn uniformly from -1, 0, +1, input bits uniformly from 0 and 1, independently per cell and slot; each
code uses its own generator and writes the generator and its seed formula into its notes before the first row.
**Reads of K cells** are formed from groups without using an arm row twice: K = 16: one group; K = 8, 4, 2, 1: the
group cut into runs of K neighbouring cells; K = 32: groups 2m-1 and 2m joined; K = 64: groups 4m-3 to 4m joined.

**Sizes.** Each set has a base size, which is run first for all sets, and a full size. The full size is run only
after every base set is done and stored, set by set in the order of priority, and only where a set's full size takes
less than about 40 minutes (measure the time per arm row first and write it into the notes). A code says in its
report which size each set has. Tuning groups: the noise-free groups and the same groups (same trits and inputs)
with noise at scale 1.

| set | what | tuning groups (noise-free + with noise) | test groups, base | test groups, full |
|---|---|---|---|---|
| T0 | systematic checks without noise (2.1) | - | - | - |
| R-SG-85, R-SG-40 | resident weights, sign input | 4 + 4 | 16 at scale 1, 8 at scale 2 | 64 at scale 1, 32 at scale 2 |
| R-OO-85, R-OO-40 | resident weights, bursts on or off | 4 + 4 | 16 at scale 1, 8 at scale 2 | 64 at scale 1, 32 at scale 2 |
| U-85, U-40 | unequal arms (2.3) | tables | 8 at scale 1 | 32 at scale 1 |
| S-SG-85, S-SG-40 | swapped weights, sign input (2.4) | 2 + 2 | 8 at scale 1, 4 at scale 2 | 32 at scale 1, 16 at scale 2 |
| B2-SG-85, B2-SG-40 | two bits per slot, signed sizes (2.5) | 2 + 2 | 8 at scale 1 | 32 at scale 1 |
| B2-OO-85, B2-OO-40 | two bits per slot, sizes from zero (2.5) | 2 + 2 | 4 at scale 1 | 16 at scale 1 |
| A8-85, A8-40 | one slot per activation, not rounded (2.6) | - | 4 at scale 1 and the same 4 without noise | 16 |

Priority: T0, R-SG, R-OO, U, S-SG, B2-SG, A8, B2-OO. "Scale 2" is twice the thermal noise.

A set **works at K** if no read of K cells is wrong without noise and none at noise scale 1 in its test groups, and
no row is lost: with the plain decoding for bursts on or off, with the parity decoding for the sign input (the plain
decoding of the sign sets is counted and reported too).

### 2.1 T0, without noise

Single arms P and N, both friction times.
(a) **Mirror test**: N against P at H and at L, held, g = +1: the largest |y_N + y_P| over three counted slots, in
steps. (b) **Histories**: all eight histories of three slots of g over {0, 1} and all eight over {-1, +1}, at H and at
L held: the largest difference of the third slot's y from the held value of the same g (for g = 0: from zero), in
steps. (c) **A weight that changes**: a cell whose trit changes between two slots, for all nine pairs of trits (zero
cells zero-high and zero-low), g = +1 and g = -1: the largest difference of the first slot after the change from the
held value, along and across, in steps. (d) **The table of clock sizes**: a +1 cell held, g = 0, 0.05 ... 1.00
(21 sizes): u(g) = v and w(g); and the same sizes changing at random from slot to slot (one row of 17 slots): the
largest difference from the held table. (e) **The weight on the inner S gate alone**: both outer S gates of both arms
held at one level (+0.20, +0.60, +1.00) and only the inner gates at -0.20 or +1.00: the step as a fraction of s, its
angle against theta, and the zeros.

### 2.2 R sets, resident weights

The trits of a group are drawn once and held for the whole row (levels never change after slot 0). Inputs change in
every slot. R-SG: g = 2b - 1. R-OO: g = b. Counts for K = 1, 2, 4, 8, 16, 32, 64 (K = 32 and 64 only where the test
groups allow at least 64 reads). For K = 1 with bursts on or off the three values -1, 0, +1 and their two thresholds
are Part II's read with two comparators: its wrong symbols are the wrong reads of K = 1.

### 2.3 U, unequal arms

(a) **Table** (noise-free, held, third counted slot): arms with eps = -0.02, -0.01, 0, +0.01, +0.02, kinds P and N,
levels H and L, g = +1 and -1 (40 held outputs per friction time), with the largest speed and lowest density of each.
From them, for every pair (eps_P, eps_N) and every trit: the cell's v and w against the nominal cell.
(b) **Trim** (noise-free): for eps_P = -0.02, -0.01, +0.01, +0.02 with eps_N = 0: the shift d of the inner S gate
level of arm P, within -0.25 to +0.25, that makes v of the zero cell zero (zero-high: P at H with its inner gate at
+1.00 + d; zero-low: P at L with its inner gate at -0.20 + d); the w that is left; speed and density there; and the
v of the +1 and -1 cells made with the trimmed arm. "No zero within the range" is a result.
(c) **Counted rows** (U-85, U-40): resident weights, sign input; every arm draws its eps independently from
-0.02, -0.01, 0, +0.01, +0.02 with probabilities 1/16, 4/16, 6/16, 4/16, 1/16 (standard deviation 1.0 %); no trim;
theta and s from the R-SG set of the same friction time. Test groups at noise scale 1, and for the same groups the
noise-free read built from the table of (a). Counted for K = 1 to 16 (and 32 in the full size): wrong reads, plain
and parity, with noise and without; mean and root mean square of v - c.

### 2.4 S-SG, swapped weights

As R-SG, but every cell gets a new trit in every slot; the levels change between slots with the plan's edge. Zero
cells: zero-high if (cell number + slot number) is even, zero-low if odd. theta and s from its own noise-free tuning
rows. n of the parity rule is that of the slot.

### 2.5 B2, two bits per input and slot

From the table of 2.1 (d), frozen with its hash and time before any B2 row: g_1 with u(g_1) = 1/3 and g_2 with
u(g_2) = 2/3 (monotone interpolation). Resident weights. theta and s from the R sets.
**B2-SG**: a digit d from -3, -1, +1, +3 (uniform); g = sign(d) g_1 for |d| = 1 and sign(d) for |d| = 3. The count is
c = sum t_j d_j in thirds of a step; decoding of 3v: plain = the nearest integer, parity = the nearest integer of the
parity of n. **B2-OO**: d from 0, 1, 2, 3; g = 0, g_1, g_2, 1; plain decoding of 3v.
Spread and F as in 1.3 in units of a third of a step (F_plain = 0.5 / spread of 3v; F_parity = 1.0 / spread of 3v).
Counts for K = 1, 2, 4, 8, 16. Also reported: what the same rows give without the table (g = |d| / 3), by arithmetic
from the table.

### 2.6 A8, one slot per activation, read without rounding

Resident weights. Each input is x = (2a - 255) / 255 with a uniform in 0 to 255; g = sign(x) G(|x|), where G is the
inverse of u of 2.1 (d) (frozen as in 2.5). The read is not rounded: e = v - sum t_j x_j. Reported for K = 16 and for
K = 64 (four groups joined), with noise and without: root mean square of e in steps, and 10 log10 of the mean square
of sum t_j x_j over the mean square of e.

### 2.7 Tests of each code, before any counted row

(i) With g = 1 in every slot and kind P the new program gives the stored arm rows of round 3's set HS (both friction
times, one noise-free row and, where the generator allows it, one row with noise) to the stored digits; if the rows
with noise cannot be repeated (for example because they were drawn on the graphics card), say so and compare their
spread. (ii) The mirror test of 2.1 (a). (iii) Step and grid: the step s on the code's coarse and fine grid.
(iv) A read made by the driver's reader from two arm rows by hand. Failed tests are reported as failed.

## 3. Lanes of the two codes, and the recounts

- **first** (`first\`) and **second** (`second\`): Part VII's first and second code. Each in two sittings: the first
  builds 1.1 to 1.4, runs the tests of 2.7, T0 and the R sets (base size) and writes `REPORT.md` and
  `result8_<code>.json` in a first form; the second takes the folder over and runs U, S-SG, B2 and A8 (base), then
  the full sizes by the rule of Section 2, and writes the final report. Before the first counted row of a sitting,
  read Section 11 (Amendments) of this plan again: it may have changed.
- **Blindness.** The two codes never open each other's folders, the recount folders, `design\`, `arch\`, `physics\`,
  `err\`, `check\`, or the cloud folder. All they need is in this plan and in Part VII's folders.
- **Rows.** Every arm row is stored with: set, group, cell, kind, eps, the level set (or trit) and g of every slot,
  seed, noise scale, y of every slot at the three read ends, largest speed and lowest density, and whether it was
  lost. `ROWS8.md` says where the rows are and how a file is laid out.
- **Recounts** (`recount_first\`, `recount_second\`), after a code's second sitting: every count of the code again
  from its stored arm rows, with a reader written from this plan alone, before the driver's reader and results are
  opened (store the recount with its hash and time first); check of the rows against the plan (trits, inputs, seeds,
  zero cells, parity); a sample of at least 100 arm rows run again with the code's engine.

## 4. Lane design (`design\`): one program

The design program of Part VII (`..\..\part7\model3\design`: `core.py`, `core2.py`, `core3.py`, `leap.py`, `lin2.py`
and its REPORT.md) and the cloud task's programs on it (`..\cloud\part8-cloud-model\model`). Label of everything:
in-model, one program (the design program).

1. **Predictions first.** `design\predictions8.json`, stored with its time and SHA-256 within about 90 minutes and
   in any case before a counted result of either code exists (you do not open the codes' folders; the time shows it):
   for every set of Section 2 the step, the axis, the zeros, F for each K, and the expected number of wrong reads in
   the base and in the full size; the table of 2.1 (d) with g_1 and g_2; the table and the trims of 2.3; the A8 ratio.
2. **Check of the cloud record.** Run copies of the cloud task's fluid programs here (`t0_check`, `s1_free` with
   `s1_read`, `s1b_trim`, `s2_noise` with `s2_read`, `s3_sign`) and list for every number of its results 1 to 6
   whether this computer reproduces it. Its noise test drew rows of K cells 4,000 times from a pool of 240 noisy arm
   histories: say what that means for its counts, and give F from rows with independent noise.
3. **The design questions** (each with numbers and with what it costs):
   (a) F against K for K = 1 to 128 from rows with independent noise, plain and parity.
   (b) The slot. With resident weights no gate level changes, so the slot need not hold Part VII's 1.5-ps edge: how
   short can the burst and the slot be (for example slots of 6, 8, 10, 12 and 14.49 ps) before the step, F or the
   history error of 2.1 (b) get worse, and what a longer read gives (a read over 2, 4 and 8 carrier periods in a
   longer burst: F against the read time). A clock that stays on, with only its sign set by the data.
   (c) The weight on the inner S gate alone: step, F, and the best held level of the outer gates.
   (d) How exact things must be: the read error of a cell and of a row of 16 per unit of error of a held level
   (inner and outer S gate, per 0.01 of level and per mV), of the clock size on one line (1 to 3 %), of the reference
   phase, of the width of an arm (1 to 2 %), of the length (2.3); for unequal arms the root mean square error of a row
   for standard deviations of 0.5, 1 and 2 %, without trim and with the trim of 2.3 (b) applied to the longer arm.
   (e) Input codes side by side at equal error: on or off, sign, two bits per slot (2.5), one slot per activation
   (2.6): multiply-accumulate bits per read and per slot.
   (f) Part II's read with two thresholds and three symbols on a row of K cells (the sign of the count with a dead
   zone): what it keeps of the count for K = 1 to 128, and for which use it would do.
   (g) A row of 128 cells (one weight group of the language model): F, and what rows of 16 with their counts added
   outside give instead.
4. `design\design_choice8.json`: the unit that the numbers point to (K, input code, slot, weight on which gates,
   trim or not), with its numbers and with each choice marked as a result or as a judgement.

Threads: 3. The design lane may open the cloud folder and Part VII's folders, not the two codes' folders.

## 5. Lane physics (`physics\`, after the design lane; web reading allowed for published devices only)

Part VII's kinetic program and field calculation (`..\..\part7\model2\physics`, `..\..\part7\model3\physics`; read
their REPORT.md first) and the cloud task's `kin_gate.py`, `k0_check.py`, `k1_read.py`, `k2_row.py`. Labels: kinetic
check (one program), field calculation, arithmetic on published devices (with each reference: authors, journal or
conference, year, what was measured, at which temperature; say where only an abstract was read).

- **P1. Check of the cloud record:** its kinetic results 1, 7 and 9, here with SciPy's own routines.
- **P2. The hot cell:** step, phase and power of the cell as to be built (lengths times 0.76) for bursts on or off and
  for the sign input; the heat left from slot to slot; the arms' own noise for hot arms (Part VII gave 24 and 16 for
  two hot arms by arithmetic: say how, and whether a kinetic run with noise is within reach here).
- **P3. The row on real strips and its reader.** For K = 1, 2, 4, 8, 16, 32 cells on one strip pair with a reader's
  capacitance: millivolts per count, what the exchanged clock halves do to the clock that a strip picks up directly
  and to the slow step of Part VII's Section 4.5 (field calculation), and how the scale depends on the data. Then the
  reader: with published mixers, amplifiers, comparators and converters, how many levels can be told apart in one
  slot of 14.49 ps, and how that number grows when one read may take longer (10 times, 100 times, 10^4 times), with
  the energy per read; set against the arms' own noise and against what the clock costs in that time. One table:
  K against read time, with the errors per read and the energy per count.
- **P4. The input.** A 1-THz burst on each clock line that data switch on or off, or turn in sign, in every slot:
  what published sources, switches, modulators and mixers at 0.3 to 1 THz give (rate, power, loss), how many cells
  one source feeds, what a line of 16 cells and a matrix 5 mm wide lose, and what a clock that stays on would change.
- **P5. Holding a weight.** The charge that tells the levels apart, the leak through 5 nm of hBN at the gate
  voltages of Part VII's Table 4 (published tunnelling data), and what could hold a level for seconds, hours or years
  (a capacitor with an access transistor, a latch, a floating gate, a ferroelectric gate): how exact the level stays
  against what lane design's 3 (d) asks, the area and the energy to write.
- **P6. Swapped weights.** Drivers that set an inner S gate by 459 mV from data, at the rate that a unit needs
  (a weight serves the 8 slots of one activation), against published drivers; the stream of weights per unit.
- **P7. Tiers.** What published 3D integration gives (pitch of vertical connections, thickness of a tier, heat
  through a stack) against what a stack of tiers of this unit needs: lines per edge of a tier, the hop from the row
  ends of one tier to the clock lines of the next, heat at the duty cycle of each version. And passing the wave itself
  from tier to tier without electronics: the voltage a strip gives against the voltage a gate half needs (field
  calculation; the cloud task found a missing factor of 10 to 21).
- **P8.** `physics\outer_components8.json`: one table of the parts around a unit (what each must do, what is
  published, will do or not), in the form of Part VII's Table 15.

Threads: 3. The physics lane may open the design lane's folder, not the two codes' folders.

## 6. Lane arch (`arch\`): the machine, as design arithmetic

Sources: Part III as text and its package (`..\fable-model-ternary`:
`digital_lane_bonsai.py`, `ternary_qmac_design.py`, `variants.py` and their outputs), the whitepaper's text
(`..\thirdparty`), Part VII's manuscript (Sections 3, 7 to 12), the cloud task's `scripts\counts.py`, `u1_unit.py` and
their outputs (to be checked, not copied as results). Programs of your own (numpy, PY_VENV). Label: design
arithmetic (one program); published work; external (Part III, with its section).

1. **The workload.** What one decoded token of Ternary Bonsai 2.5 27B asks: the matrices and their sizes, ternary
   multiply-accumulates, weight groups of 128 with their scales, the Hadamard basis, the form of the activations
   (stated or assumed; Part III assumed blocks of 32 values of 8 bits), what stays with a host (attention against the
   KV cache, the recurrent state, norms, the output head and sampler), what the multi-token head changes. Check every
   number of Part III's that you use at Part III's text and program, and say what the whitepaper does and does not
   state for 2.5. The author's sentence "the input data consists of prompts, KV cache, and similar data": say what
   that data is in numbers per token and per context length (4 k, 32 k, 262 k tokens), and whether products of
   activations with cached keys and values could run on units whose gates hold the cached values (how many levels a
   gate would have to hold, and what Section 2.5 and 2.6 say about such levels).
2. **The unit's arithmetic, bit-exact.** A program that computes dot products of the model's shape through the unit:
   bit planes of 8-bit activations, rows of K cells, counts, the sum over planes, the group scale. Versions:
   **D1** = the digital version, every read has three levels (K = 1; the adding is done by logic outside the arms);
   **D16** = counts of K = 16 read exactly (33 levels; with the sign input and parity, 17 valid levels two steps
   apart); **A2** = two bits per slot; **A8** = one slot per activation, not rounded. With read errors put in from an
   error model (wrong counts at a rate; or a normal error of a given size in steps; fixed offsets per cell): the
   error of the dot product in dB against Part III's pass line (the error that 8-bit activation blocks already add).
   Deliver early `arch\error_model.json` for lane err: for each version what one wrong read does to a group sum (the
   weights 2^m and how often), the rate or the size of error from the cloud record's F (to be replaced by the codes'
   when they exist), and the bound that the lane tolerates.
3. **Resident, swapped, and in between.** For each: cells, arms, held gate nodes, sheet area (alone and with the
   drawing's gaps), rows and readers, reads per token, clock energy per token, the 1-THz power while a matrix runs,
   memory traffic per token at 4 k, 32 k and 262 k of context, tokens per second and what bounds them, energy per
   token with (i) an ideal reader and (ii) Part VII's stage of published parts. "In between": a set of weights stays
   in the units while several tokens or several sequences pass.
4. **3D stacking and the zigzag.** Tiers, cells and area per tier, the quarter turn, where readers and burst
   switches sit, lines per edge, what moves along the zigzag per token, what stacking saves and what it does not; the
   swapped version with memory stacked on the units; all with their sources.
5. **The comparison** in one table: Part III's lane (its own numbers, external), the units of this Part (resident and
   swapped; digital and analogue), and the published speeds of the model on graphics processors (whitepaper, with the
   page), each with its label. If the numbers say that the unit is worse, the table says so.

Threads: 2. The arch lane may open the cloud folder, `design\` and `physics\` when they exist, not the two codes'.

## 7. Lane err (`err\`, after arch): what the errors do

The 27-billion-parameter model cannot be run with injected errors here and its weights were not downloaded. The test
uses a small ternary network trained on this computer. Label: a small ternary network (one program, checked by a
second). **Said in every table and sentence:** this is a small network trained on the series' own papers, not the
language model of the request; what holds for it need not hold for 27 billion parameters, and the whitepaper remarks
that agentic work is the least forgiving of a wrong step.

- **Text:** the published Parts of the series as plain text (`..\part6\sources\parts\`: the
  Introduction and Parts I to IV as .txt, Part V as .md; Part VI `..\..\part6\manuscript\part6.md`; Part VII
  `..\..\part7\manuscript\part7.md`), bytes as tokens. The last tenth of each Part is held out.
- **Network:** a decoder-only transformer with RMSNorm, with **all weight matrices of the attention and MLP layers
  ternary** in groups of 128 with one scale each (trained with the straight-through method) and the inputs of every
  ternary matrix as **8-bit values in blocks of 32 with one scale per block** in the forward pass that is tested.
  Size: what trains in at most 90 minutes on this computer (on the card, about 6 blocks of width 256, context 256; on
  the processor with 3 threads a smaller one, for example 4 blocks of width 192; say what you took and why). A
  full-precision network of the same shape as reference. Seeds written down; trained weights stored packed (the
  folder that may be published stays under 3 MB).
- **Where errors go in:** at the reads of the unit, with lane arch's `error_model.json`: (D) a wrong count in one
  read of one bit plane, at a rate p per read (sweep 10^-9 to 10^-1, with the cases of the codes marked); (A) a
  normal error on each read that is not rounded, given as a ratio in dB (sweep 5 to 50 dB) and as the cases of
  Sections 2.5 and 2.6; (U) fixed errors per cell (unequal arms), the same in every read.
- **D1. Damage.** KL divergence from the clean network's output distribution, the share of positions with the same
  top token, the loss on held-out text, against the size of the error; how errors add from layer to layer; after how
  many tokens a greedy run with errors leaves the clean one. Beside the whitepaper's yardsticks for harmless
  numerical differences (mean KL of 5 x 10^-5 to 4 x 10^-4, the same top token at 99.3 % of positions) and Part III's
  pass line.
- **D2. Random seeds.** (a) If only the last read is noisy and the largest output is taken: how close is the
  distribution over tokens to sampling at a temperature (normal noise against the Gumbel noise that would make it
  exact), with and without top-k 20 and top-p 0.95; which noise size stands for temperature 1.0, and whether the unit
  can set it (clock size, cells per read, read time). (b) Is noise inside the network the same as a temperature?
  Fit the best temperature and report what is left. (c) What a seed gives and noise does not: the same output again.
- **D3. Error correction.** (a) The parity of a count as a code: what the sign input with parity corrects and what it
  only detects, and a read repeated when a detected error occurs. (b) Averaging K reads and a majority of three
  (Part VII has the gate): gain and price. (c) Does the network itself damp the errors? (d) Does training with the
  errors switched on win the loss back? (e) Is there anything the errors improve (for example loops of repeated text
  under greedy decoding)? Say plainly if the answer is that noise corrects nothing by itself.
- Every number with its spread over at least 20 draws of the errors and at least 200 held-out positions.

Threads: 3; the card through the lock if rule 14 of the rules finds it back.

## 8. Lane check (`check\`, after err)

Independent check of lanes arch and err with programs of its own, written before theirs are opened: (1) the workload
counts and the unit's arithmetic for one bit-exact dot product in each version; the budgets (area, reads, energy,
traffic, tokens per second) from the sources; (2) the small network's forward pass with injected errors rebuilt
without lane err's code (from its stored weights, in numpy or in another form), and a sample of its numbers of each
kind; (3) a critique: what the arithmetic leaves out, what is said more strongly than its source, which label is
wrong, what a reader of Part III and of the whitepaper would object to, whether the answers on random seeds and
error correction are supported as worded. Findings in `check\findings.json` (id, severity, where, what, source,
proposal). Threads: 2.

## 9. Labels and limits that must reach the paper

- "In-model, two codes" only for what both codes ran and a recount confirmed. The design program, the kinetic
  program, the field calculation, the arithmetic and the small network are each named as what they are.
- In the two codes the arms are equal unless a set says otherwise, they do not act on each other, the strip adds
  exactly, the reference phase and the thresholds are exact numbers, the clock factor is an exact number, and the
  reader has no noise. Every count is a count of the model with these assumptions.
- A zero in N reads bounds the rate at about 3 / N (95 %). F is the measure of room; a rate from F is a Gaussian
  estimate and is called so.
- Nothing is built. The 27-billion-parameter model was not run and its weights were not downloaded.
- No statement that the unit makes the model faster, smaller or cheaper unless the numbers show it.
- Part VII's strongest objection holds here too and is said: the electronics that read every row and switch every
  clock line could do the arithmetic themselves.

## 10. Expectations of the orchestrating session (written 27 December 2026, 03:40 JST, before any run here; hypotheses)

The cloud record's design-program numbers (its results 2 to 6) are the design program's predictions for the two
codes; they were fixed before any run here by the hash of the zip file in Section 0.

1. Both codes give the step within 3 % of 0.578; 0.570 (0.85 ps) and 0.400; 0.396 (0.40 ps), the two codes' steps of
   Part VII for the strip-read half adder; N gives minus P to rounding; histories and weight changes leave less than
   0.005 steps.
2. F_plain of a row falls as one over the root of K: about 34 and 24 for K = 1, 8.1 and 5.8 for K = 16 (0.85 and
   0.40 ps), within 10 %. No wrong read at K = 16 at thermal noise in the base or full size, plain or parity. At twice
   the noise and 0.40 ps a few plain reads of K = 16 are wrong (about 4 of 1,000), none with parity. K = 64 fails with
   the plain decoding at 0.40 ps.
3. Unequal arms with a standard deviation of 1 % put a fixed error of about 0.15 to 0.2 steps (root mean square) on
   a row of 16, two to three times the thermal spread. The plain decoding then misreads about 1 to 2 % of the rows;
   the parity decoding misreads none in these sizes.
4. Swapped weights count as resident ones.
5. Two bits per slot: with signed sizes and parity a row of 16 has an F of about 5.4 and 3.9 and no wrong read in
   the base size; with sizes from zero a row of 16 fails (F about 2.7 and 1.9) and a row of 4 works at 0.85 ps.
6. One slot per activation: a row of 16 keeps about 27 to 30 dB for uniform inputs, far below the 42.5 dB of
   Part III's pass line.
7. With published parts a reader tells three levels in a slot, so only K = 1 can be read at 69 GHz; a row of 16 needs
   a read at least a hundred times longer or a reader that is not published. The switched 1-THz burst is not
   published at this rate.
8. The machine: resident weights take the 5.67 GB per token out of the memory traffic and need about 200 to 270 cm2
   of sheet, 5 x 10^10 held gate nodes and a reader within reach of every row; the swapped version is small and is
   bound by memory as Part III's lane was. With published electronics for the reads the energy per token is not
   below that of a graphics processor.
9. In the small network: wrong counts at the rates of the model's F change nothing measurable; errors of 20 to 30 dB
   change the top token at several per cent of positions; a noisy last read is close to, but not equal to, sampling
   at a temperature; noise inside the network is not a temperature; parity is a real code; noise corrects nothing by
   itself.

## 11. Amendments

**A0, 27 December 2026, 03:32 JST (a correction of times; nothing else changes).** Two times in this plan were
written without a look at the computer's clock and are wrong: "from 03:25 JST" in the header and "03:40 JST" in the
heading of Section 10. By the clock: this file was stored at 03:27:11 with every section as it stands, the file of
numbers at 03:28:00, and the four chains of subagents were launched at 03:29:59 and 03:30:00. So the expectations of
Section 10 were written at about 03:26, before any subagent of this round existed. SHA-256 of this file as launched:
A3E82F38C8DAC2C3CCC75D07E46CC8CEA7E6AFCF2166BB4595769D55E9EB61F8.

**A1, 27 December 2026, 08:10 JST (the graphics card is back; full sizes on the card).**
Until this morning Windows refused to load the CUDA library of PY_VENV's PyTorch, and every run of this round was made
on the processor (rule 14 of RULES8.md, which now says the same as this amendment). The author then changed a Windows
setting. The orchestrating session tested at 08:07 JST: `import torch` works in PY_VENV, `torch.cuda.is_available()`
is True, and a matrix product on the NVIDIA graphics processor is right. The author's words on it: [the author asked that what
had been run in a small size on the processor be tried on the graphics card]. The orchestrating session reads this as: what was run in a small size because only the
processor was there is now run in its full size on the card. For every sitting that starts after this amendment, and
for every running sitting that reads it:

1. Test the card before your next large batch (rule 14). If it is there, run your remaining rows on it, through the
   lock of rule 15 (`common\with_gpu.py`; one job of a lane at a time, at most about 8 minutes each, so that all
   lanes get their turns). Put many arm rows into one job: the card is slow for a few rows and fast for thousands.
2. Rows that are stored stay as they are and are not run again. The frozen tuning of a set (step, axis, zeros,
   spread) stays the one that was frozen from its tuning groups.
3. The rule of Section 2, "Sizes", that a full size is run only where it takes less than about 40 minutes on the
   processor, is replaced by: **the full size of every set is run on the card**, set by set in the order of
   priority, after every base set is done and stored. If the full size of one set would take more than about one
   hour of the card, say so in the notes and run as many whole groups as one hour gives.
4. Before its first counted row an engine on the card passes test (i) of Section 2.7 on the card, and it runs again
   at least eight noise-free arm rows that the lane's processor engine has stored (both kinds, a clock factor other
   than 1, a length error if the lane has such rows). Report the largest difference in steps and the number format
   of the card's engine (64 or 32 bit). No pass limit is set here; a difference above 1e-6 steps is explained or
   the engine is not used.
5. Rows with noise from the card have other random numbers than rows from the processor. A set may hold rows of
   both engines if every stored row names its engine, generator and seed, if no seed is used twice in a set, and if
   the report gives the spread of v - c (K = 1 and K = 16, noise scale 1) for each engine's test rows side by side
   with their chance errors. Counts are given per engine and together.
6. The recounts cover all rows of both engines. Their sample of at least 100 arm rows run again is taken from both
   engines' rows, each with its own engine.
7. Further sittings on the card for lanes that are already finished (the design program's rows that are fewer than
   the base size, and the like) are started by the orchestrating session. They are not a task of a running sitting.

Nothing else changes: the sets, the read rules, the order of priority, the blindness, the labels.

**A1a, 27 December 2026, 08:15 JST (how long a job may hold the card).** Items 1 and 3 of A1 and rule 15 name about 8
minutes for one job on the card. That stays the rule wherever a job can be cut into shorter pieces. A job that
cannot be cut (a batch of arm rows runs from slot 0 to slot 16 in one go) may hold the card for up to about 25
minutes, if it then carries as many arm rows as the card's memory allows. Write the measured time of each kind of job
into the notes. Also for the record: the second code's first sitting ran on the processor from 03:30 to 08:11 JST
(78 jobs of 32 arm rows stored, about 15 s per arm row), was stopped by the orchestrating session at 08:11 and started
again at 08:13 with the card; the first code's second sitting was left to run on the processor, where it needs about
1.1 s per arm row.

**A1b, 27 December 2026, 10:32 JST (the card sittings of item 7 of A1, for the record).** Two finished lanes got a
second sitting on the card, each by a new subagent that takes the lane's folder over and writes only files named
`g_*`, `notes_g.md` and `REPORT_G.md` there (launcher `round1b_main.js`): **design, second sitting** (started 10:23):
the row program on the card; the plan's sets in full size with the design program's own rows; all errors of the
budget drawn at once; the chosen unit as a whole; reads of 64 and 128 cells far out in the tail; one slot per
activation with long reads that are run and not extrapolated; noise on the fine grid; the three cloud noise runs that
were not repeated. **err, second sitting** (started 10:27): the first sitting's network through an engine on the card;
the 45 of its 196 cases that it never reached; two larger ternary networks of the same kind (the plan's Section 7
had named about 6 blocks of width 256 for the card) with the main measurements on each; training with the errors
switched on from the first step. The predictions of the design program (stored 04:16:46) stay as they are.

**A2, 27 December 2026, 10:32 JST (a second sitting of lane arch, after lane check).** Lane arch finished at 04:42,
before either code had a count, before the physics check and before the error test. Its error model rests on the
cloud record's F, its hot-arm numbers on an assumed F of 12 and 8 for a row of 16, and its rows are points on their
strips. Since then: both codes have counted (the second in full size on the card); the physics check found that a
row of 16 is no point at 1 THz and needs a tap for every 4 to 7 cells, that Part VII's mixer and amplifier read one
cell in one slot and need 21 to 139 slots for a row of 16, that the best published 1-THz source turns 0.2 % of its
supply into waves, and that a hot cell has an F of 18 and 12. So lane arch gets a second sitting, in a folder of its
own (`arch2\`), started by the orchestrating session when lane check has ended: (1) every finding of lane check that
concerns the machine arithmetic, taken or refused with its reason; (2) the error model again with the two codes'
numbers and the physics check's; (3) the unit as the physics check leaves it (taps, long reads, a slow input, held
weights), with reads, time, energy by part and area per token for each version; (4) what each outer part would
have to reach for the unit to equal a graphics processor, and which of these a law of physics forbids; (5) a
comparison with published chips that hold their weights beside the arithmetic (compute in memory), from the
literature; (6) the tiers again with the physics check's heat and lines. Labels as in Section 6: design arithmetic
(one program), published work, external. Web reading is allowed for published devices and chips only, under the
privacy rules. The first sitting's files stay as they are.

**A1c, 27 December 2026, 12:04 JST (pauses, for the record).** The two card sittings of A1b were stopped by the
orchestrating session at 10:46 JST, about 20 minutes after their start, to keep the account's 5-hour usage window for
the first code's blind recount and for lane check. No process of theirs was left running. Their files (`g_*`, `card\`,
`notes_g.md`) stay; a later subagent takes them over. Shortly after 12:00 JST the author announced that the computer
would be shut down; nothing of the round was running then.

**A2a, 27 December 2026, 12:04 JST (the second sitting of lane arch is on hold).** At about 10:50 JST the author wrote:
[a message on the order of the work: the results of the round were to come first, the runs at work were to end, and the
sitting that was still to come was to wait]. The sitting of A2 was not started and stays on hold
until the author says otherwise. The runs that were going ended by themselves: lane check at 11:34 JST and the first
code's blind recount at 11:59 JST. With them all eleven tasks of the round are complete. The orchestrating session's
comparison of the two codes (`merge\compare8.py`, `COMPARE8.md`) and its summary `RESULT_ROUND1.md` (12:00 JST) were
made before anything else was started.

**A2b, 27 December 2026, 17:00 JST (the second sitting of lane arch is released).** The computer was shut down from
about 12:05 to 16:43 JST. At about 16:58 JST the orchestrating session asked the author again whether the held
sitting should start, and the author answered: [with a yes]. So the sitting of A2 starts now, in its own folder
`arch2\`, as A2 describes it. For the record of the same hour: the two card sittings of A1b were started again at about
16:56 JST by new subagents that take over the files of the stopped ones (the error test's sitting now also takes up
the findings of lane check); two makers of the paper's figures started at 16:57 JST in folders outside `model\` and
were stopped at 17:00 JST, after their set-up tests, to give this sitting a place among the four subagents that work
at once; the maker of the drawings was started again with it.
A list of hashes of the finished lanes' files was written at 16:56 JST (`merge\model8_frozen_files.sha256`).

**A3, 27 December 2026, 17:08 JST (a new lane: Part IV's 2-THz pump in the unit).** The orchestrating session's
summary of the round gave three energy accounts of the electronic read chain (the first sitting of lane arch; the
physics check at the devices and from the supply; the arms' clock alone), and asked the author whether the paper
should give them as they stand. The author released the second sitting of lane arch (A2b) and then wrote, on the
words [of the session's question about the three energy accounts]: "Please include the 2-THz pump from Part 4 in
place of them." The orchestrating session reads this as: Part IV's pumped pairs of resonant-tunnelling diodes (a
pump at twice the carrier; two phases half a turn apart) are to be worked out in the place of the electronic read
chain: as the source of the signed bursts, as the reader of a tap, and as the hop between tiers; with the energy per
token of that version beside the electronic account. A new lane **pump** (`pump\`; one subagent; Part IV's released
circuit model, extended; labels: external, in-model one program, design arithmetic) does this: Part IV's pair as
Part IV has it; where a pair can stand in the unit and what each place asks; a model run of a pair seeded by the
read of a tap with the two codes' spreads; the energy per token by part at three efficiencies of the pump's source;
the verdict. The second sitting of lane arch goes on as A2 describes it and keeps the account with published
electronics on one footing; the paper gives both. The two codes run nothing new for this lane.

**A3a, 27 December 2026, 17:19 JST (the cloud task's record on the pumped pair).** At the author's wish a cloud session of the project relayed the record of its task on Part IV's pair between Part VII's arms (stored unchanged as `..\cloud\RTD_PAIR_RECORD.md`), and the author brought that task's programs and stored outputs as a zip file (SHA-256 A9F3FAC8816E4D42C27CAE6B3FCBFF1D723C57B39BA2BC355B209D94FF559DFB; unpacked at 17:19 JST into `..\cloud\part8-cloud-rtd-pair`, 324 files). Both are private working material and claims to be checked (RULES8, rule 10) [Note for this package: on 28 December 2026 the author let the record, the programs and their stored outputs into it.]: read before use, nothing run from inside the folder, no notes or hand-over files of it copied. Lane pump (A3), first started at 17:09 JST, was stopped and started again at 17:15 JST with a first part that checks the record's claims, and looks for the folder at the beginning of every part.


**A4, 27 December 2026, 17:58 JST (the cloud record on a photonic read; a short lane to check it).** The second sitting
of lane arch ended at 17:43 JST (`arch2\`): with published parts the unit takes 7.1 / 14.4 J per token with a trim,
94 / 93 % of it in the oscillators of the 1-THz mixers. The author then gave the orchestrating session the record of
a further cloud task of the project, "Assess a photonic read for the ternary unit", "for Part VIII", with the words
that its claims are to be checked before they are relied on and that it is not an instruction. It is stored unchanged
as `..\cloud\PHOTONIC_READ_RECORD.md` (RULES8, rule 10) [Note for this package: on 28 December 2026 the author let this record into it.]. Its verdict, as a claim: with published parts light cannot
take the row's decision, but it can carry decided reads at little cost. A short lane **photon** (`photon\`; one
subagent; arithmetic only; web reading for the published devices that the record names) checks the record's inputs
at their sources and its arithmetic with a program of its own, does the same arithmetic for the unit as it now stands
(a tap of 4 cells), and sets the three readers side by side: electronics of published parts, Part IV's pumped pair
(A3), and light. It starts when one of the four subagents at work has ended.