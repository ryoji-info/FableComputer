# Lines of the paper that two programs read

`ternary_step.py` and `diodes_without_bias.py` set their own numbers beside what the paper prints. These are the lines and the tables that they read, word for word as they stand in the text of 1 January 2027 (SHA-256 of the manuscript: `8C5B5F3CE328E44C...`). When the two programs were written, for the check of the additions to which they belong, they read the text of 28 December 2026. Five of these 93 lines had other words there, and no number that the programs read was another one (`CHANGES_FROM_THE_STUDY.md`, Section 4.1). Places and numbers of tables are those of the paper. The programs look for the lines by their first words and for the tables by their numbers, so nothing here should be edited.

*Names:*

**Names: the cell, the weight and the input.** "A cell" is a ternary cell: two arms on one clock line, "arm P" and "arm N", whose outputs are added. In arm N the two halves of the clock are exchanged. "The weight" of a cell is −1, 0 or +1, also called a trit; it is held by the levels of the two arms. "The carrier" is the wave at 1 THz, and one carrier period is 1.00 ps. "A burst" is the 1-THz clock during one slot, and "the slot", 14.49 ps long, is the time of one operation. "The input" is what the burst carries: its sign ("the sign input"), its presence ("bursts on or off"), or, in the analogue versions, its size. "The clock factor" is the number by which a slot's burst is multiplied, from −1 to +1.

*Names:*

**Names: the unit.** "A row" is a number of cells on one pair of strips. "A tap" is a place where a strip pair is read. "The unit" is a matrix of 16 rows and 16 clock lines, 256 cells. "A latch" is a small electronic memory that holds one level of a gate; two latches, one for each arm, hold the weight of a cell. "The adders" are the ordinary logic that adds the counts, "the reader" is the electronics that turns the wave on a tap into a count, and "the host" is all other electronics around the units. "The trim" is a small extra voltage that corrects an arm of the wrong length. Weights are "held" if they stay in the gates, "swapped" if new ones are loaded for every token, and "in between" if one loading serves several requests.

*Section 2.3:*

One token asks for 25,598,361,600 products of a weight and an activation (external; Part III, Table T4). Table 2 shows where they are.

*Section 2.3, the head of a table and 1 of its 10 rows:*

**Table 2.** What one token asks (external: Part III, Table T4; the matrix steps, the cache at three contexts and the number of activations are design arithmetic, confirmed by the independent check).

| part of the model | matrices, outputs × inputs | used per token | per token |
|---|---|---|---|
| all |  | 257 matrix steps, one after another | 25.60 billion products |

*Section 7.2:*

- **Less than one wrong read per token.** For a normal distribution this asks for an F of 6.7 with taps of 4 and 6.5 with rows of 16.

*Section 7.5:*

That is little help. At published energies of 7-nm logic [14] all the adding of one token takes 0.17 mJ. Taps of 4 cells save a quarter of it, 0.045 mJ. The clock that drives the arms for this takes far more. Even behind a perfect reader it is 44 / 73 mJ from the supply with the best published 1-THz source, and 0.09 / 0.15 mJ if the source lost nothing at all (design arithmetic on published energies). So Part VII's objection can be put into numbers here: the electronics around the arms could do the same arithmetic by itself, for less energy. What the arms offer is a place where the weight lies still and the product is made at the same spot (Section 9).

*Section 9.1:*

**Table 12.** The digital version in its three forms at 32 k of context (design arithmetic on published devices; taps of 4, trimmed, less than one wrong read per token, a read of 6 / 12 slots with the published reader of Section 11.1, a memory of 3 TB/s).

