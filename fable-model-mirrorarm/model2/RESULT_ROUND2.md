# Part VII, model work, round 2: result

24 December 2026, 20:30 JST. The round ran from about 03:50 to 20:21 on 24 December with eleven subagents (Claude Opus 5.6), at most four at a time. It stopped twice: at a usage limit in the morning, and for the shutdown from 12:52 to 17:46. Nothing was published, and no file of Part V's or Part VI's package was changed.

"First ; second" means Part VI's first code ; Part VI's second code. "The model's law" is the drift law of Parts I to VI. "Graphene's law" is graphene's own drift law. Every arm is mirrored and has no drift: the 1-THz clock is one voltage on the two halves of the top gate, in antiphase, and the side contacts have 150 Ω·µm. New in this round: the side contact also takes the momentum of the electrons that leave it, and the thermal noise (353 K, a sheet 0.686 µm wide) has a smallest length of 15 nm. F is the margin over the spread, the smaller of SUM and CARRY. "Wrong" counts SUM / CARRY / OR in 1,024 slots.

## The answer in seven points

1. **The final arm works in both codes at both friction times.** One arm serves 0.85 ps and the measured 0.40 ps. No output is wrong in 1,024 slots at thermal noise or at twice the noise, and no row is lost. F is 34.8 ; 34.1 at 0.85 ps and 24.8 ; 23.5 at 0.40 ps. Round 1's best safe arm had 14.3 ; 12.8.
2. **Graphene's own law helps the arm.** Under it a strong clock distorts the wave less. With the same arm and clock the wave for unequal bits is 1.8 times as large (the arm with Part VI's lengths), and the limits allow a stronger clock.
3. **A kinetic check agrees with graphene's law, and it changes the lengths** (one program, not the fluid model). A real arm has to be built with every length along the arm times 0.76 (770 nm become 585 nm). The clock heats the electrons to about 570 to 700 K. That costs 6 % of the signal at 0.85 ps and 19 % at 0.40 ps.
4. **Part VI's published half adder holds under graphene's law, but only with its ideal source end.** With that end F is 13.4 ; 13.5 without drift and 9.7 ; 9.8 with drift. With 150 Ω·µm in the path of the wave, 1/26 of the wave is left without drift and 1/46 with drift.
5. **Part V's pump onset needs its ideal source end under both laws.** With 57.2 Ω·µm, the smallest resistance any metal contact can have, or with more, there is no onset in either code under either law.
6. **Under graphene's law no pumped cell gives a chain its gain.** In the cells that both codes ran, the 2-THz pump does not reach the onset. The gain study and its independent checker then searched for better cells. At 0.85 ps the best ones stand at the onset or just over it, by +0.03 to +0.07 per ps right at the model's speed limit. They are below it at 0.60 and 0.40 ps, with one length 2 % off, and as soon as the next gate is attached.
7. **An electrical stage between two arms is enough, and it is costly.** A row of eight arms with seven stages has no wrong bit in 1,024 slots from a normalised gain of 0.85 on. Arms that are not alike, and long rows, need 1.0 or more. Built from published electronics the stage needs a slot of 22 to 38 ps in place of 14.5 ps, a voltage gain of 14 to 39, and about 1 W, against 20 to 40 µW for the arm (arithmetic, no circuit simulated).

## The half adder of two arms in both codes

