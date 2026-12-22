# The model

This file writes out the cell model that the package runs, as the code implements it. Every equation, value and rule
below is taken from the code and the stored files named with it; where a statement comes from a run log or a task file,
that file is named. Nothing in it has been built or measured. Model units are those of the codes; a conversion to SI is
given with the carrier at 1 THz.

"First code" = the files in `ha/` (engine `ha/ha_engine.py`, runner `ha/ha_run.py`). "Second code" = the files in
`va/` (engine `va/va_h_core.py` on `va/va_c_core.py`, circuit driver `va/va_circ.py`), written by another agent and
sharing no code with the first, except the closed form of the cell (section 2).

## 1. What is modelled

One cell is a short stretch of graphene between metal gates, modelled as a one-dimensional electron fluid along the
stretch, 0 <= x <= L. The cell has three stretches, source to drain: an S stretch (over the source-side S gate), a gap
(over the gap between the two S gates, where the back gate reaches the sheet) and an S stretch (over the drain-side S
gate). The top gate T1 enters only through the capacitance it adds to each stretch, which sets the wave speed there.
The two S gates carry the pump: the rest density under them swings at twice the carrier, the two ends in antiphase.
The source end of the cell is a clamp (the density is imposed); the drain end is closed. The output is the density at
the drain. Cells are coupled by links, which are formulas, not circuits. The pump, the clamps, the links, the inputs
and the noise are ideal sources in the model.

## 2. Units and the cell

| quantity | model value | at 1 THz | where |
|---|---|---|---|
| carrier f0 | 0.247350 per time unit | 1 THz | `ha_engine.py` `F0` |
| time unit | 1 | 0.24735 ps | `va_c_core.py` `UT_PS` |
| length unit | 1 | 576.62 nm | `ha_engine.py` `LU_NM` (case `1thz`) |
| speed unit | 1 | 2.3312e6 m/s | `va_c_core.py` `S0` |
| density | 1 = the rest density | 1e12 cm^-2 (operating point) | `ref/sbg_ref.py` `N_OP` |
| velocity ceiling | 0.429 | 1.0e6 m/s, the Fermi velocity | `ha_engine.py` `UCEIL`, `ha_tab.py` `UC` |
| momentum lifetime tau | 3.4359 | 0.85 ps | `ha_engine.py` `TAU` (case `1thz`) |
| viscosity nu0; stress relaxation tau_ee | 0.01544; 0.3356 | the record's values at 353 K | `ha_engine.py` `NU0`, `TAU_EE`; `va_h_core.py` `NU0_353`, `TEE_353` |
| drift current J | 0 | none | `ha_run.py` (`Sim(..., J=0)` by default) |
| carrier period TC; pump period TP | 1/f0 = 4.0428; TC/2 | 1 ps; 0.5 ps | `ha_engine.py` `TC`, `TP` |
| slot | 58.58 (second code: 14.49 ps / 0.24735 ps = 58.5812) | 14.49 ps | `ha_engine.py` `SLOT`; `va_circ.py` `S` |
| a '1' at a source | clamp amplitude 0.0197 | | `ha_jobs.py` `A1`; `va_mk.py` `a_in` |

`ha_run.py` asserts `TAU == 3.4359`, `NU0 == 0.01544`, `TAU_EE == 0.3356` and the slot of the job before it runs.

**The cell** (`ha/cc_cells.json`, read by `ha_engine.py` at import; `CELLS['s2_2_2']` and `CELLS['sinf_2_2']`):

| cell | stack | lengths S, gap, S (nm) | K over S; over the gap | wave speed over S; gap / Fermi velocity | pump edge (10-90 %) |
|---|---|---|---|---|---|
| `s2_2_2` (dual, the design) | `2/2/2`: hBN under T1 2 nm, between sheet and S gates 2 nm, between S gates and back gate 2 nm | 109.967, 68.936, 109.967 (cell 288.869) | 0.240009; 0.265803 | 1.1421; 1.2019 | 10 nm |
| `sinf_2_2` (single layer) | `inf/2/2`: the same with the top gate's capacitance removed | 130.843, 82.023, 130.843 (cell 343.709) | 0.319649; 0.487298 | 1.3180; 1.6273 | 10 nm |

