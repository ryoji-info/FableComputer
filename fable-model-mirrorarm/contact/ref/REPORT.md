# Reference for the contact test: linear solution, third program, thermal noise

Reference subagent, 23 December 2026. First step towards Part VII, plan in `..\PLAN.md`.
Everything here is a result of the cell model. Nothing was built or measured. Nothing was sent anywhere.
Words used here: "bit 0" is the level -0.20, "bit 1" the level +0.40. "Unequal bits" is the size of the difference of the two drain
waves, |Z1 - Z0|, as in Part VI. "N" is the design without drift, "D" the final design's drift, J = 0.05975. Contacts are in ohm um.

**State: complete, 11:48.** R1, R2 and R3 stand; the three json files are complete (hashes in Section 7).

**In short.** All numbers are for the cell model. "57.2" is the ballistic limit of one perfect contact at 10^12 cm^-2, 102 ohm um the wave impedance of the source stretch.

| | no contact | 57.2 ohm um | 100 ohm um |
|---|---|---|---|
| wave for unequal bits, no drift, published clock 0.140 (third program) | 0.2923 | 0.0375 = 12.8 % | 0.0206 = 7.0 % |
| wave for unequal bits, drift 0.05975, published clock 0.060 (third program) | 0.3965 | 0.0231 = 5.8 % | 0.0107 = 2.7 % |
| the same per unit clock for a small clock, no drift (linear solution) | 2.924 | 0.266 = 9.1 % | 0.147 = 5.0 % |
| the same per unit clock for a small clock, drift at half the threshold (linear) | 9.890 | 0.387 = 3.9 % | 0.179 = 1.8 % |
| drift gain at half the threshold, unshifted cell / wave for unequal bits (linear) | +6.33 / +10.59 dB | +0.54 / +3.27 dB | -0.06 / +1.73 dB |
| size of the source noise by rule B over Part VI's | 1 | 2.449 | 3.388 |

- With 57.2 ohm um the strongest clock of the list that keeps the fluid speed at or below 0.386 gives 0.0818 without drift (clock 0.320, speed 0.329) and 0.0915 with drift (clock 0.260, speed 0.360): 28 % and 23 % of the published wave without a contact.
- Part VI's noise size 0.00384 is the thermal noise of a cell 0.69 um wide at 353 K without a contact, at rest. The two methods for the thermal noise agree to 0.11 %.
- **Rule B is matched at rest. With the clock on it gives less than the thermal noise**: 0.66 of it without a contact (no drift, clock 0.140), 0.99 at 57.2 and 0.140, 0.82 at 57.2 and 0.320; with drift 0.75 without a contact (0.060) and 0.94 at 57.2 (0.200). The thermal noise at the drain does not change with the clock, the source noise at the drain falls (Section 4.6).
- With no contact and a clock of 0.260 and more (no drift) or 0.140 and more (drift) the density reaches zero at a bit level: the equations have no solution there. The same happens with small contacts at stronger clocks (Section 3.2).
- A check that is just outside its band: small clock, 100 cells, no contact, levels -0.20 and +0.40: 3.1 and 3.3 % from the linear solution, asked were 1 to 3 %. On 200 cells it is 0.9 %.

## 1. Equations and conditions as coded

Part VI, Appendix A.1, in model units (h density, q flow, P viscous stress, h_s rest density of the bit level, m = sqrt(h_s)):

    dh/dt + dq/dx = 0
    dq/dt + d(q^2/h - P)/dx + (h/m) d[m K (h - h_ref)]/dx = -(q - h J/h_s)/tau
    tau_ee dP/dt + P = nu0 h d(q/h)/dx

h_s = 1 + sigma W1(x) with an edge of 10 nm at the end of the source-side S gate. K comes from Part I's Eq. (1) at the local rest density
with the gate distances of the stretch, so it jumps at both ends of the gap (0.361032 and 0.430923 at h_s = 1). h_ref is h_s plus the
swing of the clock through the top gate. f0 = 1 THz, tau = 3.4359, nu0 = 0.01544, tau_ee = 0.3356.

**Contact** at x = 0, with H0 = h_ref(0,t) + n(t):

    m K [h(0,t) - H0(t)] = - Z_s [q(0,t) - J],     Z_s = R / 169.75

**Stress at x = 0.** With drift every small wave meets a source end where fluid flows in. Two conditions hold: the contact law and zero
stress. Without drift only one wave enters a cell at rest, so only one condition may be asked for. Three readings of the contact law are
then possible. They are named after what the contact holds:

- 'dens': the density alone, phi(0) = - Z_s q, with phi = m K (h - h_ref); the stress is what comes from inside.
- 'pres': the whole pressure, phi(0) - (m/h_s) P(0) = - Z_s q. This is the limit of two conditions for a drift that goes to zero, and it is
  the pressure form with the contact for a small wave. Only with it does the energy balance at rest close.
- 'half': phi(0) - (m/h_s) P(0)/2 = - Z_s q. This is what a program does with a small wave if it sets the stress to zero while fluid flows
  in and leaves it alone while fluid flows out: half of the time each, so on average half the stress.

'half' is used as the main reading without drift, because the plan's rule (zero stress while fluid flows in, no condition while it flows
out) gives it. The third program confirms it (Section 3.1).

**Drain** at x = L: q = J.

**The read.** y = h(L) - h_ref(L) = Im(Z exp(i w0 t)) over the one carrier period that ends at the read end. Sizes are |Z|.

## 2. R1: linear solution in the frequency domain

Program `lin_cell.py`, written new from the equations. The cell is cut into 19 pieces with an edge at each jump of K; in each piece the
fields are polynomials (Chebyshev points). With drift: three waves about the computed rest state, with the stress in full. Results:
`lin_ref.json`, `lin_ref.log`; thresholds a second way: `lin_threshold.json`.

### 2.1 Checks

| check | result |
|---|---|
| 12, 16, 22 points per piece, finer pieces | answers change by at most 1e-6 |
| second solution: integration through the cell (Radau, own right side), 8 cases with contacts and drifts | relative distance at most 4.1e-9 |
| Part VI's Table B7 (small signal fed at the source end, J = 0.05975; levels 0, -0.20, +0.40) | 11.19, 10.96, 5.66 here; first code 11.12, 11.06, 5.78. Phases of the two levels -35.0 and +28.7 degrees; first code -35.0 and +29.3 |
| threshold without a contact, level 0 | 0.11899; Part VI's codes 0.11950 and 0.11922 |
| drift gain at 0.7 of 0.1195, level 0, no contact | +10.93 dB; Part VI's codes +10.93 and +10.85 |
| drift taken to zero with two conditions (J = 0.02, 0.005, 0.00125) | distance from 'pres' falls in proportion to J: 0.231, 0.051, 0.012 at R = 0; 0.057, 0.014, 0.0035 at 57.2 |
| energy at rest: clock power = friction + viscous loss + Z_s times mean square current | 'pres', level 0: exact to 1e-10. 'dens' leaves -3.7 % at R = 0 and -0.8 % at 57.2 |

**A finding on the model, not on the contact.** At a step of the rest density (levels -0.20 and +0.40) the balance does not close even with
'pres': -7.6 % and -12.2 % of the clock's power are left at R = 0, -2.2 % and -2.9 % at 57.2. The reason is the form of the viscous force
in Part VI, dP/dx. Where m = sqrt(h_s) varies, the energy asks for (1/m) d(m P)/dx. With that form the balance closes to 4e-8 at every level.
The model's form lets a little energy in at the step. The clock's answers in this test use the model as Part VI has it.

How much it matters for the clock's answers (`lin_passive.py`, no drift, 'half'): with the passive form the two waves are 7 and 12 % smaller at R = 0 and 2 to 3 % smaller at 57.2. The wave for unequal bits is 14 % smaller at R = 0 and 2.6 % smaller at 57.2. A contact of 57.2 then leaves 0.103 of it instead of 0.091.

### 2.2 Numbers

**Answer at the drain per unit clock through the top gate at 1 THz** (size at phase in degrees), and from the two bit levels the angle between the bits and the wave for unequal bits.

No drift, stress reading 'half':

| R (ohm um) | level 0 | -0.20 (bit 0) | +0.40 (bit 1) | angle between the bits | unequal bits | over R = 0 |
|---|---|---|---|---|---|---|
| 0 | 5.5969 at -96.82 | 5.0747 at -110.59 | 4.3000 at -75.47 | 35.12 | 2.9235 | 1.000 |
| 10 | 3.8201 at -105.65 | 3.6551 at -114.95 | 3.1891 at -92.10 | 22.84 | 1.4303 | 0.489 |
| 20 | 2.9606 at -112.25 | 2.9138 at -119.19 | 2.5588 at -103.17 | 16.02 | 0.8399 | 0.287 |
| 30 | 2.4639 at -117.73 | 2.4655 at -123.18 | 2.1728 at -111.42 | 11.76 | 0.5572 | 0.191 |
| 45 | 2.0271 at -124.60 | 2.0572 at -128.61 | 1.8238 at -120.83 | 7.78 | 0.3516 | 0.120 |
| 57.2 | 1.8098 at -129.31 | 1.8485 at -132.53 | 1.6479 at -126.79 | 5.74 | 0.2660 | 0.091 |
| 100 | 1.4370 at -141.50 | 1.4797 at -143.21 | 1.3436 at -140.95 | 2.26 | 0.1470 | 0.050 |
| 150 | 1.2722 at -150.40 | 1.3114 at -151.38 | 1.2077 at -150.46 | 0.93 | 0.1056 | 0.036 |
| 200 | 1.1964 at -156.14 | 1.2325 at -156.79 | 1.1444 at -156.33 | 0.46 | 0.0887 | 0.030 |

Drift 0.5 of 0.1195:

| R (ohm um) | level 0 | -0.20 (bit 0) | +0.40 (bit 1) | angle between the bits | unequal bits | over R = 0 |
|---|---|---|---|---|---|---|
| 0 | 11.5938 at -87.04 | 11.4717 at -121.38 | 5.7582 at -61.83 | 59.55 | 9.8897 | 1.000 |
| 10 | 5.7135 at -95.87 | 6.1111 at -112.20 | 3.8816 at -81.76 | 30.44 | 3.3925 | 0.343 |
| 20 | 3.8462 at -102.20 | 4.1526 at -112.17 | 2.9233 at -93.95 | 18.22 | 1.6518 | 0.167 |
| 30 | 2.9474 at -107.74 | 3.1801 at -114.47 | 2.3777 at -102.86 | 11.61 | 0.9764 | 0.099 |
| 45 | 2.2463 at -115.13 | 2.4105 at -119.20 | 1.9117 at -113.07 | 6.13 | 0.5490 | 0.056 |
| 57.2 | 1.9267 at -120.45 | 2.0567 at -123.26 | 1.6875 at -119.65 | 3.61 | 0.3874 | 0.039 |
| 100 | 1.4278 at -134.97 | 1.5003 at -135.83 | 1.3209 at -135.71 | 0.12 | 0.1794 | 0.018 |
| 150 | 1.2344 at -145.89 | 1.2834 at -146.13 | 1.1708 at -146.71 | -0.58 | 0.1133 | 0.011 |
| 200 | 1.1547 at -152.90 | 1.1945 at -152.97 | 1.1060 at -153.53 | -0.56 | 0.0892 | 0.009 |

