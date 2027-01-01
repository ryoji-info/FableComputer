# Part VIII, model work, round 1: result

27 December 2026, 12:00 JST, written by the orchestrating session. The round began at 03:30. Eleven tasks for subagents (Claude Opus 5.6), at most four at a time, plus two further sittings on the graphics card. All eleven are complete; the blind recount of the first code ended last (see "The two codes"). The two card sittings are paused (see "Not done"). Nothing was published. This file is a summary for the author, not a source: every number has to be checked at the lane's own files before it enters the paper.

"First ; second" means Part VII's first code ; Part VII's second code, as extended here. Two numbers with a stroke are for the friction times 0.85 ps / 0.40 ps. A cell is two of Part VII's strip-read arms on one clock line, read against each other. Its weight (+1, 0 or -1) is held on the S gates; its input is the sign of the 1-THz burst, or the burst on or off. A row is K cells on one strip pair. The count is the sum of weight times input. A read is "wrong" if its decoded count is not the count. F is half the distance between valid counts over the spread of the read.

## The answer in ten points

1. **The cell multiplies and the row adds, in both codes.** Without noise a cell reads -1, 0 and +1 step. At thermal noise no read of 16 cells is wrong in 5,120 reads per code, and no read of a single cell in 65,536 per code with held weights.
2. **The two codes agree.** The step is 0.5791 ; 0.5735 / 0.4021 ; 0.3980. Of more than a hundred spreads and counts that I compared with a program of my own, one differs beyond chance: at 0.40 ps the second code's noise is 2 to 3 % smaller.
3. **The sign of the burst with a parity rule is the best input.** A row of n non-zero cells can only give counts of the parity of n, so valid counts lie two steps apart. With it no read was wrong for any row length up to 64 cells, at thermal noise and at twice the noise, in either code. With the nearest count, rows of 64 give single wrong reads.
4. **Swapped weights count like held ones** (0 wrong of 512 reads of 16 cells per code and friction time).
5. **Unequal arms are the largest error inside the model.** Arms whose lengths scatter by 1 % put a fixed error of 0.17 ; 0.18 / 0.19 ; 0.20 steps on a row of 16, two to three times its thermal spread. The parity rule still read every row right. A trim of the inner gate brings the fixed error to about 0.02 steps (design program).
6. **Analogue 2 bit.** Two bits per slot with signed sizes and parity: 0 wrong of 512 reads of 16 cells per code. With sizes from zero a row of 16 fails. One slot per activation keeps 29.0 ; 30.4 / 27.1 ; 27.7 dB, far below the 42.5 dB that Part III takes as its pass line.
7. **A real row is a line, not a point** (physics check, one program). A row of 16 is 28 um long; a quarter wave on its strip is 7 um. Read at one place its count is wrong by 0.4 to 3.6 steps without any noise. It needs a tap for every 4 cells.
8. **The reader and the source are the limit, not the arms** (physics check). With the mixer and amplifier that Part VII found, one slot reads one cell. A row of 16 on four taps needs 21 / 47 slots. The best 1-THz source found turns 0.2 % of its supply into waves.
9. **Held weights remove 5.67 GB of memory traffic per token** (91, 70 and 24 % of the traffic at contexts of 4 k, 32 k and 262 k). The price is 25.6 billion cells on 205 to 356 cm2 and a reader near each of 1.6 billion rows (machine arithmetic, confirmed by the independent check).
10. **As a machine for the language model the unit does not beat what exists.** The arms' clock alone would cost 0.04 / 0.07 J per token. With published readers and the published source the reads cost 2.6 to 56 J per token from the supply. A whole graphics card takes 1.95 J (Part III). The parts that would change this are not published.

On the errors (the request of 25 December): in a small ternary network, the digital version's errors change nothing measurable; noise inside the network is not a random seed and not a temperature; the parity is a real error-correcting code; noise corrects nothing by itself. Details below.

## The two codes

