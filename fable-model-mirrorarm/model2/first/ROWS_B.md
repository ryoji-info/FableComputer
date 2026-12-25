# Rows of the first code, round 2, stage B

Written by `b_make2.py`, 24 December 2026, 09:49 JST. For the recount: this page and the files named here are enough.

## B1: row files in `b_rows\`

The layout is stage A's (`ROWS.md`, "Layout of a row file"), with these differences:

- `job` also has `geometry` ("quarter"), `design` ("N" or "D") and `drift_J`. The cell runs from the source end x = 0 to the drain x = L. The output is read at x = L.
- `Z` is **the output of the arm by the read of the plan's 1.5** at x = L. `Zright` is the same. `Zleft` is what the same formula gives at the source end; it is not an output. `Y` is Part VI's y at x = L, `Z1` round 1's read.
- `second_harmonic_even_at_42_864` holds the size of the 2-THz part of y at x = L.
- A row's `fast` is {"T": clock} in form P; its levels are `lv0` and `lv1` on S1 (the source-side S gate); `J` is the drift, `R` 0, `end` "density".
- Tags: `<set>_c<clock>_<A or B>_<mark>`: `nf` without noise; `t1_k` tuning pair k; `n1_k` test pair k; `ft1_k`, `fn1_k` tuning and test pairs on twice the cells.
- Seeds: 3,200,000,000 + 10,000,000 set (P6N-M 0, P6N-G 1, P6D-M 2, P6D-G 3) + 1,000,000 kind (tuning 0, test 1, twice the cells 2 and 3) + 500 arm (B) + pair. The rows of `half_<set>.json` have the seeds of the set's tuning and test rows: the same noise, half the time step. `finehalf_P6N-G.json` has the seeds of `fine_P6N-G.json`: the same noise on twice the cells, half the time step.
- Frozen for the test rows of a set: axes, thresholds and read end from `tune_<set>.json`. For `half_`, `fine_` and `finehalf_` files: from the tuning rows in the same file.

| file | set | rows | cells | steps per half period | noise scales | seeds | rows lost |
|---|---|---|---|---|---|---|---|
| `b_rows\fine_P6D-G.json` | P6D-G | 146 | 198 | 800 | 0, 1 | 3,232,000,000 to 3,233,000,563 | 0 |
| `b_rows\fine_P6D-M.json` | P6D-M | 146 | 198 | 800 | 0, 1 | 3,222,000,000 to 3,223,000,563 | 0 |
| `b_rows\fine_P6N-G.json` | P6N-G | 146 | 198 | 800 | 0, 1 | 3,212,000,000 to 3,213,000,563 | 1 |
| `b_rows\fine_P6N-M.json` | P6N-M | 146 | 198 | 800 | 0, 1 | 3,202,000,000 to 3,203,000,563 | 0 |
| `b_rows\finehalf_P6N-G.json` | P6N-G | 146 | 198 | 1600 | 0, 1 | 3,212,000,000 to 3,213,000,563 | 2 |
| `b_rows\half_P6N-G.json` | P6N-G | 146 | 99 | 800 | 0, 1 | 3,210,000,000 to 3,211,000,563 | 0 |
| `b_rows\test_P6D-G_c0.060.json` | P6D-G | 128 | 99 | 400 | 1 | 3,231,000,000 to 3,231,000,563 | 0 |
| `b_rows\test_P6D-M_c0.060.json` | P6D-M | 128 | 99 | 400 | 1 | 3,221,000,000 to 3,221,000,563 | 0 |
| `b_rows\test_P6N-G_c0.120.json` | P6N-G | 128 | 99 | 400 | 1 | 3,211,000,000 to 3,211,000,563 | 1 |
| `b_rows\test_P6N-M_c0.120.json` | P6N-M | 128 | 99 | 400 | 1 | 3,201,000,000 to 3,201,000,563 | 0 |
| `b_rows\tune_P6D-G.json` | P6D-G | 18 | 99 | 400 | 0, 1 | 3,230,000,000 to 3,230,000,507 | 0 |
| `b_rows\tune_P6D-M.json` | P6D-M | 18 | 99 | 400 | 0, 1 | 3,220,000,000 to 3,220,000,507 | 0 |
| `b_rows\tune_P6N-G.json` | P6N-G | 18 | 99 | 400 | 0, 1 | 3,210,000,000 to 3,210,000,507 | 0 |
| `b_rows\tune_P6N-M.json` | P6N-M | 18 | 99 | 400 | 0, 1 | 3,200,000,000 to 3,200,000,507 | 0 |