Drift 0.7 of 0.1195:

| R (ohm um) | level 0 | -0.20 (bit 0) | +0.40 (bit 1) | angle between the bits | unequal bits | over R = 0 |
|---|---|---|---|---|---|---|
| 0 | 19.6880 at -93.69 | 14.5293 at -150.09 | 6.8907 at -57.83 | 92.26 | 16.3240 | 1.000 |
| 10 | 7.2134 at -95.64 | 7.9177 at -120.16 | 4.3584 at -78.98 | 41.18 | 5.4531 | 0.334 |
| 20 | 4.4553 at -100.11 | 5.0236 at -113.70 | 3.1676 at -91.18 | 22.52 | 2.4231 | 0.148 |
| 30 | 3.2659 at -104.85 | 3.6655 at -113.39 | 2.5189 at -100.00 | 13.40 | 1.3480 | 0.083 |
| 45 | 2.3927 at -111.79 | 2.6483 at -116.48 | 1.9806 at -110.18 | 6.30 | 0.7135 | 0.044 |
| 57.2 | 2.0102 at -117.07 | 2.2000 at -120.03 | 1.7268 at -116.84 | 3.19 | 0.4855 | 0.030 |
| 100 | 1.4348 at -132.17 | 1.5247 at -132.66 | 1.3207 at -133.43 | -0.77 | 0.2049 | 0.013 |
| 150 | 1.2226 at -143.89 | 1.2766 at -143.75 | 1.1597 at -145.03 | -1.27 | 0.1200 | 0.007 |
| 200 | 1.1393 at -151.46 | 1.1802 at -151.24 | 1.0924 at -152.26 | -1.02 | 0.0900 | 0.006 |

**What the choice of the stress condition does without drift** (wave for unequal bits; largest change of a single answer against 'half').

| R (ohm um) | 'half' | 'dens' | 'pres' | largest change of an answer |
|---|---|---|---|---|
| 0 | 2.9235 | 2.9342 | 2.9103 | 3.0 % |
| 10 | 1.4303 | 1.4231 | 1.4367 | 2.0 % |
| 20 | 0.8399 | 0.8297 | 0.8497 | 1.5 % |
| 30 | 0.5572 | 0.5475 | 0.5667 | 1.1 % |
| 45 | 0.3516 | 0.3437 | 0.3593 | 0.8 % |
| 57.2 | 0.2660 | 0.2595 | 0.2723 | 0.7 % |
| 100 | 0.1470 | 0.1435 | 0.1504 | 0.3 % |
| 150 | 0.1056 | 0.1036 | 0.1076 | 0.2 % |
| 200 | 0.0887 | 0.0873 | 0.0901 | 0.1 % |

**Drift gain in dB** (answer with drift over answer without, 'half').

| R (ohm um) | 0.5: level 0 | -0.20 | +0.40 | unequal bits | 0.7: level 0 | -0.20 | +0.40 | unequal bits |
|---|---|---|---|---|---|---|---|---|
| 0 | +6.33 | +7.08 | +2.54 | +10.59 | +10.93 | +9.14 | +4.10 | +14.94 |
| 10 | +3.50 | +4.46 | +1.71 | +7.50 | +5.52 | +6.71 | +2.71 | +11.62 |
| 20 | +2.27 | +3.08 | +1.16 | +5.88 | +3.55 | +4.73 | +1.85 | +9.20 |
| 30 | +1.56 | +2.21 | +0.78 | +4.87 | +2.45 | +3.44 | +1.28 | +7.67 |
| 45 | +0.89 | +1.38 | +0.41 | +3.87 | +1.44 | +2.19 | +0.72 | +6.15 |
| 57.2 | +0.54 | +0.93 | +0.21 | +3.27 | +0.91 | +1.51 | +0.41 | +5.23 |
| 100 | -0.06 | +0.12 | -0.15 | +1.73 | -0.01 | +0.26 | -0.15 | +2.89 |
| 150 | -0.26 | -0.19 | -0.27 | +0.61 | -0.35 | -0.23 | -0.35 | +1.11 |
| 200 | -0.31 | -0.27 | -0.30 | +0.05 | -0.43 | -0.38 | -0.40 | +0.13 |

**Resonance.** Peak of the answer against the frequency of the clock and its full width at half power (THz); in brackets the free wave: frequency and width -rate/pi (THz). A dash: the answer does not fall to half its power above the peak within 2.4 THz.

| R (ohm um) | no drift, level 0 | no drift, level -0.20 | no drift, level +0.40 | 0.5, level 0 | 0.5, level -0.20 | 0.5, level +0.40 | 0.7, level 0 | 0.7, level -0.20 | 0.7, level +0.40 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 1.029, 0.264 (1.007, 0.243) | 1.006, 0.301 (0.977, 0.270) | 1.097, 0.302 (1.070, 0.274) | 1.006, 0.120 (1.000, 0.117) | 0.968, 0.100 (0.964, 0.099) | 1.074, 0.212 (1.060, 0.202) | 0.995, 0.069 (0.993, 0.069) | 0.954, 0.032 (0.953, 0.032) | 1.061, 0.180 (1.050, 0.174) |
| 10 | 1.049, 0.450 (0.998, 0.369) | 1.026, 0.492 (0.968, 0.389) | 1.121, 0.527 (1.059, 0.418) | 1.016, 0.260 (0.994, 0.240) | 0.976, 0.228 (0.958, 0.213) | 1.091, 0.395 (1.050, 0.341) | 1.000, 0.199 (0.986, 0.189) | 0.955, 0.149 (0.947, 0.144) | 1.074, 0.351 (1.040, 0.311) |
| 20 | 1.081, 0.750 (0.989, 0.500) | 1.057, 0.819 (0.959, 0.512) | 1.159, 0.964 (1.049, 0.567) | 1.037, 0.444 (0.987, 0.364) | 0.994, 0.390 (0.951, 0.329) | 1.123, 0.675 (1.042, 0.483) | 1.017, 0.359 (0.979, 0.311) | 0.967, 0.284 (0.941, 0.256) | 1.103, 0.597 (1.031, 0.450) |
| 30 | 1.124, - (0.979, 0.637) | 1.098, - (0.948, 0.641) | 1.214, - (1.039, 0.727) | 1.071, 0.749 (0.980, 0.491) | 1.022, 0.634 (0.944, 0.447) | 1.171, - (1.034, 0.634) | 1.045, 0.595 (0.973, 0.435) | 0.989, 0.466 (0.934, 0.370) | 1.146, - (1.023, 0.597) |
| 45 | 1.220, - (0.962, 0.866) | 1.187, - (0.929, 0.853) | 1.342, - (1.022, 1.002) | 1.148, - (0.970, 0.698) | 1.087, - (0.933, 0.635) | 1.282, - (1.022, 0.885) | 1.114, - (0.962, 0.632) | 1.043, - (0.923, 0.548) | 1.250, - (1.010, 0.838) |
| 57.2 | 1.344, - (0.944, 1.086) | 1.297, - (0.909, 1.055) | 1.523, - (1.004, 1.284) | 1.244, - (0.962, 0.888) | 1.165, - (0.923, 0.804) | 1.434, - (1.014, 1.132) | 1.200, - (0.954, 0.811) | 1.109, - (0.913, 0.705) | 1.393, - (1.001, 1.072) |
| 100 | 1.992, - (-) | 2.040, - (0.703, 3.328) | 2.037, - (-) | 2.260, - (1.033, 2.132) | 2.400, - (0.900, 1.782) | 2.132, - (-) | 2.400, - (0.973, 1.891) | 2.400, - (0.875, 1.519) | 2.209, - (-) |
| 150 | 2.017, - (-) | 2.021, - (-) | 2.065, - (-) | 2.077, - (-) | 2.130, - (-) | 2.108, - (-) | 2.112, - (-) | 2.217, - (-) | 2.126, - (-) |
| 200 | 2.022, - (-) | 2.015, - (-) | 2.074, - (-) | 2.059, - (-) | 2.071, - (-) | 2.104, - (-) | 2.073, - (-) | 2.098, - (-) | 2.113, - (-) |

**Drift at which the cell starts to oscillate by itself** (the free wave of the fundamental no longer decays): drift current J, in brackets the fluid speed over the unshifted part in units of the Fermi velocity, and the frequency. Two ways (impedance on the axis; free wave followed), same digits.

| R (ohm um) | level 0 | -0.20 (bit 0) | +0.40 (bit 1) |
|---|---|---|---|
| 0 | 0.11899 (0.277 vF), 0.976 THz | 0.09528 (0.222 vF), 0.947 THz | none below the Fermi velocity |
| 10 | 0.18056 (0.421 vF), 0.926 THz | 0.13598 (0.317 vF), 0.913 THz | none below the Fermi velocity |
| 20 | 0.23884 (0.557 vF), 0.861 THz | 0.17451 (0.407 vF), 0.873 THz | none below the Fermi velocity |
| 30 | 0.29209 (0.681 vF), 0.788 THz | 0.20987 (0.489 vF), 0.830 THz | none below the Fermi velocity |
| 45 | 0.36161 (0.843 vF), 0.672 THz | 0.25614 (0.597 vF), 0.763 THz | none below the Fermi velocity |
| 57.2 | 0.41012 (0.956 vF), 0.579 THz | 0.28809 (0.672 vF), 0.711 THz | none below the Fermi velocity |
| 100 | none below the Fermi velocity | 0.37127 (0.865 vF), 0.549 THz | none below the Fermi velocity |
| 150 | none below the Fermi velocity | none below the Fermi velocity | none below the Fermi velocity |
| 200 | none below the Fermi velocity | none below the Fermi velocity | none below the Fermi velocity |

Notes on the tables.

- "2.400" as the place of a peak is the edge of the search, not a peak: with 100 ohm um and more the fundamental is gone as a resonance, and
  what is left is a flat answer that the top gate drives directly in the cell.
- The drift gain is a gain of the resonance. With 57.2 ohm um it is +0.5 dB at half the threshold where it was +6.3 dB (level 0).
  The gain of the wave for unequal bits is larger (+3.3 against +10.6 dB), because the drift also turns the two waves against each other.
- The drifts at which a cell with a contact would oscillate are far above any drift of Part VI, and above 0.6 of the Fermi velocity for
  57.2 ohm um. The fluid model is not to be trusted there. They show how far away the threshold moves, nothing more.
- Bit 1 (+0.40) has no threshold, also without a contact. Its free wave comes nearest to growing at about 0.55 of the Fermi velocity.

## 3. R2: the third program with the contact

Program `third.py`: the scheme of Part VI's `control/source_third.py`, written again for many rows at once, with the contact added. Density
and stress stand in the middle of equal grid cells, the flow on the faces, so x = 0 and x = L are points of the flow. Both end conditions are
asked for at their place and at every stage of the Runge-Kutta step. The corrections of the plan's section "The ends of the cell otherwise"
are therefore not needed: there is no ghost cell, no mirror and no state taken at the wrong time.

- Source end, 'density' form (main): h = H0 - Z_s (q - J)/(m K); stress zero while q > 0, continued in a straight line from inside while q < 0.
- 'pressure' form: the same while fluid flows in; while it flows out K h^2/2 - P = K [H0 - Z_s (q - J)/(m K)]^2/2.
- 'R_rest': Z_s times h_s(0)^(-1/2), the contact follows the bit level under it. 'R_now': Z_s times h(0,t)^(-1/2), it follows the density of
  the moment.
