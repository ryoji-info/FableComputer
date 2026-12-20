Model: Claude Opus 5.5

# Part VI, study3, phase role (second code): report (final, 21:56)

Folder: phase\ (REPORT.md, MATRIX.md, matrix.json, STACKS.md, CHANGES.md, NOTES.md;
code in code\, runs in runs\).

Everything below is a model result with ideal clamps, ideal gate voltages and an ideal bias (BRIEF3 rule 8). "In-model" means
Part V's second code with the one change of CHANGES.md (the mass factor), 240 grid cells per cell, viscous unless said.

## Summary
1. G0 amplifies as Part I's cell does: threshold J_th 0.1075 (M 0.220), +11.4 dB regenerative gain at 0.7 J_th, A1 0.0126. But
   at 0.7 J_th its slowest wave is 0.966 v_F: G0 is outside the Landau ceiling, so **G1 (5/5/5) is the main cell** (J_th 0.1192,
   +10.9 dB, A1 0.0111, slowest wave 1.21 v_F). Control on GI: threshold 0.1477 and +10.6 dB in the grid limit, as the brief expects.
2. An S-gate voltage turns the phase strongly, but only the **source-side** gate: sigma1 -0.1 / +0.1 gives -32 / +22 deg (54 deg,
   +-27 mV on 5 nm) with the gain -0.15 / -2.2 dB. The drain-side gate does almost nothing. The phase saturates (-60 to +43 deg over
   the usable map); the largest phase difference at equal gain is 77 deg within 3 dB (swing 82 mV) and 95 deg within 6 dB.
3. A half adder by phase control works in the model as an **interferometer** (two arm cells on bits a and b, joined in antiphase;
   SUM by projection) with **CARRY from a two-cell chain**; noise-free it is clean (SUM margin 1.9x the threshold). With noise it is
   not clean: at Part V's drive 0.0197, 1 wrong SUM and 0 wrong CARRY in 64 slots at thermal noise, 2 and 1 in 32 slots at twice
   thermal; at A1 worse (3 and 1 of 64; 8 and 2 of 32). A 180-deg-per-bit chain needs 3 slow cells per bit and does not settle.
4. Stacks: per unit density all turn the phase alike; per millivolt 2-nm S gates need 2.5x less. 10/2/2 gives the most control
   for the least drift and heat inside the Landau ceiling (slowest wave 1.07 v_F); 10/5/5 keeps the wave clearest of v_F (1.32 v_F).
   Widths: a wide source-side gate gives the most phase at equal gain, a narrow one the most gain swing.

## D0. Start and regression
- Copied code (predecessor, 20:23): Part V's `va\` package and `ref\sbg_ref.py` in `code\`.
- Part V's stored job `cfg_va_CKTEST_straight.json` with the copied code before any change
  (`runs\va_circ_CKTEST_straight.json`): against Part V's stored result, max |dZ| 9.0e-16 (relative 3.2e-15), max d umax
  8.9e-16, 0 bad flags differing, 188861 steps in both. Agrees to rounding. (in-model; `code\va_regcmp.py`)
- After the mass change, rerun (`runs\va_circ_CKTEST_straight_mass.json`): the same figures (max |dZ| 9.0e-16). The change
  leaves Part V's cell (h_s = 1) untouched.

## D1. Model changes
- One change to Part V's code: the mass factor in the force term (`code\va_h_core.py`, step_RMp; CHANGES.md). Where h_s = 1 the
  added term is exactly zero.
- New module `code\p6core.py` (cells, rest profile h_s(x), closed-form K point by point, linearised one-step map, batched
  time-domain engine with static or switched S-gate shifts, CW or burst drive at the clamp, band noise, one-way links; no pump).
- New path against Part V's engine, passive cell, J = 0, h_s = 1, burst: identical (max |d dh| = 0; predecessor's run,
  `runs\old_predecessor\d1check.json`). With drift J = 0.10, h_s = 1, the same time step: identical (max |d dh| = 0, G 18.6074 in
  both; `runs\d1check2.json`). (in-model)
- Static check of the mass factor (`runs\t_cells.json`): at rest across a density step (s1 = +0.2 or s2 = -0.3, J = 0, clamp raised
  1e-3), m K (h - h_ref) is constant to 0.4 % / 0.3 % (discretisation of the 10-nm edge); K (h - h_ref) varies by 9 % / 18 %.
