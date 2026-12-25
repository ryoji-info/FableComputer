# Part VI's second code with a real contact at the source end

Contact test for Part VII, steps 1 and 2 of PLAN.md, and the driver for steps 3 and 4. Subagent "second" (Claude Opus 5.6), 23 December 2026.
Every number comes from runs of this folder unless the text says otherwise. Units are the model's: density in units of the rest density, speed in units of
2.3312e6 m/s, one unit of resistance = 169.75 ohm um. "The wave" is the drain phasor of the density.

## 1. Result in short

All on 240 grid cells, read end 42.864; the drift gain with the clock on all the time. **100 % is this code's own ideal end** (0 ohm um) with all corrections of the plan, not Part VI's published
rows. The published ends give smaller waves for unequal bits: at the read end 38.864 0.2665 (N) and 0.3727 (D), against 0.2924 and 0.3954 here.

| contact (ohm um) | N, clock 0.140: unequal-bit wave, % of no contact, angle, fluid speed | D, clock 0.060: the same | N, clock 0.320: wave, % of the published clock without a contact, fluid speed | drift gain at 0.5 of the threshold (dB), level 0 / -0.20 / +0.40 | at 0.7 | noise at rest k(R): rows, tones |
|---|---|---|---|---|---|---|
| 0 | 0.2923, 100.0 %, 31.1 deg, 0.386 | 0.3943, 100.0 %, 60.1 deg, 0.355 | 0.3143, 107.5 %, 0.750 | 6.29 / 7.13 / 2.51 | 10.85 / 9.23 / 4.03 | 2.488, 2.553 |
| 10 | 0.1854, 63.4 %, 24.2 deg, 0.312 | 0.1859, 47.2 %, 35.0 deg, 0.273 | 0.2360, 80.7 %, 0.632 | 3.48 / 4.47 / 1.68 | 5.50 / 6.72 / 2.66 | 1.917, 1.916 |
| 20 | 0.1171, 40.1 %, 17.8 deg, 0.257 | 0.0962, 24.4 %, 20.5 deg, 0.222 | 0.1866, 63.8 %, 0.534 | 2.26 / 3.07 / 1.13 | 3.54 / 4.72 / 1.81 | 1.535, 1.533 |
| 30 | 0.0788, 27.0 %, 13.1 deg, 0.215 | 0.0575, 14.6 %, 12.7 deg, 0.190 | 0.1471, 50.3 %, 0.460 | 1.55 / 2.20 / 0.76 | 2.44 / 3.42 / 1.24 | 1.266, 1.275 |
| 45 | 0.0496, 17.0 %, 8.6 deg, 0.171 | 0.0325, 8.2 %, 6.5 deg, 0.160 | 0.1048, 35.9 %, 0.378 | 0.89 / 1.37 / 0.39 | 1.43 / 2.17 / 0.68 | 1.038, 1.016 |
| 57.2 | 0.0373, 12.8 %, 6.3 deg, 0.145 | 0.0230, 5.8 %, 3.7 deg, 0.145 | 0.0816, 27.9 %, 0.328 | 0.54 / 0.92 / 0.19 | 0.91 / 1.49 / 0.38 | 0.866, 0.870 |
| 100 | 0.0206, 7.0 %, 2.5 deg, 0.094 | 0.0107, 2.7 %, 0.1 deg, 0.118 | 0.0456, 15.6 %, 0.219 | -0.06 / 0.11 / -0.15 | -0.01 / 0.25 / -0.16 | 0.569, 0.575 |
| 150 | 0.0148, 5.1 %, 1.0 deg, 0.067 | 0.0067, 1.7 %, -0.7 deg, 0.105 | 0.0332, 11.4 %, 0.155 | -0.26 / -0.20 / -0.27 | -0.34 / -0.24 / -0.35 | 0.414, 0.411 |
| 200 | 0.0125, 4.3 %, 0.5 deg, 0.052 | 0.0053, 1.3 %, -0.6 deg, 0.098 | 0.0282, 9.7 %, 0.120 | -0.31 / -0.28 / -0.29 | -0.42 / -0.39 / -0.40 | 0.316, 0.319 |

- **The wave that tells the bits apart** falls to 12.8 % (N, clock 0.140) and 5.8 % (D, clock 0.060) with a contact of 57.2 ohm um, to 7.0 % and 2.7 % with 100 ohm um. The
  cell with drift loses more.
- **A stronger clock** brings part of it back. N with 57.2 ohm um and the clock 0.320 reaches 27.9 % of the published wave at a largest fluid speed of 0.328. The clock 0.400
  gives 32.1 %, but its speed of 0.410 is above the 0.386 of rule 9. (Held states without noise; the choice of the clock belongs to step 3.)
- **The phase control goes first.** The two bits turn the phase by 31 (N) and 60 degrees (D) against each other without a contact, by 6.3 and 3.7 degrees with 57.2 ohm um. What is
  left there is to about half (N) or nearly all (D) a difference of the two sizes. It sits on a wave common to both bits that is 6.5 (N) and 4.9 times (D) as large (table in
  section 4).
- **The drift gain** at 0.5 of the threshold falls from 6.3 dB to 0.5 dB with 57.2 ohm um (level 0), and it is gone at about 100 ohm um. Above that the drift weakens the wave by a few
  tenths of a dB.
- **The noise at rest** falls less than the signal: k(57.2)/k(0) = 0.34 to 0.35. *Inferred from these numbers, not run:* for N at its published clock the signal over the noise falls to
  about 0.37 of its value without a contact even with Part VI's noise size (rule A). Rule B has more noise.
- This agrees with the estimates that PLAN.md quotes (11 to 15 % and 5 to 7 % of the wave, a gain under 1 dB, about 30 % with six times the clock power). I had read them before; see
  section 9.
- **No result:** D, bit 1, without a contact at clocks of 0.200 and more, and with 10 ohm um at 0.260 and more. The drain runs empty there.

## 2. The ends of the cell as coded (`contact_second.py`)

No file of the package is changed. The module takes the package's own time step from its source text (`va_h_core.py`, `step_RMp`) and replaces the two ends in memory.

**Source end, x = 0.** u is the fluid speed there, c^2 = K h, k = nu0/tau_ee, D = c^2 + k - u^2. The equations carry three waves, with speeds that solve

    l^3 - 2 u l^2 - D l + k u = 0 :    fast into the cell l > 0,   fast out of the cell g < 0,   slow s u with s = - k/(l g).

The state inside the cell is continued in a straight line to x = 0. This gives (hi, qi, Pi): density and current from the first two cells, viscous stress from the
first two inner faces. Only waves that enter the cell may be added to it:

    (h, q, Pi) at x = 0  =  (hi, qi, Pi) + a (1, l, Pl) + b (1, s u, Ps),        Pl = - k (1 - u/l),   Ps = - k - l g.

    contact law            m K [h - H0(t)] = - Z (q - J),       Z = R/169.75,  H0 = h_ref(0,t) + n(t),  m = sqrt(h_s(0))
    fluid flows in, u > 0  two waves enter:  the contact law and Pi = 0 give a and b
    fluid flows out        one wave enters:  b = 0,   a = - [m K (hi - H0) + Z (qi - J)] / (m K + Z l);   no condition on the stress, which is then Pi + Pl a
    pressure form          only while fluid flows out:  K h^2/2 - Pi = K H^2/2 with H = H0 - Z (q - J)/(m K), solved for a with four Newton steps

*Place and time.* All of this holds at x = 0 itself, not in a ghost cell. The state is taken at the middle of the time step: a first state from the start of the
step, the whole step with it, then a second state from the first two cells half-way through the step and from H0 half a step later. The first cell is stepped
again with the second state.

**Drain end, x = L.** q = J at x = L itself: the ghost cell beyond the end holds 2 J - q, so the flux through x = L is exactly J. The same current stands in the
fluid speed that the viscous stress takes. There is no condition on the stress.

*Why this form.* If the density at the end is set from the current found one stage before, h = H0 - Z (q - J)/(m K), an error of the current comes back multiplied by
about Z c/(m K), and the update runs away near and above Z = m K/c = 102 ohm um. Here the wave that leaves the cell gives the second relation between h and q, and
both are solved together. Nothing is fed back from an earlier stage. The denominator m K + Z l is positive for every Z >= 0. Z = 0 gives the ideal end, and Z
without limit gives q = J. The form has run at 1000 ohm um in the cell (T6) and at 1000 times the wave impedance in a uniform cell (T3).

*Two conditions at all times*, Part VI's published way, cannot be kept together with a contact: while fluid flows out the two equations can become dependent (T0,
check 2, gives densities from -134 to 254 there). The module allows that form only without a contact.

*Switches* per row: `R`; `Rlaw` = p gives R times (rest density at x = 0)^-p; `form` density, pressure or both_end; `drain` end or published; `face` mid or start.
For a whole batch `published=True` gives Part VI's own engine, untouched.

`contact_fast.py` is the same step written with fewer operations. Step 2, T6 and the driver use it; step 1 used `contact_second.py`. T7 compares the two.

## 3. Tests

| Test | Passed | In short |
|---|---|---|
| T0 quick checks of the module | yes | conditions met to 1e-12 from 0 to 1e6 ohm um; the package's own forms repeated to 2e-13 |
| T1 regression | yes | 24 stored rows of 17 slots and 4 held states come out again; largest difference 1.4e-15 |
| T2 no contact, corrected ends | yes | wave for unequal bits within 0.3 % (240 cells) of the third program; the corrections move it by +0.3 % and +0.6 % |
| T3 reflection | yes | largest difference from the theory 0.0003 on 240 and 0.0002 on 480 cells |
| T4 power balance | in part | brief's form: 0.05 to 0.7 % with a contact, but 1.5 % at 57.2 ohm um, clock 0.140, bit 0; it leaves out two terms of third order, and with them every case with a contact is within 0.43 % |
| T5 grid | yes | 240 against 480 cells at 57.2 ohm um: wave for unequal bits -0.22 % (N, 0.140) and +0.04 % (D, 0.060) |
| T6 stability | yes | 16 rows of 17 slots at 200 and 1000 ohm um, none blew up |
| T7 graphics processor | yes | CUDA graph against processor after 64,992 steps: 6e-15; the faster step against the reference step 5e-10, all of it from the way the time is added up |
| T8 the driver | yes | reader and row builder agree with the package's stored rows; the tiny job ran from end to end |

### T0 Quick checks (`t0_quick.py`, logs/t0_quick.log)
1. Wave speeds in closed form against numpy.roots, 4,000 random states: 2.3e-15.
2. Conditions at x = 0 for resistances from 0 to 1e6 ohm um and random states: contact law met to 9.6e-13 (inflow) and 7.4e-13 (outflow), pressure form to 5.0e-13.
3. With the drain and the time of `control/source_forms.py` the module repeats that file's step over 11,808 steps: form density 5.5e-14 (drain) and 2.4e-13 (fluid
   speed), form pressure 5.1e-15 and 3.4e-15. *The first try of this check failed* for rows with drift (2.8e-7): I had searched their steady state with the corrected
   drain. The start state now follows the drain that a row asks for.
4. The steady state stays: after 1,696 steps the density has moved by 1.3e-8 to 1.4e-8, at 0, 57.2 and 1000 ohm um alike.

T0, T2, T3 and T4 first ran before the last change of `contact_second.py` (09:28, an option for the faster step). I ran T0, T3 and the 240-cell parts of T2 and T4 again with the final module
(`t2_again.py`, `t4_again.py`): the same numbers, T2 and T4 to the last bit. T2 and T4 on 480 cells were not run again.

### T1 Regression (`runs.py t1_held t1_rows`, `t1_read.py`, logs/t1_read.log)
Module loaded, switched to Part VI's published conditions, graphics processor. Rows: from `phase/r3/runs/arm_A.json` the groups G09 (noise-free pair, tuning pairs 1
and 2) and D1_test (thermal pairs 1 and 2, four times thermal pair 301); from `control/second/tune.json` the groups C5 (clock 0.140) and C4 (clock 0.120), each the
noise-free pair and tuning pairs 1 and 2. Largest difference over all slots and read ends: 1.1e-15 of a phasor, 1.4e-15 of a largest fluid speed. The 12 rows of the
control are the same to the last bit. The four held states of `control/source_closure_second.json`, form "both": 4.7e-16 and 1.1e-15.

### T2 No contact, corrected ends (`runs.py t2_120 t2_240 t2_480`, `t2_read.py`, `t2_drift.py`, logs/t2_read.log, logs/t2_drift.log)
Read end 38.864, third slot, as in the stored files. The stored results of `source_closure_second.json` come out again with the settings of `source_forms.py`: form
density to 4.0e-15 (240 cells) and 7.8e-16 (480), form pressure to 4.5e-16.

Change against these stored results, form density, 240 cells (480 cells in brackets):

