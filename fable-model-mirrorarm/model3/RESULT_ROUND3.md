# Part VII, model work, round 3: result

24 December 2026, 20:39 JST. The round began at 09:21 on 24 December and stopped once, for the shutdown from 12:52 to 17:46. Ten tasks for subagents (Claude Opus 5.6), at most four at a time. Both blind recounts are complete (the second one ended at 20:47, after the first form of this file; its part is added here). The data folder for Part VI's correction was still being made. Nothing was published, and no file of Part V's or Part VI's package was changed.

"First ; second" means Part VI's first code ; Part VI's second code. Where two numbers are joined by "and", they are for the friction times 0.85 ps and 0.40 ps. The arm is round 2's final arm under graphene's own drift law, with side contacts of 150 Ω·µm and thermal noise at 353 K. F is the smallest margin over the spread of the read. A level is the number of arms on one read that hold bit 1.

## The answer in eight points

1. **One read can take several arms.** One strip across several arms adds their waves. Thresholds on that one read tell how many arms hold bit 1. Two arms give the half adder. Three arms give the majority gate, AND and OR (chosen by a program bit) and a full adder, all in one slot. Seven arms give a count of seven, which is three bits.
2. **No level and no output is wrong in either code.** Each code counted 19,712 slots at thermal noise and 19,712 at twice the noise, in twelve sets. No row was lost.
3. **F falls as the square root of the number of arms.** At thermal noise it is 35.7 ; 37.0 and 25.7 ; 24.0 for two arms, 28.8 ; 28.0 and 19.5 ; 20.1 for three, and 19.3 ; 18.6 and 12.9 ; 13.1 for seven.
4. **The arm of the scale drawings works.** There a read strip takes the place of the last 60 nm of the top gate at each end. With a clock 1.4 to 1.5 times as strong, F is 33.6 ; 33.3 and 24.4 ; 25.7.
5. **The S gates hold state.** With an ideal stage that writes each read back to the S gates, an accumulator and a serial adder make no error: 0 wrong of 5,376 updates, of 4,096 sum bits and of 4,096 carries per noise level and code. A bit is kept over 96 slots.
6. **Part II's analogue unit runs on two arms.** An input is a level between bit 0 and bit 1, a weight is the width of an arm, and thresholds on the one read give two bits. With each arm's table used to correct its input, the 2-bit ladder at the weight 0.7 has 0 wrong of 25 points without noise, and 1 ; 3 and 5 ; 4 wrong of 1,000 reads at thermal noise. The author's earlier study had 2 of 25 and 15 of 200 (one code only). The two set-ups differ, so this is not a like-for-like gain.
7. **What the analogue read saves.** The 2-bit ladder takes two arms, one stage and one slot. Built from half adders it takes 38 arms, 19 stages and 9 slots (the design program's count). A full adder takes 3 arms, one stage and one slot in place of 6, 3 and 3.
8. **The read is the limit, not the arm** (physics check: one kinetic program, a field calculation and arithmetic from published devices). In the two codes the sum, the thresholds and the reference phase are exact. With a published mixer and amplifier, three levels can be told apart at 0.85 ps, four barely, and eight not.

## Gates on one read (both codes)

| Set | Arms on the read | Gives | Smallest margin | F at thermal noise | F at twice the noise |
|---|---|---|---|---|---|
| half adder, 0.85 ps | 2 | SUM, CARRY, OR | 0.3078 ; 0.3049 | 35.7 ; 37.0 | 18.4 ; 17.8 |
| half adder, 0.40 ps | 2 | | 0.2105 ; 0.2084 | 25.7 ; 24.0 | 12.5 ; 12.4 |
| strip-read arm, 0.85 ps | 2 | SUM, CARRY, OR | 0.2887 ; 0.2853 | 33.6 ; 33.3 | 16.9 ; 16.6 |
| strip-read arm, 0.40 ps | 2 | | 0.2003 ; 0.1977 | 24.4 ; 25.7 | 11.9 ; 12.1 |
| three arms, 0.85 ps | 3 | majority, AND, OR, full adder | 0.3073 ; 0.3040 | 28.8 ; 28.0 | 13.8 ; 14.2 |
| three arms, 0.40 ps | 3 | | 0.2101 ; 0.2078 | 19.5 ; 20.1 | 9.6 ; 9.0 |
| seven arms, 0.85 ps | 7 | the count 0 to 7 as three bits | 0.3054 ; 0.3005 | 19.3 ; 18.6 | 9.7 ; 8.8 |
| seven arms, 0.40 ps | 7 | | 0.2087 ; 0.2054 | 12.9 ; 13.1 | 6.3 ; 6.3 |

- Every set: 0 wrong levels and outputs in 1,024 random slots at each noise level, in both codes. The three-arm sets have 1,024 more slots with the program bit: 0 wrong AND, 0 wrong OR, also in the first slot after the program changes.
- F is from the test rows; for three arms it is the smallest of the three kinds of test.
- **The read:** all sets are read 2.0 ps before the next step of the S gates. The thresholds come from the single arms, not from the gate as a whole. Both rules were fixed in the plan before the codes ran.
- **The strip-read arm** has the nominal clocks 0.260 and 0.375 (the plain arm: 0.185 and 0.255). In the first code its fluid speed at 0.40 ps is 0.3603, which is 0.0003 over round 2's limit; in the second code it is inside.
- **NOT** needs no arm of its own: the stage takes "level below the threshold", or the two level sets of the S gates are exchanged (design program's table of Part V's components).
- **How far one read goes** (design program, arithmetic from the spread of one arm): the noise alone would allow 52 and 24 arms at F = 7. If wrong settings may use half of the margin, 13 and 6 arms. For seven arms the reference phase must then be right within 2.2 and 1.4 degrees, and every threshold within 1/28 of the range.

## Stored state (both codes)

The stage is ideal: it reads the strip, decides with exact thresholds, and writes the level of the next slot to the S gates, with no delay. It may add noise of its own, as large as the read's.

| Set | What it does | Counted per noise level and code | Wrong | F of the read at thermal noise |
|---|---|---|---|---|
| accumulator, 0.85 ps | adds a bit to the stored bit in every slot (Part V's 24-slot order), and holds | 2,688 updates | 0 ; 0 | 34.5 ; 34.5 |
| accumulator, 0.40 ps | | 2,688 updates | 0 ; 0 | 23.8 ; 23.6 |
| serial adder, 0.85 ps | adds two 8-bit words bit by bit; the carry goes round the loop | 2,048 sum bits, 2,048 carries, 256 words | 0 ; 0 | 29.1 ; 29.0 |
| serial adder, 0.40 ps | | 2,048 sum bits, 2,048 carries, 256 words | 0 ; 0 | 19.5 ; 20.0 |

- The counts hold at thermal noise and at twice the noise, with and without the stage's own noise. The hold over 96 slots (384 updates per case) has no error.
- With the stage's own noise F is about 25 and 17 for the accumulator (first code).
- At twice the noise and 0.40 ps single rows of the second code came close to an empty grid cell (lowest density 0.004 to 0.064) and recovered. A lost row is possible there in longer tests.

## Part II's analogue unit on the arm (both codes)

An input x between -1 and +1 is a level of the S gates between bit 0 and bit 1. "Corrected" means that the level is taken from the arm's stored table, so that the output is a straight line in x. "Uncorrected" means the level is x itself. Two arms of different width on one strip give the weighted sum. Counts are wrong symbols of the 2-bit ladder; first ; second.

| | This study, 0.85 ps | This study, 0.40 ps | The author's earlier study |
|---|---|---|---|
| noise width of the comparator, thermal noise | 0.021 ; 0.021 | 0.030 ; 0.030 | 0.10 to 0.17 (two codes) |
| the same at twice the noise | 0.041 ; 0.043 | 0.057 ; 0.058 | 0.16 to 0.30 (two codes) |
| sign of the weighted sum, corrected, thermal noise: wrong | 9 ; 13 of 2,800 | 19 ; 19 of 2,800 | 41 of 1,144 (4 %; second code 4.4 %) |
| ladder, weight 0.7, corrected, no noise | 0 ; 0 of 25 | 0 ; 0 of 25 | 2 of 25 (one code only) |
| the same, thermal noise | 1 ; 3 of 1,000 | 5 ; 4 of 1,000 | 15 of 200 (one code only) |
| the same, twice the noise | 2 ; 3 of 200 | 3 ; 5 of 200 | 35 of 200 (one code only) |
| ladder, weight 0.7, uncorrected, no noise | 4 ; 4 of 25 | 2 ; 2 of 25 | 3 of 25 ; 4 of 25 |
| the same, thermal noise | 156 ; 153 of 1,000 | 67 ; 64 of 1,000 | 29 ; 34 of 200 |
| grid of 9 x 9, corrected, thermal noise | 4 ; 3 of 324 | 7 ; 6 of 324 | 42 of 324 (one code only) |
| ladder, weight 0.5, corrected, thermal noise | 0 ; 0 of 1,000 | 0 ; 0 of 1,000 | 14 of 200 (one code only) |
| ladder on the strip-read arm, corrected, thermal noise | 3 ; 3 of 1,000 | 7 ; 8 of 1,000 | - |

- **Why the comparison is not like for like.** The earlier study used pumped phase cells, links as weights and a pumped cell as comparator. Here the inputs are levels of an arm, the weights are widths, and the thresholds are exact numbers on one read. No comparator noise is in these counts. That is probably the main reason for the smaller counts (inferred).
- **The correction matters most.** Without it the ladder is wrong in about 16 % of the reads at 0.85 ps, about as often as in the earlier study. With it, in 0.1 to 0.5 %.
- **Where the misses are.** Nearly all corrected misses lie at the two grid points that are closest to a threshold (1.4 to 2.0 noise widths away).
- The uncorrected counts depend on which zero the read uses: the same rows give 156 or 104 wrong of 1,000. Both codes and both recounts took the same one.

## What the physics check says

- **Levels between the bits in the hot arm.** The hot arm has nearly the fluid's curve: the largest difference is 0.011 and 0.027 of the step between the bits. One table measured on the hot arm does the job. But the reader's axis and zero must be set on the hot arm. If the cooling time changes from 2.5 ps to 1 or 5 ps and nothing is set again, the levels move by 0.4 to 1.0 margins for three levels and by 1.4 to 3.5 for eight.
- **The strip as adder.** It adds with equal weights but shows the mean, so the step per level falls with the number of arms. A strip that is not held acts back on the arms and makes the step 3 to 16 % smaller. Three arms with a load of 0.5 fF give 11.0 and 7.5 mV per level.
- **A read with several thresholds.** The arms' own noise would allow seven arms. With a published mixer and amplifier three arms reach only F = 3.6 to 4.7 at 0.85 ps. With all errors together three levels can be shown at 0.85 ps (6 of 1,000,000 to 8 of 10,000 reads wrong), four barely (2 to 20 of 1,000), eight not. The reference phase must be right within 7.5, 5.0 and 2.2 degrees for 3, 4 and 8 levels at 0.85 ps.
- **A better read:** arms in pairs, the partner with exchanged clock halves and the opposite bit. Then the common part cancels and the step is 1.1 to 1.3 times as large. It costs twice the arms and gives 20 to 60 times fewer wrong reads of the full adder (kinetic runs and arithmetic).
- **Outer components of the strip-read arm.** 104 and 151 mV on each half of the top gate, 17 to 25 and 24 to 45 µW per arm. Hot electrons cost it 8 and 21 % of its wave. A gate of three arms takes 62 and 103 µW. The arms use 0.8 to 1.7 fJ per operation; a stage of published electronics uses 13,000 to 47,000 times as much, and needs 9 to 26 ps where 2.0 ps are free.
- **Not in any code:** arms on one clock line act on each other through it (at most 9 % of the margin for three arms). The strip lies over a gate that carries the bit, so it also sees a slow step.

## What was checked

- **My own comparison** found no problem. The first code equals its blind recount in all 12 sets and 58 test entries, the second in all 12 sets and 52 test entries, and both in every count of the analogue unit. The two codes agree on "works" in every set; their smallest margins differ by 1.0 to 1.6 %.
- **Blind recounts.** The recount of the first code was stored with its hash at 19:10, before the driver's results were opened: 4,897 counts compared, none different. It checked 270,684 values of 17,829 rows against the plan and ran 399 rows again. The recount of the second code was stored with its hash at 19:56, also before it opened the driver's results: every set and case is confirmed. It made 49 checks over all 12,644 rows of that code and ran 100 sample rows again.
- **Predictions.** The design program stored its predictions at 10:38, before either code ran. Smallest margin, expected for the codes against found: two arms 0.3070 ; 0.3047 against 0.3078 ; 0.3049; seven arms 0.3029 ; 0.3006 against 0.3054 ; 0.3005. F at thermal noise, expected against found: two arms 34.8 ; 34.5 against 35.7 ; 37.0; three arms 28.3 ; 28.1 against 28.8 ; 28.0; seven arms 18.4 ; 18.2 against 19.3 ; 18.6. Comparator width 0.021 and 0.031 against 0.021 ; 0.021 and 0.030 ; 0.030. Ladder at 0.7, corrected: 1.3 to 1.7 and 5.8 to 6.6 wrong of 1,000 expected against 1 ; 3 and 5 ; 4.
- **The plan was amended once,** at 11:00, after the design program and before any run of the two codes: one read end for all sets, thresholds from the single arms, the clocks of the strip-read arm (0.260 and 0.375 in place of 0.267 and 0.380, which were outside the limits on coarser grids), and how the loops and the comparator are counted. My prediction for the moved clocks, written into the plan: margin 0.2855 and 0.1983; found 0.2887 ; 0.2853 and 0.2003 ; 0.1977.
- **Tests.** All tests of both codes passed in both parts (10 and 9 ; 10 and 11). The physics check lists two first forms of its own programs that failed and were replaced.
- **Packages.** All 601 files of Part VI's package and all 665 of Part V's are unchanged.

## What is not certain

1. **The reader.** Exact thresholds, an exact reference phase and an exact sum are in every count above. With published parts only three levels are within reach, and only at 0.85 ps. So the half adder is the gate that this round can stand behind; the full adder and the count of seven are results of the model alone.
2. **Arms act on each other** through the clock line and the strip. The two codes run every arm alone.
3. **The stage is ideal.** It has no delay. Round 2 found that a stage of published electronics needs a slot of 22 to 38 ps.
4. **The analogue counts have no comparator noise,** and the comparison with the earlier study is between two different set-ups.
5. **Heat.** The reader has to be set on the hot arm, and the cooling time between metal gates 5 nm away is not measured. A new measurement with graphite 6 nm away found cooling 1.8 to 4 times slower.
6. **Grid.** On the grids of the sets the wave is 1.4 to 1.8 % too large.
7. **Zero errors are bounded counts.** Zero wrong in 1,024 slots bounds the error rate at about 0.3 %.

## What I take from it for Part VII

- **The architecture:** arms of one kind, one strip read per gate with thresholds, S gates that hold the bits, and an electrical stage between gates. One slot gives a whole gate, up to a full adder in the model.
- **Part V's components** (NOT, majority, AND, OR, the program bit) all sit on one read of three arms. Of Part VI's components the two output ports become one strip.
- **Part II's analogue unit** fits the same arm: two arms, widths as weights, one read. It saves arms, stages and slots; its accuracy rests on a reader that does not exist yet.
- **What the paper must say plainly:** the arm is not the limit. The read, the stage and the clock source are.

## Next

The model work ends here. The scale drawings and the figure of the outer components are made (three pictures). The other figures are being made now, and the text of Part VII is started next. Nothing will be published without your yes.

## Files

- Reports: [design](design/REPORT.md); first code, [part 1](first/REPORT.md) and [part 2](first/REPORT_C2.md); second code, [part 1](second/REPORT.md) and [part 2](second/REPORT_C2.md); [recount of the first](recount_first/REPORT.md); [recount of the second](recount_second/REPORT.md); [physics check](physics/REPORT.md).
- My comparison: [merge3.txt](merge/merge3.txt). List of all files of the round with their hashes: [model3_files.sha256](merge/model3_files.sha256). Plan with its amendments: [PLAN3.md](PLAN3.md).
- Drawings: [the arm](../figures/out/D1.png), [the half adder](../figures/out/D2.png), [the outer components](../figures/out/D3.png).