- A contact makes the half cell at x = 0 stiff: dq(0)/dt = -(2/dx)(h/m) Z_s q(0) + ... The time step is kept below 2.0 over this rate.
- Where the density reaches zero the model has no solution any more. The program notes the time and drops the row.

### 3.1 Checks

| check | result |
|---|---|
| without a contact against Part VI's stored `source_third.json`, same time step, 100 cells, 12 rows (forms both, density, pressure) | phasors equal to 2e-15, speeds to 3e-06. PASS |
| the held runs (time step up to 1.5 times longer, with drift 60 instead of 150 units of settling) against the same stored rows, 100, 200, 400 cells, 24 rows | phasors within 7.1e-05. Speeds within 3.0e-04, but for one case: bit 0 with drift, 100 cells -1.88 %; 200 cells -0.95 %; 400 cells +0.04 %. PASS for the phasors |
| time step 0.75 instead of 0.5 of the grid time, no drift, 100 cells, clocks 0.140 and 0.400, contacts 0, 57.2, 200 (`third_steps.log`) | phasors change by at most 7.9e-5, speeds by 1.5e-4 |
| small clock 0.002, drift 0.0 of 0.1195, 100 cells, against the linear solution ('half'), 9 contacts, 3 levels | level 0: within 0.20 %. Levels -0.20, +0.40: within 3.1 % without a contact, 0.7 % at 57.2. PASS at every contact from 10 ohm um on; at R = 0 just above the 3 % asked for |
| the same with the pressure form against 'pres' | level 0: within 0.09 %; all: within 3.1 % |
| which reading does the density form follow? Level 0, R = 0, 100 cells | distance from 'half' 0.20 %, from 'dens' 2.6 %, from 'pres' 3.0 % |
| small clock 0.002, drift 0.5 of 0.1195, 100 cells, against the linear solution, 9 contacts, 3 levels | level 0: within 0.07 %. Levels -0.20, +0.40: within 3.3 % without a contact, 0.6 % at 57.2. PASS at every contact from 10 ohm um on; at R = 0 just above the 3 % asked for |
| small clock 0.002, drift 0.0 of 0.1195, 200 cells, against the linear solution ('half'), 9 contacts, 3 levels | level 0: within 0.20 %. Levels -0.20, +0.40: within 0.9 % without a contact, 0.2 % at 57.2. PASS (asked: 1 to 3 %) |
| the same with the pressure form against 'pres' | level 0: within 0.09 %; all: within 0.9 % |
| which reading does the density form follow? Level 0, R = 0, 200 cells | distance from 'half' 0.20 %, from 'dens' 2.6 %, from 'pres' 3.0 % |
| small clock 0.002, drift 0.5 of 0.1195, 200 cells, against the linear solution, 9 contacts, 3 levels | level 0: within 0.07 %. Levels -0.20, +0.40: within 0.9 % without a contact, 0.2 % at 57.2. PASS (asked: 1 to 3 %) |
| small clock 0.002, drift 0.7 of 0.1195, 200 cells, against the linear solution, 9 contacts, 3 levels | level 0: within 0.53 %. Levels -0.20, +0.40: within 0.8 % without a contact, 0.2 % at 57.2. PASS (asked: 1 to 3 %) |
| reflection of a small pulse at the source end of a uniform cell without loss, Z_s/Z_0 = 0, 0.2, 0.5, 1, 2, 5 against (Z_s - Z_0)/(Z_s + Z_0) = -1, -2/3, -1/3, 0, 1/3, 2/3 | largest distance 2.3e-04 by the sum over the pulse, 4.6e-04 by its peak (two grids, two forms, with and without smoothing). PASS |
| power balance in a driven steady state, density form, 100 cells, clocks 0.002, 0.140, 0.400, no drift | clock = friction + viscous loss + Z_s times mean square current + the model's other terms (below): left over at most 0.93 % at R = 0, 0.36 % with a contact. PASS |
| the same, pressure form, 100 cells (with one more term: while fluid flows out the contact holds the pressure, not the density alone) | left over at most 0.82 % at R = 0, 0.13 % with a contact |
| power balance in a driven steady state, density form, 200 cells, clocks 0.002, 0.140, 0.400, no drift | clock = friction + viscous loss + Z_s times mean square current + the model's other terms (below): left over at most 0.80 % at R = 0, 0.30 % with a contact. PASS |
| the same, pressure form, 200 cells (with one more term: while fluid flows out the contact holds the pressure, not the density alone) | left over at most 0.79 % at R = 0, 0.12 % with a contact |
| carrier phase at the start of the slots as in the second code instead of the first, 8 pairs of states (`third_origin.py`) | phasors at 38.864 and 42.864 change by at most 6.0e-04 without a contact, 2.8e-05 at 57.2. At 46.864 they change by up to 12 %, because the clock is already falling there: only the read ends 38.864 and 42.864 should be compared between programs |

Where the clock's power goes (density form, 200 cells, no drift; shares of the clock's power):

| clock, level, R | friction | viscous loss | contact, Z_s <q^2> | viscous force at the density step | stress at x = 0 while fluid flows out | kinetic energy carried in at x = 0 | left over |
|---|---|---|---|---|---|---|---|
| 0.002, +0.00, 0 | 0.800 | 0.220 | 0.000 | +0.000 | -0.019 | +0.000 | -0.0014 |
| 0.002, +0.00, 57.2 | 0.199 | 0.055 | 0.751 | +0.000 | -0.004 | +0.000 | -0.0007 |
| 0.140, +0.00, 0 | 0.581 | 0.212 | 0.000 | +0.000 | -0.061 | +0.260 | +0.0080 |
| 0.140, -0.20, 0 | 0.524 | 0.302 | 0.000 | -0.054 | -0.071 | +0.294 | +0.0041 |
| 0.140, +0.40, 0 | 0.595 | 0.376 | 0.000 | -0.093 | -0.047 | +0.164 | +0.0057 |
| 0.140, +0.00, 57.2 | 0.198 | 0.057 | 0.746 | +0.000 | -0.008 | +0.007 | -0.0007 |
| 0.140, -0.20, 57.2 | 0.207 | 0.106 | 0.705 | -0.022 | -0.009 | +0.014 | -0.0005 |
| 0.140, +0.40, 57.2 | 0.170 | 0.100 | 0.762 | -0.028 | -0.007 | +0.002 | -0.0001 |
| 0.400, -0.20, 57.2 | 0.186 | 0.116 | 0.634 | -0.022 | -0.033 | +0.116 | +0.0030 |
| 0.400, +0.40, 57.2 | 0.167 | 0.107 | 0.735 | -0.022 | -0.011 | +0.024 | -0.0001 |

**The short balance of the brief** (clock = friction + viscous loss + contact) is not the full balance of this model. It holds to 0.5 % at a small clock with a contact and level 0. Without a contact at the clock 0.140 it is off by 2.9 to 20.7 %.
The other terms are the model's own: the viscous force at a density step (Section 2.1), the stress that the outflowing fluid brings to x = 0, and the kinetic energy that the flow carries through x = 0.
The last is third order in the clock: 16.4 to 29.4 % of the clock's power at 0.140 without a contact, 0.2 to 1.4 % with 57.2 ohm um, 2.4 to 11.6 % at 0.400 with 57.2. With 57.2 ohm um the contact itself takes 70.5 to 76.4 % of the clock's power at 0.002 and 0.140, 63.4 to 73.5 % at 0.400; with 200 ohm um 88.8 to 91.7 %.

### 3.2 Held bit states

**Design N (no drift), density form, read end 42.864, 200 grid cells.** Per entry: size of bit 0 / size of bit 1, phase of bit 1 against bit 0 (degrees), wave for unequal bits.

| R (ohm um) | clock 0.060 | clock 0.100 | clock 0.140 | clock 0.200 | clock 0.260 | clock 0.320 | clock 0.400 |
|---|---|---|---|---|---|---|---|
| 0 | 0.2813 / 0.2620, +36.9, **0.1731** | 0.4162 / 0.4275, +35.1, **0.2546** | 0.5159 / 0.5619, +31.1, **0.2923** | 0.6273 / 0.7006, +25.8, **0.3046** | no solution | no solution | no solution |
| 10 | 0.2143 / 0.1927, +23.9, **0.0870** | 0.3391 / 0.3194, +24.6, **0.1415** | 0.4435 / 0.4393, +24.2, **0.1855** | 0.5663 / 0.5938, +21.8, **0.2214** | 0.6627 / 0.7118, +19.0, **0.2322** | no solution | no solution |
| 20 | 0.1735 / 0.1543, +16.7, **0.0511** | 0.2826 / 0.2566, +17.3, **0.0852** | 0.3818 / 0.3571, +17.9, **0.1173** | 0.5092 / 0.4998, +17.8, **0.1568** | 0.6123 / 0.6257, +16.4, **0.1771** | 0.6997 / 0.7308, +14.7, **0.1857** | no solution |
| 30 | 0.1476 / 0.1309, +12.2, **0.0338** | 0.2432 / 0.2180, +12.6, **0.0566** | 0.3342 / 0.3043, +13.2, **0.0791** | 0.4585 / 0.4310, +13.8, **0.1103** | 0.5659 / 0.5512, +13.8, **0.1346** | 0.6575 / 0.6605, +12.8, **0.1470** | no solution |
| 45 | 0.1235 / 0.1098, +8.0, **0.0213** | 0.2049 / 0.1829, +8.3, **0.0355** | 0.2846 / 0.2558, +8.6, **0.0498** | 0.3991 / 0.3644, +9.2, **0.0706** | 0.5052 / 0.4710, +9.8, **0.0898** | 0.6011 / 0.5744, +9.9, **0.1052** | 0.7136 / 0.7036, +9.4, **0.1162** |
| 57.2 | 0.1110 / 0.0991, +5.9, **0.0161** | 0.1846 / 0.1652, +6.1, **0.0268** | 0.2573 / 0.2312, +6.3, **0.0375** | 0.3639 / 0.3298, +6.8, **0.0532** | 0.4658 / 0.4276, +7.3, **0.0682** | 0.5615 / 0.5240, +7.7, **0.0818** | 0.6772 / 0.6489, +7.8, **0.0941** |
| 100 | 0.0889 / 0.0807, +2.3, **0.0088** | 0.1481 / 0.1345, +2.4, **0.0147** | 0.2072 / 0.1884, +2.4, **0.0206** | 0.2954 / 0.2691, +2.6, **0.0293** | 0.3829 / 0.3498, +2.8, **0.0377** | 0.4693 / 0.4304, +3.0, **0.0456** | 0.5819 / 0.5375, +3.4, **0.0554** |
| 150 | 0.0787 / 0.0725, +1.0, **0.0064** | 0.1312 / 0.1209, +1.0, **0.0106** | 0.1837 / 0.1692, +1.0, **0.0148** | 0.2624 / 0.2418, +1.1, **0.0211** | 0.3409 / 0.3144, +1.1, **0.0273** | 0.4193 / 0.3871, +1.2, **0.0333** | 0.5232 / 0.4840, +1.4, **0.0410** |
| 200 | 0.0740 / 0.0687, +0.5, **0.0053** | 0.1233 / 0.1145, +0.5, **0.0089** | 0.1727 / 0.1603, +0.5, **0.0125** | 0.2467 / 0.2291, +0.5, **0.0178** | 0.3207 / 0.2979, +0.6, **0.0230** | 0.3947 / 0.3667, +0.6, **0.0282** | 0.4933 / 0.4587, +0.7, **0.0351** |

