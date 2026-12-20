# The Fable Computer, Part VI — brief for round 2 (19 December 2026)

This brief adds to `BRIEF3.md`. The model (BRIEF3 Section 4), the cells and the rules (BRIEF3 Section 6) stay in force; read BRIEF3 first. Where the two differ, this brief holds.

## 1. Where the study stands (round 1, two codes)

Round 1 ran the common matrix of BRIEF3 on both codes. The two codes agree; the orchestrator's own linear check agrees with both.

| quantity (viscous unless said) | first code | second code |
|---|---|---|
| threshold current J_th: GI / G0 / G1 | 0.16342 / 0.10739 / 0.11950 | 0.16390 / 0.10755 / 0.11922 |
| GI without viscosity (control 0.1477) | 0.14752 | 0.1477 in the grid limit |
| regenerative gain at 0.7 J_th: GI / G0 / G1 | +10.83 / +11.38 / +10.93 dB | +10.80 / +11.42 / +10.85 dB |
| G at the carrier at 0.7 J_th, G1 | 18.53 | 18.17 |
| 1-dB compression A1: GI / G0 / G1 | 0.0101 / 0.0138 / 0.0118 | 0.0093 / 0.0126 / 0.0111 |
| slowest wave at 0.7 J_th: G0 / G1 | 0.967 / 1.206 v_F | 0.966 / 1.206 v_F |
| G1, source-side S gate alone -0.1 / +0.1 | +0.07 dB, -33.1 deg / -2.39 dB, +22.2 deg | -0.15 dB, -31.6 deg / -2.21 dB, +22.4 deg |
| G1, drain-side S gate alone -0.1 / +0.1 | -0.28 dB, +2.7 deg / -0.18 dB, -3.0 deg | -0.28 dB, +2.6 deg / -0.19 dB, -2.8 deg |
| 1-THz swing on the top gate against the same swing at the clamp, G1, 0.7 J_th | 1.047, -0.2 deg | 1.047, -0.1 deg |

What follows from round 1 (in-model, two codes unless said):

1. **G1 (stack 5/5/5) is the main cell.** G0 (2/2/2) amplifies as well, but at 0.7 J_th its wave against the drift is slower than the Fermi velocity.
2. **Gain control by an S gate is weak.** The gain moves by 8 to 9 dB for a density shift of +0.4 (109 mV on a 5-nm gate), never by 20 dB. One code built a half adder on it: right without noise, wrong in many slots with thermal noise.
3. **Phase control is strong, and it sits at the source-side S gate.** A shift of -0.1 / +0.1 under the source-side gate turns the output phase by about -32 / +22 degrees with little change of gain. The drain-side gate does almost nothing. The phase saturates near -60 and +43 degrees.
4. **A half adder by phase control works without noise.** Two arm cells get the same clock; bit a sets the source-side S gate of arm A, bit b that of arm B. Where the two drain waves are joined in antiphase, the wave is there only when the bits differ: that is SUM. One code ran it: clean without noise; with thermal noise 1 wrong SUM in 64 slots at a clock of 0.0197.
5. **Feeding the clock through the top gate is the same as feeding it at the source clamp**, within 5 % and half a degree, for a small continuous wave.

The orchestrator analysed the stored noisy runs of round 1 again (post hoc, so only as a guide). At a clock of 0.0197 the distance of the decisions from their thresholds was about 3 spreads of the noise. That is too little: a clean count needs about 5. The spread comes from the clamp noise of the two arm cells, which the arms amplify as they amplify the clock. Three things should help, and round 2 tests them: a stronger clock (the margin grew almost in step with the clock from 0.0111 to 0.0197), a '1' level further up (lower gain and a faster cell in that state), and a lower bias with a larger voltage swing (less noise for the same output, a faster cell, less heat).

## 2. The design that round 2 studies

**The two-cell half adder by phase control.** All of it is a design in the model; nothing is built.

