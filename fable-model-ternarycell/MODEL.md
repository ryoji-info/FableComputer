# The model

This file writes out what the programs of "The Fable Computer, Part VIII" compute. Every equation, value and rule is taken from the code, and the file and the function stand with
it. The arm is Part VII's strip-read arm, and its equations did not change. For them this file only points to the file `MODEL.md` of Part VII's package
(`fable-model-mirrorarm/MODEL.md`, "VII-MODEL" below). What is new in this Part is written out in full. Nothing in it has been built or measured. Written on 31 December 2026
by the AI subagent that made the documents of the package (Claude Opus 5.6), from the code. The paper says the same in words in its Sections 3 to 5 and 8 and in formulas in
its Appendices A and C.

**Which files.** "First code" is `model/first/`, "second code" is `model/second/`. They are Part VII's first and second code, extended; they share the equations, the constants and the plan
(`model/PLAN8.md`), and no part of the program. In the tables below a file name in the column "first code" is a file of `model/first/`, in the column "second code" one of
`model/second/`. The sections 11 to 15 are about single programs, and each says so; Section 16 names the programs of the author's cloud tasks.

**Names.** In the code and in the stored files `P` and `N` are the two kinds of arm, `H` and `L` the high and the low set of levels, `g` the clock factor of a slot, `Si` the inner S gate, `SoL` and `SoR`
the outer ones, `TL` and `TR` the two halves of the top gate, `85` and `40` the friction times 0.85 ps and 0.40 ps. The names of the sets (`R-SG`, `R-OO` and so on) are explained in
`README.md`.

## 1. What did not change