**Design N (no drift), density form, read end 38.864, 200 grid cells.** Per entry: size of bit 0 / size of bit 1, phase of bit 1 against bit 0 (degrees), wave for unequal bits.

| R (ohm um) | clock 0.060 | clock 0.100 | clock 0.140 | clock 0.200 | clock 0.260 | clock 0.320 | clock 0.400 |
|---|---|---|---|---|---|---|---|
| 0 | 0.2813 / 0.2621, +36.9, **0.1731** | 0.4162 / 0.4276, +35.1, **0.2546** | 0.5159 / 0.5619, +31.1, **0.2923** | 0.6273 / 0.7006, +25.8, **0.3046** | no solution | no solution | no solution |
| 10 | 0.2143 / 0.1927, +23.9, **0.0870** | 0.3391 / 0.3194, +24.6, **0.1415** | 0.4435 / 0.4393, +24.2, **0.1855** | 0.5663 / 0.5938, +21.8, **0.2214** | 0.6627 / 0.7118, +19.0, **0.2322** | no solution | no solution |
| 20 | 0.1735 / 0.1543, +16.7, **0.0511** | 0.2826 / 0.2566, +17.3, **0.0852** | 0.3818 / 0.3571, +17.9, **0.1173** | 0.5092 / 0.4998, +17.8, **0.1568** | 0.6123 / 0.6257, +16.4, **0.1771** | 0.6997 / 0.7308, +14.7, **0.1857** | no solution |
| 30 | 0.1476 / 0.1309, +12.2, **0.0338** | 0.2432 / 0.2180, +12.6, **0.0566** | 0.3342 / 0.3043, +13.2, **0.0791** | 0.4585 / 0.4310, +13.8, **0.1103** | 0.5659 / 0.5512, +13.8, **0.1346** | 0.6575 / 0.6605, +12.8, **0.1470** | no solution |
| 45 | 0.1235 / 0.1098, +8.0, **0.0213** | 0.2049 / 0.1829, +8.3, **0.0355** | 0.2846 / 0.2558, +8.6, **0.0498** | 0.3991 / 0.3644, +9.2, **0.0706** | 0.5052 / 0.4710, +9.8, **0.0898** | 0.6011 / 0.5744, +9.9, **0.1052** | 0.7136 / 0.7036, +9.4, **0.1162** |
| 57.2 | 0.1110 / 0.0991, +5.9, **0.0161** | 0.1846 / 0.1652, +6.1, **0.0268** | 0.2573 / 0.2312, +6.3, **0.0375** | 0.3639 / 0.3298, +6.8, **0.0532** | 0.4658 / 0.4276, +7.3, **0.0682** | 0.5615 / 0.5240, +7.7, **0.0818** | 0.6772 / 0.6489, +7.8, **0.0941** |
| 100 | 0.0889 / 0.0807, +2.3, **0.0088** | 0.1481 / 0.1345, +2.4, **0.0147** | 0.2072 / 0.1884, +2.4, **0.0206** | 0.2954 / 0.2691, +2.6, **0.0293** | 0.3829 / 0.3498, +2.8, **0.0377** | 0.4693 / 0.4304, +3.0, **0.0456** | 0.5819 / 0.5375, +3.4, **0.0554** |
| 150 | 0.0787 / 0.0725, +1.0, **0.0064** | 0.1312 / 0.1209, +1.0, **0.0106** | 0.1837 / 0.1692, +1.0, **0.0148** | 0.2624 / 0.2418, +1.1, **0.0211** | 0.3409 / 0.3144, +1.1, **0.0273** | 0.4193 / 0.3871, +1.2, **0.0333** | 0.5232 / 0.4840, +1.4, **0.0410** |
| 200 | 0.0740 / 0.0687, +0.5, **0.0053** | 0.1233 / 0.1145, +0.5, **0.0089** | 0.1727 / 0.1603, +0.5, **0.0125** | 0.2467 / 0.2291, +0.5, **0.0178** | 0.3207 / 0.2979, +0.6, **0.0230** | 0.3947 / 0.3667, +0.6, **0.0282** | 0.4933 / 0.4587, +0.7, **0.0351** |

**Design N: wave for unequal bits over that at R = 0 and the same clock; in brackets over that at R = 0 and the published clock (0.140).** Density form, read end 42.864, 200 grid cells.

| R (ohm um) | clock 0.060 | clock 0.100 | clock 0.140 | clock 0.200 | clock 0.260 | clock 0.320 | clock 0.400 |
|---|---|---|---|---|---|---|---|
| 0 | 1.000 (0.592) | 1.000 (0.871) | 1.000 (1.000) | 1.000 (1.042) | no solution | no solution | no solution |
| 10 | 0.503 (0.298) | 0.556 (0.484) | 0.634 (0.634) | 0.727 (0.757) | - (0.794) | no solution | no solution |
| 20 | 0.295 (0.175) | 0.335 (0.292) | 0.401 (0.401) | 0.515 (0.536) | - (0.606) | - (0.635) | no solution |
| 30 | 0.195 (0.116) | 0.222 (0.194) | 0.271 (0.271) | 0.362 (0.377) | - (0.461) | - (0.503) | no solution |
| 45 | 0.123 (0.073) | 0.140 (0.122) | 0.170 (0.170) | 0.232 (0.241) | - (0.307) | - (0.360) | - (0.398) |
| 57.2 | 0.093 (0.055) | 0.105 (0.092) | 0.128 (0.128) | 0.175 (0.182) | - (0.233) | - (0.280) | - (0.322) |
| 100 | 0.051 (0.030) | 0.058 (0.050) | 0.070 (0.070) | 0.096 (0.100) | - (0.129) | - (0.156) | - (0.189) |
| 150 | 0.037 (0.022) | 0.042 (0.036) | 0.051 (0.051) | 0.069 (0.072) | - (0.093) | - (0.114) | - (0.140) |
| 200 | 0.031 (0.018) | 0.035 (0.030) | 0.043 (0.043) | 0.058 (0.061) | - (0.079) | - (0.097) | - (0.120) |

**Design N: largest fluid speed (bit 0 / bit 1).** Density form, 200 grid cells. Fermi velocity 0.429; Part VI's rule allows 0.386.

| R (ohm um) | clock 0.060 | clock 0.100 | clock 0.140 | clock 0.200 | clock 0.260 | clock 0.320 | clock 0.400 |
|---|---|---|---|---|---|---|---|
| 0 | 0.203 / 0.135 | 0.302 / 0.232 | 0.387 / 0.305 | 0.517 / 0.397 | 0.658 / 0.459 (density reaches zero) | 0.679 / 0.503 (density reaches zero) | 1.355 / 0.601 (density reaches zero) |
| 10 | 0.149 / 0.095 | 0.237 / 0.161 | 0.312 / 0.227 | 0.419 / 0.308 | 0.528 / 0.392 | 0.694 / 0.448 (density reaches zero) | 1.137 / 0.499 (density reaches zero) |
| 20 | 0.116 / 0.073 | 0.190 / 0.122 | 0.257 / 0.173 | 0.351 / 0.246 | 0.442 / 0.309 | 0.537 / 0.389 | 0.658 / 0.452 (density reaches zero) |
| 30 | 0.094 / 0.058 | 0.156 / 0.098 | 0.216 / 0.139 | 0.299 / 0.201 | 0.380 / 0.258 | 0.462 / 0.313 | 0.614 / 0.404 (density reaches zero) |
| 45 | 0.073 / 0.045 | 0.122 / 0.076 | 0.171 / 0.107 | 0.242 / 0.156 | 0.310 / 0.204 | 0.379 / 0.249 | 0.474 / 0.313 |
| 57.2 | 0.062 / 0.038 | 0.104 / 0.064 | 0.145 / 0.090 | 0.207 / 0.131 | 0.268 / 0.172 | 0.329 / 0.213 | 0.411 / 0.263 |
| 100 | 0.040 / 0.024 | 0.067 / 0.041 | 0.094 / 0.058 | 0.136 / 0.084 | 0.177 / 0.111 | 0.219 / 0.139 | 0.276 / 0.175 |
| 150 | 0.028 / 0.017 | 0.048 / 0.029 | 0.067 / 0.041 | 0.096 / 0.059 | 0.126 / 0.078 | 0.155 / 0.097 | 0.196 / 0.123 |
| 200 | 0.022 / 0.014 | 0.037 / 0.023 | 0.052 / 0.032 | 0.074 / 0.047 | 0.097 / 0.061 | 0.120 / 0.076 | 0.151 / 0.095 |

**Design D (drift J = 0.05975), density form, read end 42.864, 200 grid cells.** Per entry: size of bit 0 / size of bit 1, phase of bit 1 against bit 0 (degrees), wave for unequal bits.

| R (ohm um) | clock 0.060 | clock 0.100 | clock 0.140 | clock 0.200 | clock 0.260 | clock 0.320 |
|---|---|---|---|---|---|---|
| 0 | 0.4222 / 0.3536, +60.7, **0.3965** | 0.5442 / 0.5361, +49.1, **0.4486** | no solution | no solution | no solution | no solution |
| 10 | 0.3213 / 0.2359, +35.0, **0.1865** | 0.4575 / 0.3860, +35.7, **0.2671** | 0.5557 / 0.5167, +32.2, **0.3001** | no solution | no solution | no solution |
| 20 | 0.2399 / 0.1770, +20.5, **0.0966** | 0.3734 / 0.2935, +22.7, **0.1528** | 0.4794 / 0.4057, +23.8, **0.1965** | 0.6017 / 0.5574, +21.6, **0.2216** | no solution | no solution |
| 30 | 0.1884 / 0.1436, +12.7, **0.0578** | 0.3053 / 0.2390, +14.2, **0.0943** | 0.4094 / 0.3331, +15.8, **0.1270** | 0.5383 / 0.4692, +16.9, **0.1630** | 0.6423 / 0.5945, +15.4, **0.1723** | no solution |
| 45 | 0.1442 / 0.1150, +6.5, **0.0326** | 0.2384 / 0.1920, +7.3, **0.0538** | 0.3291 / 0.2685, +8.2, **0.0741** | 0.4545 / 0.3823, +9.8, **0.1015** | 0.5636 / 0.4935, +10.8, **0.1214** | 0.6584 / 0.6003, +10.3, **0.1272** |
| 57.2 | 0.1233 / 0.1013, +3.8, **0.0231** | 0.2048 / 0.1693, +4.2, **0.0381** | 0.2851 / 0.2370, +4.8, **0.0528** | 0.4010 / 0.3382, +5.9, **0.0734** | 0.5088 / 0.4386, +7.1, **0.0915** | 0.6058 / 0.5374, +7.7, **0.1027** |
| 100 | 0.0900 / 0.0793, +0.1, **0.0107** | 0.1500 / 0.1322, +0.2, **0.0178** | 0.2100 / 0.1852, +0.3, **0.0248** | 0.2998 / 0.2648, +0.6, **0.0352** | 0.3891 / 0.3444, +0.9, **0.0451** | 0.4774 / 0.4241, +1.4, **0.0544** |
| 150 | 0.0770 / 0.0703, -0.6, **0.0068** | 0.1283 / 0.1171, -0.6, **0.0113** | 0.1797 / 0.1640, -0.6, **0.0158** | 0.2569 / 0.2345, -0.5, **0.0225** | 0.3341 / 0.3051, -0.4, **0.0291** | 0.4113 / 0.3757, -0.3, **0.0357** |
| 200 | 0.0716 / 0.0664, -0.6, **0.0053** | 0.1194 / 0.1107, -0.6, **0.0088** | 0.1672 / 0.1550, -0.6, **0.0124** | 0.2390 / 0.2214, -0.6, **0.0177** | 0.3108 / 0.2880, -0.6, **0.0230** | 0.3828 / 0.3548, -0.5, **0.0283** |

