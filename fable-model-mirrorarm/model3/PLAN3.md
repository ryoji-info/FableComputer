# Part VII, model work, round 3: gates on one read, stored state, and Part II's analogue unit on the final arm

Written by the orchestrating session (Claude Fable 5.2) on 24 December 2026, 09:20 JST, before any run of this
round. Nothing of it is published. Numbers of this plan are also in `common\plan3_values.json`. Round 1 is in
`model` (frozen), round 2 in `model2` (its plan
`PLAN2.md`; frozen when its last subagents have ended). This plan builds on both and repeats only what changes.

## Why this round

Round 2 found, in both of Part VI's codes with thermal noise and under graphene's own law: one mirrored arm, **A85**,
works as a half adder at friction times of 0.85 ps and 0.40 ps (no wrong output in 1,024 slots at noise scale 1 or 2;
smaller F of SUM and CARRY about 34 and 24). Its explorers found: no cell of this study amplifies by itself under
graphene's law; a chain of arms keeps its bits when an electrical stage between two arms reads the wave against the
clock, decides, and sets the S gates of the next arm; and such a stage, built from electronics that exist, is slower
than the arm and takes far more power (`..\model2\physics\REPORT.md`, Q6; `..\model2\gain\REPORT.md`, E2 and E3).

So every pass through a stage is dear, and the question of this round is how much one slot of the arm can do before a
stage is needed. The author asked for three things that the model work has not covered yet:

- "Please readjust the Part V components": Part V's NOT, majority gate, AND and OR with a constant bit, the program
  bit, the register cell and the accumulator, in the architecture of Part VII.
- "assess how the analogue computing from Part II can be incorporated into Part VII and evaluate the resulting
  improvement": Part II's unit (two weighted inputs interfere; comparators with staggered thresholds give a thermometer
  code; two bits come out), on the arm.
- "a half-adder model with detailed scale drawings": the model should be the arm that is drawn, with a read that a
  drawing can show.

Questions:

- **K1.** Does one read of several arms give Part V's gates and a full adder in one slot, at thermal noise? How many
  arms can one read take?
- **K2.** Can the S gates hold state? An accumulator a <- a XOR b (Part V, Section 6.2) and a serial adder with a carry
  register, written back by an ideal stage, at thermal noise.
- **K3.** Part II's analogue unit on the arm: a comparator, a weighted sum, the 2-bit ladder on an analogue grid. Counts
  against those of the author's earlier study of pumped phase cells (two sections of its report, which the author
  allowed to be used; the brief names the file), and what the analogue reading adds to one slot.
- **K4.** Does the half adder still work when the read is a strip over the last 60 nm of the arm and the clock gate
  ends before it?

No text of Part VII is written in this round.

## 1. The model

The model of `PLAN2.md`, section 1, unchanged: law G; every edge 10 nm wide; the side contact with exchange
(kappa = 0.45) and with what the exchanged fluid carries; thermal noise smoothed with sigma_n = 15 nm; the read of 1.5;
friction times 0.85 ps (tau = 3.4359) and 0.40 ps (tau = 1.6169); slot, window, switching edge and the order of things
in a slot as in Part VI. Each code uses its program of round 2, stage A, as it is.

**The arm A85** (`..\model2\design\design_choice2.json`): mirror geometry, stack 5/5/5, per half 240 / 60 / 85 nm (inner
S gate, gap, outer S gate), side contact 160 nm long at the middle with 150 ohm um (g_c = 0.5279 for the standard width
W0 = 0.686 um), clock on the two halves of the top gate in antiphase, form V. Bit 0: Si -0.20, SoL = SoR = +1.00.
Bit 1: Si +1.00, SoL = SoR = +0.20. Nominal clock 0.185 at 0.85 ps and 0.255 at 0.40 ps. Every set of this round uses
this arm at its nominal clock unless the set says otherwise. No clock is tuned in this round, except in 2.1.

New in this round:

### 1.1 Several arms on one read (the ladder read)

Arms do not act on each other in the model. A set names its arms i = 1 ... n, each with a width W_i. Arm i gives, in
slot k, the output y_i[k] of plan 2's section 1.5 (the odd part of its two ends) at the read end. The read is

    Z[k] = sum over i of w_i y_i[k],      w_i = W_i / W0