- Cells (`runs\t_cells.json`): every K value of BRIEF3 4.3 and 4.6 reproduced to 6 figures; 0.10901 V and 0.27252 V per unit sigma
  reproduced. G0's brief lengths give a fundamental 0.999996 f0. **G1's brief lengths give 0.99920 f0**; my code's own cut is
  135.947 / 85.222 / 135.947 nm (357.115 nm, 0.08 % shorter). The matrix uses the brief's lengths as required; D5/D6 use my cut.

## D2. Control on GI and the common matrix (MATRIX.md, matrix.json)
Control, GI without viscosity (in-model; `runs\matrix_lin.json`, Q1grid):
- Threshold J_th = 0.14859 (240 cells), 0.14812 (480), 0.14790 (960). The differences halve with the grid (first order, from the
  clamp treatment), so the limit is 0.14790 - 0.00022 = 0.1477 (inferred, extrapolation). Brief: 0.1477. At 240 cells the code is
  0.6 % high.
- Regenerative gain of a small CW at the carrier at 0.7 of the threshold: +10.28 dB (240), +10.48 (480), +10.56 (960); limit about
  +10.6 dB (inferred). Brief: about +10.6 dB. The shortfall at 240 cells (0.3 dB) is the grid's numerical damping.
- Viscous GI: J_th = 0.16390 (Part I quotes 0.165 with kinetic viscosity, band 0.154-0.169: inside); regenerative gain +10.80 dB;
  A1 = 0.0093 (Part I: 1-dB compression at about 1 %).
Main results (viscous; in-model):
| cell | J_th | M_th | drift at 0.7 / v_F | slowest wave at 0.7 / v_F | regen dB | G at 0.7 | A1 |
|---|---|---|---|---|---|---|---|
| GI | 0.16390 | 0.1639 | 0.267 | 2.064 | 10.80 | 21.29 | 0.0093 |
| G0 | 0.10755 | 0.2195 | 0.175 | **0.966** | 11.42 | 17.30 | 0.0126 |
| G1 | 0.11922 | 0.1984 | 0.194 | 1.206 | 10.85 | 18.17 | 0.0111 |
- **Main cell: G1.** G0's slowest wave at 0.7 J_th is 0.966 v_F, below the Fermi velocity: G0 is outside Part I's Landau ceiling
  (BRIEF3 4.3 rule). (Inviscid G0 would give 1.027 v_F; the working cells are viscous.)
- Inviscid G0 and G1: the first mode to grow is the THIRD (f = 2.96 f0), at J_th 0.07036 (G0) and 0.08363 (G1); viscosity damps it
  and moves the threshold to the fundamental. The fundamental alone would pass its threshold at J = 0.07497 (G0, M 0.153,
  f = 0.968 f0) and 0.09320 (G1, M 0.155, f = 0.967 f0) without viscosity (`runs\fund_th.json`).
- Q5 (bursts of A1, bits 1,0,0,1,1,0; R1 read): a '1' reads |Z| = 0.170 (G1; 0.158 GI, 0.183 G0); the next '0' slot still reads
  0.0113 (6.7 % of a '1'; GI 9.4 %, G0 4.9 %), the slot after 0.0005; a '1' after a '1' reads 2 % more than after a '0'. Largest
  fluid speed 0.180 (G1), 0.274 (GI), 0.161 (G0).
- Q4: G1's gain falls 1 dB at A1 = 0.0111, 2.4 dB at 0.0197, 6.3 dB at 0.05; the phase lags 13 deg more at 0.0197 than at small
  signal (compression turns the phase). No Q4 case of G0 or G1 reaches the fluid-speed ceiling (G1 0.319 at A = 0.05); GI passes it
  at A = 0.03 (0.436).
- Decay rate at 0.7 J_th: GI -0.047, G0 -0.060, G1 -0.054 per unit (response times 17-21 units = 4-5 ps).
- Resonance width (FWHM/f0) at 0.7 J_th: GI 0.065, G0 0.080, G1 0.070 (at J = 0: 0.21, 0.28, see MATRIX.md); peak at 0.995 f0
  (GI, G0) and 0.990 f0 (G1). Across 0.90-1.10 f0 the phase turns by about 140 deg at 0.7 J_th.
