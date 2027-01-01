# Lane arch, round 1: the machine for Ternary Bonsai 2.5 27B, as design arithmetic

Lane arch of PLAN8.md, Section 6, points 1 to 5. Made on 27 December 2026 from 03:30 to 04:42 JST by one subagent (Claude Opus 5.6).
Label of everything here unless a line says otherwise: **design arithmetic (one program)**. Inputs from Part III and Part
VII are external or in-model as those Parts label them; the whitepaper is published work. Nothing is built. The language
model was not run and its weights were not downloaded.

Sources in brackets: [W] `out\work8.json`, [A] `out\arith8.json`, [M] `out\machine8.json`, [N] `out\netlist8.json`,
[K] `out\kv8.json`, [C] `out\check_cloud8.json`, [E] `error_model.json`. All of them stand together in `result_arch.json`.

Words: a **product** is a ternary weight times an 8-bit activation. A **bit product** is a weight times one bit. A **read**
is one look at a row of K cells; one **step** or **count** is the read of one cell. **Held** weights stay in the gates
(the plan's "resident"); **swapped** weights are loaded for every token. D1, D4, D16 are digital versions with rows of 1, 4
and 16 cells whose reads are rounded to whole counts; A2 (two bits per slot) and A8 (one slot per activation, not rounded)
are the analogue versions.

## 1. Answers

**The unit is not better than what exists, as far as these numbers go.** Four results decide this.

1. **Reading costs too much with the parts that Part VII found.** With its stage (about 1 W) the reads alone take 1.5 to
   1.9 J per token in the best case (rows of 4 to 8, 0.85 ps) and up to 8.9 J with one cell per read [M, versions]. A whole
   graphics card takes 1.95 J per token (external, Part III, Section 3.1; the model of September). The stage holds a driver
   that a read does not need, so this overstates the read; the amplifier has no power in Part VII's list, so this lane
   cannot say by how much. The comparators alone would take 0.06 to 0.12 J [M].
2. **The arms save the electronics no adding unless the reader is a true converter.** If a row of K cells is read by K
   comparators, the electronics still add 256 bits per 32 products with 248 full adders. That is exactly the tree of Part
   III's lane. In one slot Part VII's parts manage only single cells (0.85 ps, smallest load) and pairs of cells (0.85 ps;
   0.40 ps with the smallest load). Behind single cells the electronics need 504 full adders, twice as many as without
   arms, and behind pairs 248, just as many. Only a reader that gives the count of a longer row as a binary number saves
   adders: 184 for rows of 4, 72 for rows of 16 (a netlist check on 20,000 blocks) [N, M].
3. **Held weights take away memory traffic and nothing else, and they cost a wafer-scale machine:** 25.6 × 10^9 cells, 205
   cm² of sheet, 265 to 356 cm² with gaps, and 1.6 × 10^9 rows of 16 that each need a reader within reach [M].
4. **Swapped weights make the chip small, but then the memory sets the speed, as in Part III.** The bound is the same 529
   tokens per second at 3 TB/s for the weights alone, 369 with the recurrent state and the KV cache at 32 k [M].

**What held weights are worth.** They remove 5.67 GB per token: 91 % of the traffic at a context of 4 k tokens, 70 % at
32 k and 24 % at 262 k, because the KV cache grows and stays [W]. At 32 k and 3 TB/s one stream could go from 369 to 1,219
tokens per second (bounds), and the traffic would take 0.079 J in place of 0.260 J (4 pJ per bit) [M]. So a read of a row
of 16 may cost at most 14 pJ, and a read of one cell 0.9 pJ, or the saving is used up [M]. A memory of 9.9 TB/s would give
swapped weights the same speed; Part III (Section 3.3, external) gives 8 TB/s for accelerators of 2025 and 19 to 23 TB/s for those of 2026.

**In between looks like the better bargain (a judgement).** If 16 tokens share one loading (16 requests at once, or 16 tokens of a prompt), 13
units with 0.003 mm² of sheet reach 87 % of the held version's total rate [M]. Each of 16 streams then gets 67 tokens per
second. Only a single fast stream needs held weights. For a prompt swapped weights lose nothing: 34 to 48 units keep up
with the 3,000 to 4,300 tokens per second that the whitepaper measures (p. 5) [M]. (These counts of units take one slot per
read, so an ideal reader.)

**What would change the verdict.** A reader that takes a row of 16 in one slot with 4.1 times (0.85 ps) or 6.5 times (0.40 ps) less
noise than Part VII's parts, gives the count as a binary number, costs less than 14 pJ per read and fits on the 17 µm² of a
row (Table 11). Held weights would then save up to 0.18 J per token against swapped ones, and one stream would run 3.3 times
as fast at the same memory. The 1-THz source with its switches is still missing then.

**Digital against analogue.**
- The digital version is exact as long as no read is wrong: without noise 9.3 million block sums, made of 660 million
  reads, all equal the integer result. With the noise of hot arms alone (ideal reader, equal arms) single cells with bursts
  on or off gave no wrong read of 61 million, and rows of 8, 16 and 32 cells with the sign input and the parity none of
  7.7, 3.8 and 1.9 million, at both friction times [A]. One token takes 13 billion reads of rows of 16. Less than one wrong
  read per token asks for F above 6.5; with the parity hot arms have 12 and 8 (ideal reader) [M, one_wrong_read; E].
- Lane design has a budget of fixed errors: held levels, clock size of a line, width, length, reference phase, scale of the
  reader. With it and a trim, rows of 16 with the parity gave no wrong read of 2 million in any of its three classes (tight,
  middle, loose) at either friction time. Without the parity they fail in the middle class at 0.40 ps and in the loose class
  at both. Without the trim even the parity fails in the loose class (Table 14) [E, whole_budget].
- "Analogue 2 bit" as Part II's unit (two thresholds, three symbols) is version D1. As two bits per slot (A2) it halves
  the slots, but the room for errors is a third. It passes Part III's line at 0.85 ps (49 dB against 42.5) and fails at
  0.40 ps (27 dB) with hot arms, and it fails with arms 0.5 % unequal. In rows of 4 it stands at 0.85 ps with arms 1 %
  unequal. With the whole budget and a trim A2 passes at 0.85 ps in the tight and the middle class (49 and 43 dB) and fails in
  every class at 0.40 ps. Rows of 32 with one bit per slot give the same bits per read with about twice the room [A, E].
- One slot per activation (A8) needs 8 times fewer slots and reads, but it keeps only 18 to 22 dB for activations like the
  model's, about 20 dB below the line. It would take 68 to 286 repeated reads to reach it; eight rounded reads do it [E].

**3D stacking.** One tier per block gives 64 tiers of 4 cm² and 4 more for the output head [M]. **The zigzag works for data,
not for the wave.** A 1-THz line loses 22 to 171 dB across such a tier, so the wave lives only inside a unit, and readers
and burst switches sit in every unit, not at the edges. Every block has four matrix steps that run out, back, out and back.
So the quarter turn belongs between two matrices of one tier, and every block ends at the edge where it began. Only 0.66 MB
per token climbs from tier to tier. Stacking saves footprint and long wires. It saves no traffic, no reads and (unless one
reader can serve several tiers in turn, which is open) no readers, and it gathers the heat of 64 tiers on one footprint (456 W per cm² with Part VII's stage at 1,219 tokens per second,
against 7 laid out flat) [M].

**"The input data consists of prompts, KV cache, and similar data".** The units see activations: 2.2 million 8-bit values
per token. The prompt itself is small (73 kB for 32 k tokens). The KV cache is not an input of the ternary matrices; it is
read by the attention, which multiplies activations with activations, 0.8 G products per token at 4 k and 51.5 G at 262 k,
twice the ternary work [W]. Those products could run on units that hold the cached values: as 6 trits per 8-bit value the
scores are exact in the arithmetic, at 6 cells per value and 48 reads per 16 products [K]. At 32 k this is a quarter more
cells and 1.5 times the reads of the weights, at 262 k twice the cells and 12 times the reads [M]. A value held as one gate
level between the bits keeps 10 to 19 dB, about what a cache of 4 bits keeps (18 dB) [K]. An 8-bit value would need 256 held
levels; the arms' noise lets 7 to 15 be told apart in one cell (F = 5, ideal reader) [W]. Sections 2.5 and 2.6 of the plan
test levels of the clock and not of a gate, and they show the same room: four sizes work in short rows, a full scale of
sizes keeps about 20 dB.

### Against the plan's expectations (Section 10)

- **No. 7 does not hold as written.** It says that only single cells can be read at 69 GHz and that a row of 16 needs a read
  at least a hundred times longer. Pairs of cells can be read in one slot too (sign input and parity, 0.85 ps). A row of 16
  with the sign input and the parity needs 14 to 43 slots at 0.85 ps and 29 to 91 at 0.40 ps, for loads of 0.2 to 6 fF;
  without the parity 55 to 125 at 0.2 to 0.5 fF [M]. The cheapest row length depends on the reader's load: 2 to 4 cells at
  0.5 fF, 8 at 2 fF, 16 at 6 fF (Table 8). All this rests on Part VII's assumed amplifier.
- **No. 8 holds, with a limit.** With Part VII's stage the best rows only draw level with a graphics card (1.56 to 2.02 J with
  the memory at 32 k, against 1.95 J), and all others are worse. The sheet is 205 to 265 cm² as expected, and 356 cm² if the
  rows stand 200 nm apart as well.