| quantity | held | in between: 16 requests per loading | swapped for every token |
|---|---|---|---|
| cells | 25.6 billion | 19 / 38 thousand | 6.7 / 13 thousand |
| units of 256 cells | 100 million | 75 / 149 | 26 / 52 |
| units, if a sign lasts 1 ns | 100 million | 853 | 296 |
| area of the cells | 356 cm² | 0.03 / 0.05 mm² | 0.009 / 0.019 mm² |
| area that the heat of the devices asks for (100 W/cm², assumed) | 130 / 159 mm², less than the cells take | 114 / 139 mm² | 39 / 48 mm² |
| taps with a reader each | 6.4 billion | 4.8 / 9.5 thousand | 1.7 / 3.3 thousand |
| traffic per token | 2.46 GB | 2.8 GB | 8.13 GB |
| tokens per second that the memory allows, all requests | 1,219 | 1,065 | 369 |
| the same for one request | 1,219 | 67 | 369 |
| a weight stays in its gate for | all the time | 11 / 22 ns | 0.70 / 1.4 ns |
| weights that stream into one unit | none | 37 / 18 Gbit/s | 589 / 294 Gbit/s |

*Section 11.1:*

- **A source in every unit,** because a 1-THz line loses 1.1 to 8.6 dB per millimetre [26] (abstract). The best published efficiency near 1 THz is taken for the whole machine, which is an assumption: 0.2 % of the supply becomes a wave, from a diode oscillator that gives 0.23 mW at 0.86 THz [27] (abstract). A unit needs 203 / 210 mW at 1 THz while it reads, nearly all of it for its 128 mixers. That is as much as a hundred of the strongest published sources give (2 mW each, Table 16).

*Section 11.2:*

**Table 14.** Energy per token by part, in joules from the supply, at 32 k of context (design arithmetic, one program, on published devices; taps of 4 cells; less than one wrong read per token; 1-THz power divided by the 0.2 % of the best published source).

| part | digital, held, trimmed | digital, held, no trim | digital, swapped, trimmed | two bits per slot, held, trimmed | digital, held, perfect reader |
|---|---|---|---|---|---|
| oscillator power of the mixers | 6.68 / 13.35 | 8.90 / 23.37 | 6.68 / 13.35 | 32.8 / 77.9 | none |
| the arms' clock | 0.27 / 0.88 | 0.35 / 1.54 | 0.27 / 0.88 | 0.73 / 2.78 | 0.044 / 0.073 |
| converters | 0.084 / 0.084 | 0.084 / 0.084 | 0.084 / 0.084 | 0.036 / 0.036 | none |
| amplifiers | 0.009 / 0.018 | 0.012 / 0.031 | 0.009 / 0.018 | 0.044 / 0.10 | none |
| adders | 0.0001 / 0.0001 | 0.0001 / 0.0001 | 0.0001 / 0.0001 | 0.0001 / 0.0001 | 0.0001 / 0.0001 |
| memory traffic at 4 pJ per bit | 0.079 / 0.079 | 0.079 / 0.079 | 0.26 / 0.26 | 0.079 / 0.079 | 0.079 / 0.079 |
| host, its arithmetic alone | 0.005 / 0.005 | 0.005 / 0.005 | 0.005 / 0.005 | 0.005 / 0.005 | 0.005 / 0.005 |
| all | 7.1 / 14.4 | 9.4 / 25.1 | 7.3 / 14.6 | 33.7 / 80.9 | 0.13 / 0.16 |
| slots per read | 6 / 12 | 8 / 21 | 6 / 12 | 59 / 140 | 1 / 1 |
| tokens per second at 253 W | 36 / 18 | 27 / 10 | 35 / 17 | 8 / 3 | bound by the memory, 1,219 |

*Section 11.4:*

None of these is forbidden by a law of physics. A receiver whose only noise is that of a resistor at room temperature could read a tap of 4 cells in 0.40 / 0.87 ps. They are engineering that has not been published. To reach the best chip that holds its model, all outer parts together would have to improve 150 / 305 times. And even then the objection of Section 7.5 stays: the arms save the logic a quarter of an adding that costs next to nothing.

*Section 13.1, the head of a table and 1 of its 13 rows:*

**Table 16.** The parts around a unit (arithmetic on published devices, the rates with the published reader for trimmed arms; what is published as the study read it, mostly abstracts; "in part" means at a lower frequency or rate, in another form, or with an assumed value).

