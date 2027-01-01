# Hand-over to the second sitting of lane second (sets S-SG, B2, A8, full sizes)

Written by the second subagent of the first sitting (Claude Opus 5.6, 27 December 2026; the first one worked from 03:30 to
08:11 on the processor only). First read `REPORT.md`, then this file. `ROWS8.md` says what a row file holds, which
engine made it and how seeds, trits and inputs are drawn; `notes.md` has the course of the work and the readings taken.

## 1. What is done

- Build of PLAN8.md 1.1 to 1.4, tests of 2.7, T0 (both friction times), the table of clock sizes (`table_sizes.json`, frozen).
- R-SG-85, R-SG-40, R-OO-85, R-OO-40: **base size complete**, step, axis and spread frozen (`rows\choice8_*.json`).
- U-85, U-40: table (a), trims (b) and counted rows (c) in **base size complete** (`u8.json`, `logs\u8.md`).
- Two engines for the graphics card, both tested by amendment A1, item 4 (section 3).
- The programs of the sets S-SG, B2-SG, B2-OO, A8 ran through once, base size, all steps, with other seeds and in a folder of its own
  (`scratch\dry8.py`, `scratch\dry\`): 88 groups in 120 s of the card. Do not count those rows.

## 2. The programs

| program | what it does | Python |
|---|---|---|
| `card8.py` | **the sets on the graphics card**: `plan <step> ...` (what is missing), `go <seconds> f4 <step> ...` (runs, stores a file per group, freezes a set as soon as its tuning rows are complete) | PY_VENV |
| `cell8_f4.py` | the scheme as a kernel in single precision, with a clock factor per slot | PY_VENV |
| `cell8_gpu.py` | Part VII's kernel (`cell4_gpu.py`) with a clock factor per slot, double precision | PY_VENV |
| `drive8.py` | the four R sets: `check`, `read` (result file and tables; takes in `u8.json` and `sets8b.json` if they are there); its `queue` and `run` are the processor's | either |
| `sets8b.py` | the sets S-SG, B2-SG, B2-OO, A8 on top of `drive8.py`: `check`, `read` (`sets8b.json`, `logs\sets8b.md`); `card8.py` loads it by itself | either |
| `u8.py` | set U: `card count:9-32` (rest of the full size, single precision), `read` | PY_VENV |
| `reader8.py` | the read of 1.3 (`Set`, `choice`, `spread`, `count`, `engines`, `about_model`, `by_hand`) | either |
| `arms8.py` | `spec(...)` one arm row, `load`, `store`; `run` and `pool` on the processor | either |
| `cell8.py`, `noise8.py` | the processor's engine | PY_SYS |
| `again8.py` | runs a stored file again with its own engine and compares (for you and for the recount) | see its head |
| `tests_card8.py`, `scratch\f4_against_f8.py` | tests of the card's engines | PY_VENV |
| `t0.py`, `tests8.py` | T0, tests of 2.7 | PY_SYS |
| `tests_list.py`, `facts8.py`, `make_report8.py` | list of all tests for the result file; one line per R set (`logs\summary8.md`) and numbers for the text; `REPORT.md` from `report_text8.md` and `logs\*.md` | either |
| `scratch\own_check8.py`, `scratch\own_check_u8.py` | second counts with plain loops and check of every row against the plan (R sets; set U). For the other sets there is none yet | either |
| `scratch\text_check8.py` | works out again what the report's text says in its own words | PY_VENV |
| `cell4.py`, `arms4.py`, `lin4.py`, `cell4_gpu.py` | unchanged copies of Part VII's round 3 | - |

After new rows, in this order: `u8.py read`, `sets8b.py read`, `drive8.py read`, `scratch\own_check8.py`, `scratch\own_check_u8.py`,
`tests_list.py`, `drive8.py read` again (takes the tests into the result file), `facts8.py`, `scratch\noise_by_slot.py`, `scratch\text_check8.py`,
`make_report8.py`.

## 3. The card

One job, through the lock (its output into a file with `>` and `2>`; `*>` turns every line on the error channel into a red PowerShell error):

    & "python" -B "model\common\with_gpu.py" second_<name> "python" -B -X utf8 "model\second\card8.py" go 420 f4 <step> <step> ...

- The number after `go` is the time in seconds that the job may use; no batch is started that would end later. What is stored is never run again, so the
  same command goes on where the last job stopped.
- `f4` runs everything in single precision, `f8` everything in double, `auto` rows with noise in single and rows without in double.
  I would take `f4` for all later sets: one engine, and its rows are at most 3e-7 steps away from the double-precision ones, also without noise.
- 34 rows run side by side. Measured on the card for 34 rows of 17 slots:

  | engine | with noise | without noise |
  |---|---|---|
  | single precision | 1.2 s (levels that change in every slot: 1.6 s) | 0.55 s |
  | double precision | 22.5 s | 15 s |

- **Same rows in both.** Both engines draw the noise as Part VII did (601 lanes from the seed of the row), so with the same seed they give the same
  row (`logs\tests_card8.md`, `logs\f4_against_f8.md`). The processor's rows with noise (72 + 32 numbers per draw) are other draws of the same law,
  so a row of the processor can only be made again on the processor (`cell8.py`, `noise8.py`, PY_SYS, whole tiles of 16 rows).
- With its own engine a row comes out again to the last stored digit, in any batch; now and then the 12th decimal differs by 1, because the fit of
  the read is done on the processor for the whole batch.
- One batch holds arms of one length and one number of slots; friction time, kind, levels, clock factors, noise scale and seed may differ
  from row to row. `card8.run_rows` sorts the rows by itself.
- Do not change `cell8_f4.py` or `cell8_gpu.py` once counted rows exist: their SHA-256 is in the head of every file. Its switch `KAHAN` must stay 1.

## 4. What is left, in the order of the plan

Read PLAN8.md, Section 11, again first. All of this is about 15 minutes of the card.

1. Base sets (88 groups, about 2 minutes):
   `go 420 f4 tune:S-SG-85 test:S-SG-85 tune:S-SG-40 test:S-SG-40 tune:B2-SG-85 test:B2-SG-85 tune:B2-SG-40 test:B2-SG-40 test:A8-85 twin:A8-85 test:A8-40 twin:A8-40 tune:B2-OO-85 test:B2-OO-85 tune:B2-OO-40 test:B2-OO-40`
   (the noise-free twins of A8 have the part name `twin1`).
2. Full sizes, set by set (test groups that are still missing):
   - R sets, 288 groups, about 7 minutes: `go 470 f4 test:R-SG-85:1:17-64 test:R-SG-85:2:9-32 test:R-SG-40:1:17-64 test:R-SG-40:2:9-32 test:R-OO-85:1:17-64 test:R-OO-85:2:9-32 test:R-OO-40:1:17-64 test:R-OO-40:2:9-32`
   - U: `u8.py card count:9-32` in place of `card8.py go ...` (48 groups, about 1.5 minutes)
   - S-SG: `go 420 f4 test:S-SG-85:1:9-32 test:S-SG-85:2:5-16 test:S-SG-40:1:9-32 test:S-SG-40:2:5-16` (72 groups)
   - B2-SG: `test:B2-SG-85:1:9-32 test:B2-SG-40:1:9-32` (48 groups)
   - A8: `test:A8-85:1:5-16 twin:A8-85:1:5-16 test:A8-40:1:5-16 twin:A8-40:1:5-16` (48 groups)
   - B2-OO: `test:B2-OO-85:1:5-16 test:B2-OO-40:1:5-16` (24 groups)
3. A second count of your own for S-SG, B2 and A8 (as `scratch\own_check8.py` does it for the R sets), and a check of their rows against the plan.
4. `ROWS8.md` (name the new files in Section 1), the final `REPORT.md` and `result8_second.json`.

## 5. What to watch out for

- **Three engines in the R sets.** After the full size R-SG and R-OO hold rows of the processor and of the card (R-OO of both card engines). Amendment A1, item 5,
  asks for the spread of v - c at K = 1 and K = 16 per engine: `drive8.py read` makes that table ("processor", "card, double", "card, single"). Reads of 32 and 64 cells
  can join groups of two engines ("both").
- Compare the engines like with like: a slot without a burst is about 10 % noisier than one with a burst (`logs\noise_by_slot.md`), so the spread of a small part of an R-OO set also depends on its inputs.
- The frozen F of 16 and more cells rests on few tuning reads (64 at K = 16; the later sets have 32) and scatters by 10 to 30 %. Quote the F of the test reads beside it.
- A lost row has y = null from the slot of the loss on; the counts leave out the reads that hold it, and the set does not "work" if that happens at noise scale 1. One row
  was lost in 3,072 test rows (R-SG-40, noise scale 2). In the full size more will be lost at scale 2 and 0.40 ps.
- The result file must stay free of NaN: `drive8.py read` stops with an error if a K has no read. `drive8.tuned` leaves out K without tuning reads (K = 64 in sets with two tuning groups).
- `sets8b.py` counts B2 in thirds of a step (the step in the reader is a third of the set's step). `table_sizes.json` must stay as it is; its SHA-256 goes into the B2 and A8 results.
- PowerShell 5.1 writes a file with `Set-Content` in the system's code page; the programs read UTF-8.
- `scratch\*_as_of_0811.*` are the first subagent's versions of the programs that were changed after 08:11; `raw\f4_first\` holds test rows of the first form of the single-precision
  engine. Nothing uses them.