**Design D (drift J = 0.05975), density form, read end 38.864, 200 grid cells.** Per entry: size of bit 0 / size of bit 1, phase of bit 1 against bit 0 (degrees), wave for unequal bits.

| R (ohm um) | clock 0.060 | clock 0.100 | clock 0.140 | clock 0.200 | clock 0.260 | clock 0.320 |
|---|---|---|---|---|---|---|
| 0 | 0.4226 / 0.3536, +60.9, **0.3977** | 0.5441 / 0.5361, +49.1, **0.4488** | no solution | no solution | no solution | no solution |
| 10 | 0.3215 / 0.2359, +35.1, **0.1867** | 0.4575 / 0.3860, +35.7, **0.2672** | 0.5557 / 0.5167, +32.2, **0.3001** | no solution | no solution | no solution |
| 20 | 0.2399 / 0.1770, +20.5, **0.0967** | 0.3734 / 0.2935, +22.7, **0.1528** | 0.4794 / 0.4057, +23.8, **0.1965** | 0.6017 / 0.5574, +21.6, **0.2216** | no solution | no solution |
| 30 | 0.1884 / 0.1436, +12.7, **0.0578** | 0.3053 / 0.2390, +14.2, **0.0943** | 0.4094 / 0.3331, +15.8, **0.1270** | 0.5383 / 0.4692, +16.9, **0.1630** | 0.6423 / 0.5945, +15.4, **0.1723** | no solution |
| 45 | 0.1442 / 0.1150, +6.5, **0.0326** | 0.2384 / 0.1920, +7.3, **0.0538** | 0.3291 / 0.2685, +8.2, **0.0741** | 0.4545 / 0.3823, +9.8, **0.1015** | 0.5636 / 0.4935, +10.8, **0.1214** | 0.6584 / 0.6003, +10.3, **0.1272** |
| 57.2 | 0.1233 / 0.1013, +3.8, **0.0231** | 0.2048 / 0.1693, +4.2, **0.0381** | 0.2851 / 0.2370, +4.8, **0.0528** | 0.4010 / 0.3382, +5.9, **0.0734** | 0.5088 / 0.4386, +7.1, **0.0915** | 0.6058 / 0.5374, +7.7, **0.1027** |
| 100 | 0.0900 / 0.0793, +0.1, **0.0107** | 0.1500 / 0.1322, +0.2, **0.0178** | 0.2100 / 0.1852, +0.3, **0.0248** | 0.2998 / 0.2648, +0.6, **0.0352** | 0.3891 / 0.3444, +0.9, **0.0451** | 0.4774 / 0.4241, +1.4, **0.0544** |
| 150 | 0.0770 / 0.0703, -0.6, **0.0068** | 0.1283 / 0.1171, -0.6, **0.0113** | 0.1797 / 0.1640, -0.6, **0.0158** | 0.2569 / 0.2345, -0.5, **0.0225** | 0.3341 / 0.3051, -0.4, **0.0291** | 0.4113 / 0.3757, -0.3, **0.0357** |
| 200 | 0.0716 / 0.0664, -0.6, **0.0053** | 0.1194 / 0.1107, -0.6, **0.0088** | 0.1672 / 0.1550, -0.6, **0.0124** | 0.2390 / 0.2214, -0.6, **0.0177** | 0.3108 / 0.2880, -0.6, **0.0230** | 0.3828 / 0.3548, -0.5, **0.0283** |

**Design D: wave for unequal bits over that at R = 0 and the same clock; in brackets over that at R = 0 and the published clock (0.060).** Density form, read end 42.864, 200 grid cells.

| R (ohm um) | clock 0.060 | clock 0.100 | clock 0.140 | clock 0.200 | clock 0.260 | clock 0.320 |
|---|---|---|---|---|---|---|
| 0 | 1.000 (1.000) | 1.000 (1.131) | no solution | no solution | no solution | no solution |
| 10 | 0.470 (0.470) | 0.595 (0.674) | - (0.757) | no solution | no solution | no solution |
| 20 | 0.244 (0.244) | 0.341 (0.385) | - (0.496) | - (0.559) | no solution | no solution |
| 30 | 0.146 (0.146) | 0.210 (0.238) | - (0.320) | - (0.411) | - (0.435) | no solution |
| 45 | 0.082 (0.082) | 0.120 (0.136) | - (0.187) | - (0.256) | - (0.306) | - (0.321) |
| 57.2 | 0.058 (0.058) | 0.085 (0.096) | - (0.133) | - (0.185) | - (0.231) | - (0.259) |
| 100 | 0.027 (0.027) | 0.040 (0.045) | - (0.063) | - (0.089) | - (0.114) | - (0.137) |
| 150 | 0.017 (0.017) | 0.025 (0.028) | - (0.040) | - (0.057) | - (0.073) | - (0.090) |
| 200 | 0.013 (0.013) | 0.020 (0.022) | - (0.031) | - (0.045) | - (0.058) | - (0.071) |

**Design D: largest fluid speed (bit 0 / bit 1).** Density form, 200 grid cells. Fermi velocity 0.429; Part VI's rule allows 0.386.

| R (ohm um) | clock 0.060 | clock 0.100 | clock 0.140 | clock 0.200 | clock 0.260 | clock 0.320 |
|---|---|---|---|---|---|---|
| 0 | 0.358 / 0.253 | 0.513 / 0.356 | 0.559 / 0.449 (density reaches zero) | 0.596 / 0.619 (density reaches zero) | 0.674 / 1.293 (density reaches zero) | 1.119 / 1.373 (density reaches zero) |
| 10 | 0.273 / 0.179 | 0.362 / 0.263 | 0.467 / 0.331 | 0.674 / 0.449 (density reaches zero) | 0.609 / 0.616 (density reaches zero) | 1.633 / 1.580 (density reaches zero) |
| 20 | 0.222 / 0.146 | 0.301 / 0.206 | 0.369 / 0.267 | 0.479 / 0.342 | 0.553 / 0.450 (density reaches zero) | 0.535 / 0.619 (density reaches zero) |
| 30 | 0.190 / 0.127 | 0.257 / 0.174 | 0.319 / 0.221 | 0.400 / 0.290 | 0.487 / 0.356 | 0.501 / 0.452 (density reaches zero) |
| 45 | 0.160 / 0.110 | 0.214 / 0.145 | 0.264 / 0.180 | 0.337 / 0.235 | 0.403 / 0.287 | 0.455 / 0.339 |
| 57.2 | 0.145 / 0.101 | 0.191 / 0.130 | 0.234 / 0.159 | 0.297 / 0.204 | 0.360 / 0.250 | 0.415 / 0.293 |
| 100 | 0.118 / 0.086 | 0.147 / 0.103 | 0.176 / 0.122 | 0.219 / 0.150 | 0.262 / 0.179 | 0.307 / 0.208 |
| 150 | 0.105 / 0.078 | 0.125 / 0.090 | 0.145 / 0.102 | 0.176 / 0.121 | 0.206 / 0.141 | 0.237 / 0.161 |
| 200 | 0.098 / 0.074 | 0.113 / 0.084 | 0.128 / 0.093 | 0.151 / 0.108 | 0.175 / 0.123 | 0.198 / 0.138 |

**Variants at 57.2 ohm um, read end 42.864, 200 grid cells: wave for unequal bits, largest speed.**

| design, clock | density form | pressure form | R as h_s(0)^(-1/2) | R as h(0,t)^(-1/2) |
|---|---|---|---|---|
| N, 0.060 | 0.0161, 0.062 | 0.0164, 0.061 | 0.0222, 0.057 | 0.0222, 0.057 |
| N, 0.100 | 0.0268, 0.104 | 0.0273, 0.102 | 0.0371, 0.095 | 0.0370, 0.095 |
| N, 0.140 | 0.0375, 0.145 | 0.0380, 0.143 | 0.0521, 0.134 | 0.0518, 0.134 |
| N, 0.200 | 0.0532, 0.207 | 0.0538, 0.202 | 0.0745, 0.192 | 0.0737, 0.190 |
| N, 0.260 | 0.0682, 0.268 | 0.0685, 0.259 | 0.0966, 0.249 | 0.0948, 0.246 |
| N, 0.320 | 0.0818, 0.329 | 0.0817, 0.314 | 0.1174, 0.305 | 0.1142, 0.301 |
| N, 0.400 | 0.0941, 0.411 | 0.0945, 0.384 | 0.1407, 0.383 | 0.1354, 0.372 |
| D, 0.060 | 0.0231, 0.145 | 0.0231, 0.145 | 0.0211, 0.139 | 0.0211, 0.139 |
| D, 0.100 | 0.0381, 0.191 | 0.0383, 0.190 | 0.0358, 0.181 | 0.0356, 0.181 |
| D, 0.140 | 0.0528, 0.234 | 0.0531, 0.233 | 0.0509, 0.221 | 0.0504, 0.221 |
| D, 0.200 | 0.0734, 0.297 | 0.0736, 0.296 | 0.0746, 0.280 | 0.0731, 0.280 |
| D, 0.260 | 0.0915, 0.360 | 0.0908, 0.356 | 0.0991, 0.339 | 0.0959, 0.338 |
| D, 0.320 | 0.1027, 0.415 | 0.1011, 0.409 | 0.1220, 0.394 | 0.1169, 0.392 |

**Pressure form against density form at the published clocks, read end 42.864, 200 grid cells: wave for unequal bits.**

| R (ohm um) | N 0.140 density | N 0.140 pressure | D 0.060 density | D 0.060 pressure |
|---|---|---|---|---|
| 0 | 0.2923 | 0.2862 | 0.3965 | 0.3878 |
| 10 | 0.1855 | - | 0.1865 | - |
| 20 | 0.1173 | - | 0.0966 | - |
| 30 | 0.0791 | - | 0.0578 | - |
| 45 | 0.0498 | - | 0.0326 | - |
| 57.2 | 0.0375 | 0.0380 | 0.0231 | 0.0231 |
| 100 | 0.0206 | - | 0.0107 | - |
| 150 | 0.0148 | - | 0.0068 | - |
| 200 | 0.0125 | - | 0.0053 | - |

**Grid.** Wave for unequal bits (read end 42.864) and largest speed on 100, 200 and 400 cells.

