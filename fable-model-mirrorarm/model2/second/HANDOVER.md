# Hand-over to stage B (second code)

For the subagent that takes this folder over: Part VI's and Part V's quarter cells with a drift, with a contact in the path, with a 2-THz pump, and closed pumped cells on other stacks (PLAN2.md, section 4). Written by the subagent of stage A. Numbers of the tests are in `REPORT.md`, the course of the work in `notes.md`. What is not built and not tested is in section 8.

## 1. Files

| File | Use |
|---|---|
| `cell3.py` | the model and the array program for the processor; the head of the file has the equations and the scheme |
| `cell3_gpu.py` | the same scheme as one kernel for the card; `Kernel3` takes the same arguments as `Cell3` and gives the same result |
| `lin3.py` | linear answers of the code's own step (small waves, thermal noise at rest, steady state with a drift) |
| `drive3.py` | half-adder sets: tuning, frozen choice, test rows, result files |
| `rate3.py` | **growth rate of a small wave under a steady 2-THz voltage**: worked example with the two closed pumped cells and with Part V's quarter cell |
| `tests3.py`, `t3_drift.py`, `t3_why.py` | examples of quarter cells with and without a drift |
| `chain.py` | several scripts one after the other in one hold of the card |
| `mk_report.py`, `report_texts.py`, `report_template.md`, `mk_rows.py` | make `REPORT.md` and `ROWS.md` of stage A; write your own report under another name |

Python: `$env:OMP_NUM_THREADS='2'; & "python" -B -X utf8 <script>`.
Card: `python model2\common\with_gpu.py second_<name> <python> -B -X utf8 <script> ...` (tag begins with `second_`; one job at a time; at most about 15 minutes).

## 2. A cell

    import cell3 as C
    g = C.quarter(240)                                                      Part VI's quarter cell, 136.056 / 85.290 / 136.056 nm, stack 5/5/5
    g = C.quarter(n, (109.967, 68.936, 109.967), stack=(2, 2, 2))           Part V's quarter cell
    g = C.mirror(n, (339.503, 201.978, 57.797), stack=(28, 6, 50))          mirrored cell; the three lengths of one half, inner side first
    n = C.cells_for(lengths, "quarter" | "mirror")                          number of cells of 1.489 nm
    g = C.mirror(n, lengths, k_edge=0)                                      K with a step at the gate edges (round 1, Parts V and VI)

Electrodes. Quarter cell: `T` (top), `Ss` (S gate on the source side), `Sd` (S gate on the drain side). Mirrored cell: `TL`, `TR`, `Si`, `SoL`, `SoR`; `So` = both outer S gates, `T` = TL and TR.

A gate edge must lie at least about 35 nm from an end of the cell: the program takes h_s, K and the voltages at the wall from the last cell, and stops with an assertion if they still change there. (Cell W: 50.03 nm, fine.)

## 3. A row

    r = C.row(levels, fast, form, law=, tau=, J=, R=, gc=, lc=, kappa=, carry=, W=, seed=, sigma=, env=)