| Set | Arm | Law | Friction time | Clock | Wave for unequal bits | F at thermal noise | F at twice the noise | Wrong, both noise levels |
|---|---|---|---|---|---|---|---|---|
| M220-M-85 | mirrored, Part VI's lengths | model's | 0.85 ps | 0.140 | 0.140 ; 0.136 | 7.6 ; 7.6 | 4.0 ; 3.7 | 0 / 0 / 0 ; 0 / 0 / 0 |
| MC2-M-85 | round 1's arm | model's | 0.85 ps | 0.130 | 0.231 ; 0.231 | 12.7 ; 12.9 | 6.5 ; 6.5 | 0 / 0 / 0 ; 0 / 0 / 0 |
| M220-G-85 | mirrored, Part VI's lengths | graphene's | 0.85 ps | 0.140 | 0.252 ; 0.251 | 14.4 ; 13.4 | 7.0 ; 6.9 | 0 / 0 / 0 ; 0 / 0 / 0 |
| MC2-G-85 | round 1's arm | graphene's | 0.85 ps | 0.190 | 0.323 ; 0.322 | 20.9 ; 21.9 | 10.1 ; 10.7 | 0 / 0 / 0 ; 0 / 0 / 0 |
| **A85-G-85** | **the final arm** | graphene's | 0.85 ps | 0.185 | **0.617 ; 0.612** | **34.8 ; 34.1** | 17.5 ; 17.4 | 0 / 0 / 0 ; 0 / 0 / 0 |
| **A40-G-40** | **the final arm** | graphene's | 0.40 ps | 0.255 | **0.422 ; 0.419** | **24.8 ; 23.5** | 12.2 ; 11.5 | 0 / 0 / 0 ; 0 / 0 / 0 |
| MC2-G-40 | round 1's arm | graphene's | 0.40 ps | 0.270 | 0.256 ; 0.255 | 16.6 ; 17.1 | 8.0 ; 8.3 | 0 / 0 / 0 ; 0 / 0 / 0 |

- **The final arm** (chosen by the design program for both friction times): per half an inner S stretch of 240 nm, a gap of 60 nm and an outer S stretch of 85 nm, so the arm is 770 nm long; side contacts 160 nm long; every gate 5 nm from the sheet. Bit 0: inner S gate -0.20, outer S gates +1.00. Bit 1: inner +1.00, outer +0.20 (shifts of the rest density, in units of the rest density).
- **These F belong to the limits.** In every set under graphene's law the clock is the largest one that keeps the plan's limits (fluid speed at most 0.36, density at least 0.45, without noise). F still grows beyond it.
- **Other cases of the final arm, 0.85 ps:** a side contact with full exchange (kappa 1 in place of 0.45) gives F 33.4 ; 32.3. Twice the grid cells give 35.7 ; 35.5. No wrong output and no lost row in either.
- **Grid.** On the usual grids the waves are 0.4 to 2 % too large. For the final arm at 0.85 ps a very fine grid gives about 0.608.
- **MC2 under the model's law:** both codes chose the clock 0.150 by the plan's rule (F 14.2 ; 13.5), as the design program had predicted; the table gives the nominal clock.
- **Weak places at twice the noise:** in the second code one row of the final arm at 0.40 ps reached a density of 0.096, and in M220-M-85 one CARRY is right by only 0.004 of the margin.
- **One change at a time** (design program): no change of 5 nm or of 5 % costs more than 4 % of the wave. A friction time of 0.60 ps leaves 78 %. With side contacts of 300 Ω·µm the arm falls outside the limits, but its outputs stay right.

## What the kinetic check says (one program)

- **Graphene's law is close to the kinetic answer.** Wave for unequal bits of the final arm at the nominal clock: 0.645 kinetic, 0.613 graphene's law, 0.398 the model's law at 0.85 ps; 0.451, 0.420, 0.314 at 0.40 ps. The model's law makes the second harmonic 1.7 to 2.8 times too strong, graphene's law 1.07 to 1.24 times.
- **Lengths.** The kinetic wave is slower. Every length along the arm has to be built times 0.76: inner S gate 480 to 365 nm (it spans both halves), gap 60 to 46 nm, outer S gate 85 to 65 nm, side contact 160 to 122 nm, arm 770 to 585 nm. The width stays 686 nm.
- **Hot electrons.** Mean 567 K (bit 0) and 612 K (bit 1) at 0.85 ps, 609 K and 705 K at 0.40 ps. Cost for the wave: 6 % (range 5 to 14 %) at 0.85 ps and 19 % (6 to 28 %) at 0.40 ps. The wave comes 26 and 30 degrees later. The arm built times 0.76 keeps 0.94 and 0.93 of the model's wave; built as modelled it keeps only 0.47 and 0.52.
- **The side contact.** The exchange is 0.45 to 0.54 of the full value. The plan's 0.45 is a little low; 0.50 changes the wave by less than 1 %.
- **Outer components.** Clock: 74 mV (0.85 ps) or 102 mV (0.40 ps) peak on each half of the top gate, 17 to 39 µW per arm. S gates: steps of +459 mV and -298 mV. A 60-nm strip at the end sees 25 mV or 17 mV between the two bits. Heat 4 to 10 kW/cm². A stiff clock line needs 0.15 mW (0.85 ps) or 0.28 mW (0.40 ps) available per arm. Published Schottky multipliers give 2 mW at 1 THz, enough for about 13 or 7 arms if nothing is lost on the way.
- **The ringing across the width** near 2 THz is harmless at the final lengths (linear calculation).

