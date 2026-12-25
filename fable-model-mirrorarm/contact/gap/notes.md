# Notes of the subagent "gap" (numbers for a correction of Part VI's published text)

Started 23 December 2026, 12:43 JST. Model of this subagent: Claude Opus 5.6.

## Read so far
- PLAN.md (whole), common/plan_values.json, common/result_schema.md, RESULT_PART1.md
- first/report_text.md, contact_first.py, t2_no_contact.py + log; second/report_template.md, contact_second.py, t2_read.py
- ref/REPORT_src.md, report_words.json, held_0120.md, held_tables.md (part)
- part6.md in full (989 lines)
- package: MODEL.md, control/README.md, source_forms.py, source_closure.py, source_rows.py, source_third.py

## Places of part6.md that speak about the source end, the gap or the number of conditions (first list, by reading)
25 (abstract), 67/69 (figure 1, only says what is imposed), 75, 179, 209, 374, 435-450 (6.11), 515, 517, 524, 530, 532, 564, 589, 619, 621, 624, 639/643,
668, 670-674, 727, 740, 843-856 (B9), 858-869 (B10), 937, 939, 941, 943, 954; MODEL.md lines 39, 40, 111, 149; control/README.md 41-58

## Plan of work
1. read the two codes and the public note on Part V's source end
2. write gap_first.py and gap_second.py: switches for every correction, one by one, in any order
3. held states: N at 0.140 and 0.120, D at 0.060, both bits, 99 / 199 (first) and 240 / 480 (second) cells
4. shares of each cause, whatever the order (mean over all orders)
5. threshold and small-signal gain at 0.5 and 0.7 of the threshold, level 0
6. table of the places, REPORT.md, gap.json

## Log
- 12:52 gap_second.py written (switches place, number, drain, time for the second code). test_ghost.py, 120 cells, one slot: all switches as published give the package's
  engine to 3.3e-15. First sight (120 cells, first slot, N 0.140 bit 0): published 0.4796, speed 0.3062; number alone 0.5155, 0.3804; place alone (ghost cell at 2 H0 - h) 0.4959, 0.3370.
  So the number alone does nearly all of the change, the place alone about half: the two are not independent. Both orders must be shown.
- look_stored.py: this morning's second/raw/t2_240.json has "both_end | published | start" (place alone, engine of contact_second.py): N 0.5007, 0.5530, unequal 0.2805, speed 0.3462.
- Published finer grids (control/speed_place_*.log): N bit 0, first code 399 cells 0.5125, second 480 cells 0.4779: 7.2 %. The published gap does not shrink with the grid.
- 12:58 started raw_second_ghost_240 and raw_second_x0_240 (processor, background).
- 13:06 test_first.py (first code, 99 cells, one slot, two states, one thread, 227 s): all switches as published give the package's own class to 3.9e-16. PASS. No row died in any of
  the 12 variants. First sight (N bit 0): published 0.51449 / 0.37141; stress exactly zero at all times 0.50418 / 0.36241; number alone 0.51847 / 0.38934 (+ zero 0.51857 / 0.38882);
  mirror alone 0.51220 / 0.36982.
- 13:01 written: gap_small.py (threshold, small signal), gap_more.py (ghost_pressure, section8_second, section8_first), analyse.py (tables, shares), places.py (sentences of the texts).
- 480 cells with the density at x = 0 took 426 s on the graphics card this morning (second/raw/t2_480.json): more than 3 minutes, so my 480-cell rows run on the processor.
- 13:10:47 raw_second_ghost_240.json complete; 13:17:34 raw_first_99.json; 13:18:02 raw_second_x0_240.json. Hashes in hashes.txt. regress.py: 17 comparisons with stored rows, all equal to 1.8e-15.
- FIRST RESULT (99 and 240 cells; first minus second code, wave of bit 0 / largest speed, control 0.140; unequal bits, final design):
  published +7.40 % / +20.8 % / +6.6 %;  place of the density alone +2.8 / +7.4 / +3.8;  the same two conditions exactly at x = 0 in both codes +0.70 / +4.7 / +2.6;
  all corrections but the number +0.45 / +4.1 / +1.3;  number alone in both codes +0.56 / +1.5 / +1.8;  all but the place +0.17 / +0.5 / +0.4;  all +0.20 / +0.15 / +0.9.
  So the expectation of the brief ("the place explains most, not the number") is NOT confirmed for this cell. Each of the two ways alone closes most of the gap; the share of each hangs on the order.
  Averaged over all orders: number 48 %, place 30 % (wave, control, bit 0); 56 % and 31 % (speed); 39 % and 19 % (unequal bits, final design).
- New cause Z found while testing: the first code's mirror keeps the stress at x = 0 only small. Set exactly to zero at all times the first code gives 0.5042 / 0.3624 instead of 0.5145 / 0.3717.
- The rows with the share 2.0 (condition K h^2/2 - 2 P = K H0^2/2 while fluid flows out) give the published values of the final design to 1 %, but not those of the control
  (0.4983 against 0.4790). So the short explanation "the published step counts the stress twice" is only partly supported. Do not use it as an explanation without this remark.
- Part V's public note (source_end/README.md, lines 28 to 38) tested the place first and the number after it. The order "number first" is not there. Its sentence "not from the number" rests on one order.
- 13:17 started raw_first_199, 13:19 started raw_second_ghost_480.
- 13:29:44 raw_first_199.json, 13:34:09 small_second_240.json, 13:36:02 raw_second_ghost_480.json complete. regress.py now 25 comparisons, all equal to 1.8e-15 (published rows on
  199 and 480 cells against control/speed_place_*.json as well).
