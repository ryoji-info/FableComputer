Model: Claude Opus 5.5

# Part VI, study3, round 2, second code (phase folder): report (final, 23:10)

Folder: phase\r2\ (REPORT2.md, GRID.md, grid.json, F1.md, NOTES2.md; job and result
files in r2\runs\). Code in phase\code\ (new in round 2: r2core.py, r2_grid.py,
r2_read.py, r2_mkcfg.py, r2_gridmd.py, r2_f1.py, r2_f1burst.py, r2_f1show.py, r2_f2.py, r2_q9.py, t_r2gpu.py, t_r2chk.py;
CHANGES.md section 3). The other role's folder was not opened.

Everything below is a model result with ideal clamps, ideal gate voltages and an ideal bias; nothing is built. "In-model" =
Part V's second code with the mass factor (CHANGES.md 1), G1 lengths 136.056 / 85.290 / 136.056 nm, 240 cells, viscous,
J_th = 0.119222 (round 1). Results outside the common grid (F1-F4, X1/X2) are one-code results.

## Summary
1. Common grid in full (10 points x 2 arms x 9 rows x 17 slots): every point right without noise, 0 wrong of 128 at thermal noise.
2. Nine points admissible; G06 not (fluid speed 0.408 > 0.386). Best by the rule: **G09** (0.5 J_th, source gate -0.20/+0.40,
   clock 0.060), F_S 12.22, F_C 10.97 (G10 10.93, a near tie; round 1's G01 3.43 / 3.21).
3. Test rows (counts): G09 0 wrong SUM, 0 wrong CARRY of 320 (0.00384) and 0, 0 of 160 (0.00768); G01 0, 0 of 320 but 12, 7 of 160.
4. Stronger clock, '1' further up and lower bias each raise F; together 3 -> 11, for a 164-mV swing (5 nm) and fluid speed 0.37-0.38.
5. F1: linear F is 6-41 % above the time domain, mainly from compression of the strong '0' state (0.52-0.80), which also cuts the
   noise gain; burst only at a late read end (G01); memory <= 5 %. Map: at fixed output size low bias wins and is faster.
6. F2: a 1 % longer arm leaves 16 % (G09) / 27 % (G01) of the SUM level for (0,0); a 13.5-mV trim brings G09 to 3.3 %.
7. F3: 10/2/2 gives F 11.4 / 10.9 with 2.5x less S-gate voltage, but its slowest wave is 1.06 v_F. F4: clamp clock, same adder.
8. X probes of the map: no gain inside the limits (X2 F 12.9 but fluid speed 0.438). Q9: a '1' leaves 0.016-0.034 steady at the
   drain, 6-30x less than an S gate would need.

## K0. Regression
- Before round 2 (in-model; `r2\runs\va_circ_CKTEST_K0a.json`, `code\va_regcmp.py`): against Part V's stored
  `va\va_circ_CKTEST_straight.json`: max |dZ| 9.0e-16 (rel 3.2e-15), max d umax 8.9e-16, 0 bad flags differing, 188861 steps in
  both. Agrees to rounding.
- Round 2 changed no file of Part V's code and not p6core.py (new modules only; CHANGES.md 3). The regression job runs only
  Part V's code path (va_circ.py, va_h_core.PEngine), which round 2 did not touch.
- After all round-2 runs (23:08; `r2\runs\va_circ_CKTEST_K0b.json`): the same figures (max |dZ| 9.0e-16, rel 3.2e-15; 0 bad flags;
  188861 steps). Agrees to rounding.

## K1. What the grid needs, and the checks of BRIEF4 5.4
- New engine `code\r2core.py` (R2Engine): clock through the top gate (h_ref swings by a(t) = A_clk E(t) sin(w0 t) at every grid
  point and at the clamp; the clamp follows h_ref), Part V's slot window in every slot (slot 58.58 units = 14.49 ps, my constant
  P.SLOT; on 0.8 of the slot; 4-unit edges); per-slot source-gate (and, for "both", drain-gate) levels switched by a
  raised-cosine edge 6 units wide centred 54.0 units after each slot start; y = h(L,t) - h_ref(L,t); noise as round 1.
  Phasors over one carrier period ending t_r = 38.864 ... 54.864 after each slot start (`code\r2_grid.py`).