## Parts V and VI again (both codes)

**Part VI's published cell, ideal source end, thermal noise of this round.**

| Version | Law | Wave for unequal bits | F | Wrong |
|---|---|---|---|---|
| without drift | model's | 0.280 ; 0.279 | 10.6 ; 10.4 | 0 / 0 / 0 ; 0 / 0 / 0 |
| without drift | graphene's | 0.332 ; 0.331 | 13.4 ; 13.5 | 0 / 0 / 0 in 1,008 slots, 1 of 128 rows lost ; 0 / 0 / 0 |
| with drift (the published design) | model's | 0.399 ; 0.391 | 10.9 ; 9.8 | 0 / 0 / 0 ; 0 / 0 / 0 |
| with drift | graphene's | 0.325 ; 0.322 | 9.7 ; 9.8 | 0 / 0 / 0 ; 0 / 0 / 0 |

- By the letter of the plan one set does not work in the first code: without drift under graphene's law it lost 1 of 128 rows (4 of 512 noisy rows in all). Every slot that was read is right.
- The published design with drift under the model's law has a fluid speed of 0.3616 ; 0.3604, just over this round's limit of 0.36.
- **With 150 Ω·µm in the path of the wave** under graphene's law the wave for unequal bits is 0.0128 ; 0.0127 without drift and 0.0070 ; 0.0070 with drift. The drift does not help.

**Part V's pumped cell: the pump at the onset.**

| Source end | Model's law | Graphene's law |
|---|---|---|
| ideal, 0.85 ps | 0.1425 ; 0.144 | 0.269 ; 0.279 |
| 20 Ω·µm in the path | 0.282 ; 0.270 | none ; none |
| 57.2 Ω·µm | none ; none | none ; none |
| 150 Ω·µm | none ; none | none ; none |
| ideal, 0.40 ps | 0.254 ; 0.271 | 0.390 ; 0.390 |

- Part V's known onset of 0.1463 to 0.1465 belongs to the form of the source end with both conditions at all times. Both codes give it again for that form.
- Under graphene's law the second code loses every run above the onset.
- The onset with 20 Ω·µm under the model's law is the least sure number here (0.255 to 0.285 in the codes' other programs and grids).

**Closed pumped cells** (growth rate per ps at full voltages, negative is decay; best gain of one slot).

| Cell | Law | Rate | Gain of one slot |
|---|---|---|---|
| round 1's main cell | model's | -0.098 ; -0.077 | 4.9 ; 5.2 |
| | graphene's | -0.668 ; -0.673 | 2.08 ; 2.08 (1.37 without pump) |
| round 1's second cell (S gates 2.2 nm from the sheet) | model's | above the onset from 0.90 to 0.95 of its voltages on, in both | 10.6 ; 11.0 at 0.9 |
| | graphene's | -0.388 ; -0.389 | 3.55 ; 3.54 |
| the gain study's cell for graphene's law | graphene's | -0.467 ; -0.465 | 7.9 ; 7.9 with the plan's input, 8.3 ; 8.2 with a smaller one (3.5 without pump) |
| the same with the next gate as load | graphene's | not run | 3.15 ; 3.10 into the next gate at 0.9 of the voltages |