| | N 0.140, bit 0 | N 0.140, bit 1 | D 0.060, bit 0 | D 0.060, bit 1 | unequal bits N | unequal bits D |
|---|---|---|---|---|---|---|
| drain condition at x = L alone | +0.09 %, +0.59 deg | -0.13 %, +0.79 deg | +0.80 %, +1.02 deg | -0.71 %, +1.50 deg | +0.54 % (+0.32) | +1.02 % (+0.54) |
| state at mid-step alone | -0.01 %, -0.04 deg | +0.11 %, -0.19 deg | -0.22 %, -0.14 deg | +0.14 %, -0.35 deg | -0.39 % (-0.25) | -0.40 % (-0.31) |
| both | +0.09 %, +0.54 deg | -0.06 %, +0.64 deg | +0.59 %, +0.87 deg | -0.57 %, +1.16 deg | +0.26 % (+0.11) | +0.63 % (+0.26) |

Form pressure, both corrections: unequal bits +0.86 % (N) and +0.88 % (D) on 240 cells, +0.31 % and +0.45 % on 480. The place of the density (x = 0 and not the ghost
cell) is already right in `source_forms.py`; Part VI's published rows differ from the corrected ones by much more, for example 0.4790 against 0.5163 for N, bit 0, and the
largest fluid speed 0.308 against 0.386.

Against the stored third program (`control/source_third.json`, 400 cells), form density:

| | N, bit 0 | N, bit 1 | D, bit 0 | D, bit 1 | unequal bits N | unequal bits D |
|---|---|---|---|---|---|---|
| `source_forms.py`'s way, 240 cells | +0.07 %, -0.49 deg | +0.44 %, -0.62 deg | -0.24 %, -0.71 deg | +1.44 %, -1.53 deg | -0.01 % | -0.87 % |
| corrected ends, 240 cells | +0.16 %, +0.05 deg | +0.39 %, +0.02 deg | +0.36 %, +0.16 deg | +0.87 %, -0.37 deg | +0.25 % | -0.25 % |
| corrected ends, 480 cells | -0.10 %, -0.01 deg | -0.13 %, +0.05 deg | -0.05 %, +0.13 deg | +0.17 %, -0.39 deg | +0.05 % | -0.73 % |

The largest fluid speed agrees within 0.6 %, except for N, bit 1, where this code gives 2.1 to 2.4 % less. The third program ran design D with the drift 0.05975, this
code with 0.059611; that alone is +0.17 % of its wave for unequal bits and -0.07 deg of bit 0. The errors do not fall with a clean power of the grid spacing (N, bit
0: 0.5169, 0.5163, 0.5149 on 120, 240, 480 cells), so I give no limit for a fine grid as a result. T2 has the time step of the stored files (m = 1704), step 1 has m = 1751 as Part VI's rows.
That alone changes the wave for unequal bits by +0.06 % (N) and +0.09 % (D), and a single wave by at most 0.22 %.

### T3 Reflection at the contact (`t3_reflection.py`, logs/t3_reflection.log)
Uniform cell, no friction, viscosity, drift or gate shift; a smooth pulse of height 1e-4 runs into the source end. A wave running out has q = - c h', one running in
q = + c h' (h' the change of the density). With density A out and B in, the contact law m K (A + B) = - Z c (B - A) gives

    B/A = (Z - Z0)/(Z + Z0),    Z0 = m K/c = m K/sqrt(K h) = 0.60086 = 102.00 ohm um ;    for the current the sign is the opposite.

So the ideal end sends the density back with the sign turned, a contact of 102 ohm um sends nothing back, and a larger one sends it back with its sign kept.

| Z/Z0 | 0 | 0.2 | 0.5 | 1 | 2 | 5 | 1000 (extra) |
|---|---|---|---|---|---|---|---|
| theory | -1.00000 | -0.66667 | -0.33333 | 0.00000 | +0.33333 | +0.66667 | +0.99800 |
| 120 cells, difference | +0.00123 | +0.00080 | +0.00040 | +0.00003 | -0.00032 | -0.00067 | -0.00100 |
| 240 cells, difference | +0.00032 | +0.00020 | +0.00010 | +0.00003 | -0.00003 | -0.00007 | -0.00012 |
| 480 cells, difference | +0.00022 | +0.00013 | +0.00007 | +0.00003 | +0.00001 | -0.00001 | -0.00002 |

What is left on the finest grid is the height of the pulse, not the contact: at Z = 0 the difference by area is 2.3e-3, 2.3e-4, 2.3e-5, 2.3e-6 for heights 1e-3 to 1e-6.

### T4 Power balance (`t4_power.py`, logs/t4_power.log)
No drift, clock on all the time, settled state, mean over a carrier period, every time step summed. G power fed in by the clock through the gates (integral of
m K a dh/dt), then friction, viscous loss (work at the source end included), and Z times the mean square of the current through the contact. Sum of the losses over G,
minus 1, on 480 cells (240 in brackets):

| contact | clock | bit | friction | viscous | contact | brief's balance | with the third-order terms |
|---|---|---|---|---|---|---|---|
| 57.2 | 0.010 | 0 | 20.9 % | 7.6 % | 71.3 % | -0.16 % (-0.24) | -0.15 % (-0.23) |
| 57.2 | 0.010 | 1 | 17.0 % | 6.3 % | 76.4 % | -0.28 % (-0.43) | -0.28 % (-0.43) |
| 57.2 | 0.140 | 0 | 20.7 % | 7.4 % | 70.4 % | **-1.50 %** (-1.54) | -0.21 % (-0.25) |
| 57.2 | 0.140 | 1 | 17.0 % | 6.3 % | 76.1 % | -0.57 % (-0.70) | -0.30 % (-0.43) |
| 200 | 0.010 | 0, 1 | 7.5, 5.9 % | 2.8, 2.4 % | 89.6, 91.6 % | -0.05, -0.09 % | the same |
| 200 | 0.140 | 0, 1 | 7.5, 5.9 % | 2.8, 2.4 % | 89.5, 91.6 % | -0.13, -0.11 % | -0.08, -0.11 % |
| 0 | 0.010 | 0, 1 | 72.9, 72.4 % | 26.2, 26.3 % | 0 | -0.85, -1.31 % | -0.53, -1.21 % |
| 0 | 0.140 | 0, 1 | 52.4, 59.4 % | 18.9, 24.7 % | 0 | -28.8, -15.9 % | -0.64, -0.92 % |

The 1 % is reached with a contact, except for bit 0 at the published clock in the brief's form. What limits it: (a) the brief's balance is that of a small wave. The
fluid also carries its kinetic energy m q u^2/2 through the source end, a term of third order in the wave. It takes 1.4 % of the power at 57.2 ohm um and the clock
0.140, and 29 % without a contact. (The other term of third order comes from the change of the mass along the cell: 0.1 % and 1.1 %.) (b) Without a contact 0.5 to 1.2 % stay open on 480 cells and 0.8 to 1.9 % on 240; that is loss of the scheme on the grid, mostly
viscous loss that a finer grid resolves better. With a contact both are small, because most of the power goes into the contact.

### T5 Grid (`runs.py held_240 held_480`; the full grid table is at the end of section 4)
Held states at 57.2 ohm um, read end 42.864, 240 against 480 cells:

| | wave for unequal bits | bit 0 | bit 1 | largest fluid speed bit 0, bit 1 |
|---|---|---|---|---|
| N, 0.140 | 0.03733 / 0.03725, -0.22 % | 0.2576 / 0.2571, -0.16 %, -0.08 deg | 0.2316 / 0.2311, -0.20 %, -0.11 deg | 0.1453 / 0.1451, 0.0904 / 0.0902 |
| D, 0.060 | 0.02300 / 0.02301, +0.04 % | 0.1233 / 0.1231, -0.18 %, -0.12 deg | 0.1015 / 0.1013, -0.18 %, -0.05 deg | 0.1452 / 0.1450, 0.1010 / 0.1010 |

At all clocks with 57.2 ohm um the change is at most 0.4 %. Without a contact it is at most 0.6 % up to the clock 0.140, but -1.3 % (0.260), -0.9 % (0.320) and -3.6 % (0.400) for N at
stronger clocks, where the fluid is nearly as fast as the waves.

### T6 Stability (`runs.py t6`, `t6_read.py`, logs/t6_read.log)
Rows of 17 slots (863,520 steps) with thermal noise 0.00384, both arms, at 200 and 1000 ohm um: N at 0.140 and 0.400, D at 0.060 and 0.320. None of the 16 rows blew up.
First and second half of a row give the same mean wave within 0.0016 (2.3 % for D at 0.060 and 200 ohm um, below 1 % for N), which is what the noise of a few slots does. The slots of one
bit scatter by 0.002 at 200 and by 0.0005 at 1000 ohm um. So nothing grows along a row.

### T7 Graphics processor (`t7_gpu.py`, logs/t7_cpu.log, logs/t7_gpu.log)
Eight rows: both designs, contacts from 0 to 1000 ohm um, switched and held levels, noise, the clock in the slot window, on all the time and off, and one contact that follows the density.
64,992 steps (one slot and the edge into the next) at 240 cells. Largest differences:

| | drain wave (size 0.87) | largest fluid speed | density at the end |
|---|---|---|---|
| CUDA graph against processor, `contact_second.py` | 5.0e-15 | 5.3e-15 | 1.4e-14 |
| CUDA graph against processor, `contact_fast.py` | 6.0e-15 | 5.3e-15 | 5.8e-15 |
| `contact_fast.py` against `contact_second.py`, on either | 5.0e-10 | 6.8e-10 | 7.0e-09 |
| the same with the time added step by step (`t7_time.py`, processor) | 1.6e-13 | 3.8e-13 | |

The 5e-10 is not an error of the step. The package adds the time step to the clock time one by one; the faster form does it in blocks of 32 steps, so the two clock times differ by 9e-11. With
the same way of adding, the two forms agree to 1.6e-13. The graph is replayed in blocks of 32 steps, as in `second_rows.py`.

### T8 The driver (`drive_rows.py`, logs/t8_driver_selftest.log, logs/t8_driver_tiny.log, folder rows_tiny/)
1. Its reader, given the package's stored rows of `control/source_rows/second.json` and `second_next.json`, repeats the package's own reading (`read.json`): 168 numbers
   (read ends, sizes, margins, F, wrong counts, lowest right levels, fluid speeds of both designs), largest difference 3.6e-15. Rule 9 on these rows chooses the clock 0.120
   without drift (0.140 has the fluid speed 0.405). The slowest wave against the drift comes out as 1.184 and 1.262 Fermi velocities, as Part VI has it.
2. Its row builder without a contact gives the 1,206 rows of the package's stored jobs, with the same seeds, levels, clocks and noise sizes.
3. The 2,656 noisy rows of the whole plan have 2,656 different seeds.
4. Tiny job from end to end on the graphics processor (57.2 ohm um, clock 0.140, N, two noisy tuning pairs, test pairs 2 + 2, noise size 0.00384): tuning rows, choice, test rows, read.
   F 4.50 / 3.88 / 3.87 from 32 slots; no wrong output of 32 with thermal and of 32 with twice thermal noise. These few slots say nothing about the design. A second call ran
   nothing again. The tiny job used the plan's seeds of pairs 1 and 2 (tuning, test at once and twice the noise); nothing was chosen from them.
5. Book-keeping of the whole plan (`t8_whole_plan.py`, logs/t8_whole_plan.log), without any run: made-up rows went through the driver in place of the graphics jobs. All 664 tuning rows and
   2,048 test rows were built, stored, read and counted (128 slots per tuning clock; 1,024 or 512 per test). Rule 9, written a second time, chose the same clocks. A second call ran
   nothing, a changed noise size was refused, and a row that had "blown up" made its clock not admissible without stopping the read. The made-up rows say nothing about the design. I
   removed them and give no number from them.
6. Time step (`t8_time_step.py`, logs/t8_time_step.log), rows set up but not run: the package's own rule needs m = 1704 for every row of the plan, also at the strongest clocks and with rule B's
   noise (put in with sigma_T(R)/sigma_T(0) = 1 and 1.5). The driver uses 1751.

## 4. Step 1: held bit states

Three slots, the third one read. N: no drift. D: J = 0.059611, 0.5 of this code's threshold.

**States without a result** (`t9_blowup.py`, logs/t9_blowup.log). All have drift, bit 1 and a strong clock: no contact at 0.200, 0.260, 0.320, and 10 ohm um at 0.260, 0.320 (main form, 240 cells);
no contact at 0.260, 0.320 (pressure form); no contact at 0.200 to 0.320 again on 480 cells. In these states the drain runs empty. The density in the last cell falls to a few percent of
the rest density, the fluid there gets faster than the waves, and the density turns negative. This happens at the same moment with half the time step (12.39 and 12.38 time
units after the start at 0.200, 8.18 and 8.19 at 0.260). With 10 ohm um and 0.260 half the time step just gets through a slot, with 6 % of the density left at the drain. So the model ends
here, not only the program. The rows are in held_second.json with `blown_up: true` and NaN as values.

