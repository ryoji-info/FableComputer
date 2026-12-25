# The model

This file writes out the model that the package runs, as the two codes implement it. Every equation, value and rule
below is taken from the code (file and function named with it) or from a stored file named with it. Nothing in it has
been built or measured. Model units are those of the codes; conversions to SI are made with the carrier at 1 THz.
Written on 20 December 2026 by the AI agent that assembled the package (Claude Opus 5.5), from the code.

"First code" (folder `gain/`) = Part V's first code (`gain/code/ha/ha_engine.py`, MacCormack) with the drift cell added
in `gain/code/ha/g_engine.py` (class `GSim`) and the drivers `g_lib.py`, `g_cw.py`, `g2_row.py`, `g3_row.py`.
"Second code" (folder `phase/`) = Part V's second code (`phase/code/va_h_core.py`, Richtmyer two-step) with the drift
cell added in `phase/code/p6core.py` (cells, linearisation `Lin`, engine `TEngine`), `r2core.py` (`R2Engine`, round 2)
and `r3core.py` (`R3Engine`, round 3). The two codes share no code except the closed form of the plasmon speed
(section 3). The folder names `gain` and `phase` are the names of the two subagents' roles in round 1 (gain control
and phase control); from round 2 on both codes worked on the same half adder by phase control.

## 1. Equations

Fields along the cell, 0 <= x <= L: density h (unit: the rest density), current q, fluid speed u = q/h, viscous
stress Pi. Both codes:

    dh/dt + dq/dx = 0
    dq/dt + d(q^2/h - Pi)/dx + (h/m) d[m K(x,t) (h - h_ref)]/dx = -(q - h J / h_s)/tau
    tau_ee dPi/dt + Pi = nu0 h du/dx
    h_s(x,t) = 1 + s1(t) W1(x) + s2(t) W2(x)
    W1 = 0.5 [1 - tanh((x - b0)/w)],  W2 = 0.5 [1 + tanh((x - b1)/w)],  w from a 10 nm (10-90 %) edge
    K(x,t) = K0(x) [s(h_s n0; C(x)) / s(n0; C(x))]^2 / h_s        (closed form at the local rest density)
    m = sqrt(h_s)                                                    (mass factor)
    h_ref = h_s + A E(t) sin(w0 t)   with the clock through the top gate;  h_ref = h_s otherwise

| item | first code | second code |
|---|---|---|
| momentum and continuity, MacCormack predictor/corrector with alternating direction | `g_engine.py` `GSim.run` (lines with `phi = m * K * (h - href)`) | — |
| momentum and continuity, Richtmyer two-step in balanced form, K term as flux 0.5 K h^2 plus source | — | `va_h_core.py` `step_RMp`, `_gh` |
| mass factor | `g_engine.py` `GSim._mass` (`USE_MASS = True`), force `(h/m) d(m K (h - h_ref))/dx` | `va_h_core.py` `step_RMp`: source `- K h (h - h_ref) d(ln m)/dx`, `lm = 0.5 log(Hs)` (lines marked P6) |
| friction with drift | `GSim.run`: `- dt (q - h J/h_s)/tau` | `step_RMp`: `-(Qm - Hm J/hsh)/tau` |
| viscous stress (Maxwell form) | `ha_engine.py` (Part V, unchanged), updated inside `GSim.run`; `pi_bc='odd'` | `va_h_core.py` `_visc` (split after the hydrodynamic step) |
| rest density h_s and shapes W1, W2 | `g_engine.py` `sgate_shapes`, `GSim._hsK` | `p6core.py` `grid`, `profile`; `r3core.py` `R3Engine.prof_t` |
| stiffness at shifted density | `g_engine.py` `kfac` with g0 of Part I's Eq. (1) per stretch (`G0STRETCH`, `g0_profile`) | `p6core.py` `Kclosed` (exact), `Kpoly` (degree-10 fit on h_s in [0.5, 1.5], relative error 1.5e-6, used in the time-switched engines) |
| source end x = 0, density and current | `GSim._bc`: h(0) = h_ref(0) + drive + noise + links (`clamp`) at the node x = 0, ghost h = 2 clamp - h(2); the current is mirrored evenly about x = 0 (ghost q = q(2)), which the mass balance there does not allow | `step_RMp`/`_gh`: H0 = h_s(0) + clock + noise (+ link drive) in the ghost cell, whose centre lies half a grid cell (0.7 nm in the main cell) outside x = 0; the current there is H0 times the fluid speed of the first cell; `r3core.py` `R3Engine.step` |
| source end, viscous stress: zero (a contact free of viscous stress, as in Part V) | `ha_engine.py` `_pi_ghost` with `pi_bc='odd'`: Pi mirrored with the opposite sign about the node x = 0, which keeps it small there, but not at zero | `_visc`: the ghost cell has the velocity of the first cell, so Pi on the face x = 0 relaxes to zero |
| drain end x = L | `GSim._bc`: q(L) = J at the node x = L; no condition on Pi (even mirror) | `_gh`: Q = J in the ghost cell, whose centre lies half a grid cell outside x = L; no condition on Pi (it follows from the ghost velocity J/h of the last cell) |
| output | `GSim.drain`: y = h(L) - h_ref(L) (`yref=True`, rounds 2 and 3; round 1: h(L) - h_s(L)) | `R3Engine.block`: y = h(L) - h_s(L) - clock (top-gate feed) = h(L) - h_ref(L) |