Each code ran every set of the plan in full size: 24,320 arm rows per code. The first code ran on the processor only and lost no row. The second code ran partly on the graphics card (0.04 s per arm row against 15 s on one processor thread) and lost 4 of 5,120 rows at twice the noise and 0.40 ps, none at thermal noise. The blind recount of the second code confirmed every count (2,261 whole numbers, 0 differ). The blind recount of the first code confirmed every count as well (1,436 counts and facts compared, 1,435 equal; the one difference is a list of places, not a count), and ran 2,973 stored rows again with the code's own engine (largest difference 7e-13).

Counts are "wrong of reads", first ; second, at thermal noise. "Nearest" is the nearest count; "parity" is the parity rule (sign input only). F is from the test reads, for the nearest count; with parity it is twice as large.

| set | cells per read | wrong, nearest | wrong, parity | F |
|---|---|---|---|---|
| held weights, sign input, 0.85 ps | 1 | 0 ; 0 of 16,384 | 0 ; 0 | 33.8 ; 34.0 |
| | 16 | 0 ; 0 of 1,024 | 0 ; 0 | 8.1 ; 8.6 |
| | 64 | 0 ; 0 of 256 | 0 ; 0 | 4.5 ; 4.2 |
| held weights, sign input, 0.40 ps | 1 | 0 ; 0 of 16,384 | 0 ; 0 | 24.2 ; 24.9 |
| | 16 | 0 ; 0 of 1,024 | 0 ; 0 | 6.0 ; 6.2 |
| | 64 | 1 ; 2 of 256 | 0 ; 0 | 2.9 ; 3.1 |
| held weights, bursts on or off, 0.85 ps | 1 | 0 ; 0 of 16,384 | - | 32.8 ; 32.9 |
| | 16 | 0 ; 0 of 1,024 | - | 8.0 ; 8.2 |
| | 64 | 1 ; 0 of 256 | - | 3.9 ; 4.0 |
| held weights, bursts on or off, 0.40 ps | 1 | 0 ; 0 of 16,384 | - | 23.1 ; 23.5 |
| | 16 | 0 ; 0 of 1,024 | - | 5.9 ; 5.9 |
| | 64 | 1 ; 1 of 256 | - | 3.0 ; 2.9 |
| swapped weights, sign input, 0.85 ps | 16 | 0 ; 0 of 512 | 0 ; 0 | 7.9 ; 8.5 |
| swapped weights, sign input, 0.40 ps | 16 | 0 ; 0 of 512 | 0 ; 0 | 6.1 ; 6.1 |
| arms 1 % unequal, no trim, 0.85 ps | 16 | 0 ; 4 of 512 | 0 ; 0 | 2.9 ; 2.6 |
| | 32 | 9 ; 14 of 256 | 0 ; 0 | 2.1 ; 1.9 |
| arms 1 % unequal, no trim, 0.40 ps | 16 | 8 ; 15 of 512 | 0 ; 0 | 2.4 ; 2.3 |
| | 32 | 16 ; 27 of 256 | 0 ; 0 | 1.8 ; 1.7 |
| two bits per slot, signed sizes, 0.85 ps | 16 | 4 ; 4 of 512 | 0 ; 0 | 2.7 ; 2.7 |
| two bits per slot, signed sizes, 0.40 ps | 16 | 24 ; 26 of 512 | 0 ; 0 | 2.0 ; 2.0 |
| two bits per slot, sizes from zero, 0.85 ps | 16 | 1 ; 5 of 256 | - | 2.7 ; 2.6 |
| two bits per slot, sizes from zero, 0.40 ps | 16 | 6 ; 6 of 256 | - | 2.2 ; 2.2 |