**Steady or not.** From the second to the third slot the wave at the two read ends of the tables changes by at most 0.003 at the published clocks and by at most 0.012 anywhere (N, no
contact, clock 0.400). Part of this comes from the clock's phase at the start of the window, which differs from slot to slot.

### Held states: 364 rows, 10 of them without a result
no result: D, contact 0 ohm um, clock 0.200, bit 1, main, 240 grid cells
no result: D, contact 0 ohm um, clock 0.260, bit 1, main, 240 grid cells
no result: D, contact 0 ohm um, clock 0.320, bit 1, main, 240 grid cells
no result: D, contact 10 ohm um, clock 0.260, bit 1, main, 240 grid cells
no result: D, contact 10 ohm um, clock 0.320, bit 1, main, 240 grid cells
no result: D, contact 0 ohm um, clock 0.260, bit 1, pressure form, 240 grid cells
no result: D, contact 0 ohm um, clock 0.320, bit 1, pressure form, 240 grid cells
no result: D, contact 0 ohm um, clock 0.200, bit 1, main, 480 grid cells
no result: D, contact 0 ohm um, clock 0.260, bit 1, main, 480 grid cells
no result: D, contact 0 ohm um, clock 0.320, bit 1, main, 480 grid cells
third slot against the second at the read ends 38.864 and 42.864: the wave changes by at most 1.2e-02 (N, 0 ohm um, clock 0.400, bit 1) and 1.2e-02 (N, 0 ohm um, clock 0.400, bit 1); at the published clocks by at most 1.5e-03 and 3.1e-03

**N, no drift, wave for unequal bits, read end 42.864 (38.864)**

| contact (ohm um) | 0.060 | 0.100 | 0.140 (published) | 0.200 | 0.260 | 0.320 | 0.400 |
|---|---|---|---|---|---|---|---|
| 0 | 0.1729 (0.1727) | 0.2542 (0.2541) | 0.2923 (0.2924) | 0.3035 (0.3056) | 0.3084 (0.3057) | 0.3143 (0.3085) | 0.3190 (0.3102) |
| 10 | 0.0868 (0.0868) | 0.1412 (0.1412) | 0.1854 (0.1853) | 0.2212 (0.2218) | 0.2337 (0.2317) | 0.2360 (0.2360) | 0.2420 (0.2411) |
| 20 | 0.0510 (0.0510) | 0.0850 (0.0850) | 0.1171 (0.1171) | 0.1564 (0.1564) | 0.1774 (0.1772) | 0.1866 (0.1855) | 0.1911 (0.1898) |
| 30 | 0.0337 (0.0337) | 0.0564 (0.0564) | 0.0788 (0.0789) | 0.1101 (0.1100) | 0.1342 (0.1342) | 0.1471 (0.1474) | 0.1562 (0.1560) |
| 45 | 0.0212 (0.0212) | 0.0354 (0.0354) | 0.0496 (0.0496) | 0.0704 (0.0704) | 0.0896 (0.0896) | 0.1048 (0.1050) | 0.1162 (0.1165) |
| 57.2 | 0.0160 (0.0160) | 0.0267 (0.0267) | 0.0373 (0.0374) | 0.0531 (0.0531) | 0.0681 (0.0680) | 0.0816 (0.0815) | 0.0939 (0.0941) |
| 100 | 0.0088 (0.0088) | 0.0147 (0.0147) | 0.0206 (0.0206) | 0.0292 (0.0292) | 0.0375 (0.0376) | 0.0456 (0.0455) | 0.0553 (0.0552) |
| 150 | 0.0064 (0.0064) | 0.0106 (0.0106) | 0.0148 (0.0148) | 0.0211 (0.0211) | 0.0272 (0.0272) | 0.0332 (0.0333) | 0.0410 (0.0410) |
| 200 | 0.0053 (0.0053) | 0.0089 (0.0089) | 0.0125 (0.0125) | 0.0178 (0.0178) | 0.0230 (0.0230) | 0.0282 (0.0282) | 0.0350 (0.0350) |

**N, no drift, wave for unequal bits in % of the same clock without a contact, read end 42.864 (38.864); - where the state without a contact has no result**

| contact (ohm um) | 0.060 | 0.100 | 0.140 (published) | 0.200 | 0.260 | 0.320 | 0.400 |
|---|---|---|---|---|---|---|---|
| 0 | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) |
| 10 | 50.2 (50.2) | 55.5 (55.6) | 63.4 (63.4) | 72.9 (72.6) | 75.8 (75.8) | 75.1 (76.5) | 75.8 (77.7) |
| 20 | 29.5 (29.5) | 33.4 (33.4) | 40.1 (40.1) | 51.6 (51.2) | 57.5 (58.0) | 59.4 (60.1) | 59.9 (61.2) |
| 30 | 19.5 (19.5) | 22.2 (22.2) | 27.0 (27.0) | 36.3 (36.0) | 43.5 (43.9) | 46.8 (47.8) | 49.0 (50.3) |
| 45 | 12.3 (12.3) | 13.9 (13.9) | 17.0 (17.0) | 23.2 (23.0) | 29.1 (29.3) | 33.3 (34.0) | 36.4 (37.6) |
| 57.2 | 9.3 (9.3) | 10.5 (10.5) | 12.8 (12.8) | 17.5 (17.4) | 22.1 (22.2) | 26.0 (26.4) | 29.4 (30.3) |
| 100 | 5.1 (5.1) | 5.8 (5.8) | 7.0 (7.0) | 9.6 (9.5) | 12.2 (12.3) | 14.5 (14.8) | 17.3 (17.8) |
| 150 | 3.7 (3.7) | 4.2 (4.2) | 5.1 (5.1) | 6.9 (6.9) | 8.8 (8.9) | 10.6 (10.8) | 12.8 (13.2) |
| 200 | 3.1 (3.1) | 3.5 (3.5) | 4.3 (4.3) | 5.9 (5.8) | 7.5 (7.5) | 9.0 (9.2) | 11.0 (11.3) |

**N, no drift, wave for unequal bits in % of the published clock 0.140 without a contact, read end 42.864 (38.864)**

| contact (ohm um) | 0.060 | 0.100 | 0.140 (published) | 0.200 | 0.260 | 0.320 | 0.400 |
|---|---|---|---|---|---|---|---|
| 0 | 59.2 (59.1) | 87.0 (86.9) | 100.0 (100.0) | 103.8 (104.5) | 105.5 (104.6) | 107.5 (105.5) | 109.2 (106.1) |
| 10 | 29.7 (29.7) | 48.3 (48.3) | 63.4 (63.4) | 75.7 (75.9) | 80.0 (79.3) | 80.7 (80.7) | 82.8 (82.5) |
| 20 | 17.4 (17.4) | 29.1 (29.1) | 40.1 (40.1) | 53.5 (53.5) | 60.7 (60.6) | 63.8 (63.4) | 65.4 (64.9) |
| 30 | 11.5 (11.5) | 19.3 (19.3) | 27.0 (27.0) | 37.7 (37.6) | 45.9 (45.9) | 50.3 (50.4) | 53.4 (53.3) |
| 45 | 7.3 (7.3) | 12.1 (12.1) | 17.0 (17.0) | 24.1 (24.1) | 30.7 (30.6) | 35.9 (35.9) | 39.8 (39.8) |
| 57.2 | 5.5 (5.5) | 9.1 (9.1) | 12.8 (12.8) | 18.2 (18.2) | 23.3 (23.3) | 27.9 (27.9) | 32.1 (32.2) |
| 100 | 3.0 (3.0) | 5.0 (5.0) | 7.0 (7.0) | 10.0 (10.0) | 12.8 (12.8) | 15.6 (15.6) | 18.9 (18.9) |
| 150 | 2.2 (2.2) | 3.6 (3.6) | 5.1 (5.1) | 7.2 (7.2) | 9.3 (9.3) | 11.4 (11.4) | 14.0 (14.0) |
| 200 | 1.8 (1.8) | 3.0 (3.0) | 4.3 (4.3) | 6.1 (6.1) | 7.9 (7.9) | 9.7 (9.7) | 12.0 (12.0) |

**N, no drift, sizes of the drain wave, bit 0 / bit 1, read end 42.864**

| contact (ohm um) | 0.060 | 0.100 | 0.140 (published) | 0.200 | 0.260 | 0.320 | 0.400 |
|---|---|---|---|---|---|---|---|
| 0 | 0.2817 / 0.2633 | 0.4168 / 0.4281 | 0.5163 / 0.5612 | 0.6271 / 0.7018 | 0.7196 / 0.7996 | 0.7976 / 0.8769 | 0.8485 / 0.9708 |
| 10 | 0.2146 / 0.1935 | 0.3395 / 0.3203 | 0.4442 / 0.4398 | 0.5668 / 0.5939 | 0.6638 / 0.7110 | 0.7470 / 0.8077 | 0.8438 / 0.9057 |
| 20 | 0.1738 / 0.1549 | 0.2829 / 0.2574 | 0.3823 / 0.3578 | 0.5098 / 0.5002 | 0.6128 / 0.6257 | 0.7010 / 0.7313 | 0.8045 / 0.8492 |
| 30 | 0.1478 / 0.1313 | 0.2435 / 0.2185 | 0.3346 / 0.3050 | 0.4590 / 0.4316 | 0.5663 / 0.5516 | 0.6577 / 0.6606 | 0.7664 / 0.7874 |
| 45 | 0.1236 / 0.1100 | 0.2051 / 0.1833 | 0.2848 / 0.2563 | 0.3994 / 0.3649 | 0.5056 / 0.4716 | 0.6014 / 0.5748 | 0.7137 / 0.7036 |
| 57.2 | 0.1111 / 0.0993 | 0.1848 / 0.1655 | 0.2576 / 0.2316 | 0.3642 / 0.3303 | 0.4661 / 0.4281 | 0.5618 / 0.5245 | 0.6773 / 0.6491 |
| 100 | 0.0889 / 0.0808 | 0.1482 / 0.1347 | 0.2073 / 0.1886 | 0.2956 / 0.2694 | 0.3831 / 0.3502 | 0.4695 / 0.4308 | 0.5822 / 0.5379 |
| 150 | 0.0788 / 0.0726 | 0.1313 / 0.1210 | 0.1838 / 0.1694 | 0.2625 / 0.2420 | 0.3411 / 0.3147 | 0.4194 / 0.3873 | 0.5234 / 0.4843 |
| 200 | 0.0740 / 0.0687 | 0.1234 / 0.1146 | 0.1728 / 0.1604 | 0.2468 / 0.2292 | 0.3208 / 0.2980 | 0.3948 / 0.3669 | 0.4934 / 0.4588 |

**N, no drift, sizes of the drain wave, bit 0 / bit 1, read end 38.864**

| contact (ohm um) | 0.060 | 0.100 | 0.140 (published) | 0.200 | 0.260 | 0.320 | 0.400 |
|---|---|---|---|---|---|---|---|
| 0 | 0.2817 / 0.2634 | 0.4168 / 0.4284 | 0.5166 / 0.5616 | 0.6283 / 0.6997 | 0.7166 / 0.8000 | 0.7969 / 0.8830 | 0.8444 / 0.9766 |
| 10 | 0.2146 / 0.1935 | 0.3395 / 0.3203 | 0.4441 / 0.4398 | 0.5669 / 0.5935 | 0.6629 / 0.7126 | 0.7444 / 0.8025 | 0.8475 / 0.9123 |
| 20 | 0.1738 / 0.1549 | 0.2829 / 0.2574 | 0.3822 / 0.3578 | 0.5096 / 0.5002 | 0.6127 / 0.6256 | 0.6989 / 0.7301 | 0.8004 / 0.8437 |
| 30 | 0.1478 / 0.1313 | 0.2435 / 0.2185 | 0.3346 / 0.3050 | 0.4589 / 0.4316 | 0.5663 / 0.5515 | 0.6579 / 0.6604 | 0.7644 / 0.7847 |
| 45 | 0.1236 / 0.1100 | 0.2051 / 0.1833 | 0.2848 / 0.2563 | 0.3994 / 0.3649 | 0.5055 / 0.4715 | 0.6014 / 0.5747 | 0.7139 / 0.7036 |
| 57.2 | 0.1111 / 0.0993 | 0.1848 / 0.1655 | 0.2576 / 0.2316 | 0.3641 / 0.3303 | 0.4660 / 0.4281 | 0.5617 / 0.5245 | 0.6775 / 0.6491 |
| 100 | 0.0889 / 0.0808 | 0.1482 / 0.1347 | 0.2073 / 0.1886 | 0.2956 / 0.2694 | 0.3831 / 0.3501 | 0.4695 / 0.4307 | 0.5821 / 0.5379 |
| 150 | 0.0788 / 0.0726 | 0.1313 / 0.1210 | 0.1838 / 0.1694 | 0.2625 / 0.2420 | 0.3411 / 0.3147 | 0.4194 / 0.3873 | 0.5234 / 0.4843 |
| 200 | 0.0740 / 0.0687 | 0.1234 / 0.1146 | 0.1728 / 0.1604 | 0.2468 / 0.2292 | 0.3208 / 0.2980 | 0.3948 / 0.3669 | 0.4934 / 0.4588 |

