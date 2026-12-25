# Where the rows are and how a row file is laid out (lane A, first code)

Written by `make_rows_md.py` on 23 December 2026, 20:09 JST. Everything is in this folder (`part7\model\first`).

**Which rows count.** The second version, in `rows2\`: read of the plan's added part A, rule 9 as in part B. The first version, in `rows\` and `rows_extra\`, was made before the plan's added part. It is kept and does not count. The driver's result from the rows of the second version is `result2_first.json` (`result_first.json` still holds the first version).

## 1. Which file holds what

`rows2\<kind>_<set>.json`, one file per kind of rows and set.

| kind | what | pairs | noise scale |
|---|---|---|---|
| `tune` | tuning rows, for every clock of the set | 1 pair without noise, 8 pairs with noise | 0, 1 |
| `test` | test rows at the chosen clock | 64 at scale 1, 64 at scale 2 | 1, 2 |
| `half` | step 4b at the chosen clock, only where the test rows at scale 1 show a wrong output | 64 | 0.5 |
| `more` | extra: test rows at the other admissible clocks of M50, M220, MC1 and MC2 (not part of the counts) | 64 at scale 1, 64 at scale 2 | 1, 2 |
| `step`, `same`, `own`, `fine` | checks with other cells and time steps at the chosen clock (not part of the counts): the whole procedure once more | 1 without noise, 8 "tuning", 64 "test" | 0, 1 |

- `step`: the same cells, a quarter of the time step, the same noise as in the tuning and test rows.
- `same`: twice the cells, half the time step, the same noise as in the tuning and test rows (the random numbers belong to the coarse cells, linear between them).
- `own`: twice the cells, half the time step, random numbers of their own in every fine cell.
- `fine`: as `own`, with the same noise as `own`, and an eighth of the time step.

Sets: QB0, QB150, QV150 (quarter cell), M50, M220 (mirrored arm, design M0); lane C's designs: MC1, MC2. Sets whose name ends in `p` (QB0p, QB150p, QV150p) are the quarter-cell sets with the pressure kept at the source end while fluid flows out;
they are extra and stand in `extra_sets_pressure_kept` of the result file.

## 2. Layout of a row file

One JSON object:

- `job`: `geometry`, `lengths_nm`, `cells`, `dx` (model units), `steps_per_half_period`, `dt`, `Tset` (150: the rest time before slot 0), `slots` (17), `slot` (57.99), `read_ends` [38.864, 42.864, 46.864, 50.864, 54.864], `hold_steps` (a random number
  is held for so many steps), `random_numbers_every_nth_node`, `no_random_stress_nm_from_source`, `mean_speed_steps` (steps of the 40-fs mean), `end_nodes`, and `rows`.
- `job.rows[k]`: `tag`, `set`, `kind`, `clock`, `arm` ("A" or "B"), `pair`, `noise_scale`, `W_um`, `W_um_equivalent`, `seed`, `form`, `fast` (electrode: signed amplitude of the 1-THz voltage as swing A), `lv0`, `lv1` (levels of the S gates for bit 0 and
  bit 1), `bits` (17 bits, one per slot), `R` (ohm um), `end`, `gc`, `lc` (contact of the mirrored arm: g_c, l_c in nm).
- `Zre[k][j][s]`, `Zim[k][j][s]`: **the arm's output phasor** of row k, read end j (order of `read_ends`), slot s (0 ... 16). This is the read of part A. Counted slots are 1 ... 16; slot 0 is not counted.
- `Y_re`, `Y_im`: the same with Part VI's read, y = h - h_ref at the wall node.
- Mirrored arm only: `Zright_re`, `Zright_im`, `Zleft_re`, `Zleft_im` (the two ends with the read of part A) and `Yright_*`, `Yleft_*` (with Part VI's read).
- `umax[k]`: largest |q/h| of the row at any node and step. `umean[k]`: largest speed of the flow averaged over 40 fs at any node (blocks of 40 fs, |sum of q / sum of h|). `hmin[k]`: lowest density. `dead[k]`: true if the row failed. `dead_t[k]`: when (model time from the start of the row; slot s begins at Tset + 57.99 s).
- A row that failed has `null` in its phasors from the failure on and `null` in `umax`; its `umean` and `hmin` have no meaning (numbers from the moment of the failure). The driver reads such a phasor as zero, decides the slot like any other and counts it in the 1,024. The result file also gives the counts without the pairs that hold a failed row (`more.without_the_failed_pairs`).
- `seconds`, `time`: time on the graphics processor, and when the file was written.

A phasor Z belongs to y(t) = Im(Z exp(i w0 t)) with t from the start of the row; it is taken over one carrier period that ends at the read end, with the mean of that period taken off (as `ph` in Part VI's package).

**Output of a mirrored arm:** Z = (Zright - Zleft)/2, the odd part of its two ends (plan, section 2). `Zre`, `Zim` hold this value already. For a quarter cell Z is the phasor at the drain end.

**The read of part A:** V(t) = m K (h - h_ref) - (m/h_s) P at the end node, Z = phasor of V / [m (K + nu^ s)], nu^ = nu0/(1 + s tau_ee), s = i w0; m, K, h_s are those of the rest state at that end (in M50, M220 and all quarter-cell sets h_s = 1 there; in MC1 and MC2 h_s = 1 + the level of the outer S gate, and the same divisor of the plan is used).

**From phasors to counts.** For a clock: pair 0 without noise gives the axes and the thresholds, the 8 tuning pairs the read end (rules of Part VI's Appendix C; the program calls `choose`, `ports`, `proj`, `count` of the package's `recount\recount.py`).
Arm A and arm B of a pair have the same `set`, `kind`, `clock`, `noise_scale` and `pair`. The bits of arm A and arm B are in `bits`.

## 3. Seeds

seed = 800,000,000 + 10,000,000 set + 1,000,000 kind + 10,000 clock + 1,000 scale + 500 arm + pair

- set: QB0 0, QB150 1, QV150 2, M50 3, M220 4, MC1 5, MC2 6
- kind: 0 tuning, 1 test, 2 step 4b; + 3 for the sets ending in `p`; 6 (the 8 pairs) and 7 (the 64 pairs) for the check `own`, 8 and 9 for the sets ending in `p`
- clock: place of the clock in the set's list, from 0; scale: 0 for n = 1, 1 for n = 2, 2 for n = 0.5; arm: A 0, B 1; pair 0 ... 63

The checks `step` and `same` have the seeds of the rows they repeat, and `fine` has those of `own`. All other seeds are different (`rows2.py seeds`: 7488 rows with noise).
The random numbers are Philox 4x32-10 with the seed as key and (number of the interval of 0.0404 time units, node) as counter; `cellmodel.py`, `draw`.

## 4. All files of the second version

| file | rows | cells | steps per half period | clocks | noise scales (pairs) | first and last seed | failed rows |
|---|---|---|---|---|---|---|---|
| `rows2\tune_M220.json` | 90 | 198 | 400 | 0.060, 0.100, 0.140, 0.180, 0.240 | 0 (1), 1 (8) | 840000000 ... 840040507 | 0 |
| `rows2\tune_M50.json` | 90 | 198 | 400 | 0.060, 0.100, 0.140, 0.180, 0.240 | 0 (1), 1 (8) | 830000000 ... 830040507 | 0 |
| `rows2\tune_MC1.json` | 90 | 230 | 400 | 0.100, 0.120, 0.140, 0.155, 0.175 | 0 (1), 1 (8) | 850000000 ... 850040507 | 0 |
| `rows2\tune_MC2.json` | 90 | 230 | 400 | 0.110, 0.130, 0.150, 0.165, 0.185 | 0 (1), 1 (8) | 860000000 ... 860040507 | 0 |
| `rows2\tune_QB0.json` | 18 | 99 | 400 | 0.120 | 0 (1), 1 (8) | 800000000 ... 800000507 | 0 |
| `rows2\tune_QB0p.json` | 18 | 99 | 400 | 0.120 | 0 (1), 1 (8) | 803000000 ... 803000507 | 0 |
| `rows2\tune_QB150.json` | 18 | 99 | 400 | 0.400 | 0 (1), 1 (8) | 810000000 ... 810000507 | 0 |
| `rows2\tune_QB150p.json` | 18 | 99 | 400 | 0.400 | 0 (1), 1 (8) | 813000000 ... 813000507 | 0 |
| `rows2\tune_QV150.json` | 18 | 99 | 400 | 0.400 | 0 (1), 1 (8) | 820000000 ... 820000507 | 0 |
| `rows2\tune_QV150p.json` | 18 | 99 | 400 | 0.400 | 0 (1), 1 (8) | 823000000 ... 823000507 | 0 |
| `rows2\test_M220.json` | 256 | 198 | 400 | 0.140 | 1 (64), 2 (64) | 841020000 ... 841021563 | 3 |
| `rows2\test_M50.json` | 256 | 198 | 400 | 0.100 | 1 (64), 2 (64) | 831010000 ... 831011563 | 1 |
| `rows2\test_MC1.json` | 256 | 230 | 400 | 0.155 | 1 (64), 2 (64) | 851030000 ... 851031563 | 128 |
| `rows2\test_MC2.json` | 256 | 230 | 400 | 0.150 | 1 (64), 2 (64) | 861020000 ... 861021563 | 3 |
| `rows2\test_QB0.json` | 256 | 99 | 400 | 0.120 | 1 (64), 2 (64) | 801000000 ... 801001563 | 1 |
| `rows2\test_QB0p.json` | 256 | 99 | 400 | 0.120 | 1 (64), 2 (64) | 804000000 ... 804001563 | 1 |
| `rows2\test_QB150.json` | 256 | 99 | 400 | 0.400 | 1 (64), 2 (64) | 811000000 ... 811001563 | 0 |
| `rows2\test_QB150p.json` | 256 | 99 | 400 | 0.400 | 1 (64), 2 (64) | 814000000 ... 814001563 | 0 |
| `rows2\test_QV150.json` | 256 | 99 | 400 | 0.400 | 1 (64), 2 (64) | 821000000 ... 821001563 | 0 |
| `rows2\test_QV150p.json` | 256 | 99 | 400 | 0.400 | 1 (64), 2 (64) | 824000000 ... 824001563 | 0 |
| `rows2\half_QB150.json` | 128 | 99 | 400 | 0.400 | 0.5 (64) | 812002000 ... 812002563 | 0 |
| `rows2\half_QB150p.json` | 128 | 99 | 400 | 0.400 | 0.5 (64) | 815002000 ... 815002563 | 0 |
| `rows2\half_QV150.json` | 128 | 99 | 400 | 0.400 | 0.5 (64) | 822002000 ... 822002563 | 0 |
| `rows2\half_QV150p.json` | 128 | 99 | 400 | 0.400 | 0.5 (64) | 825002000 ... 825002563 | 0 |
| `rows2\more_M220.json` | 512 | 198 | 400 | 0.060, 0.100 | 1 (64), 2 (64) | 841000000 ... 841011563 | 0 |
| `rows2\more_M50.json` | 512 | 198 | 400 | 0.060, 0.140 | 1 (64), 2 (64) | 831000000 ... 831021563 | 8 |
| `rows2\more_MC1.json` | 768 | 230 | 400 | 0.100, 0.120, 0.140 | 1 (64), 2 (64) | 851000000 ... 851021563 | 362 |
| `rows2\more_MC2.json` | 768 | 230 | 400 | 0.110, 0.130, 0.165 | 1 (64), 2 (64) | 861000000 ... 861031563 | 6 |
| `rows2\step_M220.json` | 146 | 198 | 1600 | 0.140 | 0 (1), 1 (72) | 840020000 ... 841020563 | 0 |
| `rows2\step_M50.json` | 146 | 198 | 1600 | 0.100 | 0 (1), 1 (72) | 830010000 ... 831010563 | 0 |
| `rows2\step_QB0.json` | 146 | 99 | 1600 | 0.120 | 0 (1), 1 (72) | 800000000 ... 801000563 | 0 |
| `rows2\step_QB150.json` | 146 | 99 | 1600 | 0.400 | 0 (1), 1 (72) | 810000000 ... 811000563 | 0 |
| `rows2\step_QV150.json` | 146 | 99 | 1600 | 0.400 | 0 (1), 1 (72) | 820000000 ... 821000563 | 0 |
| `rows2\same_M220.json` | 146 | 396 | 800 | 0.140 | 0 (1), 1 (72) | 840020000 ... 841020563 | 0 |
| `rows2\same_M50.json` | 146 | 396 | 800 | 0.100 | 0 (1), 1 (72) | 830010000 ... 831010563 | 0 |
| `rows2\same_MC1.json` | 146 | 460 | 800 | 0.155 | 0 (1), 1 (72) | 850030000 ... 851030563 | 0 |
| `rows2\same_MC2.json` | 146 | 460 | 800 | 0.150 | 0 (1), 1 (72) | 860020000 ... 861020563 | 0 |
| `rows2\same_QB0.json` | 146 | 198 | 800 | 0.120 | 0 (1), 1 (72) | 800000000 ... 801000563 | 0 |
| `rows2\same_QB0p.json` | 146 | 198 | 800 | 0.120 | 0 (1), 1 (72) | 803000000 ... 804000563 | 0 |
| `rows2\same_QB150.json` | 146 | 198 | 800 | 0.400 | 0 (1), 1 (72) | 810000000 ... 811000563 | 0 |
| `rows2\same_QB150p.json` | 146 | 198 | 800 | 0.400 | 0 (1), 1 (72) | 813000000 ... 814000563 | 0 |
| `rows2\same_QV150.json` | 146 | 198 | 800 | 0.400 | 0 (1), 1 (72) | 820000000 ... 821000563 | 0 |
| `rows2\same_QV150p.json` | 146 | 198 | 800 | 0.400 | 0 (1), 1 (72) | 823000000 ... 824000563 | 0 |
| `rows2\own_M220.json` | 146 | 396 | 800 | 0.140 | 0 (1), 1 (72) | 846020000 ... 847020563 | 0 |
| `rows2\own_M50.json` | 146 | 396 | 800 | 0.100 | 0 (1), 1 (72) | 836010000 ... 837010563 | 0 |
| `rows2\own_MC1.json` | 146 | 460 | 800 | 0.155 | 0 (1), 1 (72) | 856030000 ... 857030563 | 0 |
| `rows2\own_MC2.json` | 146 | 460 | 800 | 0.150 | 0 (1), 1 (72) | 866020000 ... 867020563 | 0 |
| `rows2\own_QB0.json` | 146 | 198 | 800 | 0.120 | 0 (1), 1 (72) | 806000000 ... 807000563 | 0 |
| `rows2\own_QB0p.json` | 146 | 198 | 800 | 0.120 | 0 (1), 1 (72) | 808000000 ... 809000563 | 0 |
| `rows2\own_QB150.json` | 146 | 198 | 800 | 0.400 | 0 (1), 1 (72) | 816000000 ... 817000563 | 0 |
| `rows2\own_QB150p.json` | 146 | 198 | 800 | 0.400 | 0 (1), 1 (72) | 818000000 ... 819000563 | 0 |
| `rows2\own_QV150.json` | 146 | 198 | 800 | 0.400 | 0 (1), 1 (72) | 826000000 ... 827000563 | 0 |
| `rows2\own_QV150p.json` | 146 | 198 | 800 | 0.400 | 0 (1), 1 (72) | 828000000 ... 829000563 | 0 |
| `rows2\fine_M220.json` | 146 | 396 | 3200 | 0.140 | 0 (1), 1 (72) | 846020000 ... 847020563 | 0 |
| `rows2\fine_M50.json` | 146 | 396 | 3200 | 0.100 | 0 (1), 1 (72) | 836010000 ... 837010563 | 0 |
| `rows2\fine_MC1.json` | 146 | 460 | 3200 | 0.155 | 0 (1), 1 (72) | 856030000 ... 857030563 | 10 |
| `rows2\fine_MC2.json` | 146 | 460 | 3200 | 0.150 | 0 (1), 1 (72) | 866020000 ... 867020563 | 0 |
| `rows2\fine_QB0.json` | 146 | 198 | 3200 | 0.120 | 0 (1), 1 (72) | 806000000 ... 807000563 | 0 |
| `rows2\fine_QB0p.json` | 146 | 198 | 3200 | 0.120 | 0 (1), 1 (72) | 808000000 ... 809000563 | 0 |
| `rows2\fine_QB150.json` | 146 | 198 | 3200 | 0.400 | 0 (1), 1 (72) | 816000000 ... 817000563 | 0 |
| `rows2\fine_QV150.json` | 146 | 198 | 3200 | 0.400 | 0 (1), 1 (72) | 826000000 ... 827000563 | 0 |

## 5. First version

`rows\<kind>_<set>.json` (kinds tune, test, half), laid out in the same way, without the keys of part A: `Zre`, `Zim` are Part VI's read there, with no random stress on the two end nodes. Seeds 700,000,000 + ... (see `notes.md`). `rows_extra\`: its extra sets with the pressure kept and its grid check.