- **Twice the noise, 16 cells, held weights:** sign input 0 ; 0 of 512 and 1 ; 0 of 512 ; 504 with the nearest count, 0 with parity; bursts on or off 0 ; 0 of 512 and 2 ; 0 of 512 ; 486.
- **F falls as one over the root of the number of cells**, as the design program had predicted before either code counted (stored 04:16:46). Its predicted spreads lie within a few per cent of both codes' in every set.
- **The cell without noise:** arm N gives minus arm P (to 4e-10 steps ; exactly). Clock histories leave at most 1.3e-5 steps. A weight that changes leaves at most 0.0014 / 0.0020 steps in the next slot. With the weight on the inner S gate alone the cell keeps 0.98 / 0.96 of its step in both codes.
- **Where the codes differ.** (a) The steps differ by 1.0 %, as in Part VII. (b) At 0.40 ps the second code's spread of one cell is 2 to 3 % smaller (3.9 chance errors in the largest set). (c) In the second code the read of a held arm differs from slot to slot by up to 0.0015 steps, because a slot is 14.49 carrier periods long; in the first code by 5e-6. On a row of 16 without noise that is 0.005 steps against half a step to the next count. The cause in the two programs is not traced yet.
- **The trim:** both codes find the shift of the inner gate that brings a zero cell back to zero in 15 of 16 cases, and the shifts agree within 5 %. One trim per arm does not serve both level sets.
- **A zero is a bounded count.** 0 wrong of 1,024 bounds the rate at about 0.3 %. Rates far below that are Gaussian estimates from F. Both codes see a few more large deviations than a Gaussian gives.

## What one program each adds

**The design program** (first sitting, on the processor).
- It reproduced all 21 numbers of the cloud record that it checked. The record's "0 wrong of 4,000 rows" rests on 45 independent rows, so they are not 4,000 trials.
- With held weights a slot of 6 / 5 ps would do; swapped weights need 10 to 12 ps. A read over three carrier periods fits the present slot and gives 1.46 / 1.58 times the F.
- A trim on the longer arm brings the fixed error of a row of 16 from 0.165 / 0.191 to 0.017 / 0.023 steps. An error of 10 mV on the inner gates equals the thermal noise.
- Gaussian estimates at one wrong read in 10^9: the sign input with parity allows 131 / 66 cells on a read, bursts on or off 30 / 14, two signed bits 13 / 6.
- Its choice: rows of 16, the sign input with parity, the weight on the inner gate alone, the longer arm trimmed, a read over three periods. Its budget of all errors leaves an F of 11.3 / 9.0 with parity. It added the errors in squares and ran none of them together; the paused card sitting is to run them together.

**The physics check** (one kinetic program, a field calculation, arithmetic on published devices).
- A cell as to be built: step 0.556 / 0.375, electrons at 570 to 730 K, F 18 / 12 for one cell (Part VII had 24 / 16 by arithmetic). A row of 16 hot cells has F 9 / 6 with parity, and 13 / 9 with a read of three periods.
- Two bits per slot need a table measured on the hot arm, and then miss Part III's line with a read of one period.
- The row as a line, the reader and the source: points 7 and 8 above. With a perfect reader one read of a row of 16 on one tap lasts 61 / 139 slots at one wrong read in 10^9; on four taps 21 / 47.
- No published switch puts data on a 1-THz burst once per slot (69 GBd). With held weights and reads of 1 to 2 ns about 1 GBd is enough.
- Holding a weight is easy: a latch between two rails. A trim needs about 5 bits per cell and has no holder yet.
- Swapped weights: a unit of 256 cells takes 3.5 Tbit/s, so 4.5 units per 2-TB/s memory stack, and it needs 450 / 250 times its own area for cooling.
- Tiers: vertical connections are fine enough. The wave itself cannot pass from tier to tier; it lacks a factor of 22 / 46 or more.

## The machine (design arithmetic; first sitting, with the independent check's corrections)

The first sitting was written before either code had counted and before the physics check. The independent check rebuilt its arithmetic with programs of its own: the workload passed 11 of 11 tests, dot products through the unit are bit-exact in 11 versions, and 270 of 270 machine numbers agree. Its 36 findings (11 errors, 17 doubts, 8 minor) are about sentences. The second sitting that would bring the machine up to the round's numbers is on hold by the author's word.

