# NOTES3 (phase role, second code, round 3)

Started 23:52 (19 Dec 2026, local). Model: Claude Opus 5.5. Read: ROLE3_SECOND.md, BRIEF3.md, BRIEF4.md, BRIEF5.md,
r2\REPORT2.md, CHANGES.md, r2\NOTES2.md. The other role's folder (study3\gain\) is not opened.

## Processes (all started by me; each PID is the venv launcher, its python child ends with it)
- 19200: R0 regression before any round-3 change (code\va_circ.py r3\runs\cfg_CKTEST_K0a.json), CPU, log r3\runs\k0a.log, 23:54.
  Done 00:01. va_regcmp against Part V's stored va_circ_CKTEST_straight.json: max |dZ| 9.0e-16 (rel 3.2e-15), umax 8.9e-16,
  0 bad flags differing, 188861 = 188861 steps. Agrees to rounding.
- (foreground) code\t_r3edge.py: level function test -> r3\runs\t_r3edge.json. Round 2's prof_t gives -0.20000 at
  t - t_c = -2, -1, -0.001 where the E6 formula gives -0.15981, -0.05000, +0.09984; from 0 on equal. I agree with the
  orchestrator's finding (my own test). New R3Engine.levels_t equals the formula for E6, E3, EH to 0.0e+00; round 2's
  function equals EH to 1.1e-16.
- (foreground) code\t_r3chk.py: R3Engine with EH against round 2's R2Engine, 2 rows (G06 A noise-free; G09 B thermal), CPU,
  122 units, 105696 steps: max |dy| 0, max d umax 0 (bit for bit). E6 against round 2: max |dy| 0.265 (G06, both gates).
- 7544: job A (code\r3_rows.py r3\runs\cfg_A.json), GPU + CUDA graph, m 1751, 1115 arm rows: R1 grid E6 (round-2 tuning
  seeds), G06/G09 noise-free with EH, D2 tuning rows, R2 test rows of D1, D2, G01, R3 arm rows of D1 (traces), R4 scan of
  arm B (1 % longer, d = -0.04 ... +0.10). Log r3\runs\A.log, 00:10. Stopped by me at 00:11 during set-up (1115 Newton
  solves; added a cache of steady states with equal cell, J, slot-0 levels), with its child 18060. No result written.
- 11560: job A again (same cfg), GPU, 00:11:47. Stepping from 00:12:40, about 273 s per 10 %.
- 5108: B2 (code\r3_b2.py), CPU, 00:14. Done 00:14:30 (r3\runs\b2.json).
- 18096: B1 (code\r3_b1.py 400), CPU, one thread, 00:14:49, log r3\runs\b1.log.
- 8228: R3 check (code\t_r3link.py): output cell fed from a stored arm wave against a direct coupled run with the round-1
  engine's link (p6core.TEngine), CPU, 00:22, log r3\runs\t_r3link.log.
- 18096 B1 done 00:27 (r3\runs\b1.json; table in md_B12.md).
- 13140: R0 after the round-3 code changes (va_circ.py r3\runs\cfg_CKTEST_K0b.json), CPU, 00:28. Done 00:36: max |dZ|
  9.0e-16 (rel 3.2e-15), 0 bad flags differing, 188861 steps. Agrees to rounding.
- 8228 done 00:41 (t_r3link.json: output phasors agree to 0.76 %).
- 11560 job A done 00:58:48 (2775 s). Read with code\r3_A.py -> read_A.json, rec_A.json, md_A.md, axes_r3.json.
  R1: every grid point admissible with E6 (G06 now 0.316); rule -> G09 (10.97), G10 10.93. D2 tuned: t_r 38.864, F 13.18 /
  13.26 / 13.23. R2 counts in md_A.md. R4 scan: best d = +0.100, at the edge of the scan (m_S still rising, m_C falling).
  Refinement by the rule around it: 0.095, 0.100, 0.105 (job B).
- 00:59 code\r3_links.py 1600 -> links_R3.npz/json (g_D 0.1611, g_P 0.0721); code\r3_mkcfg.py B 0.100 -> cfg_B.json.
- 11360: job B (code\r3_rows.py r3\runs\cfg_B.json), GPU, m 1783, 458 rows, 1318506 steps (R4 refinement + (c), R5,
  R6, R3 output cells, B3), 00:59:33, log r3\runs\B.log.
- 11360 job B done 01:29:14 (1761 s). Read with code\r3_B.py -> read_B.json, rec_B.json, md_B.md. R4 refinement: best
  d = +0.105 (min(m_S, m_C) 0.1754; 0.1753 at 0.100, 0.1746 at 0.095), again at the edge of what was run.
- 01:31 code\r3_bmd.py, code\r3_final.py -> r3\R3.md, r3\r3.json (115 records). No python process of mine running
  (checked by command line: none at all).
- Observation (00:22): round 1's p6core.TEngine.prof_t has the same slot-index form, k = floor((t - tc)/sl) + 1 (line 378),
  so round 1's switched rows (D4) also ran with the abrupt edge EH. Not repaired (round 1's record); not used in round 3
  except as the link reference in t_r3link.py, whose rows do not switch.

## Seed ranges of round 3 (fixed 23:58, before any round-3 run)
Arm A seed = base, arm B = base + 1. No seed of round 2 is used except the R1 grid repeat (round 2's tuning seeds
100000 + 1000 p + 10 r + arm, p = 1..10, r = 1..8), as BRIEF5 R1 asks.
- D2 tuning rows: 3010000 + 10 r (r = 1..8).
- R2 test rows: D1 3100000 + 10 r, D2 3200000 + 10 r, G01 3300000 + 10 r; r = 1..64 thermal, 101..164 twice thermal,
  201..232 three times thermal, 301..332 four times thermal (G01: r = 1..20 thermal, 101..110 twice thermal).
- R3 (D1 with output cells): arm rows 3400000 + 10 r (tuning r = 1..4 thermal; test r = 101..120 thermal, 201..210 twice
  thermal); output cells X_S seed 3450000 + 10 r, X_C 3450000 + 10 r + 1 (same r).
- R4 (unequal arms, D1): tuning 3500000 + 10 r (r = 1..8), test r = 101..120 thermal, 201..210 twice thermal.
  (Refined 00:20, before job B: R4 (c) runs three candidate offsets k = 0, 1, 2 (d* - 0.005, d*, d* + 0.005, d* = best of
  the 0.01 scan) with seeds 3500000 + 1000 k + 10 r; the noise-free pairs of job B choose d by the rule of R4 (b); only the
  chosen candidate's noisy rows are read.)
- R5 (slot scale): 3600000 + 100000 i + 10 r, i = 1 (x 0.5), 2 (x 0.75), 3 (x 1.5); r = 1..8.
- B3 (10/2/2): tuning 3900000 + 10 r (r = 1..8), test r = 101..120 thermal, 201..210 twice thermal.
- B1, B2, R6, R7: noise-free.

## Read rules
BRIEF4 Section 4 (SUM, CARRY) and BRIEF5 Section 3 (OR), as fixed by the briefs; R3 read as BRIEF5 R3. Implemented in
code\r3_read.py (written before any round-3 run is read).
