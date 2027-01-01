# Blind recount of the first code of round 1 (Part VIII)

Written by a subagent (Claude Opus 5.6) on 27 December 2026. Recounted: the first code's stored arm rows and its `result8_first.json` of 10:56:26 JST (SHA-256 `5667b48d1c5e...`).
Label of every number: *in-model, one code, recounted*. "In-model, two codes" also needs the second code and its recount. Pairs of numbers are for 0.85; 0.40 ps. Noise scale 1 is thermal noise.

## Answers

**1. Every count of the first code is confirmed.** My recount was stored with its hash before I opened any reader or result of the driver. Of 1,436 counts and facts in `result8_first.json`, 1,435 are the same. The one that differs is a
list of places, not a count (point 4). The 3,535 other numbers agree to rounding or differ for a known reason. No arm row was lost.

| wrong reads, thermal noise unless said otherwise | 0.85 ps | 0.40 ps |
|---|---|---|
| row of 16, sign input, plain and parity | 0 of 1,024 | 0 of 1,024 |
| row of 16, bursts on or off | 0 of 1,024 | 0 of 1,024 |
| row of 16, sign input, weights that change in every slot, plain and parity | 0 of 512 | 0 of 512 |
| row of 32, sign input; bursts on or off, plain | 0; 0 of 512 | 0; 0 of 512 |
| row of 64, sign input; bursts on or off, plain | 0; 1 of 256 | 1; 1 of 256 |
| row of 16 at twice the noise, sign input; bursts on or off, plain | 0; 0 of 512 | 1; 2 of 512 |
| row of 16, unequal arms (1 %), plain; parity | 0; 0 of 512 | 8; 0 of 512 |
| row of 16, two bits with signs, plain; parity | 4; 0 of 512 | 24; 0 of 512 |
| row of 16, two bits from zero | 1 of 256 | 6 of 256 |
| row of 16, one slot per activation (no count: signal over error) | 29.0 dB | 27.1 dB |

With the parity decoding no read is wrong in any set, at any K and at either noise scale (K up to 64; 32 with unequal arms, 16 with two bits).

**2. Where the confirmed numbers contradict the plan's expectations (Section 10).**

- **Expectation 3.** With unequal arms the plain decoding misreads 0 of 512 rows of 16 at 0.85 ps, not 1 to 2 %. Arithmetic from the table of held arms gives 0.45 % (my own random rows; the driver has 0.44 %). At 0.40 ps it is 8 of 512, 1.6 %, as expected.
- **Expectation 2.** Rows of 64 with the plain decoding also fail at 0.85 ps: 1 of 256 with bursts on or off, 1 of 128 with weights that change.
  F of a row of 16 is within 10 % of 8.1; 5.8 only for some sets if it is taken as the plan defines it: 8.61; 6.68 with the sign input, 8.91; 6.16 with bursts on or off. These come from 64 reads each and have a chance error of 9 %. With weights that change it is 10.38; 5.89 (32 reads each, chance error 12 %). From the test reads (1,024 each, 512 with changing weights) it is 8.12; 5.98, 8.04; 5.86 and 7.88; 6.08, all within 5 % of 8.1; 5.8.
- **Expectation 1.** N gives minus P to 3.9e-10 steps, not to rounding. This matters for nothing.
- **Cloud record, as the plan quotes it.** The design program's step is 1.4; 1.1 % larger than this code's. The first slot after a change of weight is off by 0.0020 steps at 0.40 ps, not 0.0016.

Expectations 4, 5 and 6 hold.

**3. The rows follow the plan, and they can be made again.**

- 57 checks of trits, level sets, zero cells in turn, inputs, clock factors, slot 0, seeds and twins: none failed. The count of every signed read has the parity of its number of nonzero weights (210,304 reads).
- All 22,400 rows with noise have different seeds, and each seed follows the formula in the driver's notes. The trits, inputs and length errors of all 760 groups came out the same when I drew them anew.
- 2,973 stored rows were run again with the code's own engine (Table 7): 394 random ones from every kind of row, and all rows behind the wrong plain reads at thermal noise. The largest difference of an output is 7.1e-13, the rounding of the stored 12 digits. So these wrong reads are no accident of a file.
- Six stored rows with noise also came out the same (7.0e-13) through Part VII's slow engine `sim8.py`, with random numbers drawn by my own lines.

**4. What differs between the driver and the recount, and why.** None of it changes a count.

| place | driver | recount | cause |
|---|---|---|---|
| `result8_first.json`, R-OO-40, K = 16, scale 2: list of the places of the wrong reads | 1 place | 2 places (missing: read 31, slot 12, v = -0.491, count -1) | `sets8.py` line 152 cuts the list to 200 entries before line 157 takes out those that only the parity decoding got wrong. The count beside it (2) is right |
| T0: step, axis, u(g), w(g), g_1, g_2 | - | up to 9e-7 steps, 5e-5 degrees, 2e-7 in g | the driver takes the held outputs from slot 3 at g = +1, I take the mean of slots 1 to 3 and both signs. With its choice my numbers are its numbers (1e-14) |
| T0: largest speed | 0.3425; 0.3598 | 0.3508; 0.3666 | the driver leaves out the rows with the weight on the inner gate alone and gives them apart |
| `REPORT.md`, held arms: two entries | 0.4502; 0.3483 | 0.4501; 0.3484 | arm P at g = +1 alone against the extreme of all four rows |
| "works" for S-SG at K = 64 | left open | "yes", with a note | the plan asks for a noise-free read, and there is none. The driver is right to leave it open |
| `table8.json`, `u_of_one_third` | 0.42041; 0.39261 | 0.42060; 0.39273 | a straight line between two points of the table against the monotone curve. No count uses it |

**5. What the text for the paper should change or watch.**

- **Claim 29 is incomplete.** "Lowest density 0.37; 0.35" with thermal noise leaves out the unequal arms. With set U it is 0.35; 0.35 (0.3517; 0.3481).
- **Say which F.** The driver's answers and its Table A use the test rows, the plan's definition uses the tuning rows. For K = 16 with the sign input that is 8.12; 5.98 against 8.61; 6.68. They agree within chance, but the two codes must be compared by the same one. Table 1 has both.
- **One trim is not sharp.** For an arm P that is 1 % too short at 0.85 ps the zero-low cell reads zero at two shifts, -0.244 and -0.137, and stays within 0.002 steps of zero between them. The driver gives -0.137 alone, the smaller shift. The upper end of "0.044 to 0.137 per 1 %" (claim 22) rests on this flat case.
- **"4.3 times the rms"** (two wrong reads of 64 cells at 0.85 ps) and the table of far-out reads take the root of K times the rms of one cell. `REPORT.md` does not say so. By the rms of those reads themselves they are 4.1 and 3.9 times out, and 1 read of 1,920, not 2, lies beyond 4 times.
- **Single wrong reads are single events.** 1 of 256 stands for a share between 0.01 and 2.2 % (95 %), 0 of 1,024 for less than 0.3 %. The 512 reads of 16 cells in set U come from 32 rows with different arms, so they say less than 512 independent reads. Reads of different K are made of the same arm rows.
- In the driver's table of noise against the size of the burst, "0" for A8 means sizes up to 0.01; A8 has no slot without a burst.