- **Held weights:** point 9 above. On one stream the bound set by the memory rises from 369 to 1,219 tokens per second (3 TB/s, 32 k of context).
- **Swapped weights:** 5 to 7 units are enough, and the memory sets the speed, as in Part III. In between: if 16 tokens of one prompt share one loading, the unit reaches 30 % of the held rate (the check's number; the first sitting had 87 %).
- **The KV cache as input:** scores against cached keys held as trits in the gates come out exact in the arithmetic. A cached value held as one analogue gate level keeps only 10 to 19 dB.
- **The digital version is exact only while no read is wrong.** A token has about 10^10 reads. With the design program's tight and middle tolerances, a trim and an ideal reader the expected wrong reads per token are far below one. With loose tolerances at 0.40 ps about 6,200 wrong reads per token are expected, where the first sitting printed "exact" (check).
- **Slots per read with Part VII's reader:** a row of 16 needs 14 to 15 slots at 0.85 ps if Part III's pass line is the yardstick, which allows about 520,000 wrong reads per token; for less than one wrong read per token it needs 34 to 36 slots, and up to 77 at 0.40 ps (check).
- **The electronics behind the readers** still need 248 full adders per 32 products behind comparators, exactly Part III's adder tree. Part VII's objection holds: the electronics that read every row could do the arithmetic themselves.
- **The analogue versions against the pass line of 42.5 dB:** two bits per slot gave 49 dB at 0.85 ps and 27 dB at 0.40 ps with cold arms, and fail with arms 0.5 % unequal; with the physics check's hot arms they miss the line at 0.85 ps too (check). One slot per activation keeps 18 to 22 dB of a dot product.
- **Tiers:** 64 tiers of 4 cm2 and 4 more for the output head. The zigzag can carry data but not the wave (a 1-THz line loses 22 to 171 dB across a tier). Stacking saves no traffic and no reads.
- **Energy per token, three accounts that are not yet on one footing:** the first sitting's 1.5 to 8.9 J for the reads with Part VII's stage of about 1 W; the physics check's 0.09 to 1.4 J at the devices and 2.6 to 56 J from the supply at a source efficiency of 0.2 %; the arms' clock alone 0.04 / 0.07 J. A graphics card: 1.95 J (Part III, external).

## What errors do (a small ternary network; one program, checked by a second)

The test bed is a ternary network of 2.75 million parameters, trained on this computer on the series' own papers. It is not the 27-billion-parameter model of the request, which was not run. What holds here need not hold there.

- **Damage.** The network's own output is fixed only to a KL divergence of about 1e-4 (its 8-bit activation blocks). Wrong counts in rows of 16 stay at that floor up to a rate of about 3e-5 per read; at 1e-3 the KL is 1.6e-3, at 0.1 it is 0.15. One slot per activation with the arms' own noise changes the top byte at 2.8 to 5.6 % of positions (4.9 and 7.2 % with the physics check's hot arms).
- **Random seeds.** A noisy last read is not a sampler: the best normal noise leaves a KL of 0.028 from true sampling at temperature 1, and the unit's own noise is 14 to 33 times too small. Noise inside the network is not a temperature. A seed gives the same output again (160 of 160 runs); noise does not (0 to 1 of 160). Not tested: using the noise as random bits for an ordinary sampler.
- **Error correction.** The parity is a real code: at 0.25 steps of read noise it cuts wrong reads from 4.6e-2 to 6.3e-5, and a read repeated when the parity is wrong cuts them to 2.1e-9 at 1.05 reads per result. The network damps errors but removes none. Noise corrects nothing by itself.
- **Training with the errors switched on.** The first sitting's short run did not win the loss back. The check's longer runs (6 seeds, 1,500 steps, on the card) did: the network trained with noise is better under that noise. So the first sitting's sentence holds only for its own short run.
- The check found two more sentences of the first sitting wrong (which block matters most; "not one wrong read in 1.1e11", which is a normal estimate and no run).

## Against the expectations written before the round (plan, Section 10)

| no. | expectation | result |
|---|---|---|
| 1 | steps within 3 % of Part VII's; N is minus P; histories below 0.005 steps | holds (within 0.6 %) |
| 2 | F as one over the root of K; no wrong read at 16 cells; rows of 64 fail with the nearest count at 0.40 ps | holds; rows of 64 also give single wrong reads at 0.85 ps |
| 3 | unequal arms: 0.15 to 0.2 steps on a row of 16; 1 to 2 % wrong with the nearest count; none with parity | holds; 0 to 0.8 % at 0.85 ps and 1.6 to 2.9 % at 0.40 ps |
| 4 | swapped weights count as held ones | holds |
| 5 | two bits per slot: signed sizes with parity work, sizes from zero fail at 16 cells | holds |
| 6 | one slot per activation keeps 27 to 30 dB | holds |
| 7 | a published reader reads only single cells in a slot; a row of 16 needs a read at least a hundred times longer | does not hold as written: pairs can be read at 0.85 ps; a row of 16 needs 21 / 47 slots on four taps |
| 8 | held weights take 5.67 GB per token out of the traffic; with published electronics the energy is not below a graphics processor's | holds |
| 9 | the small network: six statements on damage, seeds and correction | five hold; a noisy last read is close to sampling only for the best normal noise with a filter, not for the unit's own noise |

## Not done

- **On hold by the author's word:** the second sitting of the machine arithmetic (the check's findings worked in; the error model with the two codes' and the physics check's numbers; the unit with taps, long reads and a slow input; one energy account by part; what each outer part would have to reach; a comparison with published chips that hold their weights beside the arithmetic).
- **Paused, to continue at 13:00 JST:** the two sittings on the graphics card. The design program: the plan's sets in full size with its own rows, all errors of its budget drawn at once, the chosen unit run as a whole, long reads for one slot per activation. The error test: 45 of its 196 cases that the first sitting never reached, and two larger networks.
- No lane has joined the row as a line with the two codes' rows. Correlated errors (a clock line, a reader's scale) are in no lane. No circuit was simulated. The cause of the second code's slot-to-slot difference is not traced.
- The language model of the request was not run and its weights were not downloaded.