- **No. 6:** 30 and 27 dB hold for uniform inputs (cold arms); for activations like the model's it is 24 and 21 dB (cold)
  or 22 and 18 dB (hot) [M, A8_uniform_inputs; E].
- **No. 3:** with 1 % unequal arms the plain decoding misreads 0.4 % (0.85 ps) and 1.6 % (0.40 ps) of rows of 16, the parity
  none of 3.8 million and 7 of 3.8 million (cold arms) [E]. At 2 % the parity fails as well (25 and 19 dB with hot arms) [A].

### Against the cloud record

40 of 46 numbers are the same. Six are not (Table 10). The largest consequence: its 0.28 to 0.49 J per token for reads of
rows of 16 takes such a read as one decision of three levels; with the same parts it is 2.6 to 5.9 J.

## 2. Tables

**Table 1. The ternary work of one token** (shapes: Part III, Table T4, external; checked row by row against its text and
program [W, checks]). The whitepaper of 2.5 confirms what follows from these shapes: 24.35 B parameters in 64 blocks and
2.54 B in embedding and output head (p. 3), 26.9 B in all (p. 8), and says that format and basis are unchanged (p. 3).

| matrix | outputs × inputs | per token | products per token = cells | cells of one matrix, millions |
|---|---|---|---|---|
| GDN attn_qkv | 10,240 × 5,120 | 48 | 2,516,582,400 | 52.4 |
| GDN attn_gate | 6,144 × 5,120 | 48 | 1,509,949,440 | 31.5 |
| GDN ssm_out | 5,120 × 6,144 | 48 | 1,509,949,440 | 31.5 |
| Attention q + gate | 12,288 × 5,120 | 16 | 1,006,632,960 | 62.9 |
| Attention k | 1,024 × 5,120 | 16 | 83,886,080 | 5.2 |
| Attention v | 1,024 × 5,120 | 16 | 83,886,080 | 5.2 |
| Attention o | 5,120 × 6,144 | 16 | 503,316,480 | 31.5 |
| FFN gate | 17,408 × 5,120 | 64 | 5,704,253,440 | 89.1 |
| FFN up | 17,408 × 5,120 | 64 | 5,704,253,440 | 89.1 |
| FFN down | 5,120 × 17,408 | 64 | 5,704,253,440 | 89.1 |
| LM head | 248,320 × 5,120 | 1 | 1,271,398,400 | 1271.4 |
| all |  |  | **25,598,361,600** |  |

