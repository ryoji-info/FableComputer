# Report of the reference, second part (contact test before Part VII)

23 December 2026. Folder: contact\ref2. Processor only. Times are the clock of this PC.
Third program = this morning's own program of the reference (third.py, third_fast.py). "The cell" = the linear solution of Part VI's cell (lin_cell.py).
"Wave for unequal bits" = size of the difference between the drain waves of bit 1 and bit 0. "One R" = the same contact value for both bits. "Law a" = R(bit) = R x (rest density of the bit level at x = 0)^(-a).
N = no drift, D = drift 0.05975. Read end 42.864 where nothing else is said.

## In short

- **R1.** common/noise_sizes.json is right: all 20 sets within 0.02 %.
- **R2.** 298 held states, none failed. Without drift a contact whose value follows the density raises the wave for unequal bits: by 38 to 58 % with a = 0.5 and by 0 to 22 % with a = 0.26. With the drift the wave is 0.91 to 1.34 (a = 0.5) and 0.77 to 1.03 (a = 0.26) of its value with one R.
- **R4.** The three programs and the linear solution describe Part VI's cell. The physics check's simpler line does not: its clock sits on the source contact, and its clock voltage differs from bit to bit. Part VI's clock acts through the top gate and pushes a second time at the edge of the bit gate.
  So the kinetic result, as it was made, does not apply to Part VI's cell. I put Part VI's clock into the same kinetic cell. Then it gives nearly the numbers of the three programs (1.06 and 1.38 against 1.05 and 1.48 at 100 ohm um for a = 0.26 and 0.5). So it supports them.
- **What stays uncertain in R4** is Part VI's form of the clock itself. With one voltage on the top gate the wave for unequal bits with one R is only 0.83, 0.64, 0.50 and 0.42 of Part VI's value at 57.2, 100, 150 and 200 ohm um. The plan does not ask the two codes for this form.
- **R3, the exponent a.** Without drift the wave for unequal bits hardly changes up to a = 0.26 (0.94 to 1.09 of its value with one R). Then it rises: 1.38 to 1.48 at a = 0.5, 1.71 to 1.96 at 0.7. With the drift it first falls (0.78 to 0.85 at a = 0.2). It is above 1 again from a = 0.4 on at 150 and 200 ohm um,
  from 0.5 on at 100, and from about 0.6 on at 57.2 and 65.
- **R3, the factors 0.966 and 1.049.** As numbers they are right. They fit a clock on the source contact. I do not agree with their use for the whole wave of a bit in Part VI's cell.
- **R3, drift J = 0.123.** Gain of level 0: 6.0, 1.8, 1.3 and 0.2 dB at 20, 57.2, 65 and 100 ohm um. Wave for unequal bits: 14.3, 8.8, 8.0 and 5.2 dB. No state is above 0.70 of its own threshold.
- **R5.** With the clock on, the thermal noise at the drain stays as it is (1.00 to 1.04). The source noise of rule B falls (0.70 to 0.98). So rule B then gives less than the thermal noise. At the clocks that I expect to be chosen it gives, without drift, 0.77 of it at 20 ohm um, 0.84 at 57.2,
  0.81 at 65 with a = 0.5, 0.89 at 100, 0.94 at 150 and 0.96 at 200; with drift 0.87 at 57.2, 0.92 at 65 with a = 0.5 and 0.98 at 150; without a contact 0.70.
- **R6.** Wrong outputs that I expect in 1,024 slots at noise 1 (SUM, CARRY and OR together). Without drift: none without a contact, at 20 ohm um and at 65 with a = 0.5; 0.1 to 0.5 at 57.2; 7 to 17 at 100; 29 to 53 at 150 with a = 0.26; 41 to 71 at 150; 72 to 113 at 200.
  With drift: none without a contact; 0.3 to 1.1 at 57.2; 0.7 to 2.4 at 65 with a = 0.5; 133 to 188 at 150. The first number is the estimate, the second the estimate with a distance d that is 10 % smaller.

## R1. Is common/noise_sizes.json right?

**Yes.** Own program noise_check.py, two ways, all 20 sets. Largest distance from the file: 0.02 % in the thermal noise, 0.000001 % in the answer to the source noise, 0.02 % in the ratio of rule B. The sizes in plan_values.json are right within 0.016 %.
Written into noise_check.md at 12:05. That file also says what the table does not say (rule B is matched for both bits together; for one bit alone it is up to 7 % too large or 8 % too small).

## R2. Added held states

Third program, density form, 200 grid cells. 298 rows (one bit each), 11 contact cases, all held clocks of the plan, none failed (no state reached zero density; lowest density 0.467). File: held2_ref.json, all clocks, all five read ends. Sizes and angles of all states: held2_tables.md.
Each entry: wave for unequal bits (over its value with one R at the same contact and clock), largest fluid speed in the grid cells over the read slot.

**N, no drift**

| contact | clock 0.060 | clock 0.100 | clock 0.140 | clock 0.200 | clock 0.260 | clock 0.320 | clock 0.400 |
|---|---|---|---|---|---|---|---|
| 65 | 0.0139, 0.056 | 0.0231, 0.094 | 0.0323, 0.132 | 0.0459, 0.189 | 0.0589, 0.245 | 0.0709, 0.301 | 0.0835, 0.376 |
| 57.2, a = 0.26 | 0.0176 (1.09), 0.059 | 0.0294 (1.10), 0.099 | 0.0415 (1.11), 0.139 | 0.0599 (1.12), 0.199 | 0.0783 (1.15), 0.257 | 0.0959 (1.17), 0.315 | 0.1150 (1.22), 0.394 |
| 65, a = 0.26 | 0.0151 (1.09), 0.054 | 0.0253 (1.10), 0.090 | 0.0357 (1.10), 0.127 | 0.0515 (1.12), 0.181 | 0.0674 (1.14), 0.235 | 0.0832 (1.17), 0.289 | 0.1021 (1.22), 0.362 |
| 100, a = 0.26 | 0.0094 (1.06), 0.038 | 0.0157 (1.06), 0.064 | 0.0220 (1.07), 0.090 | 0.0316 (1.08), 0.129 | 0.0414 (1.10), 0.169 | 0.0512 (1.12), 0.209 | 0.0644 (1.16), 0.262 |
| 150, a = 0.26 | 0.0065 (1.02), 0.027 | 0.0108 (1.02), 0.045 | 0.0151 (1.02), 0.063 | 0.0217 (1.03), 0.091 | 0.0283 (1.04), 0.119 | 0.0349 (1.05), 0.147 | 0.0437 (1.07), 0.185 |
| 200, a = 0.26 | 0.0053 (1.00), 0.021 | 0.0089 (1.00), 0.035 | 0.0124 (1.00), 0.049 | 0.0178 (1.00), 0.070 | 0.0232 (1.01), 0.092 | 0.0285 (1.01), 0.113 | 0.0357 (1.02), 0.143 |
| 57.2, a = 0.5 | 0.0222 (1.38), 0.057 | 0.0371 (1.39), 0.095 | 0.0521 (1.39), 0.134 | 0.0745 (1.40), 0.191 | 0.0966 (1.42), 0.248 | 0.1174 (1.44), 0.304 | 0.1407 (1.49), 0.380 |
| 65, a = 0.5 | 0.0196 (1.42), 0.052 | 0.0328 (1.42), 0.087 | 0.0460 (1.42), 0.122 | 0.0658 (1.43), 0.174 | 0.0855 (1.45), 0.227 | 0.1046 (1.48), 0.278 | 0.1277 (1.53), 0.349 |
| 100, a = 0.5 | 0.0131 (1.48), 0.036 | 0.0219 (1.48), 0.061 | 0.0306 (1.49), 0.086 | 0.0438 (1.50), 0.124 | 0.0570 (1.51), 0.161 | 0.0701 (1.54), 0.200 | 0.0874 (1.58), 0.251 |
| 150, a = 0.5 | 0.0093 (1.46), 0.026 | 0.0154 (1.46), 0.043 | 0.0216 (1.46), 0.061 | 0.0309 (1.46), 0.087 | 0.0401 (1.47), 0.114 | 0.0493 (1.48), 0.140 | 0.0615 (1.50), 0.177 |
| 200, a = 0.5 | 0.0074 (1.39), 0.020 | 0.0124 (1.39), 0.033 | 0.0173 (1.39), 0.046 | 0.0248 (1.39), 0.067 | 0.0322 (1.40), 0.087 | 0.0395 (1.40), 0.108 | 0.0493 (1.41), 0.136 |

**D, drift 0.05975**

