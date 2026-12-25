# Notes of the recount of the second code's rows with noise

Started 2026-12-23 15:47 JST. Folder written to: this one only.

## What I have read before my own reader was written
- PLAN.md in full, common/plan_values.json, common/result_schema.md.
- second2/ROWS.md (the brief says to start with it). It already names the driver's chosen clocks and read ends and says for which
  sets step 4b was run. I saw these before my own choice. My program does not use them.
- Part VI's text: Sections 2, 3, 4.1 to 4.6, 5.4 to 7.9, Appendices A, B, C, D (first part), E.
- List of function names of second2/drive2.py (not the reading functions themselves).

## What I keep closed until step 3
result_second.json, REPORT.md, report_text.md, text_tests.md, notes.md, first_complete.json, logs/, read_again.py, tables2.py, peek.py,
compare_part6.py, expect.py, drive2.py from line 219 on, rows/choice.json (the frozen axes; it is needed for step 4),
and recount/recount.py of the package.

## 15:52 JST: step 2 done
- reader.py written from Appendix C, Section 6.1 and 6.2. test_reader.py: 15 tests on made-up phasors, all passed (one of them a second,
  slot-by-slot version of the rules; counts equal, other numbers within 2e-15).
- test_against_part6.py: reader.py on the package's stored rows of the second code; 193 numbers printed in Part VI compared, 0 differ;
  the six wrong slots of Table B5 (final design, second code) found at the same places.
- recount.py: 5742 rows, 11 files, 14 sets. recount_second.json 7fc49618..., 15:51:52.
- My definitions where Appendix C gives none (sizes, angle, wave for unequal bits), decided before step 3: means over the counted slots of the
  noise-free pair, both arms (caption of Table 5). size = mean of |Z| of all counted slots with that bit; angle = phase of the mean Z of bit 1
  against the mean Z of bit 0; wave for unequal bits = mean of |Z_A - Z_B| over the slots with a != b. Other forms are in the details file.
- Note "at the end of the list" for D without a contact: the list has one clock only, so the plan's words hold by themselves.

## 15:55 JST: step 3 done
- result_second.json opened first at 15:52:32 (SHA-256 7019c407...). compare.py: 782 whole numbers, 77 truth values or null: all equal.
  1321 other numbers: margins, thresholds, F, lowest right, speeds, noise sizes equal within 4e-15.
- Differences: (a) sizes, angle, wave for unequal bits: the driver takes the mean phasor of arm B only, as control/run_control.py (Table 5) and
  control/source_rows.py of the package do; mine is the mean over both arms. My program with the driver's way gives the driver's numbers exactly.
  Largest: size 0.0005, angle 0.026 deg, wave 0.00037 (0.20 %). (b) slowest wave: 2.2e-7 (rounded constants of Table A2 in mine).
  (c) note at D without a contact: mine "at the end of the list", driver "" (its rule needs more than one clock in the list). (d) wording of why_not.
- compare_details.py: axes, thresholds, spreads, choice.json, 2892 wrong decisions in 38 batches: all the same.
- Opened now: drive2.py in full, recount/recount.py, control/run_control.py, control/source_rows.py.

## 15:57 JST: step 4, rows checked
- check_rows.py: 25 tests, 0 failed (log check_rows.log, check_rows.json). First run stopped at an assertion of mine that used the rounded time unit
  0.24735 for the slot; the rows have the slot of Part VI's own rows. In the second run the held states of 57.2 and 0 ohm um were mixed with other
  forms of the source end that the morning's file also holds; corrected (only variant "main"), test passed before and after.
- check_held.py: slot 2 of arm A without noise (bits 0,0,0 so far) = held state of bit 0 from other jobs and the other engine: 62 rows, largest
  difference 5.9e-11; nearest other contact at least 3.5e-3 away. Speeds over slots 0 to 2 equal to 7e-13.

## 16:03 JST: extra checks and the report
- beside.py: smaller F at the five read ends, speed at x = 0 against the cells, rows over 0.386 and 0.429, the test rows read at the other close read end
  (N_57.2 would have 1 wrong SUM there). expected.py: wrong outputs expected from the spread; N_57.2 0.22, D_57.2 0.57, D_65_law0.5 0.78 in 1,024 slots,
  0 counted. normal.py: the noise is normal out to four spreads.
- check_package.py, first run 15:58:35: 601 files, unchanged. To be repeated after rerun.py has ended.
- rerun.py started 15:57:58 in the background: 13 noisy rows, three slots, processor, reference engine of the morning.
- make_tables.py, make_report.py, report_text.md: the report is put together from the stored files.

## 16:05 JST: re-run and package
- rerun.py ended 16:04:57, exit code 0: 13 noisy rows (one from each of the 12 sets with test rows, one tuning row of N_57.2_ruleA), slots 0 to 2, on the processor:
  largest difference of a phasor 4.8e-11, of the largest speed of a slot 2.5e-12. Passed (limit 1e-6). Log rerun.log.
- check_package.py again after it: 601 files, 0 missing, 0 new, 0 changed, no __pycache__.
- Next: make_tables.py, make_report.py, then the final answer.

## 16:05:41 JST: end
- REPORT.md final. All 14 sets confirmed. recount_second.json still 7fc49618... Package unchanged at 16:05:06, nothing of mine read it afterwards.