- Q6 (G1): both S gates -0.1: -0.18 dB, -28.4 deg; +0.1: -2.23 dB, +20.0 deg; source gate alone -0.1: -0.15 dB, -31.6 deg; +0.1:
  -2.21 dB, +22.4 deg; drain gate alone +-0.1: < 0.3 dB, < 3 deg. No case passes the threshold.
- Q7/Q8 (G1, 0.7 J_th): a swing of h_ref under the source S gate gives 0.21 of the drain answer of the same clamp drive (+25 deg),
  under the drain S gate 0.57 (-8 deg); a top-gate swing gives 1.047 of the clamp drive at -0.1 deg: feeding the clock through the
  top gate is, in this model, the same as feeding it at the source clamp (4.7 % stronger, same phase).
- Grid check of the main cell (`runs\grid_g1.json`): G1 viscous at 240 / 480 cells: J_th 0.11922 / 0.11910, regenerative gain
  10.85 / 10.92 dB, source gate -0.1: -0.15 dB, -31.6 deg / -0.06 dB, -32.4 deg; +0.1: -2.21 dB, +22.4 deg / -2.34 dB, +22.2 deg.
  The 240-cell numbers hold to about 0.1 dB and 1 deg.
- Time domain vs linear: G1 at A = 0.002, 18.094 / -96.4 deg (time domain, 400 units, settled to 6e-6) against 18.171 / -96.1 deg
  (linear); the 0.4 % is the onset of compression at A = 0.002.

## D3. Phase control by the S gates (main cell G1; viscous; J = 0.7 J_th = 0.083456 of the unshifted cell)
(a) The map (in-model; `runs\d3map_lin_G1.json`, 289 points, linearised step; `runs\d3map_a1_G1.json`, 81 points at A1 = 0.0111,
time domain 200 units; G0: `runs\d3map_lin_G0.json`).
- No point of the G1 map (sigma1, sigma2 in -0.4..+0.4) passes the threshold: the slowest decay rate anywhere is -0.0076 per unit
  (unshifted: -0.054). 33 of 289 points pass the Landau ceiling (slowest wave against the drift below v_F): exactly those with
  one gate or both at -0.4 (rest density 0.6 under it). The fluid-speed ceiling is not reached (drift alone: max 0.13; at A1 the largest fluid
  speed over the map is 0.245, margin 0.43).
- **The source-side S gate does the work; the drain-side gate does almost nothing.** Small-signal cuts (dB / deg against the
  unshifted cell): source gate alone -0.2: -2.8 / -54; -0.1: -0.15 / -32; +0.1: -2.2 / +22; +0.2: -4.7 / +34; drain gate alone
  -0.2: -1.2 / +4; +0.2: -0.7 / -5. Both gates together act like the source gate alone (a little weaker).
- The phase saturates: over the whole usable map it spans only -60 to +43 deg (the cell is one resonance; detuning it by
  the density turns the phase by less than +-90 deg, and the gain falls as it turns). The gain peaks (+0.36 dB) near
  sigma1 = -0.05: the unshifted cell sits slightly off its own resonance at 0.7 J_th (peak at 0.995 f0, Q3).
- With a '1' drive (A1) the picture is the same, a little compressed: source gate -0.2 / -0.1 / +0.1 / +0.2: -2.7 dB / -47,
  -0.5 / -28, -1.5 / +25, -3.7 / +39 (against the unshifted cell at A1). 12 of the 81 A1 points had not settled to 1 % in
  200 units (the slow, low-density corners; worst 8 %).
- G0 (small signal): the same shape (source gate -0.1: +1.0 dB / -30 deg; +0.1: -2.6 dB / +17 deg) but 273 of 289 points
  are outside the Landau ceiling (all but the raised-density corner), because G0 is already outside it unshifted.