| design, clock, form | R | 100 | 200 | 400 | straight-line limit (step to zero, order 2 from the two finest) | speed 100, 200, 400 |
|---|---|---|---|---|---|---|
| N, 0.120, density | 0 | - | - | 0.27746 | - | -, -, 0.3442 |
| N, 0.120, density | 57.2 | - | - | 0.03213 | - | -, -, 0.1244 |
| N, 0.120, pressure | 0 | - | - | 0.27081 | - | -, -, 0.3240 |
| N, 0.120, pressure | 57.2 | - | - | 0.03261 | - | -, -, 0.1226 |
| N, 0.140, density | 0 | 0.29530 | 0.29233 | 0.29148 | 0.29120 | 0.3874, 0.3867, 0.3862 |
| N, 0.140, density | 57.2 | 0.03762 | 0.03749 | 0.03745 | 0.03744 | 0.1456, 0.1453, 0.1452 |
| N, 0.140, pressure | 0 | 0.28924 | 0.28616 | 0.28529 | 0.28499 | 0.3610, 0.3604, 0.3599 |
| N, 0.140, pressure | 57.2 | 0.03820 | 0.03802 | 0.03797 | 0.03795 | 0.1432, 0.1429, 0.1428 |
| D, 0.060, density | 0 | 0.40147 | 0.39648 | 0.39485 | 0.39431 | 0.3594, 0.3582, 0.3559 |
| D, 0.060, density | 57.2 | 0.02305 | 0.02310 | 0.02314 | 0.02315 | 0.1457, 0.1453, 0.1452 |
| D, 0.060, pressure | 0 | 0.39298 | 0.38783 | 0.38598 | 0.38536 | 0.3577, 0.3509, 0.3509 |
| D, 0.060, pressure | 57.2 | 0.02305 | 0.02310 | 0.02314 | 0.02315 | 0.1457, 0.1453, 0.1452 |
Largest change of the wave for unequal bits from 100 to 200 cells, design N, density: 1.75 % (R 0, clock 0.060); mean 0.68 %.

Largest change of the wave for unequal bits from 100 to 200 cells, design N, pressure: 1.79 % (R 0, clock 0.060); mean 0.93 %.

Largest change of the wave for unequal bits from 100 to 200 cells, design N, R_rest: 1.29 % (R 57.2, clock 0.060); mean 1.09 %.

Largest change of the wave for unequal bits from 100 to 200 cells, design N, R_now: 1.29 % (R 57.2, clock 0.060); mean 1.10 %.

Largest change of the wave for unequal bits from 100 to 200 cells, design D, density: 1.90 % (R 30, clock 0.260); mean 0.60 %.

Largest change of the wave for unequal bits from 100 to 200 cells, design D, pressure: 1.61 % (R 0, clock 0.100); mean 0.58 %.

Largest change of the wave for unequal bits from 100 to 200 cells, design D, R_rest: 1.13 % (R 57.2, clock 0.320); mean 0.54 %.

Largest change of the wave for unequal bits from 100 to 200 cells, design D, R_now: 1.10 % (R 57.2, clock 0.320); mean 0.55 %.

**The published clock 0.120 of the version without drift** (read ends 38.864 / 42.864; file `held_0120.json`).

| form, R | cells | bit 0 | bit 1 | angle (degrees) | unequal bits | over R = 0 | largest speed |
|---|---|---|---|---|---|---|---|
| density, 0 | 100 | 0.4710 / 0.4710 | 0.5037 / 0.5037 | +33.36 / +33.36 | 0.2815 / 0.2815 | 1.000 | 0.346 |
| density, 0 | 200 | 0.4695 / 0.4695 | 0.4995 / 0.4996 | +33.20 / +33.20 | 0.2783 / 0.2783 | 1.000 | 0.345 |
| density, 0 | 400 | 0.4691 / 0.4691 | 0.4981 / 0.4982 | +33.17 / +33.17 | 0.2775 / 0.2775 | 1.000 | 0.344 |
| density, 57.2 | 100 | 0.2215 / 0.2215 | 0.1989 / 0.1989 | +6.28 / +6.28 | 0.0323 / 0.0323 | 0.115 | 0.125 |
| density, 57.2 | 200 | 0.2211 / 0.2211 | 0.1982 / 0.1982 | +6.18 / +6.18 | 0.0322 / 0.0322 | 0.116 | 0.124 |
| density, 57.2 | 400 | 0.2210 / 0.2210 | 0.1980 / 0.1980 | +6.16 / +6.16 | 0.0321 / 0.0321 | 0.116 | 0.124 |
| pressure, 0 | 100 | 0.4624 / 0.4624 | 0.4949 / 0.4949 | +33.14 / +33.14 | 0.2748 / 0.2748 | 1.000 | 0.325 |
| pressure, 0 | 200 | 0.4611 / 0.4611 | 0.4907 / 0.4907 | +32.99 / +32.99 | 0.2717 / 0.2717 | 1.000 | 0.324 |
| pressure, 0 | 400 | 0.4606 / 0.4606 | 0.4893 / 0.4893 | +32.95 / +32.95 | 0.2708 / 0.2708 | 1.000 | 0.324 |
| pressure, 57.2 | 100 | 0.2211 / 0.2211 | 0.1982 / 0.1982 | +6.45 / +6.45 | 0.0328 / 0.0328 | 0.119 | 0.123 |
| pressure, 57.2 | 200 | 0.2206 / 0.2206 | 0.1975 / 0.1975 | +6.34 / +6.34 | 0.0327 / 0.0327 | 0.120 | 0.123 |
| pressure, 57.2 | 400 | 0.2205 / 0.2205 | 0.1973 / 0.1973 | +6.31 / +6.31 | 0.0326 / 0.0326 | 0.120 | 0.123 |
| R_rest, 57.2 | 100 | 0.2113 / 0.2113 | 0.2137 / 0.2137 | +12.18 / +12.18 | 0.0451 / 0.0451 | 0.160 | 0.115 |
| R_rest, 57.2 | 200 | 0.2110 / 0.2110 | 0.2127 / 0.2127 | +12.07 / +12.07 | 0.0446 / 0.0446 | 0.160 | 0.115 |
| R_rest, 57.2 | 400 | 0.2108 / 0.2108 | 0.2125 / 0.2125 | +12.05 / +12.05 | 0.0445 / 0.0445 | 0.160 | 0.115 |
| R_now, 57.2 | 100 | 0.2112 / 0.2112 | 0.2136 / 0.2136 | +12.13 / +12.13 | 0.0450 / 0.0450 | 0.160 | 0.115 |
| R_now, 57.2 | 200 | 0.2108 / 0.2108 | 0.2127 / 0.2127 | +12.03 / +12.03 | 0.0444 / 0.0444 | 0.160 | 0.114 |
| R_now, 57.2 | 400 | 0.2107 / 0.2107 | 0.2124 / 0.2124 | +12.01 / +12.01 | 0.0443 / 0.0443 | 0.160 | 0.114 |

**What the tables say** (200 cells, read end 42.864, density form unless said otherwise).