| contact | clock 0.060 | clock 0.100 | clock 0.140 | clock 0.200 | clock 0.260 | clock 0.320 |
|---|---|---|---|---|---|---|
| 65 | 0.0192, 0.138 | 0.0318, 0.179 | 0.0441, 0.219 | 0.0617, 0.277 | 0.0775, 0.336 | 0.0902, 0.389 |
| 57.2, a = 0.26 | 0.0191 (0.83), 0.142 | 0.0323 (0.85), 0.185 | 0.0457 (0.87), 0.227 | 0.0667 (0.91), 0.288 | 0.0880 (0.96), 0.349 | 0.1058 (1.03), 0.403 |
| 65, a = 0.26 | 0.0156 (0.81), 0.135 | 0.0262 (0.82), 0.174 | 0.0372 (0.84), 0.212 | 0.0543 (0.88), 0.268 | 0.0720 (0.93), 0.325 | 0.0898 (1.00), 0.377 |
| 100, a = 0.26 | 0.0083 (0.77), 0.116 | 0.0139 (0.78), 0.143 | 0.0196 (0.79), 0.170 | 0.0284 (0.81), 0.211 | 0.0376 (0.83), 0.251 | 0.0473 (0.87), 0.291 |
| 150, a = 0.26 | 0.0055 (0.82), 0.103 | 0.0092 (0.82), 0.122 | 0.0129 (0.82), 0.141 | 0.0185 (0.82), 0.169 | 0.0242 (0.83), 0.198 | 0.0300 (0.84), 0.226 |
| 200, a = 0.26 | 0.0047 (0.88), 0.096 | 0.0078 (0.88), 0.111 | 0.0109 (0.88), 0.125 | 0.0157 (0.88), 0.147 | 0.0203 (0.88), 0.169 | 0.0250 (0.89), 0.191 |
| 57.2, a = 0.5 | 0.0211 (0.91), 0.139 | 0.0358 (0.94), 0.181 | 0.0509 (0.96), 0.221 | 0.0746 (1.02), 0.280 | 0.0992 (1.08), 0.339 | 0.1220 (1.19), 0.392 |
| 65, a = 0.5 | 0.0179 (0.93), 0.132 | 0.0305 (0.96), 0.170 | 0.0432 (0.98), 0.207 | 0.0631 (1.02), 0.261 | 0.0840 (1.08), 0.315 | 0.1054 (1.17), 0.367 |
| 100, a = 0.5 | 0.0115 (1.08), 0.114 | 0.0194 (1.09), 0.140 | 0.0272 (1.10), 0.166 | 0.0391 (1.11), 0.204 | 0.0514 (1.14), 0.243 | 0.0640 (1.18), 0.282 |
| 150, a = 0.5 | 0.0085 (1.25), 0.102 | 0.0141 (1.25), 0.120 | 0.0198 (1.26), 0.138 | 0.0283 (1.26), 0.165 | 0.0367 (1.26), 0.192 | 0.0452 (1.27), 0.219 |
| 200, a = 0.5 | 0.0071 (1.34), 0.095 | 0.0118 (1.34), 0.109 | 0.0165 (1.33), 0.123 | 0.0236 (1.33), 0.143 | 0.0306 (1.33), 0.164 | 0.0375 (1.33), 0.185 |

What the tables show:

- No drift: the law a = 0.5 raises the wave for unequal bits by 38 to 58 %. The law a = 0.26 raises it by 0 to 22 %.
- With the drift: a = 0.26 gives 0.77 to 1.03 of the value with one R. a = 0.5 gives 0.91 to 1.34.
- Without drift, 57.2 ohm um with a = 0.26 passes Part VI's speed limit of 0.386 at the clock 0.400 (0.394). 57.2 with a = 0.5 stays just below (0.380). 65 stays below it in every form (0.349 to 0.376).
- With the drift, at the clock 0.320, 65 with one R (0.389), 57.2 with a = 0.26 (0.403) and 57.2 with a = 0.5 (0.392) pass the limit.

**Finer grid** (400 against 200 cells, published clocks)

| state | 200 cells: sizes, angle (degrees), wave for unequal bits | 400 cells | change of the wave for unequal bits | largest speed, 200 / 400 cells |
|---|---|---|---|---|
| N, 65, a = 0.5, clock 0.120 | not run | 0.2001 / 0.2013, +11.22, 0.0393 | - | - / 0.104 |
| N, 65, a = 0.5, clock 0.140 | 0.2333 / 0.2351, +11.26, 0.0460 | 0.2332 / 0.2348, +11.24, 0.0458 | -0.3 % | 0.122 / 0.122 |
| D, 65, a = 0.5, clock 0.060 | 0.1065 / 0.1034, +9.66, 0.0179 | 0.1065 / 0.1034, +9.68, 0.0180 | +0.2 % | 0.132 / 0.132 |
| N, 150, a = 0.26, clock 0.120 | not run | 0.1553 / 0.1480, +4.04, 0.0129 | - | - / 0.054 |
| N, 150, a = 0.26, clock 0.140 | 0.1812 / 0.1726, +4.06, 0.0151 | 0.1812 / 0.1726, +4.04, 0.0151 | -0.2 % | 0.063 / 0.063 |
| D, 150, a = 0.26, clock 0.060 | 0.0757 / 0.0718, +3.05, 0.0055 | 0.0757 / 0.0718, +3.08, 0.0055 | +0.7 % | 0.103 / 0.103 |

## R3. Linear solution, small clock

**The cases of R2 with one R at 65 and with the law:** r3_tables.md, first table (sizes, angles, both designs). The held states at the clock 0.060 lie between 1.9 % below and 1.1 % above it (22 cases).

**(a) The exponent a, Part VI's clock.** Wave for unequal bits over its value with one R.

| R (ohm um) | a = 0 | a = 0.1 | a = 0.2 | a = 0.26 | a = 0.3 | a = 0.4 | a = 0.5 | a = 0.6 | a = 0.7 |
|---|---|---|---|---|---|---|---|---|---|
| no drift, 57.2 | 1.00 | 1.00 | 1.04 | 1.09 | 1.13 | 1.24 | 1.38 | 1.54 | 1.71 |
| no drift, 65 | 1.00 | 0.99 | 1.04 | 1.09 | 1.13 | 1.25 | 1.41 | 1.59 | 1.78 |
| no drift, 100 | 1.00 | 0.96 | 1.00 | 1.05 | 1.11 | 1.27 | 1.48 | 1.71 | 1.95 |
| no drift, 150 | 1.00 | 0.94 | 0.96 | 1.02 | 1.07 | 1.24 | 1.45 | 1.70 | 1.96 |
| no drift, 200 | 1.00 | 0.94 | 0.95 | 1.00 | 1.04 | 1.19 | 1.39 | 1.62 | 1.86 |
| drift, 57.2 | 1.00 | 0.91 | 0.84 | 0.82 | 0.82 | 0.84 | 0.91 | 1.00 | 1.12 |
| drift, 65 | 1.00 | 0.89 | 0.82 | 0.81 | 0.81 | 0.84 | 0.93 | 1.05 | 1.20 |
| drift, 100 | 1.00 | 0.85 | 0.78 | 0.78 | 0.80 | 0.91 | 1.08 | 1.29 | 1.53 |
| drift, 150 | 1.00 | 0.85 | 0.80 | 0.82 | 0.86 | 1.03 | 1.26 | 1.52 | 1.81 |
| drift, 200 | 1.00 | 0.88 | 0.85 | 0.89 | 0.94 | 1.11 | 1.34 | 1.60 | 1.89 |

