# Rows of the second code, round 2, stage A

Made by `mk_rows.py` on 24 December 2026, 06:03 from the row files themselves. All row files are in `model2\second\rows`. SHA-256 of every file: `REPORT.md`, section 7.

## How a row file is laid out

A row file is one JSON object: `code`, `module`, `finished` (time), `read_ends` (the five read ends, measured from the start of a slot), `slot` (length of a slot, 58.581193853837874 time units), `slots` (17), `runs` (what ran on the card), `sets` (all numbers of the sets in the file: lengths, contact, levels per bit, electrodes of the clock, law, friction time), and `rows`. A row is

| Key | Meaning |
|---|---|
| `set`, `what`, `clock`, `scale`, `pair`, `arm` | which row it is. `what`: `tune` (tuning rows), `test`, `less` (step 4b), `r1noise` (test with round 1's noise), `kappa1` (kappa = 1), `finetune` / `finetest` (T9, twice the cells), `bridge0` to `bridge3` (one change of the model at a time). `scale`: 0 no noise, 1 thermal noise of a cell 0.686 um wide, 2 of one 0.1715 um wide, 0.5 of one 2.744 um wide. `arm`: "A" or "B" of the half adder |
| `seed`, `W_um` | seed of the row's random numbers and width of the cell (null without noise) |
| `lost`, `lost_at` | the density of a grid cell reached zero, or a number was not finite; time of the loss from the start of slot 0 (null: not lost) |
| `umax`, `density_min` | largest fluid speed and lowest density of any grid cell at any time (up to the loss); `umax_slots`, `density_min_slots`: the same per slot |
| `Z` | **the read that decides** (PLAN2.md, 1.5): `Z[slot][read end] = [re, im]`, the phasor y of the arm's output = [y(right end) - y(left end)]/2, fitted over the carrier period that ends at the read end. Time origin of the phasor: y(t) = Im(Z exp(i w0 t)) with t from the start of slot 0 |
| `Z_plan` | the same rows with round 1's main read |
| `Z_part6` | the same rows with Part VI's y (density of the last grid cell minus h_ref) |
| `Z_ends` | the read of 1.5 at the two ends apart: `right`, `left` |
| `Z2_even` | even part of the two ends at 2 THz, read of 1.5, over the same period |
| `charge_change`, `cells`, `kappa`, `k_edge_nm`, `noise_sigma_nm`, `law`, `friction_ps`, `design` | what they say |

Slot 0 is the warm-up slot and is not counted. Inputs of the slots 0 to 16 (Part VI, Appendix C):

- arm A: 0 0 0 0 1 0 1 0 0 1 0 1 1 1 1 1 0
- arm B: 0 0 1 0 0 0 1 1 1 0 1 1 0 0 1 1 0

The bit of a slot sets the levels of the S gates (`sets[...].levels`: {gate: [level at bit 0, level at bit 1]}). Ports: difference Z_A - Z_B (SUM: size against the threshold) and sum Z_A + Z_B (CARRY and OR: projections on their axes). The clock of a set is the amplitude on TR; TL has the opposite sign.

The clock, read end, axes and thresholds of the test rows are frozen in `rows\choice_<set>.json` before any test row of the set was run (`clocks.own choice` and `clocks.nominal`; `j` = index of the read end; `th_S`, `th_C`, `th_O` in degrees; `c_...` thresholds; `m_...` margins). The axes come from the noise-free pair of the tuning rows of that clock.

A lost row counts up to its loss: a slot of a pair is read if its read end lies before the loss of both arms.

## Seeds

    seed = 5,000,000,000 + 20,000,000 x S + 1,000,000 x kind + 10,000 x (index of the clock in the set's list; 50 for a nominal clock that is not in the list) + 10 x pair + (0 for arm A, 1 for arm B)

S: M220-M-85 0, MC2-M-85 1, M220-G-85 2, MC2-G-85 3, A85-G-85 4, A40-G-40 5, MC2-G-40 6, A85-G-40 7. kind: 0 tuning, 1 test at scale 1, 2 test at scale 2, 3 step 4b, 4 test with round 1's noise, 5 kappa 1, 6 and 7 T9 (tuning, test).

## Which rows are where

| file | set | what | noise scale | clocks | pairs | rows | rows lost | seeds from ... to |
|---|---|---|---|---|---|---|---|---|
| `tune_MC2-G-85_01.json` | MC2-G-85 | tune | 0 | 0.130, 0.150, 0.170, 0.190, 0.210 | 1 | 10 | 0 | - |
| `tune_MC2-G-85_01.json` | MC2-G-85 | tune | 1 | 0.130, 0.150, 0.170, 0.190, 0.210 | 8 | 80 | 0 | 5060000000 ... 5060040071 |
| `tune_M220-M-85_01.json` | M220-M-85 | tune | 0 | 0.100, 0.140 | 1 | 4 | 0 | - |
| `tune_M220-M-85_01.json` | M220-M-85 | tune | 1 | 0.100, 0.140 | 8 | 32 | 0 | 5000000000 ... 5000010071 |
| `tune_MC2-M-85_01.json` | MC2-M-85 | tune | 0 | 0.130, 0.150 | 1 | 4 | 0 | - |
| `tune_MC2-M-85_01.json` | MC2-M-85 | tune | 1 | 0.130, 0.150 | 8 | 32 | 0 | 5020000000 ... 5020010071 |
| `tune_M220-G-85_01.json` | M220-G-85 | tune | 0 | 0.100, 0.140, 0.180, 0.220, 0.260 | 1 | 10 | 2 | - |
| `tune_M220-G-85_01.json` | M220-G-85 | tune | 1 | 0.100, 0.140, 0.180, 0.220, 0.260 | 8 | 80 | 18 | 5040000000 ... 5040040071 |
| `test_M220-M-85_01.json` | M220-M-85 | test | 1 | 0.140 | 64 | 128 | 0 | 5001010000 ... 5001010631 |
| `test_M220-M-85_01.json` | M220-M-85 | test | 2 | 0.140 | 64 | 128 | 0 | 5002010000 ... 5002010631 |
| `tune_A85-G-85_01.json` | A85-G-85 | tune | 0 | 0.125, 0.145, 0.165, 0.185, 0.200 | 1 | 10 | 0 | - |
| `tune_A85-G-85_01.json` | A85-G-85 | tune | 1 | 0.125, 0.145, 0.165, 0.185, 0.200 | 8 | 80 | 0 | 5080000000 ... 5080040071 |
| `tune_A40-G-40_01.json` | A40-G-40 | tune | 0 | 0.165, 0.195, 0.225, 0.255, 0.275 | 1 | 10 | 0 | - |
| `tune_A40-G-40_01.json` | A40-G-40 | tune | 1 | 0.165, 0.195, 0.225, 0.255, 0.275 | 8 | 80 | 0 | 5100000000 ... 5100040071 |
| `test_MC2-G-85_01.json` | MC2-G-85 | test | 1 | 0.190 | 64 | 128 | 0 | 5061030000 ... 5061030631 |
| `test_MC2-G-85_01.json` | MC2-G-85 | test | 2 | 0.190 | 64 | 128 | 0 | 5062030000 ... 5062030631 |
| `test_A85-G-85_01.json` | A85-G-85 | test | 1 | 0.185 | 64 | 128 | 0 | 5081030000 ... 5081030631 |
| `test_A85-G-85_01.json` | A85-G-85 | test | 2 | 0.185 | 64 | 128 | 0 | 5082030000 ... 5082030631 |
| `test_A40-G-40_01.json` | A40-G-40 | test | 1 | 0.255 | 64 | 128 | 0 | 5101030000 ... 5101030631 |
| `test_A40-G-40_01.json` | A40-G-40 | test | 2 | 0.255 | 64 | 128 | 0 | 5102030000 ... 5102030631 |
| `test_MC2-M-85_01.json` | MC2-M-85 | test | 1 | 0.130, 0.150 | 64 | 144 | 0 | 5021000000 ... 5021010071 |
| `test_MC2-M-85_01.json` | MC2-M-85 | test | 2 | 0.130 | 64 | 128 | 0 | 5022000000 ... 5022000631 |
| `test_MC2-M-85_02.json` | MC2-M-85 | test | 1 | 0.150 | 56 | 112 | 0 | 5021010080 ... 5021010631 |
| `test_MC2-M-85_02.json` | MC2-M-85 | test | 2 | 0.150 | 64 | 128 | 0 | 5022010000 ... 5022010631 |
| `tune_MC2-G-40_01.json` | MC2-G-40 | tune | 0 | 0.150, 0.190, 0.230, 0.270, 0.310 | 1 | 10 | 0 | - |
| `tune_MC2-G-40_01.json` | MC2-G-40 | tune | 1 | 0.150, 0.190, 0.230, 0.270, 0.310 | 8 | 80 | 0 | 5120000000 ... 5120040071 |
| `test_MC2-G-40_01.json` | MC2-G-40 | test | 1 | 0.270 | 64 | 128 | 0 | 5121030000 ... 5121030631 |
| `test_MC2-G-40_01.json` | MC2-G-40 | test | 2 | 0.270 | 64 | 128 | 0 | 5122030000 ... 5122030631 |
| `test_M220-G-85_01.json` | M220-G-85 | test | 1 | 0.140 | 64 | 128 | 0 | 5041010000 ... 5041010631 |
| `test_M220-G-85_01.json` | M220-G-85 | test | 2 | 0.140 | 64 | 128 | 0 | 5042010000 ... 5042010631 |
| `kappa1_A85-G-85_01.json` | A85-G-85 | kappa1 | 1 | 0.185 | 64 | 128 | 0 | 5085030000 ... 5085030631 |
| `kappa1_A85-G-85_01.json` | A85-G-85 | kappa1 | 0 | 0.185 | 1 | 2 | 0 | - |
| `fine_A85-G-85_01.json` | A85-G-85 | finetune | 0 | 0.185 | 1 | 2 | 0 | - |
| `fine_A85-G-85_01.json` | A85-G-85 | finetune | 1 | 0.185 | 8 | 16 | 0 | 5086030000 ... 5086030071 |
| `fine_A85-G-85_01.json` | A85-G-85 | finetest | 1 | 0.185 | 64 | 128 | 0 | 5087030000 ... 5087030631 |
| `bridge_M220-M-85_01.json` | M220-M-85 | bridge0 | 0 | 0.140 | 1 | 2 | 0 | - |
| `bridge_M220-M-85_01.json` | M220-M-85 | bridge1 | 0 | 0.140 | 1 | 2 | 0 | - |
| `bridge_M220-M-85_01.json` | M220-M-85 | bridge2 | 0 | 0.140 | 1 | 2 | 0 | - |
| `bridge_M220-M-85_01.json` | M220-M-85 | bridge3 | 0 | 0.140 | 1 | 2 | 0 | - |
| `bridge_MC2-M-85_01.json` | MC2-M-85 | bridge0 | 0 | 0.130 | 1 | 2 | 0 | - |
| `bridge_MC2-M-85_01.json` | MC2-M-85 | bridge1 | 0 | 0.130 | 1 | 2 | 0 | - |
| `bridge_MC2-M-85_01.json` | MC2-M-85 | bridge2 | 0 | 0.130 | 1 | 2 | 0 | - |
| `bridge_MC2-M-85_01.json` | MC2-M-85 | bridge3 | 0 | 0.130 | 1 | 2 | 0 | - |
| `r1noise_M220-M-85_01.json` | M220-M-85 | r1noise | 1 | 0.140 | 64 | 128 | 0 | 5004010000 ... 5004010631 |
| `r1noise_M220-M-85_01.json` | M220-M-85 | r1noise | 0 | 0.140 | 1 | 2 | 0 | - |
| `r1noise_MC2-M-85_01.json` | MC2-M-85 | r1noise | 1 | 0.130 | 64 | 128 | 0 | 5024000000 ... 5024000631 |
| `r1noise_MC2-M-85_01.json` | MC2-M-85 | r1noise | 0 | 0.130 | 1 | 2 | 0 | - |

3122 rows in all; 3040 seeds, all different: yes.

Rows of the tests (no half adder; T1 to T5, T7, side runs) are in `raw\*.npz` as time series, one file per batch: `t` time, `ar`, `br`, `al`, `bl` (means of h - h_ref and of P on the right and on the left wall face), `yr`, `yl` (Part VI's y), `umax`, `low`, `charge`, one column per row. `tests3.py` (functions `held`, `t5a`, `t5b`, `charge`) says which row is which.
