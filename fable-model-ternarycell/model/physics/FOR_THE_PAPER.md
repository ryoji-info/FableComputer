# For the paper: lane physics (draft text, tables, claims)

700 words. Labels as in the list of claims. Written by a subagent (Claude Opus 5.6) from the stored results of this lane.

Nothing of this section was run in the two codes. It holds for hot arms as to be built and rests on one kinetic program, a field calculation and arithmetic on published devices. Two values with a stroke are for 0.85 ps / 0.40 ps.

**The hot cell.** A cell of weight +1 reads 0.556 / 0.375 of the rest density, with electrons at 570 to 730 K. No burst reads nothing; a burst with the opposite sign reads the exact negative. The heat of the slot before changes a step by 0.2 / 0.1 % with 2.5 ps of cooling and by 1.3 / 0.3 % with 5 ps; with the sign as input every slot has the same heat. With noise in the kinetic program a hot cell has an F of 18 / 12 (Part VII's arithmetic: 24 / 16), and a row of 16 with the sign input and the parity 9 / 6. Of 56 reads of such rows, cell by cell with noise, none was wrong.

**Two bits per slot.** Smaller bursts leave the electrons cooler, and the arm falls out of tune: a third of a step needs 0.35 / 0.29 of the clock, where the fluid says 0.26 / 0.28. With the right table a row of 16 has an F of only 3.5 / 2.3 in a read of one period, and 1 in 2,100 / 1 in 50 reads are wrong.

**A row is a line, not a point.** Sixteen cells side by side are 28 um long. On the read strip of the drawing a quarter of the 1-THz wave is 7 um, on a strip with a thick metal head 16 to 22 um. So the cells do not count alike: without any noise the count is wrong by 0.4 to 3.6 steps rms. A row of 16 needs a tap for every four cells, or a size and phase set on every clock line.

**The reader sets the time.** With Part VII's mixer and amplifier one slot is enough for one cell (F 7.8 / 5.3) and barely for two (5.1 / 3.5). A row of 16 takes 61 / 139 slots on one tap, or 21 / 47 on four, for one wrong read in 10^9 (Table A). Weights that stay in the gates leave time for this. The clock can then stay on, its sign turns at about 1 GBd in place of 69, and a converter for the 17 possible counts exists.

**The clock costs more than the arithmetic.** The best source found near 1 THz turns 0.2 % of its supply power into waves. At that rate the published mixers and their oscillators cost 2.6 to 56 J for one token of the 27-billion model. The arms' own clock, with a perfect reader and one slot per read, costs 0.04 / 0.07 J. A whole graphics card takes 1.95 J per token (external, Part III). So with published parts the unit loses. Nor can the clock cross a matrix: published lines lose 6 to 43 dB over 5 mm, so every unit needs its own source.

**Holding the weights is the easy part.** The two levels of an inner gate are 1.25 fC apart, about 7,800 electrons. A latch between two rails of 158 and 617 mV holds them and fits under an arm. A level that nothing drives would not last: with published fits, tunnelling through 5 nm of perfect hBN takes 5 mV within 20 to 90 minutes. The trim of unequal arms is harder: about 5 bits in every cell.

**Swapped weights and tiers.** At one slot per read a unit of 256 cells swallows 3.5 Tbit/s of weights, so a memory stack of 2 TB/s feeds four; with slow reads a hundred. But a unit that always runs gives off 0.7 / 0.4 W with its readers. Even with the best published cooling it needs 450 / 250 times its own 356 um². Connections between tiers are fine enough. The wave itself cannot climb: a row of 16 gives a gate half of the next tier 1.5 / 1.0 mV per count where it needs 104 / 151 mV.

**Table A.** What a reader of published parts makes of a row of K cells (sign input with parity; Part VII's mixer and amplifier, one tap, load 0.5 fF; hot arms, lane design's middle budget of fixed errors; Gaussian). F and wrong reads for one slot, 10, 100 and 10,000 slots per read (field calculation and arithmetic on published devices).

| friction | K | 1 slot | 10 slots | 100 slots | 10,000 slots | arms alone, one slot, read over 3 periods: F |
|---|---|---|---|---|---|---|
| 0.85 ps | 1 | 7.8 (6 x 10^-15) | 23.0 (below 10^-20) | 47.6 (below 10^-20) | 59.5 (below 10^-20) | 52 |
| 0.85 ps | 2 | 5.1 (4 x 10^-7) | 15.0 (below 10^-20) | 32.5 (below 10^-20) | 42.1 (below 10^-20) | 37 |
| 0.85 ps | 4 | 3.0 (3 x 10^-3) | 9.0 (2 x 10^-19) | 21.1 (below 10^-20) | 29.7 (below 10^-20) | 26 |
| 0.85 ps | 8 | 1.6 (0.10) | 5.0 (5 x 10^-7) | 12.9 (below 10^-20) | 20.9 (below 10^-20) | 18 |
| 0.85 ps | 16 | 0.9 (0.39) | 2.7 (8 x 10^-3) | 7.4 (1 x 10^-13) | 14.7 (below 10^-20) | 13 |
| 0.85 ps | 32 | 0.4 (0.66) | 1.4 (0.17) | 4.1 (5 x 10^-5) | 10.3 (below 10^-20) | 9 |
| 0.40 ps | 1 | 5.3 (1 x 10^-7) | 16.1 (below 10^-20) | 37.2 (below 10^-20) | 51.7 (below 10^-20) | 37 |
| 0.40 ps | 2 | 3.5 (6 x 10^-4) | 10.5 (below 10^-20) | 25.2 (below 10^-20) | 36.5 (below 10^-20) | 26 |
| 0.40 ps | 4 | 2.0 (4 x 10^-2) | 6.3 (4 x 10^-10) | 16.0 (below 10^-20) | 25.8 (below 10^-20) | 18 |
| 0.40 ps | 8 | 1.1 (0.26) | 3.5 (5 x 10^-4) | 9.6 (below 10^-20) | 18.1 (below 10^-20) | 13 |
| 0.40 ps | 16 | 0.6 (0.56) | 1.8 (0.07) | 5.4 (9 x 10^-8) | 12.7 (below 10^-20) | 9 |
| 0.40 ps | 32 | 0.3 (0.76) | 0.9 (0.34) | 2.9 (4 x 10^-3) | 8.8 (2 x 10^-18) | 6 |

**Table B.** The parts around a unit: `p8_table.md` (15 lines, in the form of Part VII's Table 15).

## Claims

| claim | label | file: key |
|---|---|---|
| step of a hot cell 0.5556 / 0.3747; 570 to 730 K; 42 / 69 uW per cell | kinetic check, one program | `cl_k0_check.out; p2_cell8_A_*.json: S, T, P` |
| the opposite sign reads the exact negative; no burst reads zero; heat of the slot before 0.2 / 0.1 % (2.5 ps) and 1.3 / 0.3 % (5 ps) | kinetic check, one program; equal in the cloud task's run and here | `cl_k1_85_read.json, cl_k1_40_read.json` |
| F of a hot cell 18.0 / 12.1 from noise in the kinetic program (one period), 26.1 / 18.3 (three periods) | kinetic check with noise, one program; chance error 3 to 5 %; a second form of the friction's noise changes it by 2 to 3 % | `p2_noise_summary.json; tests t_noise_rest.json, t_noise_fdt_*.json, t_noise_form8.json` |
| a third of a step needs 0.348 / 0.290 of the clock in the hot arm (fluid 0.258 / 0.279); at a quarter of the clock the step turns by 40 / 42 degrees (fluid 10 / 12) | kinetic check, one program; fluid: design program | `p2_cell8_A_85.json, p2_cell8_A_40.json; ..\design\clock_table8.json` |
| 56 reads of rows of 16 hot cells with noise, sign input, parity: 0 wrong ; one fixed scale (0.87 / 0.88) serves strips that are not held | kinetic check with noise, one program; a count, not a rate | `p2_rows_summary.json: held/16, open` |
| two bits per slot in hot arms: a row of 16 has F 3.49 / 2.33, wrong reads 4.8e-04 / 2.0e-02, which alone leave 44 / 28 dB | kinetic check with noise, one program; the rate is arithmetic from the measured spread (Gaussian) | `p2_rows_summary.json: two_bits, two_bits_arms` |
| a row of 16 is 28 um; quarter wave 7 to 22 um; count wrong by 0.4 to 3.6 steps; 4 to 7 cells per tap | field calculation and arithmetic (metal and return path estimated) | `p3_line8.json: rows, largest_K; test t_line8.out` |
| mV per count; the exchanged halves cancel the clock on the strip; a slit off by 1 nm leaves 0.04 / 0.09 steps per cell | field calculation, one program | `p3_field8.json: mV_per_count, clock_pickup` |
| one slot for one cell, barely two; 61 / 139 slots for a row of 16, 21 / 47 with four taps | arithmetic on published devices | `p3_reader8.json: table, wanted` |
| 2.6 to 56 J per token at the supply; 0.04 / 0.07 J for the clock alone | arithmetic on published devices (0.2 % at 0.86 THz: Ngo and others 2025, abstract) | `p3_reader8.json: wanted/supply_per_token_J, ideal_reader_one_slot` |
| one source of 2 mW feeds 3.0 / 1.8 lines of 16 cells; lines lose 6 to 43 dB over 5 mm | arithmetic on published devices | `p4_lines8.json: sources, losses` |
| data on a 1-THz carrier: tens of Gbit/s; 1.2 Gbit/s on an oscillator at 0.86 THz; 69 GBd not published | published work (abstracts); a search, not a review | `sources.md: 5, 10, 31, 32, 35` |
| 1.25 fC, 7,800 electrons, 17 electrons per mV; a latch holds; tunnelling takes 5 mV in 20 to 90 minutes with the published fits | arithmetic on published devices | `p5_hold8.json: inner, tunnelling, holders` |
| 3.5 Tbit/s per unit, 4.5 units per memory stack; pitch 3.3 um needed, 0.2 to 0.4 um published | arithmetic on published devices | `p67_8.json: P6, P7` |
| the wave from tier to tier lacks a factor 22 / 46 (usual count, one cell) to 81 / 158 (16 cells) | field calculation and arithmetic | `p67_8.json: P7/wave` |
| a whole graphics card takes 1.95 J per token (RTX 5090, 129.9 tokens per second, the model of September) | external, Part III, Section 3.1; read in its text and in lane arch | `part6\sources\parts\Fable-Computer-Part-III.txt, line 225; ..\arch\REPORT.md, line 231` |
| a unit that always runs gives off 0.67 / 0.38 W with its readers on 356 um2; the best published cooling takes 0.42 kW/cm2 as a mean, so it needs 450 / 250 times its area | arithmetic on published devices | `p67_8.json: P7/swapped; sources.md: 29` |
| the trim asks for about 5 bits in every cell; a latch of 0.02 um2 fits under an arm of 0.40 um2 | arithmetic on lane design's tolerances; published work | `p5_hold8.json: trim_bits, holders; sources.md: 21` |
