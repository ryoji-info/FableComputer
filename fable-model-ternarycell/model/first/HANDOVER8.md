# Hand-over to the second sitting (first code)

Written by the subagent of the first sitting on 27 December 2026. Read `notes.md` too (readings of the plan, seeds, times). The state of every set stands in Section 6.

Everything runs with PY_VENV (`"python" -B -X utf8 <file>`); it needs numpy and scipy only. The scripts set one thread per process
themselves and start three processes (fewer with the environment variable `FIRST_PROCS`). Start a long run in the background and never pipe its output into `Select-Object -First`:
PowerShell then kills the run (it happened to me at 04:01).

## 1. The programs

| file | what it is |
|---|---|
| `cell8.py`, `sim8.py` | Part VII's `cell4.py` and `sim4.py` with one addition, the clock factor of a slot (row key `g`); made by `make8.py`. `sim8.py` is the slow reference |
| `fast8.py` | the same step for speed: 32 rows at once on one thread. `run(job)` returns `S` [row][read end][slot] and `umax`, `hmin`, `dead`, `dead_t` |
| `arms8.py` | the arm: `row(kind, levels, g, fr, eps, noise, seed, clock, lv0, lv1)`, `cell(eps)`, `job(rows, eps, nslots, k)` |
| `rows8.py` | row descriptions (`spec`), `run`, `save`, `load`, `read_set`, `pool`: batches, files, three processes |
| `reader8.py` | the read of the plan's 1.3 (numpy only): `means`, `axis`, `runs`, `steps`, `plain`, `parity`, `count` |
| `t0_8.py` | T0, and the frozen table of clock sizes `table8.json` with g_1 and g_2 |
| `sets8.py` | ALL sets of the plan: their trits, inputs, seeds (`data`, `specs`), `plan`, `run`, `freeze`, `count` |
| `u8.py` | set U: `table`, `trim`, `count` |
| `tests8.py` | tests of 2.7 |
| `check8.py`, `check_u8.py` | second reader with plain loops, imports nothing of the driver; checks the rows against the plan too (the R, S and B2 sets; set U) |
| `noise8.py`, `contact8.py` | additions: noise of single arms and cells; how much the reading of the contact of an unequal arm matters |
| `rows_again.py` | stored rows run again in mixed batches (`fast`) and through `sim8.py` (`slow`); takes in every set that has rows |
| `result8.py`, `report8.py` | `result8_first.json`, the tables, `REPORT.md` = `report_head.md` + tables + `report_tail.md` |

## 2. How a set is run

    sets8.py run R-SG-85:tune_nf                      groups 1 to the base size; add :a-b for other groups, for example R-SG-85:test_n1:17-64 for the full size
    sets8.py freeze R-SG-85                           after tune_nf and before any row with noise; writes cut8_R-SG-85.json once
    sets8.py run R-SG-85:tune_n1 R-SG-85:test_n1 R-SG-85:test_n2
    sets8.py count                                    all sets that have an axis and test rows -> sets_first.json
    result8.py json;  report8.py

A file that exists is not run again, so a run that was cut off is started once more with the same line. One file is one group of 32 arm rows (written when the group is done).

- **S-SG**: `tune_nf`, `freeze`, then `tune_n1`, `test_n1`, `test_n2`. It has its own axis.
- **B2-SG, B2-OO**: `tune_nf`, `tune_n1`, `test_n1`; axis of R-SG and R-OO (no freeze). `count` gives v and c in thirds of a step.
- **A8**: `test_n1` and `twin_nf`; axis of R-SG. `count` gives the error e = v - sum t_j x_j and the ratio in dB for K = 16 and 64 (`counted_a8`).
- **U**: `sets8.py run U-85:test_n1 U-40:test_n1`; the table and the trim with `u8.py table` and `u8.py trim`; all counted by `u8.py count`.

`count` also gives what the rows of B2 would read without the table (g = |d|/3; arithmetic from `table8.json`, `without_table`). S-SG, B2 and A8 have only been tried on made-up outputs (`dry8.py`), not on rows.

## 3. Times

