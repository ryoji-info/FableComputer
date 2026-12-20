# CHANGES (gain role, study3, first code)

Source: `..\study\map\code\ha\` (Part V's first code with the map study's changes, listed in
`study\map\CHANGES.md`; those changes leave every job without the key `rowmat` unchanged) and `study\map\code\ref\`,
copied to `code\` on 19 December 2026 (by the first subagent of this role, 20:25). The copied files `ha_engine.py`, `ha_run.py`,
`ha_check.py`, `cc_cells.json` and the calibration files are **unchanged** (no line edited). Part V's regression job `reg` with the copy:
PASS at 1e-12, before (`runs\reg\reg.json`) and after the force-term change (`runs\reg2\reg.json`, max |dZ| 8.0e-16).

All of BRIEF3 Section 4 is added in NEW files; no line of the old code was edited:

| file | what | why |
|---|---|---|
| `code\ha\g_engine.py` (new) | class `GSim(ha_engine.Sim)`: reuses the old constructor (grid, K profile, links, noise tones, drive tables) and replaces `run()` and the MC boundary routine. Changes against `Sim.run` (MC branch): (1) drift current J per row, drain q = J per row; (2) friction `-(q - h J/h_s)/tau` instead of `-(q - h J)/tau`; (3) rest density `h_s = 1 + s1 W1 + s2 W2` (W1, W2 = the tanh shapes of Part V's pump profile, 10-nm 10-90 % edges), static or switching in time (`sig(t)`), with the stiffness `K = K0 f(h_s)`, `f(h) = [s(h n0)/s(n0)]^2 / h` from Part I's Eq. (1), **with g0 of Eq. (1) per node by the stretch the node lies in** (S stretch / gap; G0: 0.93436 / 1.24581, G1: 2.33589 / 3.11452; `code\chk\kcheck.py`); (4) `h_ref = h_s + g1 W1 + g2 W2 + g3` (AC gate swings for Q7 and Q8); the clamp is `h_ref(0) + drive + noise + links`, so it follows h_ref; (5) no pump term at all (p = 0); (6) output `y = h(L) - h_s(L)`; (7) a dead row is reset to h_s, q = J; **(8) the mass factor (BRIEF3 4.1, 4.6): the potential is `phi = m K (h - h_ref)` and the force term is `(h/m) (phi[b] - phi[a])/dx` in predictor and corrector, m = sqrt(h_s) (static or switched with h_s; not with the AC swing of h_ref). Old line `- sg*lam*h[a]*(phi[b]-phi[a])`, `phi = K (h - href)`; new `- sgn*lam*(h[a]/m[a])*(phi[b]-phi[a])`, `phi = m K (h - href)`; same in the corrector with hst, m1, K1.** (9) cells `G0`, `G1`, `GI` added to the cell table with BRIEF3 4.3's exact lengths and K. The version before (8) and (9) is kept as `g_engine_v0_nomass.py.txt`. | BRIEF3 4.1, 4.3, 4.5, 4.6 |
| `code\ha\g_lib.py` (new) | drivers: `mk` (per-row J, S-gate shifts and viscosity: inviscid rows get nu0 = 0 through the old per-row material path, which keeps Pi = 0 exactly), `cw` (settle without drive, then a continuous wave at any frequency with a 4-unit raised-cosine turn-on; phasor at the drive frequency over the last 2 drive periods; settle check = the same phasor 20 drive periods earlier), `growth` (free decay/growth rate of a seeded disturbance) | C1-C3 |
| `code\ha\g_passive_check.py` (new) | GSim with J = 0, h_s = 1 against the old Sim for a passive burst | C1 check |
| `code\ha\g_growth.py`, `g_cw.py`, `g_burst.py`, `g_mkq3.py`, `g_q1an.py`, `g_mkmap.py`, `g_growmap.py`, `g_mapan.py`, further `g_*.py` (new) | job scripts and analysis | runs |

Check of the new path (C1), after change (8): with J = 0, h_s = 1, no pump, a burst of 0.0197 in Part V's slot window, the drain series of GSim
and of the old `Sim` (MC, viscous, `pi_bc='odd'`) agree to 0.0 (bit for bit) on both cells `s2_2_2` (N = 99, npp = 750)
and `rec` (N = 99), and so do the largest speeds (`runs\passive_check2\passive_check.json`; m = sqrt(1) = 1 exactly).

Later changes (all in new files of this study):
- `g_engine.py`: design variants `G1w` (S stretches 0.6 / 1.4 of G1's) and `G1n` (1.4 / 0.6), same gap and K, for C3c.
- `g_burst.py` (inherited from the first subagent): (1) 21:12 fix: the slot mask `(j >= 0) & (j < nsl)` is now broadcast per time step (`[:, None]`); before, it crashed for more than one row and, for one row, zeroed the clock in the chunk spanning t = Tset (first ~1.1 unit of slot 0's rising edge; Q5 only, below 0.2 %); (2) the clock may go to a list of cells; (3) per-cell read offset `roff` and a stored scan of read offsets (`roff_scan`) instead of the series.
- `g_mkha.py`, `g_haan.py`, `g_onecell.py`, `g_matrix.py`, `g_mkq5.py`: job makers and analyses (new).

Round 2 (19 December 2026, from 22:10; record in r2\NOTES2.md):
- `g_engine.py`, class GSim: new keyword `yref` (default False). In `run()`, after `self._hsL = hs[..., N + 1]` the line
  `self._hrL = href[..., N + 1]` was added; `drain()` returns `h(L) - h_ref(L)` when `yref` is True, else `h(L) - h_s(L)` as before
  (old: `return self.h[..., self.N + 1] - self._hsL`). Why: BRIEF4 Section 2 defines the arm output as y = h(L,t) - h_ref(L,t). With
  yref False every round-1 job gives the same numbers as before (the added line only stores a value).
- New files: `g2_row.py` (arm rows: top-gate or clamp clock with Part V's slot window; S-gate levels per slot with a 6-unit raised-cosine
  edge centred 54.0 units after the slot start; 256-tone clamp noise per row seed, amplitude noiseA/16 per tone, Part V's band;
  phasors at the five read ends; static slowest wave of both states; optional traces), `g2_mk.py` (job maker: grid points, bit
  sequences, seeds), `g2_an.py` (BRIEF4 Section 4 read rule), `g2_grid.py` (grid table and choice), `g2_cw.py` (check of 5.4 and Q9).
  The 64-tone noise of `ha_engine.Sim` is not used in round 2 (noiseA = 0 passed to Sim); the 256-tone set enters through the clamp input.
- Cell variant `G1L101` (every stretch of G1 times 1.01, same K) defined in `g2_row.py` for E5.

Round 3 (19/20 December 2026, from 23:50; record in r3\NOTES3.md):
- `g_engine.py`, class GSim: class attribute `hook = None` added; in `run()`, right after `self.n += 1`, the two lines
  `if self.hook is not None: self.hook(self, hn, qn)` were added. Why: R7 and A3 need the place and time of the largest fluid speed
  and snapshots of h(x,t), q(x,t). The hook only reads the state. With hook None (every earlier job) nothing changes. Part V's regression
  PASS at 1e-12 before (r3\reg0) and after (r3\reg1); a round-2 row re-run with the new driver is compared with its stored result (r3\NOTES3.md).
- New `g3_row.py`: copy of `g2_row.py` with (1) the edge form per row ('E6' default = round 2's edge, 'E3', 'EH'; BRIEF5 Section 2;
  tested against the formulas by `code\chk\edge3.py`, r3\edge_check.json), (2) job key `track` (largest |u| with node and time,
  through the hook), (3) job key `profiles` (h - h_s and u on nodes 1..N+1 at given times). Without these keys it computes what g2_row.py computes.
- New `g3_e3.py`: copy of `g2_e3.py` with one addition, job key `traces` (drain waves of the 4 cells of one row).
- New `g3_an.py` (read rule with OR, BRIEF5 Section 3; SUM and CARRY through g2_an.py unchanged; wrong-slot lists), `g3_r1.py`, `g3_mk.py`,
  `g3_post.py` (analyses), `code\chk\edge3.py`, `code\launch3.ps1`.