`b_rows\bridge_B1.json`: numbers of noise-free pairs with one change of the model at a time (no phasors). `b_held.json`: held states; `Z` is a list of [re, im] at the read ends 38.864, 42.864, 46.864, 50.864, 54.864 of the third slot. `b_finehalf.json`: counts of `finehalf_P6N-G.json`. `b_lost3.json`: the last steps of five rows with the speed at the source end beside the critical speed of law G.

## B2: `b_B2.json`

`rows` is a list. Each row: `law`, `friction_ps`, `R_ohm_um`, `source_end` ("density": the contact law of this study; "both": the control form), `p`.

- `Z_sine_start` = [list of re, list of im], 40 numbers each: phasor at 1 THz of a small wave on the pumped state, over the carrier periods 0 to 39 (each 1/0.247350 time units = 1.0000 ps long), y = Im(Z exp(i w0 t)) with y = h - h_ref at x = L, per unit of the start wave sin(pi x / 2 L). `Z_wave_start`: the same for a start with the wave of the matrix. The factors taken out on the way are already multiplied in.
- **The rate per ps is the slope of ln|Z| against the time over the periods 20 to 39** (`rate_from_phasors_periods_20_to_39` in `stageB_first.json`). Where the wave is not in step with the pump (`in_step_with_the_pump` false), |Z| swings; then two powers per period (z and its conjugate) are fitted to the periods 0 to 19 of `Z_wave_start` (`rate_from_phasors_two_powers`).
- `rates`: the eight least damped small disturbances from the matrix of one pump period, each [rate per ps, frequency in THz between 0 and 1 (known up to its sign and whole multiples of 2 THz)]. `rate_matrix`, `frequency_THz`: the least damped one that is nearer to 1 THz than to 0 or 2 THz.
- `umax`, `density_min`: of the pumped state without a wave, over one carrier period, every node and time step.
- `run_from_rest`: pump switched on over 6 units, start wave 0.002: `Z` per carrier period (79), `umax_per_period`, `umax`, `density_min`, `lost`, `lost_at`.

`b_onset.json`: refinement of the onsets (rates from the matrix). `b_known.json`: the known case in Part V's way of measuring; `Z` per pump, 79 carrier periods; rate = slope of ln|Z| over the periods named in `periods`. `b_grid2.json`: other grids. `b_beyond.json`: pumps above 0.36. `b_size.json`: start waves of different size, `Z` for 150 carrier periods.

## B3: `b_B3_<cell>.json`

Cells `run_B`, `cell_W`, `law_G_closed` (the cell of `..\gain\cells_law_G.json`). `laws` is a list of two (law M, law G). In each:

- `rates`: one entry per scale of the pump, laid out as the rows of B2. The phasors are those of the odd part of y, (right end less left end)/2; start wave sin(pi x / 2 L).
- `one_slot`: one entry per scale. `Y` = three rows (no input; input of phase 0; input of phase 90 degrees), each [list of re, list of im] with 14 numbers: phasor of the odd part of y over the carrier period that ends at `read_ends_after_the_start_of_the_slot`; number `read_index` = 9 ends at 38.864. `Y_right`, `Y_left`: the two ends. Response = (Y of the row with input less Y of the row without) / `input_a` at the index 9; gains = singular values of the 2 x 2 matrix [[re d0, re d90], [im d0, im d90]].