One thread, 17 slots, batches of 24 to 32 rows: about 1.0 s per arm row without noise and 1.45 s with noise when the PC is free; 1.8 and 2.9 s when all lanes work. With three processes a noisy row costs 0.5 to 1.2 s of the clock (this sitting: 3,584 noisy rows of 17 slots in 63.6 minutes).
When the other lanes load the PC heavily, batches of 16 rows are 10 to 20 % faster than 32: set `$env:FIRST_BATCH='16'` before the run (set U ran that way).
Rows whose levels change in every slot (S-SG) take a little longer (the rest state is made anew in 10 % of the steps).

## 4. If the card comes back

`fast8.py` has Part VII's random numbers as an option (`source="philox"`), and with them it gives Part VII's stored rows to the last stored digit. To use the card, `card4.py` of Part VII would need the clock factor:
in its table TB the burst is one number per time level for all rows, and it would have to become one per row (or RX's profile R0 times the factor of the slot). Then the rows' seeds and random numbers are another generator: say so in the notes, and do not mix the two inside a set.

## 5. What I would watch out for

- **Spread at large K.** Four tuning groups give 1,024 reads at K = 1 but only 64 at K = 16, 32 at K = 32 and 16 at K = 64, so F there has a chance of 9, 12 and 18 %. The rms of v - c of the test rows (reported beside it) is the steadier number.
- **Axis of the other sets.** U uses the axis of R-SG of the same friction time (the plan says so); B2-SG and A8 use it too, B2-OO that of R-OO.
- **Zero cells of runs.** See reading 2 in `notes.md`.
- **Largest speed and lowest density** are taken from every step (`every=True` in `rows8.run`), as in Part VII.
- **A lost row** is noticed at the end of a chunk of 800 steps (4.04 units); its reads from that chunk on are null. None was lost so far.
- **Set U in the base size is eight rows of 16 per friction time**, because a held row keeps its arms for all slots. Its full size (32 groups) says more; `u8.py count` reads whatever groups are there, and it calls the size "full" from 32 groups on.
- **`count` needs whole kinds of row.** While a run is on, `sets8.arrays` stops with an assertion for a kind of which some groups are missing: count when the run has ended.
- **An engine that is slower**: `superseded\held8.py` (one vector for the rest state of a batch) gives the same outputs, but 18 against 13 us per row and step. I would not try that way again.

## 6. State on 27 December 2026, 05:35 JST, and what is left

| set | base size | full size |
|---|---|---|
| T0 | done | - |
| R-SG-85, R-SG-40, R-OO-85, R-OO-40 | done and counted | groups 17 to 64 (scale 1) and 9 to 32 (scale 2) of each: 2,304 rows a set, about 25 to 45 minutes |
| U-85, U-40 | table, trim and counted rows done | groups 9 to 32 of each: 768 rows a set |
| S-SG-85, S-SG-40 | not run (1,024 rows together) | - |
| B2-SG-85, B2-SG-40 | not run (768 rows) | - |
| A8-85, A8-40 | not run (512 rows) | - |
| B2-OO-85, B2-OO-40 | not run (512 rows) | - |

The next lines, in the plan's order of priority (start each in the background, wait for its notice):

    sets8.py run S-SG-85:tune_nf S-SG-40:tune_nf
    sets8.py freeze S-SG-85 S-SG-40
    sets8.py run S-SG-85:tune_n1 S-SG-85:test_n1 S-SG-85:test_n2 S-SG-40:tune_n1 S-SG-40:test_n1 S-SG-40:test_n2
    sets8.py run B2-SG-85:tune_nf B2-SG-85:tune_n1 B2-SG-85:test_n1 B2-SG-40:tune_nf B2-SG-40:tune_n1 B2-SG-40:test_n1
    sets8.py run A8-85:test_n1 A8-85:twin_nf A8-40:test_n1 A8-40:twin_nf
    sets8.py run B2-OO-85:tune_nf B2-OO-85:tune_n1 B2-OO-85:test_n1 B2-OO-40:tune_nf B2-OO-40:tune_n1 B2-OO-40:test_n1
    sets8.py count;  check8.py;  rows_again.py fast;  noise8.py;  result8.py json;  report8.py
    full sizes, for example:  sets8.py run R-SG-85:test_n1:17-64 R-SG-85:test_n2:9-32      and for U:  sets8.py run U-85:test_n1:9-32 U-40:test_n1:9-32;  u8.py count;  check_u8.py

The tables of `result8.py` have a form for every set (A8 and the arithmetic of B2 were tried on made-up sets only, `dry8.log`).
Read the plan's Section 11 again before the first counted row, and test the card once before each large batch (rule 14).

## 7. State of the second sitting (27 December 2026, 06:36 JST; this section replaces Section 6)

- **All base sets of the plan are stored, counted and counted again** (`sets_base.json`, `check8_base.log`, `check_a8_base.log`). The interim `REPORT.md` and `result8_first.json` hold the base size.
- **The full sizes run since 06:31:08** in one line (its log: `run_f1.log`). A run that was cut off is started again with the same line; files that are there are left out:

      sets8.py run R-SG-85:test_n1:17-64 R-SG-40:test_n1:17-64 R-OO-85:test_n1:17-64 R-OO-40:test_n1:17-64 U-85:test_n1:9-32 U-40:test_n1:9-32 S-SG-85:test_n1:9-32 S-SG-40:test_n1:9-32 S-SG-85:test_n2:5-16 S-SG-40:test_n2:5-16 B2-SG-85:test_n1:9-32 B2-SG-40:test_n1:9-32 A8-85:test_n1:5-16 A8-85:twin_nf:5-16 A8-40:test_n1:5-16 A8-40:twin_nf:5-16 B2-OO-85:test_n1:5-16 B2-OO-40:test_n1:5-16 R-SG-85:test_n2:9-32 R-SG-40:test_n2:9-32 R-OO-85:test_n2:9-32 R-OO-40:test_n2:9-32

  (`FIRST_BATCH=32`; the file names of set U hang on the batch size, so keep 32 for U's groups 9 to 32.)
- **After it**, in this order: `sets8.py count`; `u8.py count`; `check8.py`; `check_u8.py`; `check_a8.py`; `rows_again.py fast`; `noise8.py`; `extra8.py`; `result8.py json`; new text in `report_head.md` and `report_tail.md`; `report8.py`; `FOR_THE_PAPER.md`; `ROWS8.md`.
- While a run is on, `sets8.py count` takes the groups that are there without a gap (it says how many); `sets8.py count base` takes the base size alone.
- New programs: `sitting2_check.py`, `extra8.py` (additions from stored rows), `check_a8.py` (second reader for A8).

## 8. Final state (27 December 2026, 10:56 JST; this section replaces Sections 6 and 7)

**Every set of the plan is stored and counted in full size; no arm row was lost; no process of this lane is running.** What comes next is the blind recount: it needs `ROWS8.md`, `notes.md` (seeds) and the folder `rows` alone.

Programs added by the second sitting:

| file | what it is |
|---|---|
| `sitting2_check.py` | stored rows of the first sitting run again; hashes of the engine files in all row files |
| `check_a8.py` | second reader for A8 and for g_1, g_2 (plain loops, nothing of the driver) |
| `extra8.py` | additions from stored rows: read ends, rows of 128 cells, noise against the size of the burst, rms over root K, largest row (Gaussian estimate), unequal arms as an error of the weight, tails of the distribution |
| `fine8.py` | addition: four groups per friction time on 428 cells with half the time step (`rows\fine`) |
| `paper8.py`, `paper_text.md`, `paper_claims.py` | `FOR_THE_PAPER.md`: every number is fetched from a result file by a key |
| `report8.py`, `report_head_final.md`, `report_notdone.md`, `report_tail.md` | `REPORT.md` (numbers of the answers by key) and the table of what is there in `ROWS8.md` |

The whole chain once more, if a number changes (about one minute):

    sets8.py count;  u8.py count;  check8.py;  check_u8.py;  check_a8.py;  extra8.py;  noise8.py;  fine8.py read;  result8.py json;  report8.py;  paper8.py

`sets8.py count base` gives the base size alone (`sets_base.json`).
The first sitting's versions of the files that were written anew lie in `superseded\*_sitting1.*`.
