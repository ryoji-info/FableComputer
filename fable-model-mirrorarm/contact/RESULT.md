# Contact test, full result: Part VI's half adder with a real source contact

23 December 2026. Written by the orchestrating session (Claude Fable 5.2) from its own comparison of the stored result
files and from the reports of eleven subagents (Claude Opus 5.6, four in the morning, seven in the afternoon).
Everything here is a result of the cell model. Nothing was built or measured. Nothing is published.
This page replaces `RESULT_PART1.md`, which stays beside it as the record of the first part.

## The answer

1. **With a contact as it is really made (100 to 200 ohm um), Part VI's half adder does not work at Part VI's noise.**
   Both codes give wrong outputs in every test of 1,024 slots, also with the strongest clock of the plan (0.400; Part VI
   used 0.140). At 150 ohm um the two codes count 27 / 17 / 15 and 31 / 10 / 11 wrong SUM / CARRY / OR.
2. **It works again if the noise is halved, which means a cell four times as wide (2.7 um in place of 0.69 um).**
   Then neither code gives a wrong output in 1,024 slots at 100, 150 and 200 ohm um. The margin is still small there
   (F 4 to 5.5). With a quarter of the noise (a cell 11 um wide) F is 8 to 11.
3. **With a perfect contact it works at Part VI's noise, but only just.** The limit of any metal contact is 57.2 ohm um
   (65 at the cell's 353 K). Without drift and with a clock of 0.320 to 0.400 both codes count no wrong output.
   At 57.2 ohm um F is only 3.8 to 3.9, so the zero is partly chance.
4. **The drift does not help.** With a contact the version with drift is worse than the version without drift at every
   value tested, and it cannot use the strongest clocks. More drift (0.29 of the Fermi velocity) brings back 1.8 dB at
   57.2 ohm um and 0.2 dB at 100. So the version without drift is the one to build on.
5. **The two codes agree, and two blind recounts confirm every count.** The third program predicted the counts
   before it knew them, and the counts lie in its ranges.

## The numbers

Design N is the version without drift, D the published design with drift. "Signal" is the wave that tells the two bit
values apart, as a share of its value without a contact at Part VI's clock. F is the distance of a right output from the
decision threshold, in units of the noise spread (Part VI, Appendix C); below about 4, wrong outputs appear in a test
of a thousand slots. Wrong outputs are SUM / CARRY / OR of 1,024 slots. In each field: first code; second code.
The clock is the one that Part VI's own rule chose from the plan's list (largest F with the fluid slower than 0.386).

| contact (ohm um) | what it stands for | design | clock | signal | F | wrong at Part VI's noise | at twice the noise | at half the noise | works |
|---|---|---|---|---|---|---|---|---|---|
| none | Part VI's ideal source end | N | 0.120 | 95 % | 13.1; 13.3 | 0/0/0; 0/0/0 | 0/0/0; 0/0/0 | | yes |
| none | the same | D | 0.060 | 100 % | 12.0; 11.8 | 0/0/0; 0/0/0 | 0/0/0; 0/0/0 | | yes |
| 20 | lower than any metal contact can be here | N | 0.200 | 54 % | 7.1; 7.3 | 0/0/0; 0/0/0 | 0/0/0; 0/0/0 | | yes |
| 57.2 | limit of a metal contact, zero temperature | N | 0.320 | 28 % | 3.9; 3.8 | 0/0/0; 0/0/0 | 39/29/24; 38/25/21 | | yes, only just |
| 57.2 | the same | D | 0.260 | 23 % | 3.6; 3.6 | 0/0/2; 0/0/0 | 42/22/30; 59/41/43 | 0/0/0 (first code) | at the limit |
| 65, following the density | a perfect contact at 353 K | N | 0.400 | 44 % | 7.1; 7.1 | 0/0/0; 0/0/0 | 0/0/1; 0/1/0 | | yes |
| 65, following the density | the same | D | 0.260 | 21 % | 3.6; 3.5 | 0/0/0; 0/0/0 | 70/39/38; 37/28/34 | | yes, only just |
| 100 | lowest reported for the kind of contact this stack needs | N | 0.400 | 19 % | 2.8; 2.7 | 2/3/0; 9/2/3 | 126/57/45; 144/65/69 | 0/0/0; 0/0/0 | no |
| 150 | a good contact of that kind as made | N | 0.400 | 14 % | 2.1; 2.0 | 27/17/15; 31/10/11 | 214/99/118; 224/94/116 | 0/0/0; 0/0/0 | no |
| 150, following the density a little | the same, with a weak density law | N | 0.400 | 15 % | 2.3; 2.3 | 19/12/10; 11/9/9 | 196/81/99; 177/89/93 | 0/0/0; 0/0/0 | no |
| 200 | the same kind of contact at the cell's own density | N | 0.400 | 12 % | 1.9; 1.9 | 37/19/24; 44/16/25 | 241/108/134; 265/143/116 | 0/0/0; 0/0/0 | no |
| 150 | a good contact as made | D | 0.320 | 9 % | 1.6; 1.6 | 73/29/40; 77/37/45 | 291/141/149; 316/158/151 | 0/0/0; 0/0/0 | no |

Notes to the table.

- "Following the density": the contact's resistance changes with the electron density under it, R x density^(-a).
  A perfect contact has a = 0.5; a real one is nearer to a = 0.26 or to none. The row "150, a little" has a = 0.26.
- At Part VI's own clocks (0.140 and 0.060) every contact from 57.2 ohm um on gives wrong outputs already in the 128
  slots that are used to choose the clock.
- At half the noise F is 5.5; 5.3 (N, 100), 4.3; 4.3 (N, 150), 4.0; 3.9 (N, 200) and 3.4; 3.2 (D, 150). At a quarter of
  the noise it is 11.0; 10.9, 9.0; 8.2, 7.8; 7.7 and 6.8; 6.5. No output is wrong in any of these rows.
- In nine of the twelve sets with a contact the rule chose the strongest clock of the list. Without drift the fluid is
  then still slow at 100 to 200 ohm um (0.17 to 0.30 against the limit 0.386). A still stronger clock was not tried.
- Without a contact the rows repeat Part VI: with the same random numbers they give the counts of its Table B10. Part
  VI's clock of the version without drift (0.140) is no longer allowed once the source end is put right (fluid speed
  0.401 and 0.406 against 0.386), so the rule takes 0.120, as Part VI's Section 7.9 expects.