K is the stiffness of a stretch, the square of its wave speed in the speed unit. The closed form behind it is Part I's
Eq. (1) for the plasmon speed under a gate of total capacitance C, s = vF (1 + g) / sqrt(1 + 2 g), g = 2 e^2 kF /
(pi hbar vF C), kF = sqrt(pi n), n = 1e12 cm^-2 (`ref/sbg_ref.py` `speed_eq1`), with parallel-plate capacitances
C = eps0 eps_z / d, eps_z = 3.32 (`sbg_ref.cap`): over an S stretch T1 on 2 nm plus the S gate on 2 nm; over the gap
T1 on 2 nm plus the back gate on 2 + 2 nm; for the single layer the T1 term is dropped. K = (s / s0)^2 with s0 the
speed under a single gate on 10 nm. The proportions of the three stretches are 219.5 : 137.6 : 219.5 and the cell is
scaled so that its lossless fundamental is the carrier (`va/va_cell.py` `lengths`). The table `ha/cc_cells.json` was
written in the study by a script (`ha_cells.py`) that copied an earlier cell table and added the entry `inf/2/2`; that
script is not in the package because it carries absolute paths of the study. The second code computes the same cells
from the same closed form (`va/va_cell.py`, stored output `va/va_item0_cells.json`): for `2/2/2` its K and lengths
equal those of `cc_cells.json` to the last digit; for the single layer they agree to 1.4e-9 in K and 1e-7 nm in
length. The closed form is the one part the two codes share.

## 3. The equations

First code (`ha_engine.py`, docstring and `Sim.run`, scheme `'MC'` with `visc=True`, `pi_bc='odd'`, as `ha_run.py`
calls it):

    dh/dt + dq/dx = 0
    dq/dt + d(q^2/h - Pi)/dx + h d[K(x) (h - h_ref)]/dx = -(q - h J)/tau
    tau_ee dPi/dt + Pi = nu0 h du/dx,     u = q/h
    h_ref(x, t) = 1 + p P(x) E(t) sin(2 w0 t),     w0 = 2 pi f0

h is the density in units of the rest density, q the current, Pi the viscous (Maxwell) stress, p the pump depth, P(x)
the pump profile (section 4), E(t) the slot window of the cell (section 5) or 1 for a continuously pumped cell. The
pump term sin(2 w0 t) runs on one clock for the whole circuit (`pump_local_clock=False`). The initial state is h = 1,
q = J = 0, Pi = 0 (`seed=0`).

Second code (`va_c_core.py` docstring; `va_h_core.py` docstring and `step_RMp`, `_visc`): the same equations, written
with a static rest profile Hs(x) = 1 and h_ref = Hs [1 + p P(x) E(t) sin(2 w0 t)], the force term in a well-balanced
discrete form, and the stress added by operator splitting after the hydrodynamic step.

## 4. The pump and the clamp

**Pump profile** (`ha_engine.py` `profiles`): with b0 and b1 the ends of the first S stretch and of the gap, and the
tanh scale w = (10 nm) / (2 atanh 0.8) (10 nm = `pump_edge_default_nm` of both cells in `cc_cells.json`, `PEDGE_CELL`),

    P(x) = 0.5 [1 - tanh((x - b0)/w)] - 0.5 [1 + tanh((x - b1)/w)]

that is +1 over the source-side S stretch, 0 over the gap and -1 over the drain-side S stretch, with edges of 10 nm
(10 to 90 %). K(x) steps sharply between stretches (`T2_KEDGE_NM = 0`). Second code: the same profile from
`va_cell.spec` (`pump = [(None, l1, +1), (l1 + l2, None, -1)]`, `pedge = 10`), K steps of width 1e-4 nm.

**Clamp, the source end x = 0** (`ha_engine.py` `Sim.run`, MacCormack branch, and `_bc_mc`): the density at the
source node is

    h(0, t) = 1 + follow p P(0) E(t) sin(2 w0 t) + s(t) + n(t),     follow = 1

so the clamp follows the S gate under it ("the clamp follows the gate"). s(t) is the sum of the cell's own source drive
(section 6) and of its linked inputs (section 7); n(t) is the clamp noise (section 8). Mirror ghosts: h - clamp odd,
q even. The viscous stress is mirrored odd at the source (`_pi_ghost`, `pi_bc='odd'`): Pi = 0 at the clamp, a contact
free of viscous stress (the mirror leaves the value of the source node itself small, not exactly zero). The density and
Pi = 0 are both set at all times. While fluid flows out at x = 0 the equations take only one condition there; `source_end/`
runs both codes with one (paper, Section 5.9). The even mirror of q has the slope of q zero at x = 0, although the density
there moves and mass balance asks for dq/dx = -dh/dt: a smaller error of the grid, taken out in `source_end/ends.py`.

