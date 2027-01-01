# For the paper: the ternary cell, its row and its unit (lane design)

Label of every number unless a line says otherwise: **in-model, one program** (the design program of Part VII with a factor on the clock of every slot). An ideal reader, electrons at 353 K, arms that do not act on each other. Numbers with a stroke: friction times 0.85 ps / 0.40 ps. A step is the read of one cell of weight +1 with the full clock. F is the distance to the nearest threshold over the spread of the noise.

## Text

**A cell reads exactly.** Two equal arms share a clock line, and the second one has its clock halves exchanged. So a weight of zero reads zero, and −1 is minus +1, by the mirror. An input bit leaves less than 0.0001 of a step in the next slot. A weight that was changed leaves at most 0.0014 / 0.0020.

**The sign of the burst is the better input.** A bit can switch the burst on or off, or it can turn its sign. With the sign, every weight that is not zero adds +1 or −1. The number of such weights in a row is known, so it is known whether the count is even or odd. Valid counts then lie two steps apart, and a read may be off by a whole step in place of half a step. Table A compares the codes. A reader that tells M levels apart reads M − 1 cells with the sign and (M − 1)/2 with bursts on or off. So the three-level reader of Part VII would read two cells at once, not one, if its thresholds are set for each row (arithmetic).

**Two bits per slot do not pay.** They cut the distance between counts to a third, and with it the longest row to about a tenth. One slot for a whole 8-bit activation, read without rounding, keeps 29.9 / 26.9 dB of a sum, whatever the length of the row. Part III asked for 42.5 dB (external). To get there the read would have to last about 29 / 52 carrier periods in place of one (extrapolated from 16), and the arms would have to be trimmed.

**What has to be exact.** Table B gives the error that each fault puts on a row of 16. The lengths of the arms matter most. If they scatter by 1 %, a row is off by 0.17 / 0.19 steps, two to three times its thermal noise. A shift of the inner gate of the longer arm of each cell takes most of it away. The next in line are the held levels of the inner gates: 10 mV on each of them weigh as much as the thermal noise. Because of the exchanged clock halves an error of the reference phase counts only to second order.

**The weight can sit on one gate.** If only the inner S gate carries the weight and all outer gates are held at one level, the step loses 2 / 4 % and F 1 / 3 %. Then each arm has one node to hold, not two.

**Short slots and long reads.** If the weights stay, no gate moves, and the slot could be shorter than Part VII's 14.49 ps. At 6 ps the slot before still counts with at most 0.003 / 0.0004 steps. At 4 ps it counts with 7 / 1 % of its own count; with the sign input this share is one fixed number, which a reader can subtract. A longer read lowers the noise: three carrier periods fit into the slot as it is and give 1.46 / 1.58 times the F of one; eight periods in a longer burst give 2.3 / 2.4 times, sixteen 3.2 / 3.4 times. With weights that change in every slot the slot needs 10 to 12 ps.

**The unit.** These numbers point to rows of 16 cells with the sign as input, decoded with the parity of the row, the weight on the inner gate and one trimmed arm in each cell. That K is 16 is a judgement: the noise of the arms alone would allow rows of 64, but such a reader would have to tell 65 counts apart. No reader, no source of switched bursts and no heat is in any of these numbers.

**Table A.** Input codes at the same error (equal arms, thermal noise only; the largest rows: normal distribution, one wrong read in 10^9). F at the carrier phase of the first slot; averaged over the slots it is 2 to 3 % lower.

| input | bits per slot | F of a row of 16 | largest row | weight-times-bit products per read |
|---|---|---|---|---|
| burst on or off | 1 | 8.4 / 5.9 | 30 / 14 | 30 / 14 |
| sign, with parity | 1 | 17.5 / 12.5 | 131 / 66 | 131 / 66 |
| two bits, sizes from zero | 2 | 2.8 / 1.9 | 3 / 1 | 6 / 2 |
| two bits, signed sizes, with parity | 2 | 5.6 / 4.0 | 13 / 6 | 26 / 12 |

**Table B.** Error on a row of 16, root mean square, in steps (sign input, full clock, independent faults).

| fault | size (example) | error | times the thermal spread |
|---|---|---|---|
| thermal noise | 353 K | 0.057 / 0.080 | 1 |
| length of the arms, no trim | 1 % | 0.165 / 0.191 | 2.9 / 2.4 |
| the same, trimmed | 1 % | 0.017 / 0.023 | 0.3 |
| held level of the inner gates | 5 mV | 0.029 / 0.040 | 0.5 |
| held level of the outer gates | 5 mV | 0.003 | 0.05 |
| clock size on each line | 2 % | 0.032 / 0.040 | 0.5 |
| width of the arms | 1 % | 0.031 | 0.5 / 0.4 |