**N, no drift, angle from bit 0 to bit 1 in degrees, read end 42.864 (38.864)**

| contact (ohm um) | 0.060 | 0.100 | 0.140 (published) | 0.200 | 0.260 | 0.320 | 0.400 |
|---|---|---|---|---|---|---|---|
| 0 | 36.8 (36.8) | 35.0 (35.0) | 31.1 (31.1) | 25.6 (25.9) | 22.6 (22.4) | 21.0 (20.3) | 18.7 (17.8) |
| 10 | 23.8 (23.8) | 24.5 (24.5) | 24.2 (24.2) | 21.8 (21.9) | 19.2 (19.0) | 16.9 (17.0) | 15.4 (15.2) |
| 20 | 16.6 (16.6) | 17.3 (17.3) | 17.8 (17.8) | 17.8 (17.8) | 16.4 (16.4) | 14.8 (14.7) | 12.9 (12.9) |
| 30 | 12.1 (12.1) | 12.6 (12.6) | 13.1 (13.1) | 13.8 (13.8) | 13.7 (13.7) | 12.8 (12.8) | 11.4 (11.5) |
| 45 | 8.0 (8.0) | 8.3 (8.3) | 8.6 (8.6) | 9.2 (9.2) | 9.7 (9.7) | 9.9 (9.9) | 9.4 (9.4) |
| 57.2 | 5.9 (5.9) | 6.1 (6.1) | 6.3 (6.3) | 6.8 (6.8) | 7.3 (7.2) | 7.7 (7.7) | 7.7 (7.8) |
| 100 | 2.3 (2.3) | 2.4 (2.4) | 2.5 (2.5) | 2.6 (2.6) | 2.8 (2.8) | 3.0 (3.0) | 3.4 (3.4) |
| 150 | 1.0 (1.0) | 1.0 (1.0) | 1.0 (1.0) | 1.1 (1.1) | 1.1 (1.1) | 1.2 (1.2) | 1.4 (1.4) |
| 200 | 0.5 (0.5) | 0.5 (0.5) | 0.5 (0.5) | 0.5 (0.5) | 0.6 (0.6) | 0.6 (0.6) | 0.7 (0.7) |

**N, no drift, largest fluid speed in the grid cells, bit 0 / bit 1**

| contact (ohm um) | 0.060 | 0.100 | 0.140 (published) | 0.200 | 0.260 | 0.320 | 0.400 |
|---|---|---|---|---|---|---|---|
| 0 | 0.203 / 0.136 | 0.301 / 0.231 | 0.386 / 0.298 | 0.513 / 0.381 | 0.637 / 0.443 | 0.750 / 0.495 | 0.773 / 0.593 |
| 10 | 0.149 / 0.095 | 0.237 / 0.161 | 0.312 / 0.227 | 0.417 / 0.302 | 0.524 / 0.377 | 0.632 / 0.431 | 0.760 / 0.483 |
| 20 | 0.116 / 0.073 | 0.190 / 0.122 | 0.257 / 0.174 | 0.351 / 0.246 | 0.441 / 0.304 | 0.534 / 0.374 | 0.663 / 0.435 |
| 30 | 0.094 / 0.058 | 0.156 / 0.098 | 0.215 / 0.139 | 0.299 / 0.201 | 0.379 / 0.258 | 0.460 / 0.311 | 0.573 / 0.388 |
| 45 | 0.073 / 0.045 | 0.122 / 0.076 | 0.171 / 0.107 | 0.241 / 0.156 | 0.310 / 0.204 | 0.378 / 0.249 | 0.471 / 0.312 |
| 57.2 | 0.062 / 0.038 | 0.104 / 0.064 | 0.145 / 0.090 | 0.207 / 0.131 | 0.268 / 0.172 | 0.328 / 0.213 | 0.410 / 0.263 |
| 100 | 0.040 / 0.024 | 0.067 / 0.041 | 0.094 / 0.058 | 0.136 / 0.084 | 0.177 / 0.111 | 0.219 / 0.138 | 0.275 / 0.174 |
| 150 | 0.028 / 0.018 | 0.047 / 0.030 | 0.067 / 0.042 | 0.096 / 0.061 | 0.125 / 0.080 | 0.155 / 0.099 | 0.195 / 0.126 |
| 200 | 0.022 / 0.014 | 0.037 / 0.023 | 0.052 / 0.033 | 0.075 / 0.048 | 0.098 / 0.062 | 0.120 / 0.078 | 0.151 / 0.098 |

**N, no drift, largest fluid speed at x = 0 itself, bit 0 / bit 1**

| contact (ohm um) | 0.060 | 0.100 | 0.140 (published) | 0.200 | 0.260 | 0.320 | 0.400 |
|---|---|---|---|---|---|---|---|
| 0 | 0.204 / 0.133 | 0.302 / 0.210 | 0.387 / 0.274 | 0.515 / 0.355 | 0.646 / 0.425 | 0.788 / 0.498 | 0.911 / 0.598 |
| 10 | 0.149 / 0.092 | 0.237 / 0.153 | 0.313 / 0.206 | 0.418 / 0.279 | 0.527 / 0.344 | 0.642 / 0.403 | 0.811 / 0.484 |
| 20 | 0.116 / 0.070 | 0.190 / 0.116 | 0.257 / 0.161 | 0.351 / 0.221 | 0.443 / 0.280 | 0.537 / 0.334 | 0.676 / 0.401 |
| 30 | 0.094 / 0.056 | 0.156 / 0.093 | 0.216 / 0.130 | 0.299 / 0.183 | 0.380 / 0.231 | 0.462 / 0.280 | 0.578 / 0.341 |
| 45 | 0.073 / 0.043 | 0.122 / 0.072 | 0.171 / 0.100 | 0.242 / 0.142 | 0.310 / 0.183 | 0.379 / 0.221 | 0.474 / 0.272 |
| 57.2 | 0.062 / 0.036 | 0.104 / 0.060 | 0.145 / 0.084 | 0.207 / 0.120 | 0.268 / 0.155 | 0.329 / 0.189 | 0.411 / 0.232 |
| 100 | 0.040 / 0.023 | 0.067 / 0.038 | 0.094 / 0.054 | 0.136 / 0.076 | 0.177 / 0.099 | 0.219 / 0.122 | 0.276 / 0.151 |
| 150 | 0.028 / 0.016 | 0.047 / 0.027 | 0.067 / 0.038 | 0.096 / 0.054 | 0.125 / 0.070 | 0.155 / 0.085 | 0.196 / 0.106 |
| 200 | 0.022 / 0.013 | 0.037 / 0.021 | 0.052 / 0.030 | 0.075 / 0.043 | 0.098 / 0.055 | 0.121 / 0.068 | 0.152 / 0.085 |

**D, drift 0.5 of the threshold, wave for unequal bits, read end 42.864 (38.864)**

| contact (ohm um) | 0.060 (published) | 0.100 | 0.140 | 0.200 | 0.260 | 0.320 |
|---|---|---|---|---|---|---|
| 0 | 0.3943 (0.3954) | 0.4409 (0.4414) | 0.4296 (0.4293) | no result | no result | no result |
| 10 | 0.1859 (0.1861) | 0.2646 (0.2647) | 0.2938 (0.2940) | 0.2942 (0.2944) | no result | no result |
| 20 | 0.0962 (0.0962) | 0.1525 (0.1524) | 0.1944 (0.1943) | 0.2168 (0.2170) | 0.2189 (0.2186) | 0.2162 (0.2171) |
| 30 | 0.0575 (0.0575) | 0.0940 (0.0940) | 0.1267 (0.1267) | 0.1601 (0.1602) | 0.1692 (0.1696) | 0.1719 (0.1718) |
| 45 | 0.0325 (0.0325) | 0.0536 (0.0536) | 0.0739 (0.0739) | 0.1013 (0.1013) | 0.1194 (0.1196) | 0.1253 (0.1254) |
| 57.2 | 0.0230 (0.0230) | 0.0379 (0.0379) | 0.0526 (0.0526) | 0.0733 (0.0732) | 0.0911 (0.0912) | 0.1013 (0.1012) |
| 100 | 0.0107 (0.0107) | 0.0178 (0.0178) | 0.0247 (0.0247) | 0.0350 (0.0350) | 0.0449 (0.0449) | 0.0542 (0.0542) |
| 150 | 0.0067 (0.0067) | 0.0112 (0.0112) | 0.0157 (0.0157) | 0.0224 (0.0224) | 0.0290 (0.0290) | 0.0355 (0.0355) |
| 200 | 0.0053 (0.0053) | 0.0088 (0.0088) | 0.0123 (0.0123) | 0.0176 (0.0176) | 0.0229 (0.0229) | 0.0281 (0.0281) |

**D, drift 0.5 of the threshold, wave for unequal bits in % of the same clock without a contact, read end 42.864 (38.864); - where the state without a contact has no result**

| contact (ohm um) | 0.060 (published) | 0.100 | 0.140 | 0.200 | 0.260 | 0.320 |
|---|---|---|---|---|---|---|
| 0 | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | - | - | - |
| 10 | 47.2 (47.1) | 60.0 (60.0) | 68.4 (68.5) | - | - | - |
| 20 | 24.4 (24.3) | 34.6 (34.5) | 45.2 (45.3) | - | - | - |
| 30 | 14.6 (14.5) | 21.3 (21.3) | 29.5 (29.5) | - | - | - |
| 45 | 8.2 (8.2) | 12.1 (12.1) | 17.2 (17.2) | - | - | - |
| 57.2 | 5.8 (5.8) | 8.6 (8.6) | 12.2 (12.3) | - | - | - |
| 100 | 2.7 (2.7) | 4.0 (4.0) | 5.8 (5.8) | - | - | - |
| 150 | 1.7 (1.7) | 2.5 (2.5) | 3.7 (3.7) | - | - | - |
| 200 | 1.3 (1.3) | 2.0 (2.0) | 2.9 (2.9) | - | - | - |

**D, drift 0.5 of the threshold, wave for unequal bits in % of the published clock 0.060 without a contact, read end 42.864 (38.864)**

| contact (ohm um) | 0.060 (published) | 0.100 | 0.140 | 0.200 | 0.260 | 0.320 |
|---|---|---|---|---|---|---|
| 0 | 100.0 (100.0) | 111.8 (111.6) | 108.9 (108.6) | no result | no result | no result |
| 10 | 47.2 (47.1) | 67.1 (66.9) | 74.5 (74.4) | 74.6 (74.5) | no result | no result |
| 20 | 24.4 (24.3) | 38.7 (38.5) | 49.3 (49.1) | 55.0 (54.9) | 55.5 (55.3) | 54.8 (54.9) |
| 30 | 14.6 (14.5) | 23.8 (23.8) | 32.1 (32.0) | 40.6 (40.5) | 42.9 (42.9) | 43.6 (43.5) |
| 45 | 8.2 (8.2) | 13.6 (13.5) | 18.7 (18.7) | 25.7 (25.6) | 30.3 (30.2) | 31.8 (31.7) |
| 57.2 | 5.8 (5.8) | 9.6 (9.6) | 13.3 (13.3) | 18.6 (18.5) | 23.1 (23.1) | 25.7 (25.6) |
| 100 | 2.7 (2.7) | 4.5 (4.5) | 6.3 (6.2) | 8.9 (8.8) | 11.4 (11.4) | 13.7 (13.7) |
| 150 | 1.7 (1.7) | 2.8 (2.8) | 4.0 (4.0) | 5.7 (5.7) | 7.3 (7.3) | 9.0 (9.0) |
| 200 | 1.3 (1.3) | 2.2 (2.2) | 3.1 (3.1) | 4.5 (4.5) | 5.8 (5.8) | 7.1 (7.1) |

**D, drift 0.5 of the threshold, sizes of the drain wave, bit 0 / bit 1, read end 42.864**