Beside it: 200 million group scales, 800 million block sums, 2,167,808 different input values (2,905,088 if every matrix
gets its own copy), 4,147,712 outputs, 257 matrix steps one after another [W, totals].

**What the whitepaper of 2.5 states and does not state.** It states sizes, block counts, the mix of about 75 % linear and
25 % full attention, 262 K tokens of context, ternary weights in groups of 128 with 16-bit scales in a Hadamard basis, 1.76
bits per weight, 5.93 GB (p. 3), speeds (pp. 5 to 8) and the multi-token head (pp. 6, 7). It does not state the matrix
shapes, the vocabulary, the share of zero weights, the form of the activations, the precision of the KV cache in its runs,
any energy, or the size of the multi-token head (searched in the extract). Page 6 speaks of an integer dot product in one
kernel, so activations are integers at least there (inferred). Page 8 names KV caches below 4 bits as a next step.

**What stays with a host** (Part III, Section 4.1, external): 21.7 to 29.1 million additions of the Hadamard transform, 2.2
million values to quantise, 151 million products of the recurrence on 37.7 million state values, the attention, norms, the
elementwise product of the MLP, scales, sums and the sampler. A Hadamard matrix holds only +1 and -1, so units could apply
it, but with 2.2 G products in place of 21.7 M additions [W].

**The multi-token head** (whitepaper, p. 7) lets one pass check three guesses and give one more token. Weights, cache and
state are then read once per pass. If the tokens kept per pass follow the measured gain of 1.53 to 1.84, the bounds at
32 k and 3 TB/s become 565 to 679 (swapped) and 1,865 to 2,243 tokens per second (held) (inferred) [M]. If the head is one
more block, as the cloud record read on the model's card (not in the whitepaper), holding it takes one more tier.

**Table 2. Input data and memory traffic per token** (KV cache in FP16 as Part III assumed) [W, input_data].

| context | prompt as token numbers | activations into the matrices, per token | KV cache read per token | recurrent state, read and written | traffic with weights streamed | traffic with weights held | share taken away | products of attention (host) |
|---|---|---|---|---|---|---|---|---|
| 4k | 9 kB | 2.17 MB | 0.268 GB | 0.314 GB | 6.251 GB | 0.582 GB | 91 % | 0.8 G |
| 32k | 73 kB | 2.17 MB | 2.147 GB | 0.314 GB | 8.130 GB | 2.461 GB | 70 % | 6.4 G |
| 262k | 587 kB | 2.17 MB | 17.180 GB | 0.314 GB | 23.162 GB | 17.494 GB | 24 % | 51.5 G |