- Graphics processor: the same 4-row job (switching gate, noise, top-gate and clamp clock) on CPU and GPU agrees to 1.3e-14
  relative (max |dy| 5.8e-15), plain and with a CUDA graph (`r2\runs\t_r2gpu.json`). Time: CPU 1.82 ms per step (4 rows); GPU
  with CUDA graph 0.83 ms per step, and about 0.7 ms per step for 180 rows (the whole grid, 863517 steps, in 610 s). One GPU
  job at a time; memory used well under 4 GB (the whole board showed 1.2 GB used with both roles running).
- **Q8 again** (in-model; `r2\runs\t_r2chk.json`): round 1's Q8 read h(L) minus the rest density. Linear: top gate / clamp =
  1.0471 at -0.10 deg (round 1: 1.047, -0.1 deg; reproduced). With y = h(L) - h_ref(L) the top gate gives 1.0545 at -3.07 deg
  (|T| = 19.161 at -99.19 deg against the clamp's 18.171 at -96.11 deg). Time domain with r2core (CW 0.002, 400 units, settled to
  2.5e-5): top gate y 19.080 at -99.55 deg, clamp 18.094 at -96.43 deg, ratio 1.0545, -3.12 deg (the 0.4 % below linear is the
  onset of compression, as in round 1).
- **G01 noise-free, top gate against clamp** (in-model; `r2\runs\read_tune.json`, `r2\runs\read_f4.json`): margins m_S / m_C at
  the five read ends: top gate 0.0772/0.0878, 0.0863/0.0950, 0.0932/0.0953, 0.0976/0.0949, 0.0866/0.0810; clamp 0.0760/0.0862,
  0.0849/0.0934, 0.0921/0.0960, 0.0967/0.0945, 0.0862/0.0805. Within 2 %; the SUM axis turns by 2-3 deg.
