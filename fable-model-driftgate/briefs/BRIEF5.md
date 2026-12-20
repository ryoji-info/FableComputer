# The Fable Computer, Part VI — brief for round 3 (19/20 December 2026)

This brief adds to `BRIEF3.md` (model, cells, rules) and `BRIEF4.md` (the two-cell half adder, the rows, the read rule). Both stay in force; read them first. Where they differ from this brief, this brief holds.

## 1. Where the study stands (round 2, two codes)

Round 2 ran the common grid of BRIEF4 on both codes, each blind to the other. The orchestrating session then read the stored rows of both codes again with its own program, written from the text of BRIEF4 Section 4, and got the same axes, margins, spreads and counts as both reports.

- **Both codes chose the same point by the rule: G09** (bias 0.5 J_th, source-side S gate -0.20 / +0.40, clock 0.060 through the top gate). Its figure of merit is about 11 to 12 in both codes; round 1's design (G01) has about 3.3.
- **Test rows of G09, in both codes: 0 wrong SUM and 0 wrong CARRY of 320 counted slots at thermal noise, and 0 and 0 of 160 at twice thermal noise.** G01: 0 and 0 of 320 at thermal noise in both codes, but wrong slots at twice thermal noise in both.
- A lower bias, a stronger clock and a '1' level further up each raise the figure of merit. The limit is the fluid speed: the best points run at 0.37 to 0.39, within about 10 % of the ceiling 0.429.
- One code searched more widely and found a second design of about the same quality, at 0.6 J_th. It is D2 below.
- What a '1' leaves as a steady level in its own cell is 6 to 30 times too small to set a following S gate (both codes). So the half adder takes its bits as gate voltages and gives them out as waves; a stage that turns a wave back into a gate voltage is not part of this study. The paper will say so.

**A defect found in the second code's round-2 engine** (by the orchestrating session; test in Section 3, R1). The switching edge of the S-gate level was not the raised cosine of BRIEF4: the level stayed at its old value until the centre of the edge, jumped there by half the swing in one step, and then followed the second half of the raised cosine. All switched rows of the second code in round 2 ran with that edge. They stay on record as rows with an abrupt edge (a harsher case, as it turns out), and the second code repeats the grid with the right edge in this round. The first code's edge is the raised cosine of BRIEF4.

## 2. What round 3 is for

Round 3 fixes the final design and completes the evidence for it on both codes. The paper is written from rounds 1 to 3.

**The designs are fixed by this brief** (not by anything computed in this round):

| name | cell | bias | source-side S gate, bit 0 / bit 1 | drain-side S gate | clock through the top gate |
|---|---|---|---|---|---|
| **D1, the final design** (grid point G09) | G1 | 0.5 J_th | -0.20 / +0.40 | 0 | 0.060 |
| **D2, the alternative** | G1 | 0.6 J_th | -0.05 / +0.40 | 0 | 0.075 |

J_th is your own viscous threshold of the unshifted G1 (round 1). Everything else is as in BRIEF4 Sections 2 and 3: two arm cells, the same clock for both with Part V's slot window, bit a on arm A and bit b on arm B, the 17-slot rows with their two bit sequences, the drain wave y = h(L,t) - h_ref(L,t), the difference port Z_D = Z_A - Z_B and the sum port Z_P = Z_A + Z_B.

**The switching edge, exactly.** The edge from slot j-1 to slot j is centred at t_c = (j-1) S + 54.0 (S = the slot) and is 6 units wide:

    level(t) = L_old + (L_new - L_old) * 0.5 * (1 - cos(pi * x)),   x = clip((t - (t_c - 3.0)) / 6.0, 0, 1)

Named edge forms used below: **E6** = this one (the only form unless a task names another); **E3** = the same with a width of 3 units (x = clip((t - (t_c - 1.5)) / 3.0, 0, 1)); **EH** = the abrupt form: the old level for t < t_c, and the E6 formula for t >= t_c.

**Noise levels.** n times thermal means a clamp noise of n x 0.0038 (first code, the 256-tone set of round 2) or n x 0.00384 (second code), for n = 1, 2, 3, 4.

## 3. The read rules

BRIEF4 Section 4 holds without change for SUM and CARRY. One output is added, fixed here before any run of this round:

- **OR, on the sum port.** v_O[k] = Re(Z_P[k] exp(-i th_O)); th_O (scanned in steps of 0.5 degree) is the angle with the largest gap between the smallest v_O of the slots with at least one input 1 and the largest v_O of the (0,0) slots, on the noise-free row. c_O = the middle of that gap; m_O = half the gap. OR = 1 if v_O > c_O. Spread, figure of merit F_O and lowest right level as for the other outputs.

The sum port takes three values, one for each count of ones; CARRY is the threshold between one and two, OR the threshold between none and one. SUM, CARRY and OR are read from the same rows.

Axes, thresholds and read end of a design come from its tuning rows (one noise-free row and 8 rows at thermal noise per arm; the read end is the one of the five with the largest min(F_S, F_C); OR uses the same read end) and are then frozen. Test rows use seeds never used before and decide nothing.

## 4. The common matrix of round 3 (both codes, each with its own code, blind to the other)

**R0. Regression.** Part V's regression before you change anything and again after your changes; every change in `CHANGES.md`.

**R1. Tuning rows of D1 and D2.**
- *First code:* D1 is your grid point G09 and D2 is your candidate C6; their round-2 tuning rows, axes, thresholds and read ends stay as frozen in round 2. Add the OR axis and threshold from the same noise-free rows.
- *Second code:* first repair the edge (Section 1). Show the repair with a direct test of the level function against the formula of Section 2 at t - t_c = -3.5, -3, -2, -1, -0.001, 0, +1, +2, +3, +3.5 (the orchestrating session's test of the round-2 code gave -0.20000 where the formula gives +0.09984 at -0.001, for levels -0.20 / +0.40). Keep the old form selectable as EH, so that round 2 can be reproduced. Then run the ten grid points of BRIEF4 again with the edge E6 and **the same tuning seeds as in round 2**, and give a table old against new for every point (t_r, m_S, m_C, spreads, F_S, F_C, wrong counts, largest fluid speed, admissible). Say what the rule of BRIEF4 5.2 would choose now. Whatever it chooses, D1 and D2 stay as fixed in Section 2. Then the tuning rows of D2 (new seeds). Axes, thresholds and read ends of D1 and D2 come from these corrected tuning rows.

**R2. Counts with fresh seeds** (axes frozen; SUM, CARRY and OR from the same rows; per noise level the wrong counts, the lowest right levels, the spreads and the largest fluid speed with its margin under 0.429):

| | thermal | twice thermal | 3 x thermal | 4 x thermal |
|---|---|---|---|---|
| first code, D1 | 20 rows (320 slots) | 10 rows (160) | 32 rows (512) | 32 rows (512) |
| first code, D2 | (round 2 has 1,024) | (round 2 has 1,024) | 32 rows (512) | 32 rows (512) |
| second code, D1 | 64 rows (1,024) | 64 rows (1,024) | 32 rows (512) | 32 rows (512) |
| second code, D2 | 64 rows (1,024) | 64 rows (1,024) | 32 rows (512) | 32 rows (512) |

Rows are per arm, as in BRIEF4. The first code also reads OR on its stored round-2 batches of D1 and D2 (1,024 slots each at thermal and twice thermal) and marks those OR counts as read with a rule fixed after the rows were run. The second code also gives G01 new test rows with the repaired edge (20 thermal, 10 twice thermal), as the reference. The purpose of 3 and 4 times thermal is to see where the design starts to fail; wrong slots there are a result, not a fault.

**R3. Ports that feed cells (D1).** One half-adder row has 4 cells: arm A, arm B, an output cell X_S behind the difference port and an output cell X_C behind the sum port.
- Output cells: unshifted G1 (both S gates at 0), the same bias current as the arms, no clock of their own, their own thermal clamp noise with their own seeds. Their output is their drain wave y = h(L,t) - h_ref(L,t).
- Links (Part V's link formula): the clamp of an output cell gets, for each link, g x [y_i(t - d) - the mean of y_i over the two carrier periods before t - d], where y_i is the drain wave of arm i. X_S: a link from A with d = 1 carrier period and a link from B with d = 1.5 carrier periods, both with gain g_D. X_C: links from A and B, both with d = 1 carrier period and gain g_P.
- Gains, fixed by this rule before the run: g_D = A_clk / (the largest |Z_D[k]| of the counted slots) and g_P = A_clk / (the largest |Z_P[k]|), both from the noise-free tuning row of D1 at D1's read end. So the largest input of an output cell is as large as the arm clock.
- Read: the drain phasors of X_S and X_C over one carrier period ending t_r + T_c + {-8, -4, 0, +4, +8} units after the slot start (t_r = D1's read end, T_c = the carrier period). SUM from X_S, CARRY and OR from X_C, by the rules of BRIEF4 Section 4 and Section 3 above, with the phasor of the output cell in place of the port phasor. Tuning: one noise-free row and 4 thermal rows; each output takes the read end with its own largest F. Test: 20 thermal rows and 10 twice-thermal rows.
- Report: wrong SUM, CARRY and OR of 320 and of 160, the figures of merit against those of the ports themselves in the same rows, the lowest right levels, and the largest fluid speed of the output cells.

**R4. Unequal arms (D1).** Arm B is G1 with every stretch 1 % longer (137.417 / 86.143 / 137.417 nm), the same stiffness values, the same bias current, clock and levels.
- (a) Noise-free pair without trim: the largest |Z_D| of the equal-bit slots; whether every slot is still right with the axes frozen for the matched pair, and the lowest right level; m_S, m_C and m_O with axes derived anew from this pair.
- (b) Trim: add an offset d to both levels of arm B's source-side S gate. Scan d from -0.04 to +0.10 in steps of 0.01 (noise-free rows of arm B), then in steps of 0.005 around the best. The best d is the one with the largest min(m_S, m_C), axes derived anew from the noise-free pair. Give it in density and in millivolts (parallel plates, 5 nm).
- (c) At the best d: 8 thermal tuning rows (read end by the rule), then 20 thermal and 10 twice-thermal test rows: wrong SUM, CARRY, OR, lowest right levels.

**R5. The slot (D1).** Scale x = 0.5, 0.75 and 1.5: slot x S, window on for 0.8 of it, window edges 4x, switching edge centred 54.0x and 6x wide, read ends at x times the five of BRIEF4 (the phasor still spans one carrier period). For each: one noise-free row and 8 thermal rows; read end by the rule; margins, F_S, F_C, F_O, wrong counts of 128, largest fluid speed.

**R6. The control curve at D1's working point.** Single cells held in one state (no switching), bias 0.5 J_th, the burst clock of 0.060 through the top gate in every slot, noise-free, 5 slots; the drain phasor of slot 4 at the five read ends, the largest fluid speed, the static slowest wave against the drift.
- source-side level s = -0.30 to +0.50 in steps of 0.05, drain-side gate at 0 (17 states);
- drain-side level -0.20, -0.10, +0.10, +0.20, +0.40 with the source-side gate at 0 (5 states).
Table: |Z| and the phase against the unshifted state at D1's read end. This is the curve the paper will show.

**R7. The working point of D1 in numbers.** From R6's rows for s = -0.20 and s = +0.40: |Z| and phase of each state, the phase difference, |Z1 - Z0|; the smallest and largest y over the carrier period that ends at the read end; the largest fluid speed and where in the cell and when in the slot it occurs (during the burst, or at a switching edge in the switched rows); the mean of h(L,t) - h_s(L) over that period.

Write the matrix as `r3\R3.md` (tables) and `r3\r3.json` (a list of records with the keys `item` (R1 ... R7 or your own task's name), `design`, `case`, and the values). Use `null` where a value does not exist.

## 5. Rules added for this round

1. BRIEF3's rules 1 to 14 and BRIEF4's rules 1 to 5 hold. Round 3 goes into a new subfolder `r3\` of your folder; do not change the result files of rounds 1 and 2.
2. **The designs, the edge and the read rules are fixed by this brief.** Do not tune anything of D1 or D2. If you find a better design by the way, report it in one line; do not run it.
3. **Seeds.** Write your seed ranges for this round into `r3\NOTES3.md` before the runs. No seed of round 2 is used again, with one exception named in R1 (the second code's grid, repeated with the same tuning seeds to show what the repair changes).
4. **Each role is blind to the other's round-3 results**, and stays out of the other's folder altogether.
5. **Order.** R0, R1, R2, then R4, R3, R5, R6, R7, then your own tasks, unless your role file says otherwise. Report what you finish; say plainly what you did not reach.
6. **Counts are counts**, with the number of slots, the noise level, the design and the code. A wrong slot is reported with its row, slot, input pair and output.