| contact (ohm um) | 0.060 (published) | 0.100 | 0.140 | 0.200 | 0.260 | 0.320 |
|---|---|---|---|---|---|---|
| 0 | 0.4240 / 0.3546 | 0.5478 / 0.5361 | 0.6368 / 0.6573 | 0.7417 / no result | 0.8298 / no result | 0.9052 / no result |
| 10 | 0.3209 / 0.2364 | 0.4585 / 0.3865 | 0.5575 / 0.5171 | 0.6711 / 0.6680 | 0.7646 / no result | 0.8460 / no result |
| 20 | 0.2397 / 0.1773 | 0.3733 / 0.2940 | 0.4800 / 0.4062 | 0.6027 / 0.5579 | 0.7018 / 0.6843 | 0.7877 / 0.8008 |
| 30 | 0.1883 / 0.1438 | 0.3052 / 0.2394 | 0.4095 / 0.3336 | 0.5387 / 0.4699 | 0.6427 / 0.5949 | 0.7334 / 0.7063 |
| 45 | 0.1442 / 0.1152 | 0.2384 / 0.1922 | 0.3291 / 0.2689 | 0.4547 / 0.3828 | 0.5639 / 0.4941 | 0.6585 / 0.6010 |
| 57.2 | 0.1233 / 0.1015 | 0.2048 / 0.1695 | 0.2851 / 0.2373 | 0.4012 / 0.3387 | 0.5091 / 0.4392 | 0.6061 / 0.5381 |
| 100 | 0.0900 / 0.0794 | 0.1500 / 0.1323 | 0.2101 / 0.1854 | 0.2999 / 0.2651 | 0.3893 / 0.3448 | 0.4776 / 0.4245 |
| 150 | 0.0770 / 0.0703 | 0.1284 / 0.1172 | 0.1797 / 0.1642 | 0.2569 / 0.2347 | 0.3342 / 0.3053 | 0.4115 / 0.3761 |
| 200 | 0.0717 / 0.0664 | 0.1195 / 0.1107 | 0.1673 / 0.1551 | 0.2390 / 0.2216 | 0.3109 / 0.2882 | 0.3829 / 0.3550 |

**D, drift 0.5 of the threshold, sizes of the drain wave, bit 0 / bit 1, read end 38.864**

| contact (ohm um) | 0.060 (published) | 0.100 | 0.140 | 0.200 | 0.260 | 0.320 |
|---|---|---|---|---|---|---|
| 0 | 0.4246 / 0.3547 | 0.5481 / 0.5357 | 0.6369 / 0.6570 | 0.7425 / no result | 0.8325 / no result | 0.9106 / no result |
| 10 | 0.3211 / 0.2364 | 0.4585 / 0.3865 | 0.5574 / 0.5171 | 0.6712 / 0.6681 | 0.7648 / no result | 0.8484 / no result |
| 20 | 0.2397 / 0.1773 | 0.3732 / 0.2940 | 0.4800 / 0.4062 | 0.6027 / 0.5580 | 0.7017 / 0.6842 | 0.7888 / 0.8010 |
| 30 | 0.1883 / 0.1438 | 0.3052 / 0.2394 | 0.4095 / 0.3336 | 0.5387 / 0.4698 | 0.6429 / 0.5950 | 0.7331 / 0.7062 |
| 45 | 0.1442 / 0.1152 | 0.2384 / 0.1922 | 0.3291 / 0.2689 | 0.4547 / 0.3828 | 0.5639 / 0.4941 | 0.6587 / 0.6010 |
| 57.2 | 0.1233 / 0.1015 | 0.2048 / 0.1695 | 0.2851 / 0.2373 | 0.4011 / 0.3387 | 0.5091 / 0.4392 | 0.6059 / 0.5381 |
| 100 | 0.0900 / 0.0794 | 0.1500 / 0.1323 | 0.2101 / 0.1854 | 0.2999 / 0.2651 | 0.3893 / 0.3448 | 0.4776 / 0.4245 |
| 150 | 0.0770 / 0.0703 | 0.1284 / 0.1172 | 0.1797 / 0.1642 | 0.2569 / 0.2347 | 0.3342 / 0.3053 | 0.4115 / 0.3761 |
| 200 | 0.0717 / 0.0664 | 0.1195 / 0.1107 | 0.1673 / 0.1551 | 0.2390 / 0.2216 | 0.3109 / 0.2882 | 0.3829 / 0.3550 |

**D, drift 0.5 of the threshold, angle from bit 0 to bit 1 in degrees, read end 42.864 (38.864)**

| contact (ohm um) | 0.060 (published) | 0.100 | 0.140 | 0.200 | 0.260 | 0.320 |
|---|---|---|---|---|---|---|
| 0 | 60.1 (60.2) | 48.0 (48.1) | 38.7 (38.7) | no result | no result | no result |
| 10 | 35.0 (35.0) | 35.2 (35.2) | 31.4 (31.5) | 25.4 (25.4) | no result | no result |
| 20 | 20.5 (20.5) | 22.7 (22.7) | 23.5 (23.5) | 21.1 (21.1) | 18.1 (18.1) | 15.6 (15.7) |
| 30 | 12.7 (12.7) | 14.2 (14.3) | 15.8 (15.8) | 16.5 (16.5) | 15.1 (15.1) | 13.5 (13.5) |
| 45 | 6.5 (6.5) | 7.3 (7.3) | 8.3 (8.3) | 9.8 (9.8) | 10.5 (10.5) | 10.2 (10.2) |
| 57.2 | 3.7 (3.7) | 4.2 (4.2) | 4.8 (4.8) | 5.9 (5.9) | 7.1 (7.1) | 7.5 (7.5) |
| 100 | 0.1 (0.1) | 0.1 (0.1) | 0.3 (0.3) | 0.6 (0.6) | 1.0 (1.0) | 1.4 (1.4) |
| 150 | -0.7 (-0.7) | -0.7 (-0.7) | -0.6 (-0.6) | -0.5 (-0.5) | -0.4 (-0.4) | -0.3 (-0.3) |
| 200 | -0.6 (-0.6) | -0.6 (-0.6) | -0.6 (-0.6) | -0.6 (-0.6) | -0.6 (-0.6) | -0.5 (-0.5) |

**D, drift 0.5 of the threshold, largest fluid speed in the grid cells, bit 0 / bit 1**

| contact (ohm um) | 0.060 (published) | 0.100 | 0.140 | 0.200 | 0.260 | 0.320 |
|---|---|---|---|---|---|---|
| 0 | 0.355 / 0.252 | 0.436 / 0.346 | 0.487 / 0.439 | 0.539 / no result | 0.645 / no result | 0.754 / no result |
| 10 | 0.273 / 0.179 | 0.362 / 0.263 | 0.427 / 0.330 | 0.495 / 0.438 | 0.540 / no result | 0.623 / no result |
| 20 | 0.222 / 0.146 | 0.301 / 0.206 | 0.369 / 0.266 | 0.448 / 0.342 | 0.500 / 0.440 | 0.543 / 0.510 |
| 30 | 0.190 / 0.127 | 0.257 / 0.173 | 0.318 / 0.221 | 0.400 / 0.290 | 0.460 / 0.355 | 0.507 / 0.441 |
| 45 | 0.160 / 0.110 | 0.214 / 0.144 | 0.264 / 0.180 | 0.337 / 0.234 | 0.402 / 0.287 | 0.456 / 0.339 |
| 57.2 | 0.145 / 0.101 | 0.190 / 0.130 | 0.234 / 0.159 | 0.297 / 0.204 | 0.359 / 0.250 | 0.415 / 0.293 |
| 100 | 0.118 / 0.085 | 0.147 / 0.103 | 0.176 / 0.121 | 0.219 / 0.149 | 0.261 / 0.178 | 0.305 / 0.207 |
| 150 | 0.105 / 0.078 | 0.125 / 0.091 | 0.145 / 0.103 | 0.175 / 0.123 | 0.206 / 0.143 | 0.238 / 0.163 |
| 200 | 0.098 / 0.074 | 0.114 / 0.084 | 0.130 / 0.094 | 0.154 / 0.109 | 0.178 / 0.124 | 0.203 / 0.140 |

**D, drift 0.5 of the threshold, largest fluid speed at x = 0 itself, bit 0 / bit 1**

| contact (ohm um) | 0.060 (published) | 0.100 | 0.140 | 0.200 | 0.260 | 0.320 |
|---|---|---|---|---|---|---|
| 0 | 0.317 / 0.186 | 0.387 / 0.232 | 0.448 / 0.261 | 0.528 / no result | 0.656 / no result | 0.796 / no result |
| 10 | 0.262 / 0.144 | 0.316 / 0.193 | 0.354 / 0.227 | 0.434 / 0.263 | 0.522 / no result | 0.631 / no result |
| 20 | 0.217 / 0.118 | 0.279 / 0.162 | 0.316 / 0.197 | 0.361 / 0.235 | 0.423 / 0.265 | 0.515 / 0.310 |
| 30 | 0.187 / 0.103 | 0.246 / 0.139 | 0.288 / 0.172 | 0.330 / 0.211 | 0.362 / 0.241 | 0.429 / 0.267 |
| 45 | 0.159 / 0.088 | 0.208 / 0.117 | 0.249 / 0.144 | 0.295 / 0.180 | 0.330 / 0.210 | 0.358 / 0.236 |
| 57.2 | 0.144 / 0.080 | 0.187 / 0.105 | 0.225 / 0.129 | 0.271 / 0.161 | 0.307 / 0.190 | 0.336 / 0.214 |
| 100 | 0.118 / 0.067 | 0.145 / 0.082 | 0.172 / 0.098 | 0.210 / 0.121 | 0.243 / 0.143 | 0.272 / 0.164 |
| 150 | 0.104 / 0.059 | 0.124 / 0.071 | 0.143 / 0.082 | 0.171 / 0.099 | 0.197 / 0.115 | 0.222 / 0.131 |
| 200 | 0.098 / 0.056 | 0.113 / 0.065 | 0.128 / 0.074 | 0.151 / 0.087 | 0.172 / 0.100 | 0.194 / 0.113 |

**What the wave for unequal bits is made of (read end 42.864): difference of the two sizes, turning of the phase 2 sqrt(|Z0||Z1|) sin(angle/2), and the part common to both bits |Z0 + Z1|/2; the wave squared is the sum of the first two squared**

| contact (ohm um) | N, 0.140: wave | sizes | turning | common | N, 0.320: wave | sizes | turning | common | D, 0.060: wave | sizes | turning | common |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.2923 | 0.0449 | 0.2888 | 0.5191 | 0.3143 | 0.0793 | 0.3041 | 0.8233 | 0.3943 | 0.0693 | 0.3882 | 0.3375 |
| 10 | 0.1854 | 0.0043 | 0.1853 | 0.4322 | 0.2360 | 0.0608 | 0.2280 | 0.7689 | 0.1859 | 0.0845 | 0.1656 | 0.2661 |
| 20 | 0.1171 | 0.0245 | 0.1145 | 0.3656 | 0.1866 | 0.0304 | 0.1841 | 0.7102 | 0.0962 | 0.0624 | 0.0732 | 0.2052 |
| 30 | 0.0788 | 0.0296 | 0.0731 | 0.3177 | 0.1471 | 0.0028 | 0.1470 | 0.6550 | 0.0575 | 0.0445 | 0.0363 | 0.1650 |
| 45 | 0.0496 | 0.0285 | 0.0406 | 0.2698 | 0.1048 | 0.0266 | 0.1014 | 0.5859 | 0.0325 | 0.0290 | 0.0146 | 0.1295 |
| 57.2 | 0.0373 | 0.0260 | 0.0268 | 0.2442 | 0.0816 | 0.0373 | 0.0726 | 0.5419 | 0.0230 | 0.0219 | 0.0072 | 0.1123 |
| 100 | 0.0206 | 0.0187 | 0.0085 | 0.1979 | 0.0456 | 0.0388 | 0.0239 | 0.4500 | 0.0107 | 0.0107 | 0.0001 | 0.0847 |
| 150 | 0.0148 | 0.0145 | 0.0032 | 0.1766 | 0.0332 | 0.0321 | 0.0087 | 0.4034 | 0.0067 | 0.0067 | 0.0009 | 0.0737 |
| 200 | 0.0125 | 0.0124 | 0.0015 | 0.1666 | 0.0282 | 0.0279 | 0.0041 | 0.3809 | 0.0053 | 0.0052 | 0.0008 | 0.0691 |

**Variants at 57.2 ohm um against the main form (240 grid cells, read end 42.864 (38.864)): wave for unequal bits and its change; change of the sizes, bit 0 / bit 1; angle; largest fluid speed, bit 0 / bit 1**

