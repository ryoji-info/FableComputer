# Part VII, model work, round 2: graphene's own law, the final arm, and what is left of the gain

Written by the orchestrating session (Claude Fable 5.2) on 24 December 2026, 03:50 JST, before any run of this
round. Nothing of it is published. Numbers of this plan are also in `common\plan2_values.json`. Round 1 is in
`model` (frozen from now on, read only): its plan `PLAN.md` (both parts), its result
`RESULT_ROUND1.md`, and the eight reports. This plan builds on them and repeats only what changes.

## Why this round

Round 1 found, in both of Part VI's codes with thermal noise: a mirrored arm with side contacts of 150 ohm um at its
middle works as Part VI's half adder (no wrong output in 1,024 slots), while Part VI's cell with the same resistance in
the path of the wave does not. It also found, in explorers' programs and their checks: the 1-THz clock gives a chain of
cells no gain; Part V's pump onset rests on a source end that keeps the density while fluid runs through it, and is gone
with a real contact; a closed cell with a far top gate and a 2-THz voltage amplifies below the onset at a friction time
of 0.85 ps, but not at 0.40 ps; and the model overstates every effect of its quadratic terms, because it takes the
carriers' mass from the rest density only.

The author asked that Part VII use four improvements: a real metal contact, the version without drift, graphene's own
drift law, and the mirrored cell. Three are in the two codes now. This round puts in the fourth, repairs what round 1
found wrong in its own plan, and then asks:

- **H1.** Does the half adder of the mirrored arm stand under graphene's own law, at friction times of 0.85 ps and
  0.40 ps, with a contact that also takes momentum, and with thermal noise that has a smallest length? Which arm is the
  final one?
- **H2.** What becomes of Part VI's published cell and of Part V's pumped cell under graphene's law and with a real
  contact? (The updated versions of Parts V and VI, in both codes.)
- **H3.** Does the closed pumped cell of round 1 amplify in the two codes, and what is left of it under graphene's law?
- **H4.** If the gain has to come from an electrical stage between two cells: what must that stage do, in numbers, for
  the final arm?

No text of Part VII is written in this round.

## 1. The model of Part VII

Part VI's model (Part VI, Appendix A; round 1's `PLAN.md`, sections 1 to 5) with the changes 1.1 to 1.7. Constants as
before: length unit 576.62 nm, time unit 0.24735 ps (carrier 1 THz = 0.247350 per unit), nu0 = 0.01544,
tau_ee = 0.3356, Fermi velocity v_F = 0.42896 in model units (the "velocity ceiling" 0.429 of Part VI is this number),
temperature 353 K, impedance unit 169.75 ohm um.

### 1.1 Two laws of motion

