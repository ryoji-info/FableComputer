# NOTES2 (phase role, second code, round 2)

Started 22:10 (local). Model: Claude Opus 5.5. Briefs read: BRIEF3.md, BRIEF4.md, ROLE2_SECOND.md. The other role's folder
(study3\gain\) is not opened.

## Processes (all started by me)
- 8832: K0 regression before any round-2 change (code\va_circ.py r2\runs\cfg_CKTEST_K0a.json), log r2\runs\k0a.log, 22:13.

- (foreground, 22:15) code\t_r2gpu.py 20: same 4-row job on cpu / cuda / cuda+graph -> r2\runs\t_r2gpu.json.
- 19268: grid tuning run, failed at once (job file not yet written). Gone.
- 20308: grid tuning run (code\r2_grid.py r2\runs\cfg_tune.json), GPU (CUDA graph), log r2\runs\tune.log, 22:18.
- 4072: checks of BRIEF4 5.4 (code\t_r2chk.py 400), CPU, log r2\runs\t_r2chk.log, 22:19.
- 18832: F1 linear, grid points (code\r2_f1.py grid), CPU, log r2\runs\f1_grid.log, 22:22.

- 9324: F1 linear map (code\r2_f1.py map 0.4,...,0.8), CPU, one thread (OMP/MKL = 1), log r2\runs\f1_map.log, 22:26.
- 12908: test rows G01 + G09 (code\r2_grid.py r2\runs\cfg_test.json), GPU, log r2\runs\test.log, 22:31.
- 9184: F1 linear burst (code\r2_f1burst.py), CPU, 22:33. Done 22:36.
- 5236: F2 (code\r2_f2.py G01,G09,G04,G10), CPU, 22:33. Done 22:35.
- 10816: Q9 (code\r2_q9.py 400), CPU, log r2\runs\q9.log, 22:39.
(Each PID is the venv launcher; its python child ends with it. Children seen: 12548 (K0), 13500 (tune), 6128 (chk), 4624 (f1 grid).)

## Checks
- K0 before (22:22): va_regcmp of r2\runs\va_circ_CKTEST_K0a.json against Part V's stored va_circ_CKTEST_straight.json:
  max |dZ| 9.0e-16 (rel 3.2e-15), umax 8.9e-16, 0 bad flags differing, 188861 = 188861 steps. Agrees to rounding.
  Round 2 changes no file of Part V's code and not p6core.py: new modules only (CHANGES.md section 3).
- GPU vs CPU (t_r2gpu.json; 4 arm rows with switching S gate, noise, top-gate and clamp clock, 20 units, 17216 steps):
  max |dy| 5.8e-15 (relative 1.3e-14) plain and with CUDA graph; fluid speed 4e-15. Times: CPU 1.82 ms/step (4 rows),
  GPU plain 6.7 ms/step (launch-bound), GPU + CUDA graph 0.83 ms/step. -> GPU with CUDA graph, one job at a time.
- Q8 again (t_r2chk.json, linear): round-1 Q8 read h(L) - rest density: top gate / clamp = 1.0471, -0.10 deg (round 1: 1.047,
  -0.1 deg: reproduced). With y = h(L) - h_ref(L): 1.0545, -3.07 deg (|T_tg,y| = 19.161 at -99.19 deg; clamp 18.171 at -96.11).
- Noise (t_r2chk.json, 10 seeds, 17-slot row at 0.05 sampling): rms / (A/sqrt 2) = 0.98-1.00. Largest |normalised
  autocorrelation| for lags from 10 periods to the row length minus 50 periods: 0.37-0.46 (no lag near 1; Part V's evenly
  spaced first-code set would give -1 at 126 periods).

## Grid tuning result and the choice (22:33, written before any test row)
- r2\grid.json, r2\GRID.md written from r2\runs\arm_tune.json (m 1751, dt 0.0011544, 863517 steps, 180 arm rows, 610 s GPU).
- Admissible: G01-G05, G07-G10. G06 not admissible: largest fluid speed of its thermal rows 0.408 > 0.386.
- No wrong output in any noise-free row; 0 wrong SUM and 0 wrong CARRY in the 128 tuning slots of every point.
- **Best point by the rule: G09** (f 0.5, src, s0 -0.20, s1 +0.40, A_clk 0.060; t_r 42.864; F_S 12.22, F_C 10.97;
  min 10.97). G10 is a near tie (min 10.93), then G04 (9.18). The rule picks G09; I keep to it.