| design | clock | main form | contact follows the density | change | sizes | angle: main, variant | fluid speed | pressure form | change | sizes | angle | fluid speed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N | 0.060 | 0.0160 (0.0160) | 0.0222 (0.0222) | +38.88 % (+38.92 %) | -4.70 % / +7.40 % | 5.9, 12.0 | 0.057 / 0.043 | 0.0164 (0.0164) | +2.18 % (+2.22 %) | -0.08 % / -0.28 % | 6.1 | 0.061 / 0.038 |
| N | 0.100 | 0.0267 (0.0267) | 0.0371 (0.0371) | +39.06 % (+39.09 %) | -4.64 % / +7.38 % | 6.1, 12.0 | 0.095 / 0.072 | 0.0272 (0.0272) | +1.98 % (+2.00 %) | -0.17 % / -0.34 % | 6.2 | 0.102 / 0.063 |
| N | 0.140 | 0.0373 (0.0374) | 0.0521 (0.0521) | +39.48 % (+39.44 %) | -4.53 % / +7.33 % | 6.3, 12.1 | 0.134 / 0.102 | 0.0380 (0.0380) | +1.79 % (+1.72 %) | -0.26 % / -0.39 % | 6.5 | 0.143 / 0.090 |
| N | 0.200 | 0.0531 (0.0531) | 0.0745 (0.0745) | +40.45 % (+40.43 %) | -4.27 % / +7.21 % | 6.8, 12.1 | 0.192 / 0.148 | 0.0538 (0.0538) | +1.36 % (+1.32 %) | -0.40 % / -0.46 % | 6.9 | 0.202 / 0.130 |
| N | 0.260 | 0.0681 (0.0680) | 0.0966 (0.0966) | +41.87 % (+41.98 %) | -3.90 % / +7.00 % | 7.3, 12.2 | 0.248 / 0.194 | 0.0686 (0.0686) | +0.79 % (+0.92 %) | -0.53 % / -0.53 % | 7.4 | 0.259 / 0.171 |
| N | 0.320 | 0.0816 (0.0815) | 0.1174 (0.1174) | +43.85 % (+43.99 %) | -3.43 % / +6.67 % | 7.7, 12.1 | 0.305 / 0.239 | 0.0819 (0.0819) | +0.32 % (+0.44 %) | -0.62 % / -0.58 % | 7.8 | 0.314 / 0.210 |
| N | 0.400 | 0.0939 (0.0941) | 0.1406 (0.1408) | +49.77 % (+49.68 %) | -2.70 % / +5.92 % | 7.7, 11.7 | 0.382 / 0.295 | 0.0945 (0.0946) | +0.69 % (+0.53 %) | -0.63 % / -0.63 % | 7.9 | 0.383 / 0.259 |
| D | 0.060 | 0.0230 (0.0230) | 0.0210 (0.0210) | -8.69 % (-8.68 %) | -6.74 % / +9.20 % | 3.7, 10.5 | 0.139 / 0.107 | 0.0230 (0.0230) | +0.00 % (+0.00 %) | +0.00 % / +0.00 % | 3.7 | 0.145 / 0.101 |
| D | 0.100 | 0.0379 (0.0379) | 0.0357 (0.0357) | -5.98 % (-5.98 %) | -6.62 % / +9.16 % | 4.2, 10.7 | 0.181 / 0.140 | 0.0381 (0.0381) | +0.52 % (+0.52 %) | -0.05 % / -0.28 % | 4.1 | 0.190 / 0.129 |
| D | 0.140 | 0.0526 (0.0526) | 0.0508 (0.0508) | -3.40 % (-3.39 %) | -6.41 % / +9.10 % | 4.8, 11.0 | 0.221 / 0.173 | 0.0528 (0.0528) | +0.45 % (+0.43 %) | -0.12 % / -0.37 % | 4.7 | 0.233 / 0.158 |
| D | 0.200 | 0.0733 (0.0732) | 0.0747 (0.0747) | +1.90 % (+1.95 %) | -5.91 % / +8.92 % | 5.9, 11.4 | 0.280 / 0.225 | 0.0733 (0.0733) | +0.04 % (+0.06 %) | -0.21 % / -0.48 % | 5.8 | 0.296 / 0.203 |
| D | 0.260 | 0.0911 (0.0912) | 0.0992 (0.0992) | +8.89 % (+8.83 %) | -5.18 % / +8.61 % | 7.1, 11.8 | 0.338 / 0.276 | 0.0905 (0.0905) | -0.67 % (-0.77 %) | -0.28 % / -0.56 % | 6.8 | 0.356 / 0.248 |
| D | 0.320 | 0.1013 (0.1012) | 0.1210 (0.1210) | +19.42 % (+19.64 %) | -4.31 % / +8.12 % | 7.5, 12.0 | 0.394 / 0.322 | 0.1004 (0.1004) | -0.86 % (-0.72 %) | -0.36 % / -0.62 % | 7.4 | 0.410 / 0.291 |

**Pressure form without a contact against the main form without a contact (read end 42.864 (38.864))**

| design | clock | main form | pressure form | change | fluid speed main, bit 0 / bit 1 | pressure form |
|---|---|---|---|---|---|---|
| N | 0.060 | 0.1729 (0.1727) | 0.1695 (0.1694) | -1.97 % (-1.93 %) | 0.203 / 0.136 | 0.195 / 0.133 |
| N | 0.100 | 0.2542 (0.2541) | 0.2485 (0.2484) | -2.25 % (-2.23 %) | 0.301 / 0.231 | 0.286 / 0.226 |
| N | 0.140 | 0.2923 (0.2924) | 0.2856 (0.2865) | -2.28 % (-2.03 %) | 0.386 / 0.298 | 0.360 / 0.291 |
| N | 0.200 | 0.3035 (0.3056) | 0.3002 (0.3000) | -1.07 % (-1.84 %) | 0.513 / 0.381 | 0.459 / 0.372 |
| N | 0.260 | 0.3084 (0.3057) | 0.3033 (0.2980) | -1.67 % (-2.53 %) | 0.637 / 0.443 | 0.539 / 0.436 |
| N | 0.320 | 0.3143 (0.3085) | 0.3038 (0.3033) | -3.34 % (-1.67 %) | 0.750 / 0.495 | 0.605 / 0.482 |
| N | 0.400 | 0.3190 (0.3102) | 0.3123 (0.3095) | -2.10 % (-0.22 %) | 0.773 / 0.593 | 0.673 / 0.536 |
| D | 0.060 | 0.3943 (0.3954) | 0.3863 (0.3869) | -2.03 % (-2.15 %) | 0.355 / 0.252 | 0.351 / 0.248 |
| D | 0.100 | 0.4409 (0.4414) | 0.4333 (0.4328) | -1.72 % (-1.94 %) | 0.436 / 0.346 | 0.429 / 0.341 |
| D | 0.140 | 0.4296 (0.4293) | 0.4223 (0.4217) | -1.69 % (-1.77 %) | 0.487 / 0.439 | 0.477 / 0.430 |
| D | 0.200 | no result | 0.3917 (0.3898) | - (-) | 0.539 / no result | 0.530 / 0.694 |
| D | 0.260 | no result | no result | - (-) | 0.645 / no result | 0.565 / no result |
| D | 0.320 | no result | no result | - (-) | 0.754 / no result | 0.607 / no result |

**Grid: 480 against 240 grid cells (read end 42.864), all held clocks at 0 and 57.2 ohm um; T5 are the two published clocks**

| design | contact | clock | wave for unequal bits 240 / 480 | change | sizes bit 0: 240 / 480, change | bit 1 | phase change bit 0, bit 1 (deg) | angle between the bits 240 / 480 | fluid speed bit 0: 240 / 480 | bit 1 | at 38.864: unequal bits, change |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N | 0 | 0.060 | 0.1729 / 0.1719 | -0.55 % | 0.2817 / 0.2807, -0.36 % | 0.2633 / 0.2616, -0.66 % | -0.06, -0.10 | 36.8 / 36.8 | 0.2034 / 0.2027 | 0.1356 / 0.1349 | -0.49 % |
| N | 0 | 0.100 | 0.2542 / 0.2531 | -0.45 % | 0.4168 / 0.4154, -0.35 % | 0.4281 / 0.4263, -0.43 % | -0.06, -0.08 | 35.0 / 35.0 | 0.3014 / 0.3006 | 0.2314 / 0.2304 | -0.39 % |
| N | 0 | **0.140** | 0.2923 / 0.2917 | -0.19 % | 0.5163 / 0.5150, -0.25 % | 0.5612 / 0.5599, -0.24 % | -0.11, -0.09 | 31.1 / 31.1 | 0.3859 / 0.3854 | 0.2980 / 0.2968 | -0.20 % |
| N | 0 | 0.200 | 0.3035 / 0.3049 | +0.46 % | 0.6271 / 0.6261, -0.15 % | 0.7018 / 0.6977, -0.58 % | -0.10, +0.19 | 25.6 / 25.9 | 0.5127 / 0.5135 | 0.3812 / 0.3813 | -0.39 % |
| N | 0 | 0.260 | 0.3084 / 0.3045 | -1.26 % | 0.7196 / 0.7151, -0.63 % | 0.7996 / 0.7982, -0.17 % | +0.25, -0.03 | 22.6 / 22.4 | 0.6371 / 0.6414 | 0.4425 / 0.4426 | -0.52 % |
| N | 0 | 0.320 | 0.3143 / 0.3114 | -0.94 % | 0.7976 / 0.7967, -0.12 % | 0.8769 / 0.8790, +0.24 % | -0.06, -0.35 | 21.0 / 20.7 | 0.7499 / 0.7721 | 0.4953 / 0.4960 | +1.43 % |
| N | 0 | 0.400 | 0.3190 / 0.3077 | -3.56 % | 0.8485 / 0.8513, +0.33 % | 0.9708 / 0.9754, +0.47 % | +0.31, -0.60 | 18.7 / 17.8 | 0.7729 / 0.8608 | 0.5933 / 0.5965 | -0.31 % |
| N | 57.2 | 0.060 | 0.0160 / 0.0160 | -0.37 % | 0.1111 / 0.1109, -0.18 % | 0.0993 / 0.0991, -0.22 % | -0.05, -0.09 | 5.9 / 5.9 | 0.0617 / 0.0616 | 0.0378 / 0.0378 | -0.33 % |
| N | 57.2 | 0.100 | 0.0267 / 0.0266 | -0.31 % | 0.1848 / 0.1844, -0.17 % | 0.1655 / 0.1652, -0.21 % | -0.06, -0.10 | 6.1 / 6.0 | 0.1035 / 0.1034 | 0.0638 / 0.0637 | -0.29 % |
| N | 57.2 | **0.140** | 0.0373 / 0.0373 | -0.22 % | 0.2576 / 0.2571, -0.16 % | 0.2316 / 0.2311, -0.20 % | -0.08, -0.11 | 6.3 / 6.3 | 0.1453 / 0.1451 | 0.0904 / 0.0902 | -0.27 % |
| N | 57.2 | 0.200 | 0.0531 / 0.0530 | -0.19 % | 0.3642 / 0.3636, -0.16 % | 0.3303 / 0.3297, -0.18 % | -0.11, -0.12 | 6.8 / 6.7 | 0.2071 / 0.2068 | 0.1311 / 0.1308 | -0.23 % |
| N | 57.2 | 0.260 | 0.0681 / 0.0679 | -0.27 % | 0.4661 / 0.4654, -0.16 % | 0.4281 / 0.4275, -0.15 % | -0.12, -0.13 | 7.3 / 7.2 | 0.2677 / 0.2673 | 0.1724 / 0.1720 | -0.12 % |
| N | 57.2 | 0.320 | 0.0816 / 0.0814 | -0.31 % | 0.5618 / 0.5610, -0.15 % | 0.5245 / 0.5238, -0.12 % | -0.13, -0.14 | 7.7 / 7.7 | 0.3279 / 0.3275 | 0.2131 / 0.2125 | -0.21 % |
| N | 57.2 | 0.400 | 0.0939 / 0.0939 | -0.00 % | 0.6773 / 0.6766, -0.10 % | 0.6491 / 0.6485, -0.10 % | -0.16, -0.15 | 7.7 / 7.8 | 0.4098 / 0.4098 | 0.2627 / 0.2620 | -0.18 % |
| D | 0 | **0.060** | 0.3943 / 0.3921 | -0.57 % | 0.4240 / 0.4219, -0.48 % | 0.3546 / 0.3522, -0.69 % | -0.00, -0.02 | 60.1 / 60.1 | 0.3553 / 0.3537 | 0.2525 / 0.2514 | -0.61 % |
| D | 0 | 0.100 | 0.4409 / 0.4394 | -0.35 % | 0.5478 / 0.5460, -0.32 % | 0.5361 / 0.5337, -0.45 % | -0.01, +0.00 | 48.0 / 48.0 | 0.4358 / 0.4343 | 0.3456 / 0.3445 | -0.44 % |
| D | 0 | 0.140 | 0.4296 / 0.4279 | -0.38 % | 0.6368 / 0.6350, -0.28 % | 0.6573 / 0.6546, -0.42 % | +0.05, +0.04 | 38.7 / 38.7 | 0.4871 / 0.4855 | 0.4393 / 0.4376 | -0.30 % |
| D | 0 | 0.200 | no result / no result | - | 0.7417 / 0.7408, -0.13 % | no result / no result, - | -0.02, no result | no result / no result | 0.5388 / 0.5374 | no result / no result | - |
| D | 0 | 0.260 | no result / no result | - | 0.8298 / 0.8299, +0.02 % | no result / no result, - | -0.11, no result | no result / no result | 0.6452 / 0.6499 | no result / no result | - |
| D | 0 | 0.320 | no result / no result | - | 0.9052 / 0.9081, +0.33 % | no result / no result, - | -0.30, no result | no result / no result | 0.7538 / 0.7780 | no result / no result | - |
| D | 57.2 | **0.060** | 0.0230 / 0.0230 | +0.04 % | 0.1233 / 0.1231, -0.18 % | 0.1015 / 0.1013, -0.18 % | -0.12, -0.05 | 3.7 / 3.8 | 0.1452 / 0.1450 | 0.1010 / 0.1010 | +0.04 % |
| D | 57.2 | 0.100 | 0.0379 / 0.0380 | +0.03 % | 0.2048 / 0.2045, -0.18 % | 0.1695 / 0.1692, -0.18 % | -0.12, -0.06 | 4.2 / 4.3 | 0.1905 / 0.1900 | 0.1297 / 0.1297 | +0.04 % |
| D | 57.2 | 0.140 | 0.0526 / 0.0526 | -0.02 % | 0.2851 / 0.2846, -0.18 % | 0.2373 / 0.2369, -0.18 % | -0.11, -0.07 | 4.8 / 4.9 | 0.2340 / 0.2333 | 0.1591 / 0.1590 | -0.01 % |
| D | 57.2 | 0.200 | 0.0733 / 0.0731 | -0.20 % | 0.4012 / 0.4004, -0.20 % | 0.3387 / 0.3381, -0.18 % | -0.11, -0.09 | 5.9 / 6.0 | 0.2972 / 0.2961 | 0.2042 / 0.2040 | -0.15 % |
| D | 57.2 | 0.260 | 0.0911 / 0.0908 | -0.31 % | 0.5091 / 0.5081, -0.20 % | 0.4392 / 0.4384, -0.17 % | -0.11, -0.12 | 7.1 / 7.1 | 0.3590 / 0.3576 | 0.2496 / 0.2492 | -0.39 % |
| D | 57.2 | 0.320 | 0.1013 / 0.1010 | -0.32 % | 0.6061 / 0.6049, -0.18 % | 0.5381 / 0.5372, -0.16 % | -0.13, -0.13 | 7.5 / 7.5 | 0.4154 / 0.4138 | 0.2931 / 0.2924 | -0.16 % |

