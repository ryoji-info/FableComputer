# NOTES (phase role, second code, study3)

Predecessor (same role) worked 20:22-20:35 and was stopped by the orchestrating session. I (Opus 5.5) took over at 20:36.
Times are local.

## Processes (all started by me unless marked)
- predecessor's 4960 (CKTEST), 13104 (d1check), 15860 (matrix_lin): none running at 20:36 (checked: no python.exe at all).
- 11388: CKTEST rerun, failed at once (cfg file not written; Set-Content -Encoding refused by the shell). Gone.
- 11776: CKTEST regression rerun after the mass change (code\va_circ.py runs\cfg_CKTEST_mass.json), log runs\cktest_mass.log, 20:37.
- 11876: D1 check part 2 (code\d1check2.py), log runs\d1check2.log, 20:39.
- 11996: common matrix, linear parts (code\matrix_lin.py), log runs\matrix_lin.log, 20:40. Done 20:55.
- 16884: Q4 for G1 (code\matrix_td.py G1 400), log runs\matrix_td_G1.log, 20:47. Done 21:06 (A1 = 0.0111).
- 18080: D3 small-signal map G1 (code\d3map_lin.py G1), 20:50. Done 21:00.
- 7996: D5/D6 linear (code\d56_lin.py), 20:56. Done 21:02.
- 20216: D3 small-signal map G0 (code\d3map_lin.py G0), 21:01.
- (t_timing.py, t_cells.py: short foreground runs.)
- 20076: Q4 for GI and G0 (code\matrix_td2.py GI,G0 220), log runs\matrix_td_GI_G0.log, 21:03.
- 15496: D4 noise-free (code\d4_ha.py runs\cfg_d4_nf.json), log runs\d4_nf.log, 21:08. Done 21:29.
- 18720: D3 '1'-drive map (code\d3map_a1.py G1 200 0.1), 21:10. Done 21:23.
- 5420: Q5 (code\matrix_q5.py GI G0 G1), 21:12. Done 21:23.
- 9324: D3(c) chain check (code\d3c_chain.py), 21:23. Done 21:32.
- 16720: D5 time domain (code\d56_td.py 200), 21:23. Done 21:30.
- 19840: D4 noisy, drive A1 (code\d4_ha.py runs\cfg_d4_noisy_a1.json), log runs\d4_noisy_a1.log, 21:31.
- 19856: D4 noisy, drive 0.0197 (runs\cfg_d4_noisy_a197.json), log runs\d4_noisy_a197.log, 21:32.
- 8528: fundamental-only inviscid thresholds (code\fund_th.py), 21:32. Done 21:33.
(PIDs are those of the venv launcher; each starts one python child that ends with it.)

## Main cell
- Q1 (viscous): G0 J_th 0.107546 (M 0.2195); at 0.7 J_th the slowest wave sqrt(K_S) - J = 0.966 v_F < v_F -> G0 is outside the
  Landau ceiling -> **G1 is the main cell** (G1: slowest 1.206 v_F). (Inviscid G0 would give 1.027 v_F; the working cells are
  viscous, so the viscous Q1 decides.)

## Time budget
- The time-domain engine costs ~4 ms per step at 10 rows, 13 ms at 120 rows (t_timing.py); a 16-slot run is ~830 k steps.
  So I cut: D3(a) '1'-drive map on a 0.1 grid (81 points) instead of 0.05; D4 noise-free with 8 slots (the pattern once);
  D4 noisy runs as rows of 8 slots (see below). Said in the report.

## D4 design choices (21:07, before any D4 run)
- Interferometer for SUM (the map gives at most 77 deg between equal-gain settings within 3 dB, so 180 deg per bit needs
  >= 3 cells per bit in a chain; each cell's response time 1/|sigma| ~ 14-35 units is comparable to the 47-unit burst, so a
  long chain smears the bursts). CARRY (and a second SUM reading) from a two-cell chain Ca -> Cb with bit a on Ca and bit b
  on Cb (phases add: states 2 phi0, phi0 + phi1, 2 phi1).
- Two arm designs tried noise-free: d1 = (s1, s2) (-0.2, -0.15) for '0' / (+0.1, -0.1) for '1' (73 deg, 0.25 dB apart, both
  gates; slow state sigma -0.029); d2 = source gate only, -0.1 / +0.1 (54 deg, 2.1 dB apart; sigma -0.038 / -0.072).
- Link gains (loss of my choice): arm -> S 0.071 (d1) / 0.072 (d2) so that the S cell sees about A_clk when the bits differ;
  Ca -> Cb 0.084 (d1) / 0.070 (d2). Link delays one carrier period; B -> S half a period more (antiphase).
- S-gate switching: raised-cosine edge of 6 units centred 54.0 units after each slot start (in the clock-off gap 46.9-58.6).

## D4 noise-free result (runs\d4_nf.json, 21:29) and the choice
- Design d2 (source S gate only, sigma1 = -0.1 for '0', +0.1 for '1'; 54.5 mV swing) chosen: its SUM zero states stay near zero
  along the SUM axis (largest 0.005 at A1 against a smallest '1' of 0.122); d1's slow '0' state (decay -0.029) leaves up to
  0.042 against 0.135. CARRY gap d2 0.089 (A1) / 0.149 (0.0197). SUM read from the chain is weak (gap 0.035 / 0.055).
- Read time: the carrier period ending 54.864 units after the slot start (read index 6) for both the SUM cell S and the chain
  cell Cb, chosen from the noise-free run as the best of the seven candidates.

