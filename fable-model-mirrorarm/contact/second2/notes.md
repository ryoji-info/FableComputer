# Notes: second code, second part of the contact test (rows with noise)

Subagent "second2" (Claude Opus 5.6), 23 December 2026. Newest last. The report is REPORT.md.

- 12:01 started. Read in full: PLAN.md, common/plan_values.json, common/result_schema.md, this morning's second\ REPORT.md, NOTES.md,
  contact_second.py, contact_fast.py, drive_rows.py, runs.py, tables.py, table_example.json, t8_whole_plan.py, timing.py;
  the package's recount.py, control/source_rows.py, control/second_rows.py, phase/code/r3core.py, p6core.py, r3_read.py;
  Part VI's text: Sections 6, 7, Appendices A to D. common/with_gpu.py, common/noise_sizes.py.
- Not opened: first2, recount_first, recount_second, ref2. (At 12:07 I listed the running Python processes with their command lines, to see who holds the card.
  So I saw the names of a few scripts of the other subagents, nothing else of them.)
- 12:03 copies of contact_second.py and contact_fast.py, byte for byte (SHA-256 e1e2a443..., 2e65173c...). Additions only outside them: engine2.py watches the smallest
  density after every step (this morning's test looked at the density at the end of a run only).
- 12:05 eig2.py: growth rates with J = 0.123. With a contact of 20 ohm um and more every state dies out (slowest: 20 ohm um, level -0.20, to 1 % in 0.71 slots); without a contact levels 0
  and -0.20 grow. So six slots, as this morning, are enough for the small clock.
- 12:06 two jobs of mine were waiting for the card at the same moment (held states, small clock). I stopped the second one while it waited (my own processes 29536 and 26952), so that
  only one job of mine is in the queue. Since then all jobs go one after the other.
- 12:09 regression passed: 24 held rows of this morning (N and D; 0 and 57.2 ohm um; one R and the exponent 0.5) on the card: reference step 0.0 difference (bit for bit), faster step 1.9e-10.
- 12:09 drive2.py check passed (logs/drive2_check.log).
- 12:13 t_law.py passed (logs/t_law.log): the contact that follows the density moves in the same update as h_s, K and m K at x = 0, during the whole edge, in both engines.
- 12:14 t_book.py passed (logs/t_book.log): the driver with made-up rows for the whole plan, failing rows, step 4b, no admissible clock; second read (read_again.py) agrees. Rows removed.
- 12:14 held2 done: 286 rows, none failed.
- 12:15 read review\FINDINGS.md (still growing): findings 1, 2 and 4 are errors of this morning's driver with the added sets. drive2.py does not have them: the set's name with the law is in
  every key, the scale is stored as a number, the contact's place comes from contact_index. Findings 3 and 5 are for the first code. Nothing blocks my rows.
- 12:17 started: small2, then the tuning rows (1,134 rows in 2 batches).
- 12:16 held2_second.json complete for the first time: 286 rows, SHA-256 df917da0671a6e456e9e5d00fd145d5cb7f16923c53632754503a5810cd4c22b (tables: logs/tables_held2.md).
- 12:17 t_rows.py cpu started in the background: ten rows of the tuning plan on the processor with the reference engine, to be laid beside the rows of the card.
- 12:24 small2 stopped before its first step: with J = 0.123 the code's own rule for the time step (p6core.dt_for) asks for 1843 steps per half carrier period, the batch had 1751.
  7 s on the card, nothing stored. Changed: small2 and the growth rates for J = 0.123 (eig2.py) now use 1843; eig2 run again (old result: raw/eig2_m1751.json; growth rates differ by at most 1.3e-3,
  sizes by at most 6.7e-5 of their value). small2 is started again after the tuning rows, so that only one job of mine is in the queue. The rows of the sets need 1704, so they keep 1751.
- 12:24 tuning rows started: tune_01 (567 rows).
- 12:38 tune_01 done: 567 rows, none failed, 841 s on the card (1.48 s per row). So 680 rows would hold the card for more than 15 minutes: from the test rows on at most 600 rows per batch (PER in drive2.py).
  For waiting I use Wait-Process on my own process (it returns when the process ends); no loop.
- 12:39 t_rows.py stored: 54 tuning rows without a contact against the package's rows of the same seeds (control/source_rows, density kept): what the noise adds agrees (correlation 0.9965 to 0.9999); the waves differ
  by up to 0.0085, because the drain end and the moment of the state at x = 0 are corrected here (this morning's T1, T2).
- 12:52 tune_02 done: 567 rows, none failed, 838 s on the card. All 1,134 tuning rows are there. rows/choice.json frozen at 12:52:35 (SHA-256 44fe7a99...), before any test row.
- 12:53 read review\FINDINGS.md again; its last line is REVIEW COMPLETE (SHA-256 ef1c5e7b..., state 12:42). For drive2.py: finding 1 (law not in the name, seeds without the law), 2 (Rlaw not passed on), 3 (0.5 and 0.25
  under one name), 5 (no place for 65) do not occur: names, seeds, Rlaw, scale and contact_index are in the driver since its first version, before any row was run; the waves of the sets with a law show the law
  (N, 65 ohm um, 0.140: sizes 0.2335 and 0.2355 as in the held states; with one R they would be 0.2443 and 0.2199). Finding 4 (incomplete sets are read without a word): drive2.py leaves out a set with a missing
  clock, stops "choose" if any set is incomplete, and reads a test only if all its pairs are there. Finding 7 (a clock whose rows failed as "best one anyway"): excluded. 6 and 8 are for the first code.
  Nothing blocks the test rows.
- 13:04 small2 done: 24 rows, 1843 steps per half carrier period, 358 s on the card. small2_second.json complete for the first time at 13:04:38, SHA-256 86d4e943bbebf974b7d08a198bc9a6333085ebcc9cbb14389ad510984cc04cd9
  (tables: logs/tables_small2.md). All 12 states with J = 0.123 are steady.
- 13:04 the chain "test rows, then step 4b" waits for the card (test rows in 6 batches of about 555 rows).
- 13:11 test_01 has the card. 13:22 t_rows.py cpu done (ten rows with noise on the processor with the reference engine, 3,880 s); compared with the card's rows: logs/t_rows_compare.log.
- 13:22 t_rows.py compare passed: ten rows with noise, processor with the reference engine against the card: drain wave within 8.5e-9.
- 13:24 test_01, 13:43 test_02, 14:02 test_03 done (554 + 555 + 555 rows, none failed). The first code's jobs come in between.
- 14:21 test_04, 14:39 test_05, 14:57 test_06 done (554 + 555 + 555 rows). All 3,328 test rows are there, none failed. The chain goes on with step 4b for the sets with a wrong output at the plain noise size.
- 15:14 less_01, 15:30 less_02, 15:41 less_03 done (426 + 427 + 427 rows, none failed). Step 4b is complete: five sets, half and a quarter of the noise size, no wrong output in 1,024 slots each. This was the last job on the card.
- 15:41 read review\FINDINGS.md again before the final tables: not changed since 12:42 (same SHA-256 ef1c5e7b...). Nothing to repair.
- 15:41:56 result_second.json complete (14 sets, with step 4b), SHA-256 7019c407c9f8e46525dbce2e28244751561d33f747aebc618d6b3f28b926ceea. Second read (read_again.py): 1,960 numbers, no difference.
  Since then drive2.py read is not run again, because the file carries its time of writing.
- 15:42 check_schema.py: the three result files have the layout of result_schema.md, with every set, clock and test of the plan; 5,742 rows, none failed; smallest density 0.261, largest fluid speed 0.694 (both N, 20 ohm um, 0.400).
- 15:43 to 15:45 drive2.py check and t_book.py run once more with the final driver: passed (logs/drive2_check_final.log, logs/t_book_final.log). REPORT.md put together at 15:45 and read through once.
- After that the package compared a last time (logs/check_package.log).