- **Cells.** Two arm cells, A and B, both G1 (lengths of BRIEF3 4.3), viscous, at the same bias current J.
- **Clock on the top gates.** The author's concept says the top gates are pumped. So the clock is fed through the top gate of each arm cell, the same clock for both: the gate swings h_ref by `A_clk E(t) sin(w0 t)` at every point of the cell, and the clamp follows h_ref (the swing of BRIEF3 Q8, now with the slot window). `E(t)` is Part V's slot window: slot 58.58 units (14.49 ps; your code's own slot constant), on for 0.8 of the slot, raised-cosine edges of 4 units, a burst in every slot.
- **Bits on the S gates.** Bit a is a voltage on the source-side S gate of arm A: the rest density under that gate is 1 + s0 for a 0 and 1 + s1 for a 1. Bit b does the same on arm B. The drain-side S gate stays at zero shift unless a grid point says otherwise. The voltage changes between slots with a raised-cosine edge 6 units wide, centred 54.0 units after the slot start; the level of a slot is in force from the edge before it (for slot 0 from t = 0).
- **Two ports.** The output of an arm is its drain wave y(t) = h(L,t) - h_ref(L,t), the density above what the gates hold there. The **difference port** carries y_A - y_B (two links of equal gain whose delays differ by half a carrier period); the **sum port** carries y_A + y_B (two links of equal delay). In this round the ports are formed from the stored drain phasors of the two arms: Z_D = Z_A - Z_B and Z_P = Z_A + Z_B. No cell follows a port unless a task says so.
- **Reads.** SUM is read on the difference port, CARRY on the sum port, both against the clock phase (Section 4). So the half adder has two cells. Without noise the sum port takes three values in a line, one for each count of ones.
- **Noise.** Thermal clamp noise at the source clamp of each arm, independent for each arm and row, as in BRIEF3 4.9 (first code 0.0038 and 0.0076; second code 0.00384 and 0.00768). The noise of a row must not recur inside the row: a row here is 17 slots, about 246 carrier periods, and Part V's first-code tone set repeats with the opposite sign after 126 periods. The first code therefore uses a tone set that does not recur within 260 periods (for instance 256 evenly spaced tones in the same band, each of amplitude A/16, which keeps the size), records the change, and checks the size on a sample.

Because no cell follows a port, the two arms do not act on each other. An "arm row" is one cell with one bit sequence and one noise seed; a half-adder row is a pair of arm rows.

## 3. Rows and bit sequences

Each row has 17 slots. Slot 0 warms up and is not counted. The 16 counted slots pass through every one of the 16 possible changes from one input pair to the next, once:

    input pairs (a,b), slot 0 to 16:
    (0,0) (0,0) (0,1) (0,0) (1,0) (0,0) (1,1) (0,1) (0,1) (1,0) (0,1) (1,1) (1,0) (1,0) (1,1) (1,1) (0,0)
    arm A, bit a:  0 0 0 0 1 0 1 0 0 1 0 1 1 1 1 1 0
    arm B, bit b:  0 0 1 0 0 0 1 1 1 0 1 1 0 0 1 1 0

A half-adder row pairs the arm-A row and the arm-B row of the same number. Arm rows have their own noise seeds; no seed is used twice anywhere in this round. Tuning rows and test rows (Section 5) use separate seed ranges; write the ranges down before you run.

## 4. The read rule (fixed here, before any run)

For every arm row store the drain phasor Z of each slot over one carrier period ending t_r after the slot start, for t_r = 38.864, 42.864, 46.864, 50.864 and 54.864 units (the window closes at 46.864). Store also the largest fluid speed |u| of the row.

From the noise-free row of a design point, at one read end t_r:

- Z_D[k] = Z_A[k] - Z_B[k], Z_P[k] = Z_A[k] + Z_B[k], k = 1 ... 16.
- **SUM.** th_S = the phase of the mean of Z_D over the slots with (a,b) = (1,0). v_S[k] = Re(Z_D[k] exp(-i th_S)). one_min = the smallest |v_S| of the slots with a != b; zero_max = the largest |v_S| of the slots with a = b. Threshold c_S = (one_min + zero_max)/2; margin m_S = (one_min - zero_max)/2. SUM = 1 if |v_S| > c_S.
- **CARRY.** v_C[k] = Re(Z_P[k] exp(-i th_C)); th_C (scanned in steps of 0.5 degree) is the angle with the largest gap between the smallest v_C of the (1,1) slots and the largest v_C of all other slots. c_C = the middle of that gap; margin m_C = half the gap. CARRY = 1 if v_C > c_C.
- A noise-free row with m_S <= 0 or m_C <= 0 has a wrong output without noise.

With noise, the same axes and thresholds decide every counted slot of every row; a slot is wrong if the decision differs from the truth. The **spread** of an output is the root mean square, over all counted slots of all rows of one noise level, of (v of the noisy row - v of the noise-free row in the same slot). The **figure of merit** of an output is its margin over its spread at thermal noise: F_S = m_S / spread_S, F_C = m_C / spread_C. The **lowest right level** is the smallest distance of a right decision from its threshold, in units of the margin.

The read end t_r of a design point is the one of the five with the largest min(F_S, F_C) on its tuning rows. It is then frozen for that point.

## 5. The common grid (both codes, same points, same rule)

### 5.1 Design points

Bias J = f J_th, with J_th your own viscous threshold of the unshifted G1 from round 1. "src" moves the source-side S gate only (drain-side gate at 0); "both" moves both S gates together.

| point | f | gates | s0 (bit 0) | s1 (bit 1) | A_clk | why |
|---|---|---|---|---|---|---|
| G01 | 0.7 | src | -0.10 | +0.10 | 0.0197 | round 1's design, the reference |
| G02 | 0.7 | src | -0.10 | +0.10 | 0.040 | stronger clock |
| G03 | 0.7 | src | -0.10 | +0.30 | 0.0197 | '1' further up |
| G04 | 0.7 | src | -0.10 | +0.30 | 0.040 | both |
| G05 | 0.7 | src | -0.05 | +0.30 | 0.040 | a faster '0' |
| G06 | 0.7 | both | 0.00 | +0.40 | 0.040 | the gain-control pair of round 1, read the same way |
| G07 | 0.5 | src | -0.20 | +0.20 | 0.030 | lower bias |
| G08 | 0.5 | src | -0.20 | +0.20 | 0.060 | lower bias, stronger clock |
| G09 | 0.5 | src | -0.20 | +0.40 | 0.060 | lower bias, '1' further up |
| G10 | 0.5 | src | -0.10 | +0.40 | 0.060 | lower bias, a faster '0' |

### 5.2 Tuning rows

For each point: one noise-free row and 8 rows with thermal noise (per arm). From them: t_r, th_S, c_S, m_S, th_C, c_C, m_C, the spreads, F_S, F_C, the wrong counts of the 128 counted slots, the largest fluid speed of any row, and the static slowest wave against the drift of both states (BRIEF3 4.8).

A point is **admissible** if (i) its noise-free row has no wrong output, (ii) the largest fluid speed of its thermal rows is at most 0.386 (10 % under the ceiling 0.429), and (iii) the slowest wave against the drift is at least 0.429 (the Fermi velocity) in both states.

The **best point** is the admissible point with the largest min(F_S, F_C). Write the grid table and the choice down before you start the test rows.

### 5.3 Test rows

For the best point and for G01: 20 rows with thermal noise and 10 rows with twice thermal noise (per arm), with seeds not used before. Axes, thresholds and t_r stay as fixed by the tuning rows. Report for each: wrong SUM and wrong CARRY of 320 counted slots (thermal) and of 160 (twice thermal), the lowest right levels, the spreads, and the largest fluid speed with its margin under 0.429. These counts are the result. Do not re-tune anything after seeing them; if you run a point again with other settings, report both.

### 5.4 Checks before the grid

- The top-gate clock as a small continuous wave on the unshifted G1 at 0.7 J_th must give your own Q8 value of round 1. Say which drain quantity your round-1 Q8 read; if it was h(L,t) minus the rest density, the value with y = h(L,t) - h_ref(L,t) differs from it by the gate's own swing, and you report both.
- G01's noise-free row with the clock at the top gate and with the same clock at the source clamp: report both sets of margins.
- The noise: the root mean square of a sample of your clamp noise against its size, and that it does not recur within a row.
- After any change to the code: Part V's regression of round 1 again, and the record in `CHANGES.md`.

### 5.5 Q9, what a '1' leaves as a steady level

Unshifted G1 at 0.7 J_th, a continuous clock through the top gate of A = 0.0197 and 0.040, and no clock: after settling, the average over 8 carrier periods of (i) the density at the drain minus its rest value, (ii) the density averaged over the cell minus its rest value, (iii) K (h - h_ref) at the drain. The question behind it: a later stage would have to turn an output wave into a steady shift of 0.2 to 0.5 under an S gate; how much steady shift does the wave make in its own cell?

## 6. Outputs

In your folder, in a new subfolder `r2\`: `GRID.md` (the table of 5.2, the choice, the test counts of 5.3), `grid.json` (one record per point: `point`, `f`, `J`, `gates`, `s0`, `s1`, `A_clk`, `t_r`, `th_S`, `c_S`, `m_S`, `th_C`, `c_C`, `m_C`, `spread_S`, `spread_C`, `F_S`, `F_C`, `wrong_S_tune`, `wrong_C_tune`, `umax`, `slowest_s0`, `slowest_s1`, `admissible`, and for tested points `test` with the counts), `REPORT2.md`, `NOTES2.md`, and the job and result files. Append changes to your `CHANGES.md`.

## 7. Rules added for this round

1. BRIEF3's rules 1 to 14 hold.
2. **Tuning and test stay apart.** Nothing may be chosen with the help of test rows. A setting found after the test rows gets new test rows with new seeds, and both results are reported.
3. **The grid comes first.** Do the common grid and its test rows before your role's own tasks, and report it even if it is all you finish.
4. **Each role is blind to the other's round-2 results.** Do not open the other role's folder.
5. **Say what is one code only.** Results outside the common grid are one-code results until the other code has run them.