**Drain, x = L**: q = J = 0, a closed end (`_bc_mc`: q - J odd, h even, Pi even). The output is y(t) = h(L, t) - 1
(`Sim.drain`).

Second code: the clamp value `H0 = hs0 + fol PA0 sp0 + s` in `PEngine._one` (fol = 1, PA0 = p P(0)), ghost current
`H0 q[0]/h[0]`, drain current J; the stress at the source face relaxes with a zero velocity gradient (`_visc`)
from zero, so it stays zero: here, too, both conditions are set at all times. The grid of this code holds values in cells, and
H0 is the density of its ghost cell (`_gh`), whose centre lies half a grid cell outside x = 0 (0.6 nm on RM240);
`source_end/` sets it at x = 0 itself. In the same way the closed drain, q = J, stands in the ghost cell beyond x = L, half a
grid cell outside; `source_end/ends.py` puts it at x = L.

## 5. The slot window and the clock

`ha_engine.py` `window`: in each slot of length S = 58.58 a cell's window rises with a raised cosine over 4 units, is 1
until 0.8 S - 4, falls with a raised cosine over 4 units to 0 at 0.8 S, and is 0 for the rest of the slot:

    E = 0.5 (1 - cos(pi ph / 4))            for 0 <= ph < 4
    E = 1                                    for 4 <= ph < 0.8 S - 4
    E = 0.5 (1 + cos(pi (ph - 0.8 S + 4)/4)) for 0.8 S - 4 <= ph < 0.8 S
    E = 0                                    otherwise, and before the first and after the last slot

with ph the time inside the slot on the cell's own clock t - koff. A cell of level n has koff = n S / 3 (`ha_run.py`:
`koff = levels * SLOT / 3 + shift`; `levels` from the job file). The windows of successive levels are therefore
staggered by one third of a slot. A cell listed in the job key `cw` is pumped continuously, E = 1 (`ha_run.py`,
`gated[:, k] = False`). In the accumulator every cell but the register is shifted by one slot (`shift`, `ha_jobs.py`
`ac_row`). Second code: `va_h_core.py` `slot_env` and `PEngine.pump_env`, the same window (duty 0.8, edges 4 units,
offset level S / 3; `va_circ.py`).

The optional write enable `penv` (`ha_run.py`) multiplies the register's pump envelope by 1 - (1 - ratio) w(t) for a
window of `len` units every `every` slots; it was used only in the accumulator scans `acc2`, `acc3`, `acc4`, which
failed.

## 6. Inputs

`ha_run.py` `inp`: a source cell k with a stream `[bits, amp, k, dphi, tsh]` gets the clamp drive

    s_k(t) += b_j amp w(t - koff_k - tsh) sin(w0 t + axis + dphi)

in slot j of its own window w, with b_j = +1 (TRUE) or -1 (FALSE), amp = 0.0197, dphi = 0. The input axis is the
calibrated amplified axis of the gated cell (`ha/cal/*.json`, field `axis.psi_max_deg`, chosen by the grid N of the
job; or the job key `cal`):

| grid / cell | axis | P0 (link normalisation, section 7) | file |
|---|---|---|---|
| MC99, `s2_2_2` | 76.8937 deg | 4.689859 | `ha/cal/v3_MC99_750_s2_2_2_visc_odd.json` |
| MC159, `s2_2_2` | 76.4978 deg | 4.689837 | `ha/cal/v3_MC159_1200_s2_2_2_visc_odd.json` |
| MC99, `sinf_2_2` | 78.3568 deg = 76.8937 + (78.9832 - 77.5201) | 5.130744 | job key `cal`, from `ha/res/ha3_cal.json` (`ha_jobs.py` `ha3`, `r11x`) |

A constant line (T or F) is a source driven with the same bit in every slot. Every input and every constant is driven
in every slot. Second code: `va_circ.py`, signal `bits` under the cell's window, amplitude 0.0197, axis 75.6 deg
(`va_mk.py` `BASE`).

## 7. Links