| Argument | Meaning |
|---|---|
| `levels` | `{gate: [level per slot]}`; also `"T"` = shift of the rest density under the whole top gate. One number per slot; the last one goes on |
| `fast` | list of `(electrode, 1 or 2, amplitude, phase in degrees)`: E(t) a sin(k w0 t + phase); 1 = 1 THz, 2 = 2 THz |
| `form` | `"P"` or `"V"`, for all voltages of the row |
| `law` | `"M"` or `"G"` (the same for all rows of a batch) |
| `tau` | friction time: `C.TAUS["85"]` = 3.4359, `C.TAUS["40"]` = 1.6169 |
| `J` | drift (quarter cell only) |
| `R` | contact in the path of the wave, in ohm um (quarter cell only; 0 = ideal end that keeps the density). It brings its own thermal noise when `W` is given |
| `gc`, `lc`, `kappa`, `carry` | side contact at the middle (mirrored cell only) |
| `W`, `seed` | width of the cell in um for the thermal noise, and the seed; leave both out for no noise. Scale 1 is W = 0.686 |
| `sigma` | smoothing of the noise in nm (15; 0 = round 1's noise) |
| `env` | envelopes of the 1-THz and of the 2-THz voltages: `"slot"` (Part VI's clock window), `"steady"` (switched on with a raised cosine of 6 units, then constant), `"on"` (constant from t = 0). The same for all rows of a batch |

Several voltages on one electrode, and voltages at both frequencies in one row, are allowed. Rows of one batch share the geometry, the law, `sigma` and `env`; everything else may differ from row to row.

## 4. Running and reading

    import cell3_gpu as G
    k = G.Kernel3(g, rows); o = k.run(tend, C.log); k.close()               on the card
    o = C.Cell3(g, rows).run(tend, C.log)                                   on the processor (same numbers; for a few rows and short times: 8 rows of 194 cells need about 2.7 ms per step)

`o` holds time series with one value per 32 steps: `t`; `yr`, `yl` (Part VI's y at the right and left end); `ar`, `br`, `al`, `bl` (h - h_ref and P on the wall faces, means); `umax`, `low` (largest speed, lowest density of the block of 32 steps, all cells); `charge`; `state` at the end `[row][h, q or p, P][cell]`.

    Z = C.reads(o, k.T, nslot)["y"][row, slot, read end, right or left]     the read of PLAN2.md, 1.5, at 1 THz
    y = C.output(Z, g)                                                      quarter cell: the right end; mirrored cell: the odd part
    z = C.phasor(o, k.T, "y", t0, t0 + C.T0, slot, j=2)                     any window; j = 2: the 2-THz part.  "part6": Part VI's y
    C.lost_at(o), C.extremes(o)                                             time of a loss (inf: none); largest speed and lowest density per row

Start: rest at the levels of slot 0; with a drift the steady state of the scheme (found by `lin3.steady`). Another start state: `Kernel3(..., state=array [row][3][cells + 1])`.

Time step: at least 1,751 steps per half carrier period, more if the grid needs it (`Tables(g, rows).m_need`; the package's rule). A cell with a far top gate has a large K and takes more steps by itself (run B's cell 3,246, cell W 4,375).

## 5. Growth rate of a small wave under a pump

`rate3.py` does it (`run`, `step`, `fine` through `with_gpu.py`; `read` without the card; table in `logs\rate3_read.md`). The way:

1. Put the pump on with `env=("steady", "steady")`, constant from t = 6 on.
2. **Mirrored closed cell.** The pump is even about x = 0, so the pumped state is even. Start with density + 1e-4 sin(pi x / 2L). The odd part of y at the two ends is the small wave alone, down to rounding.
   **Quarter cell.** Run two rows per pump, with + eps and - eps sin(pi x / 2L). Half the difference of their y is the wave. Take eps = 0.06, not less (see below).
3. Fit the 1-THz phasor over every carrier period. The slope of the logarithm of its size, divided by 0.24735, is the rate per ps (amplitude). Use only periods in which the wave is neither at the level of rounding nor large (limits `LIM` in the script). Look at the scatter about the line: if two waves of nearly the same rate beat, take a longer run.
4. The largest speed is `o["umax"]` over the last periods. It is that of the pumped state as long as the wave is small.

What came out (0.85 ps):

| cell | law | result |
|---|---|---|
| run B's cell, scales 0, 0.9, 1.0 | M | -0.667, -0.109, -0.076 per ps; speeds 0.309 and 0.354 (plan: -0.67, -0.11 to -0.13, -0.07 to -0.08; 0.305, 0.359). Twice the cells: -0.112, -0.077 |
| cell W, scales 0.85 to 1.0 | M | -0.054, -0.010, +0.031, +0.080; twice the cells -0.055, -0.004, +0.037, +0.084 (plan: -0.049, 0.003, 0.048, 0.088) |
| both | G | decay at every scale: run B -0.67 to -0.68, cell W -0.46 to -0.39 per ps |
| Part V's quarter cell, 194 cells, R = 0 | M | rate 0 at p = 0.1435 (K as a step), 0.1441 (10-nm edge) |
| the same | G | decays faster than 0.4 per ps for p = 0.10 to 0.16 |

**The source end of Part V's cell: read this before B2.**

- This code's ideal end keeps the density, sets the stress to zero while fluid flows in, and sets no condition on the stress while fluid flows out ("density kept" in Part V's package, `source_end\README.md`). For that end the package has the onset 0.1438 / 0.1445 for its second code (240 cells). Mine agree with it.
- The plan's "known" values 0.1463 and 0.1465 are in that file the ones of the control (density and stress held at all times) and of the end that keeps the pressure. With both conditions held at all times my array program gives the rate 0 at p = 0.1462 (194 cells, K as a step; rates -0.040, -0.015, +0.002, +0.024 per ps at p = 0.14, 0.144, 0.1465, 0.15; `scratch\ctl.py`, `logs\ctl.log`).
- In the array program the control is `Cell3(..., branch="in")`. The kernel does not have this switch.
- The program decides the flow direction once per step. A wave whose own flow at x = 0 is below about 4e-4 cannot move that decision by one step. It then sees another end than a larger wave, its rate comes out lower, and an irregular rest of 1e-5 to 1e-4 stays at 1 THz. So the onset depends on the size of the wave (Part V's README says the same). State the size with every rate.
- Part V's pump in the terms above: `fast=[("Ss", 2, p, 0), ("Sd", 2, p, 180)]`, form P, all levels 0.

## 6. Half-adder sets of quarter cells (B1)

`drive3.py` runs them if a file `sets_extra.json` in this folder describes them. I tested the way with 4 rows (`scratch\qtest.py`), not with a full set. Example:

    {"P6D-G": {"S": 8, "kind": "quarter", "arm": "quarter", "law": "G", "friction": "85", "friction_ps": 0.85, "tau": 3.4359, "J": 0.05975, "R": 0.0,
               "clocks": [0.06], "nominal": 0.06, "lengths": [136.056, 85.29, 136.056], "levels": {"Ss": [-0.2, 0.4]}, "clock": {"T": 1.0}, "form": "P"}}

`S` is the number in the seed formula (0 to 7 are used; every set needs its own). Then, through `with_gpu.py`: `drive3.py go 800 tune:P6D-G freeze:P6D-G test:P6D-G:1`, and without the card `drive3.py read`.

- `drive3.py read` writes `result_second.json` and `held_second.json` again, with all sets it finds. These are result files of stage A. Change the names in `result()` first, and take your sets from there for `stageB_second.json`. Copies of stage A's `result_second.json`, `held_second.json`, `ROWS.md` and `REPORT.md` are in `stageA_final\`.
- In a quarter-cell row `Z` is the right (drain) end. `Z_ends.left` is the source end. `Z2_even` has no meaning there.
- Part VI ran its published designs with K as a step. `drive3.py` uses the 10-nm edge of the plan for every row of the kinds tune and test (`MODEL`).
- Held states with 150 ohm um in the path: `C.row(..., R=150)` with one level, three slots, as in `tests3.py`, `held` (T3).

## 7. The card

- One block of threads per row. Rows with more than about 670 cells (law G, one voltage, side contact) are cut into two or more overlapping blocks by themselves (`k.parts`). The result does not depend on the cut (tested).
- 34 blocks run at the same time. A batch takes as long as the next multiple of 34 blocks.
- Seconds for 17 slots (863,520 steps) and up to 34 rows: mirrored arm of 480 to 558 cells 17 to 20 (law M), 20 to 23 (law G); quarter cell of 240 cells about 12 (law M) and 19 to 27 (law G). So 146 rows of a quarter cell under law G need about 2 minutes.
- `rate3.py run` takes about 10 s, `fine` about 40 s.
- After every job `with_gpu.py` gives the card to the other code for 30 s.
- If `nvcuda` says error 701 at the launch: too many registers for the number of threads (`registers()` in `cell3_gpu.py`).

## 8. What is not built or not tested of the plan's 1.3 and of stage B

- **Not built:** a quarter cell in several blocks with a noisy contact in the path (assertion). Part V's cell (194 cells) and Part VI's (240) fit into one block.
- **Not tested:** a quarter cell in several blocks without that. A drift together with a contact in the path under law G in a full set of rows (short runs of the card against the processor: tested, T7). A quarter cell with a level under the top gate.
- **Other stacks than 5/5/5** are tested by: the card against the processor on 28/6/50 (T7); the closed form of K against the plan's numbers; the growth rates above (28/6/50, cell W's stack, 2/2/2). Noise on another stack was not run.
- **The one-slot gain of B3 (b)** was not run. Rows: `env=("slot", "slot")`, pump voltages at 2 THz as in `rate3.cell`, input `("SoR", 1, 0.01, phase), ("SoL", 1, -0.01, phase)` for the phases 0 and 90; output `C.output(C.reads(o, k.T, 1)["y"], g)[row, 0, 0]` (the period that ends at 38.864). The 2 x 2 response has the columns (Re, Im) of the two outputs over 0.01.
- **The end that keeps the pressure** (contact test) was not carried over; nor the control end in the kernel (section 5).
- Under law G the source end keeps m K (h - H0) = -Z (q - J) with q = h u(p, h). Keeping the bracket B in place of the density would be another end.
