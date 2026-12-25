# Notes of the reference subagent, second part (contact test, step 1 towards Part VII)

Working notes, newest at the end. The account for the reader is REPORT.md. Times are the clock of this PC, 23 December 2026.

- 12:02 Start. Folder ref2 was empty. Read: PLAN.md in full, plan_values.json, result_schema.md, noise_sizes.py/.json, ref/REPORT.md and notes.md, all programs of ref that I need,
  physics/REPORT.md, p1_bits.py, p4_noise.py, p1_bits_kin.py, p1_bits_kin2.py with their outputs.
- I do NOT open first2, second2, recount_first, recount_second (my predictions must not know the counts).
- First idea for R4, from reading only: the physics line feeds the clock as a voltage at x = 0 only. Part VI's clock acts through the top gate on the whole cell (h_ref moves everywhere by the same swing).
  Both put the same quantity m K a at the source end, but Part VI's cell has more sources where m K jumps (at the edge of the bit gate and at the two ends of the gap). To be tested one change at a time.
- Plan of work: R1 (own program, no import from lin_cell), copies of the programs and their check, R2 in the background (processor, 2 threads), R4 with R3 beside it, R5, R6.
- 12:05 R1 done: common/noise_sizes.json is right (own program noise_check.py, two ways; largest distance 0.02 %). Written into noise_check.md.
- 12:07 Copy of lin_cell.py repeats 135 answers of lin_ref.json (largest distance 1e-16). copies_check.py held runs beside held2.py N 200.
- 12:09 lin_swing.py: the linear cell with a free profile w(x) of the clock's swing. Its uniform profile gives lin_cell.py's answer (4e-12) and its 'end' profile gives lin_cell.py's answer to a density asked for at the source end.
- 12:10 r4_chain.py (r4_chain.log, r4_chain.json): the cause is WHERE THE CLOCK ACTS. In the simpler line D(a=0.5)/D(0) at 57.2 is 0.97. Taking off the gate's own swing at the read end leaves D unchanged
  (it changes sizes and angle: 10.5 to 3.2 degrees). Adding the clock's force at the edge of the bit gate (b0) alone: 1.31. At the drain end of the gap alone: 0.94. Both: 1.32. The rest (10-nm edge, viscous stress) gives 1.38.
  Going back from the cell: clock at the source end only: 0.92 at 57.2, 0.62 at 150 (cell: 1.38, 1.45).
- 12:12 copies_check.py held: the first five cases of held_ref.json (N, density and pressure form) repeat to 3e-13 or better.
- 12:14 RULE 5 BROKEN FOR ABOUT FOUR MINUTES (12:10:33 to 12:14): r3_tables.py was started as a light job in the foreground, took longer than two minutes and went on in the background, so three processor jobs of mine
  ran at once (copies_check, held2, r3_tables). Stopped by me (my own processes 5752 and 26712). The program is split: r3_tables.py (light) and r3_drift.py (thresholds, waits for a free place).
- 12:14 r3_tables.py done (r3_tables.log, .json, .md). With one gate voltage taken as a force (no force at the edge of the bit gate, 4/3 in the gap) the wave for unequal bits with one R is only 0.83, 0.64, 0.50, 0.42 of
  Part VI's at 57.2, 100, 150, 200 ohm um without drift. So the way the clock enters matters as much as the contact's law.
- 12:15 phys\ = copies of seven programs of the physics check (unchanged). kin_gate.py = its kinetic cell with a potential of the top gate added.
- 12:17 third_fast.py (my copy): option langevin["common"] added (rows of different states get the same random numbers). The held part is not touched. clock_noise2.py and clock_noise2_sum.py written, not run yet.
- 12:18 In a list of running programs I saw the names of programs of the other subagents (command lines), nothing of their contents or results. I will not list command lines again.
- 12:19 held2.py N 200 done (held2_N_200.json, 154 rows, 775 s). D 200 started.
- 12:20 r4_geometry.py (simpler line, other geometries) and r4_swing_drift.py (cell, all forms of the clock, both designs) done. The gap, the drain-side gate and the length of the shifted stretch change the sizes; only the feed
  changes the sign of the effect of the contact's law.
- 12:23 copies_check.py held done: nine stored states of held_ref.json (both designs, forms density, pressure, R_rest) repeated within 3e-13, most within 6e-16. The speed taken in the cells over the read slot
  (as Part VI takes it) is up to 0.012 lower than the stored speed (faces, whole run) where the cell has no contact, and within 0.003 elsewhere.
