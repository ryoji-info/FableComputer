# For the paper: what the second code found (lane second, round 1)

Label of every number here: *in-model, one program (the second code)*, until the first code and the blind recounts are set beside it. Written on 27 December 2026.

## Text (could stand in the paper; under 700 words)

**The cell.** A cell is two equal arms on one clock line. The second arm has its clock halves exchanged, so the strips read the difference of the two arms. In the
second code a cell with weight +1 gives a step of 0.574 (friction time 0.85 ps) and 0.398 (0.40 ps) in the units of Part VII. The second arm gives exactly minus the first. So a cell with
weight 0 reads zero. Earlier bursts leave less than 0.00002 steps, a changed weight at most 0.0023 steps.

**The row.** A row adds K cells on one strip pair, and the read is a count. We counted rows of 1 to 64 cells at the thermal noise of 353 K, with the sign of the burst as input or with
bursts on or off, and with weights that are held or new in every slot. No read of 16 cells was wrong in 5,120 reads, and none in 2,526 reads at twice the noise.
With the sign of the burst as input, a count is odd or even like the number of weights that are not zero. This parity doubles the distance to the next valid count.
With it no read of 64 cells was wrong in 768 reads. With the nearest count 3 of 640 were wrong at 0.40 ps and none of 640 at 0.85 ps. New weights in every slot
counted like held ones.

The noise of a row grows with the root of K, and the noise of following slots is not correlated. One cell has a spread of 0.015 steps at 0.85 ps and of 0.020 to 0.021 steps at 0.40 ps. A Gaussian
estimate from this spread agrees with the wrong reads that we counted at twice the noise. At thermal noise it stays below one wrong read in 10^9 for rows of up to 29 cells (0.85 ps) and 14 cells (0.40 ps) with
the nearest count, and of up to 120 and 64 cells with parity. This is an estimate, not a count.

**Unequal arms.** Arms of unequal length cost more than the noise. We let the length of every arm scatter by 1.0 % (standard deviation) and trimmed nothing. A row of 16 cells is then off by 0.18 steps
(0.85 ps) and 0.20 steps (0.40 ps) even without noise, 3.1 and 2.5 times the thermal spread. The nearest count is wrong in 4 and 15 of 512 reads. With parity none is wrong, also not in
rows of 32 cells (0 of 256 each). An estimate from the cells and the noise gives parity about one wrong read in 10^8 and 10^6 for 16 cells, but 6 in 10^5 and 7 in 10^4 for 32 cells. A shift of the inner S gate's level brings a cell with weight 0 back to zero in 15 of 16 cases.

**Two bits per slot.** Four sizes of the burst carry two bits. The sizes must come from a measured table, because the output does not grow in proportion to the clock. With digits -3, -1, +1, +3 and parity, a row of 16 cells
read right in 512 of 512 cases at each friction time. Without parity 4 and 26 of 512 were wrong. With digits 0 to 3 there is no parity, and a row of 16 cells fails (5 and 6 wrong of 256). A row of 8 works at
0.85 ps, a row of 4 at both friction times.

**One slot per activation.** An 8-bit activation can also set the size of one burst, and the read is then not rounded. A row of 16 cells keeps a ratio of 30 dB (0.85 ps) and 28 dB (0.40 ps) between the
mean square of the sum and that of the error. The noise sets this limit, not the table: without noise the ratio is 70 and 67 dB. More cells do not change it.

**Limits.** Apart from the unequal arms the arms are equal. They do not act on each other, the strip adds exactly, and the reference phase, the thresholds and the burst sizes are exact numbers. The reader has no
noise. Nothing is built.

## Tables

**Table A. Rows of equal arms with full bursts: wrong reads.** With the sign input: wrong with parity / wrong with the nearest count, of the reads. With bursts on or off: nearest count.

| weights, input | friction time (ps) | step | spread of one cell (steps) | 16 cells, thermal noise | 16 cells, twice the noise | 64 cells, thermal noise | 64 cells, twice the noise |
|---|---|---|---|---|---|---|---|
| held, sign of the burst | 0.85 | 0.5735 | 0.0147 | 0 / 0 of 1,024 | 0 / 0 of 512 | 0 / 0 of 256 | 0 / 5 of 128 |
| held, sign of the burst | 0.40 | 0.3980 | 0.0201 | 0 / 0 of 1,024 | 0 / 0 of 504 | 0 / 2 of 256 | 0 / 14 of 120 |
| held, burst on or off | 0.85 | 0.5735 | 0.0152 | 0 of 1,024 | 0 of 512 | 0 of 256 | 8 of 128 |
| held, burst on or off | 0.40 | 0.3980 | 0.0213 | 0 of 1,024 | 0 of 486 | 1 of 256 | 14 of 114 |
| new in every slot, sign of the burst | 0.85 | 0.5732 | 0.0149 | 0 / 0 of 512 | 0 / 0 of 256 | 0 / 0 of 128 | 0 / 0 of 64 |
| new in every slot, sign of the burst | 0.40 | 0.3975 | 0.0204 | 0 / 0 of 512 | 0 / 0 of 256 | 0 / 0 of 128 | 0 / 4 of 64 |

Four arm rows were lost at twice the noise and 0.40 ps, none at thermal noise; the reads that hold them are left out.

**Table B. Unequal arms and two bits per slot, thermal noise: wrong reads** (wrong with parity / wrong with the nearest count, of the reads; digits from zero: nearest count).

