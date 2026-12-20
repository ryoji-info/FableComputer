# CHANGES (phase role, second code)

Copied from Part V's package (`part5\package\fable-model-dualgate\va\`, all files) and `ref\sbg_ref.py` (placed in
`code\` itself) by the predecessor at 20:23. Unchanged except as listed.

## 1. code\va_h_core.py, step_RMp (the only change to Part V's code): the mass factor in the force term

BRIEF3 4.1 / 4.6: force (h/m) d[m K (h - h_ref)]/dx with m = sqrt(h_s). Since
(h/m) d[m K (h - h_ref)] = h d[K (h - h_ref)] + h K (h - h_ref) d(ln m), the existing well-balanced source is kept and one
term is added, at the half step and at the full step:

    old (after line 218):  srch = (0.25*(Kr+Kl)*(Hrr+Hl)*(Rr-Rl) + (Kr-Kl)*Xh)/dxc
    new (added):           lm = 0.5*log(Hsg);  srch -= kh*Hm*(Hm - hrh)*(lm[1:] - lm[:-1])/dxc
    old (after line 230):  qsm = ...; hsm = ...
    new (added):           lmh = 0.5*(lm[1:] + lm[:-1]);  srcf -= 0.5*(ka+kb)*hsm*(hsm - 0.5*(ra+rb))*(lmh[1:] - lmh[:-1])/dxc

Hsg is the static (or slowly switched) rest density with the ghost cells (clamp: hs0; drain: copy). m follows h_s, not an
h_ref swing. Where h_s = 1 the added term is exactly 0 (log 1 = 0), so Part V's results are unchanged bit for bit
(regression: runs\va_circ_CKTEST_straight_mass.json against Part V's stored file). step_LFp is not changed and not used.

## 2. New files (not changes of Part V's code)
- code\p6core.py: cells from a stack (closed-form K, fundamental cut to the carrier) or with fixed lengths (BRIEF3 4.3:
  G0, G1; GI); rest profile h_s = 1 + s1 W1 + s2 W2 with K = [s(h_s n0)/s0]^2/h_s per grid point; linearised one-step map
  (Lin); batched time-domain engine (TEngine) with static or switched S-gate shifts (raised-cosine edges, K and m moving with
  h_s), CW or slot-window clamp drive, band noise as PEngine, one-way links. Calls step_RMp for every step.
  Changes by me to the predecessor's version: make_cell(st_fixed=...), G0 with the brief's lengths, G1 added; Kpoly (used only for
  time-switched profiles) refitted on h_s 0.5-1.5 with degree 10 (relative error 1.5e-6; was 1e-3); TEngine options pk (switched
  profile re-evaluated every pk steps; D4 uses 8) and nzk (band noise evaluated exactly every nzk steps and linearly interpolated;
  D4 uses 16; error < 2e-4 of the noise). Static rows and all linear work use the exact closed form.
- scripts: t_cells.py, d1check2.py, matrix_lin.py, matrix_td.py, d3map*.py, d4*.py, d56*.py (see REPORT.md).

## 3. Round 2 (19 December 2026, 22:10 on; phase folder, r2\)
No change to Part V's code (va_*.py) and none to p6core.py. New files only:
- code\r2core.py: R2Engine, a batched time-domain engine for the arm rows of BRIEF4 Section 2 on 'cpu' or 'cuda' (float64,
  optional CUDA graph of one 32-step block). Clock through the top gate (h_ref swing a(t) at every grid point and at the clamp,
  dR and dr0 at t + dt/2, the clamp following h_ref: H0 = hs0 + a(t) + noise) or at the source clamp; Part V's slot window in
  every slot or CW; per-slot S-gate levels switched with a raised-cosine edge 6 units wide centred 54.0 units after each slot
  start; noise as round 1 (64 tones, bins of f0 +- 0.25 f0, exact every 16 steps, linear in between); profile (K, mass factor)
  re-evaluated every 8 steps as round 1; output y = h(L) - h_ref(L). Each step calls va_h_core.step_RMp unchanged.
  Check: the same job on CPU and GPU (plain and graph) agrees to 1.3e-14 relative (r2\runs\t_r2gpu.json).
- code\r2_grid.py (arm rows, phasors at the five read ends), r2_read.py (read rule of BRIEF4 Section 4), r2_mkcfg.py (job
  files, seed ranges), r2_gridmd.py (GRID.md), r2_f1.py, r2_f1burst.py, r2_f1show.py (F1), r2_f2.py (F2), r2_q9.py (Q9),
  t_r2gpu.py, t_r2chk.py (checks).
- One edit inside round 2: r2_grid.py takes the time step m from the job file (test rows use the tuning run's m = 1751).

## 4. Round 3 (20 December 2026, 00:00 on; phase folder, r3\)
No change to Part V's code (va_*.py), none to p6core.py and none to r2core.py (kept as the record of round 2).
**The defect (found by the orchestrating session, confirmed by me with code\t_r3edge.py, r3\runs\t_r3edge.json):**
r2core.R2Engine.prof_t, line 92: `k = torch.floor((t - self.tc) / self.slot) + 1`. Before the centre t_c of an edge, k is
still the old slot, the ramp variable u > 1 is clamped to 1 and the old level is returned; at t_c the level jumps by half
the swing and then follows the second half of the raised cosine (EH of BRIEF5).
**The repair, in the new module code\r3core.py (R3Engine, otherwise R2Engine of round 2):**
- line `k = torch.floor((t - self.tc + self.sh) / self.slot) + 1` with sh = half the edge width for E6 (3.0) and E3 (1.5)
  and sh = 0 for EH (round 2's form, kept selectable per row: `edge` = 'E6' (default) | 'E3' | 'EH'); the ramp variable
  `u = ((t - tc) - (k - 1) S + 0.5 te) / te` as before, with te = 6 (E6, EH) or 3 (E3).
- per-row slot scale x (BRIEF5 R5): slot, t_c, edge width, window edge (4x) and window span (0.8 slot) scale with x.
- clock mode 'none'; an optional external clamp drive per row from a table (links of BRIEF5 R3, fed from stored arm waves);
  the grid index and time of each row's largest fluid speed per recorded block.
Checks: levels_t = the BRIEF5 formula for E6, E3, EH to 0 (t_r3edge.json); R3Engine with EH steps bit for bit as R2Engine
(2 rows, 105696 steps, max |dy| = 0; r3\runs\t_r3chk.json); the full stored round-2 row G06 arm A, noise-free, again with EH
in job A (r3\REPORT3.md, the repair).
- New scripts: code\r3_rows.py (driver), r3_mkcfg.py (job files, seed ranges of r3\NOTES3.md), r3_read.py (read rules),
  t_r3edge.py, t_r3chk.py, and the scripts named in r3\REPORT3.md.
