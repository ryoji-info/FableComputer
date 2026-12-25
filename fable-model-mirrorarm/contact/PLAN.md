# Plan of the contact test (first step towards Part VII)

Written by the orchestrating session (Claude Fable 5.2) on 23 December 2026 at about 09:00 JST, before any run of this test.
The author asked for it in these words: "Please test the real contact in both Part VI codes first, and show me the result
before writing the paper." Nothing of it is published. The numbers of this plan are also in `common/plan_values.json`.

## The question

Part VI's half adder was computed with an ideal source end: the density at x = 0 is imposed, as if the contact there had no
resistance. A real metal contact to graphene has one. With such a contact at the source end, in both of Part VI's codes:

1. What is left of the wave that tells the two bit states apart, with and without the drift current?
2. What is left of the drift gain?
3. Does the half adder still give no wrong output with thermal noise, and with how much room?

## What was known when this was planned

Estimates of 20 December 2026, made with small programs of the orchestrating session and of two checkers, none of them one
of Part VI's two codes (`..\part6-ideas`): at the published clocks a contact of 57 ohm um leaves 11
to 15 % of the wave for unequal bits without drift and 5 to 7 % with drift; the drift gain falls from about 6 dB to under
1 dB; a clock of six times the power brings the version without drift back to about 30 %. These are what the test checks.
The two subagents who run Part VI's codes are not given these numbers and do not read that folder.

## The contact

A resistance in series with the source end. With phi = m K (h - h_ref), the model's potential (energy per particle), the
lead at the potential that the gates ask for, and Z_s the resistance of the contact:

    m(0,t) K(0,t) [ h(0,t) - H0(t) ] = - Z_s [ q(0,t) - J ]

- H0(t) = h_ref(0,t) + n(t) is the density that Part VI imposes there: the rest density at the source end, plus the clock's
  swing (clock through the top gate), plus the noise n(t). With Z_s = 0 this is Part VI's source end, h(0,t) = H0(t).
- q - J is the current through the contact beyond the bias. The steady voltage that the bias current drops across the
  contact is taken as supplied by the bias source; it does not enter.
- Z_s = R / 169.75 ohm um in model units (PHIU = m* SU^2 / e = 0.634014 V; ZU = PHIU / (e n0 SU) = 169.75 ohm um). The wave
  impedance of the unshifted S stretch, m K / sqrt(K h), is 0.6009 = 102.0 ohm um.
- R is the same for both bit states and does not depend on frequency. (A contact whose resistance follows the density under
  it, R as n^-1/2, is run on held states at 57.2 ohm um only.)
- Viscous stress at the source end: zero while fluid flows in (two waves enter, two conditions); no condition while fluid
  flows out (one wave enters; the contact law is the one condition). On held states, one variant: the pressure form of
  Part VI's `control/source_forms.py` with H0 replaced by H0 - Z_s (q - J) / (m K).

Values of R (ohm um): 0, 10, 20, 30, 45, 57.2, 100, 150, 200. What they stand for, from sources read on 20 December 2026 and
checked again in this test by a fourth subagent: 57.2 is the ballistic limit of one perfect contact at 10^12 cm^-2; 100 to
200 are good published one-dimensional contacts at this density; 20 to 45 are the lowest published values, reached at higher
density under the contact.

## The ends of the cell otherwise

Every run of this test, also at R = 0, sets its conditions at the ends themselves and in the right number:

- all conditions of the source end at x = 0 itself (Part VI's second code sets the density half a grid cell outside);
- the drain condition q = J at x = L itself (the second code sets it half a grid cell outside);
- in the first code, the mirror of the current at x = 0 follows the mass balance (it is even in Part VI's runs);
- in the second code, the state at x = 0 is taken at the middle of the time step.

These are the corrections found for Part V's codes on 20 to 23 December 2026 (`fable-model-dualgate/source_end/`, public). The
files of Part VI's package are not changed; each code is changed in memory, as `control/source_forms.py` does.
One regression per code keeps the published way: with the new module loaded and switched to Part VI's own conditions, stored
rows must come out again to rounding.

## What is run

Everything as in Part VI's final design (main cell 5/5/5, bit levels -0.20 / +0.40 on the source-side S gate, drain-side S
gate at 0, slot, clock window, switching edge, read ends, read rules of Appendix C), in two designs: **N**, no drift, and
**D**, the final design's drift of 0.5 of each code's own threshold. Three programs: Part VI's first code, its second code,
and a reference (the third program of Part VI's Section 6.11 with the contact, and a linear solution in the frequency domain).
Each of the three is run by its own subagent, and none of them sees another's numbers before it has stored its own.

**Step 1, held bit states without noise** (three slots, the third one read), all nine values of R:
N at the clocks 0.060, 0.100, 0.140, 0.200, 0.260, 0.320, 0.400; D at 0.060, 0.100, 0.140, 0.200, 0.260, 0.320.
Read: sizes and phases of the two drain waves, the wave for unequal bits, the largest fluid speed. On a second, finer grid
at R = 0 and 57.2. Small signal (clock 0.002) at 0, 0.5 and 0.7 of the threshold for the drift gain.

**Step 2, noise at rest** (no clock, no drift, each bit level held, 8 rows of 17 slots per level and R): the root mean
square of the drain phasor per unit of source noise, k(R). It sets the noise of rule B below.

**Step 3, tuning rows and the choice of the clock**, each code from its own rows: per clock one noise-free pair and 8 pairs
with thermal noise (128 counted slots). N at R = 20, 57.2, 100, 150 with the clocks 0.140, 0.200, 0.260, 0.320, 0.400; D at
R = 57.2 with the clocks 0.060, 0.100, 0.140, 0.200, 0.260. At R = 0 the rows of `control/source_rows.py` with their stored
seeds: D at 0.060, N at 0.120 and 0.140.
Choice by Part VI's rule (Appendix C, rules 1 to 9, unchanged): no wrong output without noise; largest fluid speed of the
thermal tuning rows at most 0.386; with drift the slowest wave against the drift at least the Fermi velocity, as the study
computed it; among these the clock with the largest smaller F of SUM and CARRY. If the best clock is the last of the list,
the result says "at the end of the list". If none is admissible, the result says so and gives the best one anyway, marked.

**Step 4, test rows** at the chosen clock, new seeds, frozen axes, thresholds and read end: with thermal and with twice
thermal noise, first code 20 and 10 pairs (320 and 160 slots), second code 64 and 64 pairs (1,024 and 1,024 slots). At
R = 0 also three and four times thermal noise (32 and 32 pairs), as in Part VI's Table B10.

A clock above 0.140 was never used in Part VI. At such swings the model's assumption that the clock moves the reference
density while stiffness and mass stay those of the rest density is stronger than before; the list therefore ends at 0.400.

## Noise

Part VI adds noise to the density imposed at the source end, of a size taken over from Part V. With a contact this noise
stands in series with the contact, n(t) in H0(t) above. Two rules for its size:

- **Rule A, Part VI's size unchanged** (0.0038 first code, 0.00384 second code). The noise at the drain then falls with the
  contact as the signal does. Run on the tuning rows of N at R = 57.2 and 100 only, for comparison.
- **Rule B, the thermal noise of the cell kept** (main rule). A cell in thermal equilibrium has a noise at its drain that
  equipartition fixes; a contact changes its spectrum, not its total. The reference subagent computes sigma_T(R), the root
  mean square per quadrature of the drain phasor read over one carrier period, from the fluctuation-dissipation theorem at
  353 K, mean square over both bit states. The size of the source noise is then, in each code,
      A_n(R) = A_n(0) x [sigma_T(R) / sigma_T(0)] x [k(0) / k(R)],
  with A_n(0) Part VI's size and k from that code's step 2. At R = 0 rule B is Part VI's rule. The cell width at which Part
  VI's size equals the thermal noise of the ideal cell follows from sigma_T(0) and is reported (earlier estimate 0.6 to
  0.7 um; a cell four times wider has half the noise).
  With drift the cell is not in equilibrium; the same A_n(R) is used there, and the drift acts on it as on the signal.

Tones, bands and seeds of the noise as in each code's rounds 2 and 3. Seeds: `common/plan_values.json`; none was used in
Part VI's control.

## What will be said

The numbers as they come out, for each contact, design and code: what is left of the wave for unequal bits at the published
clock; the clock that the rule chooses and the wave, the margins, F and the fluid speed there; the counts of wrong outputs;
the drift gain. "Works" means: no wrong output without noise, and none in the test rows with thermal noise. If the half
adder fails with a real contact, the result says so and at which contact it starts to fail. Where the two codes and the
reference disagree by more than a few percent, the result gives all three and does not pick one.

## Limits known beforehand

One-dimensional cell model; a contact that is a pure resistance, the same at all frequencies; noise as a source in series
with it, of a size matched to the thermal noise at the drain and not a noise of the fluid itself; ideal drain end, ideal
ports and read; clocks up to 0.400 of the rest density.

---

## Added on 23 December 2026, 12:30 JST: after steps 1 and 2, before any row of steps 3 and 4

Nothing above this line was changed. Steps 1 and 2 are done (reports in `first\`, `second\`, `ref\`, `physics\`).
No row with a clock and noise together had been run when this was written, except tiny trial jobs of the two drivers
(2 pairs, Part VI's noise size), whose counts are not used.

### What steps 1 and 2 gave, in short

- The three programs agree. Wave for unequal bits at the published clocks, first code / second code / third program:
  no contact N 0.2934 / 0.2923 / 0.2923, D 0.3982 / 0.3943 / 0.3965; at 57.2 ohm um N 0.0377 / 0.0373 / 0.0375 (12.9, 12.8,
  12.8 %), D 0.0231 / 0.0230 / 0.0231 (5.8 %); at 100 ohm um 7.0 to 7.1 % and 2.7 %; at 150 ohm um 5.1 % and 1.7 %.
  Over all held states with a fluid speed of at most 0.386 the three differ by at most about 1 % (check of the
  orchestrating session on the stored files).
- Drift gain at half the threshold, level 0: 6.33 / 6.29 / 6.33 dB without a contact, 0.54 dB at 57.2 ohm um in all
  three, -0.06 dB at 100 ohm um.
- Noise at rest: k(0)/k(R) without the scatter of the seeds is 1.665, 2.934, 4.435, 6.209 (first code) and 1.666, 2.936,
  4.438, 6.215 (second code) at 20, 57.2, 100, 150 ohm um; the reference's linear solution has 1.662, 2.926, 4.422, 6.190.
  Thermal noise sigma_T(R)/sigma_T(0): 0.929, 0.837, 0.766, 0.710, 0.669 at 20, 57.2, 100, 150, 200 ohm um, two methods
  within 0.11 %. Part VI's noise size is the thermal noise of a cell 0.69 um wide, at rest.
- The earlier estimates quoted above (11 to 15 %, 5 to 7 %, under 1 dB, about 30 % with a stronger clock) are confirmed.
  Both code subagents had read them in this plan, so the test was not blind to them; the reference had read the earlier
  programs as allowed.

### Changes for steps 3 and 4, with the reason for each

1. **One table of noise sizes for both codes.** The plan asked for k "from that code's step 2". Measured on 8 rows, k
   carries about 4 % of chance from the seeds, and the plan gave each contact other seeds, so the chance would not drop
   out of rule B. Without it each code's k equals the reference's linear k within 0.4 %. Rule B therefore takes
   sigma_T and k from the reference's functions (`common/noise_sizes.py`, output `common/noise_sizes.json`; for the nine
   contacts of the plan it repeats `ref/noise_ref.json` to the last digit):

   | set | A_n / A_n(0) | first code (0.0038) | second code (0.00384) |
   |---|---|---|---|
   | 20 ohm um | 1.5441 | 0.005868 | 0.005929 |
   | 57.2 | 2.4488 | 0.009305 | 0.009403 |
   | 100 | 3.3878 | 0.012873 | 0.013009 |
   | 150 | 4.3920 | 0.016690 | 0.016865 |
   | 200 | 5.3302 | 0.020255 | 0.020468 |
   | 65, contact follows the density with the exponent 0.5 (72.67 for bit 0, 54.94 for bit 1) | 2.5952 | 0.009862 | 0.009966 |
   | 150, contact follows the density with the exponent 0.26 (158.96 / 137.44) | 4.3738 | 0.016620 | 0.016795 |

   Rule A keeps Part VI's size. With drift the same sizes are used, as planned.

2. **Contact values: 65 ohm um is added** to the held states, as the tenth value (index 9, so every seed of the plan
   stays). Reason, from the physics check: 57.2 is the limit of one perfect contact at zero temperature; at 353 K a
   perfect contact on this cell has about 65 (74 under bit 0, 55 under bit 1). Labels to be used from now on:
   10 to 45 "what if" (below any metal contact at this density; a tuned end without a contact can show 19 to 35);
   57.2 "limit of any metal contact at 10^12 per cm^2, reached at zero temperature"; 65 "a perfect contact at 353 K";
   100 "lowest reported for one-dimensional contacts, density not stated"; 150 "a good one-dimensional contact as made
   (measured at 2.5 to 3 x 10^12)"; 200 "the same kind of contact at the cell's own density (190 to 200, read from a
   curve)". The plan's sentence that 100 to 200 are published "at this density" holds for 190 to 200 only.
   The result leads with 150 and gives 57.2 and 65 as the bound.

3. **A contact that follows the density under it** was planned on held states at 57.2 ohm um only. There it changes the
   wave for unequal bits by +39 % (N) and -9 % (D) in all three programs. The physics check expects, from a simpler line
   and from a kinetic calculation, a change of the opposite sign from 100 ohm um on, and reads the exponent 0.26 (0.06
   to 0.46) from a measured curve. So the law R(bit) = R x (rest density of the bit at x = 0)^(-a) is now run on held
   states with a = 0.26 and a = 0.5 at 57.2, 65, 100, 150 and 200 ohm um, all held clocks, both designs, in all three
   programs. The reference finds out why the simpler line and the three programs differ.

4. **Sets with noise** (tuning rows, choice of the clock, test rows). The plan's own sets are kept: N at 20, 57.2, 100,
   150; D at 57.2; without a contact D at 0.060 and N at 0.120 and 0.140; rule A on the tuning rows of N at 57.2 and 100.
   Added, each with the clocks of its design's list:
   - N at 200 ohm um (a real contact at the cell's own density);
   - D at 150 ohm um with the clocks 0.100, 0.140, 0.200, 0.260, 0.320 (Part VI's final design with the value the
     result leads with);
   - N and D at 65 ohm um with the exponent 0.5: the perfect contact at 353 K, which is the bound;
   - N at 150 ohm um with the exponent 0.26.
   The physics check advised to drop the set at 20 ohm um if time were short. Time is not short, so it stays.

5. **Test rows of the first code: 64 and 64 pairs**, as the second code (the plan had 20 and 10). Reason: the first code
   runs 684 rows in five minutes, and the estimate from the held states is about one wrong SUM in a thousand slots at
   57.2 ohm um, which 320 slots could not show.

6. **Step 4b, added.** Where a set's test rows with thermal noise show any wrong output, the same test is run with half
   and with a quarter of the noise size (the thermal noise of cells 4 and 16 times wider), 64 pairs each, new seeds, the
   same frozen axes, thresholds, read end and clock. This says how wide a cell would have to be. Where the thermal rows
   show none, step 4b is not run.

7. **More drift, small signal only.** Clock 0.002, J = 0.123 (0.286 of the Fermi velocity; about 1.03 times the
   threshold of the ideal cell, and the largest drift that Part VI's own rule allows with bit 0), at 20, 57.2, 65 and
   100 ohm um, levels 0, -0.20, +0.40. Reason: a contact moves the threshold up, and a reader will ask whether more
   drift brings the gain back. No held states and no noise rows at this drift.

8. **Rule B with the clock on.** Found by the reference (third program, random forces in the fluid, six states): the
   thermal noise at the drain does not change with the clock, but the source noise of rule B reaches the drain weaker:
   0.66 of the thermal noise without a contact at the clock 0.140, 0.99 at 57.2 and 0.140, 0.82 at 57.2 and 0.320.
   Rule B is kept as planned. The reference repeats this check at the clocks that the sets are likely to choose, and the
   result gives the factor next to every count. The rows with twice the noise cover a factor down to 0.5.

9. **Seeds of the added rows**, by the plan's formulas with: r = 9 for 65 ohm um; + 40,000,000 e for the contact law
   (e = 1 exponent 0.5, e = 2 exponent 0.26); + 6,000,000 w on the test base for step 4b (w = 1 half, w = 2 a quarter
   of the noise, with m = 1). Every driver checks that all seeds differ and that none is in Part VI's package.

### What will be said, added

Unchanged: "works" means no wrong output without noise and none in the test rows with thermal noise. Added: for every
set that does not work, the result of step 4b; next to every count the factor of point 8; the held-state numbers of
the two contact laws as a range; and that the three programs are three solutions of one model, so their agreement says
nothing about the model itself.

### Limits, added

From the physics check: the strong clocks heat the electrons (estimate 120 to 210 K at the clock 0.400, good to a factor
of 2 to 3); the bias current heats the contact and drops 13 to 45 mV there; the model's wave is about 7 % faster than a
kinetic calculation gives; from 100 ohm um on the wave for unequal bits is a small difference of two nearly equal waves,
so anything that shifts their sizes by 10 to 20 % (the contact's density law, or how the clock's voltage becomes a density
swing for each bit) changes it strongly. From the reference: the model's viscous force at a density step is not a pure
loss (it lets in 8 to 12 % of the clock's power without a contact, 2 to 3 % at 57.2 ohm um); without a contact and with
strong clocks the equations have no solution (the density reaches zero), in the two codes too (the drain runs dry).
