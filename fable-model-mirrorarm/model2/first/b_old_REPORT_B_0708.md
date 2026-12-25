# Lane A, stage B: Part VI's published cell, Part V's pumped cell and the closed pumped cells in Part VI's first code

Part VII, model work, round 2. Written by the subagent of stage B (Claude Opus 5.6) on 24 December 2026.
Everything here is a result of the cell model in one code (MacCormack scheme, graphics processor). Nothing was built or measured. Nothing is published.

**Fifth form, 07:05 JST.** B1, B2 and B3 are done as the plan asks. Extra checks are still running; places that wait for them say so.

Words used here: **law M** = the model's law of motion of Parts I to VI (mass of the rest density). **Law G** = graphene's own law (plan, 1.1). **R** = resistance of the contact in the path of the wave, in ohm um. Speeds are in model units; the ceiling is 0.429. Rates are natural logarithms of the growth per ps; a negative rate is a decay. "Gain of one slot" = output per input of a weak odd 1-THz wave after one slot from rest, best and worst phase of the input. JST = clock of this PC.

## 1. Part VI's published cell (B1)

Design N: no drift, clock 0.120. Design D: drift 0.05975, clock 0.060. Ideal source end, density kept, 0.85 ps, stack 5/5/5, noise scale 1, 64 test pairs = 1,024 slots per output.