## 5. Step 1: drift gain at a small clock

Clock 0.002 through the top gate, held levels, bias as a fraction of this code's threshold 0.119222, six slots, slot 5 read. Gain: size of the drain wave with the bias over the size
without it, at the same level and contact. I ran every state twice: with the clock on all the time, and in the slot window of the half adder.

With the clock on all the time the states are steady: from slot 4 to slot 5 the wave changes by at most 0.13 % (0.7 of the threshold, level -0.20, no contact), and by less than 0.005 %
at a bias of 0 and 0.5. **In the slot window the states without a contact are not settled when they are read.** At the levels 0 and -0.20 the wave still changes between the read ends 38.864
and 42.864 by 1.0 and 1.8 % at 0.5 of the threshold and by 1.9 and 8.4 % at 0.7. The gain read there differs from the steady one by up to 0.26 dB (0.5) and 0.85 dB (0.7). So the first table is
the one to use for the drift gain. With 10 ohm um and more both ways agree within 0.12 dB.

### Small clock (0.002)

- Clock on all the time. Largest change of the drain wave, as a fraction of its size, for the bias 0 / 0.5 / 0.7: from slot 4 to slot 5 4.2e-05 / 7.7e-06 / 1.3e-03; between the five read ends of slot 5 2.6e-05 / 7.5e-06 / 1.8e-04. The least settled state: 0 ohm um, bias 0.7, level -0.20.
- Clock in the slot window. Largest change of the drain wave, as a fraction of its size, for the bias 0 / 0.5 / 0.7: from slot 4 to slot 5 4.3e-05 / 3.1e-04 / 2.4e-03; between the read ends 38.864 and 42.864 of slot 5 7.1e-04 / 1.8e-02 / 8.4e-02. The least settled state: 0 ohm um, bias 0.7, level -0.20.

**Drift gain in dB, clock on all the time, read in slot 5**

| contact (ohm um) | bias 0.5: level 0 | level -0.20 | level +0.40 | bias 0.7: level 0 | level -0.20 | level +0.40 |
|---|---|---|---|---|---|---|
| 0 | 6.29 | 7.13 | 2.51 | 10.85 | 9.23 | 4.03 |
| 10 | 3.48 | 4.47 | 1.68 | 5.50 | 6.72 | 2.66 |
| 20 | 2.26 | 3.07 | 1.13 | 3.54 | 4.72 | 1.81 |
| 30 | 1.55 | 2.20 | 0.76 | 2.44 | 3.42 | 1.24 |
| 45 | 0.89 | 1.37 | 0.39 | 1.43 | 2.17 | 0.68 |
| 57.2 | 0.54 | 0.92 | 0.19 | 0.91 | 1.49 | 0.38 |
| 100 | -0.06 | 0.11 | -0.15 | -0.01 | 0.25 | -0.16 |
| 150 | -0.26 | -0.20 | -0.27 | -0.34 | -0.24 | -0.35 |
| 200 | -0.31 | -0.28 | -0.29 | -0.42 | -0.39 | -0.40 |

**Drift gain in dB, clock in the slot window as in the half adder, read end 42.864 (38.864) of slot 5**

| contact (ohm um) | bias 0.5: level 0 | level -0.20 | level +0.40 | bias 0.7: level 0 | level -0.20 | level +0.40 |
|---|---|---|---|---|---|---|
| 0 | 6.11 (6.03) | 7.19 (7.11) | 2.53 (2.55) | 10.24 (10.07) | 10.08 (9.54) | 4.08 (4.10) |
| 10 | 3.48 (3.47) | 4.48 (4.48) | 1.68 (1.68) | 5.48 (5.46) | 6.82 (6.84) | 2.66 (2.66) |
| 20 | 2.26 (2.26) | 3.07 (3.07) | 1.13 (1.13) | 3.54 (3.54) | 4.72 (4.72) | 1.81 (1.81) |
| 30 | 1.55 (1.55) | 2.20 (2.20) | 0.76 (0.76) | 2.44 (2.44) | 3.43 (3.43) | 1.24 (1.24) |
| 45 | 0.89 (0.89) | 1.37 (1.37) | 0.39 (0.39) | 1.43 (1.43) | 2.17 (2.17) | 0.68 (0.68) |
| 57.2 | 0.54 (0.54) | 0.92 (0.92) | 0.19 (0.19) | 0.91 (0.91) | 1.49 (1.49) | 0.38 (0.38) |
| 100 | -0.06 (-0.06) | 0.11 (0.11) | -0.15 (-0.15) | -0.01 (-0.01) | 0.25 (0.25) | -0.16 (-0.16) |
| 150 | -0.26 (-0.26) | -0.20 (-0.20) | -0.27 (-0.27) | -0.34 (-0.34) | -0.24 (-0.24) | -0.35 (-0.35) |
| 200 | -0.31 (-0.31) | -0.28 (-0.28) | -0.29 (-0.29) | -0.42 (-0.42) | -0.39 (-0.39) | -0.40 (-0.40) |

**Size of the drain wave per unit of the clock, clock on all the time**

| contact (ohm um) | bias 0: level 0 | -0.20 | +0.40 | bias 0.5: level 0 | -0.20 | +0.40 | bias 0.7: level 0 | -0.20 | +0.40 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 5.6003 | 5.1063 | 4.3672 | 11.5577 | 11.6001 | 5.8331 | 19.5344 | 14.7789 | 6.9486 |
| 10 | 3.8225 | 3.6726 | 3.2244 | 5.7081 | 6.1446 | 3.9129 | 7.2013 | 7.9646 | 4.3788 |
| 20 | 2.9626 | 2.9253 | 2.5803 | 3.8449 | 4.1668 | 2.9395 | 4.4517 | 5.0354 | 3.1768 |
| 30 | 2.4656 | 2.4738 | 2.1873 | 2.9473 | 3.1878 | 2.3875 | 3.2646 | 3.6696 | 2.5238 |
| 45 | 2.0284 | 2.0629 | 1.8329 | 2.2467 | 2.4144 | 1.9172 | 2.3927 | 2.6494 | 1.9831 |
| 57.2 | 1.8110 | 1.8529 | 1.6545 | 1.9274 | 2.0592 | 1.6913 | 2.0105 | 2.2004 | 1.7285 |
| 100 | 1.4379 | 1.4821 | 1.3465 | 1.4287 | 1.5010 | 1.3228 | 1.4356 | 1.5246 | 1.3218 |
| 150 | 1.2731 | 1.3129 | 1.2093 | 1.2352 | 1.2836 | 1.1722 | 1.2235 | 1.2764 | 1.1610 |
| 200 | 1.1972 | 1.2337 | 1.1453 | 1.1555 | 1.1944 | 1.1073 | 1.1401 | 1.1799 | 1.0939 |

**Small-clock wave for unequal bits per unit of the clock (levels -0.20 and +0.40), clock on all the time, and in % of no contact**

| contact (ohm um) | bias 0 | bias 0.5 | bias 0.7 |
|---|---|---|---|
| 0 | 2.9581 (100.0 %) | 9.9642 (100.0 %) | 16.5377 (100.0 %) |
| 10 | 1.4400 (48.7 %) | 3.3846 (34.0 %) | 5.4462 (32.9 %) |
| 20 | 0.8433 (28.5 %) | 1.6424 (16.5 %) | 2.4098 (14.6 %) |
| 30 | 0.5587 (18.9 %) | 0.9696 (9.7 %) | 1.3393 (8.1 %) |
| 45 | 0.3521 (11.9 %) | 0.5451 (5.5 %) | 0.7090 (4.3 %) |
| 57.2 | 0.2662 (9.0 %) | 0.3847 (3.9 %) | 0.4828 (2.9 %) |
| 100 | 0.1471 (5.0 %) | 0.1782 (1.8 %) | 0.2041 (1.2 %) |
| 150 | 0.1058 (3.6 %) | 0.1123 (1.1 %) | 0.1192 (0.7 %) |
| 200 | 0.0890 (3.0 %) | 0.0880 (0.9 %) | 0.0889 (0.5 %) |

## 6. Step 2: noise at rest

8 rows of 17 slots per level and contact, seeds of the plan, slots 1 to 16. k is the root mean square of the real and of the imaginary part together, divided by the
noise size 0.00384.

- **Doubling the noise** at 57.2 ohm um with the same seeds changes k by at most 0.02 %.
- **Scatter.** The standard error of k at one read end is 4 % (at most 7 %), from the scatter between the 8 rows. The plan takes other seeds for each contact, so this scatter does
  not drop out of k(0)/k(R).
- **A value without this scatter.** I split the stored drain density of the same rows into the 64 known tones of each row's noise. That gives the answer of the cell at every tone, and
  from it the mean of k^2 over the phases and the band ("from the tones"). It agrees with the rows within their scatter. For rule B I would take these:
  k(0)/k(R) = 1.666, 2.936, 4.438, 6.215 at 20, 57.2, 100, 150 ohm um. Pooled over the five read ends the rows give 1.621, 2.873, 4.370, 6.008.

splitting the drain density into the tones of the noise leaves at most 1.0e-02 of it

### Noise at rest: k(R, level), root mean square of the real and the imaginary part of the drain phasor over 8 rows of 16 slots, divided by the noise size