- **Axis.** v[k] = Re( Z[k] exp(-i theta) ). In the noise-free tuning rows every counted slot belongs to a level
  (in the sets of 2.0 to 2.3 the number of arms at bit 1). For neighbouring levels j-1 and j: the gap
  between the largest v of level j-1 and the smallest v of level j; the threshold c_j is its middle and the margin m_j
  half of it. theta is scanned in steps of 0.5 degrees for the largest smallest margin. A margin of zero or less is a
  wrong output without noise.
- **With noise.** theta and all c_j are frozen. The decoded level of a slot is the number of thresholds below its v.
  spread = root mean square of (v with noise - v of the same slot without noise) over all counted slots of the tuning
  rows with noise; F_j = m_j / spread; F of the set is the smallest F_j. A slot is wrong for an output if the output
  computed from its decoded level differs from the output computed from its true level; "wrong level" counts the slots
  whose decoded level is not the true one. "Lowest right": the smallest distance of a right decision from its nearest
  threshold, in units of that threshold's margin.
- **Read end.** One of 38.864, 42.864 and 46.864 (the stage of 2.3 must decide before the edge of the levels, which
  starts at 51.0 units): the one with the largest F on the tuning rows, frozen. The analogue sets (2.4) use 42.864.
- This is Part II's thermometer code. For two equal arms it replaces Part VI's two ports: OR = level at least 1,
  CARRY = level 2, SUM = level 1. Part VI's rule read SUM from the difference of the two arms; a strip across both arms
  gives the sum only.

### 1.2 An arm of another width

Arm i of width W_i: every random term of plan 2's section 1.4 is multiplied by sqrt(W0 / W_i) (noise scale s of a set
times this factor), and its contact has g_c = 0.5279 W0 / W_i (the same contacts at its two edges, 150 ohm um each).
So an arm of another width is not a scaled copy: it has its own rest state and its own answer.

### 1.3 Levels between the bits

A level lambda between 0 and 1 puts every S gate of an arm at its bit-0 value plus lambda times its step to bit 1
(as in `..\model2\design\graded_response.json`). An analogue input x between -1 and +1 is set through a table,
lambda = Lambda_i(x), which belongs to arm i (section 2.4). Levels change between slots with the plan's edge, from any
level to any level.

### 1.4 The strip read (arm A85S)

The arm that is drawn has, over the last 60 nm at each end, a strip in place of the clock gate, at the same height,
held at a fixed potential, and a slit of 10 nm between strip and clock gate. In the model: the stiffness K and the rest
state are unchanged (the strip screens as the gate did); the clock's profile on each half ends 70 nm before the end of
the arm, with the usual 10-nm edge; the read of an end is the mean of (h - h_ref) over the last 60 nm, as a phasor over
the read period, in place of the wall value of 1.5 (no term for the clock's own swing: no clock acts there). The
output is the odd part of the two ends, as before. What the strip sees in volts and with which load is outside the
two codes (`..\model2\physics\REPORT.md`, Q5).

## 2. Sets (stage C)

Arm A85, law G, both friction times, nominal clocks, unless said. Rows of 17 slots with 16 counted, as in round 2
(sets of 2.3: as said there). A **group** is one row for every arm of the set. Tuning: 8 groups without noise and the
same 8 with noise at scale 1. Test: 64 groups = 1,024 counted slots at noise scale 1 and 64 at scale 2, new seeds,
with axis, thresholds and read end frozen from the tuning. Bits are random and independent per arm and slot unless
said; the generator and its seed formula are written into the notes before the first row. A set **works** if no output
is wrong without noise and none at noise scale 1, and no row is lost. Rule 1.6 of plan 2 holds for lost rows; the
limits for speed and density are reported, not used for a choice.

A code may run its arm rows one by one and add them afterwards, because arms do not act on each other. Then every row
is listed, and no arm row is used twice inside one set.

### 2.0 C0, no new run

The ladder read of 1.1 on the stored rows of round 2: A85-G-85 at 0.185 and A40-G-40 at 0.255, tuning and test rows,
noise scales 1 and 2. Margins, F, wrong SUM, CARRY and OR, beside the numbers that Part VI's read gave on the same rows.

### 2.1 C1, the strip read

Two equal arms A85S, the half adder with the ladder read. The design subagent gives three clocks for each friction
time in `design\strip_choice.json` (the largest admissible one is the nominal clock; rule 1.6 of plan 2 for
"admissible"). Tuning at the three clocks, test rows at the nominal one. Sets **HS-85** and **HS-40**.

### 2.2 C2, gates on one read

- **G3-85, G3-40.** Three equal arms a, b, p. Levels 0 to 3. Outputs: MAJ (level at least 2), and as a full adder
  SUM (level 1 or 3) and CARRY (level at least 2). Test rows: (i) random bits, 64 groups per noise scale; (ii) Part V's
  program bit: p is the program, the gate is AND while p = 0 and OR while p = 1 (Part V, Section 6.1). Mode 1: p changes
  every slot, a and b every second slot. Mode 2: p changes every 4 slots, a and b every slot. 32 groups per mode and
  noise scale. Counted apart: the first slot after each change of p.
- **G7-85, G7-40.** Seven equal arms, random bits. Levels 0 to 7; the three bits of the count are the outputs.
  64 groups per noise scale.

### 2.3 C3, stored state

An **ideal stage** closes the loop: at the read end of slot k it takes v[k] of the set, adds a Gaussian number of
standard deviation s_stage times the set's spread, decodes the level with the frozen thresholds, and sets the levels of
the named arm for slot k+1 with the plan's edge. Nothing else of a stage is modelled (no delay, no bandwidth, no
finite output). Tuning rows as in 2.2, without the loop. s_stage = 0 and 1.

