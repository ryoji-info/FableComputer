# For the paper: the machine for Ternary Bonsai 2.5 27B (lane arch)

Everything below is design arithmetic (one program) unless a label says otherwise. Nothing is built, and the language model
was not run. File names are those of `part8\model\arch\`.

## Text that could stand in the paper

**The work.** One token of Ternary Bonsai 2.5 27B asks for 25.6 billion products of a ternary weight and an activation of 8
bits. The shapes of the matrices are those of Part III (external); the whitepaper of 2.5 gives the same sizes and an
unchanged format (published work). The matrices see 2.2 million activations per token. The KV cache is not among them: the
attention reads it, and a host does that work.

**Weights held in the gates.** If every weight has a cell of its own, 5.67 GB per token no longer move. That is 91 % of the
memory traffic at a context of 4 thousand tokens, 70 % at 32 thousand and 24 % at 262 thousand, because the KV cache grows
and stays. At 32 thousand tokens and a memory of 3 TB/s the bound for one stream rises from 369 to 1,219 tokens per second.
The price is 25.6 billion cells, 205 cm² of graphene without any gap, and 1.6 billion rows of 16 cells that each need a
reader close by.

**Weights swapped.** Five to seven units of 256 cells keep pace with 3 TB/s, on less than 0.002 mm² of sheet. But the weights
then move for every token, and the memory sets the speed as in Part III. If 16 tokens share one loading, from 16 requests or
from one prompt, 13 units reach 87 % of the held version's total rate. Only a single fast stream needs weights that stay.

**Two versions.** The digital version sends an activation as eight signed bursts, reads the count of a row and rounds it. The
parity of the count is known, so valid counts lie two steps apart. The result is exact as long as no read is wrong. With a
trim of unequal arms and an ideal reader none of 2 million reads was wrong in three classes of tolerances. The analogue version puts two bits, or the whole activation, into the size of one burst. Two bits per slot halve the slots and
leave a third of the room. With hot arms and an ideal reader rows of 16 then pass Part III's line at 0.85 ps and fail at
0.40 ps, and arms that are 0.5 % unequal break them. A whole activation per slot cannot be rounded and keeps only 18 to
22 dB, about 20 dB below that line.

**The read decides.** With the mixer and the assumed amplifier of Part VII one slot is enough for pairs of cells at 0.85 ps,
and for single cells there only with the smallest load. A row of 16 needs 14 to 43 slots at 0.85 ps and 29 to 91 at 0.40 ps,
depending on that load. With Part VII's stage of about 1 W the reads cost 1.5 to 8.9 J per token in rows of up to 16. A
graphics card takes 1.95 J in all (external, Part III; September's model). An ideal reader would leave 0.08 J with held weights and 0.26 J
with swapped ones, nearly all of it for the memory. The 1-THz source, its switches and the host are not priced here.

**What the arms add.** This puts Part VII's strongest objection into numbers. A direct adder tree needs 248 full adders
for a block of 32 products. If a row is read by one comparator per cell, the electronics behind it still need all 248. Behind
single cells they need 504. Only a reader that turns the count of a longer row into a binary number saves adders: 72 are left
for rows of 16.

**Stacking.** One tier for each of the 64 blocks has about 4 cm². Data can run in a zigzag through the stack; the wave cannot,
because a line at 1 THz loses 22 to 171 dB across such a tier. The four matrix steps of a block run out, back, out and back,
so each block ends at the edge where it began, and only 0.66 MB per token climb to the next tier. Stacking saves footprint
and long wires, but no traffic and no reads, and it gathers the heat of all tiers on one footprint.

## Tables

**Table A. Held, in between, swapped** (rows of 16, one slot per read, 3 TB/s; bounds by the memory).

| | held | 16 tokens per loading | swapped for every token |
|---|---|---|---|
| cells | 25.6 billion | 3,328 | 1,280 |
| sheet with the drawing's gaps | 265 cm² | 0.0034 mm² | 0.0013 mm² |
| traffic per token, 32 k | 2.46 GB | 2.82 GB | 8.13 GB |
| tokens per second, all streams; one stream | 1,219; 1,219 | 1,065; 67 | 369; 369 |

**Table B. Full adders left for the electronics per block of 32 products** (a netlist check, 20,000 blocks, all exact).

| no arms (Part III's tree) | single cells | rows of 4 | rows of 8 | rows of 16 | rows of 32 | any row from 2 cells, read by one comparator per cell |
|---|---|---|---|---|---|---|
| 248 | 504 | 184 | 120 | 72 | 41 | 248 |

## Claims, labels, sources

| claim | label | file and key |
|---|---|---|
| 25,598,361,600 products per token; 2,167,808 different activations | external shapes, design arithmetic | `out\work8.json`: totals, checks |
| the whitepaper's sizes fit these shapes; format unchanged | published work (pp. 3, 8) | `out\work8.json`: checks |
| share of the traffic taken away: 91, 70, 24 %; 5.67 GB | design arithmetic on Part III's external numbers (KV cache in FP16) | `out\work8.json`: input_data.rows |
| 369 and 1,219 tokens per second; 1,065 and 67 with 16 tokens per loading | design arithmetic, bounds | `out\machine8.json`: traffic, in_between_reuse |
| 205 cm² (265 with 200 nm between arms, 356 with 200 nm both ways); 1.6 billion rows | design arithmetic on Part VII's lengths as to be built | `out\machine8.json`: area, versions.D16.rows |
| digital version exact without wrong reads: 9.3 million block sums | design arithmetic | `out\t_unit8.json`: tests |
| A2: 49 dB and 27 dB; A8: 22 and 18 dB; pass line 42.5 dB | design arithmetic on Part VII's F for hot arms (ideal reader) | `out\arith8.json`: C_drawn |
| A2 fails with arms 0.5 % unequal | design arithmetic on lane design's slopes (in-model, one program) | `out\arith8.json`: C_drawn |
| rows of 16 with the parity and a trim: no wrong read of 2 million in three classes of tolerances | design arithmetic on lane design's budget (in-model, one program) and Part VII's hot arms, ideal reader | `error_model.json`: whole_budget |
| slots per read with published parts | design arithmetic on Part VII's mixer and assumed amplifier | `out\machine8.json`: slots_per_read_against_load |
| 1.5 to 8.9 J per token for the reads; 0.08 and 0.26 J with an ideal reader | design arithmetic on Part VII's stage and Part III's 4 pJ per bit | `out\machine8.json`: versions.*.friction.*.reads_J_per_token_stage, energy_per_token_32k |
| 1.95 J per token of a graphics card | external (Part III, Section 3.1; Bonsai 2, RTX 5090, plain decoding) | `out\machine8.json`: inputs.graphics_processor_energy |
| 248, 504, 184, 120, 72, 41 full adders | design arithmetic, a netlist check | `out\netlist8.json`: rows, part_III_check |
| 64 tiers of 3.97 cm² (and 4 for the output head); 22 to 171 dB; 0.66 MB per token | design arithmetic; line loss: published work after Part VII, Table 15 | `out\machine8.json`: tiers |

**Not to be claimed:** that the unit is faster, smaller or cheaper than a graphics processor; that the bounds above are
rates (an H100 measures a third of the same bound); any energy that includes the source, the switches, the amplifiers' real
power or the host. If the codes, lane design or lane physics give other numbers for noise or reader, the slots per read, the
decibels and the joules of the reads change with them.
