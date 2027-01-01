# For the paper: the machine in one table (lane arch, second sitting)

Design arithmetic (one program) unless a label says otherwise. Nothing is built, and the language model was not run. Two values with a stroke are for friction times of 0.85 / 0.40 ps. Energies are J per token at 32 k of context, 1-THz power counted at the supply (0.2 %).

| version | exact in the model? | energy, ideal reader | energy, published parts | tokens per second: bound of the memory; at the card's 253 W | area | tiers | missing |
|---|---|---|---|---|---|---|---|
| digital, weights held | yes (a) | 0.13 / 0.16 | 7.1 / 14.4; without trim 9.4 / 25.1 | 1,219; 36 / 18 | 356 cm², 6.4 billion readers | 64 + 4 | (b) |
| digital, 16 requests per loading | yes (a) | 0.14 / 0.17 | 7.1 / 14.4 | 1,065; 36 / 18 | 114 / 139 mm² for cooling | 1 | (b) |
| digital, weights swapped | yes (a) | 0.31 / 0.34 | 7.3 / 14.6 | 369; 35 / 17 | 39 / 48 mm² for cooling | 1 | (b) |
| analogue 2 bit, held | only with a trim | 0.10 / 0.10 | 33.7 / 80.9 | 1,219; 8 / 3 | as digital | 64 + 4 | (b), a holder of the trim |
| analogue, one slot per activation, held | no: 34 / 33 dB at best | 0.08 / 0.08 | above 1,000 | 1,219; below 1 | as digital | 64 + 4 | (b), arms equal to 0.15 / 0.13 % |
| graphics card, whole board | - | - | 1.95 (external); 1.55 and 0.81 for 2.5 (inferred) | 130; 163 and 312 | - | - | - |
| chips that hold their model, scaled | - | - | 0.047 (maker's claim), 0.20 (measured) (published work) | - | - | - | - |

(a) Four cells on one reader: 0 wrong of 4,096 reads in each of two codes at each friction time (in-model, two codes; arms at 353 K, ideal reader). This bounds the rate at 7 in 10,000. By a normal estimate less than one read per token is wrong with hot arms, with lane design's middle tolerances and without a trim.
(b) A 1-THz source that turns 0.8 / 1.6 % of its supply into waves (published 0.2 %), or mixers 4 / 8 times faster at the same power, to equal the card alone.

## Three sentences

1. Weights can stay in the gates or be swapped, and four cells on one reader count without a wrong read (in-model, two codes).
2. With published parts one token costs 4 / 7 times the energy of a graphics card, because the oscillators of the 1-THz mixers take 94 / 93 % of it; chips that hold their model already need far less than the card (design arithmetic on published devices; published work).
3. Weights that stay save 5.67 GB of traffic per token, worth 0.18 J, but the reads cost 39 / 79 times that; stacking saves area and wires, no read and no joule (design arithmetic).

## Claims

| claim | label | file: key |
|---|---|---|
| energies, slots, tokens per second | design arithmetic on published devices | `result_arch2.json`: M3_energy_by_part, M8_numbers.published_parts |
| ideal reader | design arithmetic | `result_arch2.json`: M8_numbers.ideal_reader |
| 0 of 4,096; F 33.2 ; 34.3 / 24.2 ; 24.5 | in-model, two codes | `error_model2.json`: versions.D4.cases |
| less than one wrong read per token without a trim | normal estimate; kinetic and design program | `error_model2.json`: whole_budget |
| 34 / 33 dB | design arithmetic on lane design's budget | `result_arch2.json`: M3_A8 |
| 356 cm², 6.4 billion readers, 64 + 4 tiers | design arithmetic | `result_arch2.json`: M3_three_forms, M7 |
| heat of 100 W/cm² | assumption | `result_arch2.json`: M3_three_forms |
| 0.2 % at 0.86 THz | published work | `physics\sources.md`: 31 |
| needed source, faster mixers | design arithmetic | `result_arch2.json`: M4_against_the_card |
| 1.95 J, 130 tokens/s | external | Part III, Section 3.1 |
| 163 and 312 tokens/s | published work | whitepaper, pp. 5, 7 |
| 0.047 and 0.20 J | published work, scaled (inferred) | `result_arch2.json`: M5; `sources.md`: 7, 8 |
| 5.67 GB | external | Part III, Section 3 |

Not to be claimed: that any version is faster, smaller or cheaper than what exists; that "exact" was counted at 10^10 reads.