Fields: density h (rest density h_s(x), 1 where no gate shifts it), flow q = h u, viscous stress P. m_s(x) = sqrt(h_s)
and K(x) as in Part VI (the closed form of Part I's Eq. (1), following h_s). V(x,t) is the potential that the fast gate
voltages put on the sheet (form P: a(t) W_e(x) m_s K; form V: a(t) W_e(x) K_S(1) r_e(x); round 1's section 2). S is what
enters through a side contact (1.2).

**Law M, the model's (Parts I to VI).** The carriers' mass is that of the rest density.

    h_t + q_x = S
    q_t + (q^2/h - P)_x + (h/m_s) phi_x = - (q - h J/h_s)/tau,        phi = m_s K (h - h_s) - V
    tau_ee P_t + P = nu0 h u_x

**Law G, graphene's own.** A drifting gas of massless carriers at zero temperature. The variable is the momentum per
carrier p in place of q.

    u = v_F b,      b = sign(p) sqrt( 2 X^2 / (X^2 + sqrt(X^4 + 4)) ),      X = p / (v_F sqrt(h))
                    (this solves p = sqrt(h) u G(b), G(b) = (1 - b^2)^(-1/4); |b| < 1 for any p)
    h_t + (h u)_x = S
    p_t + B_x = - (p - p_s)/tau + (m_s/h) P_x,      B = sqrt(h) v_F^2 G(b) - m_s v_F^2 + E_s (h - h_s) - V
    tau_ee P_t + P = nu0 h u_x
    E_s(x) = m_s K - v_F^2 / (2 m_s),       p_s = m_s u_s G(u_s/v_F),  u_s = J/h_s   (0 without a drift)

- The carriers' own pressure gives v_F^2/2 of the square of the wave speed; the rest of the model's stiffness is kept as
  the term E_s, which does not depend on the flow. So a small wave on a sheet at rest is the same wave under both laws.
  What differs is everything of second order: the mass follows the density, there is no separate convective term, and a
  flow carries the waves by u/2 and not by u.
- This is the form that round 1's design subagent derived and tested (`..\model\mirror\REPORT.md`, section C4, "The
  equations"; programs `dlaw.py`, linear, and `dtime.py`, in time; friction "p"). Its tests: the uniform channel with
  ideal ends against the exact formula, and the closed forms of the drifting gas against direct integrals. The kinetic
  check of round 1 found the same halving of the drift's effect (`..\model\physics\REPORT.md`, P3).
- Under law G the random force of the friction enters the p equation with the strength of law M's times m_s/h, and
  the other random terms are unchanged. So the thermal noise at rest is the same under both laws.
- "The largest fluid speed" is the largest |u| under both laws.

Each code keeps law M beside law G behind one switch, so that every bridge to round 1 can be run.

### 1.2 The side contact also takes momentum

Round 1's shunt stays: S(x,t) = - G_c(x) phi_c, G_c(x) = g_c p(x), with phi_c = m_s K (h - h_s) - V under law M and
phi_c = B under law G. Two things are added (found by round 1's gain subagent, `..\model\gain\REPORT.md`, "The exchange
of electrons under a contact", and by the kinetic check, P1):

- **Exchange.** A contact of conductance G_c lets electrons leave and come back also when no net current flows, and the
  ones that come back bring no drift. Under the contact the flow therefore decays faster:

      1/tau  ->  1/tau + Gamma(x),      Gamma(x) = kappa G_c(x) v_F^2 / (2 m_s(x)),      kappa = 0.45

  With kappa = 1 this is the fluid estimate (every electron near the Fermi level leaves at the rate G_c / quantum
  capacitance). The kinetic strip calculation of round 1 gives less for a sheet that is contacted at its two side edges:
  0.32 per ps for a contact of 150 ohm um on a sheet 0.686 um wide, where the fluid estimate gives 0.71 per ps. kappa
  is their ratio. The random force is taken with 1/tau + Gamma as well. One sensitivity run with kappa = 1 belongs to
  every final design.
- **What the exchanged fluid carries.** Fluid that leaves takes its own velocity with it; fluid that enters comes at
  rest. Law M: q_t gets + u min(S, 0). Law G: p_t gets - max(S, 0) p / h. (Round 1 let leaving fluid leave its momentum
  in the sheet, which pushes the wave.)

### 1.3 Every edge is 10 nm wide, also that of the stiffness

In Part VI's codes K and the gate ratio g jump at the gate edges. On the stack 5/5/5 the jump is a factor of 1.2 and does
no harm; on stacks with a far top gate it is 3 to 11, and the result then depends on the grid (round 1's gain check).
From now on, in every cell:

    K(x) = K_S(h_s(x)) + [ K_gap(h_s(x)) - K_S(h_s(x)) ] f(x),      r_T(x) = 1 + (t_gap/t_S - 1) f(x)

f is 1 over the gap and 0 over the S stretches, with tanh edges that are 10 nm wide (10 to 90 %), centred on the gate
edges, as the gate windows W_e already are. K_S and K_gap are the closed form for the two stretches at the local rest
density; t is the top gate's share of the capacitance (form V).

A stack is given as (d_T, d_S, d_B) in nm: top gate above the sheet, S gates below it, and the further depth of the next
metal under the gap. g = g_of(d_eff), d_eff = 1/(1/d_T + 1/d_S) over an S stretch and 1/(1/d_T + 1/(d_S + d_B)) over the
gap; g_of(d) = 9.343570619760712 x d / (10 nm); K(h_s, g) = [ s(g sqrt(h_s)) / s(9.343570619760712) ]^2 / h_s,
s(g) = (1 + g)/sqrt(1 + 2 g); t = (1/d_T) / (1/d_T + 1/d) with d = d_S or d_S + d_B. The stack 5/5/5 gives Part VI's
numbers (g = 2.3359 and 3.1145, K = 0.361032 and 0.430922, t = 1/2 and 2/3). A level "T" is a shift of the rest density
under the whole top gate.

### 1.4 Thermal noise with a smallest length

Round 1 gave every grid cell its own random force and stress. Then single grid cells of 1.5 to 3.6 nm hold a handful of
electrons and can run empty, rows are lost in a way that depends on the grid, and F depends on the time step. A fluid
has no meaning on such lengths. From now on every random field (force, stress, current of a contact) is white noise
that is smoothed along x with a Gaussian of standard deviation

    sigma_n = 15 nm      (the noise is averaged over about one Fermi wavelength, 35 nm at the rest density)

normalised so that long waves keep their strength. The raw random numbers extend 4 sigma_n beyond each end, so that the
spectrum stays flat up to the ends. After the smoothing: no random stress on a wall face, and none within 15 nm of the
source end of a quarter cell (round 1, part A). In time the fields are as each code had them in round 1. The strengths
are those of round 1 (fluctuation-dissipation at 353 K, with 1/tau + Gamma under a contact). Noise scale 1 is a cell
0.686 um wide; scale 2 is 0.1715 um.

### 1.5 The read

The read of round 1's part A with its two corrections, which both codes proposed. At the wall of a read end, with m, K
and h_s of the rest state there, s = i w0, nu^ = nu0/(1 + s tau_ee):

    V(t) = m K (h - h_ref) - (m/h_s) P
    y = [ phasor of V  -  (m/h_s) nu^ s a ] / ( m K + (m/h_s) nu^ s )

a is the phasor, over the same read period, of the fast swing of h_ref at that wall (known from the clock; 0 where no
fast voltage acts at the wall). Without noise y equals Part VI's y to the accuracy of the grid, also under a shifted
outer S gate and under a clock. The same expression under both laws. The output of a mirrored arm is the odd part of
its two ends.

### 1.6 Rules

Slot, window, switching edge, read ends, the order of the input changes and the read rules 1 to 9 of Part VI's
Appendix C are unchanged. A clock is admissible if, in its noise-free pair of rows of 17 slots, (i) no output is wrong,
(ii) the largest fluid speed is at most 0.36, and (iii) **the lowest density of any grid cell at any time is at least
0.45**; and (iv) no tuning row with noise was lost. Among the admissible clocks the largest smaller F of SUM and CARRY
wins. Tuning: one noise-free pair and 8 pairs with thermal noise per clock.

Because 8 pairs cannot tell clocks apart whose F differ by less than about 10 %, every design also names a **nominal
clock**. Test rows (64 pairs = 1,024 slots at noise scale 1, and 64 pairs at scale 2; new seeds; axes, thresholds and
read end frozen from the tuning rows of that clock) are run at the code's own chosen clock and, if it is another one,
at the nominal clock. The two codes are compared at the nominal clock.

A row is **lost** if a number is not finite or the density of a grid cell reaches zero. Lost rows are counted apart:
wrong outputs are counted over the slots that were read before the loss, and the numbers of lost rows and slots are
given beside them. A set **works** if no output is wrong without noise, and at noise scale 1 no row is lost and no
output is wrong at the nominal clock. Step 4b (64 pairs at scale 0.5) only where scale 1 shows a wrong output.

### 1.7 Two friction times

tau = 3.4359 (0.85 ps, the model's so far) and tau = 1.6169 (0.40 ps, what plasmon measurements at room temperature
give in the model's terms; `..\model\physics\REPORT.md`, P2). nu0 and tau_ee are the same for both.

## 2. Tests of the two codes (stage A, before any row with noise)

Each with its numbers in the report. A test that fails is repaired or reported as failed with its numbers.

- **T1, the old model is still there.** With law M, sharp K, kappa = 0, round 1's contact rule and round 1's read, the
  noise-free pairs of M220 at 0.140 and MC2 at 0.130 come out as stored in round 1 by the same code.
- **T2, small waves.** At a clock of 0.002 the two laws give the same phasors within 0.1 %: mirrored M0 without a
  contact, and the quarter cell with the ideal source end.
- **T3, the drift under law G** (Part VI's quarter cell, ideal source end, density kept, form P, friction as in 1.1),
  against the design subagent's values of round 1 (`..\model\mirror\drift_law.json`): the threshold of the drift at
  level 0 is J = 0.2060 (within 3 %); the gain of a small 1-THz clock at J = 0.05975 against no drift is 2.61, 2.59 and
  1.53 dB at the levels 0, -0.20 and +0.40 (within 0.15 dB); the published design D held in its two bit states gives a
  wave for unequal bits of 0.322 to 0.326 (within 2 %). Under law M the same code still gives its numbers of Part VI.
- **T4, the second harmonic.** Mirrored arm with Part VI's lengths, no contact, all levels 0, clock on TL and TR in
  antiphase in form V, held, third slot, read period ending 42.864. R2 = size of the even 2-THz part of y at the ends
  over the square of the size of the odd 1-THz part, at clocks 0.02 and 0.06, under both laws. Reported; the two codes
  must agree within 2 %, and with `design\law_reference.json` when that file exists. (Expected from theory: law G gives
  about half of law M for a weak clock.)
- **T5, noise at rest with the smoothing.** The read's root mean square per quadrature against the code's own linear
  value with the same smoothing, on two grids (within 3 % plus chance), for the quarter cell (R = 0 and 150 ohm um) and
  the mirrored arm M0 with c220; and the ratio to the values without smoothing (0.008232, 0.005795, 0.005795 for
  W = 1 um), which should be 0.95 to 0.99.
- **T6, the contact's exchange.** Decay rate of the free odd wave of the mirrored 5/5/5 arm, law M, 0.85 ps, for the
  contact c220 with kappa = 0, 0.45 and 1. Round 1's gain subagent has -0.823 (kappa 0) and -1.025 per ps (kappa 1);
  the two codes must agree with those within 3 % and with each other within 2 % at 0.45.
- **T7.** Charge (round 1's test 4) and graphics processor against processor (round 1's test 6) with the new terms.
- **T8.** The read of 1.5 against Part VI's y on noise-free rows: largest difference.
- **T9, grid.** For the final arm at its nominal clock: the whole procedure once more on twice the grid cells with the
  time step that goes with that grid. F must stay within 5 % plus chance, and no row may be lost. (With the smoothed
  noise round 1's fall of F on finer grids should be gone. If it is not, say so.)

## 3. Stage A: the half adder

Designs: **M220** (round 1's design M0: Part VI's lengths 136.056 / 85.290 / 136.056 nm per half, bit on Si
-0.20 / +0.40, contact 220 nm long), **MC2** (round 1: 255 / 50 / 110 nm, contact 250 nm, levels of
`..\model\mirror\design_choice.json`), and the new arms **A85** and **A40** of `design\design_choice2.json` (section 5,
lane C). All: mirror geometry, stack 5/5/5, clock on TL and TR in antiphase in form V, R_c = 150 ohm um, W = 0.686 um,
the model of section 1 with kappa = 0.45.

| Set | Arm | Law | Friction | Clocks |
|---|---|---|---|---|
| M220-M-85 | M220 | M | 0.85 ps | 0.100, 0.140 (nominal 0.140) |
| MC2-M-85 | MC2 | M | 0.85 ps | 0.130, 0.150 (nominal 0.130) |
| M220-G-85 | M220 | G | 0.85 ps | 0.100, 0.140, 0.180, 0.220, 0.260 (nominal: the design file's) |
| MC2-G-85 | MC2 | G | 0.85 ps | 0.130, 0.150, 0.170, 0.190, 0.210 (nominal: the design file's) |
| A85-G-85 | A85 | G | 0.85 ps | the design file's |
| A40-G-40 | A40 | G | 0.40 ps | the design file's |
| MC2-G-40 | MC2 | G | 0.40 ps | 0.150, 0.190, 0.230, 0.270, 0.310 (nominal: the design file's) |
| A85-G-40 | A85 | G | 0.40 ps | the design file's |

- The first two sets are the bridge to round 1. For them also: (a) the noise-free pair at the nominal clock with one
  change at a time (round 1's model; + the 10-nm edge of K; + the contact of 1.2 with kappa 0.45; + kappa 1), so that
  the reader sees what each change costs; (b) the 64 test pairs at scale 1 once more with the noise of round 1 (not
  smoothed), to show what the smoothing does to F.
- If `design\design_choice2.json` is not READY when a code reaches the sets that need it, the code runs the other sets
  first and looks again; if it is still missing at the end, it says so. Where the table says "the design file's" for a
  nominal clock and the file is missing, the code takes its own chosen clock.
- For the final arm (A85 if it exists, else MC2): the sensitivity run with kappa = 1 (noise-free pair and 64 pairs at
  scale 1, nominal clock), and test T9.
- Each code writes `result_<code>.json`, `held_<code>.json` and `ROWS.md` (`common\result_schema2.md`). A recount
  subagent then reads all rows again from the text of Appendix C, blind to the driver's result.

## 4. Stage B: Parts V and VI updated, and the pumped closed cell

A second subagent takes each code over after stage A and runs, in this order:

- **B1, Part VI's published cell** (quarter cell, main lengths, stack 5/5/5, ideal source end with the density kept and
  every end condition at the end, form P as published, 0.85 ps): design N (no drift, clock 0.120) and design D (drift
  0.05975, clock 0.060), each under law M and under law G: noise-free pair, 8 tuning pairs, 64 test pairs at noise scale
  1 (noise of 1.4). Then both designs under law G with 150 ohm um in the path of the wave: held states only.
- **B2, Part V's pumped cell** (quarter cell, stack 2/2/2, 109.967 / 68.936 / 109.967 nm, Part V's 2-THz pump in form
  P with the two S gates in antiphase, 0.85 ps): the growth rate per ps of a small 1-THz wave and the largest fluid
  speed against the pump p = 0.10, 0.13, 0.16, 0.20, 0.24, 0.28, 0.32, 0.36, for the source end ideal (R = 0) and with
  20, 57.2 and 150 ohm um in the path, under both laws. From it the onset (rate 0) and the speed there, or "none below
  the ceiling". Known: law M, R = 0: 0.1463 (first code) and 0.1465 (second code). At 0.40 ps: R = 0 only.
- **B3, the closed pumped cell of round 1** (`common\plan2_values.json`, "pumped_cells": run B's cell on the stack
  28/6/50 and cell W, both mirrored, closed, no contact, 2-THz voltages in form V with their phases, 0.85 ps): (a) the
  growth rate per ps of a small odd 1-THz wave under a steady pump, at the scales of the voltages listed there; (b) one
  slot from rest: a weak odd input (+0.01 on SoR, -0.01 on SoL, 1 THz, phases 0 and 90 degrees) inside the plan's
  window; output = odd part of y over the period that ends at 38.864; the largest and the smallest singular value of the
  2 x 2 response, and the largest fluid speed. Under law M (round 1's checker expects the numbers given in the file) and
  under law G. If `gain\cells_law_G.json` exists and says READY, its cell too.

Each code writes `stageB_<code>.json` (schema file, part 3).

## 5. Lanes

Four subagents at a time (Claude Opus 5.6). The two codes never open each other's folders or the recount folders.

- **Lanes A and B** (`first\`, `second\`): Part VI's first and second code, from their modules of round 1
  (`..\model\first`, `..\model\second`). Stage A (sections 1 to 3), then stage B (section 4) by a second subagent, then
  the blind recount (`recount_first\`, `recount_second\`).
- **Lane C, design** (`design\`): the fast program of round 1 (`..\model\mirror`), with section 1 built in.
  1. `design\law_reference.json` within about 40 minutes: R2 of test T4 under both laws, the decay rates of test T6,
     and the linear noise at rest with the smoothing for M220, MC2 and the quarter cell (W = 1 um).
  2. `design\design_choice2.json` within about 90 minutes: at most two arms, **A85** for 0.85 ps and **A40** for
     0.40 ps (one arm for both if it loses less than 10 % at either), found under law G with the contact of 1.2 and the
     edges of 1.3. Rules: mirror geometry, stack 5/5/5, clock on TL and TR in antiphase in form V; levels on any S gate
     between -0.30 and +1.00; the noise-free pair of 17 slots must be right, with a largest speed of at most 0.36 and a
     lowest density of at least 0.45; among such arms the largest [wave for unequal bits / linear noise of the read
     with the smoothing]. The file gives five clocks and the nominal clock for each of its arms, and the nominal clocks
     of M220 and MC2 under law G at 0.85 ps and of MC2 and A85 at 0.40 ps. Numbers rounded to what can be typed (0.1 nm,
     three digits) before the final test.
  3. Predictions for the eight sets, stored with their time and hash before any count of the codes is looked at.
  4. One change at a time on the final arm (contact resistance 100 to 300 ohm um, kappa 1, lengths, levels, clock,
     friction time 0.60 ps), and the arm's answer to a graded level: the output phasor for 11 levels between its bit 0
     and its bit 1 at the nominal clock (for the analogue part of the paper, later).
- **Physics** (`physics\`, after lane C, with web access): the kinetic programs of round 1 on the final arm: (i) is
  law G close to the kinetic answer at a strong clock (share of the weak-clock wave that is kept; second harmonic), with
  frequent collisions and with the real collision time; (ii) the factor for the lengths; (iii) hot electrons at both
  friction times; (iv) kappa of 1.2 from the strip calculation, for the final arm's contact; (v) the numbers of the
  outer components for the final arm (clock voltage and power, lines, gate drivers, the read), in
  `physics\outer_components.json`, for the drawings; (vi) what published electronics could be the stage of H4 (a
  detector or mixer at 1 THz, an amplifier, a driver), with speeds, noise and power, and the gap.
- **Lane D, gain** (`gain\`): its two programs of round 1 (`..\model\gain`) with section 1 built in. (i) Under law G:
  the closed pumped cell (run B's cell as it is; then a new search with a far top gate; rate, one-slot gain, gain with
  the next gate as load; at 0.85, 0.60 and 0.40 ps), cell W, Part V's cell with the ideal middle, and the 1-THz clock
  as pump of a 0.5-THz wave. If a cell made for law G is worth running in the two codes, write it to
  `gain\cells_law_G.json` (status READY) within about two hours. (ii) H4: a chain of arms with an electrical stage
  between them, in its program with thermal noise: the stage reads the odd wave of one arm against the clock, adds its
  own noise, multiplies by a gain, and sets the levels of the next arm's S gates between the bit levels. How large must
  the gain be, and how much noise may the stage add, so that a row of eight arms keeps its bits at noise scale 1? What
  is the arm's own slope (change of the read per change of the level) at the threshold? In volts: the swing of the
  wave at the arm's end against the step that the next S gates need.
- **Gain check** (`gaincheck\`, after lane D): its own programs of round 1 (`..\model\gaincheck`) with law G built in
  independently; the three claims of lane D that the paper would rest on.
- **Part VI's corrected text** (`..\part6\correction`, after the physics subagent): an
  independent check of every sentence and number that the orchestrating session changed in Part VI's text on
  23 December, against the data; corrected copies of the package's documents; drafts of the record entries. It changes
  nothing outside its folder.

## What will be said

The numbers as they come out, for both laws and both friction times, in both codes with the recount. If the arm does
not work at 0.40 ps, that is said. If the pumped cell gives no gain under graphene's law, that is said, and Part VII
then names the electrical stage as the only place where a chain gets its gain, with what that stage has to do.

## Limits known beforehand

One-dimensional fluid at zero temperature of the carriers; hot electrons, the thermal part of the current and the
spreading across the width are outside the two codes (the kinetic check gives estimates); law G keeps the model's
stiffness and viscosity; kappa and sigma_n are single numbers from estimates; the contact is a uniform shunt; ideal
ports and read; no coupling between neighbouring cells.