`ha_engine.py` `Sim._link` (fan-in links), set up by `ha_run.py`: a link from cell i to cell j adds to the clamp drive of j

    s_j(t) += g [ y_i(t - d) - mean(y_i over the two carrier periods ending at t - d) ]
    g = 10^(-loss/20) / P0,     d = round(phase / 360 x 2 npp) time steps = (phase / 360) TC

with the loss in dB and the phase in degrees from the job file (`loss`, `deg`; default 270 deg). The NOT is the link
with phase 450 deg = 270 + 180 deg. A link is one-way and does not load the cell it reads. A cell that feeds two others
has two links from the same drain. In the headline runs (`f0`) every link has 10 dB; in the split-loss variant `f3b`
every gate-input link (the three inputs of each of the three gates) has 13 dB and the follower links 10 dB
(`ha_jobs.py` `ha_row`, `bal=True`); the first version `f3` put 13 dB on the fanned-out branches only (`FAN`) and is
unbalanced. A loss of `null` switches the link off (the register alone, `acc8`). Second code: `va_circ.py` (gain
10^(-loss/20) / P0 with P0 = 4.6428, delay round(phase / 360 x 2 m) steps) and `va_h_core.py` `PEngine._one` (true
running mean over `Kmean = round(2 TC / dt)` steps removed).

## 8. Noise

First code (`ha_engine.py` `Sim.__init__` and `_tables`): at the clamp of every cell (sources and constant lines
included)

    n(t) = (A / 8) sum_{k=1..64} sin(2 pi f_k t + phi_k),     f_k = f0 [1 + 0.25 (-1 + 2 (k - 1)/63)]

with the phases phi_k drawn once per job from `numpy.random.default_rng(noise_rng)`, uniform in [0, 2 pi), a new set for
every row and every cell. A = `noiseA` of the row: 0, 0.0038 ("thermal") or 0.0076 ("twice thermal"). The tones are
spaced by f0/126 and f_k = f0 (94.5 + k - 1)/126, so n(t) repeats with the opposite sign after 126 carrier periods
(8.70 slots).

Second code (`va_h_core.py` `PEngine.__init__`, noise block; set up in `va_circ.py`): 64 tones with amplitude
A / sqrt(64) = A / 8 each, A = 0.00384 or 0.00768, one tone in each of 64 equal bins of the band f0 +- 0.25 f0, at a
random place inside its bin, f_k = f0 - 0.25 f0 + 0.5 f0 (k + U_k)/64, with random phases; seed `seed0 + 97 j` for cell
j. Its tones are not evenly spaced, so its noise has no such recurrence.

## 9. Reading: the read rules

First code. `ha_run.py` computes, for every cell and slot, the drain phasor over one carrier period ending 8 time units
before the cell's window closes (`te = koff + j S + 0.8 S - 8`, `Z = 2i/ns sum exp(-i w0 t) y(t)` over the `ns` samples
of one period, so that y = Im(Z exp(i w0 t))), and the largest |u| = |q/h| of every cell over the whole run from t = 0
(nodes 1 to N + 1). The stored result holds `Zre`, `Zim` (cells x slots) and `umax` (per cell) for every row.

