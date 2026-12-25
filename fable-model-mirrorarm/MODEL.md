# The model

This file writes out the model that the two codes of "The Fable Computer, Part VII" run in round 3, the last step of the study: the arm
of the paper's Sections 3 to 8 and 10. Every equation, value and rule is taken from the code, and the file and the function stand with
it. Section 13 says what was different in the steps before, and Section 14 what the other programs of the package solve. Nothing in it
has been built or measured. Written on 25 December 2026 by the AI subagent that made the documents of the package (Claude Opus 5.6),
from the code. The paper says the same in words in its Sections 3 to 5 and in formulas in its Appendices A and C.

**Which files.** "First code" is `model3/first/`: `cell4.py` (grid, rows, time functions, noise strengths, the read), `sim4.py` (the time
step on the processor), `card4.py` (the same step on a graphics processor), `arms4.py` (the two arms), `ladder4.py` (thresholds),
`loop4.py` and `c2_loop.py` (stored state), `c2_common.py`, `c2_tables.py`, `c2_analogue.py` (Part II's unit). "Second code" is
`model3/second/`: `cell4.py` (model, time step and read, PyTorch), `cell4_gpu.py` (the same step as one kernel for a graphics processor),
`arms4.py`, `ladder.py`, `read4.py`, `loop4.py`, `c2_state.py`, `c2_tables.py`, `c2_analogue.py`, `c2_count.py`. The two share the
equations, the constants and the plans, and no part of the program. In the tables below a file name stands without its folder: in the
column "first code" it is a file of `model3/first/`, in the column "second code" one of `model3/second/`.

**Names.** In the code and in the stored files `Si` is the inner S gate, `SoL` and `SoR` are the left and the right outer S gate, `TL` and
`TR` the left and the right half of the top gate. `A85` is the wall-read arm, `A85S` the strip-read arm. Law `M` is the model's drift law,
law `G` graphene's own.

## 1. Units and constants

| quantity | model value | physical value | first code | second code |
|---|---|---|---|---|
| length unit | 1 | 576.62 nm | `cell4.py` `LU` | `cell4.py` `LU` |
| time unit; carrier frequency | 1; 0.247350 | 0.24735 ps; 1 THz | `F0`, `PS` | `F0` (from Part VI's `va_h_core.py`) |
| speed unit | 1 | 2.331 x 10^6 m/s | `_SU` | `SU` |
| density unit | 1 | 10^12 per cm^2 | `_N0` | `N0` |
| impedance unit | 1 | 169.75 ohm um | `ZU` | `ZU` |
| Fermi velocity v_F | 0.42896 | 10^6 m/s | `VF` | `VF` |
| friction time tau | 3.4359; 1.6169 | 0.85 ps; 0.40 ps | `TAU` | `TAUS` |
| viscosity nu0; relaxation time of the stress tau_ee | 0.01544; 0.3356 | 0.0208 m^2/s; 0.083 ps | `NU0`, `TEE` | `NU0`, `TEE` (from `va_h_core.py`) |
| slot | 58.58 | 14.49 ps | `SLOT` | `SLOT` = 14.49 / 0.24735 = 58.5812 |
| temperature | - | 353 K | `_TEMP` | `TEMP` |

## 2. Equations

Fields along the arm, -L <= x <= L: density h, fluid speed u, flow q = h u, viscous stress P. h_s(x, t) is the rest density that the slow
gate levels set (Section 4), m_s = sqrt(h_s), K the stiffness (Section 3), V the potential that the fast gate voltage puts on the sheet
(Section 7), S the flow of charge through the side contact and Gamma its extra friction (Section 5). There is no drift current in any
arm (the codes keep it as J).

**Graphene's own drift law** (law `G`; every result of round 3). The stepped variable is the momentum per carrier p:

    h_t + (h u)_x = S
    p_t + B_x = - (1/tau + Gamma) p + (m_s/h) P_x - max(S, 0) p / h
    B = v_F^2 ( sqrt(h) G - m_s ) + E_s (h - h_s) - V
    E_s = m_s K - v_F^2 / (2 m_s)
    G^2 = ( X^2 + sqrt(X^4 + 4) ) / 2,   X = p / (v_F sqrt(h)),   u = p / ( sqrt(h) G )          (so |u| < v_F for any p)
    tau_ee P_t + P = nu0 h u_x

**The model's drift law** (law `M`, that of Parts I to III, V and VI), kept behind the same switch:

    h_t + q_x = S
    q_t + (q^2/h - P)_x + (h/m_s) phi_x = - (1/tau + Gamma) q + u min(S, 0),      phi = m_s K (h - h_s) - V
    tau_ee P_t + P = nu0 h u_x

For a small wave on a sheet at rest the two laws are the same equations.

| item | first code | second code |
|---|---|---|
| continuity, momentum, stress, one stage of the step | `sim4.py` `Sim.rate`; `Sim.parts` gives q, u and B or phi | `cell4.py` `Cell3.step` |
| u and G from p and h | `sim4.py` `speed_g`; back: `cell4.py` `p_of` | `cell4.py` `closure`; back: `p_of` |
| E_s, m_s K, rest state | `sim4.py` `Sim.profile` | `cell4.py` `Cell3._coef` |
| extra friction Gamma, terms of S | `Sim.rate` (`kf`, `carry`) | `_coef` (`rate`), `step` (`cy`) |

## 3. The stack and the stiffness

Seen from the sheet: 5 nm of hBN up to the top gate, 5 nm down to the S gates, 5 nm more down to the back gate, which is the next metal in the
gaps between the S gates (stack "5/5/5"). The stiffness follows the rest density by the closed form of Part I's Eq. (1):

    K(h_s, g) = [ s(g sqrt(h_s)) / s(9.34357) ]^2 / h_s,      s(g) = (1 + g) / sqrt(1 + 2 g),      g = 9.34357 d / (10 nm)
    1/d = 1/d_T + 1/d_S  over an S gate,      1/d = 1/d_T + 1/(d_S + d_B)  over a gap        (d_T = d_S = d_B = 5 nm)
    K(x) = K_S + (K_gap - K_S) f(x)          f = 1 over a gap and 0 over an S gate, with edges 10 nm wide

g is 2.33589 over an S gate and 3.11452 over a gap. The values at the densities of the two bits (worked out with `cell4.py` `Cell.K1`):

| rest density h_s | where | K over an S gate | K over a gap | speed of a small wave sqrt(K h_s), over an S gate |
|---|---|---|---|---|
| 0.80 | inner S gate, bit 0 | 0.423895 | - | 0.5823 |
| 1.00 | gaps | 0.361032 | 0.430923 | 0.6009 (in the gap 0.6564) |
| 1.20 | outer S gates, bit 1 | 0.317461 | - | 0.6172 |
| 2.00 | inner S gate, bit 1; outer S gates, bit 0 | 0.223995 | - | 0.6693 |

First code: `cell4.py` `g_of`, `sg`, `Cell.K1`, `Cell.K`. Second code: `cell4.py` `g_of`, `K_of`, `Stack`, `Geo.rest`. All edges of gates, contact and
stiffness are tanh profiles that go from 10 to 90 % within 10 nm (`WE`; `WT`). What other widths do to the wave of the final arm: `model2/edge_check/` (the design
program; a run that was not planned).

## 4. The arm: lengths and levels

Per half, from the middle outwards: 240 nm of inner S gate, a gap of 60 nm, 85 nm of outer S gate. The sheet is 770 nm long and closed at both ends;
its standard width is W0 = 686 nm. The numbers come from `model3/common/plan3_values.json` (first code: `arms4.py` `Arm`; second code: `arms4.py`,
`LENGTHS`, `BIT`, `GC0`, `LC`, `STRIP`).

| | bit 0 | bit 1 |
|---|---|---|
| level of the inner S gate | -0.20 | +1.00 |
| level of each outer S gate | +1.00 | +0.20 |

A level shifts the rest density under its gate: h_s(x) = 1 + sum over the gates of level x W_gate(x). **Between the bits** a level lambda puts every S gate
at (1 - lambda) x (its bit-0 level) + lambda x (its bit-1 level); lambda = 0 and 1 are the bits to the last digit (first code: `cell4.py` `Job.__init__`,
key `lam`; second code: `arms4.py` `levels`). **From slot to slot** the levels change with a raised-cosine edge 6 units wide, from 51.0 to 57.0
units after the start of a slot (12.61 to 14.10 ps): `cell4.py` `Job.switch`; `cell4.py` `edge_of`.

## 5. The side contact

It lies over 160 nm at the middle, x from -80 to +80 nm, along both side edges of the sheet, 150 ohm um each, at ground:

    S = - G_c(x) phi_c,       phi_c = B under graphene's own law, phi under the model's
    G_c(x) = g_c p(x),        p flat over 160 nm with 10-nm edges and integral 1,       g_c = 169.75 x 2 x 0.160 / (150 x 0.686) = 0.5279
    Gamma(x) = kappa G_c(x) v_F^2 / (2 m_s(x)),       kappa = 0.45

Gamma is the exchange: electrons that go into the metal and come back bring no motion of the fluid with them. Fluid that leaves takes its speed along;
fluid that enters comes at rest: the last term of the momentum equations above. First code: `cell4.py` `Cell.contact`, `sim4.py` `Sim.rate`. Second code:
`cell4.py` `Tables.__init__` (`G`), `Cell3._coef`, `Cell3.step`. Under the contact Gamma adds 0.36 per ps for bit 0 and 0.23 per ps for bit 1 to the
friction 1/tau of 1.18 per ps (0.85 ps) or 2.50 per ps (0.40 ps).

## 6. The ends

Both ends are closed: q = 0 there, and no other condition. First code: the end node has p = 0, the fields beyond it are mirrored (h, P and B even, q and u
odd), and the density of the end node takes the flux of the scheme through the last half cell, so that charge is kept to rounding (`sim4.py` `Sim.ghosts`,
`close_walls`, `step`). Second code: the end is a face between cells, with p = 0 on it, and the cell beyond it holds the same density and the opposite flow
(`cell4.py` `Cell3._ghosts`, `step`). At the middle nothing is imposed; the sheet is one piece.

## 7. The clock

One voltage on each half of the top gate, always of opposite sign:

    V(x, t) = A E(t) sin(2 pi f0 t) x [ W_TR(x) - W_TL(x) ] x r_T(x) x K_S(1),       K_S(1) = 0.361032
    r_T = 1 over an S gate and 4/3 over a gap (the top gate's share of the capacitance, 1/2 and 2/3)

A is the clock of the paper: the swing of the density that this voltage would ask for over an S gate at density 1. W_TL and W_TR change into each other over
10 nm at the middle. **Strip-read arm:** both profiles end 70 nm before the end of the arm (60 nm of strip and 10 nm of slit), again over 10 nm; stiffness,
rest state and S gates are unchanged. E(t) is Part VI's window: in every slot it rises over 4 units (0.99 ps), stays 1, falls over 4 units and is zero from
0.8 of the slot on (46.864 units, 11.59 ps). The time t in the sine counts from the start of the run, which is slot 0 in the second code and 150 units earlier in the
first; a slot is 14.49 carrier periods long, so the carrier's phase at the start of a slot is another one in every slot. First code: `cell4.py` `Job.__init__` (`RV`),
`window`, `Job.tables`. Second code: `cell4.py` `mirror`, `Tables`, `burst`, `basis`.

| clock A | 0.85 ps | 0.40 ps |
|---|---|---|
| wall-read arm | 0.185 | 0.255 |
| strip-read arm | 0.260 (tuned also at 0.236 and 0.267) | 0.375 (tuned also at 0.338 and 0.380) |

## 8. The thermal noise

Three random fields follow from the fluctuation-dissipation theorem at 353 K. With

    theta = k_B T / (n0 L_u W m* c_u^2) = 8.3207 x 10^-6 x (1 um / W) x s^2       (s = 1: thermal noise, s = 2: twice the noise)

every grid cell of length dx gets, for every interval T_h of the noise, a normal random number times

    force            sqrt( 2 theta h (1/tau + Gamma) / (m_s dx T_h) )      in the equation for q; for p it is multiplied by m_s / h
    rate of the stress   sqrt( 2 theta nu0 h / (m_s tau_ee^2 dx T_h) )
    current of the contact   sqrt( 2 theta G_c / (dx T_h) )

Along x the raw numbers are smoothed with a Gaussian of 15 nm standard deviation, cut at 4 standard deviations and normalised so that long waves keep their
strength; raw numbers also stand beyond each end of the sheet. No random stress acts on an end wall. The rule for what S carries (Section 5) uses the steady
part of S only. An arm of width W_i has sqrt(W0 / W_i) times the noise. "Twice the noise" is a sheet 0.1715 um wide. For W0 the strength is
theta = 1.2129 x 10^-5.

| | first code | second code |
|---|---|---|
| strengths | `cell4.py` `Job.__init__` (`aF`, `aP`, `aI`); `sim4.py` `Sim.noise` | `cell4.py` `Cell3._draw` |
| a number is held for | 8 steps, 10.0 fs | 8 steps, 2.3 fs |
| generator | Philox 4x32-10, keyed by the row's seed, counted by time interval and node; a table for the normal distribution (`philox`, `to_normal`, `draw`) | one shift-register generator per cell, started from numpy's `default_rng(seed)`; pairs of normal numbers (`lanes`, `normals`) |
| smoothing | `Cell.weights` | `weights` |

Every row with noise has a seed of its own, stored with it. Seeds of round 3: first code from 5.1 x 10^9 (gates) and from 8.1 x 10^9 (loops and the analogue
unit), second code from 7.0 x 10^9 (gates) and from 7.06 x 10^9 (loops and the analogue unit). The formulas are in `model3/first/ROWS3.md` (section 3) and `model3/first/c2_common.py` (head), and in
`model3/second/notes.md` ("Seeds and bits") and `model3/second/HANDOVER3.md` (section 6).

## 9. The slot, the read ends and the output of an arm

A row is one run of one arm over 17 slots (25 or 97 in the accumulator). The first slot is not counted. The first code lets a row settle for 150 units before
slot 0 with the levels of slot 0; the second starts from the rest state of slot 0. Every phasor is taken over the one carrier period (4.043 units) that ends at a
read end; round 3 stores the outputs at 38.864, 42.864 and 46.864 units after the start of a slot, and **42.864 (10.60 ps) decides** in every set. The levels
begin to change at 51.0, which leaves 8.136 units, 2.01 ps.

**Wall read.** At each end wall U = m_s K (h - h_s - a(t)) - (m_s/h_s) P, where a(t) is the swing of the density that the clock voltage asks for there. With
nu1 = nu0 / (1 + i w0 tau_ee) the output of an end is

    y = [ phasor of U - (m_s/h_s) nu1 i w0 a ] / [ m_s K + (m_s/h_s) nu1 i w0 ]

**Strip read.** The output of an end is the phasor of the mean of h - h_s over the last 60 nm. No term for the clock: in the model no clock acts there.

**The output of an arm** is y = (y_right - y_left) / 2. A phasor y belongs to the time function Im( y exp(i w0 t) ).

| | first code | second code |
|---|---|---|
| wall read; strip read | `cell4.py` `finish` (`Z`; `S`); weights of the strip `Cell.strip_weights` | `cell4.py` `phasor` (`"y"`; `"strip"`), `sample`; `output` |
| how a phasor is taken | sum over the period, a sample every 2 steps, mean taken off (`Reader`) | least squares with a constant, 1 THz and 2 THz on block means of 4 samples in 32 steps (`fit`, `mean_time`) |
| a row is lost | when the density of a node is no longer above 10^-6 or a speed is not finite (`sim4.py` `Sim.go`); read periods that end later are not used | when the density of a cell is no longer above 0 or a number is not finite, seen at the end of a block of 32 steps (`lost_at`) |

## 10. The read rules

**One read of n arms** (`ladder4.py` `total`, `rule_A2`, `decode`, `tally`; `ladder.py` `rule_A2`, `decode`, `spread`; `read4.py`; and `recount/recount.py`):

1. Z = sum over the arms of (W_i / W0) y_i at the read end 42.864;  v = Re( Z exp(-i theta) ).
2. Axis and thresholds come from the single arms. Take every counted slot of every arm row of the 8 tuning groups without noise. For an axis theta let a0_min, a0_max
   be the smallest and the largest Re( y exp(-i theta) ) of the slots with bit 0, and a1_min, a1_max those with bit 1. Read level j of n equal arms then lies between
   L_j = j a1_min + (n - j) a0_min and U_j = j a1_max + (n - j) a0_max. Threshold c_j = (U_(j-1) + L_j) / 2, margin m_j = (L_j - U_(j-1)) / 2, j = 1 ... n.
   theta is scanned in steps of 0.5 degrees for the largest smallest margin.
3. Axis and thresholds are frozen. The read level of a slot is the number of thresholds below its v.
4. Two arms: OR is level at least 1, CARRY level 2, SUM level 1. Three arms: majority and CARRY are level at least 2, SUM is level 1 or 3; with a program bit on the
   third arm the majority is AND while it is 0 and OR while it is 1. Seven arms: the three bits of the level.
5. Spread: root mean square, over the counted slots, of v with noise minus v of the same slot without noise. F = smallest margin / spread, with the spread of the rows that
   are counted. A slot counts only if all its arms were read before any of them was lost.
6. Rows: tuning, 8 groups without noise and the same 8 with thermal noise; test, 64 groups (1,024 slots) at thermal noise and 64 at twice the noise, new seeds,
   random bits; for three arms also 32 groups in which the program bit changes in every slot and 32 in which it changes in every fourth.

**Part VI's read with two ports** (Part VI, Appendix C; used in the contact test and in rounds 1 and 2; `recount/recount.py` `two_port_axes`, `two_port_count`). Z_D = Z_A - Z_B
and Z_P = Z_A + Z_B. SUM: axis = angle of the mean Z_D over the slots with the inputs (1,0); SUM is 1 if |Re(Z_D exp(-i theta_S))| lies above the threshold
midway between the smallest value for unequal and the largest for equal bits. CARRY and OR: the same with Re(Z_P exp(-i theta)), the axis scanned in steps of
0.5 degrees for the largest gap. Of five read ends the one with the largest smaller F of SUM and CARRY on the tuning rows is taken and frozen.

**The loops** (first code `c2_loop.py` `Stage`, `loop4.py`; second code `c2_state.py` `run_loop`, `loop4.py`). At the read end of slot k an ideal stage takes v, adds
s_stage x (spread of the set's tuning rows at thermal noise) x (a normal random number of its own), decodes the level and sets the levels of one arm for slot k + 1.
s_stage is 0 or 1; the unit of its noise stays that of thermal noise in the rows at twice the noise. *Accumulator:* two arms a and b; the stage writes 1 into a if
the level is 1. Slot 0 has b = 0 and the start value of a (1 in half of the rows); then b follows Part V's sequence 0 0 1 0 1 1 0 0 0 1 0 1 0 0 1 1 0 1 0 0 0 0 1 0, or
stays 0. An update is wrong if the bit written differs from the XOR of the bits that the two arms held. *Serial adder:* arms a and b carry two words of 8 bits,
lowest bit first, in the slots 1 to 8 and 9 to 16; the stage writes 1 into arm c if the level is 2 or 3, and 0 before the slots 1 and 9 whatever it decided. The sum
bit is 1 if the level is 1 or 3. A word is wrong if a sum bit or its last carry is.

**Part II's analogue unit** (first code `c2_tables.py`, `c2_analogue.py`; second code `c2_tables.py`, `c2_analogue.py`, `c2_count.py`):

    y = sqrt(w) x_A + s_B sqrt(1 - w) x_B,      T = ( sqrt(w) + sqrt(1 - w) ) / 3
    widths      W_A = c sqrt(w) W0, W_B = c sqrt(1 - w) W0, c = 2 / ( sqrt(w) + sqrt(1 - w) );   run: 1.2088 and 0.7912 for w = 0.7, 1 and 1 for w = 0.5
    table       41 held levels, no noise, third slot, read end 42.864:  P0 = y(0), P1 = y(1), M = |P1 - P0| / 2, theta_i = arg(P1 - P0),
                u(lambda) = Re[ ( y - (P0 + P1)/2 ) exp(-i theta_i) ] / M;   Lambda(x) = inverse of u, a monotone cubic through the 41 points
    axis        theta = arg( sum of (W_i/W0) (P1_i - P0_i) );     G_i = (W_i/W0) M_i cos(theta_i - theta) / a_i,   a_A = sqrt(w), a_B = sqrt(1 - w)
    unit, gain  v_unit = smaller of G_A and G_B;   g_i = v_unit / G_i (at most 1)
    level       corrected: lambda_i = Lambda_i( g_i s_i x_i );   uncorrected: lambda_i = ( s_i x_i + 1 ) / 2, g_i = 1
    zero        v0 = v of held rows with both inputs at 0 (corrected: Lambda_i(0); uncorrected: 1/2)
    symbols     v - v0 below -T v_unit, between, above +T v_unit;   the sign of the sum is that of v - v0

For w = 0.7 the gains are g_A = 0.9637 (0.85 ps) and 0.9713 (0.40 ps), g_B = 1. One arm as a comparator: 21 inputs from -1 to +1; width = standard deviation of
u - x over all reads. Sign of the sum: 11 x 11 inputs, points with y = 0 not counted, three cases (w = 0.7 with s_B = +1 and -1, w = 0.5). Ladder: 5 x 5 inputs, 40 reads
of each at thermal noise and 8 at twice the noise; 9 x 9 inputs, 4 reads of each. The inputs come in random order and change in every slot.

**An arm of another width** (both `arms4.py`): every random term times sqrt(W0 / W), and g_c = 0.5279 W0 / W, because the two edges with their contacts stay the same.

## 11. The two numerical schemes

| | first code | second code |
|---|---|---|
| scheme | predictor and corrector with one-sided differences whose direction alternates from step to step (the scheme of Part V's and Part VI's first code; the paper's Table 5 names it) | Richtmyer's two steps: face values at the middle of the step, then the full step; the stress is added after the step |
| grid of the arm | 214 cells of 3.598 nm; fields on the nodes | 518 cells of 1.486 nm; h and p in the cells, P on the faces |
| time step | 400 per half carrier period, 1.250 fs | 1,751 per half carrier period, 0.2856 fs |
| slow levels | worked out in every step | every 8 steps |
| steps of a row of 17 slots | 226,941 | 863,520 |
| precision | double | double |
| stiffness | exact at every node | exact in every cell and on every face |
| device of the stored rows | graphics processor (`card4.py`) | graphics processor (`cell4_gpu.py`) |

Both step programs were compared with their versions on the processor (test TC5 of both codes' `REPORT.md`), and rows run again on the processor from this package agree with
the stored ones to the 12 digits that are stored (`README.md`).

## 12. Limits of speed and density

A clock is called admissible if, in the rows without noise, no output is wrong, the largest fluid speed is at most 0.36 (84 % of v_F) and the density of no grid cell falls
below 0.45, and if no tuning row with noise was lost. In round 2 the admissible clock with the largest smaller F of SUM and CARRY was taken (`model2/PLAN2.md`, 1.6). In round 3 the clocks were fixed beforehand, and speed and density are only reported.

## 13. What was different before round 3

- **The contact test** (`contact/first2/contact_first.py`, `contact/second2/contact_second.py` and `contact_fast.py`). Part VI's quarter cell: source end at x = 0, 136.056 nm of S gate, a
  gap of 85.290 nm, 136.056 nm of S gate, closed end; the model's drift law; the bit is the level -0.20 or +0.40 of the S gate at the source; K jumps at the gate edges. The contact
  stands in the path of the wave: m_s K (h - H0) = - Z_s (q - J) at x = 0, Z_s = R / (169.75 ohm um), H0 = h_s + the clock's swing + the noise n(t). While fluid flows in
  the stress is zero at x = 0; while it flows out nothing is asked of it. R may follow the rest density of the bit: R x h_s(0)^(-a). The clock swings the density by the
  same amount everywhere (form `P`: V = A E(t) sin(2 pi f0 t) m_s K). The noise is Part VI's sum of tones, added at the source end, 0.0038 (first code) and 0.00384 (second), **times
  a factor that grows with the contact** (rule `B`): 1.5441, 2.4488, 3.3878, 4.3920 and 5.3302 for 20, 57.2, 100, 150 and 200 ohm um (`contact/common/noise_sizes.json`), so that the
  noise at the far end stays thermal. Rule `A` leaves the size as it was. A clock was admissible if no output was wrong without noise, if the largest speed of the thermal
  tuning rows was at most 0.386, and if the slowest wave, with drift against the drift, was at least as fast as the Fermi velocity (Part VI's rule; `contact/PLAN.md`, step 3).
- **Round 1** (`model/first/cell2.py`, `cellmodel.py`; `model/second/cell2.py`, `cell2b.py`). The mirrored arm and thermal noise of the fluid, but random numbers that are independent from grid cell
  to grid cell (not smoothed), a side contact without exchange (kappa = 0; leaving fluid left its momentum behind), K with jumps, the model's drift law only, 0.85 ps only.
  A clock was admissible with a largest speed of 0.36 in the rows without noise, no wrong output there and no lost row; there was no limit for the density (`model/PLAN.md`).
- **Round 2** (`model2/first/cell3.py`, `sim3.py`; `model2/second/cell3.py`). The model of this file for the wall-read arm, with Part VI's read. Two older arms were run beside the final
  one: `M220` (136.056 / 85.290 / 136.056 nm per half, contact 220 nm, bit on the inner S gate alone: -0.20, +0.40) and `MC2` (255 / 50 / 110 nm, contact 250 nm, inner and outer levels
  -0.30, +0.50 for bit 0 and +0.50, +0.05 for bit 1). Part VI's cell ran again with an ideal source end (density kept, right number of conditions) under both laws and the smoothed noise of
  Section 8, without random stress within 15 nm of the source end. Part V's pumped cell and the closed pumped cells: `model2/first/b_pump.py`, `b_closed.py`, `b_load.py`; `model2/second/b_pump.py`,
  `b_closed.py`, `b_loaded.py`; their stacks, lengths and voltages at 2 THz are in `model2/common/plan2_values.json` (`stage_B`, `pumped_cells`) and `model2/gain/cells_law_G.json`.

## 14. The other programs, each used alone

| name in the paper | where | what it solves |
|---|---|---|
| the design program | `model2/design/core.py`, `core2.py`; `model3/design/core3.py` | the equations of Section 2 on a staggered grid of 100 or 200 cells per half arm (PyTorch, processor); searches, tolerances, stored predictions |
| the third program | `contact/ref2/third.py` (first form `contact/ref/third.py`), `lin_cell.py` | Part VI's cell with a contact: finite differences with a Runge-Kutta step; a linear solution in the frequency domain; thermal noise |
| the gain study | `model2/gain/gcell.py`, `ghalf.py`, `gfast.py`, `gwired2.py`; chains with stages `e2_row.py`; round 1: `model/gain/` | pumped cells (growth rates, gain of one slot, next gate attached), wired chains, chains of arms with electrical stages |
| its checker | `model2/gaincheck/tdg2.py`, `fd2.py`, `s2_half.py`, `arm2.py`, `s2_row.py`; round 1: `model/gaincheck/` | the same questions with programs of its own |
| the kinetic program | `model2/physics/kin_ft.py`, `q3_ft.py`; `model3/physics/kin3.py`, `r1.py`; round 1: `model/physics/kin_arm.py`, `kin_nl.py` | the distribution of the electrons over directions and speeds along the arm, with their own temperature |
| the field calculation and arithmetic | `model3/physics/p2_field.py`, `p2_numbers.py`, `p3_*.py`, `p4_*.py`; `model2/physics/q5_components.py` | voltage on a strip above several arms; errors of a read; outer components from published devices |

An electrical stage between two arms (gain study and checker) is one line: x = the read minus the threshold, plus s_stage times the spread times a normal random number; the levels of the next arm
are lambda = 1/2 + g x / (2 M), cut to 0 ... 1, with M half the distance of the reads of the two bits and g the paper's normalised gain; a NOT has -g.
