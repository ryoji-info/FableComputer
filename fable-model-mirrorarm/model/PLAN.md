# Part VII, model work, round 1: the mirrored cell, the clock as a gate voltage, and where a chain gets its gain

Written by the orchestrating session (Claude Fable 5.2) on 23 December 2026, 16:24 JST, before any run of this
round. (Corrected at 16:35 JST: this line first gave a wrong time, "about 18:30 JST". Nothing else was changed.) Nothing of it is published. Numbers of this plan are also in `common\plan_values.json`.

## Why this round

The author asked for a paper, Part VII, that uses four improvements: a real metal contact at the source end, the version
without the drift current, graphene's own drift law, and the mirrored cell. The author also asked to replace the 2-THz
pump of Part V if that is possible, starting from Part VI's 1-THz clock, and to show where a chain of cells would get its
gain. The contact was tested first (`..\contact\RESULT.md`). In short: with a real contact (100 to 200 ohm um) Part VI's
half adder fails at Part VI's noise in both codes, even at the strongest clock; the drift gain is gone; the version
without drift is the better one. The cause is that the wave's current has to pass through the contact.

This round asks four things.

- **G1.** Does a mirrored cell, whose contact sits where the wave has a node, bring the half adder of Part VI back, with
  thermal noise, in both codes?
- **G2.** Where could a chain of cells get its gain if the only fast signal is a 1-THz clock? (One program, then an
  independent check. Both codes come in the next round, for whatever survives.)
- **G3.** What becomes of Part V's pumped cell with a real contact, and what does its mirrored form need?
- **G4.** For the record: graphene's own drift law in Part VI's cell (one program in this round).

No text of Part VII is written in this round.

## The model

Part VI's cell model without change of its equations or constants (Part VI, Appendix A: fields h, q and the viscous stress;
friction time 0.85 ps; Part I's viscosity at 353 K; units of Table A1), on the stack 5/5/5 with the main cell's lengths
(136.056 / 85.290 / 136.056 nm, L = 357.402 nm). No drift current anywhere except in G4. Every end condition is set at
the end itself and in the right number, as in the contact test (`..\contact\PLAN.md`, "The ends of the cell otherwise").

### 1. Two geometries