| contact (ohm um) | bit 0: read end 38.864 | 42.864 | 46.864 | 50.864 | 54.864 | all five | bit 1: 38.864 | 42.864 | 46.864 | 50.864 | 54.864 | all five |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 2.4596 | 2.4804 | 2.3730 | 2.4258 | 2.5134 | 2.4509 | 2.6059 | 2.6200 | 2.5153 | 2.4995 | 2.3740 | 2.5245 |
| 10 | 1.9672 | 1.9814 | 2.0501 | 2.0625 | 2.0079 | 2.0142 | 1.8837 | 1.7739 | 1.7385 | 1.8062 | 1.8706 | 1.8154 |
| 20 | 1.5783 | 1.5786 | 1.6975 | 1.6459 | 1.5259 | 1.6063 | 1.4575 | 1.4717 | 1.4297 | 1.4781 | 1.4613 | 1.4597 |
| 30 | 1.3596 | 1.3516 | 1.3818 | 1.3317 | 1.3162 | 1.3484 | 1.1293 | 1.1166 | 1.1307 | 1.1986 | 1.3067 | 1.1785 |
| 45 | 1.0902 | 1.1571 | 1.1334 | 1.1138 | 1.0721 | 1.1137 | 0.9618 | 0.9615 | 0.9492 | 0.9600 | 0.9456 | 0.9556 |
| 57.2 | 0.9194 | 0.9427 | 0.9746 | 0.8885 | 0.8743 | 0.9206 | 0.7826 | 0.8553 | 0.7865 | 0.8029 | 0.8092 | 0.8077 |
| 100 | 0.6320 | 0.6247 | 0.5967 | 0.6151 | 0.5925 | 0.6124 | 0.5293 | 0.5332 | 0.5085 | 0.5137 | 0.5281 | 0.5227 |
| 150 | 0.4453 | 0.4647 | 0.4527 | 0.4464 | 0.4919 | 0.4605 | 0.3542 | 0.3658 | 0.3515 | 0.3655 | 0.3715 | 0.3618 |
| 200 | 0.3532 | 0.3559 | 0.3560 | 0.3382 | 0.3327 | 0.3473 | 0.3025 | 0.2746 | 0.2685 | 0.2780 | 0.2769 | 0.2803 |

standard error of k at one read end, from the scatter between the 8 rows: 4.2 % on average, at most 7.3 %

**k without the scatter of the seeds, from the answer of the cell to each tone of the same rows (mean over the band and the phases), and k(R) as rule B needs it (mean square over both bit states)**

| contact (ohm um) | bit 0 | bit 1 | k(R) from the rows, 42.864 | all five read ends | from the tones | k(0)/k(R): 42.864 | all five | from the tones |
|---|---|---|---|---|---|---|---|---|
| 0 | 2.5900 | 2.5161 | 2.5512 | 2.4880 | 2.5533 | 1.000 | 1.000 | 1.000 |
| 10 | 1.9805 | 1.8489 | 1.8805 | 1.9174 | 1.9158 | 1.357 | 1.298 | 1.333 |
| 20 | 1.6014 | 1.4615 | 1.5261 | 1.5348 | 1.5331 | 1.672 | 1.621 | 1.666 |
| 30 | 1.3413 | 1.2061 | 1.2397 | 1.2663 | 1.2755 | 2.058 | 1.965 | 2.002 |
| 45 | 1.0754 | 0.9521 | 1.0638 | 1.0377 | 1.0156 | 2.398 | 2.398 | 2.514 |
| 57.2 | 0.9247 | 0.8112 | 0.9000 | 0.8660 | 0.8698 | 2.834 | 2.873 | 2.936 |
| 100 | 0.6168 | 0.5305 | 0.5807 | 0.5693 | 0.5753 | 4.393 | 4.370 | 4.438 |
| 150 | 0.4427 | 0.3763 | 0.4182 | 0.4141 | 0.4108 | 6.100 | 6.008 | 6.215 |
| 200 | 0.3449 | 0.2911 | 0.3178 | 0.3156 | 0.3191 | 8.027 | 7.883 | 8.002 |
twice the noise at 57.2 ohm um, bit 0, same seeds: k changes by +0.02, -0.01, +0.02, -0.00, +0.01 % at the five read ends
twice the noise at 57.2 ohm um, bit 1, same seeds: k changes by +0.00, +0.01, +0.01, -0.00, +0.00 % at the five read ends

## 7. Steps 3 and 4: how to run them, and how long they take

I did not run steps 3 and 4. `drive_rows.py` is ready for them. It is started on the processor and starts one job per batch on the graphics processor itself, each
through `common/with_gpu.py`:

    python -B -X utf8 drive_rows.py plan my_table.json      rows, batches, estimated time
    python -B -X utf8 drive_rows.py all  my_table.json      tuning rows, choice of the clock by rule 9, test rows, read   (or one by one: tune, test, read)

Give absolute paths, set OMP_NUM_THREADS=2, and run it in the background. `my_table.json` needs only the noise sizes; everything else has the plan's values. `table_example.json` is a complete example with Part VI's size at every contact:

    {"noise_size": {"B": {"0": 0.00384, "20": A_n(20), "57.2": ..., "100": ..., "150": ...}, "A": {"57.2": 0.00384, "100": 0.00384}}, "out": "rows"}

- **Tuning rows**: one noise-free pair per design, contact and clock (shared by both noise rules) and 8 pairs with noise, seeds
  9000000 + 100000 (2 d + a) + 10000 r + 1000 c + 10 p, one more for arm B. Without a contact the rows are those of `control/source_rows.py` with their stored
  seeds. 664 rows for the whole plan.
- **Choice**: read end by the largest min(F_S, F_C) on the noisy tuning rows (`recount.py`, `choose`). A clock is admissible if all three margins without noise are
  positive, the largest fluid speed of the noisy tuning rows (in the grid cells, as in Part VI) is at most 0.386, the slowest wave against the drift is at least 0.429
  in both states (`r3_read.py`, `slowest`: smallest sqrt(K h_s) - J/h_s along the cell), and no row blew up. Among these the largest min(F_S, F_C) wins. The result
  says "at the end of the list" or "no clock of the list is admissible; best one anyway" where that is so.
- **Test rows**: rule B only, at the chosen clock, with frozen axes, thresholds and read end; 64 and 64 pairs at once and twice the noise, without a contact 64, 64, 32, 32
  pairs. 2,048 rows for the whole plan. `"test_at": {"N": {"57.2": 0.2}}` forces a clock; the result then says so.
- A batch that is stored is not run again. If a noise size is changed later, the driver refuses to mix it with stored rows and asks for another folder (`out`).
- Results: `<out>/tune_*.json` and `<out>/test_*.json` (every phasor), `<out>/read.json` (all tables as numbers), printed tables.

**Measured times** on the graphics processor (`timing.py`, short runs of 6,400 steps; a row of 17 slots has 863,520 steps):

| rows in the batch | ms per step | one batch of 17 slots | per row | reference step instead |
|---|---|---|---|---|
| 16 | 0.410 | 5.9 min | 22 s | 0.996 ms, 14.3 min |
| 64 | 0.416 | 6.0 min | 5.6 s | |
| 128 | 0.464 | 6.7 min | 3.1 s | 1.122 ms, 16.1 min |
| 256 | 0.553 | 8.0 min | 1.9 s | |
| 384 | 0.677 | 9.7 min | 1.5 s | |
| 512 | 0.786 | 11.3 min | 1.3 s | 1.974 ms, 28.4 min |
| 768 | 1.068 | 15.4 min | 1.20 s | |
| 1024 | 1.419 | 20.4 min | 1.20 s | |
| 1536 | 2.117 | 30.5 min | 1.19 s | |

Whole runs of 17 slots: 160 rows 433 s (0.495 ms per step), 16 rows 361 s, 8 rows 360 s, 6 rows 365 s, setting up included. Batches above 768 rows save nothing. The whole
plan is then 664 tuning rows in one batch (about 14 min) and 2,048 test rows in three batches (about 14 min each): **about one hour** of the graphics processor, plus the
wait for it.

**What the held states suggest for the choice of the clock** (*inferred, not run*). The table gives the largest fluid speed of the held states without noise, in the grid cells. The limit is 0.386.
Noise adds to the speed: about 0.01 in the tiny job with Part VI's size (0.145 without, 0.154 with noise). Rule B's size at 57.2 ohm um is 2.9 times Part VI's, times the ratio of the thermal
noise sigma_T(R)/sigma_T(0) that I do not know. So it may add up to about 0.03.

| design, contact | strongest clock of the list below the limit | the next clock |
|---|---|---|
| N, 20 ohm um | 0.200 (0.351) | 0.260 (0.441) |
| N, 57.2 ohm um | 0.320 (0.328) | 0.400 (0.410) |
| N, 100 and 150 ohm um | 0.400 (0.275 and 0.195), the last one of the list | - |
| D, 57.2 ohm um | 0.260 (0.359), the last one of its list; noise may push it over the limit, then 0.200 (0.297) | 0.320 (0.415), not in the list |

So the answer "at the end of the list" is likely for N at 100 and 150 ohm um and possible for D at 57.2 ohm um.

## 8. What I would change in the plan, and limits

**In the plan** (I did what it says in every point)
1. *k(R) with other seeds for each contact.* The scatter of k is about 4 % per value, so A_n(R) of rule B would carry a random error of several percent, and F with it. Better: the
   same seeds for all contacts, or the values "from the tones" of section 6. I give both.
2. *Held states of D without a contact above 0.140.* Bit 1 has no result there, because the drain runs empty (section 4). The plan does not need these states later (its tuning
   rows of D without a contact are at 0.060 only), but no percentage "of the same clock without a contact" exists for D at 0.200 and more.
3. *The power balance of T4* should name the kinetic energy that the fluid carries through the source end. At the published clock without a contact it is up to 29 % of the power.
4. *The later read ends.* The clock window closes 46.86 after the start of the slot. The read ends 46.864, 50.864 and 54.864 see the falling wave, as in Part VI. The tables
   use 42.864 and 38.864.

**Of the model with the contact**
- With drift, a contact whose resistance follows the density has another steady voltage drop in each bit state. As the plan says, I take that drop as supplied by the
  bias source.
- Many held states run faster than the ceiling of 0.429 (the Fermi velocity): without a contact from the clock 0.200 (N) and 0.100 (D) on, with up to 0.77 in the grid cells and 0.91 at x = 0.
  Their numbers show what the equations do, not what a device would do.
- The noise stands in series with the contact, as the plan sets it. The noise of the fluid itself is not in this code.
- One code, one cell length, one grid (240 cells) for all rows with noise.

## 9. Not done, not sure

**Not done**
- Steps 3 and 4, as the brief says. The driver ran one tiny job on the graphics processor (N, 57.2 ohm um). Rows with drift and rows without a contact have not gone through it from end to end. Their
  parts were checked one by one: the step in T6, T7 and step 2, the row builder and the reader against the package's stored rows, the book-keeping with made-up rows.
- No second method in this folder checks the held states with a contact. T3 and T4 check the contact itself; the comparison with the reference program is the orchestrator's.
- No limit for an ever finer grid: the errors do not fall with a clean power of the grid spacing.

**Not blind.** The plan says that those who run Part VI's codes are not given the estimates of 20 December. But the brief told me to read all of PLAN.md, and PLAN.md states them. The notes shown to me at the
start of the session also say that a contact cuts the signal and removes the drift gain. So I knew the size of the expected result. I did not open `part6-ideas` or the folders of the other
subagents, and I set nothing by these estimates: the contact law, values, clocks and seeds are the plan's.

**Other points**
- The brief names my folder `contact\${own}`; the name was not filled in. I used `contact\second`, which was there and empty.
- *Rules bent, briefly:* `tables.py rest` ran for about two minutes without a limit on its threads. I stopped it (my own process) and set the limit to two. A few checks of under a
  minute ran beside two long jobs of mine. Two checks of three and five minutes (`t2_drift.py`, `t8_time_step.py`) ran in the foreground. Two small scripts to look at stored numbers lay in the session's
  scratch folder for a few minutes before I moved them here; on that occasion I saw a list of the file names in that folder, but opened nothing there.
- The package: no `__pycache__` folder is in it, and all 601 files have the hashes of `common/package_before.sha256` (checked at 11:26, after all runs).

## 10. Files

- `contact_second.py` the module; `contact_fast.py` the same step, faster; `runs.py` all batches of steps 1 and 2 and of T1, T2, T6; `raw/` their results as they came.
- `held_second.json`, `small_second.json`, `rest_second.json` (made by `tables.py` from `raw/`); `tables.py` prints all tables of this report.
- `t0_quick.py`, `t1_read.py`, `t2_read.py`, `t2_drift.py`, `t3_reflection.py`, `t4_power.py`, `t6_read.py`, `t7_gpu.py`, `t7_time.py`,
  `t8_whole_plan.py`, `t8_time_step.py`, `t9_blowup.py`, `small_look.py`, `t2_again.py`, `t4_again.py`, `timing.py`; their logs in `logs/`.
- `drive_rows.py`, `table_example.json`, `table_tiny.json`, `rows_tiny/`; `NOTES.md` working notes; `report_template.md` and `make_report.py` build this file.

SHA-256 of the three data files when they were first complete (23 December 2026). None has been written again since.

    bc51dcda7e24ebe9b90c46fd02077bb032d25c1db1c7c0f864e4ec06258fbd49  held_second.json    11:04   364 rows: 312 on 240 grid cells, 52 on 480
    4dc87f50cccb3f8cb353fcae92c515dd7ed4ae71d9973d47a22ccae922907be9  small_second.json   11:03   162 rows
    c04e1f7206a0ac0f0cfa162fd7a0aef57fafddb1ae8598d6bd050592155b510f  rest_second.json    10:10   20 entries from 160 rows of 17 slots