- copies_check_noise.py (a short test of the changed copy) took longer than two minutes on the loaded PC and went on in the background; two jobs run (this and held2 D 200).
- 12:24 r4_second.py: gate-fed against source-fed clock with my second linear program (noise_check.py, no common code): same numbers, single answers within 7e-9.
- 12:24 r4_step.py: in the model the 10-nm density step costs as much as a series impedance of 4.6-2.4i (bit 0) and 9.0-4.7i (bit 1) ohm um (viscous stress inside the step; grows as 1/width). This is most of the difference
  between sharp steps and the smooth step without a contact (D 3.70, 2.70 with that impedance, 2.49 in the cell); with a contact it explains the difference only in part.
- 12:27 copies_check_noise.py done: the changed copy of third_fast.py gives the numbers of ref/third_fast.py bit for bit (random forces and source noise); with the new option two states get the same noise.
- third_swing.py, held_swing.py written: held states with the clock as ONE VOLTAGE on the top gate (beyond the brief, to see whether the linear tables of R3(b) hold with a strong clock). Run only if a place is free.
- SETTLE in third.py is 150, not 120: start time of clock_noise2.py corrected before its first run (142).
- 12:29 kin_gate.py test (kin_gate_test.log, 90 s): (1) the lead-fed answer is that of p1_bits_kin.py to 6e-16; (2) one constant gate potential acts exactly like the lead (3e-13); (3) grid converged to five digits;
  (4) with very frequent collisions and no contact the kinetic cell follows the line, sizes 0.97 (bit 0) and 0.89 (bit 1), for every feed the same as the physics check found for the lead; (5) with a perfect contact in that limit
  the answers agree within 3 %, D within 9 % (all feeds). Main run started.
- 12:28 package check (package_check.py): 601 files, none changed, none missing, none new.
- Part VI, Section 5.2, says itself that the two feeds differ by "a force where the stiffness changes" and by the swing taken off at the drain, and that the agreement is a property of the model's source end. With a contact that
  source end is gone, so the agreement goes too.