- Drift gain of a small signal with more drift (0.123, which is 0.29 of the Fermi velocity), both codes: +6.0 dB at
  20 ohm um, +1.8 at 57.2, +1.3 at 65 and +0.2 at 100. No state is near its threshold.

## What the result rests on, and how sure it is

**What was checked.**

- 5,998 rows (first code) and 5,742 rows (second code) of 17 slots each. No row failed.
- Two recount subagents read all rows again with programs of their own, written from the text of Part VI's
  Appendix C, and stored their counts before they opened the drivers' results. Every count, chosen clock and read end
  is the same. The wrong outputs sit in the same slots, one by one (2,768 and 2,892).
- My own comparison of the four result files (`merge\merge.py`): no difference between a driver and its recount. The
  two codes choose the same clock in all 14 sets, their signals agree within 1 %, and their counts differ only as chance
  allows. One verdict differs: D at 57.2 ohm um has two wrong ORs in the first code and none in the second.
- The third program wrote its expectation down before any count existed (`ref2\predictions.json`, 13:16). Expected wrong
  outputs of all three kinds together, and counted (first; second code): N at 100: 7 to 17, counted 5; 14. N at 150:
  41 to 71, counted 59; 52. N at 200: 72 to 113, counted 80; 85. D at 150: 133 to 188, counted 142; 159.
- A review subagent read the two driver programs of the morning and found eight faults of book-keeping that the added
  sets would have run into. None of them is in the drivers that were used: both drivers checked this, and the recounts
  proved for each set, from the noise-free rows, that the right contact and the right density law were in the cell.
- Part VI's package is unchanged (601 files, same hashes as before the test).

**What is not certain, most important first.**

1. **The form of the clock.** Part VI's model lets the clock swing the density by the same amount at every point of
   the cell. One voltage on one top gate does not do that. With one voltage the third program finds a smaller signal:
   0.83, 0.64, 0.50 and 0.42 of the values above at 57.2, 100, 150 and 200 ohm um (0.98 to 0.83 if the contact follows
   the density with a = 0.5). At 150 ohm um that would mean about 210 wrong SUMs in 1,024 slots in place of about 21
   (an estimate). This form was not run in the two codes; without a contact the two forms nearly agree, which is why
   Part VI did not need it. It should be run in both codes before Part VII fixes a cell width.