- **ACC-85, ACC-40: the accumulator a <- a XOR b** (Part V, Section 6.2). Two equal arms: a is the register, b the
  input. The stage writes SUM (level 1) into a. b follows Part V's fixed sequence of 24 slots in the toggle rows
  (Part V's text, Section 6.2 and Appendix A.9, and its package; if all 24 bits cannot be found there, the sequence
  110100111010001101100101, and say so); hold rows have b = 0 throughout. Rows of 25 slots, 24 counted. Per noise scale
  and s_stage: 32 toggle rows and 16 hold rows, half of them starting with a = 1. Hold of 96 slots: 4 rows per noise
  scale, s_stage = 1. Counted: wrong updates (the bit written differs from the XOR of the bits that the two arms
  really held in that slot), and reads that differ from the ideal sequence.
- **SER-85, SER-40: a serial adder with a carry register.** Three equal arms: a and b carry two words of 8 bits, lowest
  bit first, and c is the carry. The stage writes CARRY (level at least 2) into c; before the first bit of a word it
  writes 0. The sum bit of a slot is SUM (level 1 or 3). A row holds two words. 64 rows = 128 additions per noise scale
  and s_stage. Counted: wrong sum bits, wrong carries written, and wrong words (any of the 8 sum bits or the last carry).

### 2.4 C4, Part II's analogue unit

Part II's unit forms y = sqrt(w) x_A + sqrt(1-w) x_B from two inputs between -1 and +1 and reads it with two
comparators at -T and +T, T = (sqrt(w) + sqrt(1-w)) / 3. Three symbols come out (y below -T, between, above +T); for
x = -1 or +1 and w = 1/2 they are the count of the half adder. Here an input is a level of an arm (1.3), a weight is
the arm's width, and the comparators are thresholds on the ladder read.

- **Widths.** W_A = c sqrt(w) W0 and W_B = c sqrt(1-w) W0 with c = 2 / (sqrt(w) + sqrt(1-w)), so that the two arms
  together are as wide as two standard arms. w = 0.5: both W0. w = 0.7: 1.2088 W0 and 0.7912 W0.
- **The table of each arm.** For each arm (width, friction time) the code measures, without noise, the held output at
  41 levels lambda = 0, 0.025 ... 1 (third slot, read end 42.864). With P0 and P1 the outputs at lambda = 0 and 1:
  axis theta_i = arg(P1 - P0), M_i = |P1 - P0| / 2, and u(lambda) = Re( (y - (P0 + P1)/2) exp(-i theta_i) ) / M_i,
  which runs from -1 to +1. Lambda_i(x) is the inverse of u (monotone interpolation). The tables are frozen, with
  their hash and time in the report, before any analogue row is run. "Uncorrected" means Lambda(x) = (x + 1) / 2.
  A negative weight is the table read at -x.