| design and source of the row | sizes, bit 0 and 1 | angle | **wave for unequal bits** | margin | **F** of SUM / CARRY / OR | **wrong** of 1,024 | rows lost | speed, no noise / noise |
|---|---|---|---|---|---|---|---|---|
| N, Part VI, Table 5 (law M, its own ends and noise) | 0.468, 0.497 | 33 | 0.278 | 0.139 | 14.0 / 13.9 (8 pairs) | 0 of 128 | - | 0.346 |
| N, contact test (law M, ends right, Part VI's noise) | 0.4705, 0.5014 | 33.2 | 0.2794 | 0.1397 | 13.09 / 13.34 / 13.34 | 0 / 0 / 0 | 0 | 0.346 / 0.363 |
| **P6N-M** (law M, plan's section 1) | 0.4706, 0.5007 | 33.4 | **0.2805** | 0.1402 | **10.60 / 10.80 / 10.80** | **0 / 0 / 0** | 0 | 0.346 / 0.427 |
| **P6N-G** (law G) | 0.4910, 0.5515 | 36.6 | **0.3320** | 0.1659 | **13.42 / 13.51 / 13.52** | **0 / 0 / 0** (1,008 read) | **1** | 0.338 / 0.429 |
| D, Part VI, Tables 5 and B10 (law M) | 0.426, 0.352 | 60 | 0.396 | 0.198 | 12.0 / 11.5 (8 pairs) | 0 of 320 | - | 0.369 / 0.377 (tuning, test rows) |
| D, contact test (law M, ends right, Part VI's noise) | 0.4278, 0.3570 | 60.2 | 0.3981 | 0.1989 | 12.02 / 12.46 / 12.45 | 0 / 0 / 0 | 0 | 0.361 / 0.382 |
| **P6D-M** (law M) | 0.4285, 0.3574 | 60.2 | **0.3986** | 0.1992 | **11.11 / 10.93 / 10.93** | **0 / 0 / 0** | 0 | 0.362 / 0.421 |
| **P6D-G** (law G) | 0.3664, 0.3356 | 54.9 | **0.3250** | 0.1623 | **10.24 / 9.68 / 9.67** | **0 / 0 / 0** | 0 | 0.287 / 0.333 |

- Under law G both published designs still give no wrong output in the slots that were read. Without the drift the wave between the bits is 18 % larger than under law M, with the drift it is 18 % smaller.
- By the letter of the plan's 1.6 the sets P6N-M, P6D-M and P6D-G work and **P6N-G does not, because one of its 128 rows was lost**. The cause is physical in the model, not the time step: the noise pushes the fluid that flows out through the source end over the speed at which small waves can no longer run back into that end (0.368 here, 0.86 of the ceiling; section 7). The end then loses its hold on the density.
- P6D-M is not admissible by the rule of 0.36 (0.3616 without noise), as Part VI's design D was not (0.3609).

**Held states under law G with 150 ohm um in the path of the wave** (`b_held.json`, third slot, read end 42.864):

| design | R | sizes, bit 0 and 1 | angle | wave for unequal bits | speed | lowest density |
|---|---|---|---|---|---|---|
| N, 0.120 | 0 | 0.4908, 0.5512 | 36.6 | 0.3318 | 0.338 | 0.474 |
| N, 0.120 | **150** | 0.1576, 0.1451 | 1.0 | **0.0128** | 0.058 | 0.761 |
| D, 0.060 | 0 | 0.3664, 0.3355 | 54.8 | 0.3240 | 0.287 | 0.626 |
| D, 0.060 | **150** | 0.0786, 0.0717 | 0.7 | **0.0070** | 0.103 | 0.780 |

With a real contact of 150 ohm um in the path of the wave 4 % (N) and 2 % (D) of the wave between the bits are left. Under law M it is the same (0.0127 and 0.0067).

## 2. Part V's pumped cell (B2): the onsets

Stack 2/2/2, 2-THz pump in form P on the two S gates in antiphase. "Density kept" is the contact law of this study: h + Z (q - J)/(m K) = h_s at all times, and no stress while fluid flows in. "Both" is the control form of Part V's package: contact law and no stress at all times.

| law | friction | R | **onset p, density kept** (speed) | onset p, both (speed) | onset p on 160 cells: density kept; both | in words |
|---|---|---|---|---|---|---|
| M | 0.85 ps | 0 | **0.1425** (0.115) | 0.1453 (0.117) | 0.1417 to 0.1431; 0.1461 | |
| M | 0.85 ps | 20 | **0.282** (0.265) | 0.282 (0.264) | 0.275 to 0.277; 0.277 to 0.279 | onset below the ceiling |
| M | 0.85 ps | 57.2 | **none** | none | none | decays with -1.3 per ps or faster up to p 0.36 |
| M | 0.85 ps | 150 | **none** | none | none | decays with -1.4 per ps or faster up to p 0.36 |
| G | 0.85 ps | 0 | **0.269** (0.214) | 0.273 (0.212) | 0.273; 0.276 | |
| G | 0.85 ps | 20 | **none** | none | none | best -0.07 per ps at p 0.43; no pumped state above p 0.44 |
| G | 0.85 ps | 57.2 | **none** | none | none | -1.6 per ps or faster up to p 0.36 |
| G | 0.85 ps | 150 | **none** | none | none | -1.9 per ps or faster up to p 0.36 |
| M | 0.40 ps | 0 | **0.254** (0.202) | 0.258 (0.204) | 0.257; 0.261 | |
| G | 0.40 ps | 0 | none up to p 0.36; **0.39** when the pump goes on | none up to 0.36; 0.40 | | -0.22 per ps at p 0.36 |

(80 cells, 400 steps per half period, 10-nm edge of the stiffness: `b_B2.json`, `b_onset.json`, above 0.36 `b_beyond.json`; 160 cells: `b_grid2.json`.)

- **The known case passed.** With Part V's own way of measuring, sharp edge, 159 cells: both 0.1465 (package 0.1463), pressure kept 0.1462 (0.1463), density kept 0.1424 (0.1425). The known 0.1463 of the brief belongs to the forms "both" and "pressure", not to "density kept".
- Under law G the onset needs 1.9 times the pump and 1.9 times the speed of law M.
- With the smallest resistance that a contact can have, 57.2 ohm um, there is no onset under either law, nor with 150.
- The whole table of rates stands in section 8.

## 3. The closed pumped cells (B3)

Growth rate per ps of a small odd 1-THz wave on the pumped state (largest speed of that state without the wave), and gain of one slot with an input of 0.01.

| cell | quantity | scale of the voltages | **law M, this code** | law M, checker of round 1 | **law G, this code** |
|---|---|---|---|---|---|
| run B | rate | 0 | -0.668 | -0.67 | -0.668 |
| run B | rate | 0.9 | **-0.136** (0.300) | -0.11 to -0.13 (0.305) | **-0.668** (0.215) |
| run B | rate | 1.0 | **-0.099** (0.342) | -0.07 to -0.08 (0.359) | **-0.669** (0.235) |
| run B | gain of one slot, best / worst | 0 | 1.37 / 1.37 | 1.37 | 1.37 / 1.37 |
| run B | gain | 0.9 | **4.39** / 0.64 | 4.66 | **2.02** / 0.91 |
| run B | gain | 1.0 | **4.90** / 0.59 | 5.30; second program 5.15 | **2.08** / 0.87 |
| cell W | rate | 0.85 | -0.060 (0.319) | -0.049 (0.316) | -0.435 (0.211) |
| cell W | rate | 0.90 | -0.020 (0.348) | +0.003 (0.337) | -0.419 (0.223) |
| cell W | rate | 0.95 | **+0.018** (0.366) | +0.048 (0.359) | -0.403 (0.235) |
| cell W | rate | 1.0 | **+0.054** (0.384) | +0.088 (0.376) | **-0.388** (0.248) |
| cell W | gain | 0 | 2.04 / 2.04 | 2.04 | 2.04 / 2.04 |
| cell W | gain | 0.8 | **8.03** / 0.97 | 8.18 | **3.28** / 1.45 |
| cell W | gain | 0.9 | **10.60** / 0.89 | 11.24 | **3.55** / 1.37 |

The cell of `..\gain\cells_law_G.json` (status READY; made for law G by lane D):

| cell | quantity | scale | **law G, this code** | law G, lane D | law M, this code |
|---|---|---|---|---|---|
| without load (`law_G_closed`) | rate | 0; 1.0 | -0.681; **-0.467** (0.266) | -0.68; -0.430 and -0.459 | -0.681; -0.443 (0.321) |
| | gain, input 0.002 as in lane D | 0; 0.8; 0.9; 1.0 | 3.47; 5.25; 6.20; **8.27** | 3.47; 5.25; 6.18; 8.3 | 3.47; 9.31; 9.12; 9.13 |
| | gain, input 0.01 as in the plan | 0; 0.8; 0.9; 1.0 | 3.47; 5.30; 6.42; **7.93** | - | 3.47; 8.60; 9.05; 8.91 |
| with its load (`law_G_loaded`) | rate | 0; 0.9; 1.0; 1.05 | -0.899; -0.317; -0.279; -0.314 | - | -0.899; -0.154; -0.147; -0.183 |
| | gain into the next gate, input 0.002 | 0; 0.9; 1.0; 1.05 | 0.81; 3.15; **3.48**; 3.21 | 0.80; 2.26; 3.0; 3.08 (second program 0.79; 2.08; 2.83; 3.07) | 0.81; 5.09; 5.09; 4.53 |

- Under law G the pump of run B's cell does nothing for the wave: the decay is that of the cell without a pump. The gain of one slot is 2.1 and not 4.9.
- Under law M cell W passes the onset between 0.90 and 0.95 of its voltages at a speed of 0.35 to 0.37, below the ceiling. Under law G it decays with -0.39 per ps at full voltages.
- The cell made for law G has no onset, but it amplifies a weak wave 7.9 to 8.3 times in one slot under law G, where 3.5 come without a pump.
- Under law M this code's rates are 0.014 to 0.024 per ps lower than the checker's, and its gains 2 to 6 % lower. The reason is a front in the pumped state that no grid resolves (section 9). So the rates at x 0.9 and 1.0 under law M are known to about 0.05 per ps, not better.

## 4. What was taken over and what was built

Taken over from stage A, unchanged: `cell3.py` (cell, edges, laws, contact, noise), `card3.py` and `sim3.py` (graphics processor and processor), `rows3.py` (read, counts), `pump3.py` (2-THz voltages, a first way to a rate). I read them and repeated stage A's test T3: wave of design D 0.3988 (law M) and 0.3240 (law G), as stage A has it.

What stage A's build lacked and is built in files that start with `b_`:

- **The control form of the source end** ("both") and a change between inflow and outflow that is spread over a small range of speed (`b_card.py`).
- **A pumped state without a 1-THz wave**, also above the onset, and the matrix of one pump period about it (`b_card.py`; drivers `b_pump.py` for B2, `b_closed.py` for B3).
- **B1's rows** (`b_rows.py`), in stage A's layout.
- **The wire of `law_G_loaded`**: a capacitor of X = 0.2408 behind 57.2 ohm um at each end of the sheet (`b_load.py`).
- **A second program of another kind** for a check of B2 and B3 (`b_indep.py`, `b_indep2.py`: staggered grid, central differences, Runge-Kutta of fourth order, the small wave carried as an imaginary part of 1e-30, weak filter against ripples from cell to cell). It shares only the numbers of the cells with the code of this lane. The tables above do not use it.

## 5. How a growth rate is measured, and over which periods

1. **The pumped state without a 1-THz wave.** From rest the pump is switched on over 6 time units. After that the state is replaced 40 times by the mean of itself and the state half a carrier period (0.5 ps) later. A 1-THz wave changes its sign in that time, so it drops out. Newton steps then bring the state to one that repeats itself after 0.5 ps within 1e-10. The largest speed in the tables is that of this state, over one carrier period, every node and time step.
2. **The matrix of one pump period.** Every number of the state is changed by +-1e-6, one at a time, and followed over 0.5 ps. The eigenvalues of the matrix are the growths of all small disturbances. The rate in the tables is that of the least damped one: ln|eigenvalue| / 0.5 ps.
3. **The phasors.** A small wave (1e-6 x sin(pi x / 2 L)) is followed on the pumped state for 40 carrier periods, and the phasor Z of y at 1 THz is stored for every period. The rate is the slope of ln|Z| against the time **over the carrier periods 20 to 39**. Where the wave is not in step with the pump, |Z| swings; then two powers per period are fitted to the periods 0 to 19 of a start with the matrix's own wave.
4. **A run from rest beside it**: pump switched on over 6 units, start wave 0.002, 79 carrier periods. It shows how large the wave grows and whether the row is lost.

All phasors are stored (`ROWS_B.md` says where). In B2 matrix and phasors agree within 0.0004 per ps in 162 of the 180 rows by the slope and within 0.000003 in 17 more by the two powers; in one row (law M, 150 ohm um, p 0.36) two disturbances lie so close together (-4.600 and -4.627) that the fit is 0.026 off.

The small waves of B2 use a change of the source condition that is spread over speeds of -0.01 to +0.01. With the sharp change the program does not follow a very small wave rightly at the moment when the flow turns (Part V's package says the same of its own runs). The runs from rest use the sharp change.

## 6. Tests

| test | result | passed |
|---|---|---|
| Stage A's test T3 repeated | wave of design D 0.3988 and 0.3240, as stage A | yes |
| B-T1: graphics card against processor with the new source ends, both laws, R 0 and 57.2, ten carrier periods (`b_test.json`) | largest difference 1.7e-15 | yes |
| B-T2: changed program against stage A's, density kept | difference 0 | yes |
| B-T3: matrix against stage A's way to a rate, run B's cell | -0.6684, -0.1361, -0.0985 by both | yes |
| One uniform stretch without a pump | -0.8586 per ps; linear theory -0.8585 | yes |
| **Known onset, 0.1463** (`b_known.json`): Part V's way of measuring (pump at full depth from t = 0, start wave 0.002, slope over the carrier periods 49 to 76), sharp edge, 80 / 99 / 159 cells | both 0.1455 / 0.1460 / 0.1465 (package - / 0.1458 / 0.1463); pressure kept 0.1452 / 0.1457 / 0.1462 (- / 0.1457 / 0.1463); density kept 0.1409 / 0.1418 / 0.1424 (- / 0.1416 / 0.1425) | yes, within 0.0002 |
| B1, noise-free, sharp edge, law M, against the contact test | N 0.4705, 0.5014, 33.2, 0.2794, speed 0.346; D 0.4278, 0.3570, 60.2, 0.3981, 0.3609: equal to four digits | yes |
| 150 ohm um in the path, D, against the contact test and the design subagent | law M 0.0067, -0.7 degrees (0.0067, -0.7); law G 0.0070, 0.7 degrees (0.007, 0.9) | yes |
| Pumped states of the Newton steps against runs of 80 periods from rest (`b_charge.json`) | largest difference of the density 0.00012; the charge within 0.000006 | yes |
| Free waves of the closed cells against the linear equations (`b_free.json`) | run B -0.6684 against -0.6683, sharp edge -0.6691 (checker's exact value -0.6691); cell W -0.750 against -0.7497 | yes |
| The wire of the loaded cell, without a pump, against a linear calculation (`b_linload.json`) | answer 0.8065 at -53.64 degrees against 0.8067 at -53.69; decay -0.8993 against -0.9004 per ps | yes |
| The law G cell without load against lane D | gains within 0.5 % | yes |
| **Run B's cell and cell W with the pump, law M, against the checker's numbers for the 10-nm edge** | rates 0.014 to 0.036 per ps lower, gains 2 to 7 % lower | **no**; reason in section 9 |
| **The loaded cell with the pump against lane D** | gains 40 to 50 % higher at 0.9, 16 to 23 % at 1.0, 4 % at 1.05 | **no**; not explained |

## 7. Details of B1

**Noise-free, one change of the model at a time** (`b_rows\bridge_B1.json`; wave for unequal bits):

| design | law M, sharp edge (= contact test) | 10-nm edge | 198 cells | law G, 10-nm edge | law G, 198 cells |
|---|---|---|---|---|---|
| N | 0.2794 | 0.2805 | 0.2793 | 0.3320 | 0.3305 |
| D | 0.3981 | 0.3986 | 0.3955 | 0.3238 (D's read end 42.864) | 0.3211 |

- The new read of 1.5 and Part VI's y differ by less than 0.00002 at the read ends used, at most by 0.005 at any read end.
- F of the 8 tuning pairs (SUM / CARRY / OR): P6N-M 10.80 / 11.57 / 11.57; P6N-G 12.84 / 13.12 / 13.12; P6D-M 11.15 / 11.33 / 11.32; P6D-G 9.25 / 9.78 / 9.77.
- Lowest right decision of the test rows (1 = as without noise, 0 = threshold): 0.654 / 0.703 / 0.753; 0.772 / 0.746 / 0.779; 0.676 / 0.636 / 0.711; 0.635 / 0.689 / 0.722.
- Lowest density without noise 0.518, 0.474, 0.600, 0.626; with noise 0.427, 0.095, 0.513, 0.549.
- Part VI's noise gave F 13.1 to 13.3 (N) and 12.0 to 12.5 (D) in the contact test under law M; the noise of the plan's 1.4 gives 10.6 to 10.8 and 10.9 to 11.1.

**Twice the cells and half the time step** (F of the test rows; no wrong output anywhere):

| set | cells, steps per half period | wave | F of SUM / CARRY / OR | rows lost of 128 | slots read |
|---|---|---|---|---|---|
| P6N-M | 198, 800 | 0.2793 | 10.54 / 10.85 / 10.85 | 0 | 1,024 |
| P6N-G | 99, 800, same noise as in the table | 0.3322 | 13.40 / 13.46 / 13.47 | 0 | 1,024 |
| P6N-G | 198, 800 | 0.3303 | 13.67 / 13.68 / 13.68 | **1** | 1,023 |
| P6N-G | 198, 1600, same noise as the row above | 0.3303 | 13.66 / 13.64 / 13.64 | **2** | 1,007 |
| P6D-M | 198, 800 | 0.3955 | 10.59 / 10.96 / 10.96 | 0 | 1,024 |
| P6D-G | 198, 800 | 0.3222 | 9.91 / 10.55 / 10.53 | 0 | 1,024 |

**Why rows of P6N-G are lost** (`b_lost3.json`, processor; five rows followed step by step). An end that keeps the density can act on the sheet only through waves that run from the end into the sheet. When the fluid leaves through that end faster than those waves, it has no hold any more. Under law G (without the viscous stress) this happens at

    1 - 2 y = 2 sqrt(h) (E_s / v_F^2) y^(5/4),      y = 1 - (u / v_F)^2 .

At the source end of the published cell that is u = 0.368 to 0.372 for bit 0 and 0.375 to 0.377 for bit 1, 0.86 to 0.88 of the ceiling. (Checked with the wave speeds of the equations: the one that runs inwards is zero there within 1e-11.) Under law M the same end reaches it only at 0.54 or more.

| row | cells, steps | outflow at the source end passes 0.368 | row lost |
|---|---|---|---|
| B_n1_14 | 99, 400 | at t = 160.784 | at 161.017 |
| the same | 99, 800 | never (at most 0.995 of it) | no |
| B_fn1_36 | 198, 800 | at 1098.807 | at 1098.969 |
| A_fn1_39 | 198, 1600 | about 233.48 | at 233.515 |
| the same | 198, 800 | never (at most 0.998 of it) | no |

After that the density of the next node falls from 0.70 to 0.3 within 0.2 units. Without noise the outflow is at most 0.338, that is 0.92 of the critical speed. So this design stands close to a limit that the rule "speed at most 0.36" just misses, and the noise of the plan pushes about one row in a hundred over it. My first explanation, the time step, was wrong; the notes keep it with the correction.

## 8. Details of B2

**Rate per ps of the least damped small disturbance (largest speed of the pumped state), density kept**, 80 cells, 400 steps, 10-nm edge (`b_B2.json`):

| law, ps, R | p 0 | 0.10 | 0.13 | 0.16 | 0.20 | 0.24 | 0.28 | 0.32 | 0.36 |
|---|---|---|---|---|---|---|---|---|---|
| M 0.85, 0 | -0.858 | -0.267 (0.081) | -0.082 (0.105) | +0.108 (0.129) | +0.363 (0.163) | +0.597 (0.196) * | +0.818 (0.234) * | +1.163 (0.270) * | +1.107 (0.329) ** |
| M 0.85, 20 | -1.878 | -1.187 | -0.963 | -0.737 | -0.465 | -0.228 (0.207) | -0.014 (0.261) | +0.259 (0.319) | +0.360 (0.367) * |
| M 0.85, 57.2 | -4.573 | -3.201 | -3.070 | -2.959 | -2.879 | -2.172 (0.253) | -2.321 | -2.836 | -1.327 (0.356) |
| M 0.85, 150 | -2.261 | -2.304 | -2.327 | -2.360 | -1.368 | -4.200 | -4.329 | -4.444 | -4.601 (0.358) |
| M 0.40, 0 | -1.549 | -0.936 | -0.750 | -0.567 | -0.315 | -0.079 (0.190) | +0.141 (0.224) | +0.415 | +0.516 (0.318) * |
| G 0.85, 0 | -0.858 | -0.589 | -0.501 | -0.404 | -0.270 | -0.124 (0.191) | +0.052 (0.222) | +0.272 (0.253) | +0.547 (0.283) |
| G 0.85, 20 | -1.878 | -1.580 | -1.477 | -1.374 | -1.214 | -1.016 | -0.770 | -0.485 (0.261) | -0.287 (0.293) |
| G 0.85, 57.2 | -4.573 | -4.101 | -3.824 | -3.528 | -3.055 | -3.055 | -2.925 | -2.873 | -1.572 (0.337) |
| G 0.85, 150 | -2.261 | -2.284 | -2.317 | -2.315 | -2.332 | -2.383 | -2.411 | -2.439 | -1.938 (0.378) |
| G 0.40, 0 | -1.549 | -1.251 | -1.179 | -1.088 | -0.966 | -0.829 | -0.662 | -0.461 | -0.220 (0.277) |

\* The pumped state stays below 0.429, but the wave that grows on it from 0.002 passes 0.429 within 79 carrier periods (0.442, 0.481, 0.523 at p 0.24, 0.28, 0.32; 0.441 with 20 ohm um; 0.463 at 0.40 ps). \*\* The run with the growing wave is lost at t = 24.8. No other row passes 0.429 or is lost. Under law G the grown wave stays at 0.381 or below. All speeds are in `stageB_first.json`.

At 150 ohm um the least damped disturbance is a relaxation without oscillation; the waves near 1 THz decay there with -4.5 per ps or faster.

**The control form ("both")**, rates at the same pumps: M 0.85, 0: -0.858, -0.292, -0.100, +0.096, +0.353, +0.585, +0.804, +1.126, +1.135. M 0.85, 20: -1.879, -1.198, -0.966, -0.741, -0.471, -0.236, -0.014, +0.247, +0.354. M 0.40, 0: -1.549, -0.963, -0.773, -0.581, -0.330, -0.097, +0.122, +0.374, +0.497. G 0.85, 0: -0.858, -0.609, -0.521, -0.429, -0.296, -0.144, +0.034, +0.251, +0.518. G 0.85, 20: at best -0.293, G 0.40: at best -0.261, both at p 0.36. 57.2 and 150: no growth (all in `stageB_first.json`).

**Pumps above 0.36** (`b_beyond.json`; the pumped state is followed upward in steps of 0.01 until it can no longer be found):

| row | density kept | both |
|---|---|---|
| G 0.40, 0 | onset 0.391 (speed 0.30); state followed to p 0.46 (0.355) | 0.400 (0.29); to 0.50 (0.354) |
| G 0.85, 20 | no onset; best -0.066 at p 0.43 (0.356); to 0.44 (0.363) | no onset; best -0.001 at p 0.43 (0.356), the last state |
| G 0.85, 57.2 | no onset; best -0.23 at 0.40; to 0.41 (0.359) | none; best -1.37; to 0.40 (0.355) |
| G 0.85, 150 | none; waves -4.3 or faster; to 0.52 (0.421) | none; -4.8; to 0.60 (0.428) |
| M 0.85, 57.2 | none; best -1.17 at 0.42 (0.385); to 0.50 (0.415) | none; best -3.19; to 0.53 (0.448) |
| M 0.85, 150 | none; to 0.33 (0.330) | none; best -6.6; to 0.60 (0.626) |

Under law G the states with 0 and 20 ohm um end at speeds of 0.344 to 0.363. The critical speed of the source end of this cell (section 7) is 0.346 to 0.358 for densities of 0.5 to 1.2. That the states end there for this reason is inferred, not run.

**Other grids, time steps, widths of the change and edges** (`b_grid2.json`): R 0, law M 0.1413 to 0.1441 (density kept), 0.1453 to 0.1465 (both); 20 ohm um 0.275 to 0.284; 0.40 ps 0.254 to 0.259 and 0.258 to 0.263; law G 0.269 to 0.275 and 0.273 to 0.278. No onset with 57.2 and 150 ohm um under either law, nor for law G with 20 ohm um or at 0.40 ps up to p 0.36, on any grid. The rates with 57.2 and 150 ohm um themselves change with the grid, but are always far below zero.

**Two single values that are not results** (`b_odd.json`). (1) Law G, 20 ohm um, p 0.32 with a very narrow change of the source condition (0.005) on 160 cells: -0.187; its neighbours and all other settings give -0.42 to -0.58. (2) Law G, 57.2 ohm um, p 0.44, 400 steps: +2.09; with 800 steps -3.10. Above p 0.40 the rates of that row are not settled.

**Large waves** (`b_size.json`, `b_onset.json`). Under law G a large wave can keep itself alive a little below the onset of a small one: with a pump that starts at once at p 0.26 a wave of 0.35 (density kept) or 0.38 (both) stays, speed 0.356. With the pump switched on over 6 units all start waves from 0.002 to 0.3 die at 0.26 and all grow to 0.40 to 0.42 at 0.28.

## 9. Details of B3

Settings: `plan2_values.json`, "pumped_cells", 10-nm edge, both ends closed, form V. Cells and steps per half period: run B 332 and 800; cell W 302 and 1200; the law G cell 264 and 1200. One slot: window of the plan's Appendix C, input +0.01 on SoR and -0.01 on SoL at phases 0 and 90 degrees, output = odd part of y over the carrier period that ends at 38.864; the row without an input is taken off.

- Under law G run B's wave is not in step with the pump: the pumped decay (-0.6683, -0.6685) is the free one (-0.6684).
- Input 0.002 in place of 0.01 (`b_small.json`): the same gains within 0.5 % (run B) and 1.6 % (cell W).
- Run B's cell, law M, one value changed at a time (`b_sens.json`; rates at 0.9, 1.0; gains): twice the cells -0.135, -0.098; 4.39, 4.91. Sharp edge -0.156, -0.109; 4.26, 4.87. 5-nm edge -0.139, -0.100; 4.40, 4.95. Pump x 1.05 -0.119, -0.080; 4.63, 5.15. Friction time x 1.05 -0.103, -0.065; 4.92, 5.51.

**The difference to the checker under law M.** In each of the checker's ten changes of run B's cell (`b_visc.json`: edges of 10, 20, 40 nm, lengths +-2 %, viscosity x 0.5 and x 2, friction times 1.0 and 0.60 ps, form P) this code's rate lies 0.014 to 0.024 per ps lower and its gain is 0.94 to 0.98 of the checker's; in cell W 0.02 to 0.04 lower. The passive numbers agree to four digits.

## 10. Readings taken where the plan leaves a choice

- **Source end of B2.** The plan names four contact resistances and says "ideal (R = 0)". I took the study's own contact law (density kept at R = 0, no stress while fluid flows in) as the main form, because the plan's section 1 uses it everywhere, and ran the control form beside it, because the known 0.1463 belongs to that one. Both stand in `stageB_first.json`.
- **"The rate"** is that of the least damped small disturbance. At 150 ohm um this is a relaxation and not a wave near 1 THz; the rate of the wave is stored beside it.
- **"The speed of the row"** is that of the pumped state without a wave. The speed with the grown wave is stored beside it, and the marks at 0.429 look at both.
- **The 10-nm edge** of the stiffness is used in Part V's cell too (plan, 1.3: "in every cell"). Only the known case has the sharp edge of Part V.
- **The rows of B1 with noise** use the published clocks only; no clock was searched.
- **The output of the loaded cell** is the odd part of the wires' potential, times (1 - t_S)/K_S(1), so that a gain of 1 means the same shift on the next S gate.
- **A growth above p 0.36** is counted as an onset "below the ceiling" when the speed there is below 0.429 (law G, 0.40 ps).

## 11. What I would change in the plan, and why

1. B2 should name the source end for its known value. 0.1463 is the onset with both conditions at all times; with the study's contact law the same code has 0.1425.
2. "None below the ceiling" needs pumps up to the end of the pumped state, not up to 0.36. Law G at 0.40 ps has its onset at 0.39.
3. For an end that keeps the density, the limit under law G is not the ceiling of 0.429 but the critical outflow speed: 0.37 on 5/5/5 and 0.35 to 0.36 on 2/2/2. A design needs a margin to it that covers the noise; design N has 8 % and loses about one row in a hundred.
4. Under law M the closed cells should be compared at pumps where the front in the pumped state is still resolved, or the numbers should carry an error of about 0.05 per ps. Two correct programs do not agree better at full voltages.

## 12. Files

`ROWS_B.md` says what the files hold. Programs: `b_*.py`. Logs: `b_rows_run.log`, `b_known.log`, `b_b2_run.log`, `b_onset_b3.log`, `b_checks1.log` to `b_checks6.log`, `b_weak.log` (graphics card, each with the time it held the card), `b_lost*.log`, `b_indep*.log`, `b_weak_cpu.log`, `b_profile_cpu*.log` (processor), `b_make.log`, `b_verify.log`.

<!-- files: begin -->
| file | bytes | last written (JST) | SHA-256 |
|---|---|---|---|
| `stageB_first.json` | 284,252 | 07:07:48 | `9252ab1aef62d391373933ea3ecea4b66d749c74521b7e0e909ae89be0b91fa0` |
| `ROWS_B.md` | 7,913 | 07:07:49 | `b0444d2202530f74f4638fd1e81c1869428de67284166f7c4b1719f411c73966` |
| `b_rows\bridge_B1.json` | 10,234 | 05:51:23 | `da4b79e3964d74181119ef2120898b7619f4427a66800e98df4a784a3f82414d` |
| `b_rows\fine_P6D-G.json` | 2,279,426 | 06:19:03 | `cb6b12d96553cc1155f1abc06e341bfa174221f33bc6df4db5dc6a3bcb61e7b3` |
| `b_rows\fine_P6D-M.json` | 2,274,266 | 06:17:40 | `97032beac83412ddf67dccd4059bf4e1cf75ea1a3d9ee0cf5a15f681b3c99e7e` |
| `b_rows\fine_P6N-G.json` | 2,298,778 | 06:17:03 | `2574a38dd4070164b7fb6b15efba0dd9b29aedc549612210dff615044fcc153f` |
| `b_rows\fine_P6N-M.json` | 2,301,069 | 06:15:39 | `0ccc4a96e512ec2245e3bd0459203c3ba523fac8faae756f4de50df8cf73fc7b` |
| `b_rows\finehalf_P6N-G.json` | 2,288,994 | 06:33:06 | `c3557f5caabd39942e10c0a39b6cb279a7665083fee38d86a5407b5a223a4320` |
| `b_rows\half_P6N-G.json` | 2,299,295 | 06:01:31 | `3252bbd8fd286ab0170c2f4730ff67be9f3a78625a538cddc8c5ea5e10046cbb` |
| `b_rows\test_P6D-G_c0.060.json` | 1,998,079 | 05:49:58 | `fcc0a37a7b3cf85764d0acca36ef9c7c005c1f8e1d72a46be8df4bb90d4d848c` |
| `b_rows\test_P6D-M_c0.060.json` | 1,994,305 | 05:49:28 | `dbf0e13a7fc4c1ab884b6ab8705266a8b9fd8c96a26912e4364796f2bc70f805` |
| `b_rows\test_P6N-G_c0.120.json` | 2,005,342 | 05:49:13 | `e3f90e8a88065e5a6681506989b29af8cd60bcae0fd34a0ed72338200ebfa42c` |
| `b_rows\test_P6N-M_c0.120.json` | 2,017,516 | 05:48:40 | `84c979246e756904c78d28ba877d85ab28f131ecff6a5a97d6a38fe27a2b702f` |
| `b_rows\tune_P6D-G.json` | 281,536 | 05:49:36 | `87224226e6448733cc801262f2e314eb957f822901f4934898a9d681a622dcc3` |
| `b_rows\tune_P6D-M.json` | 281,395 | 05:49:17 | `e48be6eaabb5c6507b374414055a5c7365953eccf98588ead79f16be9c3e22d9` |
| `b_rows\tune_P6N-G.json` | 284,217 | 05:48:49 | `f8a0edee07b04d76434213987db1bceb2abde293dcb03ef331ef759068742ebb` |
| `b_rows\tune_P6N-M.json` | 284,417 | 05:48:29 | `84cd79878658a829f8395de27299a4640a056ff4fb0f3cc127d2d281cd60213f` |
| `b_B1.json` | 21,674 | 07:07:48 | `58428d9076363a0beffdb5c82b204487a6d4c63627bfe8e468da9631acb7992e` |
| `b_B2.json` | 2,052,297 | 05:56:33 | `34e85a05b35ed031140204907eb87967e45cc572b28fb82333dff54e93c0e147` |
| `b_B3_cell_W.json` | 135,731 | 05:59:25 | `6342a7e3dccb80c92bd51aebe9133f18ec6d3e1203b4a34ab659e37aec1f7b5f` |
| `b_B3_cell_W_fine.json` | 91,295 | 07:05:24 | `ccd31507fe5dbed688ecd08ddc2336cdbb60f671f688f752ff1d2606e9292d31` |
| `b_B3_law_G_closed.json` | 98,562 | 05:59:55 | `9adf8f0f2848dd1707caf25f78709e843bd83adc2b003493dc9e68032db7f9cf` |
| `b_B3_law_G_closed_fine.json` | 78,752 | 07:06:47 | `d7d49e5c82b672a7e910c8e2ba675017dbfb64226c45da1329255bafab0e3744` |
| `b_B3_law_G_loaded_with_load.json` | 67,952 | 06:19:58 | `42d88d9ce848ed5c3675ab0a8dcfc83649e84594c3e35d58b83c776ceb91d3c6` |
| `b_B3_run_B.json` | 106,778 | 05:58:41 | `6ef8b8b10d31da9ceb61f2706f06c1b07d9b96ac1b1c5bb83fb16b92b0d91414` |
| `b_beyond.json` | 37,476 | 07:02:47 | `72196975b9afc8fc44818b60c99faddbd2fee8dfc2a765e2a24ac12b29398978` |
| `b_charge.json` | 4,148 | 06:36:51 | `ab02f91c7b8acf6ae5a2abb7e2179138740463e8076be8fa2d6cd15cfb49344a` |
| `b_finehalf.json` | 4,264 | 06:33:06 | `8e2160901735819abc28a31200ae548bea2f1f7df16b5f2d63d48020cb506258` |
| `b_free.json` | 9,236 | 06:26:52 | `802198ce70a91aca16828383a55447a959bd5f017f9efd6c7fefe8ad41a9c4fb` |
| `b_grid2.json` | 77,058 | 06:05:39 | `97ff4464ba3ee3a44e2eba4a1eac2cc7b2a54fce1a9016ff049f74b633f38e85` |
| `b_held.json` | 42,850 | 05:51:54 | `ac3422fc7a11f16995a494b75ef8a20b535bcf18b8a097a408b6828d98839c41` |
| `b_indep.json` | 33,927 | 07:03:39 | `50fe2b3412b93ef9b150ffe145125d32ba1d563dc099cca757d622a957b23fe1` |
| `b_indep2.json` | 80,123 | 07:06:07 | `9b23c60801283940a9f5640aa266ebcfc97fb147c2bd368b2615c13ab91c9d58` |
| `b_indep2_old_way.json` | 84,710 | 06:59:50 | `e03f641f00badd81a39088986f99eaf51d67701f7f4eca678b6869b8f03aa7a2` |
| `b_indep_fit.json` | 447 | 07:04:20 | `5fb699af1db78a1a3a60f71b8168d61b5e2dfb819a065bbff3c27344a412f97c` |
| `b_known.json` | 418,411 | 05:54:06 | `ec2027a2c72d9dc9d792b17caa4b1e500b6ce8dd0cfa48b97ca91c788a99d72d` |
| `b_linload.json` | 3,606 | 06:24:35 | `e76d49c6c4b23cf7aea0510ae66370ae3ec670ef89e213f6004cb3fe105087da` |
| `b_load_rates.json` | 28,137 | 06:35:50 | `c755520dba1ab77d464efc9a43b1b8cbd56359ed8bc725deb1560398fbd4ff68` |
| `b_load_test.json` | 1,175 | 06:11:25 | `4ea597d7c7f7ae616fc7f42f2da9f392cb89f1f64063be6b46808f7360d7aad4` |
| `b_lost.json` | 128,883 | 05:59:00 | `e4fe8be5da7a0d801e601a9ab65b93c59cda7e72ff3290bb20909f79b83aa245` |
| `b_lost3.json` | 83,469 | 06:52:39 | `52eda434a45cba8fe6a2cd6ccbfc5d6c2c309679c281ea2a30217bc03ba76caf` |
| `b_odd.json` | 69,265 | 06:37:58 | `c03fc7cf0aa7490524c8038397947fcf20bc49b13846f659856f2d17dad9487e` |
| `b_onset.json` | 244,707 | 05:57:58 | `594abd003866b6dc56477110497bdc0c71ad3f48b1da2bb669cb9130d3d6e026` |
| `b_profile_card.npz` | 1,413,851 | 06:59:52 | `92760c93b6cb613451dca0e3786f9865d86b52519ec73abbb99cd76648d193c4` |
| `b_profile_cpu_332_2400_0.002.npz` | 63,583 | 06:53:52 | `ad8d7c52e9f8fcd080981ff740e4a9f09a6208df65c8307a1fd4acac4b18bc4b` |
| `b_profile_cpu_332_2400_0.008.npz` | 62,187 | 06:54:49 | `35bf121cf1c0c13db6b07ea22ac9d001bdeb2cad341a802f7e70be20e1284a4e` |
| `b_sens.json` | 9,171 | 06:09:38 | `9438b9168f4f4be27cad710912eddaa085a7c4bfec4435de3ea83b6d60eb3629` |
| `b_size.json` | 924,771 | 06:06:09 | `e1ea03273d8a54073477ccdbf46169a451eb219090f790230aaa5df328b265e5` |
| `b_small.json` | 19,172 | 06:23:52 | `959306f8385a0c0c9e48fc886d08ab891cfcfbea63a2aa9b65618b41a34d7b44` |
| `b_test.json` | 5,129 | 05:55:42 | `7ea1ca392cfcedb3653c48a1e870dc9c967e9e132c8dcfe9bb95339f1ccbadd2` |
| `b_visc.json` | 6,686 | 06:39:25 | `1df64a6e2e0ce1b8c510f51fe3cd8bd444b4823b1afe13ba16b640462031601f` |
| `b_weak_cpu.json` | 18,957 | 07:08:22 | `2bbe436f748c52430b3551d794add7f92ca6e082c07a1abf89e3f0c547ebbb6c` |
<!-- files: end -->

## Not done

- The rest of section 9 is being written.

## Rule breaks

None so far.