**Table 3. The versions, with held weights or swapped ones alike** [M, versions; A, B_versions; N]. Two numbers joined by a
semicolon are for 0.85 and 0.40 ps. D2 to D32 have a burst in every slot and use the parity; D1 and "on/off" do not. "Wrong
reads allowed": the error power of the reads equals that of the 8-bit blocks
(Part III's pass line). Published parts: Part VII's mixer and assumed amplifier, load 0.2 to 0.5 fF, settings exact.

| version | cells per read K | slots per activation | levels of a read | reads per token | clock energy of the arms, mJ per token | wrong reads allowed | slots per read with published parts | energy of the reads with Part VII's stage, J per token | full adders left per 32 products |
|---|---|---|---|---|---|---|---|---|---|
| D1 | 1 | 8 | 3 | 2.0 × 10^11 | 0.049; 0.082 | 2.5 × 10^-6 | 1 to 2; 2 to 3 | 4.5 to 7.8; 5.9 to 8.9 | 504 |
| D2 | 2 | 8 | 3 | 1.0 × 10^11 | 0.098; 0.164 | 5.1 × 10^-6 | 1; 1 to 2 | 2.3 to 3.9; 2.3 to 3.9 | 248 |
| D4 | 4 | 8 | 5 | 5.1 × 10^10 | 0.098; 0.164 | 1.0 × 10^-5 | 2; 3 to 4 | 1.5 to 1.9; 2.2 to 3.0 | 184 |
| D8 | 8 | 8 | 9 | 2.6 × 10^10 | 0.098; 0.164 | 2.0 × 10^-5 | 4 to 5; 9 to 10 | 1.5 to 1.9; 3.3 to 3.7 | 120 |
| D16 | 16 | 8 | 17 | 1.3 × 10^10 | 0.098; 0.164 | 4.1 × 10^-5 | 14 to 15; 29 to 32 | 2.6 to 2.8; 5.4 to 5.9 | 72 |
| D16 on/off | 16 | 8 | 33 | 1.3 × 10^10 | 0.049; 0.082 | 4.1 × 10^-5 | 55 to 60; 115 to 125 | 10.2 to 11.1; 21.3 to 23.2 | – |
| D32 | 32 | 8 | 33 | 6.4 × 10^9 | 0.098; 0.164 | 8.1 × 10^-5 | 50 to 51; 103 to 107 | 4.6 to 4.7; 9.6 to 9.9 | 41 |
| A2 | 16 | 4 | 49 | 6.4 × 10^9 | 0.023; 0.039 | 2.0 × 10^-4 | 102 to 109; 212 to 229 | 9.5 to 10.1; 19.7 to 21.2 | 40 |
| A8 | 16 | 1 | not rounded | 1.6 × 10^9 | 0.0013; 0.0023 | noise below 0.00185 steps per cell | 14,876 to 16,033; 31,198 to 33,708 | –; – | – |

**Table 4. Held, in between, swapped** [M]. Tokens per second are bounds by the memory, not measured rates; an H100 reaches a
third of the same bound (186 of 560 tokens per second at 3.35 TB/s, short context).

| item (rows of 16, 8 slots, one slot per read) | held | in between: 16 tokens per loading, 32 k | swapped for every token, 32 k |
|---|---|---|---|
| cells (arms) | 25.6 × 10^9 (51.2 × 10^9) | 3,328 (6,656) in 13 units | 1,280 (2,560) in 5 units |
| held gate nodes | 51 × 10^9 (inner S gates alone), 102 × 10^9 (outer ones too) | 6,656 | 2,560 |
| sheet alone; with 200 nm between arms; with 200 nm both ways | 205; 265; 356 cm² | 0.0034 mm² (second value) | 0.0013 mm² (second value) |
| rows of 16, each with a read | 1.6 × 10^9, idle but for 8 slots of a token | 208 | 80 |
| a weight stays for | always | 1.85 ns | 116 ps, 8 slots |
| gate data of a unit | none | 0.28 Tbit/s | 4.42 Tbit/s on 512 nodes |
| traffic per token at 4 k; 32 k; 262 k | 0.58; 2.46; 17.49 GB | 2.82 GB at 32 k | 6.25; 8.13; 23.16 GB |
| energy of that traffic at 4 pJ per bit | 0.019; 0.079; 0.560 J | 0.090 J | 0.200; 0.260; 0.741 J |
| tokens per second at 3 TB/s, 4 k; 32 k; 262 k (bounds) | 5152; 1219; 171 | 1065 in all, 67 per stream (32 k) | 480; 369; 130 |
| what bounds them | memory (KV cache and state) | memory | memory (weights first) |
| 1-THz power while a matrix runs | 7.4; 12.2 kW if FFN gate and up are clocked at once; 0.12 W on the mean at 1,219 tokens/s (0.85 ps) | 138; 229 mW | 53; 88 mW |

With the published parts of Table 3 a read lasts 2 to 32 slots, and the swapped version needs that many times more units.
The levels of held weights may fade: written again every 64 ms they cost 89 GB/s, every second 5.7 GB/s, against 6.9 TB/s
of weights that no longer move at 1,219 tokens per second [M, refresh_of_held_weights].

**Table 5. In between: how many tokens share one loading** (32 k, 3 TB/s, rows of 16) [M, in_between_reuse].

| tokens per loading | traffic, GB per token | tokens/s, all streams | share of the held version | tokens/s per stream | units | caches and states kept, GB |
|---|---|---|---|---|---|---|
| 1 | 8.13 | 369 | 30 % | 369 | 5 | 2 |
| 2 | 5.30 | 567 | 46 % | 283 | 7 | 5 |
| 4 | 3.88 | 774 | 63 % | 193 | 9 | 9 |
| 8 | 3.17 | 946 | 78 % | 118 | 11 | 18 |
| 16 | 2.82 | 1065 | 87 % | 67 | 13 | 37 |
| 64 | 2.55 | 1177 | 97 % | 18 | 14 | 147 |
| 256 | 2.48 | 1208 | 99 % | 5 | 15 | 590 |

The other way to stand in between is to hold a part of the model. The traffic falls in proportion to the area: half of the
model is 133 cm² (with 200 nm between arms) and gives 567 tokens per second at 32 k [M, in_between_partly_resident].

**Table 6. The comparison** [M; W; whitepaper]. The rates of the graphics processors are measured, those of the units are
bounds. The plain rates (128 tokens generated) and those with the multi-token head (36 real prompts) come from different
prompts and machines, and the whitepaper asks not to set them against each other (p. 6). No row for the units holds the energy of the host, of the 1-THz source, of the burst switches or of
the lines.

| machine | label | tokens per second, one stream (units: 3 TB/s, 32 k) | memory traffic, GB per token | energy per token | error of the arithmetic | area of the arithmetic |
|---|---|---|---|---|---|---|
| Part III: 7 lanes, weights streamed | external (Part III, Tables T5, T6) | 529 for the weights alone; 369 with state and KV cache at 32 k (this lane) | 8.13 | 0.0009 to 0.0020 J for the lanes + 0.260 J for the memory | exact as a netlist; 42.5 dB of the 8-bit blocks stay | 1.65 to 1.71 mm² of cells that nobody has built |
| this Part, digital, held, rows of 4 | design arithmetic | 1219 (bound) | 2.46 | 0.079 J with an ideal reader; 1.6 to 2.0 J (0.85 ps), 2.3 to 3.0 J (0.40 ps) with Part VII's stage | exact while no read is wrong | 265 cm² |
| this Part, digital, swapped, rows of 4 | design arithmetic | 369 (bound) | 8.13 | 0.260 J with an ideal reader; 1.7 to 2.2 J (0.85 ps), 2.5 to 3.2 J (0.40 ps) with Part VII's stage | exact while no read is wrong | 0.0013 mm² (5 units) |
| this Part, digital, held, rows of 16 | design arithmetic | 1219 (bound) | 2.46 | 0.079 J with an ideal reader; 2.7 to 2.9 J (0.85 ps), 5.5 to 6.0 J (0.40 ps) with Part VII's stage | exact while no read is wrong | 265 cm² |
| this Part, digital, swapped, rows of 16 | design arithmetic | 369 (bound) | 8.13 | 0.260 J with an ideal reader; 2.9 to 3.0 J (0.85 ps), 5.6 to 6.2 J (0.40 ps) with Part VII's stage | exact while no read is wrong | 0.0013 mm² (5 units) |
| this Part, analogue, two bits per slot (A2), held | design arithmetic | 1219 (bound) | 2.46 | 0.079 J with an ideal reader; reads with the stage 9 to 21 J | 49 dB (0.85 ps), 27 dB (0.40 ps), hot arms, equal arms | 265 cm² |
| this Part, analogue, one slot per activation (A8), held | design arithmetic | 1219 (bound) | 2.46 | 0.079 J with an ideal reader; reads with the stage 2.9 J at 15 to 18 dB | 22 dB (0.85 ps), 18 dB (0.40 ps), hot arms, equal arms | 265 cm² |
| this Part, analogue, two bits per slot (A2), swapped | design arithmetic | 369 (bound) | 8.13 | 0.260 J with an ideal reader; reads with the stage 9 to 21 J | 49 dB (0.85 ps), 27 dB (0.40 ps), hot arms, equal arms | 0.0008 mm² (3 units) |
| this Part, analogue, one slot per activation (A8), swapped | design arithmetic | 369 (bound) | 8.13 | 0.260 J with an ideal reader; reads with the stage 2.9 J at 15 to 18 dB | 22 dB (0.85 ps), 18 dB (0.40 ps), hot arms, equal arms | 0.0003 mm² (1 unit) |
| NVIDIA H200 | published work (whitepaper, p. 5; p. 7) | 189 plain; 296 with the multi-token head, 306 with kernels in testing (measured) | not stated | not stated | the model's own runtime | – |
| NVIDIA H100 | published work (whitepaper, p. 5; p. 7) | 186 plain; 282 with the multi-token head, 291 with kernels in testing (measured) | not stated | not stated | the model's own runtime | – |
| RTX 5090 | published work (whitepaper, p. 5; p. 7) | 163 plain; 305 with the multi-token head, 312 with kernels in testing (measured) | not stated | 1.95 J, whole board, the model of September (Part III, 3.1, external) | the model's own runtime | – |
| RTX 4090 | published work (whitepaper, p. 5; p. 7) | 112 plain; 204 with the multi-token head, 204 with kernels in testing (measured) | not stated | not stated | the model's own runtime | – |

If the board's power were the same, the RTX 5090 would take 1.55 J per token with 2.5's plain decoding and 0.81 J with the
multi-token head (inferred: 1.95 J × 129.9 / 163 and / 312) [M, graphics_card_energy_if_power_is_the_same].

**Table 7. What is left for the electronics** per block of 32 products (a netlist check, 20,000 random blocks, all exact)
[N]. The same reduction gives Part III's own numbers: 236 full adders in 8 stages and a 12-bit ripple adder.

| version | reads per 32 products | bits handed over | full adders | share of the direct tree |
|---|---|---|---|---|
| direct tree (Part III's lane) | – | 256 | 248 | 100 % |
| D1 | 256 | 512 | 504 | 203 % |
| D2 | 128 | 256 | 248 | 100 % |
| D4 | 64 | 192 | 184 | 74 % |
| D8 | 32 | 128 | 120 | 48 % |
| D16 | 16 | 80 | 72 | 29 % |
| D32 | 8 | 48 | 41 | 17 % |
| A2 | 8 | 48 | 40 | 16 % |
| D2 to D32 with a flash reader | 128 to 8 | 256 | 248 | 100 % |

**Table 8. Slots per read with published parts, against the reader's load** (in brackets: reader-slots per bit product; the
smallest number is the cheapest read) [M, slots_per_read_against_load].

| version | K | 0.85 ps, 0.5 fF | 2 fF | 6 fF | 0.40 ps, 0.5 fF | 2 fF | 6 fF |
|---|---|---|---|---|---|---|---|
| D1 | 1 | 2 (2.00) | 8 (8.00) | 54 (54.00) | 3 (3.00) | 17 (17.00) | 117 (117.00) |
| D2 | 2 | 1 (0.50) | 3 (1.50) | 15 (7.50) | 2 (1.00) | 6 (3.00) | 32 (16.00) |
| D4 | 4 | 2 (0.50) | 5 (1.25) | 18 (4.50) | 4 (1.00) | 9 (2.25) | 38 (9.50) |
| D8 | 8 | 5 (0.62) | 9 (1.12) | 25 (3.12) | 10 (1.25) | 18 (2.25) | 53 (6.62) |
| D16 | 16 | 15 (0.94) | 21 (1.31) | 43 (2.69) | 32 (2.00) | 45 (2.81) | 91 (5.69) |
| D32 | 32 | 51 (1.59) | 62 (1.94) | 94 (2.94) | 107 (3.34) | 129 (4.03) | 200 (6.25) |

This reader has a fixed noise (0.75 mV behind 9.25 dB) and a fixed load. A receiver matched to each row would lose less with
long rows, because the power that a row offers per count falls as 1/K and not as 1/K² (inferred). Lane physics decides this.

**Table 9. Errors with unequal arms** (hot arms' noise, ideal reader, no trim, 1,500 dot products of 5,120; slopes of lane
design: one program) [A, C_drawn]. Error of the dot product against the exact integer result; pass line 42.5 dB; in
brackets the share of wrong reads.

| friction time, ps | length error of the arms (rms), no trim | D1 | D8 | D16 | D16 on/off | D32 | A2, rows of 4 | A2 | A8 |
|---|---|---|---|---|---|---|---|---|---|
| 0.85 | 0.0 % | exact | exact | exact | exact | exact | exact | 49 dB (6 × 10^-5) | 22 dB |
| 0.85 | 0.5 % | exact | exact | exact | 60 dB (1 × 10^-6) | exact | exact | 39 dB (1 × 10^-3) | 21 dB |
| 0.85 | 1.0 % | exact | exact | exact | 32 dB (6 × 10^-4) | 42 dB (1 × 10^-4) | 51 dB (4 × 10^-5) | 29 dB (0.021) | 20 dB |
| 0.85 | 2.0 % | exact | 44 dB (3 × 10^-5) | 25 dB (3 × 10^-3) | 15 dB (0.043) | 18 dB (0.035) | 26 dB (0.012) | 18 dB (0.17) | 18 dB |
| 0.40 | 0.0 % | exact | exact | exact | 41 dB (7 × 10^-5) | exact | 89 dB (1 × 10^-7) | 27 dB (8 × 10^-3) | 18 dB |
| 0.40 | 0.5 % | exact | exact | exact | 33 dB (4 × 10^-4) | 58 dB (6 × 10^-6) | 58 dB (4 × 10^-6) | 24 dB (0.019) | 18 dB |
| 0.40 | 1.0 % | exact | exact | 45 dB (1 × 10^-5) | 21 dB (7 × 10^-3) | 29 dB (2 × 10^-3) | 39 dB (7 × 10^-4) | 20 dB (0.07) | 17 dB |
| 0.40 | 2.0 % | 51 dB (1 × 10^-6) | 30 dB (5 × 10^-4) | 19 dB (0.013) | 12 dB (0.093) | 14 dB (0.079) | 21 dB (0.031) | 15 dB (0.25) | 15 dB |

**Table 10. Numbers of the cloud record that do not stand** [C].

| number of the cloud record | here | record | why |
|---|---|---|---|
| clock energy per token, bursts on or off, 0.85 ps, mJ | 0.04915 | 0.08 | the record takes 0.81 fJ, which holds 0.33 fJ of S-gate charging that a held weight does not need; the clock alone is 0.48 fJ |
| clock energy per token, bursts on or off, 0.40 ps, mJ | 0.08191 | 0.12 | the record takes 1.13 fJ, which holds 0.33 fJ of S-gate charging that a held weight does not need; the clock alone is 0.80 fJ |
| sums that leave unscaled at 16 bits, GB per token | 1.6 | 0.4 | the record sends one sum per weight group of 128; with activation blocks of 32 it is one per block, 800 M |
| cells of one tier, one block per tier, M | 380.1 | 400 | 400 M is all cells over 64; the LM head (1.27 G) needs 3 to 4 tiers of its own, so 68 tiers of 372 to 383 M cells |
| what moves between tiers, MB per token at 16 bits | 0.6554 | 8.3 | 8.3 MB is every output of every matrix; from tier to tier only the 5,120 values between two blocks climb, 0.66 MB |
| readers and burst switches sit in the two edge columns of a tier | not possible | stated | rows are 16 cells (28 um) long, so every unit needs its own readers; a 1-THz burst loses 1.1 to 8.6 dB per mm (Part VII, Table 15) and a tier is 20 mm wide, 22 to 171 dB. Only digital data can cross a tier. |

**Table 11. What a reader must do in one slot** (load 0.5 fF) [M, what_a_reader_must_do_in_one_slot].

| row | one count on a strip | noise allowed on a strip | noise of Part VII's parts | needed | energy per read at which the saving of held weights is used up | area of a row |
|---|---|---|---|---|---|---|
| D4, 0.85 ps | 5.56 mV | 1.24 mV | 1.54 mV | 1.2 times less | 3.5 pJ | 4.1 µm² |
| D16, 0.85 ps | 1.65 mV | 0.38 mV | 1.54 mV | 4.1 times less | 14.2 pJ | 16.6 µm² |
| D4, 0.40 ps | 3.82 mV | 0.83 mV | 1.54 mV | 1.9 times less | 3.5 pJ | 4.1 µm² |
| D16, 0.40 ps | 1.14 mV | 0.24 mV | 1.54 mV | 6.5 times less | 14.2 pJ | 16.6 µm² |

**Table 12. Holding the KV cache in the gates** (rows of 16, 8 slots) [M, KV_on_units]. Held values save about as much
traffic per cell as held weights: 2.7 bits (FP16 values in 6 trits) or 1.3 bits (4-bit values in 3 trits) against 1.75.

| context | form of a cached value | cells, 10^9 | sheet with gaps, cm² | reads per token | times the reads of the weights |
|---|---|---|---|---|---|
| 4k | 8 bits in 6 trits | 0.81 | 8 | 2.4 × 10^9 | 0.2 |
| 4k | 4 bits in 3 trits | 0.40 | 4 | 1.2 × 10^9 | 0.1 |
| 4k | one cell, 16 held levels | 0.13 | 1 | 4.0 × 10^8 | 0.0 |
| 32k | 8 bits in 6 trits | 6.44 | 67 | 1.9 × 10^10 | 1.5 |
| 32k | 4 bits in 3 trits | 3.22 | 33 | 9.7 × 10^9 | 0.8 |
| 32k | one cell, 16 held levels | 1.07 | 11 | 3.2 × 10^9 | 0.3 |
| 262k | 8 bits in 6 trits | 51.54 | 534 | 1.5 × 10^11 | 12.1 |
| 262k | 4 bits in 3 trits | 25.77 | 267 | 7.7 × 10^10 | 6.0 |
| 262k | one cell, 16 held levels | 8.59 | 89 | 2.6 × 10^10 | 2.0 |

**Table 13. The tiers of the held version** [M, tiers].

| item | number |
|---|---|
| tiers, one block of the model per tier | 64, and 4 more for the output head |
| cells of a tier | 382.7 million (block with linear attention), 372.2 million (block with full attention) |
| area of a tier: sheet; with 200 nm between arms; with 200 nm both ways | 3.07; 3.97; 5.32 cm² (side 20 mm for the second) |
| matrix steps of a block | 4, one after another: out, back, out, back (S to E, E to S, S to E, E to S) |
| rows of 16 in a tier = readers | 23.9 million, 28 µm long each |
| burst switches in a tier | 23.9 million at 16 rows per line; 0.3 to 2.6 million if a line runs as far as 1 dB of loss allows (0.12 to 0.91 mm, 148 to 1,158 rows) |
| loss of a 1-THz line across a tier | 22 to 171 dB (1.1 to 8.6 dB per mm) |
| what climbs from tier to tier | 5,120 values per block, 0.66 MB per token at 16 bits |
| what crosses the two edges inside one tier | 1.25 Mbit per token and block; all blocks together 8.3 MB of sums |
| lines over an edge (34,816 sums of 16 bits) | 69,645 at 69 Gbit/s if a matrix step takes 8 slots; 2.5 at 69 Gbit/s, or 175 at 1 Gbit/s, at 1,219 tokens/s |
| flight of a signal across a tier | 133 ps, 34 ns for the 257 crossings of a token (at half the speed of light, assumed) |
| cache beside an attention block | 134 MB at 32 k, 1,074 MB at 262 k; 3.4 and 27.3 mm² of memory at 0.315 Gbit per mm² (not checked) |
| cache and state against the activations that climb | 3,756 times as many bytes per token (32 k) |
| heat at 1,219 tokens/s, arms' clock alone | 0.12 W, 0.03 W per cm² of the stack |
| the same with the reads of Part VII's stage, rows of 4, 0.85 ps | 1,809 W; 6.8 W per cm² laid out flat, 456 W per cm² in the stack (46 K of the 55 K that Part I allows, before the stack's own resistance) |