| what | friction time (ps) | 4 cells | 8 cells | 16 cells | 32 cells |
|---|---|---|---|---|---|
| arms of unequal length (1.0 %), sign input | 0.85 | 0 / 0 of 2,048 | 0 / 0 of 1,024 | 0 / 4 of 512 | 0 / 14 of 256 |
| the same | 0.40 | 0 / 0 of 2,048 | 0 / 2 of 1,024 | 0 / 15 of 512 | 0 / 27 of 256 |
| two bits, digits -3, -1, +1, +3 | 0.85 | 0 / 0 of 2,048 | 0 / 0 of 1,024 | 0 / 4 of 512 | - |
| the same | 0.40 | 0 / 0 of 2,048 | 0 / 4 of 1,024 | 0 / 26 of 512 | - |
| two bits, digits 0, 1, 2, 3 | 0.85 | 0 of 1,024 | 0 of 512 | 5 of 256 | - |
| the same | 0.40 | 0 of 1,024 | 5 of 512 | 6 of 256 | - |

## Claims, labels, sources

Folder of all sources: `model\second`. `R` stands for `result8_second.json`; `sets[X].K[16].s1` for the entry of `sets` with the name X, there the entry of `per_K` with K = 16, there
the entry of `tests` with `noise_scale` 1. Label of all of them unless said: in-model, one program (the second code).

| # | claim | source file and key |
|---|---|---|
| 1 | Step 0.5735 and 0.3980; N = -P in all stored decimals | R: `T0[].step`, `T0[].mirror` |
| 2 | Earlier bursts leave at most 1.3e-5 steps | R: `T0[].histories.*.largest_size` |
| 3 | A changed weight leaves at most 2.3e-3 steps (1.9e-3 along the read axis) | R: `T0[].weight_change.*`; `logs\text_check8.txt` |
| 4 | K = 16: 0 wrong of 5,120 (scale 1) and of 2,526 (scale 2), plain; with parity 0 of 3,072 and of 1,528 | R: `sets[R-*, S-SG-*].K[16].s1`, `.s2`: `reads`, `wrong_plain`, `wrong_parity`; sums in `logs\final_facts.txt` |
| 5 | K = 64, scale 1: parity 0 of 768; plain 0 of 640 (0.85 ps), 3 of 640 (0.40 ps) | R: `sets[R-*, S-SG-*].K[64].s1`; sums in `logs\final_facts.txt` |
| 6 | Swapped weights: step within 0.1 % of the resident sets, no wrong read of 16 cells | R: `sets[S-SG-*].step`, `.K[16]` |
| 7 | Spread of one cell 0.0147 to 0.0152 and 0.0201 to 0.0213 steps; variance of a row goes with K; no correlation of following slots (-0.001, error 0.003) | `noise_facts8.json`: `sets[].per_K[]`, `all_sets_one_cell` |
| 8 | Gaussian estimate below 1e-9 up to K = 29 and 14 (plain, the lowest of the sets), 120 and 64 (parity) (*Gaussian estimate*, not a count) | `summary8.json`: `F[].largest_K_gaussian` |
| 9 | Estimate and counts agree (plain, K = 64, scale 2: 45 found, 42 expected) | `summary8.json`: `estimates[]` |
| 10 | Unequal arms, K = 16: error without noise 0.179 and 0.204 steps; plain 4 and 15 wrong of 512, parity 0 | R: `U.counted[].per_K[K=16]`: `noise_free.rms_v_minus_c`, `tests[0]` |
| 11 | Unequal arms, K = 32: parity 0 of 256 each, lowest margin 0.089 at 0.40 ps; plain 14 and 27 of 256 | R: `U.counted[].per_K[K=32].tests[0]`: `lowest_right_parity`, `wrong_plain` |
| 12 | Unequal arms: estimated rates 0.43 and 1.6 % (nearest count, K = 16), 1.1e-8 and 1.4e-6 (parity, K = 16), 5.5e-5 and 6.9e-4 (parity, K = 32) (*arithmetic on the second code's table of cells and its noise*, not a count; the plan's lengths end at 2 %, with longer tails the parity rates would be larger) | `u_rates8.json`: `rows[].rate_plain`, `rate_parity` |
| 13 | Trim: a zero in 15 of 16 cases | R: `U.trim[].d` |
| 14 | Two bits, signed digits: K = 16 parity 0 of 512 each, plain 4 and 26 | R: `sets[B2-SG-*].K[16].s1` |
| 15 | Two bits, digits from zero: K = 16 5 and 6 wrong of 256; K = 8 0 and 5 of 512; K = 4 0 of 1,024 each | R: `sets[B2-OO-*].K[4], K[8], K[16].s1` |
| 16 | Sizes from the table: g_1 = 0.262, 0.281; g_2 = 0.562, 0.592; without the table a quarter to a half of the plain reads of 16 cells are wrong without noise | R: `sets[B2-*].g_1`, `g_2`, `K[16].without_table`; `table_sizes.json` |
| 17 | One slot per activation, K = 16: 30.4 and 27.7 dB with noise, 70.3 and 66.7 dB without | R: `sets[A8-*].per_K[K=16].ratio_dB_with_noise`, `ratio_dB_noise_free` |
| 18 | Lost arm rows: 0 of 16,384 at scale 1, 4 of 5,120 at scale 2, all at 0.40 ps | `logs\final_facts.txt`; the row files |
| 19 | The card's single-precision engine, which made 20,480 of the 24,576 stored rows of the sets, lies within 3.0e-7 steps of the double-precision rows (*test*) | R: `tests[]`; `tests_card8.json`, `scratch\f8_new_sets.json`, `scratch\cross_*.json` |
