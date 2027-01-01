# Hand-over to the second sitting of lane second (sets U, S-SG, B2, A8, full sizes)

Written by the first sitting (Claude Opus 5.6, 27 December 2026). First read `REPORT.md`, then this file; `ROWS8.md` says what a
row file holds, `notes.md` the course of the work, the seeds and the readings taken.

**State: see the last lines of `notes.md`.** (This file is kept current; the list "What is done" below is the one that counts.)

## 1. What is done

- Build of PLAN8.md 1.1 to 1.4, tests of 2.7, T0 (both friction times), the table of clock sizes (`table_sizes.json`, frozen).
- R sets: see `logs\queue_*.log` and `rows\`. A set is complete in base size when `drive8.py read` calls it "base".

## 2. The programs (all with PY_SYS, `-B -X utf8`; PY_VENV cannot load torch)

| program | what it does |
|---|---|
| `cell4.py`, `arms4.py`, `lin4.py`, `cell4_gpu.py` | unchanged copies of Part VII's round 3 |
| `cell8.py` | the scheme of `cell4.py` once more in numpy and BLAS, for speed (class `Tile`), with a clock factor per slot; arms of another length (`geometry(eps)`, `model_row(..., eps)`); `Ref8` = cell4's own array version with the clock factor (slow, for tests) |
| `arms8.py` | `spec(...)` one arm row; `run(rows, dtype)` in this process; `store`, `load`; `pool(jobs)` worker processes with one thread each |
| `reader8.py` | the read of 1.3: `Set(files)`, `choice`, `spread`, `count`, `about_model`, `by_hand` |
| `drive8.py` | the sets: `check`, `queue <workers> <steps>`, `run`, `read` (result file and tables) |
| `t0.py` | T0: `run`, `read` |
| `u8.py` | set U: `table`, `trim1`, `trim2`, `trim3`, `count`, `read` (written, job lists checked; see section 3 for what was run) |
| `tests8.py`, `tests_list.py` | tests of 2.7; the list of all tests for the result file |
| `make_report8.py` | puts `REPORT.md` together from `report_text8.md` and `logs\*.md` |
| `scratch\own_check8.py` | second count with plain loops and check of every row against the plan |
| `step8.py`, `scratch\step2.py` | a time step twice as long; tried and NOT used (it changes the outputs by 0.6 %) |

After new rows: `drive8.py read`, `scratch\own_check8.py`, `tests_list.py`, `drive8.py read` (takes the tests into the result file), `make_report8.py`.

## 3. What is left

(kept current at the end of the sitting)

## 4. What to watch out for

(kept current at the end of the sitting)