With J = 0 and s1 = s2 = 0 both codes reduce to Part V's codes without the pump; `gain/code/ha/g_passive_check.py` and
`phase/code/d1check.py` test that. (The regression job of section 8 runs Part V's own circuit, with its pump, through the
files taken over.)

## 2. Units and constants

| quantity | model value | at 1 THz | where |
|---|---|---|---|
| carrier f0 | 0.247350 per time unit | 1 THz | `ha_engine.py` `F0`; `va_h_core.py` `F0` |
| time unit | 1 | 0.24735 ps | `va_c_core.py` `UT_PS` |
| length unit | 1 | 576.62 nm | `ha_engine.py` `LU_NM` (this and its other values below in the case `1thz`, which every driver of this Part sets through the variable `T2_CASE`; the file's own default is `2thz`); `p6core.py` `L_NM` |
| velocity ceiling | 0.429 | 1.0e6 m/s | `va_h_core.py` `UCEIL`; `p6core.py` `VF_U` |
| momentum lifetime tau | 3.4359 | 0.85 ps | `ha_engine.py` `TAU`; `va_h_core.py` `TAU`; asserted in `g_lib.py` |
| viscosity nu0; relaxation tau_ee | 0.01544; 0.3356 | Part I's model at 353 K | `ha_engine.py` `NU0`, `TAU_EE`; `va_h_core.py` `NU0_353`, `TEE_353` |
| slot | 58.58 (second code 14.49 / 0.24735 = 58.5812) | 14.49 ps | `ha_engine.py` `SLOT`; `p6core.py` `SLOT` |
| rest density n0 | 1 | 1e12 cm^-2 | `sbg_ref.py` `N_OP` |
| speed unit s0 | speed under one gate on 10 nm | 2.3312e6 m/s | `p6core.py` `S0` |

Material per row (first code): `g_lib.py` `mat` gives every row tau = 3.4359, tau_ee = 0.3356 and nu0 = 0.01544 for a
row with viscosity, nu0 = 0 for a row without. Every run of the first code passes these lists per row (also the
jobs of rounds 2 and 3, where every row has viscosity). The second code sets nu0 and tau_ee per row from the same
two constants (`r3core.py` `R3Engine.__init__`).

## 3. Cells

| cell | name in the paper | stack (top / S / back, nm) | lengths S, gap, S (nm) | K over S; gap | where |
|---|---|---|---|---|---|
| G1 | main cell | 5/5/5 | 136.056, 85.290, 136.056 | 0.361032; 0.430922 | `g_engine.py` `E.CELLS['G1']`; `p6core.py` `G1` |
| G0 | cell on 2/2/2 (Part V's) | 2/2/2 | 109.967, 68.936, 109.967 | 0.240009; 0.265803 | `g_engine.py` `E.CELLS['G0']`; `p6core.py` `G0` |
| GI | Part I's cell | one stretch | 576.62 | 1 | `g_engine.py` `E.CELLS['GI']`; `p6core.py` `GI` |
| G1L101 | arm B 1 % longer (Section 7.1) | 5/5/5 | 137.417, 86.143, 137.417 | as G1 | `g2_row.py` (first code); job `phase/r3/runs/cfg_B.json` (second code) |
| G1w, G1n | unequal S-gate widths (round 1, C3c) | 5/5/5 | 0.6 / 1.4 of 136.056 on the source side | as G1 | `g_engine.py` |

K = (s/s0)^2 with the plasmon speed of Part I's Eq. (1), s = vF (1 + g)/sqrt(1 + 2g), g = 2 e^2 kF/(pi hbar vF C),
kF = sqrt(pi n), and parallel-plate capacitances C = eps0 eps_z/d, eps_z = 3.32 (`sbg_ref.py` `speed_eq1`, `cap`). Over
an S stretch C = cap(d_top) + cap(d_S); over the gap C = cap(d_top) + cap(d_S + d_back) (`p6core.py` `make_cell`). The
first code carries the factor g0 = g(n0) per stretch (`g_engine.py` `G0STRETCH`: G1 2.33589 over S, 3.11452 over the
gap; G0 0.93436, 1.24581; GI 9.34357) and the shifted stiffness `kfac(h) = [s(h)/s(1)]^2 / h` with g = g0 sqrt(h); the
second code evaluates `Kclosed(h, C)` from the capacitance directly. The checks `gain/code/chk/kcheck.py` and
`phase/code/t_cells.py` compare the two forms. The pump edge of S gates is 10 nm (10-90 %) in both codes
(`E.PEDGE_CELL`, `p6core.py` `PEDGE_NM`). Gate voltage per unit shift: `p6core.py` `make_cell` `vS = e n0 / cap(d_S)`.

## 4. Drive, slot, levels and noise

| item | first code | second code |
|---|---|---|
| clock | `g3_row.py` `clock`: A W(t) sin(w0 t), W from `ha_engine.window` (on 0.8 of the slot, raised-cosine edges 4 units, scaled by the slot factor `fs`) | `r3core.py` `R3Engine.clock`: the same window (`span = 0.8 slot`, `edge = 4 x`) |
| clock feed | job key `feed`: `top` (h_ref swing through `gsw`, at every point) or `clamp` | row key `clk.mode`: `tg`, `clamp` or `none` |
| bit levels | `g3_row.py` `sig`: level lv0 or lv1 per slot (`bits`), switching edge centred (j-1) S + 54 after the first slot's start | `r3core.py` `levels_t`: the same edge, `EDGE` table |
| switching edge E6 (design) | `edge_w`: raised cosine, 6 units wide | `EDGE['E6'] = (6.0, 3.0)` |
| E3; EH | 3 units wide; old level before the centre, then E6 (round 2's abrupt form in the second code) | `EDGE['E3']`, `EDGE['EH']` |
| noise | `g3_row.py` `noise`: (A/16) sum of 256 tones, f_k = f0 (1 + 0.25 linspace(-1, 1, 256)), phases from the row's seed (`g2_row.tone_phases`); A = n x 0.0038 | `r3core.py` `R3Engine.__init__`: 64 tones of A/8, one at a random place in each of 64 bins of f0 +- 0.25 f0, phases random (numpy `default_rng(seed)`); A = n x 0.00384; evaluated exactly every 16 steps and linearly in between |
| settling | `Tset = 150` units with drift and slot-0 levels before slot 0 | Newton steady state of the slot-0 levels (`p6core.py` `Lin.steady`) |
| grid; time step | 99 cells (200 for GI), 400 steps per half carrier period (`npp`; 750 in round 1) | 240 cells; dt = TP/m, m from `p6core.py` `dt_for` or the job (1751 for the main cell); rest profile every 8 steps (`PK`) |
| phasor | `g_lib.py` `ph`: Z with y = Im(Z e^{i w0 t}) over one carrier period ending at the read end | `r2core.py` `fitZ` over one carrier period; `r3core.py` `slot_phasors` |
| read ends | 38.864, 42.864, 46.864, 50.864, 54.864 after each slot start (`g3_row.py` `TR5`) | the same (`read_ends` in the jobs) |

## 5. Bias and designs

Threshold J_th of the unshifted main cell with viscosity: 0.11950 (first code), 0.11922 (second code) (Table A2 of the
paper; stored in `gain/matrix.json`, `phase/matrix.json`). Bias J = f x J_th with each code's own threshold.

| label | name in the paper | f | levels s0, s1 (source-side S gate) | clock A | read end | where |
|---|---|---|---|---|---|---|
| G09 = D1 | final design | 0.5 (J = 0.05975 first; 0.059611 second) | -0.2, +0.4 | 0.06 | 42.864 (both codes) | `gain/r3/design3.json` `D1`; `phase/r3/runs/axes_r3.json` `D1` |
| C6 = D2 | alternative design | 0.6 (J = 0.0717 first) | -0.05, +0.4 | 0.075 | 42.864 first, 38.864 second | `design3.json` `D2`; `axes_r3.json` `D2` |
| C1 ... C5, T in `control/` | the control without the drift current (Section 7.9 of the paper) | 0 | -0.2, +0.4 | 0.06, 0.08, 0.10, 0.12, 0.14; T: 0.14 | 38.864 first, 42.864 second (at 0.14) | `control/choice.json` |
| D, C, N in `control/source_rows/` | the final design and the control at two clocks, with the right number of conditions at the source end, and in the second code with the density at x = 0 itself (Section 6.11; D and C in both forms, N with the density kept) | 0.5, 0, 0 | -0.2, +0.4 | 0.06, 0.14, 0.12 | D: 42.864; C: 38.864 first, 42.864 second; N: 38.864 | `control/source_rows/read.json` |
| D, N in `control/ends/` | the final design and the control at two clocks, with every end of the cell put right and the density kept (Section 6.11, Table B10) | 0.5, 0 | -0.2, +0.4 | 0.06; 0.12 and 0.14 | D: 42.864; N: 38.864 at 0.12, 38.864 first and 42.864 second at 0.14 | `control/ends/first/`, `control/ends/second/` |
| G01 ... G10 | the ten grid points of round 2 (Table 2 of the paper) | | | | | `gain/r2/runs/grid/grid*.json`; `phase/r3/runs/arm_A.json` |
| C1 ... C6 | candidates of round 2's step E1 (first code) | | | | | `gain/r2/runs/e1/` |
| G0, G1, GI | the three cells of section 3 | | | | | |

Arm A carries bit a, arm B bit b; both arms share bias, clock and drain-side gate. The ports are Z_D = Z_A - Z_B and
Z_P = Z_A + Z_B.

## 6. The read rules

As written in Appendix C of the paper; implemented in `gain/code/ha/g2_post.py`, `g3_post.py` (first code),
`phase/code/r2_read.py`, `r3_read.py` (second code), `check/r3_myread.py` and `check/r3_myread2.py` (orchestrating
session) and `recount/recount.py` (this package, numpy only):

1. Drain phasor of each counted slot (1 ... 16) at each read end; slot 0 is not counted.
2. Z_D = Z_A - Z_B, Z_P = Z_A + Z_B.
3. SUM: theta_S = arg of the mean Z_D over the (1,0) slots; v_S = Re(Z_D e^{-i theta_S}); threshold c_S midway between
   the smallest |v_S| with a != b and the largest |v_S| with a = b; margin m_S half the gap.
4. CARRY: v_C = Re(Z_P e^{-i theta_C}), theta_C scanned in 0.5 degree steps for the largest gap between the (1,1) slots
   and all others; OR: the same between the slots with at least one 1 and the (0,0) slots.
5. With noise, the axes and thresholds of the noise-free pair decide; spread = rms(noisy v - noise-free v) over all
   counted slots of a noise level; F = margin / spread; lowest right level = smallest distance of a right decision
   from its threshold in units of the margin.
6. Read end: the one of the five with the largest min(F_S, F_C) on the tuning rows; frozen.
7. Output cells (round 3): link gains g_D = A / max|Z_D|, g_P = A / max|Z_P| on the noise-free tuning pair; the
   cell behind a port is the main cell at the same bias, fed at its source end by the port signal times the gain
   (first code: `g3_e3.py`; second code: `r3_links.py` writes the link tables, `r3core.py` `extdrive` reads them).
8. Trim (round 3): offset d on both levels of arm B's source-side gate, d from -0.04 to +0.10 in steps of 0.01, then
   0.005 around the best (best d = +0.105 in both codes).

## 7. Where the codes differ in implementation

| item | first code | second code |
|---|---|---|
| scheme | MacCormack, 99 cells | Richtmyer two-step, 240 cells |
| K at shifted density | `kfac` with g0 per stretch (exact) | degree-10 polynomial in h_s - 1 (relative error 1.5e-6) |
| noise | 256 evenly spaced tones (repeats with a sign change after 510 carrier periods) | 64 tones at random places in 64 bins |
| start of a row | settles 150 units | Newton steady state |
| zero viscous stress at the source end | odd mirror about the node | velocity of the ghost cell. Density and stress together are one condition too many while the fluid flows out of the cell there; each scheme settles that in its own way: the second code sets the density half a grid cell outside x = 0, the first keeps the stress at x = 0 small, but not at zero. Most of the difference between the two codes comes from this end of the cell. With the right number of conditions, and in the second code with the density at x = 0 itself, they agree to about 2 % (paper, Section 6.11; `control/source_forms.py`, `control/source_closure.py`, `control/source_rows.py`). When the smaller errors at both ends are put right as well, they agree within 1.3 % in the waves and 0.9 % in the fluid speeds of the final design and the control (paper, Tables B11 and B12; `control/ends/`) |
| drain current | at the node x = L | half a grid cell outside x = L; in the final design this makes 10 to 15 % of the difference in the wave for unequal bits (paper, Section 6.11; `control/ends/`) |
| device of the large jobs | processor; in `control/` the graphics processor | graphics processor (CUDA graph), checked against the processor to 1.3e-14 on a test job (`phase/code/t_r2gpu.py`; result `phase/r2/runs/t_r2gpu.json`) |

## 8. What the package checks

See `README.md`: the regression job of Part V with each code (the changed engines still give Part V's stored result),
one stored noise-free row pair of the final design re-run with each code, the recount of the counts from the stored
rows, the orchestrating session's check scripts in `check/`, the control without the drift current in `control/`, and the
runs at the ends of the cell in `control/ends/`.