1. At the published clocks a contact of 57.2 ohm um leaves **12.8 % of the wave for unequal bits without drift** (clock 0.140, 0.0375 of 0.2923) **and 5.8 % with drift** (clock 0.060, 0.0231 of 0.3965). For 10, 20, 30, 45, 100, 150, 200 ohm um: 63.4, 40.1, 27.1, 17.0, 7.0, 5.1, 4.3 % without drift, 47.0, 24.4, 14.6, 8.2, 2.7, 1.7, 1.3 % with.
2. The single waves fall much less: at 57.2 and 0.140 they are 0.257 and 0.231 instead of 0.516 and 0.562. What is lost is the difference: the angle between the bits falls from 31 to 6.3 degrees, and their sizes come closer. The contact takes away the resonance, and with it the phase that the bit level turns.
3. The drift helps little with a contact. At the same clock 0.060 it raises the wave for unequal bits by a factor of 2.29 without a contact, 1.44 at 57.2 and 0.99 at 200 ohm um. In exchange the fluid speed rises (0.060, bit 0, 57.2: 0.145 against 0.062).
4. A stronger clock brings part of it back. At 57.2 without drift: 0.0818 at 0.320 (28 % of the published wave without a contact, largest speed 0.329) and 0.0941 at 0.400 (32 %, speed 0.411, above the 0.386 of Part VI's rule). With drift: 0.0915 at 0.260 (23 %, speed 0.360) and 0.1027 at 0.320 (26 %, speed 0.415, above the rule).
5. States without a solution: the density reaches zero, in all cases in the first slot, for at least one bit level. Without drift (contact: clocks) 0: 0.260, 0.320, 0.400; 10: 0.320, 0.400; 20: 0.400; 30: 0.400. With drift 0: 0.140, 0.200, 0.260, 0.320; 10: 0.200, 0.260, 0.320; 20: 0.260, 0.320; 30: 0.320. In these cases the tables say "no solution". A code that keeps the density above a floor may still give numbers there; they would not be a solution of these equations.
6. Pressure form against density form: at 57.2 the wave for unequal bits changes by -1.6 to +2.0 %; without a contact by -2.1 % (N, 0.140) and -2.2 % (D, 0.060).
7. A contact whose resistance follows the density under it (57.2 at 10^12 cm^-2, so 64.0 under bit 0 and 48.3 under bit 1) changes the wave for unequal bits by +38 to +49 % without drift and by -9 to +19 % with drift. The bit then also switches the contact, and without drift this adds to the wave. Whether the resistance follows the rest density or the density of the moment matters by at most 4 %.

**An estimate from these numbers, not a run** (`signal_noise.py`). The noise at one drain by rule B (0.00384 at R = 0) is set against half the wave for unequal bits of the held states: d = (unequal/2)/(sqrt(2) times the rms per quadrature of one drain). The last column is the chance of a wrong SUM per slot for noise of this size alone. It leaves out the switching edge, the memory of the slot before and CARRY. It says where the two codes' runs become interesting, nothing more. The thermal noise is not changed by the clock (Section 4.6), but the codes' source noise reaches the drain weaker with the clock on: 0.66 of the thermal noise at R = 0 and 0.140, 0.82 at 57.2 and 0.320. So the codes should find more room than this table, by up to the inverse of these numbers.

| R (ohm um) | design | published clock: unequal bits, d | strongest held clock with a speed of at most 0.386 | unequal bits there | largest speed | d | chance of a wrong SUM per slot |
|---|---|---|---|---|---|---|---|
| 0 | N | 0.2923, 10.6 | 0.100 | 0.2546 | 0.302 | 9.2 | below 1e-12 |
| 0 | D | 0.3965, 8.8 | 0.060 | 0.3965 | 0.358 | 8.8 | below 1e-12 |
| 10 | N | 0.1855, 7.0 | 0.140 | 0.1855 | 0.312 | 7.0 | 1e-11 |
| 10 | D | 0.1865, 5.0 | 0.100 | 0.2671 | 0.362 | 7.2 | 2e-12 |
| 20 | N | 0.1173, 4.6 | 0.200 | 0.1568 | 0.351 | 6.1 | 4e-09 |
| 20 | D | 0.0966, 2.9 | 0.140 | 0.1965 | 0.369 | 5.9 | 2e-08 |
| 30 | N | 0.0791, 3.2 | 0.260 | 0.1346 | 0.380 | 5.4 | 2e-07 |
| 30 | D | 0.0578, 1.9 | 0.140 | 0.1270 | 0.319 | 4.1 | 1e-04 |
| 45 | N | 0.0498, 2.1 | 0.320 | 0.1052 | 0.379 | 4.4 | 3e-05 |
| 45 | D | 0.0326, 1.1 | 0.200 | 0.1015 | 0.337 | 3.5 | 1e-03 |
| 57.2 | N | 0.0375, 1.6 | 0.320 | 0.0818 | 0.329 | 3.5 | 1e-03 |
| 57.2 | D | 0.0231, 0.9 | 0.260 | 0.0915 | 0.360 | 3.4 | 2e-03 |
| 100 | N | 0.0206, 1.0 | 0.400 (end of the list) | 0.0554 | 0.276 | 2.6 | 2e-02 |
| 100 | D | 0.0107, 0.4 | 0.320 (end of the list) | 0.0544 | 0.307 | 2.3 | 4e-02 |
| 150 | N | 0.0148, 0.8 | 0.400 (end of the list) | 0.0410 | 0.196 | 2.1 | 6e-02 |
| 150 | D | 0.0068, 0.3 | 0.320 (end of the list) | 0.0357 | 0.237 | 1.7 | 2e-01 |
| 200 | N | 0.0125, 0.7 | 0.400 (end of the list) | 0.0351 | 0.151 | 1.9 | 1e-01 |
| 200 | D | 0.0053, 0.3 | 0.320 (end of the list) | 0.0283 | 0.198 | 1.4 | 2e-01 |

At R = 0 the published clock 0.140 of N has a largest speed of 0.3867 in this program, just above the 0.386 of the rule, so the table falls back to 0.100 there.

By this estimate the drift brings no advantage worth the name at any contact (d without / with drift: 0: 9.2 / 8.8; 10: 7.0 / 7.2; 20: 6.1 / 5.9; 30: 5.4 / 4.1; 45: 4.4 / 3.5; 57.2: 3.5 / 3.4; 100: 2.6 / 2.3; 150: 2.1 / 1.7; 200: 1.9 / 1.4), because it raises the noise as well as the wave. At 57.2 ohm um both designs sit near d = 3.4 to 3.5, where about 10 to 19 slots in ten thousand would come out wrong. From 100 ohm um on noise alone would give wrong outputs in any test of a few hundred slots.

## 4. R3: thermal noise and rule B

File `noise_ref.json`. Cell without drift, 353 K, 1 um wide, rms per quadrature of the drain phasor read over one carrier period. "Bits" is
the mean square over the levels -0.20 and +0.40.

| contact (ohm um) | sigma_T, level 0 | -0.20 | +0.40 | bits | sigma_T(R)/sigma_T(0) | k_lin, bits | k(0)/k(R) | **A_n(R)/A_n(0), rule B** ('dens', 'pres') |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.00823 | 0.00803 | 0.00812 | 0.00807 | 1.0000 | 2.5375 | 1.0000 | **1.0000** (1.0000, 1.0000) |
| 10 | 0.00792 | 0.00775 | 0.00779 | 0.00777 | 0.9621 | 1.9068 | 1.3308 | **1.2803** (1.2837, 1.2766) |
| 20 | 0.00764 | 0.00750 | 0.00750 | 0.00750 | 0.9291 | 1.5269 | 1.6619 | **1.5441** (1.5510, 1.5368) |
| 30 | 0.00740 | 0.00728 | 0.00725 | 0.00727 | 0.9002 | 1.2708 | 1.9967 | **1.7975** (1.8080, 1.7865) |
| 45 | 0.00709 | 0.00699 | 0.00694 | 0.00697 | 0.8629 | 1.0124 | 2.5064 | **2.1629** (2.1787, 2.1463) |
| 57.2 | 0.00687 | 0.00679 | 0.00672 | 0.00676 | 0.8368 | 0.8672 | 2.9262 | **2.4488** (2.4689, 2.4278) |
| 100 | 0.00627 | 0.00623 | 0.00614 | 0.00618 | 0.7662 | 0.5739 | 4.4215 | **3.3878** (3.4224, 3.3521) |
| 150 | 0.00580 | 0.00578 | 0.00568 | 0.00573 | 0.7096 | 0.4100 | 6.1897 | **4.3920** (4.4419, 4.3408) |
| 200 | 0.00545 | 0.00545 | 0.00535 | 0.00540 | 0.6690 | 0.3185 | 7.9672 | **5.3302** (5.3941, 5.2648) |

**The codes should use sigma_T(R)/sigma_T(0) from this table and their own k.** The last column is this reference's own answer, with the
linear k; in brackets the two other readings of the stress condition. The noise of a cell of another width goes with 1/sqrt(width); the
ratios do not depend on the width.

Width at which Part VI's size 0.00384 equals the thermal noise of the cell without a contact: **0.69 um** (both bits; 0.67 to 0.71 for the two
other readings), 0.61 um for the unshifted cell.

### 4.1 The read as a filter

Z = (2i/T0) times the integral of y exp(-i w0 t) over the period that ends at the read end. For a stationary y with the one-sided spectral
density S(f) the mean of |Z|^2/2 is the integral of S(f) w(f/f0) df with w(x) = sinc^2(x - 1) + sinc^2(x + 1). w is 1 at the carrier and 0
at DC and at the other harmonics. Checked on 13 pure tones from 0 to 3.4 f0 with the read formulas of both codes (first: mean taken off, then
projection; second: least squares with DC and two harmonics): largest distance 3e-5. PASS.

### 4.2 First method: fluctuation-dissipation theorem

A current I pushed into the drain end does the power V I with V = m K (h - h_ref) - (m/h) P at x = L. So S_V = 4 theta Re Z_D, Z_D = V/I,
theta = k T/(n0 LU W m* SU^2) = 8.3207e-6 for 1 um. Integral to 40 f0 plus the tail. To 80 f0 with finer pieces: ratio 0.9989 to 1.0006.

### 4.3 Second method: equipartition

Own grid (60, 120, 240 cells), own code, nothing imported from the first. Every degree of freedom of the cell holds k T/2, so the covariance
is known from the energy alone. The correlation function in time and the read are then closed sums over the eigenvalues of the motion. No
impedance, no frequency integral. The covariance satisfies the balance of motion and random forces to 3e-16.

**The two methods agree to 0.11 % or better at every level and contact.** PASS. What limits them: the grid of the second (0.1 %).

### 4.4 Which quantity, and why

The density at the wall itself has no limit: the random stress right at the wall is white in space, so the density of the last grid cell
grows with the resolution (level 0, no contact: 0.0116, 0.0142, 0.0183 on 60, 120, 240 cells). It is not a wave. Averages over the last 10,
20 and 50 nm do converge (0.0102, 0.0092, 0.0085). Taken here: the density that belongs to the wave, y = V/(K + nu s), with V the pressure at
the wall, which is smooth. A source noise gives exactly this y, so sigma_T and k are read in the same way. The pressure itself, V/K, is 3.1 to
3.3 % larger; its ratios over the contact are the same to 0.3 %. The first method holds with the contact read as 'pres' (the one in equilibrium);
the theorem's formula with 'dens' gives at most 0.7 % more or less, but a wall of that kind is not passive, so the theorem does not really cover it
(Section 4.6 shows what happens there).

The model's viscous force at a density step is not a pure loss (Section 2.1), so the theorem does not hold for the model as it stands there.
sigma_T is computed with the form that is (level 0 is not touched by this). With the model's own form and random forces at the places of loss
the noise without a contact is 1.2 to 1.4 % smaller at the two bit levels, and rule B's factor would be 1.289, 1.559, 1.818, 2.191, 2.482, 3.435, 4.452, 5.399
for 10 to 200 ohm um: 0.7 to 1.4 % more than in the table.

### 4.5 k_lin

Part VI's source noise n(t) is a sum of tones within 25 % of the carrier with a total rms of A/sqrt(2), so its density is A^2/f0 in the band.
k_lin^2 is the integral over the band of |y per unit n|^2 w. Drift 0.05975 gives 4.136, 2.656, 1.989, 1.590, 1.219, 1.022, 0.648, 0.452, 0.347 for the
nine contacts (both bits).

Checked with random tones (`k_scatter.py`, linear model): the mean over 400 measurements of 8 rows of 17 slots per level gives 2.538, 0.867 and 0.319 at
0, 57.2 and 200 ohm um, as k_lin (2.538, 0.867, 0.319). A single measurement of that kind scatters by 3 % if one read end per slot is used and by 1.6 % with
all five. So the k of the two codes, and with it their A_n(R), carries a chance error of that size. k_lin has none.

### 4.6 What rule B leaves out

**With drift** there is no equilibrium. The plan uses the A_n(R) found at rest and lets the drift act on it as on the signal. Test in the linear cell (`noise_drift.py`): friction, viscosity and contact each
make the noise they would make at rest at 353 K, and the cell with drift carries it to the drain. When the drift 0.05975 is switched on, the thermal noise grows by 1.528 at R = 0 and 1.127 at 57.2 ohm um; the
source noise of rule B grows by 1.630 and 1.178. So rule B asks for 6.7 % too much noise at R = 0, 4.6 % at 57.2 and 2.5 % at 200: a little on the safe side. Not in this estimate: heating of the electrons by the
current (the noise goes with the root of their temperature) and shot noise of the contact. Either makes the noise larger than rule B's.

| R (ohm um) | thermal noise, 1 um, bits | its growth by the drift: bits (-0.20, +0.40) | growth of the source noise: bits (-0.20, +0.40) | rule B over thermal noise |
|---|---|---|---|---|
| 0 | 0.01216 | 1.528 (1.786, 1.223) | 1.630 (1.914, 1.259) | 1.067 |
| 10 | 0.01006 | 1.306 (1.443, 1.153) | 1.393 (1.549, 1.187) | 1.067 |
| 20 | 0.00915 | 1.225 (1.321, 1.121) | 1.302 (1.414, 1.153) | 1.063 |
| 30 | 0.00857 | 1.183 (1.257, 1.103) | 1.251 (1.339, 1.131) | 1.058 |
| 45 | 0.00797 | 1.146 (1.202, 1.086) | 1.204 (1.271, 1.111) | 1.050 |
| 57.2 | 0.00761 | 1.127 (1.173, 1.077) | 1.178 (1.235, 1.100) | 1.046 |
| 100 | 0.00675 | 1.092 (1.121, 1.060) | 1.129 (1.166, 1.077) | 1.034 |
| 150 | 0.00613 | 1.073 (1.093, 1.051) | 1.103 (1.129, 1.065) | 1.028 |
| 200 | 0.00572 | 1.062 (1.078, 1.046) | 1.089 (1.109, 1.059) | 1.025 |

**With the clock on** the cell is driven hard, and its answer to a small noise is not the one at rest. Test (`clock_noise.py`; third program, 100 cells, pressure form, 16 copies per bit level that differ only in their noise,
5 slots with 6 reads each inside the burst): once with random forces at the places of loss (thermal noise, 353 K), once with Part VI's source noise. With the clock off both give the linear numbers (first table).
With the clock on the thermal noise at the drain changes by a factor of 0.97 to 1.01. The source noise at the drain falls, by a factor of 0.98 to 0.67. **So with the clock on rule B gives less than the thermal noise**: 0.66 of it without a contact
at the clock 0.140 (N), 0.99 at 57.2 and 0.140, 0.82 at 57.2 and 0.320, 0.97 at 100 and 0.320; with drift 0.75 without a contact at 0.060 and 0.94 at 57.2 and 0.200. The opposite error with drift (above) is a few percent.

