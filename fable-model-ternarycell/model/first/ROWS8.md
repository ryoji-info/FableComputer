# Where the arm rows of the first code are, and how a file is laid out

Written on 27 December 2026 by the first sitting, brought up to date by the second. Everything a recount needs is in the files; no program of the driver is needed.

## 1. Files

`rows\<set>\<kind of row>_<batch>.json`, one JSON file per batch of at most 32 arm rows.

| folder | kinds of row (`what`) | batch |
|---|---|---|
| `T0-85`, `T0-40` | `a` held arms; `b` histories of three slots; `c` a weight that changes; `d` clock sizes; `e` weight on the inner S gate alone | number |
| `R-SG-85`, `R-SG-40`, `R-OO-85`, `R-OO-40`, `S-SG-..`, `B2-SG-..`, `B2-OO-..`, `A8-..` | `tune_nf` tuning groups without noise; `tune_n1` the same groups (same trits and inputs) at noise scale 1; `test_n1`, `test_n2` test groups at noise scale 1 and 2; `twin_nf` (A8 only) the groups of `test_n1` without noise | `g01`, `g02` ...: one group = 32 arm rows |
| `U-85`, `U-40` | `test_n1`: counted rows; `table`: held arms (2.3 a); `trim`: held arms P with a shifted inner S gate (2.3 b) | `e<length error>_g<first>-<last group>_<number>`: rows of one length error from all these groups; `e<length error>`; number |
| `tests` | rows of the tests of 2.7 | - |
| `fine` | an addition, no set of the plan: rows as those of R-SG on 428 cells with half the time step (`fine8.py`) | `<friction>_g<group>` |

Groups are numbered from 1 in every kind of row. The base size is the first groups, the full size goes on with the next numbers:

| set | `tune_nf`, `tune_n1` | `test_n1`: base; full | `test_n2`: base; full | `twin_nf`: base; full |
|---|---|---|---|---|
| R-SG, R-OO | 4 each | 16; 64 | 8; 32 | - |
| U | - | 8; 32 | - | - |
| S-SG | 2 each | 8; 32 | 4; 16 | - |
| B2-SG | 2 each | 8; 32 | - | - |
| B2-OO | 2 each | 4; 16 | - | - |
| A8 | - | 4; 16 | - | 4; 16 |

<!-- state -->
State on 2026-12-27 10:57:

| set | size | groups that are there | arm rows | lost |
|---|---|---|---|---|
| R-SG-85 | full | tune_nf 4, tune_n1 4, test_n1 64, test_n2 32 | 3328 | 0 |
| R-SG-40 | full | tune_nf 4, tune_n1 4, test_n1 64, test_n2 32 | 3328 | 0 |
| R-OO-85 | full | tune_nf 4, tune_n1 4, test_n1 64, test_n2 32 | 3328 | 0 |
| R-OO-40 | full | tune_nf 4, tune_n1 4, test_n1 64, test_n2 32 | 3328 | 0 |
| S-SG-85 | full | tune_nf 2, tune_n1 2, test_n1 32, test_n2 16 | 1664 | 0 |
| S-SG-40 | full | tune_nf 2, tune_n1 2, test_n1 32, test_n2 16 | 1664 | 0 |
| B2-SG-85 | full | tune_nf 2, tune_n1 2, test_n1 32 | 1152 | 0 |
| B2-SG-40 | full | tune_nf 2, tune_n1 2, test_n1 32 | 1152 | 0 |
| B2-OO-85 | full | tune_nf 2, tune_n1 2, test_n1 16 | 640 | 0 |
| B2-OO-40 | full | tune_nf 2, tune_n1 2, test_n1 16 | 640 | 0 |
| A8-85 | full | test_n1 16, twin_nf 16 | 1024 | 0 |
| A8-40 | full | test_n1 16, twin_nf 16 | 1024 | 0 |
| U-85 | full | test_n1 32 (and the held rows of table and trim) | 1024 | 0 |
| U-40 | full | test_n1 32 (and the held rows of table and trim) | 1024 | 0 |
<!-- end of state -->

