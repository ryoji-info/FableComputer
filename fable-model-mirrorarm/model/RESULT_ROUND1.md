# Part VII, model work, round 1: result

24 December 2026, 03:45 JST. The round ran from 18:10 on 23 December to 03:29 on 24 December with eight subagents (Claude Opus 5.6), at most four at a time. Nothing was published, and no file of Parts V and VI was changed.

"First ; second" means Part VI's first code ; Part VI's second code. All rows are without drift. Thermal noise is that of the sheet itself at 353 K, for a cell 0.686 µm wide (Part VI's width). F is the margin over the spread; "wrong" counts SUM / CARRY / OR in 1,024 slots.

## The answer in six points

1. **The mirrored cell brings the half adder back with a real contact.** With side contacts of 150 Ω·µm at its middle, both codes give no wrong output in 1,024 slots at thermal noise. Part VI's cell with the same contact resistance in the path of the wave gives 32 / 19 / 22 ; 41 / 14 / 23 wrong.
2. **A better arm was found.** With new lengths and the bit on all three S gates (design MC2), F is 14.3 ; 12.8. That is more than Part VI's cell had with its ideal source end (9.9 ; 8.9).
3. **The clock as one voltage on the top gate** halves the signal of the plain contacted cell (241 / 130 / 121 ; 230 / 137 / 128 wrong). The mirrored cell does not mind: its two forms of the clock differ by at most 6 %.
4. **The 1-THz clock gives a chain of cells no gain** in the model. It makes no 1-THz bit grow (two independent sets of programs). It could pump a bit wave of 0.5 THz, but only with an ideal middle.
5. **Part V's pump gain came from its ideal source end.** An end that keeps the density while fluid runs through it feeds power into the wave. With a real contact in the path of the wave Part V's cell has no onset at 20 Ω·µm or more (one program so far).
6. **A 2-THz pump can still help, in another cell.** A closed cell without any contact, with the top gate far away, amplifies a weak 1-THz wave about 5 times in one slot, and 2.5 to 2.9 times into the gate of a next cell. This holds at a friction time of 0.85 ps and is gone at 0.40 ps. It was found by one subagent and confirmed by a second one with its own programs, but not yet run in Part VI's two codes.

## The half adder in both codes

| Set | Cell | Clock (first ; second) | Wave for unequal bits | F in the test rows | Wrong at thermal noise | Works |
|---|---|---|---|---|---|---|
| QB0 | Part VI's cell, ideal source end | 0.120 ; 0.120 | 0.279 ; 0.278 | 9.9 ; 8.9 | 0 / 0 / 0 ; 0 / 0 / 0 | yes |
| QB150 | the same with 150 Ω·µm in the path, Part VI's clock | 0.400 ; 0.400 | 0.041 ; 0.041 | 2.0 ; 2.0 | 32 / 19 / 22 ; 41 / 14 / 23 | no |
| QV150 | the same, clock as one gate voltage | 0.400 ; 0.400 | 0.020 ; 0.020 | 1.0 ; 1.0 | 241 / 130 / 121 ; 230 / 137 / 128 | no |
| M50 | mirrored, Part VI's lengths, side contact 50 nm long | 0.100 ; 0.100 | 0.115 ; 0.111 | 4.1 ; 3.5 | 0 / 0 / 0 ; 0 / 0 / 0 | yes, with little room |
| M220 | the same, side contact 220 nm long | 0.140 ; 0.140 | 0.135 ; 0.131 | 6.5 ; 6.3 | 0 / 0 / 0 ; 0 / 0 / 0 | yes |
| MC2 | mirrored, new lengths, levels between -0.30 and +0.50 | 0.150 ; 0.130 | 0.277 ; 0.259 | 14.3 ; 12.8 | 0 / 0 / 0 ; 0 / 0 / 0 | yes |
| MC1 | the same arm, levels between -0.50 and +1.00 | 0.155 ; 0.140 | 0.433 ; 0.407 | 24.7 ; 22.5 | 0 / 0 / 0 ; 0 / 0 / 0 | on these grids only |

- F is the smaller of SUM and CARRY. All mirrored sets have the clock as one voltage on the two halves of the top gate, in antiphase, and side contacts of 150 Ω·µm.
- MC1 and MC2 are one arm: inner S stretch 255 nm, gap 50 nm, outer S stretch 110 nm per half, side contact 250 nm long. The two codes chose different clocks by chance (8 tuning pairs). At the same clock they agree: MC2 at 0.130 has 0.2591 ; 0.2592, MC1 at 0.140 has 0.408 ; 0.407.
- At half the noise (a cell 2.7 µm wide) QB150 has no wrong output in either code; QV150 still has 29 / 16 / 11 ; 49 / 24 / 16.
- **MC1 is not safe.** Its bit 0 leaves half the rest density under the inner gate. On finer grids rows fail there at thermal noise, because the density of a grid cell reaches zero. A variant with the level -0.30 in place of -0.50 keeps 94 % of the signal and lost no row (one program).
- **M50's zero is partly luck.** About 0.3 wrong outputs were expected in 1,024 slots. Through a 50-nm contact the charge of a new bit comes too slowly, and the read keeps 15 to 18 % of the bit before.

## What the physics check says (kinetic calculation, one program)

- **Lengths.** The kinetic resonances lie 11 to 19 % lower than the model's. All lengths times 0.91 give the model's arm back.
- **A strong clock hurts less than the model says.** The model's second harmonic is about three times too strong for graphene.
- **Hot electrons hurt more.** The burst heats them to about 420 to 620 K. That costs 22 to 40 % of the signal and turns its phase by 50 to 70 degrees. The model has no such effect.
- **Together** these nearly cancel at 0.85 ps: wave for unequal bits about 0.41 (MC1), 0.29 (MC2), 0.14 (Part VI's lengths), against the model's 0.43, 0.28, 0.13. This is a product of separate runs, not one run.
- **The friction time.** Plasmon measurements at room temperature give 0.2 to 0.7 ps in the model's terms. So 0.40 ps is the measured case, not a pessimistic one. With it the estimate is 0.29 (MC1) and 0.21 (MC2).

## Graphene's own drift law (one program; the kinetic check agrees)

- In graphene a flow carries the waves only half as far as in the model.
- With the ideal source end the threshold of the drift is 0.43 to 0.48 of the Fermi velocity, not 0.28. The gain at Part VI's bias is 2.6 to 2.8 dB, not 6.3 dB.
- Part VI's published design keeps 81 to 86 % of its wave for unequal bits (0.32 to 0.34 against 0.40).
- With a contact of 150 Ω·µm the drift gives no gain under either law.

## Where a chain of cells could get its gain

| Candidate | In the model at 0.85 ps | At 0.40 ps | What it needs |
|---|---|---|---|
| 1-THz clock, bits at 1 THz | no growth in 4,608 + 476 rows | none | - |
| 1-THz clock pumps bits at 0.5 THz, closed cell | decay slower, voltage gain about 1.1 | 0.5 | cells twice as long |
| the same with an ideal middle | grows | none | a middle that keeps the density through at most 20 to 25 Ω·µm; no contact does that |
| Part V's cell, 2-THz pump, real contact | no onset at 20 Ω·µm or more | none | - |
| closed cell with a far top gate, one 2-THz voltage of about 0.1 V | no onset, but 5 times in one slot; 2.5 to 2.9 times into the next gate | 1.1 ; below 1 with load | a 2-THz source locked to the clock, 26 to 39 µW per cell, lengths right within a few per cent |
| directly wired chain of such cells | about a tenth of the wave left after three cells | - | - |
| an electrical stage between two cells | not run | - | read the wave against the clock, amplify 3 to 8 times, drive the next gate within about 4 ps |

- The checker also found a closed cell that passes the onset at 0.85 ps, but only with gates 2.2 nm from the sheet and a soft gate edge; with a sharp edge it does not.
- Both gain subagents warn that the model overstates this kind of gain. In graphene the pump acts about half as strongly as in the model.

## What was checked

- **My own comparison** of the two codes and their recounts: every count, clock, read end, margin and F of a driver equals its blind recount; the two codes agree on "works" in all ten sets. The only differences are two definitions (how lost slots are counted at twice the noise; how the size of a wave is read in one set).
- **Blind recounts.** Both were stored with their hash before the driver's result was opened.
- **Predictions.** The design subagent stored its predictions before it knew a count: 38 / 19 / 19 for QB150 (counted 32 / 19 / 22 ; 41 / 14 / 23) and 268 / 136 / 135 for QV150 (241 / 130 / 121 ; 230 / 137 / 128); F 6.0 for M220 (6.5 ; 6.3) and 13 for MC2 (14.3 ; 12.8).
- **Gain.** The checker wrote its own programs of another kind and repeated the three main runs within 0.04 per ps.
- **Packages.** All 601 files of Part VI's package and all 665 of Part V's are unchanged.

## What is not certain

1. **The noise below about 30 nm.** The plan gave every grid cell its own random force. Then F falls on finer grids unless the time step is made much smaller, and at twice the noise rows are lost because single grid cells run empty (differently in the two codes). With the noise smoothed over 15 nm no row was lost in one program. The fluid model does not hold on such lengths, so the next round gives the noise a smallest length.
2. **The side contact** is a simple shunt in the two codes. The gain subagent finds that it should also take the momentum of the electrons that leave. For the 220-nm contact that makes the free wave decay 25 % faster.
3. **The gain numbers** depend on how sharp the gate edge is taken, and they are from the model's law, not from graphene's.
4. **0.40 ps** was run for held states and gain only, not for the half adder with noise.
5. **Heat, the width of the sheet and the clock line** are not in the two codes. The sheet of 0.686 µm can ring across its width near 2 THz.

## What I take from it for Part VII

- **The cell:** mirrored, side contacts at the middle, no drift, the 1-THz clock on the top gate, bits as levels on the S gates. A half adder is two such arms and a read. It needs no pump at all.
- **The chain:** the 1-THz clock cannot replace the 2-THz pump as a source of gain. A chain needs either the closed pumped cell (if it survives graphene's law and the two codes) or an electrical stage. The paper would say this plainly and give the numbers for both.
- **Part V:** its phase logic rests on an ideal end. The readjusted components have to be shown with real contacts.

## Round 2 (started next)

1. Graphene's own law in both codes, for the strong clock as well as for the drift, beside the model's law.
2. The final arm under that law, at 0.85 and 0.40 ps, with noise that has a smallest length; the side contact with the momentum it takes.
3. The closed pumped cell and Part V's cell with a real contact in both codes, under both laws.
4. A kinetic check of the new law, and the independent check of Part VI's corrected text.

## Files

- Reports: [first code](first/REPORT.md), [second code](second/REPORT.md), [recount of the first](recount_first/REPORT.md), [recount of the second](recount_second/REPORT.md), [design](mirror/REPORT.md), [physics](physics/REPORT.md), [gain](gain/REPORT.md), [check of the gain](gaincheck/REPORT.md).
- My comparison: [merge.txt](merge/merge.txt). Plan: [PLAN.md](PLAN.md).