**Table 14. The whole budget of lane design put on the versions** (hot arms' noise, ideal reader, 800 dot products of 5,120;
fixed errors taken as independent from cell to cell, although a clock line and a reader's scale act on many cells at once)
[E, whole_budget]. In brackets the share of wrong reads.

| friction time, ps | tolerances | trim | fixed error of a row of 16, steps | D8 | D16 | D16 without the parity | D32 | A2 | A8 |
|---|---|---|---|---|---|---|---|---|---|
| 0.85 | tight | no trim | 0.087 | exact | exact | 48 dB (3 × 10^-5) | exact | 40 dB (2 × 10^-3) | 22 dB |
| 0.85 | tight | trimmed | 0.032 | exact | exact | exact | exact | 49 dB (1 × 10^-4) | 22 dB |
| 0.85 | middle | no trim | 0.177 | exact | exact | 26 dB (0.011) | 39 dB (3 × 10^-4) | 28 dB (0.029) | 21 dB |
| 0.85 | middle | trimmed | 0.067 | exact | exact | 58 dB (3 × 10^-6) | exact | 43 dB (6 × 10^-4) | 22 dB |
| 0.85 | loose | no trim | 0.362 | 36 dB (1 × 10^-4) | 22 dB (7 × 10^-3) | 15 dB (0.18) | 16 dB (0.057) | 17 dB (0.21) | 18 dB |
| 0.85 | loose | trimmed | 0.153 | exact | exact | 29 dB (4 × 10^-3) | 47 dB (4 × 10^-5) | 30 dB (0.016) | 21 dB |
| 0.40 | tight | no trim | 0.102 | exact | exact | 32 dB (2 × 10^-3) | 58 dB (9 × 10^-6) | 25 dB (0.021) | 18 dB |
| 0.40 | tight | trimmed | 0.037 | exact | exact | 43 dB (1 × 10^-4) | exact | 27 dB (9 × 10^-3) | 19 dB |
| 0.40 | middle | no trim | 0.205 | exact | 44 dB (3 × 10^-5) | 20 dB (0.037) | 28 dB (3 × 10^-3) | 20 dB (0.081) | 18 dB |
| 0.40 | middle | trimmed | 0.077 | exact | exact | 37 dB (7 × 10^-4) | 89 dB (1 × 10^-6) | 26 dB (0.015) | 18 dB |
| 0.40 | loose | no trim | 0.406 | 28 dB (9 × 10^-4) | 18 dB (0.019) | 14 dB (0.24) | 14 dB (0.096) | 15 dB (0.27) | 16 dB |
| 0.40 | loose | trimmed | 0.155 | exact | exact | 25 dB (0.012) | 37 dB (3 × 10^-4) | 22 dB (0.045) | 18 dB |

**The swapped version with memory on top.** Its units need no area to speak of; the memory sets the footprint (144 mm² for
5.67 GB at 0.315 Gbit per mm², a density that the cloud record cites and that was not checked). One unit takes 0.49 TB/s of
weights over 265 µm², so vertical connections, not cells, will set the pitch of the units (inferred). Stacking helps this version where it
hurts: the speed grows with the bandwidth, 984 tokens per second at 8 TB/s and 2,460 at 20 TB/s (32 k) [M, traffic].

**A cache beside each attention block** would keep 2.46 GB per token inside the tiers. But one token uses the 16 caches one
after another, so each cache needs the whole bandwidth to keep the speed (inferred).

## 3. Method

- **Workload** (`work8.py`): shapes from Part III's Table T4; 11 checks against Part III's text, its program's output and
  the whitepaper, all passed.
- **Arithmetic of the unit** (`unit8.py`, own code): six input codes, rows of 1 to 32 cells, plain and parity decoding,
  thermal noise, fixed offsets, wrong reads at a rate. Tests (`t_unit8.py`, 10 of 10 passed): all block sums equal the
  integer reference on slices of four of the model's matrix shapes (9.3 million block sums, 660 million reads); Part III's
  yardstick comes out at 45.6 and 42.7 dB (Part III: 45.5 and 42.5); the closed forms for the error power agree with drawn
  errors within 5 %.
- **A form of the activations that needs no correction.** With a burst in every slot, numbers of the form 2a - 255 (a from 0
  to 255) are sums of plus and minus powers of two. The unit then needs no sum of the weights, and the rounding error is the
  same as that of the usual form (42.75 against 42.69 dB). This is a proposal of this lane (design).
- **Noise of the arms and unequal arms**: for cold arms lane design's stored predictions (`design\predictions8.json`, stored
  04:16:46 JST, SHA-256 8D415F5F...8829BA; design program, one program, 353 K), taken over into `design_numbers8.json`. They
  replace the cloud record's numbers, which lie within 3 % (noise) and 7 % (slopes) of them. For hot arms Part VII's F of 24
  and 16 (arithmetic on kinetic runs). 24 of 24 comparable cases of the cloud record's unit program agree with mine.