| item | where it is written out | first code | second code |
|---|---|---|---|
| units and constants | VII-MODEL, Section 1 | `cell8.py` | `cell4.py` (Part VII's file) |
| the equations of the fluid, with graphene's own drift law (law `G`) | VII-MODEL, Section 2 | `sim8.py` `Sim.rate`, `speed_g`; the same step written for speed: `fast8.py` | `cell4.py` `Cell3.step`; the same step for many rows: `cell8.py` `Tile` |
| the stack and the stiffness; gate edges of 10 nm | VII-MODEL, Section 3 | `cell8.py` `Cell.K1`, `Cell.K` | `cell4.py` `K_of`, `Stack` |
| lengths of the arm and its two sets of levels | VII-MODEL, Section 4 | `arms8.py` (`LENGTHS`, `SETS_LV`) | `cell8.py` `geometry`, `arms8.py` `levels` |
| the side contact with exchange, 150 ohm um, kappa = 0.45 | VII-MODEL, Section 5 | `cell8.py` `Cell.contact` | `cell8.py` `model_row` |
| closed ends | VII-MODEL, Section 6 | `sim8.py` `Sim.close_walls` | `cell8.py` `Tile.refresh` |
| the clock as a voltage on each half of the top gate; the strip-read arm: both halves end 70 nm before the end of the arm | VII-MODEL, Section 7 | `cell8.py` `Job`, `window` | `cell4.py` `mirror`, `burst`, `basis` |
| the thermal noise: a random force, a random stress and a random contact current at 353 K, smoothed with 15 nm, held for 8 time steps | VII-MODEL, Section 8; only the random numbers are drawn in another way (Section 10) | `fast8.py` `Noise` | `cell8.py` `Tile.draw`, `noise8.py` |
| the slot of 14.49 ps, the read end at 42.864 units (10.60 ps), the strip read, the output of an arm y = (y_right - y_left) / 2 | VII-MODEL, Section 9 | `cell8.py` `Reader`, `finish` | `cell8.py` `strip_reads` |
| the two numerical schemes and their grids | VII-MODEL, Section 11 | 214 cells, 400 steps per half carrier period | 518 cells, 1,751 steps per half carrier period |

The nominal clocks are those of Part VII's strip-read arm, 0.260 at 0.85 ps and 0.375 at 0.40 ps. Both codes repeated stored rows of Part VII before anything new was run (`tests8.py` in both folders). A slot is 58.58 units in the
first code and 14.49 / 0.24735 = 58.5812 units in the second, as in Part VII.

## 2. The clock factor of a slot: the input

In slot k the clock voltage of an arm is its nominal burst times a real number g[k]:

    V(x, t) = g[k] x (the voltage of VII-MODEL, Section 7),      k = the slot in which t lies

g = 1 is Part VII's burst, g = -1 the burst with the opposite sign, g = 0 no burst, and a size below 1 a smaller burst. Window, edges and carrier phase do not change; the carrier's phase runs on from slot to slot. All
voltages of the slot are multiplied, also in the reader's reference to the clock where a wall is read (not used here: the strips see no clock in the model).

| | first code | second code |
|---|---|---|
| stored as | `cell8.py` `Job.GF` [row, slot], from the row's key `g` | `cell8.py` `Tile.g` [row, slot] |
| which slot acts | `cell8.py` `Job.slot_of` | `cell8.py` `slot_of_group`: the slot in which a group of 8 time steps begins |
| where it multiplies | `sim8.py` `Sim.parts`; `fast8.py` `Fast.factor` | `cell8.py` `Tile.clock`; on the graphics processor `cell8_gpu.py` (list CHANGES) and `cell8_f4.py` |

## 3. Two kinds of arm

Kind `P` is Part VII's arm: TL carries -A, TR +A. In kind `N` the two are exchanged: TL +A, TR -A. Both are run as they are; that an arm N gives minus the output of an arm P is a test (set `T0`, part a) and not an assumption.
First code: `arms8.py` `KINDS`, `row`. Second code: `cell8.py` `model_row`.

## 4. The level sets and the cell

| set | inner S gate | each outer S gate | in Part VII |
|---|---|---|---|
| `H`, the high set | +1.00 | +0.20 | bit 1 |
| `L`, the low set | -0.20 | +1.00 | bit 0 |

A cell is one arm P and one arm N with the same clock factor. Its weight t is a pair of level sets:

    t = +1:  P at H, N at L        t = -1:  P at L, N at H        t = 0:  both at H ("zero-high") or both at L ("zero-low")
    output of the cell in slot k:   z[k] = y_P[k] + y_N[k]

In a row with held weights the zero cells are high and low in turn, in the order in which they occur; with swapped weights a zero cell is high if cell number + slot number is even. First code: `sets8.py` `data`, `at_high`,
`specs`. Second code: `drive8.py` `draws`, `group_rows`; `sets8b.py` `draws`.

**The weight on the inner gate alone** (set `T0`, part e): both outer gates of both arms stay at one level, +0.20, +0.60 or +1.00, and only the inner gates move between +1.00 and -0.20. The unit that the design program chose has +0.20. First code: `t0_8.py`
`plan`; second code: `t0.py` `rows` (keys `inner`, `outer` of a stored row).

## 5. The row and its read

K cells on one read: Z[k] = sum of z over the cells. The codes run every arm by itself and add afterwards; no arm row is used twice inside one read. A group is 16 cells = 32 arm rows; reads of 8, 4, 2 and 1 cells are runs of a group, reads of 32, 64 (and 128) cells
join 2, 4 (8) groups.

**Step and axis**, from the tuning rows without noise. For each of the four states X of an arm (PH, PL, NH, NL) a_X is the mean of y[k] / g[k] over the counted slots with |g[k]| = 1. Then

    S = ( (a_PH + a_NL) - (a_PL + a_NH) ) / 2,        step s = |S|,        read axis theta = arg S
    read, in steps:   v[k] = Re( Z[k] exp(-i theta) ) / s,        part across the axis:   w[k] = Im( Z[k] exp(-i theta) ) / s

Both are frozen, with the time and a hash, before the first counted row of a set is run: `cut8_<set>.json` (first code), `rows/choice8_<set>.json` (second code). The sets `U`, `B2-SG` and `A8` use those of `R-SG`, `B2-OO` those of `R-OO`, `S-SG` its own.

| | 0.85 ps, first ; second code | 0.40 ps |
|---|---|---|
| step, in units of the rest density | 0.5791 ; 0.5735 | 0.4021 ; 0.3980 |
| angle of the axis against the clock on TR of arm P | -33.7 ; -33.5 degrees | -45.6 ; -45.6 degrees |

**The count** is c[k] = sum over the cells of t x q, with q = 2b - 1 for the sign input and q = b for bursts on or off (b the drawn bit). **Two decodings:**

    nearest count:     floor( v + 1/2 )
    parity rule:       n - 2 floor( (n - v) / 2 + 1/2 ),        n = number of cells of the read whose weight is not zero in that slot

A read is wrong if the decoded count is not c. **Spread** = root mean square of v - c over the counted reads. **F** = 0.5 / spread for the nearest count and 1 / spread for the parity rule. (The plan had defined F from the few tuning rows, as the root mean square of v with noise
minus v without; the codes' files give both, the paper's tables the F of the counted reads.) A slot counts if every arm of the read was still there at the read end. An arm row is lost when a density reaches zero or a number is no longer finite.

| | first code | second code | package |
|---|---|---|---|
| step and axis | `reader8.py` `means`, `axis` | `reader8.py` `choice` | `recount/recount.py` `axis`, `frame` |
| joining cells, decodings, counts | `reader8.py` `runs`, `plain`, `parity`, `count` | `reader8.py` `Set.reads`, `count` | `Reads`, `nearest`, `parity` |

## 6. Arms of another length, and the trim

An arm with the length error eps has every length along the arm times (1 + eps): sheet, S gates, gaps, side contact, gate halves, slit and strip. The number of grid cells stays. The conductance of the side contact grows with its length: g_c = 0.5279 (1 + eps). The edges of
10 nm, the smoothing of 15 nm, the width and the levels stay. Its output is read with the step and the axis of the equal arms. First code: `arms8.py` `cell`, `row`. Second code: `cell8.py` `geometry`, `model_row`.

*Table.* Held arms with eps = -2, -1, 0, +1, +2 %, both kinds, both sets, g = +1 and -1: 40 outputs per friction time (first code `u8.py` `run_table`, second code `u8.py` `table`). *Counted rows* (set `U`): every arm draws eps from -2, -1, 0, +1, +2 % with the
probabilities 1, 4, 6, 4, 1 of 16 (standard deviation 1.0 %); no trim. The read without noise of the same rows is put together from the table.

*Trim.* The shift d of the inner S gate of arm P, within -0.25 to +0.25, that makes v of a zero cell zero when arm N has the right length: for arm P at H the inner gate stands at +1.00 + d, at L at -0.20 + d. Only single cells without noise were trimmed in the two codes: first code
`u8.py` `trims`, second code `u8.py` `trims`, `root`. In rows with noise the trim is the design program's (Section 11).

## 7. Swapped weights (set `S-SG`)

As the set with held weights and the sign input, but every cell gets a new weight in every slot. The levels move between two slots with Part VII's raised-cosine edge, 51.0 to 57.0 units after the start of a slot (12.61 to 14.10 ps). The number n of the parity rule is that of the slot. First code: `sets8.py` (`Set.swapped`).
Second code: `sets8b.py` `draws`, `swapped_set`.

## 8. Two bits per slot (sets `B2-SG`, `B2-OO`)

**The table of clock sizes** (set `T0`, part d): a held cell of weight +1 at 21 sizes g = 0, 0.05 ... 1; u(g) is its read along the axis, w(g) across. From it, by monotone cubic interpolation of g over u, the two sizes

| | 0.85 ps, first ; second code | 0.40 ps |
|---|---|---|
| g_1, with u = 1/3 | 0.2607 ; 0.2621 | 0.2812 ; 0.2815 |
| g_2, with u = 2/3 | 0.5592 ; 0.5618 | 0.5913 ; 0.5919 |

Digits -3, -1, +1, +3 (`B2-SG`): g = sign(d) g_1 for |d| = 1 and sign(d) for |d| = 3. Digits 0, 1, 2, 3 (`B2-OO`): g = 0, g_1, g_2, 1. The count is the sum of t x d in thirds of a step, and 3v is rounded: to the nearest whole number, and for the signed digits also to the nearest one of the parity
of n. F = 0.5 or 1 over the spread of 3v. The table was frozen before any row of these sets: `table8.json` (first code, `t0_8.py`), `table_sizes.json` (second code, `t0.py`).

## 9. One slot per activation (set `A8`)

The activation a is a whole number from 0 to 255 and stands for x = (2a - 255) / 255. The clock factor is g = sign(x) G(|x|), with G the inverse of u(g) (`t0_8.py` `inverse`; `sets8b.py` `inverse`). The read is not rounded. Its error is e = v - sum of t x, and the ratio in decibels is
10 log10( mean square of the sum / mean square of e ). Every counted group has a twin without noise. First code: `sets8.py` `counted_a8`; second code: `sets8b.py` `a8_set`.

## 10. The rows, the draws, the engines

An arm row is one arm over 17 slots; slot 0 (g = +1, the levels of slot 1) is not counted. Every row with noise has a seed of its own, stored with it. Weights are drawn from -1, 0, +1 and inputs from their values, all with the same chance.

| | first code | second code |
|---|---|---|
| device | processor, 64 bit, 32 rows at a time | processor (rows without noise in 64 bit for one set, for `T0` and the table of lengths; others in 32 bit), graphics processor in 64 and in 32 bit; `ROWS8.md` says which group came from which |
| random numbers of the noise | numpy's generator SFC64, one stream per arm row (`fast8.py` `Noise`) | one shift-register generator (xorshift64*) per lane and row, started from numpy's `default_rng(seed)`; on the graphics processor 601 lanes as in Part VII (`cell4.py` `lanes`, `normals`), on the processor 72 + 32 numbers with the same covariance along the arm (`noise8.py`) |
| seed of an arm row | 20,000,000,000 + 10^8 x set + 10^6 x part + 1,000 x group + 2 x cell + (0 for P, 1 for N): `sets8.py` `seed_of` | 8,000,000,000 + 10^8 x set + 10^7 x part + 1,000 x group + arm: `drive8.py` `seed`; `ROWS8.md`, Section 5 |
| weights and inputs of a group | `sets8.py` `data`, numpy's `default_rng(data_seed)` | `drive8.py` `draws`, `sets8b.py` `draws`, `default_rng([seed of the group's first arm, 8])` |

A row can be run again to the last stored digit only with the engine that made it (`recount/rerun_row.py`; `model/second/again8.py`). Rows of the two engines on the graphics processor with the same seed agree to about 3 x 10^-7 steps.

## 11. The design program (in-model, one program)

`model/design/leap8.py` is Part VII's design program `leap.py` (copy in `model/design/p7/`): the same equations on a staggered grid of 100 cells per half arm with a leapfrog step, with the clock factor, the two kinds of arm, any levels and lengths, and the slot, the burst and the read window as arguments.
A read may last n carrier periods; a clock may stay on. PyTorch, 64 bit, processor; `g_leap8.py` is the same step on the graphics processor (64 or 32 bit).

**First-order noise** (`adj8.py` `noise8`): the covariance of one read due to the thermal noise, without a random row. The output is linearised about the arm's own driven motion; PyTorch differentiates a leapfrog step without in-place changes, and the squares of the derivatives are added with the strengths of the noise.
`predict8.py` makes from it the predictions that were stored before the codes counted (`predictions8.json`): F for every K, and the expected number of wrong reads with its 95 % range from a normal distribution with that spread.

**All errors at once** (`g_common.py` `errors`, `Trim`, `group_rows`; `g_run.py`, `g_read.py`): held levels, clock per line, width, length, reference phase and scale of the reader are drawn from normal distributions with the standard deviations of three classes ("tight", "middle", "loose": the paper's Table 10). The trim shifts the inner gate of the longer arm of a cell so
that it reads along the axis as the shorter one does. `design_choice8.json` holds the unit that was chosen: rows of 16, sign input with parity rule, the weight on the inner gate alone, a trim, a read over three periods; each choice is marked as a result or a judgement.

## 12. The kinetic program, the field and the strip as a line (one program each)

**Kinetic check.** `model/physics/kin8.py` `Arm8` solves the equations of Part VII's kinetic arm (`model/physics/p7/kin_ft.py`, `kin3.py`; VII-MODEL, Section 14): the distribution of the electrons over speeds and directions along the arm, with their own temperature. Grid 5 nm (118 cells for the arm as to be built), step 5 fs; lengths times 0.76. New: a programme of
the clock per row (bursts of any sign and size in slots), levels per gate, strips that are not held, and a thermal noise of the collisions in fluctuation-dissipation form. `kin8g.py` is the same on the graphics processor. Runs: `p2_cell8.py` (the cell, unequal arms, sizes of the burst, heat from slot to slot), `p2_noise8.py` (noise of the read), `p2_row8g.py`, `p2_row8h.py` (rows of 16
hot cells with noise). `cl_kin_gate.py`, `cl_k1_read.py` and `cl_k2_row.py` are copies of the cloud task's kinetic programs (Section 16).

**Field calculation.** `p3_field8.py`: the capacitances of a cross-section of 2 K arms with their strips, S gates and back gate on a grid of 1 nm (Part VII's `p5_strip.capacitance`).

**A row is a line** (`p3_line8.py` `weights`). A strip of length 2h with series r + i w l and shunt i w c per micrometre, open at its ends, is read at the place 0. A cell at the distance y then has the weight

    cosh( gamma (h - |y|) ) / cosh( gamma h ),        gamma = sqrt( (r + i w l) i w c )

and the error of a count for random weights and signs is sqrt( 2/3 x sum of ( weight / mean weight - 1 )^2 ) steps. `p3_scale8.py` puts the row's own feedback on its strips beside it, `p3_reader8.py` the noise of a reader of published parts, `p4_lines8.py` the clock line of a column, `p5_hold8.py` and `p67_8.py` the holding of a level, swapped
weights and tiers, `p8_components8.py` the table of the outer parts.

## 13. The machine arithmetic (design arithmetic, one program; two sittings, of which the second holds)

**The workload** (`model/arch/work8.py`): the matrices of the language model from Part III's Table T4, 25,598,361,600 products per token, 5.668531648 GB of weights, the KV cache of 65,536 bytes per token of context. Nothing of the model itself is in the package.

**The unit's arithmetic, bit-exact** (`model/arch/unit8.py`, copied as `model/arch2/unit9.py`). An activation is put into blocks of 32 with one scale. Form `q80`: whole numbers -127 to 127, scale = largest size / 127. Form `odd`: q' = 2a - 255 with a = 0 to 255, the odd numbers from -255 to 255, scale = largest size / 255. In the form `odd` every number is

    q' = sum over 8 slots of 2^m x (+1 or -1)        or        sum over 4 slots of 4^k x (one of -3, -1, +1, +3)

so that no correction by the sum of the weights is needed. Versions: `D1`, `D4`, `D16` (the digital version with 1, 4, 16 cells per read), `A2` (two bits per slot), `A8` (one slot per activation, not rounded). Block sum U = sum over the slots of the place times the counts; result = sum over the blocks of scale of the weight group x scale of the block x U.

**The error model** (`arch/make_error_model.py`, `error_model.json`; `arch2/make_error_model2.py`, `error_model2.json`): for every version the spread or the rate of wrong reads from the two codes, the design program and the kinetic program, what one wrong read does to a sum, and how many wrong reads the pass line of 42.5 dB allows.

**The reader and the machine** (`arch2/reader9.py`, `arch2/machine9.py`). `reader9.py` `spread` adds in squares the noise of a published mixer with an assumed amplifier and that of hot arms; `slots_needed` gives the slots that one read must last for a wanted F. `machine9.py` `parts` gives the energy per token by part: oscillator of the mixers and clock of the arms at 1 THz, divided by the efficiency of the source
(0.2 % of the supply) in `total_supply`, amplifiers, converters, adders, memory traffic at 4 pJ per bit and the host's arithmetic; `m4` turns the question round (what one part would have to reach). `chips9.py` scales published chips to 25.6 billion products. `netlist8.py` counts the full adders behind the reads and checks the circuits gate by gate.

**The arithmetic of two additions to the paper** (31 December 2026; one program each, in `recount/`, on the stored results of the study; this paragraph came in with them). `ternary_step.py`, the ternary step alone: energy per product = energy per token over the 25,598,361,600 products; time per product = 8 times the length of a read, one for each bit of the activation, or 4 times with two bits per slot;
rate per area = 100 W per cm2 over the energy per product; the clock at the gates = 8 bursts of a cell (`clk1`); the adding that stays = full adders left per 32 products times the energy of one, over 32 (`add_fJ`). `diodes_without_bias.py`, a diode without bias at each strip of a tap: F^2 = 2 P T / N, with P the power per count that both strips give (`power_strip` for one), T the time of integration,
7.14 ps in every slot, and N = M / P_ref the noise of the receiver, where M is the product of noise and reference per diode. `diode` turns this round to the reference that a read of n slots needs when the arms' noise and the fixed errors have taken their part of 1 / F^2; `token` gives the energy per token by part with the rules of the paper's Table 14; `best` looks for the cheapest read, `bound` for the largest M at which a token costs what the graphics card takes.

## 14. Part IV's pumped pair in the unit, and a reader by light

**The pair** (in-model, one program). `model/pump/pairfast.py` `Pair` integrates Part IV's circuit of two resonant-tunnelling diodes with a pump at twice the carrier (Part IV's own programs: `p4_*.py`, released with Part IV); `pumplib.py` runs one pair as a clocked decision on a small seed current. `u2_load2.py`: a pair as the source of a clock line behind an ideal step-down; `u3_*.py`: a pair as the reader of a tap, with the noise of hot arms and of
the pair; `u4_points3.py`, `u4_energy3.py`, `u4_table3.py`: operating points and energy per token, the third and last form. `u2_joined.py` steps kinetic arms and a pair together, through `joint8.py`, the cloud task's program `joint.py` with four additions.

**Light** (arithmetic on published devices). `model/photon/photlib.py`: phase of a slot modulator from the voltage of one count, shot noise in counts, light energy for a wanted spread; `v2_photonic.py` repeats the record's row, `v3_tap.py` does a tap of 4 cells with reads of many slots.

## 15. The small ternary networks (one program; a second one by the independent check)

**Shape** (`model/err/net8.py` `Net`, `Block`): a decoder-only transformer on bytes. Two sub-layers per block with RMS normalisation before each: causal attention with rotary positions, and a gated feed-forward part (SiLU). Context 256 bytes. The networks:

| paper | file in the package | blocks; width; heads; feed-forward | parameters |
|---|---|---|---|
| the small ternary network | `model/err/net/ternary.npz` (its twin in full precision: `full.npz`) | 4; 256; 4; 512 | 2.75 million |
| the two larger ones | `model/err/card/net/t6x384.npz`, `t8x512.npz` | 6; 384; 6; 768 and 8; 512; 8; 1,024 | 9.0 and 21.2 million |

**Ternary matrices in groups** (`ternarise`): all matrices of attention, feed-forward part and output head. In every group of 128 weights along the inputs a weight becomes 0 if its size is below half the mean size of the group, else its sign; the scale is the mean size of the weights that are kept. **8-bit blocks** (`block8`): the input of every ternary matrix in blocks of 32 in the form `odd` of
Section 13. Trained with the straight-through method on 1.1 million bytes of the published Parts of this series (`train8.py`, `g_train.py`).

**Where errors go in** (`model/err/unitnet8.py`; on the graphics processor `g_engine.py`): at the block sums, as the reads of the unit would make them. `Reads`: every read of K cells is off by a number of valid spacings with a given probability, in the slot's place value. `Analogue`: normal noise on reads that are not rounded. `Fixed`: a fixed error of every cell, for arms of the wrong length, together with
thermal noise, through digits and decoding. `compare` gives the KL divergence per byte, the share of equal top bytes and the loss. The independent check has the same forward pass in numpy (`model/check/c2_net.py`).

## 16. The programs of the author's cloud tasks

`cloud/part8-cloud-model/model/tern3.py` is Part VII's design program `core3.py` with the clock factor added; `s1_free.py` to `s3_sign.py` run cells and draw rows with it; `kin_gate.py` adds a clock per slot and floating strips to Part VII's kinetic arm; `u1_unit.py` and `scripts/counts.py` are the first arithmetic of the unit.
`cloud/part8-cloud-rtd-pair/rtd-pair/runs-rtd/scripts/pairread.py` runs Part IV's pair on the read of one arm, `runs-joint/scripts/joint.py` steps pair and kinetic arm together. They are the starting point of this study and claims that it checked, not its results. The copies that the study ran, with what was changed in them named in their first lines, are the files `cl_*.py` in `model/design/cloudcheck/`,
`model/physics/` and `model/pump/`, and `model/pump/joint8.py`.