- Test rows next: G09 and G01, 20 thermal + 10 twice-thermal rows per arm, seeds 500000 + 1000 p + 10 row + arm, m = 1751
  (the tuning run's time step), axes/thresholds/t_r frozen in grid.json.

## Test rows (22:42; r2\runs\arm_test.json; read with the frozen axes of grid.json)
- G09: 0 wrong SUM, 0 wrong CARRY of 320 (0.00384); 0 and 0 of 160 (0.00768). Lowest right levels 0.79/0.75 and 0.47/0.59.
- G01: 0 and 0 of 320 (0.00384); 12 SUM and 7 CARRY wrong of 160 (0.00768).

## Later runs
- 19116: F4 + G01 clamp noise-free (code\r2_grid.py r2\runs\cfg_f4.json), GPU, 22:42. Done 22:49.
  G09 with the clock at the clamp: t_r 38.864, m_S 0.1827, m_C 0.1827, spreads 0.0144/0.0148, F 12.72/12.35, 0/0 of 128.
  G01 noise-free, clamp vs top gate: margins m_S/m_C at the five read ends within 2 % of each other (read_f4.json, read_tune.json).
- Q9 (10816, done 22:49): drain h - h_s +0.0156 (A 0.0197), +0.0335 (A 0.040); cell mean +0.0073, +0.0157; K (h - h_ref) at the
  drain +0.0056, +0.0121; no clock: 0 (the drifting rest state is h = h_s). Settled: previous 8 periods agree to 3e-6.
- 4528: F3 (code\r2_grid.py r2\runs\cfg_f3.json; G09 on 10/2/2, my cut, J = 0.5 x 0.1143968), GPU, 22:49. m 1783.
- Planned 22:51, before running: two one-code probes of the F1 map's suggestion, tuning rows only (no test rows), reported
  apart from the grid and not used for any choice: X1 = f 0.4, src, -0.20/+0.50, A 0.060; X2 = f 0.5, src, -0.30/+0.50, A 0.060
  (r2\runs\cfg_extra.json, seeds 705000+ and 706000+).

- F3 done 22:57: G09 on 10/2/2: t_r 38.864, F 11.44 / 10.89, 0/0 of 128, umax 0.342, slowest 1.063 / 1.127 v_F.
- 12084: X probes (code\r2_grid.py r2\runs\cfg_extra.json), GPU, 22:57.
- 19276: K0 again at the end (code\va_circ.py r2\runs\cfg_CKTEST_K0b.json), CPU, log r2\runs\k0b.log, 23:01.

- X probes done 23:05: X1 F 10.71 / 11.48, umax 0.376, admissible; X2 F 12.89 / 12.52, umax 0.438 (> 0.429), not admissible.
- K0 again done 23:08: same figures as before (max |dZ| 9.0e-16, 0 bad flags, 188861 steps).
- 23:10: REPORT2.md final. No process of mine running (checked by command line).

## Plan
- Round 1 J_th (G1, viscous, 240 cells) = 0.119222 (runs\matrix_lin.json). J = f J_th.
- New code: code\r2core.py (TEngine with device choice and the top-gate clock; y = h(L) - h_ref(L)); driver code\r2_grid.py.
- Seed ranges (fixed 22:15, before any run): tuning rows seeds 100000 + 1000*point + 10*row + arm (point 1..10, row 1..8,
  arm 0 = A, 1 = B); test rows 500000 + 1000*point + 10*row + arm (thermal rows 1..20, twice-thermal rows 21..30);
  F3/F4 tuning rows 700000 + 1000*k + 10*row + arm. No seed is used twice.
- Read rule: BRIEF4 Section 4, as written there (fixed by the brief before any run); implemented in code\r2_read.py.