**(b) The larger swing for the denser bit.** The two factors 0.966 and 1.049 come from the capacitance of the sheet in series with that of the gates: G/(1+G) with G = 2.336 x sqrt(density), over its value at density 1. I get 0.9658 and 1.0487. As numbers they are right, and in the physics check's
own line they are used rightly: they turn "the same swing of the density" into nearly the same voltage for both bits. (In the model's own stiffness the factors for the same voltage would be 0.952 and 1.070.) I do not agree with their use on Part VI's cell as one factor for the
whole wave of a bit. There the clock acts at every point, and the gap and the drain-side stretch do not have the density of the bit. The physics check found that the factors lower the wave with one R by 15 to 41 %. In Part VI's cell, used in that way, they lower it by 30 to 85 %:

| R (ohm um) | a = 0 | a = 0.1 | a = 0.2 | a = 0.26 | a = 0.3 | a = 0.4 | a = 0.5 | a = 0.6 | a = 0.7 |
|---|---|---|---|---|---|---|---|---|---|
| no drift, 57.2 | 0.70 | 0.81 | 0.96 | 1.06 | 1.13 | 1.31 | 1.50 | 1.70 | 1.91 |
| no drift, 65 | 0.64 | 0.77 | 0.94 | 1.05 | 1.13 | 1.34 | 1.55 | 1.78 | 2.00 |
| no drift, 100 | 0.40 | 0.60 | 0.85 | 1.00 | 1.11 | 1.39 | 1.67 | 1.96 | 2.25 |
| no drift, 150 | 0.19 | 0.47 | 0.76 | 0.93 | 1.05 | 1.35 | 1.65 | 1.96 | 2.27 |
| no drift, 200 | 0.15 | 0.43 | 0.70 | 0.87 | 0.99 | 1.27 | 1.56 | 1.85 | 2.15 |
| drift, 57.2 | 0.64 | 0.59 | 0.60 | 0.63 | 0.66 | 0.77 | 0.91 | 1.07 | 1.24 |
| drift, 65 | 0.58 | 0.53 | 0.55 | 0.60 | 0.65 | 0.79 | 0.96 | 1.15 | 1.35 |
| drift, 100 | 0.36 | 0.29 | 0.44 | 0.58 | 0.68 | 0.94 | 1.22 | 1.50 | 1.78 |
| drift, 150 | 0.15 | 0.17 | 0.48 | 0.67 | 0.80 | 1.12 | 1.45 | 1.77 | 2.11 |
| drift, 200 | 0.14 | 0.25 | 0.55 | 0.74 | 0.86 | 1.18 | 1.50 | 1.82 | 2.15 |

What I would use is one voltage on the top gate, at every point (R4, point 8). Against Part VI's clock it lowers the wave with one R by 17 to 58 % without drift, and the wave with a = 0.5 by 2 to 17 %:

| R (ohm um) | a = 0 | a = 0.1 | a = 0.2 | a = 0.26 | a = 0.3 | a = 0.4 | a = 0.5 | a = 0.6 | a = 0.7 |
|---|---|---|---|---|---|---|---|---|---|
| no drift, 57.2 | 0.83 | 0.85 | 0.92 | 0.98 | 1.03 | 1.18 | 1.35 | 1.53 | 1.72 |
| no drift, 65 | 0.79 | 0.80 | 0.88 | 0.95 | 1.01 | 1.18 | 1.36 | 1.57 | 1.78 |
| no drift, 100 | 0.64 | 0.61 | 0.70 | 0.81 | 0.89 | 1.12 | 1.38 | 1.65 | 1.93 |
| no drift, 150 | 0.50 | 0.41 | 0.50 | 0.63 | 0.73 | 1.00 | 1.28 | 1.58 | 1.89 |
| no drift, 200 | 0.42 | 0.28 | 0.38 | 0.51 | 0.61 | 0.88 | 1.16 | 1.45 | 1.74 |
| drift, 57.2 | 0.88 | 0.79 | 0.74 | 0.73 | 0.74 | 0.80 | 0.89 | 1.02 | 1.16 |
| drift, 65 | 0.85 | 0.75 | 0.69 | 0.70 | 0.71 | 0.79 | 0.91 | 1.07 | 1.25 |
| drift, 100 | 0.74 | 0.57 | 0.53 | 0.57 | 0.62 | 0.81 | 1.05 | 1.31 | 1.59 |
| drift, 150 | 0.61 | 0.40 | 0.39 | 0.50 | 0.60 | 0.89 | 1.20 | 1.52 | 1.85 |
| drift, 200 | 0.50 | 0.29 | 0.34 | 0.49 | 0.60 | 0.90 | 1.22 | 1.55 | 1.88 |

Two forms between these two (the factor under the bit gate only; the static factor of each place everywhere) are in r3_tables.md. With one R and no drift they give 0.86 to 0.56 and 0.88 to 0.58 from 57.2 to 200 ohm um.

The same with a strong clock (held_swing.py: held states of the third program, 100 grid cells; beyond the brief). Wave for unequal bits with one voltage over the wave with Part VI's clock, at the same contact and the same law:

| design, clock | law | 57.2 | 65 | 100 | 150 | 200 |
|---|---|---|---|---|---|---|
| N, 0.400 | one R | 0.85 | 0.82 | 0.65 | 0.49 | 0.41 |
| N, 0.400 | a = 0.26 | 0.89 | 0.87 | 0.77 | 0.63 | 0.52 |
| N, 0.400 | a = 0.5 | 0.92 | 0.92 | 0.90 | 0.86 | 0.82 |
| D, 0.320 | one R | 0.95 | 0.91 | 0.75 | 0.62 | 0.52 |
| D, 0.320 | a = 0.26 | 0.98 | 0.95 | 0.78 | 0.59 | 0.50 |
| D, 0.320 | a = 0.5 | 1.00 | 0.99 | 0.95 | 0.92 | 0.89 |

The linear ratios differ from these by at most 7 % without drift and 10 % with drift (held_swing_test.py).

**(c) The drift J = 0.123**

Drift J = 0.123 (0.287 of the Fermi velocity at density 1). Per level: gain in dB against no drift at the same contact; J over the threshold of that state; decay rate of its free wave at this drift (without drift).

| R (ohm um) | level 0 | level -0.20 (bit 0) | level +0.40 (bit 1) | wave for unequal bits |
|---|---|---|---|---|
| 20 | +6.02 dB; 0.51 of 0.239; -0.175 (-0.388) | +7.12 dB; 0.70 of 0.175; -0.110 (-0.398) | +3.23 dB; no threshold below the Fermi velocity; -0.309 (-0.441) | +14.34 dB (4.3792 against 0.8399 per unit clock) |
| 57.2 | +1.75 dB; 0.30 of 0.410; -0.534 (-0.844) | +2.75 dB; 0.43 of 0.288; -0.425 (-0.819) | +0.89 dB; no threshold below the Fermi velocity; -0.756 (-0.998) | +8.78 dB (0.7309 against 0.2660 per unit clock) |
| 65 | +1.33 dB; no threshold below the Fermi velocity; -0.621 (-0.976) | +2.22 dB; 0.40 of 0.306; -0.498 (-0.937) | +0.64 dB; none found up to 0.80 of the Fermi velocity; -0.880 (-1.181) | +8.02 dB (0.5788 against 0.2299 per unit clock) |
| 100 | +0.18 dB; no threshold below the Fermi velocity; -1.193 (-4.912) | +0.67 dB; 0.33 of 0.371; -0.911 (-2.586) | -0.07 dB; no threshold below the Fermi velocity; -1.971 (-1.690) | +5.24 dB (0.2687 against 0.1470 per unit clock) |

Thresholds without a contact (this morning): level +0.00 0.11899, level -0.20 0.09528, level +0.40 none below the Fermi velocity.

- The contact takes the gain of a single level away: 6.0 dB at 20 ohm um, 1.8 at 57.2, 1.3 at 65, 0.2 at 100 (level 0).
- The wave for unequal bits gains more than any single level: 14.3, 8.8, 8.0 and 5.2 dB. The reason: the drift raises bit 0 more than bit 1 (2.8 and 0.9 dB at 57.2 ohm um), so the difference of their sizes grows.
- No state is near its own threshold. The nearest is bit 0 at 20 ohm um, at 0.70 of it. From 57.2 ohm um on the drift is at 0.43 of the lowest threshold or less.
- At 65 ohm um and level +0.40 I followed the free wave up to a drift of 0.343 (0.80 of the Fermi velocity). It still decays strongly there (rate -0.555) and its frequency falls quickly. Beyond that I did not follow it. That it has no threshold is inferred.
- Added (r3_more_drift.py): with the law a = 0.5 the drift does not help the wave for unequal bits. At J = 0.123 it changes it by +1.9, +0.6, -2.1, -1.5 and -0.6 dB at 57.2, 65, 100, 150 and 200 ohm um. At J = 0.05975 by -0.4, -0.7, -1.0, -0.6 and -0.3 dB.

## R4. Why the simpler line and the three programs differ

**The answer**

1. The cause is what the clock pushes, and where. (Unit of a push here: the push of the clock at the source end at density 1.)
2. The physics check puts the clock on the source contact and asks for the same swing of the DENSITY for both bits. Its line does so, and its kinetic cell does so. The sheet is stiffer at the lower density. So the clock pushes bit 0 with 1.050 and bit 1 with 0.935. Nothing balances this.
3. Part VI puts the clock on the top gate, with the same swing of the density at every point (Part VI, Section 2 and Appendix A.1). Then the clock pushes a second time at the edge of the bit gate, because the stiffness changes there: 0.143 for bit 0 and 0.259 for bit 1.
   The two pushes add up to 1.194 for both bits.
4. The linear solution and the three programs describe Part VI's cell. The simpler line does not. It describes a cell with the clock on the source contact, and with a clock voltage that differs from bit to bit.
5. The kinetic result, as the physics check made it, does not apply to Part VI's cell, for the same reason. I put Part VI's clock into the same kinetic cell. Then it gives nearly what the cell gives: with a = 0.26 and 0.5 the wave for unequal bits is 1.06 and 1.38 of its value with one R at
   100 ohm um (cell: 1.05 and 1.48), and 1.01 and 1.34 at 150 ohm um (cell: 1.02 and 1.45). So the kinetic calculation supports the three programs, once the clock acts as in Part VI.
6. That a contact with a = 0.5 raises the wave for unequal bits does not depend on Part VI's form of the clock. It also comes out with one voltage on the top gate, and with the clock on the source contact if both bits get the same voltage. Only the form of the physics check gives
   a fall with a = 0.26, and no rise from 100 ohm um on with a = 0.5. The physics check's own factors 0.966 and 1.049 correct for most of this (its report, line 107).
7. The angle between the bits (10.5 against 5.7 degrees at 57.2 ohm um) comes from the read. The physics line reads the density at the drain. Part VI takes the gate's own swing off. If the cell is read as a density, its angle is 10.9 degrees. The wave for unequal bits is the same in both reads.
8. What stays uncertain: Part VI's form of the clock, and the exponent a. One voltage on one top gate does not make the same swing of the density at every point. With one voltage the wave for unequal bits with one R is only 0.83, 0.64, 0.50 and 0.42 of Part VI's value at 57.2, 100, 150 and
   200 ohm um (N, small clock). With a = 0.5 it is 0.98, 0.93, 0.88 and 0.83 of Part VI's value with the same law. So the value with one R is uncertain by up to a factor of 2.4 at the large contacts, and the value with a = 0.5 by less than a fifth, from this cause alone.

**The evidence**

*Four forms of the clock* (report_tables.py from lin_swing.py, kin_gate.py and r4_pushes.py; 1 THz, no drift, small clock). Each entry: wave for unequal bits with one R per unit clock; ratio to it with a = 0.26 / a = 0.5.

| clock | cell, 57.2 ohm um | cell, 100 | cell, 150 | cell, 200 | kinetic cell, 100 | kinetic cell, 150 | kinetic cell, 200 |
|---|---|---|---|---|---|---|---|
| on the source contact, same swing of the density for both bits (physics check) | 0.264; 0.82 / 0.92 | 0.149; 0.59 / 0.74 | 0.103; 0.43 / 0.62 | 0.080; 0.35 / 0.56 | 0.129; 0.73 / 1.00 | 0.090; 0.53 / 0.86 | 0.071; 0.41 / 0.77 |
| on the source contact, same voltage for both bits | 0.200; 1.21 / 1.66 | 0.083; 1.31 / 2.27 | 0.045; 1.34 / 2.79 | 0.032; 1.30 / 3.03 | 0.101; 1.30 / 1.99 | 0.054; 1.36 / 2.43 | 0.036; 1.34 / 2.72 |
| on the top gate, same swing of the density at every point (Part VI) | 0.266; 1.09 / 1.38 | 0.147; 1.05 / 1.48 | 0.106; 1.02 / 1.45 | 0.089; 1.00 / 1.39 | 0.163; 1.06 / 1.38 | 0.117; 1.01 / 1.34 | 0.097; 0.98 / 1.29 |
| on the top gate, one voltage | 0.221; 1.19 / 1.62 | 0.094; 1.26 / 2.15 | 0.053; 1.25 / 2.55 | 0.038; 1.20 / 2.73 | 0.113; 1.25 / 1.89 | 0.063; 1.26 / 2.23 | 0.043; 1.22 / 2.42 |

*One change at a time, from the simpler line to the cell* (r4_chain.py; ratio of the wave for unequal bits to its value with one R, a = 0.26 / a = 0.5; angle of bit 1 against bit 0 at 57.2 with one R)

| step | 57.2 ohm um | 100 | 150 | 200 | angle at 57.2 |
|---|---|---|---|---|---|
| simpler line of the physics check | 0.87 / 0.97 | 0.68 / 0.85 | 0.53 / 0.76 | 0.43 / 0.70 | 10.5 |
| gate's own swing taken off at the drain | 0.87 / 0.97 | 0.68 / 0.85 | 0.53 / 0.76 | 0.43 / 0.70 | 3.2 |
| **clock's push at the edge of the bit gate added** | **1.07 / 1.31** | **1.05 / 1.40** | **1.03 / 1.40** | **1.01 / 1.35** | 8.8 |
| instead: push at the drain end of the gap only | 0.85 / 0.94 | 0.65 / 0.80 | 0.49 / 0.69 | 0.38 / 0.62 | 1.4 |
| both pushes | 1.08 / 1.32 | 1.07 / 1.43 | 1.05 / 1.42 | 1.03 / 1.38 | 7.4 |
| step of the density 10 nm wide, viscous stress in full | 1.05 / 1.29 | 1.01 / 1.38 | 0.98 / 1.38 | 0.97 / 1.34 | 5.3 |
| viscous force as Part VI writes it | 1.08 / 1.35 | 1.05 / 1.45 | 1.01 / 1.43 | 1.00 / 1.38 | 5.9 |
| stress at the wall as in the density form = the cell | 1.09 / 1.38 | 1.05 / 1.48 | 1.02 / 1.45 | 1.00 / 1.39 | 5.7 |
| **back: the cell, clock on the source contact only** | **0.82 / 0.92** | **0.59 / 0.74** | **0.43 / 0.62** | **0.35 / 0.56** | 8.8 |
| **the cell, push at the edge made equal for both bits (0.194)** | **0.83 / 0.94** | **0.60 / 0.77** | **0.44 / 0.65** | **0.36 / 0.59** | - |

The first row repeats the numbers of the physics check. The last row (r4_pushes.py) shows that the difference between the two pushes at the edge matters, not the push as such.

*Other single changes in the cell* (r4_chain.py, 57.2 ohm um, a = 0.26 / 0.5): no gap 1.10 / 1.39; bit edge 2.5, 5, 20, 40 nm wide 0.94 / 1.08, 1.03 / 1.27, 1.12 / 1.44, 1.14 / 1.46; no viscosity 1.07 / 1.31; friction time 100 times longer 1.00 / 1.25.
None of them brings the cell down to the simpler line's 0.87 / 0.97. In the simpler line the gap, the drain-side gate and the length over which the bit shifts the density change the sizes, not the direction of the effect (r4_geometry.py). If the bit shifted the density of the whole cell, there
would be no edge, and both feeds would agree (0.89 / 1.05 against 0.90 / 1.07 at 57.2).

*Why the law acts differently* (r4_chain.py, parts of the answer). The wave for unequal bits is a sum of a part from the source end and a part from the edge of the bit gate. The law mostly turns the phase of the part from the source end. At 150 ohm um with one R the two parts stand 106 degrees
apart (0.103 and 0.086 per unit clock) and partly cancel. With a = 0.5 they stand 1 degree apart (0.064 and 0.102) and add up. At 57.2 the angle between them goes from 94 to 40 degrees. A cell with the clock on the source contact has the first part only, and that part gets smaller.

*A second program.* noise_check.py (own Runge-Kutta solution, no common code with lin_cell.py) gives the same numbers for both feeds, single answers within 7e-9 (r4_second.py).

*The kinetic cell with the clock through the gate* (kin_gate.py = the physics check's kinetic cell, 353 K, with a potential of the top gate added; kin_gate_tables.py).

- With the clock on the source contact it repeats the physics check (0.53 at 150 ohm um with a = 0.26).
- With Part VI's clock its ratios follow the cell within 2 % (a = 0.26) and 8 % (a = 0.5) at 80 to 200 ohm um. Its wave for unequal bits with one R is 9 to 11 % larger than the cell's. It has a sharp edge at the bit gate; the cell has a 10-nm edge.
- At 65 ohm um with a = 0.5 the contact is within 0.5 % the best possible one at 353 K (every electron that reaches it passes). There the kinetic cell has 0.351 per unit clock and the cell 0.324; with one gate voltage 0.350 and 0.314.
- With one R at 57.2 or 65 ohm um the kinetic cell cannot be made. Under bit 0 even the best possible contact has 74.9 ohm um at 353 K (54.4 under bit 1).

*Part VI's own text.* Section 5.2 says that the two ways of feeding the clock differ "only by a force where the stiffness changes, at the two boundaries between the stretches", and by the swing that the read takes off, and that their agreement is "largely a property of the model's source end".
With one R for both bits the two feeds still nearly agree in the wave for unequal bits (0.99, 1.02, 0.98 and 0.91 at 57.2, 100, 150 and 200 ohm um). With a contact that follows the density they do not (0.66, 0.51, 0.42 and 0.36 with a = 0.5). Part VII should say which feed it means.

**Correction.** The first version of this report (12:28) said in words that the push at the edge has the opposite sign for the two bits, and that one gate voltage makes no push there. Both sentences were wrong. The numbers were right. Corrected at 12:45.

## R5. Rule B with the clock on

Method of this morning (clock_noise.py): third program, pressure form, 100 grid cells. Thermal noise: random forces at the places of loss, cell 25 um wide, scaled back to 1 um. Source noise: Part VI's 64 tones, size 0.00384. 16 copies per bit and state; copy c has the same
random numbers in every state. The scatter is found by leaving out one copy after the other.
"Rule B over thermal noise" = growth of the source noise / growth of the thermal noise, and with drift times the ratio at rest from the linear solution (1.046 at 57.2, 1.028 at 150; 1.044 at 65, interpolated between 57.2 and 100 with one R).
File: clock_noise2.json, complete for the first time at 13:15:38, SHA-256 3fef5c4259963a09abd439fa0239c233f34198653722599ad4e6d56b9292acae (written again later with the same content). Every single phasor: clock_noise2_thermal.npz and clock_noise2_source.npz.

| clock off: design, contact | thermal noise, 1 um: this run | linear | source noise per unit size: this run | linear |
|---|---|---|---|---|
| N, 0 | 0.00838 | 0.00820 | 2.6865 | 2.5014 |
| N, 20 | 0.00780 | 0.00770 | 1.5977 | 1.5124 |
| N, 57.2 | 0.00705 | 0.00696 | 0.9008 | 0.8622 |
| N, 65 law 0.5 | 0.00695 | - | 0.8339 | - |
| N, 100 | 0.00646 | 0.00637 | 0.5949 | 0.5718 |
| N, 150 | 0.00598 | 0.00590 | 0.4247 | 0.4089 |
| N, 200 | 0.00562 | 0.00556 | 0.3298 | 0.3179 |
| D, 57.2 | 0.00802 | 0.00761 | 1.0714 | 1.0219 |
| D, 150 | 0.00652 | 0.00613 | 0.4694 | 0.4522 |
| D, 65 law 0.5 | 0.00781 | - | 0.9664 | - |

| clock on: design, contact, clock | thermal noise on over off (bit 0, bit 1) | source noise on over off (bit 0, bit 1) | rule B over thermal noise, clock on | width of the cell whose thermal noise in the burst this is (um) | noise on the axis of SUM, on over off (bit 0, bit 1): thermal; source | largest speed without noise; with source noise 0.00384 |
|---|---|---|---|---|---|---|
| N, 0, 0.120 | 1.002 +- 0.016 (0.98, 1.02) | 0.701 +- 0.008 (0.64, 0.77) | **0.70** +- 0.011 | 1.40 | 1.05, 0.93; 0.73, 0.72 | 0.324; 0.336 |
| N, 20, 0.200 | 0.998 +- 0.011 (0.98, 1.02) | 0.769 +- 0.006 (0.70, 0.85) | **0.77** +- 0.008 | 1.16 | 1.01, 0.96; 0.78, 0.85 | 0.333; 0.341 |
| N, 57.2, 0.320 | 1.007 +- 0.009 (0.99, 1.02) | 0.846 +- 0.004 (0.79, 0.92) | **0.84** +- 0.008 | 0.97 | 1.02, 1.00; 0.85, 0.95 | 0.315; 0.321 |
| N, 65 law 0.5, 0.320 | 1.014 +- 0.007 (1.01, 1.02) | 0.884 +- 0.003 (0.86, 0.91) | **0.87** +- 0.007 | 0.90 | 1.03, 0.98; 0.87, 0.90 | 0.280; 0.277 |
| N, 65 law 0.5, 0.400 | 1.014 +- 0.010 (1.00, 1.03) | 0.825 +- 0.004 (0.79, 0.86) | **0.81** +- 0.008 | 1.04 | 1.04, 0.97; 0.82, 0.83 | 0.351; 0.340 |
| N, 100, 0.400 | 1.022 +- 0.006 (1.02, 1.03) | 0.909 +- 0.003 (0.88, 0.96) | **0.89** +- 0.007 | 0.87 | 1.03, 1.01; 0.89, 0.98 | 0.267; 0.273 |
| N, 150, 0.400 | 1.025 +- 0.004 (1.03, 1.02) | 0.962 +- 0.002 (0.95, 0.98) | **0.94** +- 0.005 | 0.78 | 1.02, 1.00; 0.93, 0.98 | 0.193; 0.196 |
| N, 200, 0.400 | 1.025 +- 0.003 (1.03, 1.02) | 0.981 +- 0.002 (0.98, 0.99) | **0.96** +- 0.004 | 0.75 | 1.03, 1.00; 0.94, 0.98 | 0.149; 0.152 |
| D, 57.2, 0.200 | 1.026 +- 0.008 (1.03, 1.02) | 0.915 +- 0.003 (0.88, 0.97) | **0.93** +- 0.008 | 0.79 | 1.04, 1.02; 0.90, 0.97 | 0.297; 0.304 |
| D, 57.2, 0.260 | 1.036 +- 0.011 (1.04, 1.03) | 0.860 +- 0.004 (0.81, 0.94) | **0.87** +- 0.010 | 0.91 | 1.05, 1.03; 0.84, 0.96 | 0.357; 0.363 |
| D, 150, 0.320 | 1.036 +- 0.004 (1.05, 1.02) | 0.984 +- 0.001 (0.98, 0.99) | **0.98** +- 0.004 | 0.72 | 1.04, 1.02; 0.96, 0.97 | 0.237; 0.239 |
| D, 65 law 0.5, 0.260 | 1.035 +- 0.008 (1.04, 1.03) | 0.910 +- 0.003 (0.88, 0.94) | **0.92** +- 0.007 | 0.81 | 1.03, 0.98; 0.88, 0.95 | 0.315; 0.320 |

What it shows:

- The thermal noise at the drain hardly changes with the clock: 1.00 to 1.04.
- The source noise at the drain falls: to 0.70 without a contact, 0.77 at 20 ohm um, 0.85 at 57.2, 0.91 at 100, 0.96 at 150 and 0.98 at 200. It falls more for bit 0 than for bit 1.
- So with the clock on rule B gives 0.70 to 0.98 of the thermal noise (bold column). The column after it says the same as a width. Example: at 57.2 ohm um and the clock 0.320 the noise of the codes is the thermal noise of a cell 0.97 um wide, not of one 0.69 um wide.
- The counts of the two codes are therefore somewhat too low for a cell 0.69 um wide, most of all at the small contacts. The rows with twice the noise cover this in every set.
- The two states that this morning's run had, too, come out again: 0.84 against 0.82 +- 0.03 (N, 57.2, 0.320) and 0.93 against 0.94 +- 0.07 (D, 57.2, 0.200).
- R6 uses the noise on the axis on which SUM is decided (column before the last). For the source noise it is 0.72 to 0.98 of the value with the clock off.

Two states are beyond the brief: 65 ohm um with a = 0.5 at the clock 0.400 (N) and at 0.260 (D). They are the clocks that I expect to be chosen there.

With the clock off the source noise lies 4 to 7 % above the linear value. The scatter in the table (one copy left out after the other) is only 1 to 2 %, so this needed an answer. The cause is my set of seeds. The linear cell with the same seeds gives the same noise (the run is 1.002 to 1.014 of it), and phasor by phasor
the rest is 0.1 to 1.2 % (clock_noise2_seeds.py). In the linear cell 200 other blocks of 32 seeds scatter by 2.1 %, and their mean is the linear value; my block lies 1.7 to 2.6 of these scatters above it (clock_noise2_blocks.py, clock_noise2_blocks2.py). The same seeds are used with the clock on, so the growth is not touched.

What it leaves out: the random forces keep their size at rest (353 K). Heating by the clock is not in them. 100 grid cells only.

## R6. Predictions, made before any count was known to me

File: predictions.json. Complete for the first time at 13:15:44, SHA-256 c15306915d69f85f8f6ea07fbaa363c9a8da90439c9029ca11af20554fcab3d0. This version: 13:16:27, SHA-256 bbbeecf8513f56f603f2261c62ab42d4535ede87ead29db567f15a61e5480c5d. The only difference is one added estimate (d 10 % smaller).

**How the estimate is made** (predictions.py)

- Wave: held states without noise (density form, 200 cells; without a contact at the clock 0.120 without drift 400 cells, the only grid that was run), at the best of the five read ends.
- Noise of one cell, per bit: size of rule B x answer of the cell at rest to the source noise x growth with the clock on (R5, on the axis of SUM), brought to every clock by g = 1/(1 + c clock^2).
- "Without the factor" is the thermal noise that rule B stands for. "With the factor" is the noise that the codes have at the drain with the clock on. The counts of the two codes should lie near the numbers with the factor. A real cell 0.69 um wide should lie near those without it.
- Read rule of Part VI, Appendix C: the difference of the two drains is projected on the axis of the unequal bits, and SUM = 1 if its size is above half of the wave for unequal bits. d = half that wave over the noise of the difference of the two drains.
- Width: the noise falls as 1/sqrt(width); 0.00384 is the thermal noise of a cell 0.69 um wide at rest.
- CARRY and OR (last two columns of the second table) are estimated in the same way from the sum of the two drains.

**What it leaves out:** the switching edge between slots and the memory of the slot before; the choice of the read end and the clock from few noisy rows; the scatter of a count; noise that is not small; the difference between the two codes. Axes and thresholds come from a pair without noise, so noise does not move them.

| set | clock | D | largest speed, quiet / noise 1 | d without / with | chance of a wrong SUM per slot, noise 1: without / with the factor | noise 2: without / with | width for 1e-4 (um): without / with |
|---|---|---|---|---|---|---|---|
| N, no contact | 0.120 | 0.2775 | 0.344 / 0.356 | 10.07 / 13.87 | < 1e-12 / < 1e-12 | 4e-07 / 5e-12 | 0.10 / 0.05 |
| N, no contact | 0.140 * | 0.2923 | 0.387 / 0.398 | 10.61 / 16.06 | < 1e-12 / < 1e-12 | 9e-08 / < 1e-12 | 0.09 / 0.04 |
| D, no contact | 0.060 | 0.3977 | 0.358 / - | 9.44 / 13.03 | < 1e-12 / < 1e-12 | 2e-05 / 2e-10 | 0.14 / 0.06 |
| N, 20 ohm um | 0.140 | 0.1173 | 0.257 / 0.270 | 4.58 / 5.10 | 4e-06 / 3e-07 | 0.017 / 8e-03 | 0.48 / 0.39 |
| N, 20 ohm um | 0.200 | 0.1579 | 0.351 / 0.364 | 6.17 / 7.57 | 1e-09 / < 1e-12 | 2e-03 / 1e-04 | 0.27 / 0.17 |
| N, 20 ohm um | 0.260 * | 0.1808 | 0.442 / 0.455 | 7.06 / 9.75 | 4e-12 / < 1e-12 | 3e-04 / 9e-07 | 0.20 / 0.11 |
| N, 20 ohm um | 0.320 * | 0.1935 | 0.537 / 0.550 | 7.56 / 11.88 | < 1e-12 / < 1e-12 | 1e-04 / 4e-09 | 0.18 / 0.07 |
| N, 20 ohm um | 0.400 | no held state: the density reaches zero | | | | | |
| N, 57.2 ohm um | 0.140 | 0.0375 | 0.145 / 0.161 | 1.63 / 1.66 | 0.078 / 0.072 | 0.31 / 0.30 | 3.91 / 3.70 |
| N, 57.2 ohm um | 0.200 | 0.0532 | 0.207 / 0.223 | 2.31 / 2.42 | 0.016 / 0.012 | 0.19 / 0.17 | 1.94 / 1.74 |
| N, 57.2 ohm um | 0.260 | 0.0682 | 0.268 / 0.284 | 2.96 / 3.19 | 3e-03 / 1e-03 | 0.10 / 0.083 | 1.18 / 0.99 |
| N, 57.2 ohm um | 0.320 | 0.0821 | 0.329 / 0.345 | 3.56 / 3.98 | 3e-04 / 5e-05 | 0.056 / 0.035 | 0.82 / 0.63 |
| N, 57.2 ohm um | 0.400 * | 0.0979 | 0.411 / 0.427 | 4.24 / 5.02 | 2e-05 / 4e-07 | 0.026 / 9e-03 | 0.57 / 0.40 |
| N, 100 ohm um | 0.140 | 0.0206 | 0.094 / 0.112 | 0.98 / 0.99 | 0.25 / 0.24 | 0.47 / 0.47 | 10.96 / 10.68 |
| N, 100 ohm um | 0.200 | 0.0293 | 0.136 / 0.154 | 1.39 / 1.41 | 0.12 / 0.12 | 0.36 / 0.36 | 5.43 / 5.16 |
| N, 100 ohm um | 0.260 | 0.0377 | 0.177 / 0.195 | 1.78 / 1.84 | 0.056 / 0.049 | 0.28 / 0.27 | 3.28 / 3.01 |
| N, 100 ohm um | 0.320 | 0.0456 | 0.219 / 0.237 | 2.16 / 2.27 | 0.023 / 0.017 | 0.21 / 0.19 | 2.23 / 1.97 |
| N, 100 ohm um | 0.400 | 0.0554 | 0.276 / 0.293 | 2.62 / 2.83 | 7e-03 / 4e-03 | 0.14 / 0.12 | 1.52 / 1.26 |
| N, 150 ohm um | 0.140 | 0.0148 | 0.067 / 0.084 | 0.76 / 0.76 | 0.33 / 0.33 | 0.53 / 0.53 | 18.28 / 17.97 |
| N, 150 ohm um | 0.200 | 0.0211 | 0.096 / 0.113 | 1.08 / 1.09 | 0.21 / 0.20 | 0.44 / 0.44 | 9.02 / 8.71 |
| N, 150 ohm um | 0.260 | 0.0273 | 0.126 / 0.143 | 1.39 / 1.43 | 0.12 / 0.11 | 0.36 / 0.36 | 5.39 / 5.09 |
| N, 150 ohm um | 0.320 | 0.0333 | 0.155 / 0.173 | 1.70 / 1.76 | 0.066 / 0.058 | 0.29 / 0.28 | 3.61 / 3.31 |
| N, 150 ohm um | 0.400 | 0.0410 | 0.196 / 0.213 | 2.10 / 2.22 | 0.027 / 0.020 | 0.22 / 0.20 | 2.38 / 2.09 |
| N, 200 ohm um | 0.140 | 0.0125 | 0.052 / 0.068 | 0.68 / 0.68 | 0.37 / 0.37 | 0.55 / 0.55 | 23.07 / 22.76 |
| N, 200 ohm um | 0.200 | 0.0178 | 0.074 / 0.091 | 0.96 / 0.97 | 0.25 / 0.25 | 0.47 / 0.47 | 11.34 / 11.02 |
| N, 200 ohm um | 0.260 | 0.0230 | 0.097 / 0.113 | 1.25 / 1.27 | 0.16 / 0.15 | 0.40 / 0.39 | 6.74 / 6.43 |
| N, 200 ohm um | 0.320 | 0.0282 | 0.120 / 0.136 | 1.53 / 1.58 | 0.094 / 0.086 | 0.33 / 0.32 | 4.48 / 4.18 |
| N, 200 ohm um | 0.400 | 0.0351 | 0.151 / 0.167 | 1.90 / 1.99 | 0.043 / 0.035 | 0.25 / 0.24 | 2.91 / 2.61 |
| N, 65 ohm um, a = 0.5 | 0.140 | 0.0460 | 0.122 / 0.138 | 2.02 / 2.07 | 0.032 / 0.029 | 0.23 / 0.22 | 2.47 / 2.35 |
| N, 65 ohm um, a = 0.5 | 0.200 | 0.0658 | 0.174 / 0.191 | 2.89 / 3.04 | 3e-03 / 2e-03 | 0.11 / 0.096 | 1.20 / 1.09 |
| N, 65 ohm um, a = 0.5 | 0.260 | 0.0855 | 0.227 / 0.243 | 3.76 / 4.09 | 1e-04 / 4e-05 | 0.045 / 0.031 | 0.71 / 0.61 |
| N, 65 ohm um, a = 0.5 | 0.320 | 0.1046 | 0.278 / 0.295 | 4.60 / 5.21 | 4e-06 / 2e-07 | 0.016 / 7e-03 | 0.48 / 0.37 |
| N, 65 ohm um, a = 0.5 | 0.400 | 0.1277 | 0.349 / 0.365 | 5.61 / 6.76 | 2e-08 / 3e-11 | 4e-03 / 6e-04 | 0.32 / 0.22 |
| N, 150 ohm um, a = 0.26 | 0.140 | 0.0151 | 0.063 / 0.081 | 0.77 / 0.78 | 0.33 / 0.33 | 0.52 / 0.52 | 16.84 / 16.61 |
| N, 150 ohm um, a = 0.26 | 0.200 | 0.0217 | 0.091 / 0.108 | 1.11 / 1.12 | 0.20 / 0.20 | 0.44 / 0.43 | 8.22 / 7.99 |
| N, 150 ohm um, a = 0.26 | 0.260 | 0.0283 | 0.119 / 0.136 | 1.44 / 1.47 | 0.11 / 0.11 | 0.35 / 0.35 | 4.84 / 4.62 |
| N, 150 ohm um, a = 0.26 | 0.320 | 0.0349 | 0.147 / 0.165 | 1.78 / 1.84 | 0.057 / 0.050 | 0.28 / 0.27 | 3.18 / 2.97 |
| N, 150 ohm um, a = 0.26 | 0.400 | 0.0437 | 0.185 / 0.203 | 2.23 / 2.35 | 0.019 / 0.014 | 0.20 / 0.18 | 2.02 / 1.82 |
| D, 57.2 ohm um | 0.060 | 0.0231 | 0.145 / 0.161 | 0.89 / 0.86 | 0.28 / 0.29 | 0.49 / 0.50 | 13.92 / 14.93 |
| D, 57.2 ohm um | 0.100 | 0.0381 | 0.191 / 0.206 | 1.47 / 1.43 | 0.11 / 0.11 | 0.34 / 0.35 | 5.11 / 5.31 |
| D, 57.2 ohm um | 0.140 | 0.0528 | 0.234 / 0.250 | 2.03 / 2.02 | 0.032 / 0.033 | 0.23 / 0.23 | 2.66 / 2.64 |
| D, 57.2 ohm um | 0.200 | 0.0734 | 0.297 / 0.313 | 2.83 / 2.91 | 4e-03 / 3e-03 | 0.12 / 0.11 | 1.38 / 1.24 |
| D, 57.2 ohm um | 0.260 | 0.0915 | 0.360 / 0.376 | 3.52 / 3.79 | 5e-04 / 1e-04 | 0.059 / 0.044 | 0.89 / 0.71 |
| D, 150 ohm um | 0.100 | 0.0113 | 0.125 / 0.133 | 0.54 / 0.52 | 0.44 / 0.45 | 0.59 / 0.59 | 37.58 / 39.43 |
| D, 150 ohm um | 0.140 | 0.0158 | 0.145 / 0.153 | 0.75 / 0.74 | 0.34 / 0.34 | 0.53 / 0.53 | 19.19 / 20.00 |
| D, 150 ohm um | 0.200 | 0.0225 | 0.176 / 0.184 | 1.07 / 1.06 | 0.21 / 0.22 | 0.44 / 0.44 | 9.44 / 9.69 |
| D, 150 ohm um | 0.260 | 0.0291 | 0.206 / 0.214 | 1.39 / 1.38 | 0.12 / 0.12 | 0.36 / 0.36 | 5.62 / 5.66 |
| D, 150 ohm um | 0.320 | 0.0357 | 0.237 / 0.245 | 1.70 / 1.71 | 0.067 / 0.065 | 0.29 / 0.29 | 3.74 / 3.68 |
| D, 65 ohm um, a = 0.5 | 0.060 | 0.0179 | 0.132 / 0.145 | 0.72 / 0.69 | 0.36 / 0.37 | 0.54 / 0.55 | 19.60 / 21.11 |
| D, 65 ohm um, a = 0.5 | 0.100 | 0.0305 | 0.170 / 0.183 | 1.21 / 1.18 | 0.17 / 0.18 | 0.41 / 0.42 | 6.80 / 7.19 |
| D, 65 ohm um, a = 0.5 | 0.140 | 0.0432 | 0.207 / 0.220 | 1.72 / 1.70 | 0.064 / 0.068 | 0.29 / 0.30 | 3.39 / 3.49 |
| D, 65 ohm um, a = 0.5 | 0.200 | 0.0631 | 0.261 / 0.274 | 2.52 / 2.55 | 9e-03 / 8e-03 | 0.16 / 0.15 | 1.59 / 1.55 |
| D, 65 ohm um, a = 0.5 | 0.260 | 0.0840 | 0.315 / 0.328 | 3.35 / 3.51 | 6e-04 / 3e-04 | 0.071 / 0.059 | 0.89 / 0.82 |
| N, 57.2 ohm um, rule A | 0.140 | 0.0375 | 0.145 / 0.152 | 3.98 / 4.07 | 7e-05 / 4e-05 | 0.035 / 0.031 | 0.65 / 0.62 |
| N, 57.2 ohm um, rule A | 0.200 | 0.0532 | 0.207 / 0.214 | 5.65 / 5.92 | 3e-08 / 4e-09 | 4e-03 / 2e-03 | 0.32 / 0.29 |
| N, 57.2 ohm um, rule A | 0.260 | 0.0682 | 0.268 / 0.275 | 7.24 / 7.82 | 3e-12 / < 1e-12 | 3e-04 / 7e-05 | 0.20 / 0.16 |
| N, 57.2 ohm um, rule A | 0.320 | 0.0821 | 0.329 / 0.335 | 8.72 / 9.76 | < 1e-12 / < 1e-12 | 1e-05 / 8e-07 | 0.14 / 0.11 |
| N, 57.2 ohm um, rule A | 0.400 * | 0.0979 | 0.411 / 0.418 | 10.39 / 12.28 | < 1e-12 / < 1e-12 | 3e-07 / 7e-10 | 0.10 / 0.07 |
| N, 100 ohm um, rule A | 0.140 | 0.0206 | 0.094 / 0.100 | 3.31 / 3.34 | 8e-04 / 7e-04 | 0.074 / 0.071 | 0.95 / 0.93 |
| N, 100 ohm um, rule A | 0.200 | 0.0293 | 0.136 / 0.141 | 4.69 / 4.79 | 4e-06 / 2e-06 | 0.015 / 0.013 | 0.47 / 0.45 |
| N, 100 ohm um, rule A | 0.260 | 0.0377 | 0.177 / 0.183 | 6.04 / 6.25 | 5e-09 / 9e-10 | 2e-03 / 1e-03 | 0.29 / 0.26 |
| N, 100 ohm um, rule A | 0.320 | 0.0456 | 0.219 / 0.224 | 7.32 / 7.70 | 2e-12 / < 1e-12 | 2e-04 / 1e-04 | 0.19 / 0.17 |
| N, 100 ohm um, rule A | 0.400 | 0.0554 | 0.276 / 0.281 | 8.89 / 9.58 | < 1e-12 / < 1e-12 | 1e-05 / 1e-06 | 0.13 / 0.11 |

\* largest fluid speed in the noisy tuning rows expected above 0.386, the limit of Part VI's rule. Speed with noise = held states without noise + the rise of the largest speed by source noise (clock_noise2.py), scaled to the size of rule B. D = wave for unequal bits.

| set | clock expected to be chosen (largest d with a speed of at most 0.386 with noise) | wrong SUM expected in 1,024 slots, noise 1: without / with the factor | noise 2: without / with | wrong SUM, CARRY and OR together in 1,024 slots, with the factor: noise 1/4, 1/2, 1, 2 | the same if d is 10 % smaller |
|---|---|---|---|---|---|
| N, no contact | 0.120 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00, 0.00, 0.00, 0.00 | 0.00, 0.00, 0.00, 0.00 |
| D, no contact | 0.060 | 0.00 / 0.00 | 0.02 / 0.00 | 0.00, 0.00, 0.00, 0.00 | 0.00, 0.00, 0.00, 0.00 |
| N, 20 | 0.200 | 0.00 / 0.00 | 1.7 / 0.12 | 0.00, 0.00, 0.00, 0.24 | 0.00, 0.00, 0.00, 1.0 |
| N, 57.2 | 0.320 | 0.34 / 0.05 | 58 / 36 | 0.00, 0.00, 0.10, 71 | 0.00, 0.00, 0.52, 112 |
| N, 100 | 0.400 | 7.1 / 3.6 | 145 / 121 | 0.00, 0.00, 7.3, 241 | 0.00, 0.00, 17, 312 |
| N, 150 | 0.400 | 28 / 21 | 224 / 205 | 0.00, 0.02, 41, 411 | 0.00, 0.12, 71, 489 |
| N, 200 | 0.400 | 44 / 36 | 261 / 244 | 0.00, 0.13, 72, 489 | 0.00, 0.60, 113, 567 |
| N, 65, a = 0.5 | 0.400 | 0.00 / 0.00 | 3.9 / 0.60 | 0.00, 0.00, 0.00, 1.2 | 0.00, 0.00, 0.00, 3.7 |
| N, 150, a = 0.26 | 0.400 | 20 / 15 | 204 / 185 | 0.00, 0.00, 29, 370 | 0.00, 0.04, 53, 447 |
| D, 57.2 | 0.260 | 0.53 / 0.14 | 60 / 45 | 0.00, 0.00, 0.26, 89 | 0.00, 0.00, 1.1, 135 |
| D, 150 | 0.320 | 68 / 66 | 300 / 297 | 0.00, 1.2, 133, 596 | 0.00, 3.7, 188, 671 |
| D, 65, a = 0.5 | 0.260 | 0.63 / 0.35 | 72 / 61 | 0.00, 0.00, 0.69, 122 | 0.00, 0.00, 2.4, 175 |
| N, 57.2, rule A | 0.320 | 0.00 / 0.00 | 0.01 / 0.00 | 0.00, 0.00, 0.00, 0.00 | 0.00, 0.00, 0.00, 0.02 |
| N, 100, rule A | 0.400 | 0.00 / 0.00 | 0.01 / 0.00 | 0.00, 0.00, 0.00, 0.00 | 0.00, 0.00, 0.00, 0.03 |

**Check of the estimate** where Part VI has printed numbers (no contact, Table B10):

| no contact: design, clock | d of this estimate, without / with the factor | F of Part VI's codes (Table B10, density kept) | F over d (with) |
|---|---|---|---|
| N, 0.120 | 10.1 / 13.9 | 13.8 / 13.3 | 0.99 / 0.96 |
| N, 0.140 | 10.6 / 16.1 | 14.6 / 15.1 | 0.91 / 0.94 |
| D, 0.060 | 9.4 / 13.0 | 11.4 / 10.9 | 0.88 / 0.84 |

What the tables say:

- **Clocks.** I expect the rule to choose 0.200 at 20 ohm um, 0.320 at 57.2, and the last clock of the list in all other sets with a contact: 0.400 at 65 (a = 0.5), 100, 150 and 200 without drift; with drift 0.260 at 57.2 and at 65 (a = 0.5), and 0.320 at 150.
  At 57.2 ohm um without drift the clock 0.400 is out because of the fluid speed (0.411 without noise). Without a contact 0.140 lies at the limit (0.387 without noise, 0.398 with it), so I expect 0.120 there.
- **Which sets work at noise 1.** No wrong output is expected without a contact, at 20 ohm um, at 65 with a = 0.5 without drift, and with rule A. At 57.2 (N and D) and at 65 with a = 0.5 (D) it can go either way: 0.1 to 2.4 wrong outputs in 1,024 slots. All sets from 100 ohm um on fail.
- **Half and a quarter of the noise** (cells 2.7 and 11 um wide). At half I expect none or few: 1 to 4 for D at 150 ohm um, 0.1 to 0.6 for N at 200, 0.02 to 0.1 for N at 150. At a quarter none anywhere.
- **What the factor of R5 does.** It matters where errors are rare. At 57.2 ohm um and the clock 0.320 the codes should have a wrong SUM in 5e-5 of the slots, and a real cell 0.69 um wide in 3e-4. From 100 ohm um on the two differ by less than a factor of 2.
- **Width for one wrong SUM in 10,000 slots**, with the full thermal noise, at the expected clocks: 0.3 um at 20 ohm um, 0.8 at 57.2, 0.3 at 65 with a = 0.5, 1.5 at 100, 2.0 at 150 with a = 0.26, 2.4 at 150 and 2.9 at 200. With drift 0.9 at 57.2, 0.9 at 65 with a = 0.5 and 3.7 at 150.
- **How far to trust it.** Rare errors depend strongly on the size of the wave. A distance d that is 10 % smaller makes a wrong output five times as likely at 57.2 ohm um, and 1.7 times as likely at 150. Without a contact the codes' own F lies 1 to 16 % below my d.
  So I expect the counts between the two last columns of the second table.

**If the clock were one voltage on the top gate** (beyond the brief; predictions_voltage.py). The wave is taken from held_swing.py. The noise is taken as the same, which is inferred, not run.

| set, clock | wave for unequal bits: one voltage over Part VI's clock | d: Part VI's clock / one voltage | wrong SUM expected in 1,024 slots at noise 1, with the factor: Part VI's clock / one voltage |
|---|---|---|---|
| N, 57.2, 0.320 | 0.86 | 3.98 / 3.43 | 0.05 / 0.47 |
| N, 100, 0.400 | 0.65 | 2.83 / 1.83 | 3.6 / 52 |
| N, 150, 0.400 | 0.49 | 2.22 / 1.09 | 21 / 212 |
| N, 200, 0.400 | 0.41 | 1.99 / 0.82 | 36 / 316 |
| N, 65, a = 0.5, 0.400 | 0.92 | 6.76 / 6.20 | 0.00 / 0.00 |
| N, 150, a = 0.26, 0.400 | 0.63 | 2.35 / 1.48 | 15 / 108 |
| D, 57.2, 0.260 | 0.93 | 3.79 / 3.53 | 0.14 / 0.37 |
| D, 150, 0.320 | 0.62 | 1.71 / 1.05 | 66 / 221 |
| D, 65, a = 0.5, 0.260 | 0.99 | 3.51 / 3.46 | 0.35 / 0.41 |

With one R the half adder would be much worse from 100 ohm um on. With a = 0.5 little would change.

## Tests

| test | result | numbers |
|---|---|---|
| copy of lin_cell.py against lin_ref.json (copies_check.py) | passed | 135 answers, largest distance 1.1e-16 |
| copy of third_fast.py against held_ref.json (copies_check.py) | passed | nine states, both designs, forms density, pressure and R_rest: density form within 6e-16, pressure form within 2.8e-13 |
| copy of third_fast.py with my additions, random forces and source noise (copies_check_noise.py) | passed | equal to this morning's program bit for bit; two states with common random numbers get the same noise within 1.5e-16 |
| R1, own program in two ways against noise_sizes.json | passed | 20 sets, largest distance 0.02 % |
| lin_swing.py (free profile of the clock) against lin_cell.py | passed | same swing at every point 3.6e-12; source end only 3.7e-12 |
| second program (Runge-Kutta) against lin_swing.py for both feeds (r4_second.py) | passed | single answers within 7e-9 |
| first row of the chain against the physics check (r4_chain.py) | passed | 3.530; 0.306, 0.164, 0.109, 0.083; 10.5 and 4.8 degrees |
| table program of the kinetic cell against the chain (kin_gate_tables.py) | passed after a correction | the first version left out the gate's swing at the drain; found at once because its numbers did not repeat the chain |
| kin_gate.py: feed on the contact against the physics check's program | passed | 6e-16 |
| kin_gate.py: one constant gate potential must act like the lead | passed | 3e-13 |
| kin_gate.py: finer grid and more angles | passed | the same in five digits |
| kin_gate.py: very frequent collisions, no contact, against the line | weak | sizes 0.97 (bit 0) and 0.89 to 0.90 (bit 1), the same for every feed; the physics check found the same numbers for its feed |
| kin_gate.py: the same with a perfect contact | weak | single answers within 3 %, wave for unequal bits 7 to 9 % smaller than in the line |
| parts of the answer put together against the form 'one gate voltage' (r4_pushes.py) | passed | within 0.5 % (the step of the density is 10 nm wide, so the parts are not exactly the same) |
| held states against the linear solution at the clock 0.060 (held2_tables.py) | passed | wave for unequal bits -1.9 to +1.1 %, 22 cases |
| held states against this morning's rows with the law a = 0.5 at 57.2 | passed | 13 states within 3.7e-5 |
| 400 against 200 cells | passed | wave for unequal bits within 0.7 % (four states) |
| R5: state N, 57.2, 0.320 again, against this morning | passed | rule B over thermal noise 0.840 +- 0.008 against 0.82 +- 0.03 |
| R5: state D, 57.2, 0.200 again, against this morning | passed | 0.932 +- 0.008 against 0.94 +- 0.07 |
| R5: lost copies | passed | none of 704 in each of the two runs |
| R5: clock off, thermal noise against the linear value | passed without drift, weak with drift | N 1.011 to 1.021 of it, D 1.054 and 1.063, scatter 0.02. With drift about 3 % of it is the read (this morning's table) |
| R5: clock off, source noise against the linear mean over all seeds | failed, cause found | 1.038 to 1.074 of it, scatter 0.011 to 0.016. Cause: my seeds (next row) |
| R5: the same against the linear cell with the same seeds (clock_noise2_seeds.py) | passed | 1.002 to 1.014; phasor by phasor the rest is 0.1 to 1.2 % |
| held states with one gate voltage at the clock 0.020 against the linear solution (held_swing_test.py) | passed without drift, weak with drift | N +1.1 to +3.5 %. D -3.7 to -0.6 % for Part VI's clock, -12.6 to +2.4 % for one voltage; the largest errors are where the wave is smallest (100 grid cells) |
| R6: formula against pairs of the noisy phasors of R5 (predictions_test.py) | passed | chance of a wrong SUM, pairs / formula: 7.6e-3 / 7.8e-3 (N, 100), 3.4e-2 / 3.4e-2 (N, 150), 5.7e-2 / 5.6e-2 (N, 200), 4.4e-3 / 4.7e-3 (D, 57.2, 0.200), 8.6e-2 / 8.7e-2 (D, 150), 2.0e-3 / 2.0e-3 (D, 65, a = 0.5). Below 1e-3 the pairs are too few to say anything. (Mean of three read ends and these 16 copies, so not the numbers of the table in R6.) |
| R6: estimate against Part VI's printed F without a contact | weak | the codes' F is 0.84 to 0.99 of my d |
| Part VI's package against package_before.sha256 (package_check.py) | passed | 13:23:29: 601 files in the list, 601 in the package; changed 0, missing 0, new 0. The same at 12:28:36 and 13:20:50. Of my programs only this one reads the package |

## What I would change in the plan, and why

1. **One more form of the clock in the two codes:** one voltage on the top gate. The third program has run it on held states (held_swing.py, R3(b)). The plan does not ask the two codes for it. I would run it in both codes on held states at 57.2 and 150 ohm um, with one R and with a = 0.5, and with noise for one set: N at 150 ohm um with one R.
   In the codes only h_ref changes: its swing at a point is multiplied by (C_t/C) / (m K) of that point, over the same at density 1 over an S gate. Reason: with one R the wave for unequal bits at 150 ohm um is 2.0 times smaller in this form, with a small and with a strong clock.
   The wrong SUMs in 1,024 slots would go from about 21 to about 210 (last table of R6, inferred). With a = 0.5 the wave is 1.1 to 1.2 times smaller.
2. **Point 3 of the plan's additions** says that the physics check expects a change of the opposite sign from 100 ohm um on. That holds only for a clock on the source contact that asks for the same swing of the density for both bits. The result should not present it as an open conflict between a kinetic calculation and the codes.
3. **Rule B** keeps the thermal noise at rest, not with the clock on. To keep it with the clock on, the size of each set would have to be divided by the factor of R5 at the chosen clock. The plan's way (the factor next to every count, and rows with twice the noise) covers this, so I would not run anything again.

## Not done

- Of R1 to R6 nothing is left out.
- Taken from elsewhere, not run (R6): the growth of the source noise at 150 ohm um with a = 0.26 (taken from 150 with one R); without a contact and with drift the factor of this morning (0.060); at the other tuning clocks the curve g = 1/(1 + c clock^2) through the measured ones.
- Inferred, not run: that the state of level +0.40 at 65 ohm um has no threshold between 0.80 of the Fermi velocity and the Fermi velocity.
- The noise at the drift J = 0.123 was not computed. R3(c) gives gains of the wave, not of its distance from the noise.
- The kinetic cell is linear, without drift and without noise. What a strong clock does in it is not known.
- One gate voltage was not run with noise.
- The predictions are not compared with any count. I have seen none.

## Rule breaks

- **Rule 5 (at most two heavy processor jobs at the same time): broken once, for about 3.5 minutes (12:10:33 to 12:13:58).** I started r3_tables.py as a light job. It took longer than two minutes and went on in the background beside copies_check.py and held2.py. I stopped it (my own processes) and split the program in two.
- **Rule 7 (a command longer than two minutes is started in the background): two jobs that I took for short ones** (r3_tables.py and copies_check_noise.py) ran into the two minutes in the foreground and went on in the background by themselves.
- **The four closed folders (first2, second2, recount_first, recount_second):** I opened no file in them. But I saw names. At 12:18 I listed the running programs to see how busy the PC was, and the command lines showed the names of programs of the other subagents. I saw no contents and no results, and I did not list command lines again.
  A listing of the folder contact showed the names of the folders themselves.
- Not a break as I read rule 5, but to be known: short jobs of mine with one or two threads (at most 70 s) ran several times beside my two heavy jobs (r3_more_drift.py, r3_threshold65.py, r4_pushes.py, the table programs).
- Nothing was written outside this folder. No network, no git, no graphics processor.

## Files (all in this folder)

- held2_ref.json: 12:49:00, SHA-256 7ba1163133d4531203bfa43bc1bc260e912a92aa52058d37b1456e3442e505ee
- clock_noise2.json: 13:19:58, SHA-256 3fef5c4259963a09abd439fa0239c233f34198653722599ad4e6d56b9292acae
- predictions.json: 13:16:27, SHA-256 bbbeecf8513f56f603f2261c62ab42d4535ede87ead29db567f15a61e5480c5d
- r3_tables.json: 12:14:24, SHA-256 f70640ab6af2aacc93c0dcd958875c57878f84c480c158f532328ed6041eab0d
- r3_drift.json: 12:34:32, SHA-256 8e64e005f23adcff7b232fa7abff5c49d447ba04efb0b5d2d6592737e5c05d96
- kin_gate.json: 12:33:54, SHA-256 fc68ec01e42bb924de9e8b386bb1b91429000f4ea10c975670c9bfa58e53f46e
- r4_chain.json: 12:09:50, SHA-256 50e09700603a2f3c6395f4484f4495250f5b3383533d1f454edf0a1a25212ba8
- r4_pushes.json: 12:45:18, SHA-256 4477a22cb2e326eccaf4b29c94e9a9cf664808856b781318028a2eecf3cae4c6
- noise_check.json: 12:04:42, SHA-256 049ec098a345fb9f7bf8e4b41cbfd06e44e5cf75a689cfb5b1a874b4f3860b94
- held_swing_N.json: 13:06:14, SHA-256 c70f2e570fa2bc81497eae89281738537d0a00b3c885328e8f4a300a41600423
- held_swing_D.json: 13:15:14, SHA-256 0c6b1b57096a0738a5c65c482e355542340725460ed07f31219aeebba09d0253
- predictions_voltage.json: 13:19:24, SHA-256 2b1e1f85901fc2cd36d13632d915dce1152c27a05ae7a06689b578cfe5b0ec78
- Programs: noise_check.py; lin_swing.py; r4_chain.py, r4_pushes.py, r4_geometry.py, r4_second.py, r4_step.py, r4_swing_drift.py, kin_gate.py, kin_gate_tables.py; r3_tables.py, r3_drift.py, r3_threshold65.py, r3_more_drift.py; held2.py, held2_tables.py; third_swing.py, held_swing.py, held_swing_test.py;
  clock_noise2.py, clock_noise2_sum.py, clock_noise2_seeds.py, clock_noise2_blocks.py, clock_noise2_blocks2.py; predictions.py, predictions_test.py, predictions_voltage.py; copies_check.py, copies_check_noise.py; package_check.py; report_tables.py, report_words.py, report_parts.py. Each has its output beside it (.log, .json, .md, .npz).
- Copies of this morning's programs: share.py, lin_cell.py, third.py, noise_fdt.py, noise_drift.py (unchanged), third_fast.py (three additions; the old functions are not touched). phys\ holds unchanged copies of seven programs of the physics check.
- notes.md: working notes with times.