The read rules R1 to R8, word for word as `ha/RUNLOG.txt` records them, fixed at 01:07:13 UTC on 18 December 2026
before any half-adder, program or register run was started or read ("latch" is the register cell; "LG" is the
study's name for the predecessor of the first code; `rows.sigma_rule` is a function of an earlier package of the
study, not in this package):

    READ RULE AND TIE RULE, FIXED 2026-12-18 01:07:13 UTC, BEFORE ANY HALF-ADDER, PROGRAM OR LATCH RUN HAS BEEN STARTED OR READ:
     R1 Phasor: LG's read (drain phasor of each cell in each slot over one carrier period ending 8 units before the cell's window closes), unchanged.
     R2 Axis and unit: theta1 = arg( mean_j bit_j * Z_src,j ), L1 = | mean_j bit_j * Z_src,j | over all slots of the NOISE-FREE row of the same job (same grid,
        depth, cell), src = the first driven source cell (a in HA-1 and HA-2a, b in HA-2b). level = Re( Z exp(-i theta1) ) / L1 for every gated cell.
     R3 ONE SIGN RULE for all gated cells: level > 0 reads TRUE, level < 0 reads FALSE. No per-cell or per-gate fit. Links at 270 deg (sigma = +1 by rows.sigma_rule), NOT = 450 deg.
     R4 Tie rule: a majority of three inputs has no tie; an output with level exactly 0, non-finite, or in a row that died is counted WRONG.
     R5 Expected values: CARRY gate (AND) and its followers = a AND b; OR gate = a OR b; SUM gate (XOR) and its followers = a XOR b; programmable gate = MAJ(a, b, program bit);
        accumulator: a_{j+1} = a_j XOR b_j from the written a_0 (counted two ways: against the ideal sequence, and per transition against the read a_j).
     R6 Latch (continuous pump) read: phasor over one carrier period ending when the next level-1 gates open (T0 + j SLOT + SLOT/3); level = Re( Z exp(-i theta1) ) / ZL,
        theta1 as R2, ZL = mean |Z_L| of the noise-free row; level > 0 TRUE. Hold time = slots with b = FALSE over which the read a stays right.
     R7 Ceiling: largest |u| = |q/h| over ALL cells (latch included) and the whole run from t = 0; margin = 1 - umax / 0.429.
     R8 Lowest output level: the smallest |level| among the outputs that are RIGHT, per cell type, in units of L1 (= a source cell's '1').

HA-1 is the half adder, HA-2a the programmable gate, HA-2b the accumulator, HA-3 the single layer. The rules are
implemented in `ha/ha_tab.py` (`calib`, `levels`, `nwrong`, `lowest_right`, `ha1`, `pg`, `acc2`) and, independently, in
`recount/recount.py`. Two implementation details: `ha_tab.py` takes the axis from the first noise-free row of a job
(the programmable-gate jobs have one per mode), and for the accumulator's side outputs it counts the CARRY at C1 and
the SUM at S1 against a AND b and a XOR b with a the register's own read in that slot. The register's read time
(R6) is built into the job: the register's window shift `kL` (`ha_jobs.py` `ac_row`) makes its stored phasor end at
T0 + j S + S/3.

For the accumulator the rule for choosing a setting from each scan was fixed before the scan was read
(`ha/RUNLOG.txt`, 02:00:56 and 02:34:11 UTC); the setting 8.5 / 4 dB was chosen after reading and is labelled so
there (03:09:43 and 03:29:53 UTC).

Second code. Its read rule, word for word as `va/READ_RULE.txt` records it (fixed at 06:20:10 UTC on 18 December 2026,
before any circuit output of the second code existed; "VG", "VB" are earlier packages of the study, "VA" the second
code):

    VA READ RULE, fixed at Fri Dec 18 06:20:10 UTC 2026 BEFORE any circuit output of package VA existed (no va_circ_*.json exists at this time;
    not even the regression of item 1 has been started).

    Phasor: Z = drain-density carrier phasor of a cell in a slot = VG's / VB's read: least-squares fit (DC + 2 harmonics)
      on the last whole carrier period inside the plateau of the cell's own window (level n: window offset n S / 3,
      plateau from +4 to 0.8 S - 4 units), y = Im(Z e^{i w0 t}), absolute time. A continuously pumped cell is read in the
      window it would have if gated at its level (the latch L: level 0).
    Axis and unit level, per cell type (2/2/2 or single layer) and per pump depth, from VA's OWN noise-free plain row at the
      same depth on the same grid (source s -> c1 -> c2 -> c3 -> c4, every link 10 dB, phase 270, the source driven in every
      slot with the 8 bits 1 -1 -1 1 -1 1 1 -1, a '1' = clamp amplitude 0.0197 along the amplified axis 75.6 deg):
        phi = arg( sum_k b_k Z_s,k )      (b_k = +-1 the source's own bits, Z_s,k the SOURCE cell's phasor in slot k)
        so that the source reads its own bit;
        L = Re( Z e^{-i phi} )            for EVERY cell of every circuit at that depth (one rule, no per-cell, per-gate or
                                           per-level fit, no global sign other than the one fixed by the source);
        TRUE if L > 0, FALSE if L < 0. L exactly 0, a non-finite L, a missing read or a non-finite (dead) row = WRONG.
        L1 = median over the 8 slots of |L| of the level-1 cell c1 of that plain row: the unit level. Levels are quoted
        in units of L1 ("lowest correct level" = min over slots of L x expected sign / L1).
      Check (not a fit): every cell of the plain row must read the source's bit; any cell that does not is reported.
      The axis phi and L1 of the 2/2/2 cell at depth p are taken from the plain row in the noise-free half-adder run at p
      (RM240 for RM240 runs; RM360 runs use their own RM360 plain row) and applied unchanged to every noisy run, the
      programmable gate and the accumulator at that depth (the accumulator's latch at 0.1555 and its gated cells at their
      own depth: the axis of the gated cells' depth is used for ALL cells of that circuit). The single-layer cell uses its
      own plain row at each of its depths.
    Expected values (fixed now, from TASK.md): CARRY = a AND b, SUM = a XOR b at the gates and after every follower;
      programmable gate G = a OR b if P TRUE, a AND b if P FALSE; accumulator a_{k+1} = a_k XOR b_k from a0.

It is implemented in `va/va_tab.py`; the stored axes are `va/va_axis_*.json`. The second code reads its largest |u| per
cell over the whole run (`umax_run`, `va_circ.py`) and uses the same ceiling 0.429.

## 10. The two numerical schemes

**First code: MacCormack** (`ha_engine.py` `Sim.run`, scheme `'MC'`). Nodes j = 0 ... N + 2 with x_j = (j - 1) L/N;
node 1 is the clamp at x = 0, node N + 1 the drain at x = L, nodes 0 and N + 2 mirror ghosts. Predictor with a one-sided
difference, corrector with the opposite one-sided difference, the order of the two alternating every step (`flip`).
The stress Pi is advanced in the same predictor-corrector form. Time step dt = TP / npp. Double precision (`float64`)
throughout; device by the environment variable `HA_DEVICE` (`cpu`, the default, or `cuda`); `torch.set_num_threads(1)`.

| grid | N (grid cells along the cell) | npp (steps per pump period) | where |
|---|---|---|---|
| MC99 | 99 | 750 | job key `N`, `ha_jobs.py` `job` |
| MC159 | 159 | 1200 | job key `N` |

A row whose density leaves (0, inf) or turns non-finite is marked dead and frozen (`_check_dead`); no stored row of the
package died.

**Second code: Richtmyer two-step Lax-Wendroff** (`va_c_core.py` `step_RM`; with the pumped rest density
`va_h_core.py` `step_RMp`), cell-centred grid of n cells (RM240: 240, RM360: 360 along the cell), source and drain
ghosts, the force term in a well-balanced form that is exact at rest, the pumped rest density evaluated at t + dt/2
and the clamp drive at t (`PEngine._one`). Time step dt = TP / m with m = ceil(TP / dt0), dt0 = 0.4 dx / (1.2 c_max) (rule `loc`, `dt_of`) and at most
tau_ee / 2: m = 1498 on `2/2/2` RM240, 2247 on RM360, 1705 on the single layer RM240 (field `m` of the results).
Viscous stress on the cell faces, advanced after the hydrodynamic step with the new velocity (`_visc`). Double precision
(`torch.float64`) on the processor (`va_circ.py`).

## 11. The circuits

All circuits are made by `ha/ha_jobs.py` (first code; job files in `ha/jobs` and `ha/r11_jobs`) and by `va/va_mk.py`
(second code; `va/cfg_va_*.json`).

**Half adder** (`ha_jobs.py` `HA_C`, `HA_LV`, `HA_LK`, `ha_row`): 12 cells, 13 links.

| cell | name | level | inputs (links) |
|---|---|---|---|
| 0 | a | 0 | source |
| 1 | b | 0 | source |
| 2 | T, constant TRUE | 0 | source |
| 3 | F, constant FALSE | 0 | source |
| 4 | AND = CARRY gate = MAJ(a, b, F) | 1 | 0, 1, 3 |
| 5 | OR = MAJ(a, b, T) | 1 | 0, 1, 2 |
| 6 | F2, constant FALSE | 1 | source |
| 7 | XOR = SUM gate = MAJ(OR, NOT AND, F2) | 2 | 5; 4 by the NOT link (450 deg); 6 |
| 8 | C1, first CARRY follower | 2 | 4 |
| 9 | C2, second CARRY follower | 3 | 8 |
| 10 | S1, first SUM follower | 3 | 7 |
| 11 | S2, second SUM follower | 4 | 10 |

Input sets (a, b) per slot: (1,1) (1,0) (0,1) (0,0) (1,0) (0,1) (0,0) (1,1) (`S4x2`), twice in a 16-slot row, sixteen
times in a 128-slot row. Every row of every job repeats this pattern. A job has one noise-free row and 8 (small runs),
12 (`ha1x`), 16, 32 or 64 (large batches) rows per noise level.

**Programmable gate** (`PG_C`, `PG_LV`, `PG_LK`, `pg_row`): a, b, P at level 0; G = MAJ(a, b, P) at level 1; followers
at levels 2 and 3; links 10 dB. Mode `alt`: P alternates TRUE, FALSE every slot and (a, b) changes every second slot.
Mode `blk4`: P switches every 4 slots and (a, b) changes every slot.

**Accumulator** (`AC_C`, `AC_LV`, `AC_LK`, `ac_row`): register L (cell 0, continuous pump at its own depth `pL`), b, T, F
at level 0; AND = MAJ(L, b, F), OR = MAJ(L, b, T), F2 at level 1; XOR at level 2 with the NOT on AND -> XOR; C1 (follower
of AND) at level 2; the write link XOR -> L; S1 (follower of XOR) at level 3. In the large batch `r11_acc_x0.95_s32`
the links L -> AND and L -> OR have 8.5 dB, the write link 4 dB, all others 10 dB; L at 0.155505, all other cells at
0.140695. L is set once in slot 0 by its own clamp bit a0 and never driven again. b over 24 slots:
0 0 1 0 1 1 0 0 0 1 0 1 0 0 1 1 0 1 0 0 0 0 1 0 (toggle rows) or 0 in every slot (hold rows).

**Pump depths** (`ha_jobs.py` `PX`, `px`): 0.125885, 0.140695, 0.155505 = 0.85, 0.95, 1.05 x the first code's onset
0.1481; other multiples x of the onset as round(x 0.1481, 6). The single layer runs at round(x 0.128336, 6) with its own
onset from `ha/res/ha3_cal.json`. The second code runs at the absolute depths 0.1259, 0.1407, 0.1555 (and 0.109086,
0.115503, 0.121919 on the single layer).

**Onsets.** The onset of a cell is the depth at which the growth rate of the drain carrier crosses zero: the cell starts
from a density perturbation of 1e-6 (sin(pi x / 2L)), is pumped continuously (the pump ramped up over 40 units) for 70
carrier periods, the logarithm of the drain amplitude per carrier period is fitted by a straight line from period 20
on, and the zero of the rate is found by linear interpolation between two depths (`ha/ha3_job.py` `on159`, `ha/ha3_cal.py`, on MC159): 0.14808 for `s2_2_2` (the stored 0.1481) and 0.12834 for
`sinf_2_2` (`ha/res/ha3_cal.json`). The second code finds 0.1392 (`2/2/2`, an earlier package of the study; quoted in
`va/TASK.md`) and 0.1199 (single layer, `va/va_cw.py`, `va/va_cw_D_onset_single_RM240.json`, `va/RUNLOG.txt` 06:25:38).
With the right number of conditions at the source end (paper, Section 5.9) the onsets of `2/2/2` in the first and the
second code are 0.1478 and 0.1450 if the pressure is kept while fluid flows out, and 0.1441 and 0.1438 if the density
is kept. They were measured in one way in both codes (a wave of 0.002, the pump at full depth from the start), which
gives 0.1480 and 0.1392 with both conditions at all times. With both at all times, but set at x = 0 itself as in the
new runs, it gives 0.1479 and 0.1451: most of the difference between the codes comes from the place where the second
code sets the density (`source_end/tables.md`). The rest comes from the two smaller errors at the ends named in
section 4. Without them, and without an error in time of the new source end itself, the control gives 0.1463 and
0.1465. With the density kept the onset depends on the size of the wave and on how a code finds the stress at x = 0
(`source_end/README.md`, `source_end/ends.md`).

## 12. What the model leaves out

The model is one dimension and one cell model for every circuit. The pump, the clamps, the links, the inputs and the
noise are ideal: a link is a formula that does not load the cell it reads, a fan-out costs nothing in the headline runs,
and the clamp imposes its density without a contact resistance. T1 enters only through its capacitance. The size of the
thermal clamp noise rests on one rule of the study; another rule gave about three times more on an earlier cell, and the
study does not settle which applies. On 2-nm stacks the local wave model puts the line near the Fermi velocity, where it
is not credible; leakage through 2 nm of hBN was not assessed; one atomic layer of hBN changes the density by about
10 %. The paper, Section 8, lists the rest.
