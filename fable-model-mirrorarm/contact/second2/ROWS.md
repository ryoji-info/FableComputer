# The row files of the second code (folder second2)

Written by `make_rows_md.py` from the files themselves. All rows with noise, and the noise-free pairs that belong to them, are in the folder `rows`.

## Files

- `rows/tune_NN.json`: step 3, tuning rows (all sets, all clocks): for each set and clock one noise-free pair and 8 pairs with the noise size of the set.
- `rows/test_NN.json`: step 4, test rows at the chosen clock.
- `rows/less_NN.json`: step 4b, rows with half and with a quarter of the noise size (only for the sets that needed it).
- `rows/<name>.job.json`: the list of rows that the batch was asked for. `rows/<name>.log`: what the batch printed.
- `rows/choice.json`: per set the clock, read end, axes, thresholds and margins as frozen from the tuning rows, before any test row was run.
- A set can be spread over two files. The file name says nothing about the set: every row carries its own names.

## Layout of a row file

JSON, one object. The keys at the top: `job`, `device`, `engine`, `cells` (240 grid cells), `m` (1751 time steps per half carrier period), `dt`, `nsteps`, `seconds_run`, `finished`, `read_ends`, `slot` (length of a slot in model time units), and `rows`, a list. Every entry of `rows` is one arm of one pair:

| key | what it is |
|---|---|
| `set` | name of the set, e.g. `N_57.2`, `N_65_law0.5`, `N_57.2_ruleA`; see the table below |
| `design`, `R`, `law`, `rule` | N or D; contact in ohm um at the rest density 1; exponent of the contact law (0: one R for both bits); noise rule B or A |
| `J` | drift in model units (0 or 0.059611) |
| `clock` | size of the clock |
| `what` | `tune`, `test` or `less` |
| `scale` | the noise in units of the set's noise size: 0 (noise-free), 1, 2, 3, 4, 0.5, 0.25 |
| `noise` | the noise size of this row, `scale` times the set's `A_n` |
| `pair` | number of the pair, from 1; 0 for the noise-free pair |
| `arm` | A or B. The two rows with the same set, clock, what, scale and pair are the two arms of one half adder |
| `seed` | seed of the noise; arm B has the seed of arm A plus 1; null without noise |
| `Z` | `Z[k][j]` = [real part, imaginary part] of the drain wave of the density (in units of the rest density) in slot k = 0 ... 16 at read end j = 0 ... 4. It is the phasor of the fit over the carrier period that ends at the read end (function `slot_phasors` of the package's `phase/code/r3core.py`, as Part VI reads it) |
| `umax` | largest fluid speed in the grid cells over the 17 slots, in units of 2.3312e6 m/s; `umax_slot`: the same slot by slot; `umax_run`: with the last bit of the run after slot 16; `umax_x0`: at x = 0 itself |
| `density_min` | smallest density in the grid cells after any time step, in units of the rest density without a gate level |
| `failed` | true if a density was ever 1e-6 or less, or a number is not finite |

Read ends j = 0 ... 4, in model time units after the start of the slot: 38.864, 42.864, 46.864, 50.864, 54.864. Slot 0 is not counted; slots 1 to 16 are.

Bits, slot 0 to 16. Arm A: 0 0 0 0 1 0 1 0 0 1 0 1 1 1 1 1 0. Arm B: 0 0 1 0 0 0 1 1 1 0 1 1 0 0 1 1 0. Level of the source-side S gate: bit 0 is -0.20, bit 1 is +0.40. In arm A the bit is a, in arm B it is b.
The ports of a pair are Z_A - Z_B (SUM) and Z_A + Z_B (CARRY and OR), slot by slot.

## Sets

| set | design, contact, law, noise rule | noise size `A_n` | clocks of the tuning rows | chosen clock, read end | rows: tuning; test; step 4b | files |
|---|---|---|---|---|---|---|
| `N_0` | N, 0 ohm um, exponent 0, rule B | 0.003840 | 0.120, 0.140 | 0.120, 38.864 | 4 at 0 x, 32 at 1 x; 128 at 1 x, 128 at 2 x, 64 at 3 x, 64 at 4 x; none | `test_01.json`, `tune_01.json` |
| `D_0` | D, 0 ohm um, exponent 0, rule B | 0.003840 | 0.060 | 0.060, 42.864 | 2 at 0 x, 16 at 1 x; 128 at 1 x, 128 at 2 x, 64 at 3 x, 64 at 4 x; none | `test_01.json`, `test_02.json`, `tune_01.json` |
| `N_20` | N, 20 ohm um, exponent 0, rule B | 0.005929 | 0.140, 0.200, 0.260, 0.320, 0.400 | 0.200, 42.864 | 10 at 0 x, 80 at 1 x; 128 at 1 x, 128 at 2 x; none | `test_02.json`, `tune_01.json` |
| `N_57.2` | N, 57.2 ohm um, exponent 0, rule B | 0.009403 | 0.140, 0.200, 0.260, 0.320, 0.400 | 0.320, 42.864 | 10 at 0 x, 80 at 1 x; 128 at 1 x, 128 at 2 x; none | `test_02.json`, `test_03.json`, `tune_01.json` |
| `N_100` | N, 100 ohm um, exponent 0, rule B | 0.013009 | 0.140, 0.200, 0.260, 0.320, 0.400 | 0.400, 38.864 | 10 at 0 x, 80 at 1 x; 128 at 1 x, 128 at 2 x; 128 at 0.5 x, 128 at 0.25 x | `less_01.json`, `test_03.json`, `tune_01.json` |
| `N_150` | N, 150 ohm um, exponent 0, rule B | 0.016865 | 0.140, 0.200, 0.260, 0.320, 0.400 | 0.400, 42.864 | 10 at 0 x, 80 at 1 x; 128 at 1 x, 128 at 2 x; 128 at 0.5 x, 128 at 0.25 x | `less_01.json`, `less_02.json`, `test_03.json`, `test_04.json`, `tune_01.json` |
| `N_200` | N, 200 ohm um, exponent 0, rule B | 0.020468 | 0.140, 0.200, 0.260, 0.320, 0.400 | 0.400, 42.864 | 10 at 0 x, 80 at 1 x; 128 at 1 x, 128 at 2 x; 128 at 0.5 x, 128 at 0.25 x | `less_02.json`, `test_04.json`, `tune_01.json` |
| `N_65_law0.5` | N, 65 ohm um, exponent 0.5, rule B | 0.009966 | 0.140, 0.200, 0.260, 0.320, 0.400 | 0.400, 38.864 | 10 at 0 x, 80 at 1 x; 128 at 1 x, 128 at 2 x; none | `test_04.json`, `test_05.json`, `tune_01.json`, `tune_02.json` |
| `N_150_law0.26` | N, 150 ohm um, exponent 0.26, rule B | 0.016795 | 0.140, 0.200, 0.260, 0.320, 0.400 | 0.400, 42.864 | 10 at 0 x, 80 at 1 x; 128 at 1 x, 128 at 2 x; 128 at 0.5 x, 128 at 0.25 x | `less_02.json`, `less_03.json`, `test_05.json`, `tune_02.json` |
| `D_57.2` | D, 57.2 ohm um, exponent 0, rule B | 0.009403 | 0.060, 0.100, 0.140, 0.200, 0.260 | 0.260, 42.864 | 10 at 0 x, 80 at 1 x; 128 at 1 x, 128 at 2 x; none | `test_05.json`, `test_06.json`, `tune_02.json` |
| `D_150` | D, 150 ohm um, exponent 0, rule B | 0.016865 | 0.100, 0.140, 0.200, 0.260, 0.320 | 0.320, 42.864 | 10 at 0 x, 80 at 1 x; 128 at 1 x, 128 at 2 x; 128 at 0.5 x, 128 at 0.25 x | `less_03.json`, `test_06.json`, `tune_02.json` |
| `D_65_law0.5` | D, 65 ohm um, exponent 0.5, rule B | 0.009966 | 0.060, 0.100, 0.140, 0.200, 0.260 | 0.260, 38.864 | 10 at 0 x, 80 at 1 x; 128 at 1 x, 128 at 2 x; none | `test_06.json`, `tune_02.json` |
| `N_57.2_ruleA` | N, 57.2 ohm um, exponent 0, rule A | 0.003840 | 0.140, 0.200, 0.260, 0.320, 0.400 | 0.320, 42.864 | 10 at 0 x, 80 at 1 x; none; none | `tune_02.json` |
| `N_100_ruleA` | N, 100 ohm um, exponent 0, rule A | 0.003840 | 0.140, 0.200, 0.260, 0.320, 0.400 | 0.400, 42.864 | 10 at 0 x, 80 at 1 x; none; none | `tune_02.json` |

Seeds (arm A): the formulas of `common/plan_values.json`, keys `seeds` and `seeds_added`; written out in `drive2.py`, function `seeds`. The sets without a contact repeat Part VI's own seeds.

## Files with their size, number of rows and SHA-256

| file | finished | rows | bytes | SHA-256 |
|---|---|---|---|---|
| `rows/less_01.json` | 2026-12-23 15:13:55 | 426 | 1982246 | c7a639d26ada0dc94faf01ce92acef3cb7909f22f8b893104e7ee5e46b3061e2 |
| `rows/less_02.json` | 2026-12-23 15:29:55 | 427 | 1987827 | 8d0ffce69e029be795f4e1083892965cfd436136d7f595d20fff83904cca771e |
| `rows/less_03.json` | 2026-12-23 15:41:38 | 427 | 1994552 | 5bc17ae6385a8176c6753f4e300662c103775bc8d258d4ddc4fb60e6bbf6e44b |
| `rows/test_01.json` | 2026-12-23 13:24:40 | 554 | 2522383 | 71e4ac3e259fb5fee758438a64f25490186e892719cfefeae70e7c1ef7f4125a |
| `rows/test_02.json` | 2026-12-23 13:43:25 | 555 | 2541361 | 94cb864d779469fd8e5d2c7d2174016e21a4f40d09bab689ad150c55a2f90e60 |
| `rows/test_03.json` | 2026-12-23 14:02:13 | 555 | 2565460 | c184a26ef882238e6b6515422a2f2cb9ec5715784fa7bcf3cd8fb790f94cec94 |
| `rows/test_04.json` | 2026-12-23 14:21:01 | 554 | 2561133 | 15558bb4d5a15677f16a98d44f789165ca55fe9fd374d177d6ee93aca99f41be |
| `rows/test_05.json` | 2026-12-23 14:39:42 | 555 | 2568529 | ddf3cf0d37066ff40549b4a848b116a2f9cea29f2a3cd307860b8b2ca833c92f |
| `rows/test_06.json` | 2026-12-23 14:57:46 | 555 | 2571348 | 7c5d39f37207e9d7a73606f7029484866bd08c07109272912a0f2aa429b7cc5f |
| `rows/tune_01.json` | 2026-12-23 12:38:17 | 567 | 2624792 | f0c402e22ddfc6a9b3e25b0fb019226b5c478187337a65f753c73b323b59ba35 |
| `rows/tune_02.json` | 2026-12-23 12:52:15 | 567 | 2644152 | 7a79eebb6140900e9257ce2682b2e5a3678a1387f3a5c0997edf232c362878f0 |
| `rows/choice.json` | 2026-12-23 12:52:35 | - | 5773 | 44fe7a99248158af35e966e3a5e77e08f0b91cc2f4a1599ef3e0464d1add5729 |

## Read them in five lines

    import json, numpy as np
    rows = json.load(open("rows/tune_01.json", encoding="utf-8"))["rows"]
    z = {(r["set"], r["clock"], r["what"], r["scale"], r["pair"], r["arm"]): np.array(r["Z"])[..., 0] + 1j * np.array(r["Z"])[..., 1] for r in rows}
    ZA, ZB = z["N_0", 0.12, "tune", 0, 0, "A"], z["N_0", 0.12, "tune", 0, 0, "B"]        # [slot 0 ... 16][read end 0 ... 4]
    ZD, ZP = (ZA - ZB)[1:, 1], (ZA + ZB)[1:, 1]                                             # counted slots, read end 42.864

`drive2.py read` reads all of them with the functions of the package's `recount/recount.py`; `read_again.py` is a second read, written from the text of Part VI's Appendix C.
Held states without noise are in `held2_second.json` (raw: `raw/held2.json`), the small clock in `small2_second.json` (raw: `raw/small2.json`).