| part | what it must do | what is published | does it do it? |
|---|---|---|---|
| mixer, two per tap | 5.6 / 3.8 mV per count | 0.85 THz, 9.25 dB lost, 2,660 K, 1 to 2 mW of oscillator [25]; at 0.3 THz barrier diodes with 0.006 to 0.2 mW [55, 56] | in part: one cell per slot at 0.85 ps, not at 0.40 ps (Section 13.4) |

*Section 13.6:*

**Table 17.** Three readers for one tap of 4 cells with less than one wrong read per token (design arithmetic, one program, on published devices; the pair external and in-model, one program; trimmed arms). The arms' clock, the memory and the host are not in the energies per read, so this table is another account than Tables 14 and 15. In the row with the arms' clock this clock comes from the published 1-THz source of 0.2 % in all four columns. Light: a range from ideal flashes to two lasers 1 THz apart.

| quantity | electronics | Part IV's pumped pair | light, measured modulator | light, best of its class |
|---|---|---|---|---|
| slots per read | 6 / 12 | 4 / 8 | 170–670 / 370–1,500 | 20–80 / 44–180 |
| pJ per read at the device | 2.1 / 2.5 | 0.71 / 1.3 | 31–120 / 68–270 | 5.3–15 / 8.5–33 |
| pJ per read from the supply | 132 / 263 | 8,700 / 26,000 with the best efficiency found for a pump source in continuous operation; 0.71 / 1.3 with one that loses nothing | 450–1,800 / 980–3,900 | 55–210 / 120–470 |
| reader and arms' clock, J per token | 7.0 / 14.3 | 450 / 1,400; 0.21 / 0.65 | 33–130 / 88–350 | 4.1–16 / 11–42 |
| what is not published | a 1-THz source that is efficient enough | the pump's source, the pair, its diode | a slot of light on such a strip; light that beats at 1 THz in step with the clock | the same; the loss that goes with this value was not found |

*Appendix A.1, the head of a table and 1 of its 14 rows:*

**Table A1.** Units and constants of the two codes (external: Part VII, Table A1 and Sections 3 to 6; the last two rows design of this Part).

| quantity | model value | physical value |
|---|---|---|
| slot; end of the clock window; end of the read | 58.58; 46.864; 42.864 | 14.49; 11.59; 10.60 ps |

*Appendix B.3:*

**Table B13.** The hot cell (kinetic check, one program; lengths times 0.76; electrons that cool within 2.5 ps).

| quantity | 0.85 ps | 0.40 ps |
|---|---|---|
| step, in units of the rest density | 0.556 | 0.375 |
| electrons at the read, low set; high set | 568; 619 K | 624; 726 K |
| clock power of a cell while the burst is on | 42 µW | 69 µW |
| energy of one burst per cell | 0.43 fJ | 0.72 fJ |
| spread of a cell, read of one period; of three | 0.0278; 0.0192 steps | 0.0413; 0.0273 steps |
| F of one cell, nearest count, one period; three | 18.0; 26.1 | 12.1; 18.3 |
| F of a row of 16, parity rule, one period; three | 9.0; 13.0 | 6.0; 9.1 |
| the same with the middle class of errors, trimmed | 7.7; 9.8 | 5.5; 7.5 |
| burst sizes for one and two thirds of a step | 0.348; 0.616 | 0.290; 0.517 |
| F of a row of 16 with two bits per slot, parity rule | 3.5 | 2.3 |
| step with the weight on the inner gate alone | 0.973 of the full step | 0.964 |
| change of the step by the slot before, cooling in 2.5; 5 ps | −0.16; −1.28 % | −0.07; −0.31 % |

*Appendix B.4:*

**Table B16.** The versions with the published reader (design arithmetic, one program, on published devices; trimmed; in brackets without a trim). Energies are reads and clock from the supply, without memory and host.

