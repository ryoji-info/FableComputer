# Hand-over of the first code to stage B

Written by the subagent of stage A, 24 December 2026. All files are in this folder. Start with this page, then `notes.md`, then `cell3.py` (its head lists every key). The results of stage A are in `REPORT.md`.

## 1. Which module and function runs a row

| file | what |
|---|---|
| `cell3.py` | `Cell`: geometry, stack, edges. `Job`: rows that share a cell, a law, a time step and the tables in time. `finish`: the reads. No run. |
| `card3.py` | `run(job)`: all rows of a job on the graphics processor. **Use this.** Only in processes started through `..\common\with_gpu.py`. |
| `sim3.py` | `run(job)`: the same step on the processor (numpy). Same results to 5e-14. 0.2 to 0.4 ms per step for up to 5 rows. |
| `lin3.py` | `Lin(cell, n, ...)`: linear cell at rest without a drift: `.rms()` noise of the read, `.modes()` free waves. |
| `pump3.py` | for B2 and B3: `floquet(...)` growth rates, `growth(...)` a check of them, `one_slot(...)`, `steps_for(cell)`, `pumped(name)`. |
| `rows3.py` | the sets of stage A: rows, seeds, read rules with lost rows, tables. `one_clock` and `count` work on any rows with the same tags. |
| `arms3.py` | the arms of the plan, the bits, the package's `recount.py` as `RC`. |
| `held3.py` | held states of arms, `held_first.json`. |
| `tests3.py`, `t1_old_model.py`, `t7_card_cpu.py`, `modes3.py`, `threshold3.py` | the tests; `modes3.py` and `threshold3.py` make the matrix of two steps on the processor. |

A row is a dict, a job is a list of rows:

    import cell3 as M, card3
    cell = M.Cell("quarter", (136.056, 85.290, 136.056), (5, 5, 5))           # kind, lengths in nm, stack (d_T, d_S, d_B) in nm
    rows = [dict(form="P", fast={"T": 0.060}, lv0={"S1": -0.20}, lv1={"S1": 0.40}, bits=[0, 1, 0], J=0.05975)]
    job  = M.Job(cell, rows, "G", nslots=3)                                    # law "M" or "G"
    r    = card3.run(job)                                                      # r["Z"][row, read end, slot], r["umax"], r["hmin"], r["dead"], r["dead_t"], r["two"]["E"], r["state"]

What comes back: `Z` read of the plan's 1.5, `Zr`, `Zl` the two ends, `Y`, `Yr`, `Yl` Part VI's y, `Z1` round 1's read, `two` the phasors at 2 THz (keys Z, E, Y, EY; E = even part of the two ends), `umax`, `hmin` over all nodes and steps, `dead`, `dead_t` (time of a loss; phasors after it are not to be used), `state` (h, w, P at the end), `um`, `hm` per 800 steps, `rec` (all records) with `keep=True`.

## 2. How things are given