## For the record

- The round began on the processor, because Windows refused to load the graphics library in the night. After the author changed the setting, the second code's lane was stopped at 08:11 and started again at 08:13 on the card (plan, amendments A1 and A1a). The two card sittings were started at 10:23 and 10:27 and stopped by the orchestrating session at 10:46 to keep the usage window for the recount and the check.
- Two subagents reported that a system note named Claude Opus 5.5 in place of Opus 5.6 during their work: the error test's first sitting (from about 05:13) and the independent check (at 11:16).
- Every lane's report ends with its failed tests and rule breaks. The common ones: a fourth processor thread for short times, looking at logs instead of waiting, and listings of running programs that showed other lanes' program names (no lane reports that it opened another lane's files against its rules).
- The orchestrating session's comparison of the two codes: `merge\compare8.py`, `merge\COMPARE8.md`, `merge\compare8_codes.json`.

## Addendum, 27 December 2026, 19:48 JST: the later sittings

After the summary above five more sittings ended, three of them after the author's words of the afternoon (the plan's amendments A2b to A4). They put the machine's energy on one footing and add two alternatives to the electronic reader. This addendum is a summary too, not a source.

**One slip of the summary is corrected here.** The 61 / 139 slots for a row of 16 on one tap belong to the physics check's reader of published parts, not to a perfect reader.

### A. The machine, second sitting (`arch2`; design arithmetic, one program; it supersedes the first sitting where the two differ)