No arm row belongs to two groups or to two kinds of row. `tune_nf` and `tune_n1` of a set, and `twin_nf` and `test_n1` of A8, share their trits and inputs on purpose.

## 2. A file

    {"what": "arm rows, ...", "engine": {program, device, Python, numpy, scipy, sha256 (first 16 digits) of the three program files, seconds_of_one_thread},
     "job": {arm, law, kappa, noise_sigma_nm, read, read_ends [38.864, 42.864, 46.864], slot, Tset, cells, dt, hold_steps, noise_numbers, layout}, "time": "...",
     "rows": [ROW, ...]}

ROW:

| key | meaning |
|---|---|
| `set`, `what`, `group`, `cell` (1 to 16), `kind` ("P" or "N") | which arm row; the rows of T0, of the tests and of U's table and trim have `tag` instead of group and cell |
| `eps` | length error (0.01 = every length along the arm 1 % longer) |
| `friction_ps`, `clock` | friction time in ps, nominal clock (0.260 or 0.375) |
| `trit` | the cell's weight in every slot (17 numbers; slot 0 has that of slot 1) |
| `zero` | "high" or "low" for a zero cell with a held weight, else null (for S-SG the kind of a zero cell changes from slot to slot: see `levels`) |
| `levels` | "H" or "L" for every slot: Part VII's bit 1 or bit 0 on the S gates (`gate_levels` gives other values where T0 (e) and the trim use them; the trim shifts the inner gate `Si` by the same d in both level sets) |
| `g` | clock factor of every slot; slot 0 has +1 (the held rows of T0 and of U's table have their factor in slot 0 too) |
| `input` | what the factor stands for: bit 0 or 1 (R-SG, S-SG, U: g = 2b - 1; R-OO: g = b), digit (B2-SG: -3, -1, 1, 3; B2-OO: 0, 1, 2, 3; factors g_1, g_2 of `table8.json`), number 0 to 255 (A8: x = (2a - 255)/255, factor sign(x) G(abs x)); null in slot 0 |
| `noise_scale`, `seed` | 0, 1 or 2; seed of the row's generator (null without noise). Seed formula and generator: `notes.md` |
| `y_re`, `y_im` | output y of the arm, [read end][slot], 12 digits: the odd part of the two strip reads, as a phasor over the carrier period that ends at the read end; the wave is Im((y_re + i y_im) exp(i w0 t)). null if the row was lost before that read ended |
| `umax`, `hmin` | largest fluid speed and lowest density of the row over all steps and nodes, warm-up and slot 0 included |
| `lost`, `lost_at` | was the row lost, and the time at the end of the chunk of 800 steps in which that happened (slot 0 begins at 150) |

## 3. What the counts take from them

Read end 42.864 (index 1), slots 1 to 16. A cell is the sum of its rows P and N. The cells of all groups stand one after the other (group 1, cells 1 to 16, group 2, ...);
a read of K cells is a run of K of them, beginning at a multiple of K. So K = 32 joins groups 1 and 2, 3 and 4, ...; K = 64 joins groups 1 to 4, ...
Axis and step: `cut8_<set>.json`, made from `tune_nf` alone, with the time and the hashes of the files. The sets U, B2-SG and A8 use those of R-SG, B2-OO those of R-OO, S-SG its own.
`table8.json` holds the 21 clock sizes with u and w, g_1 and g_2; the inverse G is the monotone cubic curve through the points (u, g) (scipy's `PchipInterpolator`).

## 4. How to run a stored row again

`rows_again.py` shows it: `fast8.run(arms8.job([arms8.row(kind, levels, g, "0.85" or "0.40", eps=, noise=noise_scale, seed=, clock=)], eps=eps), start="zero", every=True)`, with PY_VENV. The rows of one call share the length error. A row does not hang on the others in its batch.

`superseded\T0-85_run1`, `superseded\T0-40_run1`: a first run of T0 with the same outputs (to the last digit) but with largest speed and lowest density taken from every second step only. Not used.