`b_B3_law_G_loaded_with_load.json`: the file's second cell with its load at both ends (`laws_with_load`, law G first). `one_slot_with_load`: input 0.002; `one_slot_with_load_input_0_01`: the plan's input; `one_slot_closed_ends`: the same cell with closed ends, output y. In the first two `Y` is the phasor of the odd part of the wires' potential times `factor` = (1 - t_S)/K_S(1), so that the gain is that of a shift on an S gate. The rest as above. `b_load_rates.json`: its growth rates.
`b_small.json`: one-slot responses with the inputs 0.002 and 0.01. `b_sens.json`: run B's cell with one value changed at a time. `b_charge.json`: charge of the pumped states. `b_load_test.json`, `b_linload.json`: tests of the load. `b_odd.json`: two odd values of B2. `b_visc.json`: the changes of round 1's checker. `b_free.json`: free waves of the closed cells from the linear equations.

## The second program (written for a check of B2 and B3 only)

`b_indep2.json` (Part V's cell) and `b_indep.json` (the closed cells): growth rates and one-slot gains from a second program of another kind, by several grids and strengths of its filter. `Z` = [list of re, list of im] per carrier period, 40 periods; rate = slope of ln|Z| over the periods 20 to 39. `b_weak.json`, `b_weak_cpu.json`: rates of run B's cell at weaker pumps by both programs, and the largest step of the density from node to node of the pumped states. `b_profile_card.npz`, `b_profile_cpu_*.npz`: pumped states at eight phases.

## Files that came last

- `b_consv.json`, `b_consv_b1.json`: law M with the pressure force written so that it keeps the momentum (REPORT_B.md, section 9). `b_consv.json`: `B3` = per cell and grid the rates and the one-slot gains, `B2` = per row of the table the lists `p`, `rate_per_ps`, `umax` and the onset; the rates are from the matrix of one pump period, no phasors are stored. `b_consv_b1.json`: noise-free pairs and the counts of P6N-M and P6D-M; its row files are in `b_rows_consv\` in the layout of `b_rows\`, with the same seeds. They are not part of the sets of the plan: **the recount leaves `b_rows_consv\` out**.
- `b_cons.json`: run B's cell under law M with both forms of the force, with phasors `Z` per carrier period.
- `b_spec.json`: run B's cell under law M with a third scheme (Fourier series in x), with `Z`.
- `b_end5.json`: law G, Part V's cell: largest outflow at the source end over the critical outflow, for pumps up to the end of the pumped states.
- `b_indep2g_G.json`, `b_indep2g_M.json`: the second program for the rows of B2 that `b_indep2.json` does not have. `rate_per_ps` is the slope over the periods 20 to 39, `rate_two_powers` a fit of two powers per period to the periods 4 to 39 for waves that are not in step with the pump.
- `b_onset_second.json`: the onsets of the second program from `b_indep2.json`, `b_indep2g_G.json` and `b_indep2g_M.json`. `b_where.json`: where in the sheet its largest step of the density lies.
- `b_wire_slots.json`, `b_wire_rates.json`: the loaded cell under law G with the second program, by the letter of lane D's file. `b_wire2.json`: the same with other treatments of the wall; `variant` says which.
- `b_check_held.json`: the held states of `b_held.json` at three read ends, and against Part VI's Table B12.
- `b_again_*.json`: tests repeated by the third subagent: `count` = B1 counted again from the row files, `cpu_M`, `cpu_G` = rows of B1 run again on the processor, `card` = known onset and rates at full voltages run again.
- `b_old_stageB_first_0707.json`, `b_old_ROWS_B_0707.md`, `b_old_REPORT_B_0708.md`: these files as the second subagent left them.

`b_B1.json`, `stageB_first.json`: the driver's counts. The recount should open them last.
