# Notes of the review subagent

2026-12-23 12:01 start. Folder empty at the start. Processor only.

- Read PLAN.md (all), result_schema.md, plan_values.json.
- Read first\contact_first.py, rows_first.py, noise_table.py, step2_rest.py.

## Points to follow up (first code)

12:06 t1_waves.py: at |u| <= 0.02 both codes give the same waves to 3e-5; at higher speeds the first code's short formulas drift off (one Newton step / one repetition). Follow up with t6 in real rows.
12:07 t2_noise_seeds.py: noise size = amplitude of the equivalent tone in both codes, rms 0.707 of it, band 0.75 to 1.25 f0, 256 and 64 tones. Rule B sizes reach the right variable. All seeds different (also with the added sets, by the formulas).
12:07 t4_reading.py: both drivers' reading equals my own reading (rules 2 to 9), 968 numbers, 1e-15. Special cases: too fast only in thermal rows, end of list, none admissible, failed row.
12:08 t5_stored_rows.py: rows without a contact = stored rows (618). Name clashes for the added sets found -> FINDINGS 1 to 5.
12:09 t3_same_noise.py (both codes, same noise, switched bits) and t6_exact_waves.py running.
12:16 t6_exact_waves.py done: exact waves change a phasor of the first code by at most 1.3e-4 (0.02 %), speeds not at all. No finding.
12:18 t3_same_noise.py done: both codes agree with the same noise and switched bits (largest phasor difference 0.0059; part added by noise 0.3 to 1.9 %). Also with a contact that follows the density, once Z moves with the bit in the first code.
12:18 t8_incomplete.py: the second driver reads incomplete sets without a word -> FINDING 4; NaN clock can win if none is admissible -> FINDING 7.
12:21 t7 first driver: 7 rows from the table to the phasor equal my own set-up to 6e-16.
12:24 FINDINGS.md rewritten (7 findings and a list of what is right). t7 second driver still running.
12:26 t10: graph path of the first code = plain loop, noise and switched bits, difference 0. t11: slowest waves the same in both codes. t12: one wave enters at outflow, two at inflow, at any speed -> FINDING 8 (sentence in first\REPORT.md:910). t13: package unchanged (601 files). t14: rule B sizes follow from their parts.
12:30 t15: with noise the switch between inflow and outflow goes 275 times in one slot (about 30 zeros of the noise). t16 started: does this to and fro change the numbers (half the time step, dead band, first code)?
12:32 REPORT.md written as a draft; still open: t7 second driver, t16.
12:34 t7 second driver: 7 rows equal my own set-up to 2.9e-11.
12:41 t16: the to and fro of the switch does not change the numbers (at most 0.03 % with a dead band of 1e-4, 0.28 % with half the step).
12:42 package unchanged after the last run (601 files). FINDINGS.md closed with REVIEW COMPLETE. REPORT.md finished.
