# Notes of the blind recount of the first code (Part VIII, model work, round 1)

Made by a subagent (Claude Opus 5.6). Threads: 2. Times are read from the computer's clock (JST).
Python for the reading: PY_VENV (3.11.6, numpy 2.4.6, scipy 1.17.1), flags `-B -X utf8`.

## Log

- 2026-12-27 10:57:52 start. The folder `recount_first` did not exist: no earlier subagent with this task. Made at 10:57:56.
- 10:58 read RULES8.md, PLAN8.md (all sections, with amendments A0, A1, A1a, A1b, A2), plan8_values.json, result_schema8.md, with_gpu.py.
  PLAN8.md as I read it: last written 2026-12-27 10:31:55, 45,089 bytes, SHA-256 110E4C1D157F... (whole value in manifest_rows.json).
- Listed the file NAMES of `first\` (not the contents). Names of the driver's readers and results seen there were NOT opened before step (4).
- 11:01:21 `manifest_rows.json`: SHA-256 of all 878 row files (60,185,675 bytes); SHA-256 of the sorted list
  7932862d5d68545cea58e0e62312985aee6df7f711ac3ccb47e0aaff0f3ce047. The recount refers to this state.
- 11:03 to 11:05 my reader `recount8.py` (with `rows_in.py`), written from the plan, the schema and ROWS8.md alone; `selftest8.py` = a second,
  slow reader of mine (plain Python loops, shares no code): 988 numbers compared, largest difference 6.3e-10 (a ratio in dB), none above 1e-9.
  Plan Section 11 read again before the first table: no amendment after A2.

## THE BLIND RECOUNT IS STORED (step 3 of the task)

- **Time: 2026-12-27 11:05:39 JST** (computer's clock), before any reader, table, log or result of the driver was opened.
- `recount8_first.json` SHA-256 **19F86864A6A2EDB72A16BF4D029C08EADA6F77C803C16E86BA02CB5BA0D174D7** (384,897 bytes)
- `recount8_wrong_reads.json` SHA-256 5F02C00E5ED042FD7FFCE43F09AA4C443FB76BD9B7F95815A8D090A4C6BF0FFC (28,969 bytes)
- `recount8.py` SHA-256 326F62E4C99D848D2837DCEBC72532DEE80C4D8320B5884FB81886298B18F1AD; `rows_in.py` D8FA657592A84AF46DD3B9EA9AFB3E0ADC5D64276A198FC180930981ED51E3FB
- An untouched copy of these files is in `blind\`. If a later version of the recount differs, the report says so.

## What I have opened of the first code (kept complete, for the blindness)

- `ROWS8.md` (10:59)
- files below `rows\` (from 11:00)
- nothing else until the time given in the next lines

## Observations made blind

- Trim at 0.85 ps, arm P 1 % shorter, zero-low: v crosses zero TWICE within -0.25 to +0.25 (d = -0.2443 and -0.1372).
- Trim at 0.85 ps, arm P 2 % shorter, zero-low: no zero within the range (smallest |v| 0.0142).

- 11:07:21 check of the rows against the plan done, still blind (`check_rows8.py`, `check_rows8.log`, `check_rows8.json` SHA-256 17451443BECDC9F0E6051B725967D67DFF2C24A62ADAF38A4F81815A332B387B):
  57 checks, 0 failed. Rows of 14 sets, T0, table and trim: trits and level sets, zero cells in turn, inputs and clock factors, slot 0,
  noise scale, seeds (22,400 rows with noise, 22,400 different seeds), twins (60 pairs as planned, no other repeated group).
- 11:07:21 from here on the driver's files are open to me (step 4): result8_first.json first, then REPORT.md, then the rest.
- 11:10:00 `compare8.py`: driver's result8_first.json (10:56:26, SHA-256 5667B48D1C5EEB8219488839A7619BF3384F34C5ED9C8EEE9C263A3BBF23A08F) against the blind recount.
  1,436 counts and facts: 1 different (a list, not a count: places of the wrong reads of R-OO-40, K = 16, scale 2; driver lists 1 of 2).
  Cause: sets8.py line 152 cuts the list to 200 entries before line 157 drops the entries that only the parity decoding got wrong
  (for bursts on or off the parity decoding is meaningless and flags about half of the reads).
  3,535 numbers: largest differences 1e-7 to 1e-6 where I take a_X of T0 over slots 1 to 3 and the driver over slot 3; else rounding.
- 11:10:00 read first\reader8.py and first\REPORT.md in full.
- 11:09 read first\notes.md, extra8.py, noise8.py, u8.py, reader8.py, HANDOVER8.md, FOR_THE_PAPER.md, rows_again.py, the engine files (all after the blind recount was stored).
- 11:10 to 11:12 `compare8b.py` (not blind any more, my own counting): 29 checks, 0 failed (`compare8b.json`, `compare8b.log`): seeds of all 22,400 rows with noise from the formula;
  trits, inputs, length errors of 760 groups made anew from numpy's default_rng; factors of B2 and A8 from the frozen table to 0.0; frozen axes equal and frozen before
  any row with noise; tuning rows unchanged since (SHA-256); base-size counts (250) equal; additions (128 cells, tails, read ends, noise, largest row, error of the weight,
  random length errors by a Monte Carlo of my own, fine grid) equal.
- 11:13 engine copied unchanged into this folder (fast8.py 3e42ded1bff36749, cell8.py 37042f1a7c8f7808, arms8.py 6b1cf36a6c16795a: the hashes that every row file names; sim8.py e1cf3226d66ef290).
- `rerun8.py plan` (`rerun_plan.json`): sample A 394 random rows of all sets and kinds of row; B 1,575 rows behind the wrong reads of the smallest K at which each set fails at scale 1;
  C 1,004 rows behind the other wrong reads at scale 1; 105 batches.
- 11:15:00 two workers started in the background, one thread each: `rerun8.py run 0 2` (rerun_w0.log) and `rerun8.py run 1 2` (rerun_w1.log). Results in `rerun\batch_*.json`;
  a stored batch is left out when the same line is started again; then `rerun8.py sum`.
- 11:15 `check_report8.py` (`check_report8.json`): 3,658 numbers printed in the tables of the driver's REPORT.md against mine: 3 not the same, all explained (9 % is 9.0045 %; two entries of the
  held-arm table quote arm P at g = +1 alone, mine are the extremes of the four rows). 11:17 `check_claims8.py` (`check_claims8.json`): 41 statements of FOR_THE_PAPER.md and REPORT.md, 1 not right:
  claim 29 (lowest density 0.37 at 0.85 ps) leaves out set U, where it is 0.3517.
- 11:21:00 sample A of the rerun is complete: 394 rows of all 14 sets and T0, largest difference of an output 7.0e-13 (stored with 12 digits), no lost flag differs. Samples B and C still running.
- 11:53 the rerun is complete: 105 batches, 2,973 rows (A 394, B 1,575, C 1,004), 4,516 s of one thread. Largest difference of an output 7.1e-13, of a speed 5.0e-13; no lost flag differs.
  One lowest density differs by 4.7e-12 (T0-85, arm P at H with g = 0): its value is above 1, so 12 significant digits leave 11 decimals and a rounding of 5e-12. My first guess (the start at time 0)
  was wrong: `tests_again8.py start` gives the same difference with both starts.
- 11:53 `extra_checks8.py`: 9 checks, 0 failed (parity rule in 210,304 reads; no read on a threshold; clipping would change no count; all base sets stored 06:28:25, first full file 06:30:32).
- 11:54 to 11:57 `tests_again8.py`: old (12 rows of Part VII's sets HS, others than the driver's) 6.7e-13; grid 0.57907, 0.57130, 0.56979 and 0.40212, 0.39691, 0.39591 as the driver;
  fine (4 rows) 6.2e-13; slow (6 rows with noise through sim8.py, random numbers drawn by my own lines) 7.0e-13.
- 11:57:18 `more8.py`: curve of the trim with two zeros, slopes, 95 % bounds. Plan's Section 11 to be read once more before the final report.
- 11:58:38 REPORT.md final (built by `build_report8.py` from report_head.md, the result files and report_tail.md), SHA-256 4B3524424F40CCEA178CF798395BF3931DD47516236C66DE30D3BD7218B35FC2.
  PLAN8.md not changed since 10:31:55, so no amendment after A2. The 878 row files are byte for byte those of 11:01 (`manifest_rows_end.json`). recount8_first.json is still the file stored blind at 11:05:39.
  No process of mine is running, no __pycache__ in this folder. **Finished.**