- FINER GRIDS (199 and 480 cells): published gap +7.4 % / +20.9 % / +5.0 % (wave and speed of bit 0 in the control, unequal bits in the final design). Number alone in both codes leaves
  +0.4 / +0.9 / +0.7 %; every end right +0.2 / +0.2 / +0.3 %. So the published gap does not shrink with the grid, the rest does.
- The effect of the first code's "nearly zero" stress does not shrink either: 0.5145 -> 0.5042 on 99 cells, 0.5132 -> 0.5028 on 199 (-2.0 % both). With the right number it is gone (0.5168 / 0.5165).
- G3, second code (linear, 240 cells): threshold published 0.119222, place alone 0.119316, drain alone 0.118976, all ends 0.119034; linear reference of this morning 0.118990.
  Gain at 0.7 (two conditions also without drift): 10.85 -> 11.01 dB.
- 13:36 x0 480 cut to 27 rows (all four "two" variants for the control at 0.140 and the final design; the main steps for the clock 0.120).
- 13:38 queued: second_time 240, section8_second, section8_first; and ghost_pressure 480, third program 100/200/400. Never more than two of my jobs at once.
- part6.md line 460 (named in the brief) speaks about the tolerance of the length, not about the ends.
- 13:40 to 13:50 written: places_table.py (the table of places as data; check_quotes.py finds every quotation of it in the text on the line named), ranges.py (-> ranges.json), report_body.md + make_report.py
  (-> REPORT.md; tables are put in by the program), gap_json.py (-> gap.json), gap_table2.py (held states of the ten grid points of Table 2 and of the weaker clocks of Table 5).
- 13:44:49 small_first_99.json complete. First code: threshold 0.11950 as published, 0.11940 with the stress exactly zero (-0.08 %). Published answers and gains repeated (5.2635, 11.125, 18.534; 6.50 and 10.93 dB).
  Density kept at J = 0: answer 5.340 instead of 5.263, so the gain is 6.42 and 10.91 dB with every end right; pressure kept 6.55 and 11.03 dB. With drift the number changes nothing (same digits).
- The effects of the second code's drain place and of the first code's mirror halve when the grid is made twice as fine (final design, unequal bits: +0.73 -> +0.34 % and -0.73 -> -0.36 %). So they are errors of first order in the
  grid spacing. The effect of the place in the ghost cell does not shrink while one condition is too many (N bit 0: +3.6 % on 240 and 480 cells with the mirrored ghost cell).
- 13:49 queued behind my two running chains: gap_table2.py second 240; gap_table2.py first 99; gap_small.py grids.- 13:50:21 small_second_time_240.json, 13:58:46 raw_second_x0_480.json, 14:09:46 raw_second_ghostp_480.json, 14:10:45 section8_second.json complete (hashes in hashes.txt). regress.py: 26 comparisons, all equal.
- SECTION 8, second code, every end right: the shift in the following cell at amplitude 0.20 and 0.3 of the threshold is again 0.126, but the largest speed is 0.423 with the pressure kept (published 0.385, ceiling 0.429) and
  0.459 with the density kept, over the ceiling. With the density kept the amplitude 0.20 is over the ceiling at every bias. Largest usable shift of the published list of amplitudes then: 0.071 (0.10 at 0.5).
  Two rows failed (bias 0.7, amplitude 0.20, both choices: not a number); published this case is over the ceiling as well (0.517).
  Own cell: 0.0167 and 0.0353 instead of 0.0156 and 0.0335 (second code), which is what the first code gives (0.0166, 0.0351).
- The published own-cell rows run again give 0.01567 and 0.03368, stored 0.01556 and 0.03352 (0.7 and 0.5 % more). Reason, from reading r2_q9.py (inferred): the stored mean runs over 28,032 steps, 16 more than 8 carrier periods;
  mine over exactly 4 periods. The stored largest speeds there are from the last 16 periods, mine from the whole run (with the start).
- 14:11 queued: gap_more.py section8_more (amplitudes 0.14 to 0.21), then gap_table2.py first and second. The run "grids" was taken out of the queue.
- 14:39:28 raw_third_400.json complete; regress.py now 35 comparisons, all equal (third program: difference 0). New for the clock 0.120: with both conditions at all times bit 0 gives 0.44, 0.18, 0.34 on 100, 200, 400 cells, so no settled answer there either; with the right number at most 0.6 % between 200 and 400 cells.
- 14:41 started gap_fig4.py first 99 and second 240 (held states behind line 397 and Figure 4, and the alternative design); queued behind gap_table2.py second: gap_more.py section8_small (amplitudes 0.02 and 0.05 of Figure 12).

## 14:41 to the end

- 14:43:29 raw_fig4_first_99.json, 14:44:48 raw_table2_second_240.json, 14:57:19 raw_fig4_second_240.json, 14:57:56 section8_small.json complete. All hashed (hashes.txt, 22 files).
- The hash of raw_fig4_second_240.json was first taken at 14:48:09 from the half-finished file. That line was removed from hashes.txt and the file hashed again when it was complete.
- ranges.py stopped on variants of the clock 0.120 that do not exist on 480 cells. It skips them now. The values on 99 and 240 cells did not change.
- All reading scripts run again on the complete data. regress.py: 35 comparisons equal. Hashes of the 22 data files unchanged. Table 5's printed means met within 0.0012 (held states against means over slots).
- Phases of Table B9's four states with every end right: at most 0.52 degrees (density kept), 0.30 (pressure kept). The proposal says "within 0.6 degrees".
- REPORT.md and gap.json built. The draft REPORT_draft.md (my own file) was deleted.
- check_package.py at the end: 601 files, none missing, new or changed.
- End: 15:03 JST. No process of mine is running.
