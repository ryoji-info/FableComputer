# Where the arm rows of Part VIII are, second code, and how a row file is laid out

Written so that every count can be made again from these files alone, without any program of this folder. What a set is
and how it is read: `..\PLAN8.md`, Sections 1 and 2. Put together by `make_report8.py` from `rows_text8.md` and `logs\files8.md`.

## 1. The files

All counted rows are in `rows\`, one file per group (32 arm rows = 16 cells, each with one arm P and one arm N):

    rows\<set>_<part>_g<group, two digits>.json

| part | what |
|---|---|
| `tune0` | tuning groups without noise |
| `tune1` | the same groups (same trits, same inputs) with thermal noise at scale 1 |
| `test1` | test groups at noise scale 1 |
| `test2` | test groups at noise scale 2 |
| `twin1` | test groups without noise, with the trits and inputs of the `test1` group of the same number: for A8 (the plan's twins, all groups), and for S-SG groups 1 to 4 (an addition: the noise-free read of 64 cells; the plan has two tuning groups there) |

Groups are numbered from 1. Tuning group m and test group m are different draws. `K = 32` joins the groups 2m-1 and
2m of one part, `K = 64` the groups 4m-3 to 4m.

| set | part | groups made on the processor (precision) | groups made on the card in double precision | in single precision |
|---|---|---|---|---|
| R-SG-85 | `tune0` | 1 to 4 (double) | - | - |
| R-SG-85 | `tune1` | 1 to 4 (single) | - | - |
| R-SG-85 | `test1` | 1 to 16 (single) | - | 17 to 64 |
| R-SG-85 | `test2` | 1 to 8 (single) | - | 9 to 32 |
| R-SG-40 | `tune0` | 1 to 4 (single) | - | - |
| R-SG-40 | `tune1` | 1 to 4 (single) | - | - |
| R-SG-40 | `test1` | 1 to 16 (single) | - | 17 to 64 |
| R-SG-40 | `test2` | 1 to 8 (single) | - | 9 to 32 |
| R-OO-85 | `tune0` | 1 to 4 (single) | - | - |
| R-OO-85 | `tune1` | 1 to 4 (single) | - | - |
| R-OO-85 | `test1` | 1 to 3 (single) | 4 to 16 | 17 to 64 |
| R-OO-85 | `test2` | - | 1 to 8 | 9 to 32 |
| R-OO-40 | `tune0` | 1 to 4 (single) | - | - |
| R-OO-40 | `tune1` | 1 to 4 (single) | - | - |
| R-OO-40 | `test1` | - | 1 to 16 | 17 to 64 |
| R-OO-40 | `test2` | - | 1 to 8 | 9 to 32 |
| U-85 | `test1` | - | - | 1 to 32 |
| U-40 | `test1` | - | - | 1 to 32 |
| S-SG-85 | `tune0` | - | - | 1 to 2 |
| S-SG-85 | `tune1` | - | - | 1 to 2 |
| S-SG-85 | `test1` | - | - | 1 to 32 |
| S-SG-85 | `test2` | - | - | 1 to 16 |
| S-SG-85 | `twin1` | - | - | 1 to 4 |
| S-SG-40 | `tune0` | - | - | 1 to 2 |
| S-SG-40 | `tune1` | - | - | 1 to 2 |
| S-SG-40 | `test1` | - | - | 1 to 32 |
| S-SG-40 | `test2` | - | - | 1 to 16 |
| S-SG-40 | `twin1` | - | - | 1 to 4 |
| B2-SG-85 | `tune0` | - | - | 1 to 2 |
| B2-SG-85 | `tune1` | - | - | 1 to 2 |
| B2-SG-85 | `test1` | - | - | 1 to 32 |
| B2-SG-40 | `tune0` | - | - | 1 to 2 |
| B2-SG-40 | `tune1` | - | - | 1 to 2 |
| B2-SG-40 | `test1` | - | - | 1 to 32 |
| B2-OO-85 | `tune0` | - | - | 1 to 2 |
| B2-OO-85 | `tune1` | - | - | 1 to 2 |
| B2-OO-85 | `test1` | - | - | 1 to 16 |
| B2-OO-40 | `tune0` | - | - | 1 to 2 |
| B2-OO-40 | `tune1` | - | - | 1 to 2 |
| B2-OO-40 | `test1` | - | - | 1 to 16 |
| A8-85 | `test1` | - | - | 1 to 16 |
| A8-85 | `twin1` | - | - | 1 to 16 |
| A8-40 | `test1` | - | - | 1 to 16 |
| A8-40 | `twin1` | - | - | 1 to 16 |

768 files, 24576 arm rows.

- `rows\choice8_<set>.json` holds no rows but results (step, axis, zeros, spread, F), written before the first test row
  of the set was run. The sets U, B2-SG and A8 use step and axis of the R-SG set of the same friction time, B2-OO those of the
  R-OO set; the files `choice8_B2-*.json` give a third of that step, because B2 is read in thirds.
- **A blind recount** opens `choice8_*.json`, `reader8.py`, `drive8.py`, `sets8b.py`, `u8.py`, `summary8.py`, `noise_facts8.py`, `REPORT.md`,
  `FOR_THE_PAPER.md`, every `*.json` in this folder except `table_sizes.json`, `scratch\` and `logs\` only after its own count.
- `table_sizes.json` is the frozen table of clock sizes of PLAN8.md, 2.1 (d): u and w at 21 sizes, g_1 and g_2. B2 and A8 need it.
- `raw\` holds the rows of the tests of 2.7 (`hs_*`, `grid_*`, `ref.json`), of T0 (`t0_*`), of set U's table and
  trims (`u_table_*`: the noise-free table that the noise-free reads of set U are built from; `u_trim*`) and the rows that were run again to test the
  card (`card_*`), in the same layout. None of them belongs to a counted set.
- `scratch\dry\` holds rows of a dry run with other seeds. They are not counted anywhere.

## 2. Three engines

The rows were made by three engines of the same code. The head of every file names the engine (`engine`: Python, libraries,
`device`, `engine`, SHA-256 of the program files) and the generator of the noise (`runs[i].noise`). In the files that the
card made after 08:30 on 27 December 2026 every row names them too (`device`, `engine`, `generator`).

| `engine.device`, `runs[i].precision` | program | noise of an arm row | `umax`, `density_min` looked at |
|---|---|---|---|
| `processor`; rows with noise "f4" (single), rows without noise "f8" (double) in R-SG-85, T0 and set U's table, "f4" in R-SG-40, R-OO-85, R-OO-40 | `cell8.Tile`, `noise8.Tile` (numpy, PY_SYS) | 72 + 32 independent numbers per draw; R-SG-85 `tune1` groups 1 and 2: 601 lanes | at every 8th time step (every step where a cell of the tile is below 0.1) |
| `card`, "f8" (double) | `cell8_gpu.Kernel8` (PyTorch, CUDA, PY_VENV) | 601 lanes, as in Part VII | at every step |
| `card`, "f4" (single) | `cell8_f4.KernelF` (PyTorch, CUDA, PY_VENV) | 601 lanes, as in Part VII: with the same seed the same random numbers as the engine in double precision | at every step |

The two ways to draw the noise are draws of the same law (`noise8.py`, `scratch\noise_law.json`). The first states of the
generator (xorshift64*, one state per lane) come from the seed of the arm row in both:
`numpy.random.default_rng(seed).integers(1, 2^63 - 1, lanes)`. So a row can be made again to the last digit only with its own engine; the two
engines of the card give the same row to about 3e-7 steps.
A seed occurs once in all sets together. A file of the card is a part of a larger batch: `runs[i].rows` and
`runs[i].seconds` are those of the batch, `runs[i].rows_of_this_file` is the part in this file.

**To run rows again:** `again8.py <row file> ... [cells=1-16]` (its head says which Python; the card only through `common\with_gpu.py`).

## 3. Layout of a row file

A JSON object. Head: `code`, `made_by`, `finished` (time), `engine` (see above), `read_ends` = [38.864, 42.864, 46.864],
`runs` (facts of each tile or batch: number of rows, cells, time steps per half carrier period `m`, `precision` = "f8"
double or "f4" single, seconds, noise), `set`, `part`, `group`, and

    rows = [ {row}, {row}, ... ]        in the order cell 1 P, cell 1 N, cell 2 P, ...

One row = one ARM over 17 slots (0 ... 16; slot 0 is not counted, 16 are). Keys of a row:

| key | what |
|---|---|
| `set`, `part`, `group`, `cell`, `kind` | the name of the row; `kind` is "P" (clock electrodes TL = -1, TR = +1) or "N" (exchanged). Every name occurs once |
| `eps` | error of the arm's length (not zero only in the U sets) |
| `states` | level set of every slot, one letter per slot: H = Part VII's bit 1 (inner S gate +1.00, outer +0.20), L = bit 0 (inner -0.20, outer +1.00) |
| `inner`, `outer` | only where a row has other levels (T0 (e), set U's trims; never in `rows\`): level of the inner S gate and of both outer S gates in every slot |
| `trit` | trit of the cell in every slot (-1, 0, +1); it changes from slot to slot only in S-SG |
| `zero` | "zero-high", "zero-low" or "" (trit not zero). R and U sets: one word for the whole row. S-SG, B2, A8: a list, one word per slot |
| `input_bit` | R and U sets: the drawn bit of every slot (slot 0 set to 1) |
| `drawn` | S-SG, B2, A8 in place of `input_bit`: what was drawn. S-SG: the bit; B2: the digit d; A8: a (0 to 255) |
| `g` | clock factor of the slot; g[0] = +1. R-SG, U, S-SG: 2b - 1. R-OO: b. B2-SG: sign(d) g_1 for abs(d) = 1, sign(d) for abs(d) = 3. B2-OO: 0, g_1, g_2, 1 for d = 0, 1, 2, 3. A8: sign(x) G(abs(x)) |
| `q` | what the input stands for in the count: 2b - 1; b; d (count in thirds of a step); x = (2a - 255)/255 |
| `friction_ps`, `clock` | friction time; clock amplitude at g = 1 (0.260 at 0.85 ps, 0.375 at 0.40 ps) |
| `noise_scale`, `seed` | 0, 1 or 2; seed of the noise of this arm row (null without noise) |
| `draw_seed` | [s, 8]: the generator numpy.random.default_rng([s, 8]) that gave the trits and inputs of the group |
| `y` | **the output**: `y[slot][read end]` = [real part, imaginary part], read ends in the order of `read_ends`; index 1 is 42.864, the read end of every set. [null, null] where the row was lost before the read end |
| `umax`, `density_min` | largest fluid speed and lowest density of the row over all cells and slots (how often: Section 2) |
| `lost`, `lost_at` | whether the row was lost (a density reached zero or a number was not finite), and when (program units from the start of slot 0); null if not lost |

A program unit of time is 0.24735 ps; a slot is 58.581193853837874 units; slot k is read at k x 58.581193853837874 + read end.

## 4. How a set is read (short; the plan decides)

    z[cell][k] = y(P arm)[k][1] + y(N arm)[k][1]
    Z[k] = sum of z over the K cells of the read;   c[k] = sum of trit x q
    a_X = mean of y[k][1] / g[k] over the slots 1 to 16 with |g[k]| = 1 of all rows of part tune0 in state X (PH, PL, NH, NL)
    S = ((a_PH + a_NL) - (a_PL + a_NH)) / 2;  theta = arg S;  s = |S|;  v = Re(Z exp(-i theta)) / s

- R and S-SG sets: step and axis from the set's own `tune0` rows. U, B2-SG, A8: from those of R-SG at the same friction time. B2-OO: from those of R-OO.
- B2: the read is 3v and the count is in thirds of a step.
- A8: nothing is rounded; e = v - c.
- The noise-free read of a U group: y of slot 3 of the row of `raw\u_table_*.json` with the same friction time, kind, `eps`, level set and g.

## 5. Seeds and draws

One seed per arm row with noise (written in `notes.md` before the first row was run):

    seed = 8,000,000,000 + 100,000,000 x S + 10,000,000 x P + 1,000 x group + arm
    S: R-SG-85 0, R-SG-40 1, R-OO-85 2, R-OO-40 3, U-85 4, U-40 5, S-SG-85 6, S-SG-40 7, B2-SG-85 8, B2-SG-40 9, B2-OO-85 10, B2-OO-40 11, A8-85 12, A8-40 13
    P: tuning 0, test groups at noise scale 1: 1, at noise scale 2: 2;   arm = 2 (cell - 1) + (0 for kind P, 1 for kind N)

Trits, inputs and length errors of a group come from one generator, g = numpy.random.default_rng([seed of the group's arm 0, 8]), in this
order (numpy 1.26.4 and 2.4.6 give the same numbers):

| sets | trits | input | then |
|---|---|---|---|
| R | g.integers(-1, 2, 16), held in all slots | bits g.integers(0, 2, (16, 17)); slot 0 set to 1 | |
| U | as R | as R | eps = (-0.02, -0.01, 0, 0.01, 0.02)[g.choice(5, size=(16, 2), p=(1, 4, 6, 4, 1)/16)], second index: P, N |
| S-SG | g.integers(-1, 2, (16, 17)); slot 0 takes the trit of slot 1 | bits as R | |
| B2-SG | as R | digit (-3, -1, 1, 3)[g.integers(0, 4, (16, 17))]; slot 0 set to 3 | |
| B2-OO | as R | digit g.integers(0, 4, (16, 17)); slot 0 set to 3 | |
| A8 | as R | a = g.integers(0, 256, (16, 17)); slot 0 set to 255; x = (2a - 255)/255 | |

The noise-free groups (`tune0`; `twin1`) have the trits and inputs of the noisy group of the same number (`tune1`; `test1`).

A8's G is the inverse of u of `table_sizes.json`: PCHIP interpolation of g over u (scipy), sizes above the last value of u stay at 1. The interpolation of u over g, inverted
by halving, gives clock factors that lie at most 4.5e-5 steps away.