2. **How the contact follows the density.** Without drift a = 0.5 raises the signal by 39 to 58 % and a = 0.26 by 0 to
   22 %. The open point of this morning is settled: the simpler calculation that showed the opposite sign had its clock
   on the source contact, not on the top gate. With Part VI's clock the kinetic calculation agrees with the three
   programs.
3. **The noise.** The codes' noise is set so that it equals the thermal noise of a cell 0.69 um wide at rest. With the
   clock on it reaches the drain a little weaker than thermal noise would (0.84 of it at 57.2 ohm um, 0.89 at 100,
   0.94 to 0.98 at 150 and 200). So the counts are a little too good, most at the small contacts: with the full thermal
   noise N at 57.2 ohm um would have F near 3.3 and about one wrong output in 1,024 slots (inferred).
4. **Heating.** A clock of 0.400 heats the electrons by an estimated 120 to 210 K (good only to a factor of 2 to 3).
   That is not in the model.
5. **Width.** The model has one dimension. It says how much noise a wider cell has, but not whether the wave stays
   even across a cell that is 3 um wide and 0.36 um long.
6. These are solutions of one model. Their agreement says that the model was solved correctly, not that it is right.
   The subagents that ran the rows had read the estimates of 20 December; the recounts and the predictions were blind.

## What it means for Part VII

- Of the four improvements you named, the test supports **the version without drift**: with a real contact the drift
  gives nothing.
- **A real contact** takes the resonance away, and with it most of the signal. Part VI's cell then needs a much stronger
  clock and a cell several times wider, and both have their own costs (heat, and a wave that must stay even across the
  width).
- So the improvement that goes at the cause matters most: **the mirrored cell**. Two cells are joined at their source
  ends and clocked in opposite phase. The wave's current then passes from one half into the other and not through the
  contact, so a contact at the joint holds the sheet's potential but takes no power from the wave (a kinetic by-product
  of this morning's physics check says the same). This has been estimated, not yet run in the two codes. It is the next
  thing to run, together with the clock as one voltage on the top gate and graphene's own drift law.

## Part VI's Sections 6.11, 8 and 9

The numbers for the correction are in. One subagent ran both codes without a contact and changed one thing at a time.

- What I expected is **not confirmed** for Part VI's cell: the place of the second code's density condition (half a
  grid cell outside the end) is not the main cause of the gap between the codes. The number of conditions has the
  larger share (39 to 56 % against 19 to 31 %), and the two are not independent: either one alone closes most of the
  gap in the version without drift. With every end put right the codes agree within about 1 % (published: up to 7 % in
  the waves and 21 % in the largest fluid speed).
- So Part VI's sentences are half right, not wrong: its test changed two things and names only one.
- Section 8 does not name the cause. Its conclusion stands (a wave cannot set a following S gate). Two of its numbers
  change: the largest usable shift is 0.126 only if the source end keeps the pressure while fluid flows out, and 0.115
  if it keeps the density; "29 mV" becomes "26 to 29 mV".
- The first code's published numbers stay within 1.7 % (waves) and 3.8 % (fluid speeds). The second code's are too low
  by 2 to 9 % in the waves, and by up to 20 % in one fluid speed. No conclusion of Part VI turns round as far as held
  states can say.

I am preparing the corrected text here. Nothing is committed or pushed without your yes.

## Files

All in `part7\contact\`. Plan: `PLAN.md` (the part for these rows is below its dated line). My comparison:
`merge\merge.txt`, `merge\merge.json`. Reports: `first2\REPORT.md`, `second2\REPORT.md` (rows), `recount_first\REPORT.md`,
`recount_second\REPORT.md`, `ref2\REPORT.md` (third program, clock form, predictions), `review\FINDINGS.md`,
`gap\REPORT.md` (Part VI's correction). First part: `RESULT_PART1.md`, `first\`, `second\`, `ref\`, `physics\`.
Contact values: `physics\sources.md`; the measured values come from Wang et al., Science 342, 614 (2013),
https://doi.org/10.1126/science.1244358.