What it means. Part VI's size is the thermal noise of a cell 0.69 um wide at rest. In the burst at the clock 0.140 it is that of a cell about 1.6 um wide. For the thermal noise of the narrower cell in the burst the sizes would have to be
divided by the last column. The step from no contact to 57.2 ohm um would then be 1.65 at the clock 0.140 on both sides, or 1.99 from 0.140 without to 0.320 with the contact, instead of rule B's 2.45.
A likely reason, not tested: the thermal noise has parts at all frequencies, and the driven cell mixes them into the band of the read; the source noise has parts within 25 % of the carrier only, and there the driven cell answers less.
The random forces were those of a cell 25 um wide, scaled back to 1 um. At 1 um 95 of 352 copies ran away: the velocity noise of a single grid cell is then about 0.06, and with the clock or the drift on top the source end passes the wave speed.
Whether a real cell would do so this model cannot say, because on the scale of one grid cell (3.6 nm) it is not valid. At 25 um only one state lost copies, 4 of 32: the final design's bit 0 without a contact, where the fluid at the source reaches 0.41 at a density of 0.59,
close to the wave speed there. That state was run with the noise of a cell 400 um wide (no copy lost).

| clock off: design, R | thermal noise, 1 um: this run | linear | source noise per unit size: this run | linear |
|---|---|---|---|---|
| N, 0 | 0.00821 +- 0.00028 | 0.00820 | 2.4896 +- 0.0561 | 2.5014 |
| N, 57.2 | 0.00704 +- 0.00006 | 0.00696 | 0.8704 +- 0.0195 | 0.8622 |
| N, 100 | 0.00640 +- 0.00013 | 0.00637 | 0.5745 +- 0.0203 | 0.5718 |
| D, 0 | 0.01231 +- 0.00071 | 0.01216 (wave; V/K about 3 % more) | 4.0941 +- 0.2836 | 4.1361 |
| D, 57.2 | 0.00806 +- 0.00022 | 0.00761 (wave; V/K about 3 % more) | 1.0082 +- 0.0430 | 1.0219 |

| clock on: design, R, clock | thermal noise, on over off (bit 0, bit 1) | source noise, on over off (bit 0, bit 1) | rule B over thermal noise, clock on (with drift: times the 1.067 or 1.046 of the table above) |
|---|---|---|---|
| N, 0, 0.140 | 1.009 +- 0.039 (0.95, 1.07) | 0.671 +- 0.029 (0.63, 0.71) | **0.66 +- 0.04** |
| N, 57.2, 0.140 | 0.994 +- 0.019 (1.02, 0.97) | 0.982 +- 0.031 (0.98, 0.99) | **0.99 +- 0.04** |
| N, 57.2, 0.320 | 1.002 +- 0.020 (1.04, 0.97) | 0.821 +- 0.022 (0.76, 0.89) | **0.82 +- 0.03** |
| N, 100, 0.320 | 0.989 +- 0.028 (0.98, 1.00) | 0.963 +- 0.043 (0.94, 0.99) | **0.97 +- 0.05** |
| D, 0, 0.060 | 0.973 +- 0.080 (0.97, 0.97) | 0.685 +- 0.050 (0.60, 0.84) | **0.75 +- 0.08** |
| D, 57.2, 0.200 | 0.992 +- 0.036 (0.99, 1.00) | 0.888 +- 0.053 (0.88, 0.90) | **0.94 +- 0.07** |

### 4.7 A limit of the density form, found on the way

To see the thermal noise of the driven cell, the third program needs random forces inside the fluid: on the flow (friction), on the stress (viscosity) and at the contact. With them the density form of the plan (stress zero while fluid
flows in, continued from inside while it flows out) has no equilibrium without drift. The random stress is white in space. Its value at the wall has no limit on finer grids, and while fluid flows out it does work on the cell.

| noise of V/K at the drain, clock off, 1 um, both bits | 50 cells | 100 cells | 200 cells |
|---|---|---|---|
| linear scheme, R = 0, stress zero at the wall (also the pressure form) | 0.0083 | 0.0082 | 0.0082 |
| linear scheme, R = 0, stress from inside (density form while fluid flows out) | 0.0364 | 0.0503 | 0.0706 |
| linear scheme, R = 57.2, stress zero at the wall (also the pressure form) | 0.0070 | 0.0070 | 0.0070 |
| linear scheme, R = 57.2, stress from inside (density form while fluid flows out) | 0.0162 | 0.0217 | 0.0299 |

In the first case each degree of freedom holds k T/2 (ratio 0.997 to 1.002). The full program with the clock off gives, over the equilibrium value (the two bits): density form 2.37 to 2.41 at R = 0 and 1.33 to 1.44 at 57.2 on 50 cells, 2.81 to 2.89 and 1.57 to 1.65 on 100 cells;
pressure form 0.96 to 1.05 and 1.03 to 1.03 on 50 cells, 1.01 to 1.04 and 1.01 to 1.05 on 100 cells, with a scatter of about 6 %. So the runs with random forces use the pressure form.
In this test 5 of the 128 copies at 57.2 ran away and are left out: the contact's random voltage was put into the wall density there, where its size grows with 1/sqrt(dt). In the runs of Section 4.6 it acts as a force on the half cell at x = 0.
**The two codes are not touched by this.** Their noise enters at the source end as tones near the carrier. For such waves the two readings of the wall change k_lin by at most 1.4 %, and the two forms change the wave for unequal bits by at most 2.5 % (Section 3.2). It would matter for anyone who puts noise into the fluid itself.

## 5. Which program gave which number

| number | program | output |
|---|---|---|
| answers, angles, gains, resonances, thresholds (Section 2) | `lin_cell.py` through `lin_ref.py`, `lin_threshold.py` | `lin_ref.json`, `lin_threshold.json` |
| checks of the linear solution | `lin_check.py` | `lin_check.json`, `.log` |
| held states (Section 3) | `third.py` through `held.py`, collected by `held_ref.py` | `held_*.json`, `held_ref.json` |
| checks of the third program | `third_regress.py`, `held_check.py`, `third_steps.py`, `third_small.py`, `third_reflect.py`, `third_power.py`, `third_origin.py` | files of the same names |
| sigma_T, first method; k_lin; tone check | `noise_fdt.py` | `noise_fdt.json` |
| sigma_T, second method; noise at the wall | `noise_equi.py` | `noise_equi.json` |
| table of rule B | `noise_ref.py` | `noise_ref.json` |
| noise with drift | `noise_drift.py`, `noise_drift_sum.py` | files of the same names |
| chance scatter of a measured k | `k_scatter.py` | `k_scatter.json` |
| random forces and the two forms of the source end | `noise_forms_lin.py`, `noise_forms.py` | files of the same names |
| clock 0.120 on three grids | `held.py`, `held_0120.py` | `held_N_*_published.json`, `held_0120.json` |
| estimate of signal against noise | `signal_noise.py` | `signal_noise.json` |
| form of the viscous force | `lin_passive.py` | `lin_passive.json` |
| leaner version of the third program, equal to 2e-15 | `third_fast.py`, `third_fast_check.py` | `third_fast_check.json` |
| noise with the clock on | `clock_noise.py`, `clock_noise_sum.py` | `clock_noise_thermal_pressure_wide*.json`, `clock_noise_source_pressure.json`, `clock_noise.json`. The files `clock_noise_thermal.json` and `clock_noise_thermal_pressure.json` are first tries with lost copies and are not used |
| waiting while a job of mine holds the graphics processor | `share.py` | - |
| this report | `report_tables.py`, `report_words.py`, `report_parts.py`, `report_build.py`, `REPORT_src.md` | `REPORT.md` |

None of the earlier programs in `part6-ideas` was used for any number here. They were read, and everything was written new.

## 6. Not done, not sure

- The pressure form on 200 cells was run at 0 and 57.2 ohm um only; at the other contacts it exists on 100 cells (`held_N_100.json`, `held_D_100.json`). The finest grid (400 cells) was run at the published clocks and at 0 and 57.2 only, as asked.
- No half adder with random bits and no counts of wrong outputs: that is the task of the two codes. The table of d above is an estimate.
- The drift of design D is 0.05975 for every contact. The threshold itself moves up with the contact (Section 2.2), so a cell with a contact could be driven harder before it oscillates. The held runs do not explore this.
- The contact is a pure resistance, the same at all frequencies, and the bias voltage across it is left out, as in the plan.
- Thermal noise: 353 K everywhere. Heating by the drift or by the clock, shot noise of the contact and noise of the drain port are not in it.
- The noise with the clock on was found for six states and one program, on 100 cells, with 2 to 8 % scatter, in the pressure form. Other contacts and clocks were not run. Why the clock leaves the thermal noise alone was not studied.
- The numbers of the two code subagents were not seen. The queue file of the graphics processor showed the names of their jobs, nothing else.
- Rules: for nine minutes (10:17 to 10:26) three processes of mine ran at once instead of two, and twice for one to two minutes before that (09:34 to 09:39). A job of mine on the graphics processor was stopped by me after five and a half minutes to free the card. Four small look-up scripts were written to the session's scratch folder instead of this one; they are deleted.

## 7. Files and hashes at first completion (SHA-256)

| file | SHA-256 |
|---|---|
| `noise_ref.json` | `1107B034B31B7B81F59A09B9095E21DD3EE0ABB64BE9F7E0BBC6B62FCE0C7A48` |
| `lin_ref.json` | `6C7222A42965C710F05999567E3EB0D85C9D24A7C33398577DCE6320EFCD1107` |
| `held_ref.json` | `31D5FCFFE54162F2760D8A26575C19279C32435E9F2F32B83A438742B349664D` |

Times of first completion: `noise_ref.json` 09:14:54, `lin_ref.json` 09:41:07, `held_ref.json` 10:49:19 (all 23 December 2026). None was changed after that. An earlier, partial `held_ref.json` held the 100-cell states only; it is kept as `held_ref_first100.json` (10:03).

How to read them. Lists over contacts follow `contacts_ohm_um`; lists over read ends follow `read_ends` (38.864, 42.864, 46.864, 50.864, 54.864).

- `held_ref.json`: `states`, one entry per design (N, D), number of cells, form, R and clock. `size0`, `size1`, `phase0_deg`, `phase1_deg`: the drain waves of bit 0 and bit 1. `angle_deg`: bit 1 against bit 0.
  `unequal`: wave for unequal bits. `speed`: the larger of the two largest fluid speeds. An empty value (null) and a time in `density_reaches_zero_at`: no solution.
- `lin_ref.json`: `answer` by "drift as a share of 0.1195 | reading of the wall | level"; `bits` the same for the pair of bit levels; `gain_dB`, `resonance`, thresholds.
- `noise_ref.json`: `sigma_T` (1 um), `k_lin` and `rule_B_ratio` by reading of the wall; "half" is the one for the density form without drift.