- **Noise** (`r2\runs\t_r2chk.json`; 10 seeds, a 17-slot row): rms / (A / sqrt 2) = 0.98 to 1.00 (A = 0.00384; the tone sum
  carries the size of one tone of amplitude A). Largest |normalised autocorrelation| for lags from 10 periods to the row length
  minus 50 periods: 0.37-0.46; no lag comes near 1 (Part V's evenly spaced first-code set would give -1 at 126 periods). The
  noise does not recur within a row.
- Settling: every arm row starts from the Newton steady state of its slot-0 levels (residual <= 2.8e-15); slot 0 is not counted.
- Seeds (fixed 22:15 in NOTES2.md before any run): tuning 100000 + 1000 p + 10 row + arm; test 500000 + ...; F3/F4/X 70x000 + ....

## K2. The grid (tuning rows: 1 noise-free + 8 thermal rows per arm, 128 counted slots; in-model, GPU; `r2\runs\arm_tune.json`)
| point | f | gates | s0 / s1 | A_clk | t_r | m_S | spread_S | F_S | m_C | spread_C | F_C | wrong S / C of 128 | umax thermal | slowest s0 / s1 (v_F) | adm. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G01 | 0.7 | src | -0.10 / +0.10 | 0.0197 | 50.864 | 0.0976 | 0.0285 | 3.43 | 0.0949 | 0.0295 | 3.21 | 0 / 0 | 0.283 | 1.164 / 1.206 | yes |
| G02 | 0.7 | src | -0.10 / +0.10 | 0.040 | 42.864 | 0.1210 | 0.0226 | 5.37 | 0.1226 | 0.0214 | 5.72 | 0 / 0 | 0.352 | 1.164 / 1.206 | yes |
| G03 | 0.7 | src | -0.10 / +0.30 | 0.0197 | 42.864 | 0.1220 | 0.0253 | 4.83 | 0.1307 | 0.0264 | 4.95 | 0 / 0 | 0.306 | 1.164 / 1.206 | yes |
| G04 | 0.7 | src | -0.10 / +0.30 | 0.040 | 38.864 | 0.1895 | 0.0175 | 10.85 | 0.1908 | 0.0208 | 9.18 | 0 / 0 | 0.360 | 1.164 / 1.206 | yes |
| G05 | 0.7 | src | -0.05 / +0.30 | 0.040 | 42.864 | 0.1735 | 0.0189 | 9.19 | 0.1741 | 0.0203 | 8.57 | 0 / 0 | 0.339 | 1.186 / 1.206 | yes |
| G06 | 0.7 | both | 0.00 / +0.40 | 0.040 | 38.864 | 0.1562 | 0.0193 | 8.10 | 0.1567 | 0.0170 | 9.22 | 0 / 0 | **0.408** | 1.206 / 1.294 | **no** |
| G07 | 0.5 | src | -0.20 / +0.20 | 0.030 | 38.864 | 0.1101 | 0.0215 | 5.11 | 0.1114 | 0.0205 | 5.42 | 0 / 0 | 0.301 | 1.184 / 1.262 | yes |
| G08 | 0.5 | src | -0.20 / +0.20 | 0.060 | 38.864 | 0.1502 | 0.0165 | 9.09 | 0.1506 | 0.0165 | 9.14 | 0 / 0 | 0.356 | 1.184 / 1.262 | yes |
| G09 | 0.5 | src | -0.20 / +0.40 | 0.060 | 42.864 | 0.1861 | 0.0152 | 12.22 | 0.1861 | 0.0170 | 10.97 | 0 / 0 | 0.367 | 1.184 / 1.262 | yes |
| G10 | 0.5 | src | -0.10 / +0.40 | 0.060 | 38.864 | 0.1701 | 0.0156 | 10.93 | 0.1703 | 0.0148 | 11.49 | 0 / 0 | 0.331 | 1.225 / 1.262 | yes |
- J = 0.083455 (0.7 J_th) or 0.059611 (0.5 J_th). Axes and thresholds (th_S, c_S, th_C, c_C), the lowest right levels and
  min(F_S, F_C) at all five read ends: GRID.md. No noise-free row has a wrong output at its chosen read end.
- "slowest" is the static slowest wave against the drift, min over the cell of sqrt(K h_s) - J/h_s, in units of v_F = 0.429.
  With the source gate only, the unshifted parts of the cell set it in the '1' state (1.206 / 1.262).
- The read end: early (38.9-42.9, inside the burst) for every point except G01 (50.9, after the window closes); the latest read
  end (54.9, during the gate edge) is the worst at every point.

## K3. The choice and the test rows
- Choice (written into NOTES2.md at 22:31, before any test row): admissible G01-G05, G07-G10; **best G09** (min 10.97; G10 10.93,
  G04 9.18). The rule decides between G09 and G10 by 0.04, well inside the statistical scatter of an rms from 128 slots
  (about 6 %, inferred); the rule was kept.
- Test rows (in-model; `r2\runs\cfg_test.json`, `r2\runs\arm_test.json`, read `r2\runs\read_test_arm_test.json`; time step
  as the tuning run, m = 1751; axes, thresholds, t_r frozen from grid.json):

| point | noise | rows x slots | wrong SUM | wrong CARRY | lowest right level S / C | spread S / C | umax | margin under 0.429 |
|---|---|---|---|---|---|---|---|---|
| G09 | 0.00384 | 20 x 16 = 320 | 0 | 0 | 0.79 / 0.75 | 0.0155 / 0.0166 | 0.371 | 0.135 |
| G09 | 0.00768 | 10 x 16 = 160 | 0 | 0 | 0.47 / 0.59 | 0.0358 / 0.0314 | 0.380 | 0.113 |
| G01 | 0.00384 | 320 | 0 | 0 | 0.25 / 0.17 | 0.0290 / 0.0288 | 0.295 | 0.312 |
| G01 | 0.00768 | 160 | 12 | 7 | 0.05 / 0.02 | 0.0603 / 0.0586 | 0.316 | 0.263 |
- The test spreads repeat the tuning spreads (G09 0.0155 / 0.0166 against 0.0152 / 0.0170). At twice thermal noise the spreads
  more than double (G09 2.3x / 1.9x) (in-model).
- G09 at twice thermal noise has F about 5.2 / 5.9 (margin over the twice-thermal spread, arithmetic) and no wrong slot; G01 at
  twice thermal noise has F about 1.6 and fails in 12 of 160 slots.

## K4. Q9: what a '1' leaves as a steady level (in-model; `r2\runs\q9.json`, `code\r2_q9.py`; CPU)
Unshifted G1, 0.7 J_th, CW clock through the top gate, 400 units, averages over the last 8 carrier periods (the 8 before agree to
3e-6):
| clock A | (i) h(L) - h_s | (ii) cell mean of h - h_s | (iii) K (h - h_ref) at the drain |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0.0197 | +0.0156 | +0.0073 | +0.0056 |
| 0.040 | +0.0335 | +0.0157 | +0.0121 |
- Without a clock the drifting rest state is h = h_s exactly (the friction term's form), so the numbers are what the wave adds.
- A later stage would need a steady shift of 0.2-0.5 under an S gate; the wave makes 0.016-0.034 at its own drain and half that
  on the cell average: 6 to 30 times too little (arithmetic). The steady rise grows a little faster than the clock (x2.15 for x2.03).

## F1. What the linear picture predicts (one code; F1.md, `r2\runs\f1_grid.json`, `f1_burst.json`, `f1_map_*.json`)
Method: linearised full step about each state; T_tg(f) = top-gate clock -> y and T_c(f) = clamp -> y on f0 +- 25 %; the
per-quadrature spread N of the one-period read from thermal clamp noise (64 tones of A/8, one per bin; read window response
included); F_pred = |T_tg(s1) - T_tg(s0)| A_clk / (2 sqrt(N0^2 + N1^2)) (in the linear picture F_S = F_C).
(a) Prediction against the tuning rows:
| point | F_pred | F_S / F_C | margin pred / m_S | spread pred / spread_S | dphase (deg) |
|---|---|---|---|---|---|
| G01 | 4.47 | 3.43 / 3.21 | 0.151 / 0.098 | 0.0338 / 0.0285 | 52.4 |
| G02 | 9.09 | 5.37 / 5.72 | 0.307 / 0.121 | 0.0338 / 0.0226 | 52.4 |
| G03 | 5.49 | 4.83 / 4.95 | 0.173 / 0.122 | 0.0315 / 0.0253 | 67.3 |
| G04 | 11.15 | 10.85 / 9.18 | 0.351 / 0.190 | 0.0315 / 0.0175 | 67.3 |
| G05 | 11.09 | 9.19 / 8.57 | 0.323 / 0.174 | 0.0292 / 0.0189 | 51.8 |
| G06 | 10.54 | 8.10 / 9.22 | 0.276 / 0.156 | 0.0262 / 0.0193 | 30.1 |
| G07 | 5.78 | 5.11 / 5.42 | 0.137 / 0.110 | 0.0236 / 0.0215 | 52.9 |
| G08 | 11.57 | 9.09 / 9.14 | 0.274 / 0.150 | 0.0236 / 0.0165 | 52.9 |
| G09 | 13.03 | 12.22 / 10.97 | 0.292 / 0.186 | 0.0224 / 0.0152 | 59.7 |
| G10 | 12.35 | 10.93 / 11.49 | 0.268 / 0.170 | 0.0217 / 0.0156 | 43.1 |
(b) Where they differ (per arm state; linear steady level |T|A, linear burst at t_r from the linearised map driven by one burst,
time-domain noise-free mean): **compression** is the main difference. The strong state (the '0', closer to resonance, |T| 11-20)
reads 0.52-0.80 of its linear burst level in the time domain; the weak state 0.76-1.00. The margin therefore falls to 0.39-0.82
of the linear margin. The spread falls too (to 0.56-0.91 of the stationary linear estimate), because a compressed cell also
amplifies the noise less; so F falls only to 0.59-0.94 of F_pred (inferred). The **burst** (window shorter than the cell's
settling) is a factor 0.93-1.03 at the chosen read ends, except G01 (t_r 50.9, after the window: 0.88 and 0.72) and G06's '0'
(0.87). **Memory** from slot to slot: the range of a state's level over its slots is <= 5 % of the level (G01 4.7 % / 3.4 %,
every other point <= 1.3 %).
(c) The map (bias 0.4-0.8 J_th, source gate -0.30 ... +0.50 in steps of 0.05; usable = slowest wave >= v_F and decay rate < 0;
F1.md):
- Per unit clock, F grows with the bias: best pairs 194 (0.4), 226 (0.5), 265 (0.6), 309 (0.7), 357 (0.8) per unit clock, each with
  the '1' at the map edge +0.50 (the optimum may lie beyond) and a swing of 136-191 mV.
- But the clock cannot grow freely: compression and the fluid speed are set by the size of the drain wave. Per unit drain
  amplitude of the stronger state, the low bias wins: 23.6 (0.4), 22.4 (0.5), 20.8 (0.6), 16.0 (0.7), 13.9 (0.8). The unshifted
  cell's |T|/N is 2.45 (0.4) to 3.44 (0.8): the gain grows faster with bias than the noise, but a high-gain cell reaches the
  fluid-speed limit with a smaller clock (inferred).
- Speed: the slower state's decay rate is -0.10 (0.4 J_th), -0.08 (0.5), -0.06 (0.6), -0.02 to -0.05 (0.7), -0.03 to -0.05 (0.8)
  per unit; the '0' state (density lowered) is the slow one. At 0.7-0.8 J_th a '0' at -0.25 or below passes the cell's own
  threshold or comes close (0.8 J_th: -0.20 gives +0.0001, -0.25 +0.007, -0.30 +0.014 per unit).
- Swing: at a fixed bias the figure of merit rises with the swing and saturates (0.5 J_th: 130 per unit clock with a swing of 0.2,
  193 with 0.4, 226 with 0.65). The phase difference saturates near 52-54 deg for the best pairs; the larger swing buys mainly
  a weaker, faster '1' state.
- The trade (inferred): low bias + large swing + strong clock gives the most F per unit output and the fastest cells, at the
  cost of voltage (164-218 mV on a 5-nm gate). G09 sits in that corner of the grid, and the time domain agrees (F within 6-16 %).

## F2. Unequal arms, linear (one code; `r2\runs\f2.json`, `code\r2_f2.py`; T = top-gate clock -> y at the carrier)
| point, state | 1 % longer cell | 1 % longer source S stretch | 1 % more bias current |
|---|---|---|---|
| G09 s0 = -0.20 | -0.85 dB, -6.46 deg | -0.37 dB, -2.88 deg | +0.08 dB, -0.47 deg |
| G09 s1 = +0.40 | +0.43 dB, -5.00 deg | +0.18 dB, -1.78 deg | +0.03 dB, +0.12 deg |
| G01 s0 = -0.10 | -1.71 dB, -7.95 deg | -0.74 dB, -3.71 deg | +0.09 dB, -1.29 deg |
| G01 s1 = +0.10 | -0.01 dB, -12.71 deg | +0.06 dB, -5.03 deg | +0.15 dB, -0.09 deg |
(G04 and G10 in f2.json.)
- Trim of the 1 % longer cell by an offset d on its source-side S gate (both bit levels moved by d): the phase error of the '0'
  state is taken out by d = +0.0495 (13.5 mV, 5 nm, parallel plates) at G09 and +0.0344 (9.4 mV) at G01. The '1' state of G01 needs
  +0.093 (25.4 mV); the '1' state of G09 (+0.40) cannot be trimmed within +-0.12 (its phase has saturated).
- Left on the difference port for equal bits, as a share of the SUM level |T(s1) - T(s0)|: G09 (0,0) 16.5 % before, 3.3 % after
  the trim; (1,1) 6.3 % -> 4.3 %. G01 (0,0) 27.0 % -> 15.5 %; (1,1) 21.3 % -> 13.8 % (what is left after the trim is the gain
  error, -1.17 dB at G01's '0').
- Against the read rule (inferred): the SUM threshold sits at about half the SUM level, so a 1 % mismatch uses a third (G09) to
  more than half (G01) of the SUM margin before trim. The bias current matters little (a common current feeds both arms
  anyway); the cell length, mostly through its source-side stretch, matters most.

## F3. The stack 10/2/2 (one code; `r2\runs\cfg_f3.json`, `arm_f3.json`, `read_f3.json`; tuning rows only)
G09's settings on round 1's 10/2/2 cell (my cut, 325.0 nm, J_th 0.1143968 from round 1 `runs\d56_lin.json`; J = 0.5 J_th =
0.057198; source gate -0.20 / +0.40; clock 0.060 through the top gate; seeds 703000+):
| stack | t_r | m_S | spread_S | F_S | m_C | spread_C | F_C | wrong of 128 | umax thermal | slowest s0 / s1 (v_F) | bit levels (mV) | swing (mV) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5/5/5 (G09) | 42.864 | 0.1861 | 0.0152 | 12.22 | 0.1861 | 0.0170 | 10.97 | 0 / 0 | 0.367 | 1.184 / 1.262 | -54.5 / +109.0 | 163.5 |
| 10/2/2 | 38.864 | 0.1800 | 0.0157 | 11.44 | 0.1801 | 0.0165 | 10.89 | 0 / 0 | 0.342 | **1.063** / 1.127 | -21.8 / +43.6 | 65.4 |
- The same half adder with 2.5 times less S-gate voltage (parallel plates: 0.1090 V per unit on 2 nm, 0.2725 V on 5 nm;
  arithmetic) and nearly the same F (-6 % / -1 %), a lower fluid speed, but the slowest wave only 6 % above the Fermi velocity,
  where the local wave model is close to not credible (BRIEF3 rule 14).

## F4. The clock at the source clamp (one code; `r2\runs\cfg_f4.json`, `arm_f4.json`, `read_f4.json`; tuning rows, seeds 704000+)
| G09 | t_r | m_S | spread_S | F_S | m_C | spread_C | F_C | wrong of 128 | umax |
|---|---|---|---|---|---|---|---|---|---|
| top gate | 42.864 | 0.1861 | 0.0152 | 12.22 | 0.1861 | 0.0170 | 10.97 | 0 / 0 | 0.367 |
| clamp | 38.864 | 0.1827 | 0.0144 | 12.72 | 0.1827 | 0.0148 | 12.35 | 0 / 0 | 0.366 |
- The same half adder: margins within 2 %, axes within 5 deg (th_S -4.4 against +0.8 deg), the same fluid speed. The spreads
  are 5-13 % lower at the clamp; the rows have other seeds, and an rms over 128 slots scatters by several per cent, so this run
  does not show whether the difference is real (inferred). With y = h - h_ref the top gate delivers 5.5 % more at -3 deg (K1).

## X. Two probes of the F1 map's suggestion (one code; tuning rows only; planned in NOTES2.md before the run; not part of the grid)
Job `r2\runs\cfg_extra.json`, result `arm_extra.json`, read `read_extra.json` (seeds 705000+, 706000+); 1 noise-free + 8 thermal
rows per arm, 128 slots; the same read rule.
| probe | f | s0 / s1 | A_clk | t_r | F_S | F_C | wrong of 128 | umax thermal | slowest s0 / s1 | admissible |
|---|---|---|---|---|---|---|---|---|---|---|
| X1 | 0.4 | -0.20 / +0.50 | 0.060 | 38.864 | 10.71 | 11.48 | 0 / 0 | 0.376 | 1.218 / 1.289 | yes |
| X2 | 0.5 | -0.30 / +0.50 | 0.060 | 42.864 | 12.89 | 12.52 | 0 / 0 | **0.438** | 1.135 / 1.262 | **no** |
- Neither beats G09 inside the limits: X2 has the largest F of any run here but passes the fluid-speed ceiling itself (0.438 >
  0.429); X1 stays inside (0.376) with F 10.7 / 11.5, at G09's level. In this corner the fluid speed, not the noise, is the
  binding limit (inferred): a lower '0' density raises the local drift speed J/h_s and the wave rides on it.

## What I did not do or could not check
- The grid and test rows ran on the graphics processor (checked against the processor to 1.3e-14 on a short job, not on a
  full grid row).
- F1's noise estimate is stationary and linear about each static state; it does not follow the switching or the compression.
  F1's map stops at s = +0.50 and -0.30, and several optima lie on that edge.
- F2 is linear only (no time-domain run of unequal arms); the trim of G09's '1' state was not found inside +-0.12.
- F3 and F4 have tuning rows only (as asked), no test rows.
- The S-gate voltages are by the parallel-plate rule (Part V's field work found about twice that on 2/2/2). The top-gate clock of
  0.060 is a swing of 6 % of the rest density under the top gate (16 mV on a 5-nm top gate by the same rule, ignoring the S gates
  below; arithmetic, not checked).
- BRIEF3 rule 14 holds for every number: Galilean drift law of the released solver; whether the cell has a threshold at 353 K is
  open (Part I, Section 5); waves near 1.06 v_F (10/2/2) are close to where the local model stops being credible.
- No cell follows a port: the ports are formed from the stored drain phasors (BRIEF4 Section 2); links, loading and a detector
  that would turn an output wave into an S-gate level are not modelled.

## Processes
All started by me (each PID is the venv launcher with one python child): 8832 (K0), 19268 (failed at once, no job file), 20308
(grid tuning, GPU), 4072 (checks), 18832 (F1 grid), 9324 (F1 map), 12908 (test rows, GPU), 9184 (F1 burst), 5236 (F2), 10816
(Q9), 19116 (F4, GPU), 4528 (F3, GPU), 12084 (X probes, GPU), 19276 (K0 again); foreground: t_r2gpu.py, r2_read.py, r2_gridmd.py, r2_f1show.py,
r2_mkcfg.py, va_regcmp.py. All have ended; no process of mine is running (checked at the end).