- **Read of a set, and the gain of each input.** theta = arg of sum_i w_i (P1_i - P0_i); v as in 1.1, minus v0, its
  noise-free value with all inputs at x = 0 (measured). With the nominal weights a_A = sqrt(w), a_B = sqrt(1-w):
  G_i = w_i M_i cos(theta_i - theta) / a_i, v_unit = the smaller of G_A and G_B, g_i = v_unit / G_i (at most 1). Arm i
  is set to lambda = Lambda_i(g_i x_i), so that v - v0 = v_unit (a_A x_A + a_B x_B) = v_unit y for held levels.
  Thresholds at v0 - T v_unit and v0 + T v_unit; the sign of Q2 is that of v - v0. Uncorrected: g_i = 1 and the same
  v_unit. For Q1 (one arm) a threshold r stands at v0 + r M. Nothing is fitted to the rows with noise.
- **Q1, comparator and noise width.** One standard arm. x changes every slot, at random among the 21 values
  -1, -0.9 ... +1. 128 rows at noise scale 1 (2,048 reads), 64 at scale 2. For the thresholds r = 0, +-1/3, +-2/3 (in
  units of M): the share of reads above the threshold against x; from it the place x* where it is one half, and the
  width (standard deviation of the fitted error function) in units of x. Corrected table.
- **Q2, the sign of a weighted sum.** Two arms. x_A and x_B on the grid -1, -0.8 ... +1 (121 points; points with
  y = 0 are not counted). Cases: w = 0.7 with both weights positive, w = 0.7 with the weight of B negative, w = 0.5.
  Without noise one read per point; with noise 8 reads per point at scale 1 and 8 at scale 2. Counted: right signs.
  Corrected and uncorrected.
- **Q3, the 2-bit ladder.** Grid x_A, x_B = -1, -0.5, 0, +0.5, +1 (25 points). w = 0.7 and w = 0.5, corrected and
  uncorrected. Without noise: 25 reads. Noise scale 1: 40 reads per point (the first 8 per point are also counted
  apart, 200 reads, as the earlier study counted). Scale 2: 8 per point. Then the grid of 9 x 9 points
  (-1, -0.75 ... +1) at w = 0.7, corrected: 81 reads without noise, 4 per point at scale 1. Counted: wrong symbols.
  The points of every grid come in a random order, so that an input changes from slot to slot.
- **Q3 with the strip read** (last, if time is left): the grid of 25 points, w = 0.7, corrected, on arms A85S.

Friction times: Q1 to Q3 at 0.85 ps and at 0.40 ps.

## 3. Lanes

Four subagents at a time (Claude Opus 5.6). The two codes never open each other's folders or the recount folders.