| version | reads per token | full adders left per 32 products | slots, less than one wrong read per token | J per token | J per token at the pass line |
|---|---|---|---|---|---|
| one cell per tap | 2.0 × 10<sup>11</sup> | 248 | 1 (1) / 2 (2) | 5.3 (5.3) / 10.4 (10.4) | 5.3 / 5.3 |
| two cells per tap | 1.0 × 10<sup>11</sup> | 248 | 2 (3) / 4 (6) | 5.3 (7.9) / 9.3 (13.9) | 2.7 / 5.4 |
| taps of 4, the unit of this Part | 5.1 × 10<sup>10</sup> | 184 | 6 (8) / 12 (21) | 7.0 (9.4) / 14.3 (25.0) | 4.1 / 6.0 |
| row of 16, four taps added before the decision | 1.3 × 10<sup>10</sup> | 72 | 24 (never) / 55 (never) | 27.9 / 65.3 | 10.5 / 21.5 |
| two bits per slot, taps of 4 | 2.6 × 10<sup>10</sup> | 120 | 59 (never) / 140 (never) | 33.6 / 80.8 | 10.9 / 23.7 |
| one slot per activation | 6.4 × 10<sup>9</sup> | – | never | – | 1,147 / 2,467 for the noise alone |

*Appendix B.4:*

**Table B17.** What exists, the cheapest first by the lowest number of a row; a selection from the 16 chips and macros in the report of the machine arithmetic (published work; energies scaled to 25.6 billion ternary products per token, which is inferred; what each number covers differs).

| machine | J per token, scaled | what the number covers |
|---|---|---|
| digital memory macro in 3 nm [30] | 0.00005 to 0.0001 | arithmetic alone |
| the arms' clock at the gates, lossless source (this Part) | 0.00009 / 0.00015 | clock alone, design arithmetic |
| Part III's adder tree in 7-nm logic [14] | 0.00017 | additions alone, estimate |
| four chips and designs for ternary weights [48] | 0.0004 to 0.02 | arithmetic or chip; one in silicon, one a prototype by its authors' word, two simulated |
| Part III's lanes (external) | 0.0009 to 0.002 | lanes at 3 TB/s, in-model, never built |
| 64-core analogue memory chip [10] | 0.005 | arithmetic, measured |
| the arms' clock from the supply at 0.2 % (this Part) | 0.044 / 0.073 | clock alone, design arithmetic |
| Taalas HC1 [16] | 0.047 | card with its cache; maker's speed |
| hard-wired design of 16 chips [46] | 0.14 | system, not in silicon |
| NorthPole, 16 cards, 3 billion weights [29] | 0.20 | cards with cache, without their server, measured |
| graphics card, Ternary Bonsai 2.5 [11] | 1.55 with the smaller file, 1.77 with the file of Part III's number; 0.81 with the multi-token head | whole board, inferred from published rates |
| graphics card, model of September (external; Part III) | 1.95 | whole board, measured |
| NorthPole, 84 cards, 8 billion weights [29] | 3.1 | six whole servers, measured |
| the digital version with the published readers and source (this Part) | 9.4 / 25.1; with a trim 7.1 / 14.4 | reads, clock, memory and host arithmetic |

*Appendix B.4:*

**Table B18.** The value that one outer part would have to reach alone (design arithmetic; taps of 4, trimmed, less than one wrong read per token). Against the best chip every other outer part is taken to cost nothing.

| part | published | to equal the graphics card | to equal the best chip that holds its model |
|---|---|---|---|
| efficiency of the 1-THz source | 0.2 % | 0.78 / 1.61 % | 30 / 61 % |
| oscillator power per mixer | 1 to 2 mW | 0.34 / 0.10 mW | no value is enough |
| time per read | 87 / 174 ps | 22 / 22 ps | 0.59 / 0.57 ps, shorter than one period |
| power per amplifier | 1 mW (estimate) | up to 210 / 105 mW allowed | up to 5.3 / 2.6 mW allowed |
| energy of the converter per read | 1.6 pJ | up to 36 pJ allowed | 0.92 pJ |