Under graphene's law the pump does not change the decay of round 1's main cell at all.

## Where a chain of cells gets its gain

**Pumped cells under graphene's law** (the gain study and its independent checker, each with programs of its own; not the two codes).

- **Closed cells.** The gain study's best cell stands at the onset at 0.85 ps (-0.001 to -0.010 per ps; the checker gets -0.015 to -0.019). The checker found three cells that pass it: +0.03 to +0.04 per ps inside the gain study's search box and up to +0.07 outside it. That is a growth by a factor of e in 14 to 35 ps. All three are right at the speed limit, and the grown wave breaks it.
- **What stops them.** With the next gate attached they decay with -0.54 to -0.69 per ps. A gap 2 % longer puts them below the onset. So does a friction time below about 0.78 ps: at 0.60 ps the rates are about -0.3 and at 0.40 ps about -0.8 to -0.9. A stiffness edge of 5 nm in place of 10 nm takes the surplus away.
- **A cell with the next gate as its load** amplifies a small wave 3.0 times in one slot at 0.85 ps (0.80 without the pump). The checker gets 3.1 to 3.2. The same cell gives 1.5 at 0.60 ps, 0.86 at 0.40 ps and 0.87 through 150 Ω·µm. Cells made for these cases give 2.0 to 2.4, 1.3 and 1.8 to 1.9 (gain study only). The largest output is 0.24, and the gates of an arm need steps of 0.8 to 1.2. With the pump left on the loaded cell decays.
- **Rows of cells wired to each other** lose the wave (gain study only).
- **Part V's onset is made by its rule for the held middle.** With a side contact that follows the momentum all three cells tested decay with 0.8 to 1.9 per ps, and more pump makes the decay faster (both).
- **The 1-THz clock as pump of a 0.5-THz wave:** -0.33 per ps at best (gain study only).

**The electrical stage** (the stage reads the wave, decides, and sets the S gates of the next arm; arm, clock and noise are simulated, the stage is ideal apart from its gain and noise).

| Row of eight arms, seven stages | Smallest gain with 0 wrong in 1,024 slots | One step lower |
|---|---|---|
| plain stage, 0.85 ps | 0.85 (both) | 0.80: 34 wrong (checker) |
| stage with a NOT, 0.85 ps | 0.65 (both) | 0.60: 40 wrong (checker) |
| plain stage, 0.40 ps | 0.80 (both) | - |
| stage with a NOT, 0.40 ps | 0.75 (both) | - |

- With a gain of 1.0 the stage may add five times the arm's own read noise, with 1.5 eleven times (nine in a full run).
- **Arms that are not alike** (lengths 2 % off, one draw of eight arms, checker): the stage with a NOT at 0.65 gives 22 wrong bits of 768. Gains of 0.85, 1.0 and 1.5 give none. So 0.65 is no design number.
- Rows of 64 arms need about 1.0 (a chain of measured numbers, not a full run).
- **In volts** a gain of 1 is a voltage gain of 14 behind an ideal detector and 27 behind a Schottky mixer, with a real strip and hot electrons; 21 and 39 at 0.40 ps.
- **In time** 2.0 ps are free between the read and the next step of the S gates. Published gates need 9 to 26 ps for the stage. The slot would be 22 to 38 ps, or every level waits one more slot.
- **In power** the stage takes about 1 W, the arm 20 to 40 µW. The stage's transistors could make the half adder themselves in about 3 to 10 ps (inferred by the kinetic check's subagent).

## What was checked

