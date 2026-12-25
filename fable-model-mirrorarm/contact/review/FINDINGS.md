# Findings of the review (contact in Part VI's two codes, drivers for the rows with noise)

Review subagent, 23 December 2026, started 12:01 JST. Files reviewed: the frozen files in `first\` and `second\`.
I have not opened `first2\` and `second2\`. Findings 1, 2, 3 and 5 are errors that the frozen code makes when the ADDED sets
go through it. Finding 4 concerns every set of the second driver. A copy that is extended already may have solved them.
Check each one there.
The most serious is first. The scripts and logs named here are in `review\`.

In short: I found no error in the contact itself, in the noise, in the switching of the bits or in the reading.
What I found are errors of book-keeping, most of which only the added sets of the plan would run into.
What was checked and is right stands at the end of this file.

State at 12:42: final. All tests of the review are done.

---

## 1. The set "N, 150 ohm um, law 0.26" gets the same row names as the plan's set "N, 150 ohm um"

CODE: both, SEVERITY: blocks the rows, FILE: first\rows_first.py:48 (`name`) and second\drive_rows.py:145 (`key`)

What is wrong. A row is known by design, contact, noise rule and clock (then arm and pair). The contact law is not in the
name. The plan now has two sets at N, 150 ohm um, rule B, with the same clocks: law 0 and law 0.26.
- First driver: both sets get the names `N_R150_B_c0.140_A_t0` and so on. `results()` (lines 176-183) keeps one row per
  name, the one read last. The second set overwrites the first without a word.
- Second driver: the first eight entries of `key` are the same for both sets, and `results()` (line 155) keeps the row read
  last. `run()` stops with "stored under the same name" only if one of the sets is on the disk already. If both are
  started in one call, nothing is said.
- The seeds lack the law too. Without + 40,000,000 e both sets get the same noise.

Input that shows it: `R1.name("N", 150.0, "B", 0.26)` for both sets (t5_stored_rows.log, part 4).

Right behaviour. The law is part of every name and key: tuning rows, the noise-free pair, table of the clocks, choice,
frozen axes, test rows, seeds, and the look-up of the noise size. In the second driver the noise-free pair is kept once per
(design, contact, clock, arm) in the set `nf` (lines 104-110). That set needs the law as well, or the second set gets no
noise-free pair of its own. `test_clocks` (line 232) is keyed by (design, contact) and needs the law too.
The keys "65 law 0.5" and "150 law 0.26" of the plan's table of noise sizes cannot be read by the two frozen tables
(`float()` stops with an error). The same set has the key "65 law 0.5" in `plan_values.json` and "65 law 0.50" in
`noise_sizes.json`; compare the numbers, not the text. The sizes in both files are right (t14_sizes.log).

How checked: read, and run (t5_stored_rows.py).

---

## 2. A contact that follows the density is not carried out in the rows with noise

CODE: both, SEVERITY: blocks the rows (sets with law 0.5 and 0.26 only), FILE: first\contact_first.py:68 and 95; second\drive_rows.py:133

What is wrong.
- First code: the resistance is one number per row, constant in time (`self.Zs`, line 68, used in lines 95 and 206). That was
  enough for held states. In the rows with noise the bit changes from slot to slot, so Z must change with it. A row with
  R_bit0 or R_bit1 as its fixed R is wrong in the slots of the other bit.
- Second code: the engine can do it (`Rlaw`, contact_second.py:93-95), but `batch` does not pass `Rlaw` to `row`. The rows
  would run with a constant R, without a word.

Right behaviour. Z(t) = (R / 169.75) x h_s(0,t)^(-a), with the rest density h_s(0,t) at the same moment as K, m and h_ref of
the end, also during the switching edge. In the first code the argument `m` of `close` is the square root of h_s at node 1 at
the right time level, so in line 95 this is enough:
`z = self.Zs * m ** (-2 * a) / (m * K)`, with a of shape (B, 1). Line 206 needs no change, because q = J there.

How checked: read, and run. With this change made in memory, both codes were run with the same noise and the same switched
bits, 3 slots, 65 ohm um, law 0.5 (t3_same_noise.log). N at the clock 0.26 and D at 0.20: largest difference of a drain phasor
0.0014 and 0.0020 (waves 0.34 to 0.44), the part added by the noise the same within 0.8 % and 0.5 %.

---

## 3. Test rows with half and with a quarter of the noise (step 4b) get one and the same name

CODE: both, SEVERITY: blocks the rows (step 4b only), FILE: first\rows_first.py:126 and 219; second\drive_rows.py:123, 120 and 243

What is wrong. The noise multiple goes into the name with `%d`. For 0.5 and for 0.25 this gives 0. Both noise sizes get the
names `..._n0_3` (first) and the kind `x0` (second), and the one read last replaces the other. The frozen first driver stops
earlier: `int(k)` (line 57) cannot read "0.5" from the table. Whoever changes only that line meets the clash of the names. The
second driver takes the multiples from fixed lists (lines 120 and 243), so 0.5 and 0.25 are never run and never read.

Input that shows it: `"n%d" % 0.5` and `"n%d" % 0.25` both give `n0` (t5_stored_rows.log, part 4; t17_table_keys.log).

Right behaviour. A name that keeps the number (`%g`), or the index w of the plan. Seeds: the test base with m = 1, plus
6,000,000 w. The noise is 0.5 or 0.25 times A_n; the axes, thresholds, read end and clock stay frozen.

How checked: run.

---

## 4. The second driver reads incomplete sets without a word, and can then choose a wrong clock

CODE: second, SEVERITY: changes numbers by more than 1 % (only if rows are missing), FILE: second\drive_rows.py:198-203, 218, 225, 244

What is wrong. `tuning_point` returns None for a clock that has no stored rows, and `choices` leaves it out. `tuning_point` and
`read_test` take as many pairs as they find. `pick` calls a clock "end of the list" if it is the last one that is stored, not
the last one of the plan's list. So `test` or `read` after a tuning run that was stopped goes on with what is there.
The batches are cut by row number (line 166), so a stopped run can leave a clock with a part of its pairs.

Input that shows it (made-up phasors, t8_incomplete.log). The full set chooses the clock 0.40. With the rows of 0.40 missing it
chooses 0.32, says "at the end of the list", and prints no word about the missing clock. With 4 of 8 pairs missing it gives
F from 64 slots. With 24 of 64 test pairs missing it gives counts of 640 slots; only the number of slots shows it.

Right behaviour. Before rule 9: every clock of the list has its noise-free pair and 8 pairs (128 slots). Before the counts: 64
pairs (1,024 slots) per noise size. Otherwise stop. The first driver stops by itself (KeyError).
If `tune` ran to its end without an error, nothing is wrong with its results.

How checked: run.

---

## 5. The contact 65 ohm um has no place in the list that the seeds and the checks use

CODE: both, SEVERITY: blocks the rows (stops with an error, so nothing wrong is stored), FILE: first\rows_first.py:60, 107 and 125; second\drive_rows.py:95

`contact_ohm_um` ends at 200 and does not hold 65. Both drivers stop (assertion, ValueError). The place must come from
`added_2026_12_23.contact_index` (65 has 9). Do not put 65 into the sorted list: every other contact must keep its place, or
its seeds change.

How checked: run (t5_stored_rows.log, part 4).

---

## 6. Number of test pairs of the first code: the default is 20 and 10, and without a contact there are no more

CODE: first, SEVERITY: small, FILE: first\rows_first.py:56-58

- With a contact the added plan wants 64 and 64 pairs. The frozen default is 20 and 10. The table must say
  `"test_pairs": {"1": 64, "2": 64}`.
- Without a contact the plan wants the stored rows with their stored seeds. For the first code the package has only 20, 10, 32
  and 32 pairs (at 1, 2, 3 and 4 times the noise). `plan_values.json` (`test_pairs_both_codes`) says 64 and 64 for both codes;
  the first code cannot meet that at 0 ohm um with stored rows. So `test_pairs_0` must stay as it is. Give the slots as they
  are (320 and 160) and say so. The second code has 64, 64, 32 and 32.

How checked: run (t5_stored_rows.log, parts 2 and 3).

---

## 7. A clock whose rows hold no number can be "the best one anyway"

CODE: second, SEVERITY: small, FILE: second\drive_rows.py:217

If no clock of a set is admissible, `pick` takes the largest min(F_S, F_C) of all clocks. A row that blew up gives F = NaN. Python's
`max` keeps a NaN that stands first in the list. So a blown-up first clock wins (t8_incomplete.log: "chooses 0.14, F nan"). The
result is marked as not admissible, but the test rows would run at the wrong clock.
Right behaviour: leave out clocks with rows that failed, also in this case. The case is unlikely, because the first clock of
the list is the weakest. In the first driver NaN is read as zero, so this does not happen.

How checked: run with made-up phasors.

---

## 8. One sentence of the first report is wrong (text only, no number depends on it)

CODE: first, SEVERITY: small, FILE: first\REPORT.md:910 (the same sentence in first\report_text.md:257)

"Where fluid flows out faster than the waves run [...], no condition at all belongs to the source end. The code keeps one
there." In this model the viscous stress follows with a delay, and then exactly one wave enters the cell at the source end
while fluid flows out, at any speed. While fluid flows in, exactly two enter, at any speed. So the one condition of the code is
right there too. Please do not repeat the sentence in the final tables or in the paper.
What is true: at such speeds the short formula for the speed of that wave is far off (contact_first.py:85; for example 0.447 in
place of 0.088). It does not show in the numbers: with the exact waves a noisy row at 20 ohm um and the clock 0.400, where
fluid flows out at up to 0.69, changes by 0.02 % (t6_exact_waves.log).

How checked: roots of the wave equation for 200,000 states with speeds up to 1.5 (t12_waves_in.log).

---

## Checked and right (nothing to do)

- **The same noise in both codes** (t3_same_noise.log; processor, 3 slots, switched bits, 14 cases with and without noise; contacts 0,
  20, 57.2, 65 with law 0.5, 150 and 200; clocks 0 to 0.40; noise A_n and 2 A_n). Largest difference of any drain phasor 0.0059 (D
  without a contact), at most 0.0041 with a contact. The part added by the noise agrees within 0.3 to 1.9 % and its size within
  0.6 %. Largest fluid speeds agree within 0.003.
- **Size of the noise** means the same in both codes and in Part VI: the amplitude A, root mean square A / 1.414, band 0.75 to 1.25
  of the carrier (256 tones of A/16; 64 tones of A/8). Rule B's sizes go into this same A (t2_noise_seeds.log).
- **Waves at x = 0.** Both derivations give the same stress per unit of density for the fast and for the slow wave (t1_waves.log). The
  first code uses short formulas. At high speeds they are off, but in rows with noise the exact ones change a drain phasor by at
  most 0.02 % and the largest speed not at all (t6_exact_waves.log).
- **Reading.** Both drivers agree with my own reading, written from the words of Appendix C, in all 968 numbers (t4_reading.log):
  largest speed from the thermal tuning rows, admissible or not, end of the list, frozen axes, wrong counts, F, lowest right level.
- **From the table to the phasor, both drivers.** Seven tuning and test rows per driver (N and D, rules A and B, contacts 57.2, 100 and
  150, one noise-free, one with twice the noise and the last pair) cut to two slots agree with my own set-up from the plan's
  numbers: first driver to 6e-16 (t7_first.log), second driver to 3e-11 against the slower engine `contact_second.Engine`
  (t7_second.log). So resistance, noise size, seed, bits, levels, bias and clock of a row reach the cell as planned.
- **The path of the long rows in the first code** (blocks of 16 recorded steps) does the same steps as the plain loop, with noise
  and switched bits: no difference at all, tested on the processor (t10_graph_logic.log).
- **Slowest wave against the drift** (rule 9): the same in both codes within 0.0002, and it does not depend on the contact
  (t11_slowest.log).
- **Seeds.** By the plan's formulas all 6,080 noisy rows with a contact of each code (steps 3, 4 and 4b, all sets) have different
  seeds, none used in step 2, in the other code or in the package.
- **The switch between inflow and outflow with noise.** Around each zero of the flow the switch goes to and fro for some steps, 106 to
  275 times in one slot in place of about 29 (second code; t15_more.log, t16_chatter.log). This does not change the numbers. With a dead band of 1e-4, which stops it
  where the flow is weak, the drain phasors change by at most 0.03 %, with half the time step by at most 0.28 %. The first code with
  the same tones agrees within 0.16 to 0.76 % (t16_chatter.log, six rows, one slot).
- **A count to compare with.** With every set of the added plan: tuning rows 1,134 (first) and 1,114 (second, which shares the
  noise-free pairs of rules A and B); test rows with a contact 2,560 in each code; without a contact 376 and 768.

REVIEW COMPLETE