- **The unit now:** a row of 16 is read as four taps of 4 cells; each tap is decoded by itself and logic adds the four counts. A read takes 6 / 12 slots (8 / 21 without a trim).
- **Energy per token with published parts** (32 k of context, less than one wrong read per token, 1-THz power at 0.2 % of the supply): 7.1 / 14.4 J with a trim, 9.4 / 25.1 J without. 94 / 93 % of it goes into the oscillators of the 1-THz mixers.
- **Beside it:** a graphics card 1.95 J (Part III, external; 1.55 and 0.81 J inferred for the new model); published chips that hold their model beside the arithmetic about 0.05 J (a maker's claim) and 0.20 J (the best measured), both scaled to this model by the lane; the arms' clock alone 0.044 / 0.073 J.
- **Held, shared and swapped weights cost the same within 3 %.** Held weights save 0.18 J of traffic per token, but the reads cost 39 / 79 times that. Power bounds the speed: at the card's 253 W the unit gives about 36 / 18 tokens per second; the card gives 130 to 163.
- **To equal the card, one of these alone would do:** a source of 0.8 / 1.6 %, mixers with 0.34 / 0.10 mW of oscillator power, or a reader 3.9 / 8.0 times faster at the same power. To equal the best chip all outer parts together would have to improve 150 / 305 times.
- **Analogue versions:** two bits per slot take 4.8 / 5.6 times the energy; one slot per activation is stopped by fixed errors at 34 / 33 dB (the line is 42.5 dB).
- **Changed against the first sitting:** "exact" is replaced by expected wrong reads per token; the stage of about 1 W (1.5 to 8.9 J) is dropped; hot arms have F 18 / 12; 16 tokens of one prompt reach 30 % of the held rate; the held version takes 356 cm2. Of the independent check's 17 findings on the machine all are taken but one conclusion.

### B. The design program on the graphics card (`design\REPORT_G.md`; one program)

- **The chosen unit run as a whole** (rows of 16, the sign input with parity, the weight on the inner gate, a read over three periods): F with parity 24.7 / 19.0 with equal arms and 12.3 / 10.6 with the middle class of errors and a trim; no wrong read in 4,096 per case.
- **The plan's sets in full size:** 140 of 140 counts of wrong reads lie inside the ranges predicted before the codes ran.
- **All errors at once:** the budget's F holds (0.95 to 1.01 of it in 12 cases). Its rates of rare wrong reads do not hold where arms are trimmed: with loose tolerances and parity 4.3e-5 / 9.9e-6 per read, not 1e-9 / 1e-8.
- **The far tail:** 4,352 reads of 128 cells per case follow a normal distribution.
- **One slot per activation:** equal arms reach 42.5 dB with a read of 32 / 51 carrier periods; with arms that scatter by 1 % and are trimmed, no read length reaches it (33.2 / 36.6 dB).
- F of a cell over all slots is 33.96 / 24.45, so the largest row at one wrong read in 10^9 is 123 / 64 cells (the first sitting had 131 / 66).

### C. The error test on the graphics card (`err\REPORT_G.md`; small ternary networks, one program)

- Three networks of the same kind: 2.75, 9.0 and 21.2 million parameters. None is the model of the request, and nothing is extrapolated to it.
- All 196 cases of the first sitting now have a result or a placement, and all 21 findings of the independent check on this lane are taken.
- With the physics check's hot arms, one slot per activation changes the top byte at 5.0 / 7.4 % of positions.
- **What moves with the size:** one wrong read costs less as the network grows (KL 8.8e-4, 3.7e-4, 1.8e-4); the 8-bit activation blocks are not a fixed floor (KL 1.4e-4, 1.1e-3, 5.8e-3). **What does not:** wrong counts at rates of 1e-7 to 1e-3 cost the same within about 25 %; a noisy last read is no sampler and noise inside is no temperature in all three.
- Training with the errors switched on from the first step (two seeds) does not win the loss back at 10 dB. The independent check's longer fine-tune had gained a little; that is not reproduced from the first step.

### D. Part IV's 2-THz pump in the unit (`pump`; Part IV is external; one circuit model, extended, and arithmetic)

The author's sentence: "Please include the 2-THz pump from Part 4 in place of them." Part IV's pumped pairs of resonant-tunnelling diodes were worked out in the place of the electronic read chain.

- **With what is published the pumped version costs far more.** A pair takes 0.01 to 0.18 mW at 2.15 THz; a chip gives 0.6 uW near 2 THz. With the wall-plug efficiency of that kind of source (0.8e-6) a token would cost 1,110 / 3,880 J (taps of 4 cells) or 376 / 912 J (taps of 2).
- **With a pump source without loss** a token would take 0.16 / 0.26 J (taps of 4) or 0.13 / 0.14 J (taps of 2), memory and host included. The graphics card's 1.95 J would be met at a source efficiency of 0.05 / 0.18 % or 0.017 / 0.040 %, which is 210 to 2,300 times better than the published kind.
- **Where the gain comes from:** nearly all from the pair as the reader of a tap, little from the pair as the source of a clock line (one pair feeds 3 / 2 cells). A reader pair works only if its damping, supply and pump are set for the arms; then 0 of 260,000 taps were read wrongly in the circuit model, and 16 of 16 signs were right on kinetic arms without noise.
- **What it does not change:** the adding stays in logic (even with a free pump the pairs and latches take 270 to 1,010 times the energy of Part III's adder tree), and a hop between tiers carries one sign, not a number.
- **The cloud record on the pair:** every claim that could be tested came out again; "13 to 15 times the arm's own noise" is about 10 with this round's hot arms. The lane reports one slip in Part IV, Section 6.3 (the pair takes 0.022 mW from the pump; it does not give 0.006 mW back): to be verified before the paper says so.

### E. A reader by light (`photon`; arithmetic on published devices; it checks the record of a second cloud task)

- The record's arithmetic is right (18 of 19 statements come out again). Two of its inputs differ from this study: the row is 28.15 um long, not 21.95, and as drawn the strip gives 1.47 / 1.01 mV per count.
- **Light cannot take the decision of a tap in one slot:** with the measured modulator it is too weak by a factor of 280 to 8,300. Stretched until it works, a read lasts 170 to 1,500 slots and costs 33 to 350 J per token from the supply, 5 to 24 times the electronic reader.
- With the best value named for its class of modulator and ideal light it draws level with electronics; the card's 1.95 J would need a modulator of 8 to 27 V um, which nobody has shown.
- Carrying decided reads by light costs 0.018 to 0.77 J per token and saves nothing: 99 % of the unit's energy is spent before the decision.

### The three readers, per read of a tap of 4 cells

| reader | at the device, pJ | from the supply, pJ |
|---|---|---|
| electronics of published parts | 2.1 / 2.5 | 132 / 263 |
| Part IV's pumped pair | 0.71 / 1.3 | about 8,700 / 26,000 with the published kind of pump source |
| light, measured modulator | 31 to 120 / 68 to 270 | 450 to 1,800 / 980 to 3,900 |

### What this does to the ten points

Points 1 to 7 and 9 stand. Point 8 stands with the second sitting's numbers (a read of 6 / 12 slots on four taps, each decoded by itself). Point 10 stands and is sharper: with published parts the unit takes 7.1 / 14.4 J per token against 1.95 J for a graphics card. The best case on paper is Part IV's pumped pair as the reader, at 0.13 to 0.26 J per token, and it needs a 2-THz source that is 210 to 2,300 times more efficient than what is published.

### For the record

- Times: the second sitting of the machine 17:01 to 17:43; the pump lane 17:15 to 19:37 (a first start at 17:09 was stopped when the cloud record arrived); the photonic check 19:16 to 19:42; the design program's card sitting 16:56 to 19:09; the error test's card sitting 16:55 to 19:46 (with 20 minutes in the morning).
- A third subagent reported a system note that named Claude Opus 5.5 in place of Opus 5.6 during its work (the error test's card sitting).