(b) Equal-gain pairs (in-model + inferred; `code\d3_analyze.py`, `runs\d3b_G1.json`; cubic interpolation of the map to a
0.005 grid; usable = decay rate at least half the unshifted cell's, slowest wave >= v_F; equal = within 0.1 dB):
- best gain +0.36 dB (sigma1, sigma2 = -0.05, -0.02).
- within 3 dB of the best: largest phase difference **77 deg**, at -2.6 dB: (-0.185, +0.085) at -52 deg and (+0.115, -0.02) at
  +25 deg; swing 0.30 in sigma on the source gate = **82 mV** (5-nm gate, parallel plates; Part V's field work suggests about
  twice that).
- within 6 dB: **95 deg** (-0.26, +0.315) / (+0.24, -0.04), swing 0.50 = 136 mV. Anywhere usable: 101 deg (-7.3 dB).
- smallest swing for 45 deg at equal gain (gain >= -3 dB against the unshifted cell): 0.14 = 38 mV. 90 deg at equal gain
  is not reachable with gain >= -3 dB.
- G0, ignoring the Landau ceiling (`runs\d3b_G0_nolandau.json`): 74 deg within 3 dB with a swing of 0.22 = 24 mV (2-nm gate);
  93 deg within 6 dB (41 mV). Respecting the ceiling, G0 has only 16 usable points and 10 deg.
(c) Chains (arithmetic + in-model): with 77 deg per cell at equal gain (3 dB), 180 deg needs 180/77 = 2.3 -> **3 cells per bit**
(2 cells if 6 dB of gain may be given up: 2 x 95 = 190 deg).
Direct check (in-model, `runs\d3c_chain.json`, `code\d3c_chain.py`): three G1 cells in series with Part V's one-way link (gain
1/|T_A| = 0.0745, delay one carrier period), small CW at the first clamp, each cell in setting A (-0.185, +0.085) or B (+0.115,
-0.02) (single cells: |T| 13.420 / 13.420, phases -148.0 / -71.1 deg; 76.9 deg apart). Measured against the product of the single-cell
responses: ABB 0.026730 at +69.5 deg (predicted 0.026842 at +69.8), BBB 0.026793 at +146.4 (0.026843 at +146.8); each cell switched
from A to B turns the output by 76.8 deg at equal size (within 0.1 dB), as predicted: phases add. AAB was settled only to 3 % and
**AAA had not settled in 260 units (27 % change over the last 8 periods)**: the low-density setting A is slow (decay rate -0.025 to
-0.032 per unit at the neighbouring map points, 31-40 units = 8-10 ps per cell), and three such cells in series take longer than several slots. Turning
AAA into BBB gives 3 x 76.9 = 231 deg, not 180; 180 deg with three equal steps needs 60 deg per cell.

## D4. A half adder by phase control (main cell G1, 0.7 J_th; design + in-model; `code\d4_ha.py`, `code\d4_read.py`)
Why this design (inferred from D3): one cell turns the phase by at most 77 deg at equal gain within 3 dB, so the chain design
(each bit 180 deg) needs 3 cells per bit, 6 in series, and each cell needs 14-40 units (3-10 ps) to answer; D3(c) shows three slow
cells in series do not settle in several slots. The interferometer needs only a phase difference, not 180 deg: two arm cells fed by
the same clock, bit a on arm A's source S gate, bit b on arm B's, their drains joined at the clamp of a SUM cell through links whose
delays differ by half a carrier period (A - B). The SUM cell answers 2 sin(dphi/2) of one arm when the bits differ and nothing when
they agree: the null at (0,0) and (1,1) needs no equal gain, only two equal arms. CARRY cannot come from a linear sum of the two arm
waves; it comes from a two-cell chain (bit a on the first cell, bit b on the second; phases add, states 2 phi0, phi0 + phi1,
2 phi1), read along an axis with a threshold.
- Cells: four (noisy runs) or five (noise-free: separate chain cell Ca) G1 cells, all at J = 0.083456 (0.7 J_th), viscous.
- Arm levels (design d2, chosen from the noise-free run over d1): source S gate sigma1 = -0.1 for '0' and +0.1 for '1', drain gate 0;
  swing 0.2 = 54.5 mV (parallel plates). Small signal: -0.15 dB / -31.6 deg and -2.21 dB / +22.4 deg (54 deg apart);
  at A1: -0.54 dB / -27.5 deg and -1.47 dB / +24.9 deg (52 deg). d1 (both gates, (-0.2,-0.15)/(+0.1,-0.1), 73 deg) lost because its
  slow '0' state (decay rate -0.029) leaves too much in the next slot.
