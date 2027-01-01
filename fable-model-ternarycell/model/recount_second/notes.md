# Notes of the blind recount of the second code (Part VIII, round 1)

Folder: `model\recount_second`. Subagent: Claude Opus 5.6 (claude-opus-5-6).
Threads: 2. Times are read from the computer's clock (JST).

## Log

- 2026-12-27 09:50:03 folder did not exist; no earlier subagent worked here. Made at 09:50:15.
- 09:50 Read in full: `part8\RULES8.md`, `model\PLAN8.md` (with Section 11: A0, A1, A1a),
  `model\common\result_schema8.md`, `model\common\plan8_values.json`.
- 09:50 Listed the file NAMES of `model\second` (no contents). The driver's last files were written at 09:49:20.
  Not opened until step (4): `reader8.py`, `u8.py`, `sets8b.py`, `drive8.py`, `t0.py`, `result8_second.json`,
  `REPORT.md`, `notes.md`, `HANDOVER8.md`, `FOR_THE_PAPER.md`, `summary8.*`, `tests*.json`, `u8.json`, `sets8b.json`
  and every other file there except `ROWS8.md` and the stored arm rows.

- 09:51 Read `second\ROWS8.md` in full; looked at the layout of files in `second\rows\` and `second\raw\` (not `raw\ref.json`,
  not `rows\choice8_*.json`: results of the driver). Read `table_sizes.json` (ROWS8.md allows it).
- Read for the rule of lost rows: Part VII `model2\PLAN2.md` rule 1.6 (wrong reads are counted over the slots read before the
  loss; lost rows and slots are given beside them); `model3\PLAN3.md` 1.1 to 1.4; `model3\common\result_schema3.md`.
- `rows_in.py` (loader), `recount8.py` (reader and counts, numpy), `plain8.py` (the same counts a second time in plain Python
  loops, no shared code; agrees with recount8.py on 1,332 numbers, largest difference 2.2e-11).
- **STORED at 09:59:23 (hash read at 09:59:51): `recount8_second.json`, SHA-256
  872E6AD1A77A9FE1C760ACD72493708DDC7BEC9C248D6141D0EDAAFBE7C844C8** (PY_VENV, numpy 2.4.6, scipy 1.17.1; counting only, no
  arm row run). `recount8.py` C77F1F3C35ECC5DDEF8556BD62D4FC0087D336E17A654F6042CF5346F4A20BF1; `rows_in.py`
  A21D307CFC042B90F77F26106B25145ADA12CC921D4A2D582ADD4BDD380143AB; `plain8.py`
  BBE239884B3116DF4879D20769272F674A17CE25D6D07C383844FD454AE9E25B. No reader, result file or report of the driver was open
  before this time.

- 10:01:33 and 10:02:01 `check_rows.py` -> `checks8_rows.json` (SHA-256 of the second run
  785557245C2088953EFBAD49D3CCB3FA9D429FBE95369432C0A07FAA32052B4D): 21 checks of the rows against the plan, 19 passed. The two
  that fail are formal: 3,360 rows made before 08:30 do not name engine and generator in the row (their file's head does), and
  the heads of R-SG-85 tune1 groups 1 and 2 do not name the generator (ROWS8.md does: 601 lanes). In the first run a third check
  failed: 42 A8 cell slots differed by 4e-4 steps from u(g); all are inputs a = 0 or 255 at 0.40 ps, where the table ends at
  u = 0.99959 and g stays 1. My tolerance had not allowed for that; the check now compares with the end of the table.

- 10:02:52 `check_tests.py` -> `checks8_tests.json` (SHA-256 B24E477AA95D19E11DCB525B61752FE183C67C7786E11D0C7B6D13CEF88E4E58): the code's tests
  of 2.7 and of A1 item 4 again from its raw rows. HS rows of Part VII come back with difference 0 (12 stored digits) in double
  precision on processor and card; single precision: at most 3.7e-6 steps (processor), 1.5e-7 (card). Fine grid: step -0.51 % and
  -0.45 %. Card against processor's double precision: at most 3.0e-7 steps; against the processor's single precision 4.1e-6.
- **10:03:04 From here on the driver's files are opened** (`result8_second.json`, `REPORT.md`, then the rest). Everything above was done
  without them.
- 10:04:44 `compare8.py` -> `compare8_second.json`: 2,261 whole numbers and words compared, 0 differ; 3,425 real numbers compared, 20 differ, 3,405 agree
  (3,174 within 1e-9; the v of the 216 listed wrong reads within my six stored decimals; 15 trims within 1.2e-8 of my own zero of the curve). All 20 are one quantity, "without the table: largest error" of the B2 sets (at most 3.3e-3 thirds of a step).
  Cause found (10:05:45): I had taken u(1/3), u(2/3) from my table on the axis of the R-SG tuning rows and u(1) = 1; the driver takes the frozen table on
  T0's axis with u(1) = 0.99988 and 0.99959. With the frozen table I get the driver's numbers to 4e-15. The plan says "from the table ... frozen", so the
  driver's reading is the plan's. The counts of wrong reads are the same either way.
- All 115 wrong reads that the driver lists for the R and B2 sets and all 101 of set U are the ones of the recount, and there is no other.
- 10:06 Engine programs copied unchanged into `engine\` (cell4, cell4_gpu, cell8, noise8, cell8_gpu, cell8_f4, arms8, card8); their SHA-256 are the ones that
  the heads of all 768 row files name. (cell4.py reads two modules of Part VI's package at its place, read-only.)
- 10:07:29 Sample for step (6) drawn with `numpy.random.default_rng(2026122710)` and stored before it was run: `rerun\sample8.json` (SHA-256 6C035AC0969AD7E6DC6FD08016B3104725029D2286478CBE103E362AED6E4225).
  9 processor tiles of 16 rows (one chosen: the tile with the processor's lost row; one is a cross check: card rows on the processor in double
  precision), 68 rows of the card in double precision, 579 of the card in single precision (16 of each of the 36 set parts, plus its 3 lost
  rows), 4 files of set U's trims.
- 10:07:51 Runs started in the background: two processes with one thread each (PY_SYS), one card job that waits for the lock (tag recountsecond_rows).
- 10:09:06 `compare_more.py` -> `compare8_more.json` (last run 10:21:38): frozen choices, base-size counts, other read ends, noise tables for every set and K, Gaussian estimates,
  rates for unequal arms: 0 differences. 10:10:27 `check_more.py` -> `checks8_more.json` (every single arm against its label; order of the work). 10:11 `noise_law_check.py` (printed only:
  covariance of the processor's reduced noise right to 1.8e-8 of a variance). 10:12:57 `cause_checks.py` -> `cause_checks.json`.
- 10:10:48 to 10:12:19 the card's rows (102 s of the card); 10:07:45 to 10:21:05 nine processor tiles. 10:21:07 `rerun8.py compare` -> `rerun8_result.json`: 775 arm rows of the sets and 54 trim rows
  equal to the last stored digit, the four lost rows included; cross check of 16 card rows on the processor in double precision: 1.4e-7 steps.
- 10:22:24 `rates_drawn.py` -> `rates_drawn.json` (seed 2026122711): the driver's rates for unequal arms from the sum take zero-high and zero-low cells as equally frequent; by the plan's turn 55 % are zero-high.
  With the right shares the rates rise by 1 to 4 % of themselves (plain) and 5 to 14 % (parity) and meet the drawn ones. No count is touched.
- 10:23:50 `make_tables.py`, `make_report.py` -> `REPORT.md`, `FOR_THE_PAPER.md`. State: done.
  SHA-256: `recount8_second.json` 872E6AD1A77A9FE1C760ACD72493708DDC7BEC9C248D6141D0EDAAFBE7C844C8 (unchanged since 09:59:23); `compare8_second.json` 16657EA0BF5B915F0E82E0AFB87725799A17E22D0A866493F23B6193C0DE2392;
  `rerun8_result.json` 1CF187AAD0D387A309952C3A4036E1DE69E82214858676131D75D072969B5FD5.
### How I read the plan where it leaves room (decided before the driver's files were opened)

- Parity decoding: n - 2 floor((n - v)/2 + 0.5). Plain: floor(v + 0.5). No clipping to -K..K (I count beside it what clipping
  would change: nothing in any set).
- Lost rows: a read is counted where every arm row in it gave a finite y at 42.864; the others are "reads_lost".
- T0 has no tuning rows. I take step and axis from T0's own held rows (g = +1 and -1, slots 1 to 3) and give the same numbers with
  the axis of the R-SG tuning rows beside them. With T0's own axis my table of clock sizes equals `table_sizes.json` to 1e-16.
- "Held value" for histories and weight changes: slot 3 of the held row, the same slot as the slot that is compared.
- Trim: if v crosses zero more than once in the range, the zero nearest to d = 0 is the trim; all zeros are listed.
- Zero cells "in the order in which they occur in the row": the rows alternate within the 16 cells of a group. In a read of
  fewer cells the first zero cell can be zero-low, and at the join of two groups two zero-high cells can follow each other
  without a zero-low one between. It does not matter for a count: both zeros are zero to 5e-5 steps.

## Order of the task (from my task text)

1. plan and schema  2. ROWS8.md and arm rows only, own reader from the plan alone  3. count everything, store
`recount8_second.json` with SHA-256 and time here  4. only then the driver's result file and report, compare
5. check rows against the plan  6. at least 100 arm rows again with the code's own engine (copied here)
