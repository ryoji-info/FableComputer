# Notes of the recount of the first code's rows with noise

Started 23 December 2026, 15:22 JST (local clock of the PC). Subagent "recount first".

## Rules kept in mind
- Own reader from the text of Appendix C. Not opened before step 3: first2/result_first.json, first2/REPORT.md,
  and also (my own choice, because they hold counts of the driver): result.log, tune.log, test.log, quarter.log,
  choice.json, draft_result.json, draft_report.md, tails.log, expected.log, reread.log, report_*.md, report_*.json,
  notes.md of first2, and every reading script of first2 (rows2_first.py is the code that wrote the rows: read only
  its part that writes, if the layout needs it).
- No graphics processor. No git. No network.

## Log
- 15:22 PLAN.md, plan_values.json, result_schema.md, first2/ROWS.md read in full.
- What ROWS.md itself already shows before my own reading: the clock of the test rows of each set, and for which sets
  step 4b (kind "quarter") was run. So my choice of the clock is not blind to the driver's choice. The counts are.
- 15:22 Appendix C, Sections 6.1 to 6.5, 6.9, 6.11, 7.9, Appendix A.6 and Tables B4, B5, B8, B10 of part6.md read.
- `reader.py` written from Appendix C. No reading code of the package or of the driver opened.
- Test 1 (`t1_reader_on_part6.py`): my reader on Part VI's own stored rows of the first code against printed numbers of
  part6.md (Table 5 five clocks, Table B8, Section 6.4 axes, thresholds, margins, F): all agree. This settles one point
  of rule 7 that the text leaves a little open: the spread of SUM is taken of the signed projection (11.96 as printed),
  not of its size (11.97).
- Test 2 (`t2_reader_wrong_slots.py`): Tables B4, B5 (rows with wrong slots, slot by slot with their level) and B10,
  first code, source end "density": 51 compared, 0 differ.
- RULE BREAK (small): test 1 was started once with `Set-Location` in front of the command. The brief says: never "cd" in
  front of a command. All later commands use absolute paths.
- 15:24:54 `m1_recount.py`: recount_first.json written. SHA-256 in REPORT.md.
- 15:25:29 `m2_plain_python.py`: second implementation, plain Python, no import of reader.py: 2000 numbers, no count
  differs, other numbers equal to 1e-14.
- 15:26 to 15:28 checks of the rows, before the driver's result was opened: `r1_check_rows.py` (numbers of rows, seeds,
  sizes, contact, law, bits, levels, bias, jobs, hashes: no problem), `r2_contact_used.py` (noise-free pairs against held
  states of the three programs: contact and law really used), `r3_noise_used.py` (every row has its own noise, size as
  labelled, mean of the noisy rows on the noise-free row).
- Read in between: control/source_rows.py of the package (it says which stored rows are repeated; it also holds a reading
  function, which I saw after my own reading was stored), common/noise_sizes.json, review/FINDINGS.md.
- 15:28:37 step 3 began: first2/result_first.json opened (`s3_look_driver.py`). Hash of my own result checked at 15:28:29, unchanged.
- `c1_compare.py`: 1,129 entries that must be equal, 2,561 others, 29 differences (1 note, 28 late digits of sizes, angle, wave). All counts,
  read ends, clocks, "admissible" and "works" are equal.
- `c2_exact.py`: margins, F, lowest right levels equal to the last bit (618 of 618). The driver reads with the package's recount/recount.py.
- `c3_slots_and_frozen.py`: 2,768 wrong slots the same; choice.json older than the first test job and equal to my axes, thresholds, read ends.
- 15:30 driver's REPORT.md opened, read in full but for lines 316 to 394 (held states, small signal).
- 15:32 package check: 601 files, unchanged. `c4_report_tables.py`: 3,342 printed numbers of the driver's report, 11 differ (the note, two shares on
  a rounding edge, eight expected counts below 1e-15). `c5_tails.py`: the eight come from 1 - phi with 16 digits.
- `r4_noise_from_seed.py`: the noise of every single row predicted from its own seed. Later two more parts: sizes between groups, offset of every
  noisy row from the noise-free row (contact and law of every row). `r5_second_code_seeds.py`: seedbase and seedbase + 1 of the second code.
- `c6_few_wrong.py` (sets with few wrong outputs), `c7_large_values.py` (large noise values), `t3_two_ways.py` (two ways of sizes, angle, wave).
- t1, t2 and m2 run again to keep their output as logs; results as before.
- `w1_report.py` writes REPORT.md; its tables come from the JSON files. First runs of the report text had two wrong statements of mine (rule 9 "for both
  designs", failed rows "kept out of the sums"); corrected before the end.