- Links (Part V's one-way link; loss of my choice): arm -> SUM gain 0.072, delay one carrier period (A) and 1.5 periods (B);
  A -> Cb gain 0.070, one period. S-gate switching: raised-cosine edge 6 units wide centred 54.0 units after each slot start
  (in the 11.7-unit gap between bursts). Clock: Part V's slot (58.58 units = 14.49 ps), burst on for 0.8 of the slot with 4-unit
  edges, in every slot, at the arm clamps. Bits: (1,1) (1,0) (0,1) (0,0) (1,0) (0,1) (0,0) (1,1).
- Read (fixed 21:31 in NOTES.md before any noisy run): phasor over the carrier period ending 54.864 units after the slot start;
  SUM = 1 if |projection on th_S| > c_S; CARRY = 1 if projection on th_C > c_C.
Noise-free, 8 slots (`runs\d4_nf.json`; the pattern once; I cut 16 to 8 for time):
| drive | SUM: smallest '1' / threshold / largest '0' (projection) | SUM cell |Z| in zero states | CARRY gap (of the mean chain level) | largest fluid speed |
|---|---|---|---|---|
| A1 = 0.0111 | 0.1218 / 0.0636 / 0.0054 | (1,1): 0.002-0.005; (0,0): 0.039-0.048 | 0.089 (0.56 of 0.158) | 0.230 (margin 0.46) |
| 0.0197 | 0.1819 / 0.0960 / 0.0100 | (1,1): 0.002-0.005; (0,0): 0.040-0.046 | 0.149 (0.64 of 0.235) | 0.265 (margin 0.38) |
- Something is left over between slots: in a (0,0) slot that follows a slot in which the arms differed, the SUM cell still holds
  0.04-0.05, a third of a '1', but almost all of it lies across the SUM axis (projection <= 0.005 at A1). It is the memory of the
  cells (response time 14-26 units against a 58.6-unit slot) and of the switching; this run does not separate the two (inferred).
- The SUM read from the chain alone is weak (noise-free gap 0.035 at A1, 0.055 at 0.0197, a quarter of the chain level).
With noise (in-model; `runs\d4_noisy_a1.json`, `runs\d4_noisy_a197.json`, counts in `*_counts.json`; rule of 21:31 unchanged;
rows of 8 slots, 0.7 J_th; each batch also ran one noise-free row, which reproduced the rule's run to within 1 % of the margins):
| drive | noise | slots | wrong SUM | wrong CARRY | wrong SUM read from the chain | lowest right level SUM / CARRY | largest fluid speed |
|---|---|---|---|---|---|---|---|
| A1 = 0.0111 | 0.00384 | 64 (8 rows x 8) | 3 | 1 | 12 | 0.02 / 0.01 | 0.260 |
| A1 = 0.0111 | 0.00768 | 32 (4 x 8) | 8 | 2 | 8 | 0.13 / 0.01 | 0.289 |
| 0.0197 | 0.00384 | 64 | 1 | 0 | 6 | 0.42 / 0.34 | 0.296 |
| 0.0197 | 0.00768 | 32 | 2 | 1 | 6 | 0.14 / 0.18 | 0.317 (margin 0.26) |
(Lowest right level: distance of the closest right decision from the threshold, in units of the noise-free distance; 1 = as clean
as noise-free, 0 = on the threshold.) The same noise seeds were used at both drives.
- **Part V's 0.0197 serves better than A1**: the clamp noise does not shrink with the drive, so the larger clock gives a larger
  signal over the same noise; at 0.0197 the arm cells are compressed by 2.4 dB, but the phase control survives compression (D3(a):
  52 deg at A1, and the noise-free SUM margin at 0.0197 is 1.5 times A1's) (inferred).
- Even at 0.0197 the half adder is not clean at thermal noise: 1 wrong SUM in 64 slots, and 2 wrong SUM + 1 wrong CARRY in 32 slots at
  twice thermal noise. These are counts, not rates.

## D5. The stack (STACKS.md; in-model `runs\d56_lin.json`, `runs\d56_td.json`; arithmetic for volts and heat)
Cells with G0's proportions cut to the carrier by my code (2/2/2 gives 109.97 / 68.94 / 109.97 nm, = G0); viscous; J = 0.7 J_th.
| stack | cell nm | wave/v_F S, gap | J_th (M_th) | drift / v_F | slowest / v_F | regen dB | umax CW 0.0197 | source gate -0.1 / +0.1 (dB/deg) | both -0.1 / +0.1 | mV per 0.1 | heat vs GI |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2/2/2 (G0) | 288.9 | 1.142, 1.202 | 0.10755 (0.220) | 0.175 | **0.966** | 11.42 | 0.196 | +1.05/-29.8, -2.62/+17.4 | +1.76/-21.0, -2.67/+10.3 | 10.9 | 0.43 |
| 3/3/3 | 312.6 | 1.231, 1.318 | 0.11126 (0.211) | 0.182 | 1.050 | 11.23 | 0.208 | +0.58/-31.0, -2.51/+19.4 | +0.98/-25.2, -2.55/+14.3 | 16.4 | 0.46 |
| 5/5/5 (G1) | 357.1 | 1.401, 1.530 | 0.11915 (0.198) | 0.194 | 1.206 | 10.90 | 0.232 | -0.06/-32.0, -2.29/+22.2 | -0.09/-28.7, -2.30/+19.7 | 27.3 | 0.53 |
| 10/2/2 | 325.0 | 1.261, 1.457 | 0.11440 (0.212) | 0.187 | 1.074 | 11.17 | 0.212 | +0.25/-32.4, -2.54/+21.1 | +0.35/-28.0, -2.51/+17.5 | 10.9 | 0.49 |
| 10/5/5 | 394.3 | 1.530, 1.763 | 0.12713 (0.194) | 0.207 | 1.323 | 10.69 | 0.249 | -0.48/-32.5, -2.15/+24.1 | -0.84/-30.4, -2.11/+23.7 | 27.3 | 0.60 |
| GI | 576.6 | 2.331 | 0.16390 (0.164) | 0.267 | 2.064 | 10.80 | 0.376 | - | - | - | 1 |
(The drain gate alone: < 0.6 dB and < 9 deg in every stack. In `runs\d56_lin.json` the "both" cases are keyed "both -0.2 / +0.2"
by a label slip in d56_lin.py (it adds the two shifts): the shift is 0.1 on each gate; STACKS.md labels them correctly.)
- Control: per unit sigma all stacks turn the phase alike (source gate +-0.1: 47 deg on 2/2/2 to 57 deg on 10/5/5). Per millivolt
  the stacks with 2-nm S gates (2/2/2, 10/2/2) need 2.5 times less voltage than those with 5-nm S gates (parallel plates).
- **Most control for least drift and heat, inside the Landau ceiling: 10/2/2** (Part I's top-gate dielectric over Part V's
  S gates): 54 deg for +-0.1 = +-10.9 mV (5/5/5: 54 deg for +-27.3 mV), drift 0.187 v_F, heat 0.49 of GI, slowest wave 1.074 v_F
  (inferred). 2/2/2 has the least heat (0.43) but is outside the Landau ceiling (0.966 v_F).
- **Clearest of the Fermi velocity: 10/5/5** (slowest wave 1.32 v_F, waves 1.53-1.76 v_F), then 5/5/5 (1.21). 3/3/3 (1.05) and
  10/2/2 (1.07) are only just above it; on these the local wave model is near where Part V found it not credible (BRIEF3 rule 14).
- Fluid speed with a CW of 0.0197: all S-gate stacks stay below 0.25 (margin >= 0.42); GI reaches 0.376 (margin 0.12).

## D6. The widths of the S gates (stack 5/5/5, the main cell's; STACKS.md; in-model `runs\d56_lin.json`)
| widths | stretches nm | J_th | regen dB | source gate -0.1 / +0.1 | drain gate -0.1 / +0.1 | both -0.1 / +0.1 |
|---|---|---|---|---|---|---|
| 50 % equal | 91.3 / 182.6 / 91.3 | 0.12147 | 10.84 | +1.37/-28.0, -2.64/+16.6 | +0.12/+3.3, -0.35/-3.5 | +1.77/-25.1, -2.77/+13.5 |
| 76 % equal (G1) | 135.9 / 85.2 / 135.9 | 0.11915 | 10.90 | -0.06/-32.0, -2.29/+22.2 | -0.29/+2.6, -0.19/-2.8 | -0.09/-28.7, -2.30/+19.7 |
| 90 % equal | 158.9 / 35.3 / 158.9 | 0.11767 | 10.90 | -0.65/-33.0, -2.10/+24.8 | -0.56/+1.7, -0.03/-1.8 | -0.95/-29.7, -2.05/+23.4 |
| 76 %, 1 : 2 | 90.0 / 84.6 / 179.9 | 0.12009 | 10.88 | +1.41/-28.1, -2.68/+16.6 | -0.92/+0.3, +0.20/-0.3 | +0.49/-24.4, -2.55/+16.7 |
| 76 %, 2 : 1 | 182.7 / 85.9 / 91.3 | 0.11757 | 10.87 | -1.06/-33.3, -1.91/+26.6 | +0.12/+3.4, -0.34/-3.5 | -0.72/-31.4, -1.95/+23.0 |
| one gate, drain half | 177.7 (gap) / 177.7 (S) | 0.12262 | 10.85 | - | -0.91/+0.3, +0.19/-0.3 | - |
- **Phase: a wide source-side gate** (2 : 1) gives the most phase for the least gain change: 60 deg between -0.1 and +0.1 with the
  two gains only 0.85 dB apart (inferred from the table).
- **Gain: a narrow source-side gate** (50 % equal, or 1 : 2) gives the largest gain swing: about 4.0 dB between -0.1 and +0.1
  (4.5 dB with both gates at 50 %), with 45 deg of phase.
- A drain-side gate does nearly nothing (one gate under the drain half: +-0.9 dB, 0.3 deg). The control sits at the source end,
  where the clamp's rest density and the local drift speed J/h_s change with the gate (inferred).
- Threshold and gain hardly change with the widths (J_th 0.1176-0.1226, regenerative gain 10.84-10.90 dB).

## What I did not do or could not check
- D4 noise-free ran 8 slots (the pattern once), not 16; the noisy runs are rows of 8 slots and half the requested slot counts
  (64 at 0.00384 and 32 at 0.00768 per drive, instead of 128 and 64). Reason: the time-domain engine costs 4-13 ms per step and a
  16-slot run is about 830 000 steps (`code\t_timing.py`). I used no graphics processor (it belongs to the other role).
- D3(a) with the '1' drive is on a 0.1 grid (81 points), not 0.05 (289); 12 of its 81 points had not settled to 1 % in 200 units.
- D3(b) for the A1 map was not done (cuts only); equal-gain pairs are from the small-signal map.
- CARRY was read from a two-cell chain only; the single-cell CARRY by gain (`code\d4_design.py`: best noise-free margin 0.20 of
  the (0,0) answer) and Part I's five-cell half adder were not run.
- The S-gate swing per bit is a static voltage; I did not model how a 1-THz wave output could deliver it. Arithmetic: the chosen
  swing is sigma = 0.2 (54.5 mV on a 5-nm S gate, 21.8 mV on a 2-nm one, parallel plates), held for a slot; a '1' wave at a clamp is
  a 1-THz density swing of 0.011, at a drain about 0.15-0.2 (Q5), so a wave would need a detector that turns it into a slot-long
  level of 0.2 under the gate (inferred).
- The in-model limits of BRIEF3 rule 14 hold for every number: the Galilean drift law of the released solver; whether the cell has a
  threshold at 353 K is open (Part I, Section 5); waves of 1.05-1.2 v_F (3/3/3, 10/2/2, G1 at low density) are close to where the
  local wave model stops being credible (Part V, Sections 3.3 and 8).
- The G1 lengths of BRIEF3 4.3 put its fundamental 0.08 % below the carrier (D1); not repaired, used as given.
- The D1 check with h_s not 1 has no independent reference: the mass factor was checked only by the static test (m K (h - h_ref)
  continuous) and by its zero effect at h_s = 1.
- The predecessor's G0 cut and its runs without the mass factor were not used (moved to `runs\old_predecessor\`).

## Processes
All started by me, all ended (each is the venv launcher plus its one python child): 11388 (failed at once, no cfg), 11776
(CKTEST rerun), 11876 (d1check2), 11996 (matrix_lin), 16884 (matrix_td G1), 18080 (d3map_lin G1), 7996 (d56_lin), 20216
(d3map_lin G0), 20076 (matrix_td2 GI,G0), 15496 (d4 noise-free), 18720 (d3map_a1 G1), 5420 (matrix_q5), 9324 (d3c_chain),
16720 (d56_td), 19840 (d4 noisy A1), 19856 (d4 noisy 0.0197), 8528 (fund_th), 9316 (grid_g1); short foreground runs t_cells.py,
t_timing.py, d3_analyze.py, d4_design.py, d4_show.py, d4_read.py, make_matrix.py, make_stacks.py. None is left running.
The predecessor's processes (4960, 13104, 15860) were not running when I started.