- 12:32 kin_gate.py run, first results: the kinetic cell AGREES with the three programs when the clock acts where Part VI has it. Wave for unequal bits over its value with one R, a = 0.26 / 0.5: clock through the gate 1.08 / 1.37 at 80,
  1.06 / 1.38 at 100, 1.01 at 150 ohm um; clock at the lead (the physics check's feed) 0.83 / 1.07, 0.73 / 1.00, 0.53. So the difference is the feed, not fluid against kinetic.
- With one voltage on the top gate the kinetic cell has 0.77, 0.69, 0.54 of Part VI's wave for unequal bits at 80, 100, 150 (one R for both bits).
- 12:34 kin_gate.py run done (268 s; kin_gate.log, kin_gate.json). At 150: clock through the gate 1.01 (a = 0.26) and 1.34 (a = 0.5); cell 1.02 and 1.45; clock at the lead 0.53 and 0.86. At 200: 0.98 and 1.29; lead 0.41 and 0.77.
- 12:35 r3_drift.py done (r3_drift.log, .json, .md). J = 0.123: the gain of a level shrinks with the contact (level 0: 6.0, 1.75, 1.33, 0.18 dB at 20, 57.2, 65, 100), but the wave for UNEQUAL bits gains 14.3, 8.8, 8.0, 5.2 dB.
  At 65 and level +0.40 my program lost the free wave at J = 0.34 (rate -0.55), so 'no threshold' there is inferred from 57.2, where this morning's search found none.
- 12:35 held2.py ND 400 published started.
- 12:35 held2.py D 200 done (935 s, 2214 steps per period) -> held2_D_200.json. r3_more_drift.py done (light; wave for unequal bits against the drift, both forms of the clock).
- 12:36 clock_noise2.py thermal 16 25 started (22 states: two more than the brief, N 65 law 0.5 / 0.400 and D 65 law 0.5 / 0.260, with its clock-off partner). Running now: held2 ND 400 and this one.
- 12:36 kin_gate_tables.py -> kin_gate_tables.md/.json. First version of it had an error (the cell with the clock at the source end was read without adding the swing at the drain, so its ratios came out as 0.85 / 0.87 at 150 instead
  of 0.43 / 0.62); corrected at once, now with a check against r4_chain.py B1 and A5 at four contacts. No other file was made from the wrong version.
- 12:43 CORRECTION of R4 while writing the report. The gap begins at the edge of the bit gate, so the clock's push there is not of opposite sign for the two bits: +0.143 (bit 0) and +0.259 (bit 1) in units of the push at the source end
  at density 1; and with one gate voltage it is not zero but 1/3 for both. The numbers of all runs stay as they are; only my words were wrong (first version of REPORT.md, 12:28; corrected 12:45).
- 12:45 r4_pushes.py (r4_pushes.log, .json), one change at a time on the pushes: (a) push at the edge made equal for both bits: the cell falls back to the simpler line's result (0.83 / 0.94 at 57.2, 0.44 / 0.65 at 150);
  (b) clock on the source contact with the same VOLTAGE for both bits instead of the same swing of the density: the law raises the wave for unequal bits there, too (cell 1.21 / 1.66 at 57.2; kinetic cell 1.30 / 1.99 at 100).
  So the physics check's falling factor (0.53 at 150 for a = 0.26) needs a clock voltage that differs from bit to bit (1.050 to 0.935) and no push at the edge. All other forms give 1.0 or more for a = 0.26 and 1.3 to 3 for a = 0.5.
- 12:40 r3_threshold65.py: free wave at 65 ohm um, level +0.40, followed to J = 0.343 (0.80 of the Fermi velocity): rate -0.555, frequency 0.36 THz and falling quickly; then lost.
- 12:48 held2.py ND 400 published done (808 s, 3827 steps per period). R2 complete: 298 rows, none failed. held2_ref.json complete for the first time at 12:49:00, SHA-256 7ba1163133d4531203bfa43bc1bc260e912a92aa52058d37b1456e3442e505ee.
- 12:48 clock_noise2.py source 16 started (beside the thermal run).
- 12:49 predictions.py: N without a contact at 0.120 exists on 400 cells only; the program now takes that state from there.
- 12:50 r3_drift.md, one entry reworded by hand (65 ohm um, level +0.40: 'none found up to 0.80 of the Fermi velocity' instead of 'no threshold below the Fermi velocity'), after r3_threshold65.py.
- report_text.md, report_tables.py, report_parts.py: the final report is put together by program from the text and the generated tables.
- 12:57 clock_noise2.py thermal 16 25 done (1312 s, 1196 steps per period, 22 states x 2 bits x 16 copies, no copy lost). Thermal noise on over off between 1.00 and 1.035.
- 12:58 held_swing.py N started in the free place (beside clock_noise2 source).
- 13:06 held_swing.py N done (497 s; held_swing_N.json/.log; beyond the brief). One gate voltage over Part VI's clock, wave for unequal bits at the clock 0.400, one R: 0.85, 0.82, 0.65, 0.49, 0.41 at 57.2, 65, 100, 150, 200 ohm um
  (linear: 0.83, 0.79, 0.64, 0.50, 0.42); a = 0.5: 0.92, 0.92, 0.90, 0.86, 0.82 (linear 0.98, 0.97, 0.93, 0.88, 0.83). So the linear table of R3 (b) holds with a strong clock within 6 %.
- 13:06 held_swing.py D started in the free place.
- 13:12 clock_noise2.py source 16 done (1381 s, no copy lost). clock_noise2_seeds.py: with the clock off the run follows the linear cell for the same seeds phasor by phasor (factor 1.002 to 1.014, rest 0.1 to 1.2 %). clock_noise2_blocks.py: one block of 32
  seeds scatters by 2.0 %; my block lies 1.5 to 2.5 of these above the mean, in the same direction in every state (common seeds). That explains why the clock-off values are 4 to 7 % above the linear mean.
- 13:15 clock_noise2_sum.py -> clock_noise2.json complete for the first time at 13:15:38, SHA-256 3fef5c4259963a09abd439fa0239c233f34198653722599ad4e6d56b9292acae.
- 13:15 held_swing.py D done (510 s): one gate voltage over Part VI's clock with drift at 0.320, one R: 0.95, 0.91, 0.75, 0.62, 0.52; a = 0.5: 1.00, 0.99, 0.95, 0.92, 0.89 (linear 0.88, 0.85, 0.74, 0.61, 0.50 and 0.98, 0.98, 0.98, 0.95, 0.91).
- 13:15:44 predictions.json complete for the first time, SHA-256 c15306915d69f85f8f6ea07fbaa363c9a8da90439c9029ca11af20554fcab3d0. No count of the two codes was known to me. A second version with one more column (d 10 % smaller) follows.
- 13:16:27 predictions.json, second version (one added estimate: d 10 % smaller), SHA-256 bbbeecf8513f56f603f2261c62ab42d4535ede87ead29db567f15a61e5480c5d. predictions_test.py: the formula repeats the chance of a wrong SUM from pairs of the noisy phasors of R5 where errors are frequent enough.
- 13:18 clock_noise2_blocks2.py: 160 other blocks of 32 seeds, linear cell: mean 2.5053 +- 0.0043 (exact mean 2.5012), so the linear value is right and my block is a chance.
- 13:19 predictions_voltage.py (beyond the brief): with one voltage on the top gate N 150 / 0.400 would have about 212 wrong SUMs in 1,024 slots instead of 21; N 65 with a = 0.5 none in both forms.
- 13:20 held_swing_test.py: at the clock 0.020 N +1.1 to +3.5 % against the linear solution, D -12.6 to +2.4 % (worst where the wave is smallest, 100 cells).
- 13:23:29 package check: 601 files, none changed, none missing, none new. REPORT.md, final version, 13:23.
- No job of mine is running. No count of the two codes was seen at any time.