- **Lanes A and B** (`first\`, `second\`): Part VI's first and second code with the model of round 2
  (`..\model2\first`, `..\model2\second`; read their REPORT.md and HANDOVER.md first). A first subagent builds 1.1 to
  1.4 and runs C0, C2 (2.2) and C1 (2.1); a second one takes the folder over and runs C4 (2.4) and C3 (2.3). Then the
  blind recount (`recount_first\`, `recount_second\`): every count again from the stored outputs y of every arm row,
  with a reader written from this plan; for 2.3 it also checks that every level written by the stage is the decision
  that the stored read gives.
- **Lane C, design** (`design\`): the fast program of round 2's design subagent (`..\model2\design`).
  1. `design\strip_choice.json` within about 40 minutes: for the arm A85S of 1.4 at each friction time three clocks
     (the largest admissible one, by rule 1.6 of plan 2, as the nominal clock, one below it and one just above the
     limits), with the expected wave, speed and density.
  2. `design\analogue_reference.json` within about 90 minutes: its own tables Lambda(x) for the standard arm and for
     the widths of w = 0.7 at both friction times, the expected read of every point of the grids of 2.4 without noise,
     and the linear noise of the read for each width.
  3. `design\predictions3.json`, stored with time and hash before any count of the codes exists: for every set of
     section 2 the expected margins, F and counts of wrong outputs; for 2.3 the expected wrong updates.
  4. How far one read goes: equal arms n = 2 to 15 (F against n from its own rows), and what limits it besides the
     noise: how exact the thresholds and the reference phase have to be for each n.
  5. `design\improvement.json` and a table in its report: for the half adder, the full adder, the count of 7, the
     accumulator, the serial adder and Part II's ladder: arms, slots, reads and stages that each needs when it is built
     from half adders with a stage after each, against the one-read form of this plan; with F and the clock energy per
     operation (`..\model2\physics\outer_components.json`).
- **Physics** (`physics\`, after lane C, with web access): the kinetic programs of round 2 (`..\model2\physics`).
  (i) The arm's answer to levels between the bits with the electrons' own heat, at both friction times: how far it
  is from the fluid's table, and whether one table measured on the hot arm would do. (ii) The strip across several
  arms as the adder of 1.1: what it sees from n arms, how linear it is, what a load does. (iii) What published
  comparators and converters at 50 to 100 gigasamples per second can do, and how exact thresholds and reference phase
  have to be for 3, 4 and 8 levels. (iv) The outer components again for a gate of three arms and for the stage of 2.3.
- **Drawings** (`figures`, Blender): the half adder of two arms A85S to scale (plan
  view, cross sections, a view in three dimensions) with every length as modelled and as to be built
  (`..\model2\physics\REPORT.md`, Q2), and a figure of the outer components
  (`..\model2\physics\outer_components.json`).
- **Part VI's package** (`..\part6\correction\ends_staging`): the data and a reader for the
  runs of 23 December 2026, for the corrected text of Part VI.

## What will be said

The counts as they come out, in both codes with the recount. Where one read of many arms fails, the number of arms at
which it fails. For the analogue unit: the counts beside those of the earlier study, with the differences between the
two set-ups named (there: pumped phase cells, ideal links, a gate cell as comparator; here: levels of an arm, widths as
weights, thresholds on one read). Two groups of that study's results were run in one code only, and Part VII will say
so wherever it uses them.

## Limits known beforehand

Those of plan 2. In addition: the arms of a set do not act on each other, and the strip adds them exactly; the
comparators are exact thresholds; the stage is ideal apart from its noise; a table Lambda is measured on held levels
and used on changing ones; an arm of another width is still one-dimensional.

## Amendments of 24 December 2026, 11:00 JST

Written by the orchestrating session after the design subagent's report (`design\REPORT.md`, 10:52 JST) and before any
run of the two codes. The design subagent ran the sets in its own fast program first and named six points that it
would change; this section says what was decided. **It overrides the sections above wherever it says so.** The design
subagent's predictions (`design\predictions3.json`, stored at 10:38 JST) are older than this section; where an
amendment changes what a prediction refers to, this is said.

**A1. One read end.** The read end is 42.864 for every set (in place of the choice among three in 1.1, "Read end").
The design program found F equal within chance at 38.864 and 42.864 and 12 to 39 percent smaller at 46.864, so the
choice would hang on chance. One read end also gives the stage of 2.3 one fixed time between the read and the edge of
the levels: 51.0 - 42.864 = 8.136 units, 2.01 ps. Every row still stores y at the three read ends, and margins and F at
the other two are reported beside those at 42.864. Nothing is chosen from them.

**A2. Thresholds from the single arms** (all sets of 2.0 to 2.3; in place of the levels that occur, 1.1, "Axis").
With seven arms a slot is at level 0 or at level 7 once in 128 slots on average, so in the 128 noise-free tuning
slots one of these levels is missing with a chance of about 60 percent, and its threshold could not be set. So the
levels are built from the single arms. Take all arm rows of the set's noise-free tuning groups together (the arms of
these sets are equal). For an axis theta:

    a0_min, a0_max = smallest and largest Re( y exp(-i theta) ) over their counted slots with bit 0
    a1_min, a1_max = the same over their counted slots with bit 1
    level j of n arms lies between  L_j = j a1_min + (n - j) a0_min  and  U_j = j a1_max + (n - j) a0_max
    threshold  c_j = ( U_(j-1) + L_j ) / 2,   margin  m_j = ( L_j - U_(j-1) ) / 2,   j = 1 ... n

theta is scanned in steps of 0.5 degrees for the largest smallest margin, as before. L and U are the worst cases over
every way to put slots of single arms together, so these margins are a little smaller than those between the levels
that happen to occur in the tuning groups. Both are reported: the levels that occurred (their smallest and largest v,
and how many slots), which must all lie inside [L_j, U_j] (a test), and, where every level occurred, the margins of
the rule of 1.1 beside those of this rule. Frozen and used for every count: the thresholds of this rule. Spread, F,
"wrong level" and "lowest right" as in 1.1. The design subagent's predicted margins follow the rule of 1.1.

**A3. Clocks of the strip-read arm** (in place of 2.1, "The design subagent gives three clocks"). The design
subagent searched in steps of 0.001 on cells of 1.9 nm and found 0.267 (0.85 ps) and 0.380 (0.40 ps) as the largest
clocks inside the limits of plan 2's rule 1.6. On cells of 3.85 nm the same clocks are a little outside (lowest
density 0.439 and 0.444, largest speed 0.349 and 0.362). Round 2's clocks stand on a grid of 0.005. The nominal clocks
of A85S are therefore **0.260 at 0.85 ps and 0.375 at 0.40 ps**: the largest steps of 0.005 that are inside the limits
on both of the design program's grids (by linear interpolation of its tables: lowest density about 0.470 and 0.463 on
the fine grid, 0.457 and 0.452 on the coarse one; largest speed at 0.40 ps about 0.356 and 0.358; not run at these
clocks). Tuning at three clocks: 0.236, 0.260 and 0.267 at 0.85 ps; 0.338, 0.375 and 0.380 at 0.40 ps. Test rows at
the nominal clock. Speed and density at every clock are reported and not used for a choice. The codes do not open the
design folder. The design subagent's predictions for HS stand for 0.267 and 0.380, and the tuning rows at these two
clocks are what they are compared with. For the nominal clocks, the orchestrating session's linear interpolation of
the design table gives smallest margins of about 0.2855 (0.85 ps) and 0.1983 (0.40 ps) on cells of 1.9 nm (rule of
1.1), and F from the linear noise of about 32.4 / 32.1 (first / second code) and 22.9 / 22.7. These four numbers were
written here before any run of the codes.

**A4. Q1, the width** (in place of the fitted width in 2.4, "Q1"). The inputs x stand 0.1 apart, which is 3 to 5
widths of the noise, so for most thresholds too few inputs lie on the slope for a fit. With
u = Re( (y - (P0 + P1)/2) exp(-i theta) ) / M of the arm's frozen table, for the read y of a slot with input x:
the **width** is the standard deviation of u - x and the **shift** is the mean of u - x, over all reads of a
friction time and noise scale, and also for every x apart. The fitted error function of a threshold r (place x* and
width) is given beside it only where at least three inputs have a share of reads above the threshold between 0.02 and
0.98; otherwise "no fit" is written.

**A5. Q2, points close to zero.** At w = 0.7 the grid holds two points with |y| = 0.006, about a third of the
spread of the noise (x_A = 0.4, x_B = -0.6 and its mirror image for a positive weight of B; x_A = 0.4, x_B = 0.6 and
its mirror image for a negative one). Their sign is close to a toss. Right signs are counted for all points with y not
zero, as planned, and also apart for the points with |y| below 0.02 and for all the others.

**A6. Readings of 2.3, fixed so that every program counts the same.**
- The spread that scales the stage's random number is the spread of the set's tuning rows (noise scale 1), also for
  test rows at noise scale 2.
- ACC: slot 0 of a row is not counted and has b = 0; the start value of a is set in slot 0, and the stage acts from
  the read of slot 0 on. The 24 counted slots follow, with b from Part V's sequence. The design subagent found it in
  Part V's Appendix A.9 as 0 0 1 0 1 1 0 0 0 1 0 1 0 0 1 1 0 1 0 0 0 0 1 0; each code looks it up itself and says what
  it finds. The hold of 96 slots: rows of 97 slots, b = 0 throughout, 96 counted, two of the four rows start with a = 1.
- SER: slot 0 is not counted (a = b = c = 0). The two words lie in slots 1 to 8 and 9 to 16. The stage writes c = 0
  for slots 1 and 9, whatever it decided in slots 0 and 8. So of the 8 carries of a word 7 are written into c and the
  last one is only decided; all 8 are counted as carries, and a word is wrong if any of its 8 sum bits or its last
  carry is wrong.

**A7. No change:** a table measured on held levels misses the level by at most 0.007 M when the level changes in
every slot (design program, the wide arm). This is small beside the noise (0.019 to 0.027 M) and stays a limit named
above.

**A8. The physics check and the drawings** use the nominal clocks of A3 for the arm that is drawn (A85S), and the
physics check gives the outer components for them.