- **quarter**: Part VI's cell, 0 <= x <= L. Source end at x = 0: ideal (density imposed) or with a contact of R ohm um
  (the contact test's law, unchanged). Drain end x = L: q = 0.
- **mirror**: two main cells joined at their source ends, -L <= x <= L. From the left: outer S stretch, gap, inner S
  stretch, inner S stretch, gap, outer S stretch. Both ends closed: q(-L) = q(+L) = 0, one condition each, no condition on
  the stress there (as Part VI's drain end). The sheet is one piece; nothing is imposed at x = 0.

### 2. Electrodes, and a gate voltage in the model

Electrodes: the top gate, which may be cut into segments along x (mirror: a left half TL and a right half TR, cut at
x = 0); the S gates (quarter: source-side and drain-side; mirror: the inner S gate Si, one electrode under both inner
stretches, and the outer S gates SoL and SoR); the back gate, which is never driven.

- **A slow level** on an S gate (a bit, held for a slot and switched with Part VI's edge) is a shift sigma of the rest
  density h_s under that gate, with 10-nm edges; K and m follow it (Part VI, Appendix A.1, unchanged).
- **A fast voltage** (the 1-THz clock, or a 2-THz pump) on an electrode e enters h_ref only; K and m stay those of h_s
  (as in Parts V and VI). Two forms are run:
  - **form P, Part VI's**: the same swing of the density at every point under the electrode,
    h_ref = h_s + A E(t) sin(w0 t) W_e(x).
  - **form V, one voltage**: the gate's field, divided between the gates around the sheet, acts on the fluid. In the
    model's terms the swing at a point is

        d h_ref(x,t) = A E(t) sin(w0 t) W_e(x) f_e(x,t),   f_e = [ (C_e/C_all) / (m K) ](x,t)  /  [ (C_e/C_all) / (m K) ] over an S stretch at density 1

    with parallel plates in hBN (eps 3.32): C_e/C_all = 1/2 for the top gate over an S stretch, 2/3 for the top gate over
    the gap (back gate 10 nm away through the gap), 1/2 for an S gate over its own stretch, 0 elsewhere. A is then the swing
    that the same voltage gives over an S stretch at density 1; all clocks are quoted as this A.
  - W_e(x) is 1 under the electrode and 0 outside, with 10-nm edges (10 to 90 %), as Part VI's gate profiles.
- The output of a quarter cell is y = h(L) - h_ref(L), as in Part VI. The output of a mirrored arm is the odd part of its
  two ends, y = [ y(+L) - y(-L) ] / 2.

Form V was first run by the reference of the contact test (third program, `..\contact\ref2\third_swing.py`,
`held_swing.py`, linear `lin_swing.py`; stored held states `held_swing_N.json`, `held_swing_D.json`). Each code must repeat
those stored quarter-cell states before it uses form V elsewhere.

### 3. The contact of a mirrored arm

A mirrored arm has no contact in the path of the wave. Its contact touches the sheet from the side, at the two side edges
of the sheet around x = 0, over a length l_c along x. It is a shunt to a lead that stands at the potential the gates ask
for:

    dh/dt + dq/dx = - G_c(x) phi(x,t),     phi = m K (h - h_ref),     G_c(x) = g_c p(x)

p(x) is flat over |x| <= l_c/2 with 10-nm edges and has the integral 1. g_c = 169.75 ohm um x 2 l_c / (R_c W), with R_c
the contact resistance (ohm um) and W the width of the cell. With R_c = 150 ohm um and W = 0.686 um:
g_c = 0.1650 for l_c = 50 nm and 0.7258 for l_c = 220 nm. The spreading of the current across the width is left out
(named as a limit). "No contact" means g_c = 0: the sheet is isolated and its total charge cannot change.

### 4. Thermal noise

From this round on the noise is the thermal noise of the fluid itself, not a source of chosen size at one end. Random
sources by the fluctuation-dissipation theorem at 353 K stand at every place of loss: a random force with the friction,
a random stress with the viscosity, a random current with every contact (the series contact of a quarter cell and the
shunt of a mirrored arm). They are white in time, independent from grid cell to grid cell, and their strength follows
from k_B T and the cell width W. "Thermal" is W = 0.686 um, the width at which Part VI's noise size was the thermal
noise of the ideal quarter cell (contact test). "n times thermal" multiplies the noise amplitudes by n, which is a cell
n^2 times narrower; "half" is a cell 4 times wider.

The reference of the contact test did this for the quarter cell (`..\contact\ref\noise_fdt.py`, linear;
`..\contact\ref\third_fast.py` and `..\contact\ref2\clock_noise2.py`, in time). Each code derives the strengths itself
and must pass this test before any row with noise: at rest (no clock), quarter cell, level 0 (no shift under any gate),
the root mean square per quadrature of the read phasor (one carrier period) for W = 1 um is 0.008232, 0.006870 and
0.005795 at R = 0, 57.2 and 150 ohm um. These are the reference's linear values (`..\contact\ref\noise_fdt.json`, key
`sigma`, level `+0.00`, reading `pres` / `wave`; `noise_fdt.py` says exactly what is read, and why the level 0 is the
clean case: at a density step the model's viscous force is not a pure loss). The physics check found 0.00845, 0.00702
and 0.00591 by another method. A code passes if it is within 3 % plus the chance of its sample (at least 512 reads); if
its own read differs in definition from the reference's, it says by how much and why. For the mirrored arm the explorer
of lane C gives the linear value in `mirror\fdt_mirror.json`; a code that is ready earlier computes its own linear value
and compares later.

### 5. Slot, read and rules

Slot, clock window, switching edge, read ends, the order of the 16 input changes, and the read rules 1 to 9 of Part VI's
Appendix C, unchanged. A half adder is two arms A and B with the difference port and the sum port of their outputs. Rule 9
without its drift part: a clock is admissible if no output is wrong without noise and the largest fluid speed of the
thermal tuning rows is at most 0.386; among these the largest smaller F of SUM and CARRY wins. Tuning rows: one noise-free
pair and 8 pairs with thermal noise per clock. Test rows: 64 pairs (1,024 slots) with thermal noise and 64 with twice
thermal noise, new seeds, frozen axes, thresholds, read end and clock. Step 4b: where the thermal test rows show a wrong
output, 64 pairs with half the noise. "Works" as before: no wrong output without noise and none in the thermal test rows.

## Lanes

Four subagents at a time (Claude Opus 5.6). A and B never open each other's folders or the recount folders.

### Lanes A and B: Part VI's first code and second code (`first\`, `second\`)

Each starts from its module of the contact test (`..\contact\first2\`, `..\contact\second2\`) and adds: the mirror
geometry (section 1), fast voltages on named electrodes in forms P and V (section 2), the shunt contact (section 3), the
thermal noise (section 4). Part VI's package and the contact test's folders are read only.

**Stage 1, tests** (each must pass before the next stage; numbers in the report):
1. the contact test's held states of this code come out again from the new module (quarter cell, R = 0, 57.2, 150);
2. form V on the quarter cell repeats the reference's stored states (`held_swing_N.json`: N, clock 0.400, one R, at 57.2
   and 150 ohm um) within 2 % in the wave for unequal bits;
3. mirror geometry at a small clock (0.002, top-gate halves in antiphase, form P, no contact, each bit level held):
   the output equals that of the quarter cell with the ideal source end within 1 %;
4. charge: in a mirrored arm without a contact the total charge stays constant to rounding; with a contact the charge
   that enters equals the time integral of the shunt current;
5. thermal noise: the test of section 4;
6. graphics processor against processor on rows with noise and switching bits.

**Stage 2, held states without noise** (three slots, the third read; both bit levels; sizes, phases, wave for unequal
bits, largest fluid speed, and the size of the 2-THz part of the density at x = 0 and at the ends):
mirror, design M0 = clock on TL and TR in antiphase, bit on Si (-0.20 / +0.40), SoL and SoR at 0; contacts none, 50 nm,
220 nm; forms P and V; clocks 0.060, 0.100, 0.140, 0.180, 0.240. Quarter cell for the bridge sets below.

**Stage 3, rows with noise** (section 5), thermal noise of section 4 at W = 0.686 um:
- bridge to the contact test, quarter cell: QB0 (ideal source end, form P, clock 0.120), QB150 (150 ohm um, form P,
  clock 0.400), QV150 (150 ohm um, form V, clock 0.400). They tie the new noise to this morning's counts and settle the
  open point of the contact test (form V) in both codes.
- mirror: M50 and M220 (design M0, form V, contact 50 nm and 220 nm), clocks 0.060, 0.100, 0.140, 0.180, 0.240.
- up to two more designs from `mirror\design_choice.json` (lane C), if that file exists when the lane reaches this point
  and says READY. If it does not, the lane says so and goes on without.

Each lane writes `result_<code>.json`, `held_<code>.json` (layouts in `common\result_schema.md`) and `ROWS.md`. A recount
subagent then reads all rows again from the text of Appendix C, blind to the driver's result.

### Lane C: the mirrored arm in a fast program, then the physics check (`mirror\`, `physics\`)

Processor only. It may read `..\part6-ideas` (the trials of 20 December) and everything in
`..\contact`. Its program must first repeat known numbers (Part VI's Table B9, "density kept"; three held states of the
contact test; the mirrored arm at a small clock against the quarter cell).

1. `mirror\fdt_mirror.json`, as early as possible: the linear thermal noise of the read of a mirrored arm (output as in
   section 2) for the contacts none, 50 nm and 220 nm, W = 1 um, each bit level.
2. Design of the mirrored arm. On 20 December a mirrored arm kept only about half of the ideal cell's wave for unequal
   bits at a strong clock, for two reasons found then: the closed double cell resonates at 2 THz, so the second harmonic
   of the wave builds up; and the antiphase clock makes a step at x = 0 where the flow is largest. Variants to scan, all
   without drift and with form V: which electrodes carry the clock (TL/TR in antiphase; SoL/SoR in antiphase; both);
   a bit that needs no charge from the contact (Si and the outer S gates shifted in opposite directions so that the total
   charge stays the same); lengths that move the even resonance away from 2 THz; the contact as a damper of the even
   wave (it sits at that wave's crest and at the odd wave's node). Rule, fixed here: among the designs whose largest
   fluid speed without noise is at most 0.36, take the one with the largest [wave for unequal bits / linear thermal noise
   of its read]; a design must also give the right outputs in a noise-free row with switching bits. Write
   `mirror\design_choice.json` (status READY, at most two designs, each fully specified in the terms of section 2 and 3,
   with the clocks to run) within about 100 minutes of the start, with the best found by then.
3. Predictions for the sets of lanes A and B, stored with their time before any count of A or B is looked at (lane C does
   not open `first\`, `second\` or the recount folders at all).
4. G4, graphene's own drift law, one program: Part VI's quarter cell with the ideal source end and with 150 ohm um,
   drift gain and threshold under the Galilean law of the model and under graphene's law (the convective term and the
   pressure of a fluid of massless carriers; derive it, give the equations, and check against the uniform-channel
   formula). The earlier estimate (20 December) was a gain of 2.6 to 2.8 dB in place of about 6 dB and a threshold of
   0.44 to 0.49 of the Fermi velocity in place of 0.28.

After lane C a physics subagent (`physics\`, with web access) checks what the models cannot: a kinetic calculation of the
chosen mirrored arm (length, wave for unequal bits); measured lifetimes of gated graphene plasmons at room temperature
(the model's 0.85 ps against what is measured); contacts that only hold a potential; what is known in the literature
about each gain mechanism that lane D reports; how strongly one cell can drive the gate of the next through a metal
strip (capacitive division, a field estimate); and the outer components a half adder needs (a 1-THz source and its
power, how it reaches the top gates, the gate drivers, the coherent read), with sources.

### Lane D: where a chain gets its gain (`gain\`, then `gaincheck\`)

Processor only; its own program (it may start from the third program, `..\contact\ref\third.py`, and must repeat known
numbers first: Table B9 of Part VI, and Part V's pump onset with the ends put right, 0.1463 to 0.1465 on the stack 2/2/2).

Part V's chain has gain because every cell is pumped at 2 THz through its S gates: the pumped cell amplifies one phase
axis and settles on one of two phases. Part VI's stage has none: its output is the clock's own power, steered by a gate
voltage, and a wave cannot set the next gate (Part VI, Section 8). With a real contact the drift gain is gone. So:

- **D1.** Part V's pumped cell (its own stack and lengths, quarter geometry) with a real contact at the source end
  (57.2, 150, 200 ohm um): is there still a pump onset below the velocity ceiling, and where?
- **D2.** The mirrored pumped cell, on 2/2/2 and on 5/5/5: the odd wave at 1 THz carries the bit; Part V's pump pattern,
  mirrored, is even (inner S gates one sign, outer S gates the other) and meets the even resonance of the closed double
  cell near 2 THz. Pump onset and margin under the ceiling, with the contact variants of section 3. Does the even
  resonance lower the pump voltage that is needed?
- **D3.** Gain from a 1-THz clock alone. Candidates, each to be computed, none assumed to work:
  (a) one wave: the clock drives the odd wave strongly, and a weak 1-THz input in the same wave is amplified because
  the cell is nonlinear (a driven nonlinear resonator near its fold); is there any working point with a differential
  gain above 1 inside the ceiling, and is it phase-sensitive?
  (b) two waves: a 1-THz clock applied evenly (for example on top-gate segments, centre against outer) cannot drive the
  odd wave directly. Its second harmonic is even and resonant near 2 THz in the mirrored cell and could pump the odd
  wave as Part V's pump does, so that the odd wave appears with one of two opposite phases. Is there an onset inside
  the ceiling? Does a weak odd input choose the phase? Does it build up within a slot of 14.49 ps?
  (c) anything else the subagent can argue from the equations.
  For each: the threshold against the velocity ceiling, at the friction time 0.85 ps and at 0.40 ps, with and without
  the contact of section 3.
- **D4.** A ranked table and a recommendation for the gate cell of the next round, or the plain statement that none of
  the candidates works in the model. If none works: what an electrical stage between two cells would have to do.

A second subagent (`gaincheck\`) then writes its own program from the equations, repeats the key numbers of the best
candidate, and tries to break it (grid, time step, smoothing, harmonics kept, noise, the model's limits).

## What will be said

The numbers as they come out. For G1: for each set, the chosen clock, the wave for unequal bits, F, the fluid speed and
the counts, in both codes with the recount; the bridge sets beside this morning's counts. For G2 and G3: what was
computed in one program and repeated by the checker, labelled as that; nothing of it counts as a two-code result until
the next round. A negative answer is an answer.

## Limits known beforehand

One-dimensional cell model; no coupling between neighbouring cells; ideal ports and read; fast voltages change h_ref but
not K and m; the side contact as a uniform shunt without the spreading of current across the width; a model wave that is
about 7 % faster than a kinetic calculation gives, and a friction time of 0.85 ps where measured plasmon lifetimes near a
gate are shorter; strong clocks heat the electrons, which is not in the model.

---

## Added on 23 December 2026, 18:05 JST: after the first sitting of the lanes

Nothing above this line was changed (except the time in its first line, as said there). All four lanes were cut off at
17:22 JST by a usage limit, after about 55 minutes. Their files stayed. The orchestrating session read their notes and
logs and found that the plan left two things open that every lane had to settle for itself, each in its own way. They
are fixed here, so that the two codes can be compared. What had been seen when this was written: the first code's first
rows of all five sets and its test on a finer grid (`first\result.log`, `first\grid_check.log`); the second code's tests
of stage 1, no row of a set; the explorers' notes. So for the first code this is a change after its first rows, and its
report must say so and keep those rows as its first version.

### A. The read of a row with noise in the fluid

With random stress in every grid cell, the density of the last grid cell is not a usable read: it contains a part that
the random stress of the nearest cells makes there, which is no wave and grows on finer grids (found by the second lane
in its linear solution: 1.37 to 1.67 times the reference's noise on 240 cells; the first code's F fell by a quarter from
99 to 198 cells in the set QB0). The reference of the contact test had met the same and read "the density at the wall
that belongs to the wave". This is now the read of every row of stages 2 and 3, with and without noise, in both codes:

    V(t) = m K (h - h_ref) - (m/h) P        at the wall of the read end (total normal stress there)
    Z = phasor of V at the carrier over the read period, divided by m (K + nu^ s),  nu^ = nu0 / (1 + s tau_ee),  s = i w0

- m, K and h are those of the rest state at that end. Without noise this read equals Part VI's y to the accuracy of the
  grid. Each code shows that (largest difference over the noise-free rows) and stores Part VI's y beside it.
- No random stress on a face or node that is a wall.
- Test 5 of stage 1 is made with this read, and once more on twice the number of grid cells: the two grids must agree
  within 3 % plus the chance of the sample. A code whose read at rest changes with the grid does not go on to stage 3.
- The source end of a quarter cell (bridge sets only): the contact test's form stays (density kept while fluid flows
  out), with no random stress within 15 nm of x = 0, because the stress condition that switches there turns random stress
  into work on the cell. If a code can do it at little cost, it runs the bridge sets a second time with the pressure
  kept; those go into extra keys.

### B. The fluid speed in rule 9

With a random force in every grid cell the largest |q/h| of a row has a random part that grows on finer grids (first
code, set QB0: 0.50 on 99 cells, 0.60 on 198; without noise 0.346 on both). That part belongs to lengths far below
v_F tau_ee = 83 nm, on which the fluid model does not hold, and to the largest of very many random numbers. Part VI's
rule was made for a smooth noise wave fed in at one end. For rows with thermal noise of the fluid the rule is therefore:

- a clock is admissible if no output is wrong without noise, no row failed, and the largest fluid speed of the
  **noise-free pair** at that clock is at most **0.36** (16 % under the velocity ceiling; the same limit as in lane C's
  design rule);
- among the admissible clocks the largest smaller F of SUM and CARRY wins, as before.

Reported beside it for every tuning clock and test: the largest |q/h| with noise at any grid point and step (the plan's
first rule), the largest speed of the flow averaged over 40 fs at each grid point (1/25 of the carrier period; this takes
out waves shorter than about 55 nm), and the clock that each of these two would have chosen with the limit 0.386. A row
with noise whose density reaches zero has failed, as before.

### C. Lane C's designs

Lane C found that the levels of the bit matter most. It may give two designs: MC1 with the levels on any S gate between
-0.50 and +1.00, and MC2 with the levels between -0.30 and +0.50, the range that Part VI mapped. Both must pass a
noise-free row of 17 slots with switching bits with a largest fluid speed of at most 0.36 over the whole row, not only
in held states.

### D. How the lanes go on

Each lane is taken up by a new subagent with the same task. It reads the notes and logs of the first sitting, trusts a
result only where a log shows that the run ended, redoes nothing that is finished and still valid under A and B, and
writes its report in a first form before any new run.