## D4 READ RULE (fixed 21:31, before any noisy run; code\d4_read.py, files runs\d4_rule_d4_nf_d1.json (drive A1 = 0.0111) and
## runs\d4_rule_d4_nf_d3.json (drive 0.0197))
- Phasor Z of the drain density over the carrier period ending 54.864 units after each slot start.
- SUM = 1 if |Re(Z_S exp(-i th_S))| > c_S. A1: th_S = -86.86 deg, c_S = 0.063558. 0.0197: th_S = -101.04 deg, c_S = 0.095962.
  (th_S = angle of the mean noise-free (1,0) phasor; c_S = midpoint between the largest noise-free zero-state and the smallest
  noise-free one-state value.)
- CARRY = 1 if Re(Z_Cb exp(-i th_C)) > c_C. A1: th_C = 290.5 deg, c_C = -0.049980. 0.0197: th_C = 273.5 deg, c_C = -0.048947.
  (axis that maximises the noise-free gap between (1,1) and the rest; threshold at the middle of the gap.)
- Second reading, reported apart: SUM from the chain, Re(Z_Cb exp(-i th_X)) > c_X (A1: 165.5 deg, 0.126189; 0.0197: 158.0 deg,
  0.197886).
- Every slot counts, slot 0 included. Wrong = decision differs from the truth (SUM = a XOR b, CARRY = a AND b).
- Lowest right level: distance of a right decision from the threshold, in units of the noise-free distance (SUM: of the smallest
  one-state; CARRY and chain SUM: of half the gap).
- Noisy rows: Cb fed from arm A (no separate Ca; Ca and A are the same cell with the same input, so the noise-free run is
  unchanged). Rows of 8 slots (the pattern once): at each drive 8 rows at 0.00384 (64 slots) and 4 rows at 0.00768 (32 slots),
  half the slots BRIEF/ROLE ask (time). Same noise seeds at both drives (paired comparison).

## What I took over and what I redid
- Took over: the copy of Part V's va\ package in code\ (unchanged files), code\p6core.py (new module: cells, rest profile,
  stiffness from the closed form, linearised one-step map, batched time-domain engine). Checked by reading it.
- The predecessor's regression result runs\va_circ_CKTEST_straight.json (copied code before any change): compared now
  with va_regcmp.py against Part V's stored result: max |dZ| 9.0e-16 (rel 3.2e-15), umax 8.9e-16, 0 bad flags differing,
  nsteps 188861 = 188861. Agrees to rounding.
- Redone: G0 lengths now exactly BRIEF3 4.3 (109.967 / 68.936 / 109.967), G1 added (136.056 / 85.290 / 136.056).
- Redone: the force term now carries the mass factor (code\va_h_core.py step_RMp, see CHANGES.md). Regression rerun.
- Predecessor's partial runs (old lengths, no mass factor) moved to runs\old_predecessor\ ; not used for results.
  Its d1check (J = 0 row) agreed exactly (max |d dh| = 0) with Part V's engine; its J = 0.10 row used a different
  time step in the two engines (m 1740 vs 1498), so it was no check; redone as d1check2.py with the same m.

## Checks (code\t_cells.py -> runs\t_cells.json)
- G0: K_S 0.240009, K_G 0.265803 (closed form) = brief. K_S(h_s 0.9) 0.262391, K_S(1.1) 0.221555 = brief.
  Brief lengths give fundamental 0.999996 f0. My code's own cut: 109.9666 / 68.9358 / 109.9666 nm (agrees).
- G1: K_S 0.361032, K_G 0.430923 = brief; K_S(0.9) 0.389291, (1.1) 0.337462 = brief.
  Brief lengths give fundamental 0.99920 f0 (0.08 % low); my code's cut: 135.947 / 85.222 / 135.947 nm (357.115 nm).
  Small difference, reported; the brief's lengths are used in the matrix as required.
- Volts per unit sigma: 0.10901 V (2 nm), 0.27252 V (5 nm) = brief.
- Static mass test: J = 0, S gate shifted (s1 = +0.2; or s2 = -0.3), clamp raised by 1e-3: at rest
  m K (h - h_s) varies by 0.41 % (0.30 %) along the cell (grid + 10-nm edge discretisation), K (h - h_s) by 9.1 % (18.4 %),
  i.e. the mass factor makes m K (h - h_ref) the continuous quantity, as BRIEF3 4.6 asks.

## Method
- Small-signal quantities (threshold, decay, CW response, Q6-Q8, the D3 map, D5, D6) by linearising ONE full time step of
  step_RMp (+ viscous stress) about the Newton steady state of the drifting cell: dense finite-difference Jacobian A;
  eigenvalues -> rates; response (zI - A)^-1 b at z = exp(i w dt). Exact small-signal limit of the time-domain code on the
  same grid and dt. Settling: the steady state is a Newton fixed point of the step map (residual < 1e-13); time-domain
  runs start from it.

## Results log (21:55)
- D4 noisy counts (rule of 21:31 unchanged): A1: 0.00384 SUM 3/64 wrong, CARRY 1/64; 0.00768 SUM 8/32, CARRY 2/32. 0.0197: 0.00384 SUM 1/64, CARRY 0/64; 0.00768 SUM 2/32, CARRY 1/32 (runs\d4_noisy_*_counts.json).
- grid_g1: G1 J_th 0.11922 (240) / 0.11910 (480).
- All processes ended; none running at 21:55 (checked: no python.exe).
- REPORT.md final at 21:56.
