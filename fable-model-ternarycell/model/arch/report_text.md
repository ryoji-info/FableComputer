# Lane arch, round 1: the machine for Ternary Bonsai 2.5 27B, as design arithmetic

Lane arch of PLAN8.md, Section 6, points 1 to 5. Made on 27 December 2026 from 03:30 to {{TIME}} JST by one subagent (Claude Opus 5.6).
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

{{T1}}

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

{{T2}}

**Table 3. The versions, with held weights or swapped ones alike** [M, versions; A, B_versions; N]. Two numbers joined by a
semicolon are for 0.85 and 0.40 ps. D2 to D32 have a burst in every slot and use the parity; D1 and "on/off" do not. "Wrong
reads allowed": the error power of the reads equals that of the 8-bit blocks
(Part III's pass line). Published parts: Part VII's mixer and assumed amplifier, load 0.2 to 0.5 fF, settings exact.

{{T3}}

**Table 4. Held, in between, swapped** [M]. Tokens per second are bounds by the memory, not measured rates; an H100 reaches a
third of the same bound (186 of 560 tokens per second at 3.35 TB/s, short context).

{{T4}}

With the published parts of Table 3 a read lasts 2 to 32 slots, and the swapped version needs that many times more units.
The levels of held weights may fade: written again every 64 ms they cost 89 GB/s, every second 5.7 GB/s, against 6.9 TB/s
of weights that no longer move at 1,219 tokens per second [M, refresh_of_held_weights].

**Table 5. In between: how many tokens share one loading** (32 k, 3 TB/s, rows of 16) [M, in_between_reuse].

{{T5}}

The other way to stand in between is to hold a part of the model. The traffic falls in proportion to the area: half of the
model is 133 cm² (with 200 nm between arms) and gives 567 tokens per second at 32 k [M, in_between_partly_resident].

**Table 6. The comparison** [M; W; whitepaper]. The rates of the graphics processors are measured, those of the units are
bounds. The plain rates (128 tokens generated) and those with the multi-token head (36 real prompts) come from different
prompts and machines, and the whitepaper asks not to set them against each other (p. 6). No row for the units holds the energy of the host, of the 1-THz source, of the burst switches or of
the lines.

{{T6}}

If the board's power were the same, the RTX 5090 would take 1.55 J per token with 2.5's plain decoding and 0.81 J with the
multi-token head (inferred: 1.95 J × 129.9 / 163 and / 312) [M, graphics_card_energy_if_power_is_the_same].

**Table 7. What is left for the electronics** per block of 32 products (a netlist check, 20,000 random blocks, all exact)
[N]. The same reduction gives Part III's own numbers: 236 full adders in 8 stages and a 12-bit ripple adder.

{{T7}}

**Table 8. Slots per read with published parts, against the reader's load** (in brackets: reader-slots per bit product; the
smallest number is the cheapest read) [M, slots_per_read_against_load].

{{T8}}

This reader has a fixed noise (0.75 mV behind 9.25 dB) and a fixed load. A receiver matched to each row would lose less with
long rows, because the power that a row offers per count falls as 1/K and not as 1/K² (inferred). Lane physics decides this.

**Table 9. Errors with unequal arms** (hot arms' noise, ideal reader, no trim, 1,500 dot products of 5,120; slopes of lane
design: one program) [A, C_drawn]. Error of the dot product against the exact integer result; pass line 42.5 dB; in
brackets the share of wrong reads.

{{T9}}

**Table 10. Numbers of the cloud record that do not stand** [C].

{{T10}}

**Table 11. What a reader must do in one slot** (load 0.5 fF) [M, what_a_reader_must_do_in_one_slot].

{{T11}}

**Table 12. Holding the KV cache in the gates** (rows of 16, 8 slots) [M, KV_on_units]. Held values save about as much
traffic per cell as held weights: 2.7 bits (FP16 values in 6 trits) or 1.3 bits (4-bit values in 3 trits) against 1.75.

{{T12}}

**Table 13. The tiers of the held version** [M, tiers].

{{T13}}

**Table 14. The whole budget of lane design put on the versions** (hot arms' noise, ideal reader, 800 dot products of 5,120;
fixed errors taken as independent from cell to cell, although a clock line and a reader's scale act on many cells at once)
[E, whole_budget]. In brackets the share of wrong reads.

{{T14}}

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

- The two codes' numbers are not used: this lane may not open their folders. {{STATE_OTHER}}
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