- **Cell.** `M.Cell(kind, lengths, stack, N=None, edge=10.0)`. "quarter": lengths from the source end; electrodes T, S1, S2. "mirror": lengths per half from the middle; electrodes T, TL, TR, Si, So, SoL, SoR. N = grid cells; default 3.61 nm per cell (99 and 198 for Part VI's lengths; an even number for a mirror). `edge=0`: sharp K with Part VI's constants, only for 5/5/5.
- **Law.** Third argument of `Job`. **Friction time.** Row key `tau`: `M.TAU["85"]` = 3.4359, `M.TAU["40"]` = 1.6169.
- **Levels.** Row keys `lv0`, `lv1` (bit 0, bit 1), any electrode with a level, also `"T"` (whole top gate) and `"So"` (both outer gates). `bits`: one per slot, or None (always bit 0).
- **Voltages.** Row key `fast`: `{electrode: a}` (1 THz, a sin w0 t), `{electrode: [a at 1 THz, a at 2 THz]}`, or a list of `dict(electrode=, THz=1 or 2, a=, phase_deg=)`. Form `"V"`: a W_e(x) K_S(1) r_e(x) with r_e = r_T(x) for a top gate and 1 for an S gate. Form `"P"`: a W_e(x) m_s K.
- **Time.** `Job(..., env="slots")`: Part VI's window in every slot, start at `Tset` = 150. `env="steady"`: raised cosine of `ramp` units from t = 0, then constant; give `tend` (end of the run) and `reads` (ends of the read periods, absolute times). All voltages of a job share the envelope.
- **Source end (quarter).** Row keys `R` (ohm um in the path of the wave), `J` (drift), `end` "density" (kept, both laws) or "pressure" (law M only).
- **Side contact (mirror).** `gc`, `lc` (nm), `kappa`. `Job(carry=False)`: round 1's rule.
- **Noise.** Row keys `noise` (scale), `W` (0.686), `seed`. `Job(sigma=15.0)`; 0 = round 1's noise. Seeds of stage A: 3,000,000,000 to 3,079,999,999 (sets), 3,800,000,000 to 3,900,000,999 (tests). Take another range; seeds have 64 bits.
- **Time step.** `npp` steps per half carrier period; 400 on 3.61 nm for the stacks 5/5/5 and 2/2/2, as in Part VI. Rule: (wave speed + flow) dt/dx at most 0.8. **A far top gate makes the wave faster in the gap** (table in section 4). `Job` scales the hold of the random numbers with npp (8 steps at 400). Set `dec` (a record every dec steps) to 2 npp/400 yourself, so that the read sees 400 values per carrier period.

## 3. How a growth rate is measured

`pump3.floquet(cell, row, law, settle=100, parity="odd")`, exact, no fit. The cell runs under its steady pump until it repeats itself (`repeats_to` says how well). Then every number of its state is changed by +1e-6 and -1e-6, and all these copies run one carrier period on the card. The differences are the matrix that takes a small wave through one period. Its eigenvalues z give the rates ln|z|/T_c. The four largest come back, with a frequency that is known up to whole multiples of 1 THz and up to its sign. "odd" keeps to the waves that a mirrored arm reads. A quarter cell always gets the whole matrix. The rates about a state that does not repeat itself mean nothing: look at `repeats_to` and `lost`.

`pump3.growth(cell, rows, law, settle=40, tend=160)`, a check on another way: two runs from rest with a small disturbance + and -; half the difference, read as phasors over successive carrier periods, is fitted by a sum of powers. `late_rate_per_ps` is the slope of its size over the second half.

`pump3.one_slot(cell, rows, law)`: weak input +0.01 on SoR and -0.01 on SoL, 1 THz, phases 0 and 90 degrees, in the window of one slot from rest; the run without an input is taken off; output = odd part of y over the period that ends at 38.864; 2 x 2 response with its singular values. `pump3.pumped("run_B")` and `pumped("cell_W")` make the cells and rows of the plan's B3.

**Checks of these tools** (`pump3_test.json`, `last_card.log`, `pump3_grid.json`; tests, not results of stage B):

- Arm M0 with c220 and kappa 0.45, no voltage: `floquet` gives -0.9177 per ps at 1.0073 THz under both laws; the linear program gives -0.9177.
- Run B's cell on the stack 28/6/50 (332 cells, 800 steps per half period), pump on both outer gates:

| law | scale of the pump | rate per ps, `floquet` | `growth` | expected in the plan (law M) | one slot, largest / smallest | expected (law M) | largest speed, settled (with the start) | expected (law M) |
|---|---|---|---|---|---|---|---|---|
| M | 0 | -0.6684 | -0.6706 | -0.67 | 1.371 / 1.371 | 1.37 | 0 | |
| M | 0.9 | -0.1361 | -0.1361 | -0.11 to -0.13 | 4.39 / 0.64 | 4.66 | 0.300 (0.318) | 0.305 |
| M | 1.0 | -0.0985 | -0.0985 | -0.07 to -0.08 | 4.90 / 0.59 | 5.30 | 0.341 (0.371) | 0.359 |
| G | 0 | -0.6684 | -0.6690 | | 1.371 / 1.371 | | 0 | |
| G | 0.9 | -0.6683 | -0.6678 | | 2.02 / 0.91 | | 0.215 (0.245) | |
| G | 1.0 | -0.6685 | -0.6684 | | 2.08 / 0.87 | | 0.235 (0.268) | |

- On twice the cells (664, 1600 steps): law M -0.1346 and -0.0982, gains 4.39 and 4.90; law G at scale 1.0 -0.6703, gain 2.08. So the grid is not the reason why the rates under law M are 0.01 to 0.03 per ps below the expected ones and the gains 6 to 8 % below. I did not find the reason. The unpumped cell agrees with the expected numbers.
- The two ways agree to 0.00001 per ps where one wave stays (law M with the pump), and to 0.002 per ps where the wave has died out before the end of the run (`late_rate_per_ps` is useless there).
- Under law G the least damped odd wave has the rate of the unpumped cell at these scales. Look at all four rates that `floquet` returns, not only at the first.

For a drift use `floquet` with rows that have J. At level 0 the uniform flow is the steady state. A level makes the drifting state uneven; it needs about 60 units to settle.

## 4. The card, and how long rows take

`python -B -X utf8 ..\common\with_gpu.py first_<something> python -B -X utf8 <script>`. The card program is compiled at the start of `run` (about 1 s). `batch3.py` runs several commands in one hold of the card. The other code often holds the lock for 10 minutes; start a job in the background and wait for its notice.

| job | seconds |
|---|---|
| 256 rows of 17 slots, 198 to 230 cells, law M | 17 to 19 |
| the same, law G | 30 to 35 |
| 90 rows of 17 slots, law G | 12 to 13 |
| 146 rows of 17 slots, 428 cells, 800 steps per half period, law G | 68 |
| `pump3.py` as it is: 2 `growth` (6 rows), 2 `one_slot` (9 rows), 6 `floquet` on 332 cells, 2 on 198 | 26 in all |
| `pump3_grid.py`: 2 `one_slot`, 3 `floquet` on 664 cells, 1600 steps | 40 in all |

The time grows with the number of rows only above about 60 rows. One thread per node: up to 1,024 nodes per row. The shared memory (48 kB) allows about 590 nodes per row with a drift and 750 without.

| cell | cells at 3.61 nm | largest K at rest | steps_for(cell) |
|---|---|---|---|
| arms of stage A, 5/5/5 | 198 to 230 | 0.4309 | 800 (400 was used, as in Part VI; the function is cautious: it reckons with a density of 1.5 and a flow of 0.4 at once) |
| Part V's quarter cell, 2/2/2 | 80 | 0.2658 | 400 |
| run B's cell, 28/6/50 | 332 | 1.7440 | 800 |
| cell W | 302 | 3.0073 | 1200 |

## 5. What of the plan's 1.3 is not built or not tested

- **Run with noise and with all tests:** the stack 5/5/5; levels on Si, SoL, SoR; the clock on TL and TR in antiphase at 1 THz in form V; the side contact with exchange; both laws; both friction times.
- **Run with noise at rest:** the quarter cell with 0 and 150 ohm um in the path of the wave (T5, against the linear program).
- **Run without noise on 5/5/5:** form P, a drift, levels on S1 of the quarter cell (T2, T3).
- **Only compared, card against processor** (T7, 21 rows of two slots): voltages at 2 THz with a phase, 1 and 2 THz on the same gate, levels on T, a drift with levels and noise, a clock on a cell with 57.2 and 150 ohm um. Both programs do the same there. That they do what the plan says rests on reading the plan, and for the 2-THz voltages and the level on T also on the test with run B's cell (section 3).
- **Other stacks:** run B's cell (28/6/50, level on T, 2-THz pump on So) was run without noise as the test above. Cell W and the stack 2/2/2 were not run. Their numbers are printed by `cell3.py` when it is started alone: 2/2/2 g = 0.93436 and 1.24581, K = 0.24001 and 0.26580; run B g = 4.61682 and 17.44133, K = 0.56727 and 1.74398, share of the top gate 0.17647 and 0.66667; cell W g = 1.95195 and 31.17871, K = 0.32698 and 3.00733, share 0.04078 and 0.65140 (first under the S gates, then in the gap, at rest density 1).
- **Not built:** frequencies other than 1 and 2 THz (a 0.5-THz wave needs new tables in `cell3.Job.tables` and new columns `RV`); different envelopes for pump and input in one job; a side contact in a quarter cell; a drift or a resistance in the path in a mirrored cell; the "pressure" form of the source end under law G; two cells coupled to each other.

## 6. For B1 and B2

- B1: `Cell("quarter")`, form "P", `fast={"T": clock}`, `lv0={"S1": -0.20}`, `lv1={"S1": 0.40}`, `J`, `end="density"`. Test T3 ran design D held: law M 0.3988 (60.2 degrees), law G 0.3240. Rows with a drift and rows without one may share a job. `arms3.Arm` makes mirrored arms only; for `rows3.one_clock` and `count` the rows need tags as in `rows3.Set.row` and the bits `arms3.BITS`.
- B2: `Cell("quarter", (109.967, 68.936, 109.967), (2, 2, 2))`, pump `[dict(electrode="S1", THz=2, a=p), dict(electrode="S2", THz=2, a=-p)]` in form "P". Read Part V for the sign and phase of its pump; I did not. The default grid is 80 cells there (3.61 nm).
- The source end of a quarter cell has one condition on the stress while fluid flows in and another while it flows out. So a small wave obeys linear equations only where the flow at the source is driven by a pump or a drift that is large against the wave. `floquet` is right there, and wrong for a quarter cell at rest (p = 0, J = 0).
- Law G has no "pressure" form of the source end.