- **Reader of published parts** (`reader8.py`): rebuilt from Part VII's strip voltages, mixer and assumed amplifier. It gives
  back 17 reference values (11 of Part VII, 6 of the cloud's kinetic row) within 2 %. The comparators' own error is left out.
  The slots per read were tested by drawn dot products (`slots8.py`): 25 of 26 cases fall on the expected side of the pass
  line; the one other lies on the edge (31 in place of 32 slots).
- **Machine** (`machine8.py`): every input with its source under `inputs`. Clock energy 0.48 and 0.80 fJ per cell and slot
  (Part VII's physics report, the clock alone). A second way to 31 of its numbers (`t_machine8.py`) gives the same.
- **The parity** needs one stored bit per row: it moves the thresholds by one count if the number of nonzero weights is odd.
  The weights are held, so the bit is set once.
- **Adders** (`netlist8.py`): greedy 3:2 reduction, run on random blocks. **Cached keys** (`kv8.py`): 4,096 random keys, 6
  queries.
- **Result files** are written by programs; the tables above are made from them by `collect8.py`. Python 3.11.6, numpy 2.4.6
  (PY_VENV), 2 threads. The random numbers have fixed seeds in the programs.

## 4. Not done

- The two codes' numbers are not used: this lane may not open their folders. From lane design only the parts that were finished are used (its predictions and its budget of a row; its report was still an interim form of 04:20 JST, and its choice of the unit was open). Lane physics had not started, so its reader, its source and its tiers are not in these numbers.
- No energy or area for the 1-THz source, the burst switches, the clock lines, the holding circuits, the amplifier of a
  read, the host or the vertical connections.
- Not checked at a source (no network): the memory density of 0.315 Gbit per mm² (cloud record), the published devices
  behind Part VII's reader (taken from Part VII), the energy of 4 pJ per bit (taken from Part III).
- Not set beside the unit, for lack of a source here: digital chips that already hold weights in on-chip memory. A reader of
  the paper will ask for this comparison, because held weights are their selling point too. Lane physics or lane check
  should look for published numbers.
- Real weights and activations of the model: random ternary weights (a third zeros, assumed) and Student-t activations.
- Correlated errors of a clock line or of a reader's scale: only estimated (`error_model.json`, other_errors).
- The trim was not run here; what it leaves is taken from lane design.

## 5. Rule breaks

None known. No network, no git command, nothing installed; written only inside `arch\`. The folders `first\` and `second\`
were not opened. Two slips that were put right: a section of `notes.md` first carried a time that had not come yet (twice),
and the first summary line of the exactness test did not depend on the test's result.
