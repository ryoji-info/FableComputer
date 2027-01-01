# Hand-over of lane second after its second sitting

Written by the subagent of the second sitting (Claude Opus 5.6, 27 December 2026). The hand-over of the first sitting is `scratch\HANDOVER8_as_of_0900.md`.

## 1. State

- **Every set of the plan is stored and counted in its full size** (R-SG, R-OO, U, S-SG, B2-SG, B2-OO, A8, both friction times). Nothing of the plan's Section 2 is left for this lane.
- `REPORT.md`, `result8_second.json`, `FOR_THE_PAPER.md` and `ROWS8.md` are final for this lane.
- Still to come from others: the blind recount (`recount_second\`) and the comparison with the first code.

## 2. For the recount

- `ROWS8.md` is written for you: files, layout, seeds, how each set is read. It lists what to leave closed until your own count is stored (Section 1). You need `..\PLAN8.md`, `ROWS8.md`, `rows\*_g*.json`,
  `raw\u_table_*.json` (noise-free reads of set U) and `table_sizes.json` (B2, A8).
- Rows again (at least 100 arm rows, from every engine, amendment A1, item 6): `again8.py <row file> ... [cells=1-16]`. It prints one JSON line per file and writes nothing. Engine by file: list in `ROWS8.md`, Section 1.
  - card, single precision (20,480 of the rows): PY_VENV through `common\with_gpu.py`; 32 rows of equal arms take about 3 s. Set U has five lengths, so a group takes 9 to 17 s.
  - card, double precision (R-OO base groups, 1,440 rows): the same way, about 25 s per group.
  - processor (R-SG base size, tuning rows of the R sets, R-OO-85 test1 groups 1 to 3): PY_SYS, one thread, `cells=1-8` (16 rows) about 4 minutes. Rows were run in tiles of 16, so ask for cells 1-8, 9-16 or 1-16.
  - They come out again to the last stored digit (now and then the 12th decimal differs by 1).
- Four rows are lost (y = null from the loss on). The counts leave out the reads that hold them.
- The part `twin1` of the S-SG sets (groups 1 to 4) is an addition and not part of the plan's sets.

## 3. The programs, in the order that makes every result file anew from the stored rows

`u8.py read`, `sets8b.py read`, `drive8.py read`, `scratch\own_check8.py`, `scratch\own_check_u8.py`, `scratch\own_check8b.py`, `tests_list.py`, `noise_facts8.py`, `u_rates8.py`, `read_ends8.py`,
`drive8.py read` (takes the tests in), `summary8.py`, `drive8.py read` (takes the SHA-256 of the additions in), `facts8.py`, `scratch\noise_by_slot.py`, `scratch\files_table.py`, `scratch\final_facts.py`, `scratch\text_check8.py`, `scratch\schema_check8.py`, `make_report8.py`. All with PY_VENV, one thread, no card, together
about two minutes. `make_report8.py` builds `REPORT.md`, `ROWS8.md` and `FOR_THE_PAPER.md` from `report_text8.md`, `rows_text8.md`, `paper_text8.md` and the tables in `logs\`: change the text files, not the built ones.

| program | what it does |
|---|---|
| `card8.py`, `cell8_f4.py`, `cell8_gpu.py` | the sets on the card; `card8.py plan <step>` says what is missing (now: nothing) |
| `cell8.py`, `noise8.py`, `arms8.py` | the processor's engine and the row files |
| `reader8.py`, `drive8.py`, `sets8b.py`, `u8.py` | the read and the counts |
| `noise_facts8.py`, `u_rates8.py`, `read_ends8.py`, `summary8.py` | additions: noise of the reads, rates for unequal arms from the table, the other two read ends, short tables and Gaussian estimates |
| `again8.py` | stored rows again with their own engine |
| `scratch\f8_check_new_sets.py`, `scratch\card_rows_on_processor.py`, `scratch\u_twin_check.py` | tests of the second sitting |

Do not change `cell8_f4.py`, `cell8_gpu.py`, `cell8.py`, `noise8.py`, `cell4.py`, `cell4_gpu.py`, `table_sizes.json` or `rows\choice8_*.json`: their SHA-256 stand in the row files, the notes and the result file.
