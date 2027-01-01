# For the paper: what the errors of the unit do (lane err)

Label of everything here: **a small ternary network** (one program; lane check rebuilds its forward pass with a second), unless
a line names another label. File names are those of `part8\model\err\`; keys are those of `result_err.json`.

## Text that could stand in the paper

**What was tested.** The 27-billion-parameter model could not be run with errors put in, and its weights were not
downloaded. So a small ternary network was trained on this computer on the published Parts of this series, with bytes as
tokens and the last tenth of each Part held out. It has 4 blocks of width 256 and 2.75 million parameters. Every attention
and MLP matrix and the output head is ternary in groups of 128, and every input of a ternary matrix is cut into 8-bit blocks
of 32, as in the model of the request. The errors of the unit go into the sums of 32 products, as lane arch's arithmetic
describes them. What holds for this network need not hold for 27 billion parameters, and the whitepaper remarks that agentic
coding is hurt most by compression, because one bad action can derail a long episode.

**The floor.** The output of such a network is fixed only to a mean KL divergence of about 1e-4. The 8-bit blocks alone move
it by 1.4e-4, 32-bit against 64-bit arithmetic by 7e-5. The whitepaper's yardsticks for harmless numerical differences lie in
the same range.

**The digital version.** With the arms' own noise, as both codes and lane design give it, not one read of a row of 16 cells
with the parity goes wrong in 1.1e11 reads, so the network gives exactly the output of the error-free unit. At lane arch's
pass line every version costs the same, a KL of 1.6e-4, about what the 8-bit blocks cost. Rare large errors (wrong counts)
and dense small ones (unrounded reads) of the same power do the same damage, so Part III's yardstick is a fair proxy here.
Arms 2 % unequal without a trim misread 0.3 to 1.3 % of the reads and change the most likely next byte at 2.3 to 5.0 % of
positions.

**The analogue versions.** One slot per activation changes the most likely next byte at 2.8 to 5.6 % of positions with the
arms' own noise, and at 3.2 to 7.0 % with the fixed errors of lane design's budgets. Two bits per slot stays on the floor at
0.85 ps and changes the top byte at 2.2 % of positions with hot arms at 0.40 ps.

**The reader decides.** With published parts in one slot, only pairs of cells at 0.85 ps stay on the floor. A row of 16
needs about 100 slots per read with lane physics' reader; at 10 slots it changes the top byte at 4.4 % of positions.

**Errors as random seeds.** A noisy last read is not a sampler at a temperature. Normal noise has thinner tails than the
Gumbel noise that would make it exact: at T = 1 the best equal noise leaves a KL of 0.028 from true sampling, 0.007 with the
recommended top-k and top-p. The unit's own noise fits worse, because an output's noise grows with its row of weights (KL
0.15), and it is 14 to 33 times too small for T = 1; as it is, it stands for T of about 0.03 to 0.06. Noise inside the
network is no temperature at all. A seed gives the same text again; noise does not.

**Errors as error correction.** The parity of a count is a real code. At a read noise of 0.25 steps it cuts the wrong reads
of a row of 16 from 4.6e-2 to 6.3e-5, and reading again when the parity is wrong cuts them to 2e-9 at 1.05 reads per result.
Averaging and majorities help only against noise that changes from read to read, and they cost reads. The network damps the
relative size of an error from layer to layer and in its output head, but removes none. Training with the errors switched
on did not win the loss back. Errors break loops of repeated text under greedy decoding, but the text gets less likely, as
with any sampler. **Noise corrects nothing by itself.**

## Tables

**Table A. The cases in the network** (2,048 held-out positions and 20 draws; fixed errors on 512 positions and 20 patterns).

| case | source | KL from the clean output | top byte changed |
|---|---|---|---|
| rows of 16, parity, arms' own noise (cold or hot) | both codes, lane design, Part VII | 0 (no wrong read expected in 1.1e11) | 0 |
| the same, arms 2 % unequal, no trim, 0.85 / 0.40 ps | lane design's slopes | 2.3e-3 / 9.7e-3 | 2.3 / 5.0 % |
| the same, the first code's set U (1 %), 0.85 / 0.40 ps | code first | 1.0e-5 / 6.0e-5 | 0.11 / 0.45 % |
| one slot per activation, arms' own noise | both codes, lane design | 4.0e-3 to 8.5e-3 | 2.8 to 4.0 % |
| one slot per activation, hot arms, 0.40 ps | Part VII | 1.6e-2 | 5.6 % |
| two bits per slot, rows of 16, hot arms, 0.40 ps | Part VII | 2.3e-3 | 2.2 % |
| pairs of cells, published parts, one slot, 0.85 / 0.40 ps | lane arch's reader | 3.7e-5 / 8.1e-4 | 0.25 / 1.3 % |
| rows of 16, lane physics' reader A, 10 slots, 0.85 ps | lane physics | 9.9e-3 | 4.4 % |
| rows of 16, published parts, one slot | lane arch's reader | above 0.15 (29 to 46 % of reads wrong) | above 17 % |
| the 8-bit blocks themselves (for scale) | this lane | 1.4e-4 | 0.49 % |

**Table B. Seeds and codes.**

| question | answer |
|---|---|
| noise in the last read for T = 1 (equal normal noise; with top-k 20, top-p 0.95) | size 1.77 logits, KL 0.028; 1.55 and 0.0069 |
| the unit's own noise in the last read | stands for T = 0.03 to 0.06; for T = 1 it needs 0.43 to 0.51 steps per cell, KL 0.15 left |
| noise inside the network | best single T removes 0 to 46 % of the KL; not a temperature |
| a seed again; the same noise again | 160 of 160 runs identical; 0 to 1 of 160 |
| wrong reads of a row of 16 at 0.25 steps: plain; parity; detect and repeat; mean of 2; majority of 3 | 4.6e-2; 6.3e-5; 2.1e-9 (1.05 reads); 1.5e-8; 6.0e-9 |
| training with the errors on (250 steps) against the same training without | higher loss under the same errors (e.g. 1.977 against 1.966 nats per byte) |

## Claims, labels, sources

| claim | label | file and key |
|---|---|---|
| network: 4 blocks of width 256, 2.75 million parameters, 32.6 % zero weights, trained 62.9 min on 3 threads | a small ternary network | `net\ternary.npz` (cfg), `out\ternary.log`; result_err.json: network.networks |
| the output is fixed only to a KL of about 1e-4: 8-bit blocks 1.37e-4, 32 against 64 bits 7.0e-5, 1e-7 on the embedding 2.5e-5 | a small ternary network | network.base; `out\t_round8_ternary.json` |
| whitepaper yardsticks: mean KL 5e-5 to 4e-4 (3.6e-4 stock llama.cpp, 5.2e-5 drafting on and off), same top token at 99.3 % | published work (whitepaper, p. 6) | yardsticks.whitepaper |
| arms' own noise: no wrong read expected in 1.1e11 reads for rows of 16 with parity | a small ternary network on rates that are in-model, one code each (first; second) and one program (lane design), and Part VII's arithmetic for hot arms | D1.cases |
| at the pass line of D1, D8, D16, D32, A2 the KL is 1.58e-4 to 1.62e-4 | a small ternary network on design arithmetic (lane arch's pass rates) | D1.pass_lines |
| wrong counts and dense noise of equal power give KLs within about 10 % | a small ternary network | D1.equal_power |
| A8: top byte changed at 1.57 / 2.53 / 4.67 % at 30 / 25 / 20 dB | a small ternary network | D1.analogue |
| A8 with the arms' own noise: 2.8 to 4.0 %; hot arms at 0.40 ps 5.6 % | a small ternary network on in-model rates (codes, lane design) and Part VII | D1.cases |
| rows of 16 with 2 % unequal arms: 2.9e-3 and 1.3e-2 of reads wrong, KL 2.3e-3 and 9.7e-3 | a small ternary network on lane design's slopes (in-model, one program) | D1.cases |
| published readers in one slot: only pairs at 0.85 ps stay on the floor; rows of 16 need about 100 slots (reader A) | a small ternary network on design arithmetic of published devices (lane arch; lane physics) | D1.cases |
| errors put into the first block: relative error falls 4.4-fold over three blocks; the head cuts it five-fold; blocks add within 1 to 9 % | a small ternary network | D1.layers |
| one wrong read: total KL 8.8e-4 (median 4e-8); many wrong reads add 14 to 760 times less than single ones | a small ternary network; the cause is inferred | D1.single_read; D1.rates |
| greedy runs: another batch size alone makes 5 of 8 runs leave within 512 bytes; p = 1e-3 makes 99 % leave (median 107 bytes) | a small ternary network | D1.greedy |
| noisy last read against sampling: KL 0.028 (0.0069 with the filter) for equal noise; 0.15 for the unit's own noise; 14 to 33 times too small | a small ternary network (exact integrals) | D2.last; D2.unit_as_it_is |
| inside noise is not a temperature | a small ternary network | D2.inside |
| a seed repeats, noise does not (160 of 160 against 0 to 1 of 160) | a small ternary network | D2.seeds |
| parity, detect-and-repeat, averaging, majority: wrong results per read | arithmetic of one read (closed forms, checked by drawing) | D3.code_closed_forms |
| the same in the network (KL 1.6e-2, 2.0e-4, 2.5e-6, 2.0e-5, 8.1e-6 at 0.25 steps) | a small ternary network | D3.code_in_the_network |
| training with the errors on did not win the loss back | a small ternary network (250-step fine-tunes) | D3.training_with_errors |
| errors break loops but lower the text's likelihood, as a sampler does; the held-out loss gain is over-confidence (best T 1.52) | a small ternary network | D1.greedy; network.temperature |

**Not to be claimed:** anything about the 27-billion-parameter model itself; that errors help a network; that the unit's
noise can serve as a sampler without more than a change of its size; numbers of the cases that were not run (stage 3 of the
cases, most fixed errors of rows of 16; see REPORT.md, "Not done").

## Second sitting, on the card

Added on 27 December 2026 by the second sitting of this lane; nothing above this section was changed. Label: a small ternary network
(one program); the networks are small and trained on the series' own papers, not the language model of the request, and a trend over
sizes is a trend of three small networks, not a statement about 27 billion parameters.

**Where.** `REPORT_G.md`; tables in `card\` (`g4_table.md`: the three networks side by side; `d3_summary.md`: training with errors;
`g1b_table196.md`: all 196 cases; `g1c_findings.md`: lane check's findings and the corrected sentences; `g1c_kinetic.md`: the cases with
lane physics' noise of hot arms).

**What the larger networks confirm** (6 x 384 with 9.0 million and 8 x 512 with 21.2 million parameters, the same kind and recipe): the
digital version with the arms' own noise and rows of 16 with the parity changes nothing; at the rates that matter wrong counts cost the
same in all three networks; lane arch's pass line costs about what the small network's 8-bit blocks cost; a noisy last read is no
sampler at a temperature; noise inside the network is no temperature; noise corrects nothing by itself.

**What they change, for the text above:** "the output of such a network is fixed only to a mean KL of about 1e-4" holds for the small
network only (the 8-bit blocks move the larger ones by 1.1e-3 and 5.8e-3); strong errors cost the larger networks less; one wrong read
costs less in a larger network. With lane physics' kinetic noise of hot arms, one slot per activation changes the top byte at 5.0 and
7.4 % of positions (not 3.7 and 5.6 %). "Training with the errors switched on did not win the loss back" now rests on training from the
first step too (two seeds): worse under the noise it was trained with, better only under much stronger noise (5 dB).

**Corrections from lane check that a text must take** (`card\g1c_findings.md`): single cells read with the sign of the burst stay on the
floor with published parts in one slot at both friction times (E1); "not one wrong read in 1.1e11" is a normal estimate, not a count
(E3); the KL here is per byte, the whitepaper's per token (E18); a row of 16 with lane physics' reader needs four taps and 21 or 47
slots (E13); the whitepaper's remark in own words (E5).