## Claims, labels, sources (all files in part8\model\design)

| claim | label | file and key |
|---|---|---|
| zeros, mirror, leftover of an input and of a weight | in-model, one program | tables8.json: "0.85_100", "0.40_100": zeros, mirror, histories, weight_change |
| F of rows; expected wrong reads | in-model, one program (noise to first order) | predictions8.json: sets[].programs.design_100.per_K |
| the same from random rows | in-model, one program | q_a.json |
| largest rows, products per read (Table A) | arithmetic on the design program's noise | q_efg.json: e |
| M − 1 against (M − 1)/2 cells | arithmetic | q_levels.json |
| 29.9 / 26.9 dB | in-model, one program | predictions8.json: A8-85, A8-40, per_K, ratio_dB_with_noise |
| Table B | in-model, one program; mV from Part VII's Table 4 (arithmetic) | q_d_exact.json: per_error, unequal; q_d_budget.json |
| weight on the inner gate | in-model, one program | q_c_85.json, q_c_40.json: rows "outer 0.2" |
| slots, shares, reads | in-model, one program | q_b.json: slots, reads, reads_in_part_VII_slot |
| rows with noise at a slot of 6 ps | in-model, one program | q_b_rows_85_burst_6.json, q_b_rows_40_burst_6.json |
| slots with changing weights | in-model, one program | q_b_swap_85.json, q_b_swap_40.json |
| 29 / 52 periods for 42.5 dB | in-model, one program; extrapolated beyond 16 periods; pass line external (Part III) | q_a8_read.json: rows[].periods_for_42_5_dB |
| K = 16 | judgement | design_choice8.json: choices |

## Second sitting, on the card

Added on 27 December 2026, 19:06 JST (second sitting, Claude Opus 5.6). Nothing above this line was changed. Label: in-model, one program (the design program, rows run on the graphics card). Full tables: REPORT_G.md.

**To change in the text above:**

- "Two bits per slot do not pay", last two sentences. New: "With equal arms the read would have to last about 32 / 51 carrier periods to reach 42.5 dB. With arms that scatter by 1 % no read is long enough: the trim holds at the full clock only, and most activations use a smaller one, so the fixed error alone leaves 33 / 37 dB. With a second trim, one shift on each arm of a cell, it would leave 53 / 46 dB (calculated)."
- Table A: with F averaged over all slots the row "sign, with parity" has F 17.0 / 12.2 and a largest row of 123 / 64.
- "Short slots and long reads": three periods give 1.48 / 1.58 times the F of one in rows of 16, but only 1.13 / 1.21 times when the arms, levels and clocks have the errors of the middle class.

**To add:**

- "The unit was run as a whole: rows of 16, the sign as input, the weight on the inner gate, one trimmed arm in each cell, a read over three periods. With equal arms F is 24.7 / 19.0. With errors on every part at once (5 mV on the held levels, 2 % on each clock line, 1 % on width and length, 3 degrees on the reference phase, 1 % on the reader's scale) it is 12.3 / 10.6. No read of 4,096 was wrong in any of the four cases. Without the trim F falls to 5.3 / 4.7."
- "Adding the errors in squares gives F right, but not the rate of wrong reads. The trim of the lengths leaves a part of the read across the axis, 0.70 / 0.55 steps with loose tolerances, and an error of the reference phase turns it into the read. A row is then wrong with parity 4 × 10^-5 / 1 × 10^-5 times per read, where a normal distribution gives 10^-9 / 10^-8. With an exact phase and scale it would be 4 × 10^-12 / 2 × 10^-9."
- "The thermal noise itself stays normal far out in its tail: over 4,352 reads of 128 cells at twice the noise and 0.40 ps, 150 were wrong with parity where a normal distribution gives 137."

| claim | label | file and key |
|---|---|---|
| the unit as a whole | in-model, one program | card\g_g4.json: cases (periods 3) |
| all errors at once; rare wrong reads | in-model, one program; the rare rates with a normal thermal noise | card\g_g3.json, card\g_g3p.json: cases |
| sets in full size | in-model, one program | card\g_g2.json: sets |
| far tail, F over all slots, largest rows | in-model, one program; largest rows arithmetic | card\g_g5.json: cases |
| one slot per activation, long reads | in-model, one program; pass line external (Part III) | card\g_g6.json: cases |
| a second trim | arithmetic on a table of the design program, no noise | card\g_g6t.json: cases |