- **My own comparison** of the two codes and their recounts found no problem: all 24 test entries of the first code and all 20 of the second equal their blind recount, and the two codes agree on "works" in all seven sets. Their waves differ by 0.0 to 0.8 %, and by 2.6 % in M220-M-85.
- **Blind recounts.** The recount of the first code was stored with its hash at 09:54, before the driver's results were opened. It checked 70,105 values of the rows against the plan. The recount of the second code covers 3,706 rows, every seed used once. Both also confirm the rates, onsets and gains of Parts V and VI.
- **Predictions.** The design program stored its predictions without having seen any count: the folders of the two codes were closed to it. (By the file times the first code had already stored its first test rows when the predictions were stored at 05:12; this sentence was corrected on 24 December at 22:55.) F of SUM at thermal noise, predicted against found: final arm 34.7 (36.3 ; 36.5) and 24.0 at 0.40 ps (24.8 ; 24.4); MC2 under graphene's law 20.4 (21.7 ; 22.3); M220 under graphene's law 14.6 (14.9 ; 14.1). It expected no wrong output in any set, and it named the clock that both codes then chose in every set.
- **Gain.** The checker confirms the gain study's three main claims with programs of its own, and corrects one sentence: the best closed cells come a little over the onset, not only to it.
- **Failed tests are in the reports.** Among them: the gain of the loaded cell depends on how the stress at the wall is defined (2.1 to 3.5 at 0.9 to 1.0 of the voltages); the first code's old form of the pressure force puts the rates under the model's law 0.01 to 0.035 per ps too low; the design program's expected waves are 0.9 to 2.8 % too large; one state of Part VI's cell has 7 % less noise in the rows than in the recount's own program, and the reason was not found.
- **Packages.** All 601 files of Part VI's package and all 665 of Part V's are unchanged, and so are the 1,900 files of round 1.

## What is not certain

1. **The limits.** The clock of every set stops at the plan's limits for speed and density. They are a choice of the plan, and the kinetic check says that the electrons are hot at these clocks.
2. **Lengths and heat are not in the two codes.** Both ran the arm as modelled. The factor 0.76 and the hot electrons come from one kinetic program.
3. **Part V's cell with 20 Ω·µm under graphene's law.** The two codes find no onset. The gain study and its checker, with their own rule for the held middle, find one near 0.25. All agree that there is none from 57.2 Ω·µm on.
4. **The cells just over the onset** were found in short searches, depend on the width of the stiffness edge, and were not run in the two codes, with noise, or with the two-dimensional field of far gates.
5. **The stage** is ideal apart from gain and noise: no delay, no real circuit. Its cost is arithmetic from published devices.
6. **The friction time.** 0.40 ps is the measured case; 0.85 ps is the optimistic one.

## What I take from it for Part VII

- **The half adder:** two of the final arms and a read, with real contacts, under graphene's own law, at both friction times. It needs no pump and no drift.
- **"Replace the 2-THz pump":** one level of logic needs no pump at all. A chain gets its gain neither from the 1-THz clock nor from a pumped cell, but from an electrical stage. With today's published electronics that stage gives away the arm's speed and its low power. The paper says this plainly.
- **Parts V and VI:** their half adders stand in the model with the ideal source end, under graphene's law too, and not with a real contact in the path of the wave.
- **Round 3** therefore asks how much one slot of the arm can do before a stage is needed: several arms on one read, stored state, and the analogue unit of Part II.

## Files

- Reports: [first code, the arm](first/REPORT.md) and [Parts V and VI](first/REPORT_B.md); [second code, the arm](second/REPORT.md) and [Parts V and VI](second/REPORT_B.md); [recount of the first](recount_first/REPORT.md); [recount of the second](recount_second/REPORT.md); [design](design/REPORT.md); [kinetic check](physics/REPORT.md); [gain](gain/REPORT.md); [check of the gain](gaincheck/REPORT.md).
- My comparison: [merge2.txt](merge/merge2.txt). Plan: [PLAN2.md](PLAN2.md). List of all files of the round with their hashes: [model2_files.sha256](merge/model2_files.sha256).
- The independent check of Part VI's corrected text ran in this round too. Its report is in `part6\correction`; its 34 replacements are in Part VI's manuscript, which is not published in this form yet.

Corrected on 24 December 2026, 21:45 JST, after the figure maker's check against the stored files: the wave of Part VI's cell without drift under the model's law is 0.280 (was 0.281); round 1's second closed cell is not wider, its S gates are nearer to the sheet; the one-slot gain of the gain study's cell is given for the plan's input.
