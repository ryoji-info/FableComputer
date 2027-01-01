**Table 2. The versions with the reader of published parts (lane physics' reader A, tap load 0.5 fF, hot arms, middle budget of fixed errors). In brackets: without the trim. Two values with a stroke: 0.85 / 0.40 ps** [design arithmetic (one program) on published devices, a field calculation, one kinetic program and one design program]

| version | decisions per token | full adders left per 32 products | slots per read at Part III's line (520,808 wrong reads per token; A2: 1.3 million) | slots for less than one wrong read per token | reads and clock, J per token from the supply, at the line | the same, less than one wrong read per token | the same at the devices (trimmed) | first sitting (stage of 1 W, Part III's line) |
|---|---|---|---|---|---|---|---|---|
| D1: one cell per tap | 2.0 × 10^11 | 248 | 1 (1) / 1 (1) | 1 (1) / 2 (2) | 5.3 (5.3) / 5.3 (5.3) | 5.3 (5.3) / 10.4 (10.4) | 0.77 / 1.37 | 1 to 2; 2 to 3 slots, 4.5 to 7.8; 5.9 to 8.9 J (bursts on or off) |
| D2: two cells per tap | 1.0 × 10^11 | 248 | 1 (1) / 2 (2) | 2 (3) / 4 (6) | 2.7 (2.7) / 5.4 (5.4) | 5.3 (7.9) / 9.3 (13.9) | 0.77 / 0.11 | 1; 1 to 2 slots, 2.3 to 3.9; 2.3 to 3.9 J |
| **D4: rows of 16 as four taps of 4, each decoded, logic adds** | 5.1 × 10^10 | 184 | 3 (3) / 5 (6) | 6 (8) / 12 (21) | 4.1 (4.1) / 6.0 (7.2) | 7.0 (9.4) / 14.3 (25.0) | 0.11 / 0.13 | 2; 3 to 4 slots, 1.5 to 1.9; 2.2 to 3.0 J |
| D16: four taps added at base band | 1.3 × 10^10 | 72 | 9 (16) / 18 (56) | 24 (never) / 55 (never) | 10.5 (18.6) / 21.5 (66.5) | 27.9 (never) / 65.3 (never) | 0.17 / 0.24 | - |
| D16: one tap (no real strip does this) | 1.3 × 10^10 | 72 | 25 (49) / 55 (167) | 71 (never) / 164 (never) | 8.2 (15.8) / 19.4 (58.8) | 22.9 (never) / 57.7 (never) | 0.10 / 0.20 | 14 to 15; 29 to 32 slots, 2.6 to 2.8; 5.4 to 5.9 J (strip as a point) |
| A2: two bits per slot, taps of 4 | 2.6 × 10^10 | 120 | 19 (47) / 41 (258) | 59 (never) / 140 (never) | 10.9 (26.8) / 23.7 (148.9) | 33.6 (never) / 80.8 (never) | 0.15 / 0.30 | 102 to 109; 212 to 229 slots, 9.5 to 10.1; 19.7 to 21.2 J (rows of 16) |
| A8: one slot per activation, not rounded | 6.4 × 10^9 | - | 8,204 / 17,587, noise alone; the fixed errors stop it at 34 / 33 dB (25 / 24) | no such target | 1,147 / 2,467 | - | 3.8 / 8.2 | 14,876 to 16,033; 31,198 to 33,708 slots |

**Table 2b. Lane physics' table of cells against read time, for the taps that a real strip allows (reader A, trimmed, one tap): F with the parity; wrong per read; pJ per read at the devices** [lane physics, p3_reader8.json: arithmetic on published devices, a field calculation and one kinetic program]

| cells on the tap | friction, ps | 1 slot (14.5 ps) | 10 slots (0.14 ns) | 100 slots (1.4 ns) | 10,000 slots (145 ns) |
|---|---|---|---|---|---|
| 1 | 0.85 | 7.8; 6 × 10^-15; 3.77 | 23.0; below 10^-20; 1.14 | 47.6; below 10^-20; 7.41 | 59.5; below 10^-20; 729 |
| 1 | 0.40 | 5.3; 1 × 10^-7; 3.77 | 16.1; below 10^-20; 1.14 | 37.2; below 10^-20; 7.43 | 51.7; below 10^-20; 732 |
| 2 | 0.85 | 5.1; 4 × 10^-7; 4.59 | 15.0; below 10^-20; 1.55 | 32.5; below 10^-20; 7.57 | 42.1; below 10^-20; 733 |
| 2 | 0.40 | 3.5; 6 × 10^-4; 4.59 | 10.5; below 10^-20; 1.56 | 25.2; below 10^-20; 7.62 | 36.5; below 10^-20; 739 |
| 4 | 0.85 | 3.0; 3 × 10^-3; 6.25 | 9.0; 2 × 10^-19; 2.38 | 21.1; below 10^-20; 7.89 | 29.7; below 10^-20; 742 |
| 4 | 0.40 | 2.0; 4 × 10^-2; 6.25 | 6.3; 4 × 10^-10; 2.39 | 16.0; below 10^-20; 8 | 25.8; below 10^-20; 753 |

**Table 3. From lane physics' row of 16 to this unit: reads and clock from the supply** [design arithmetic (one program) on published devices]

| step | slots per read | J per token |
|---|---|---|
| lane physics: row of 16, four taps added at base band, one wrong read in 10^9, trimmed | 21 / 47 | 24.4 / 55.8 |
| the same, each tap decoded by itself, logic adds | 5 / 10 | 5.9 / 12.0 |
| the same, less than one wrong read per token | 6 / 12 | 7.0 / 14.3 |
| the same without a trim | 8 / 21 | 9.4 / 25.0 |
| the same, clock stays on and the receiver integrates over the whole read | 4.24 / 10.6 | 5.1 / 13.0 |
| no trim, a burst per slot, but Part III's line (520,808 wrong reads per token) | 3 / 6 | 4.1 / 7.2 |
| no trim, Part III's line, clock stays on | 1.63 / 3.28 | 2.3 / 4.6 |

**Table 4. Energy per token by part, 32 k of context, taps of 4, less than one wrong read per token unless said; arms and oscillators divided by the 0.2 % of the best published source** [design arithmetic (one program) on published devices]

| part, J per token | digital, held, trimmed | digital, held, no trim | digital, 16 requests per loading, trimmed | digital, swapped, trimmed | digital, held, no trim, at Part III's line | analogue 2 bit, held, trimmed | analogue, one slot per activation, held: the line by noise alone | first sitting (held, one slot per read) |
|---|---|---|---|---|---|---|---|---|
| arms' clock | 0.27 / 0.88 | 0.35 / 1.54 | 0.27 / 0.88 | 0.27 / 0.88 | 0.13 / 0.44 | 0.73 / 2.78 | 4.65 / 17.74 | 0.0001 / 0.0002 at the gates; source not priced |
| oscillators of the mixers | 6.68 / 13.35 | 8.90 / 23.37 | 6.68 / 13.35 | 6.68 / 13.35 | 3.34 / 6.68 | 32.83 / 77.89 | 1,141 / 2,446 | not priced |
| amplifiers | 0.009 / 0.018 | 0.012 / 0.031 | 0.009 / 0.018 | 0.009 / 0.018 | 0.45 / 0.009 | 0.044 / 0.10 | 1.52 / 3.26 | not priced |
| converters | 0.084 / 0.084 | 0.084 / 0.084 | 0.084 / 0.084 | 0.084 / 0.084 | 0.17 / 0.084 | 0.036 / 0.036 | 0.020 / 0.020 | 0.06 to 0.12 for comparators; 1.5 to 8.9 with the stage of 1 W |
| adders | 0.00013 / 0.00013 | 0.00013 / 0.00013 | 0.00013 / 0.00013 | 0.00013 / 0.00013 | 0.00013 / 0.00013 | 0.00008 / 0.00008 | not counted | counted, not priced |
| new levels on the gates | 0 / 0 | 0 / 0 | 4.6 × 10^-7 / 4.6 × 10^-7 | 7.3 × 10^-6 / 7.3 × 10^-6 | 0 / 0 | 0 / 0 | 0 / 0 | 0.000008 (swapped) |
| memory traffic | 0.079 / 0.079 | 0.079 / 0.079 | 0.090 / 0.090 | 0.26 / 0.26 | 0.079 / 0.079 | 0.079 / 0.079 | 0.079 / 0.079 | 0.079 (swapped 0.260) |
| host (arithmetic alone) | 0.005 / 0.005 | 0.005 / 0.005 | 0.005 / 0.005 | 0.005 / 0.005 | 0.005 / 0.005 | 0.005 / 0.005 | 0.005 / 0.005 | not priced |
| **all, from the supply** | **7.1 / 14.4** | **9.4 / 25.1** | **7.1 / 14.4** | **7.3 / 14.6** | **4.2 / 7.3** | **33.7 / 80.9** | **1,147 / 2,467** | 0.079 with an ideal reader; 1.6 to 3.0 (rows of 4) |
| all, at the devices (1-THz power as delivered) | 0.19 / 0.21 | 0.20 / 0.25 | 0.20 / 0.23 | 0.37 / 0.40 | 0.70 / 0.19 | 0.23 / 0.39 | 3.9 / 8.3 | - |
| slots per read | 6 / 12 | 8 / 21 | 6 / 12 | 6 / 12 | 3 / 6 | 59 / 140 | 8,204 / 17,587 | 1 |
| tokens per second at 253 W, the card's own power | 36 / 18 | 27 / 10 | 36 / 18 | 35 / 17 | 61 / 35 | 8 / 3 | 0.2 / 0.1 | - |

**Table 5. The digital unit in its three forms (taps of 4, less than one wrong read per token, trimmed, 32 k of context). 'One sign per ns': the slow input of point (c)** [design arithmetic (one program) on published devices]

| item | held | 16 requests share a loading | swapped for every token | first sitting (held; in between; swapped) |
|---|---|---|---|---|
| cells: reads back to back; one sign per ns | 25.6 × 10^9 | 19,200 / 38,144; 218,368 | 6,656 / 13,312; 75,776 | 25.6 × 10^9; 3,328; 1,280 |
| units of 256 cells: reads back to back; one sign per ns | 10^8 | 75 / 149; 853 | 26 / 52; 296 | 10^8; 13; 5 |
| units that work at one time | 85 / 170; 975 | 74 / 148; 852 | 26 / 51; 295 | - |
| taps (each two mixers and two amplifiers): back to back; one sign per ns | 6.4 × 10^9 | 4,800 / 9,536; 54,592 | 1,664 / 3,328; 18,944 | 1.6 × 10^9; 208; 80 readers |
| area of the cells (200 nm of space on all sides) | 356 cm² | 0.027 / 0.053; 0.30 mm² | 0.009 / 0.019; 0.11 mm² | 265 cm²; 0.0034; 0.0013 mm² (space between arms only) |
| chip that the heat of the devices asks for at 100 W/cm²; with the sources on it, mm² | 130 / 159; 8,575 / 17,470 | 114 / 139; 7,496 / 15,272 | 39 / 48; 2,596 / 5,289 | not given |
| bound by the memory, tokens per second in all; for one stream (3 TB/s) | 1,219; 1,219 | 1,065; 67 | 369; 369 | the same |
| bound by the array if all of a matrix ran at once, µs per token | 0.18 / 0.36; 2.1 | set by the number of units | set by the number of units | 0.030 |
| supply power at the memory's bound, kW | 8.6 / 17.5 | 7.5 / 15.3 | 2.6 / 5.3 | not given |
| **what bounds it: power.** Tokens per second at 253 W | 36 / 18 | 36 / 18 | 35 / 17 | memory |
| the same without a trim | 27 / 10 | 27 / 10 | 26 / 10 | - |
| weights that stream into one unit, Gbit/s: back to back; one sign per ns | none | 37 / 18; 3 | 589 / 294; 51 | none; 280; 4,420 (512 nodes) |
| power while a matrix runs | FFN gate and up at once: arms 7.4 / 12.3 kW and oscillators 134 kW at 1 THz, 71 / 73 MW from the supply | one unit that reads: arms 11 / 18 mW, oscillators 192 mW at 1 THz, 101 / 105 W from the supply | the same unit | 7.4; 12.2 kW (arms); 138; 229 mW; 53; 88 mW |

**Table 5b. The analogue versions in the three forms (taps of 4, cells and area as in Table 5; the first sitting had 3 and 1 swapped units with one slot per read)** [design arithmetic (one program) on published devices]

| item | held | 16 requests share a loading | swapped for every token |
|---|---|---|---|
| **two bits per slot, trimmed**: units of 256 cells | 10^8 (at work 417 / 989) | 365 / 865 | 127 / 300 |
| one sign and size per read: rate on a clock line, GBd | 1.17 / 0.49 | 1.17 / 0.49 | 1.17 / 0.49 |
| bound by the memory, tokens/s; at 253 W | 1,219; 8 / 3 | 1,065; 8 / 3 | 369; 7 / 3 |
| supply power at the memory's bound, kW | 41 / 98 | 36 / 86 | 12 / 30 |
| chip for the heat of the devices, mm² | 179 / 367 | 157 / 321 | 54 / 111 |
| **one slot per activation**, the line by noise alone: units | 10^8 (at work 14,488 / 31,059) | 12,665 / 27,151 | 4,386 / 9,403 |
| supply power at the memory's bound, kW | 1,398 / 3,007 | 1,222 / 2,629 | 423 / 910 |

**Table 6. The value each outer part would have to reach, and how far the published one is away. Against the card (1.95 J, external): this part alone changes. Against the best chip in silicon of Table 9 (0.047 J, scaled): every other outer part costs nothing** [design arithmetic (one program) on published devices; laws: arithmetic]

| part | published | card: less than one wrong read, trimmed | card: the same without a trim | card: at Part III's line, no trim | best chip: trimmed | forbidden by a law? |
|---|---|---|---|---|---|---|
| efficiency of the 1-THz source | 0.2 % at 0.86 THz (physics 31) | 0.78 % (3.91 ×) / 1.61 % (8.06 ×) | 1.05 % (5.23 ×) / 2.84 % (14.2 ×) | 0.55 % (2.77 ×) / 0.80 % (4.01 ×) | 30 % (148 ×) / 61 % (303 ×) | Above 100 %: energy is conserved. Below it: engineering, not published; the best near 1 THz is 0.2 % |
| oscillator power per mixer | 1 to 2 mW (1.5 taken), 0.85 THz, waveguide | 0.34 mW (4.43 ×) / 0.1 mW (15.1 ×) | 0.24 mW (6.29 ×) / 0.014 mW (109 ×) | 0.5 mW (2.98 ×) / 0.3 mW (5 ×) | no value is enough / no value is enough | none known here; not published at 1 THz (0.07 mW is published at 0.3 THz) |
| time per read | 87 / 174 ps with the noise of these parts | 22 ps (3.9 ×) / 22 ps (7.99 ×) | 22 ps (5.2 ×) / 22 ps (14 ×) | 19 ps (2.31 ×) / 22 ps (4 ×) | 0.59 ps (148 ×) / 0.57 ps (304 ×) | the arms' own noise asks for one period (1 ps); a receiver at 290 K for 0.40 / 0.87 ps (Table 7). Against the best chip the read would have to be shorter than one period of the wave: not possible. The rest is engineering |
| power per amplifier | 1 mW (an estimate of lane physics) | up to 210 mW allowed / up to 105 mW allowed | up to 157 mW allowed / up to 60 mW allowed | up to 419 mW allowed / up to 210 mW allowed | up to 5.3 mW allowed / up to 2.6 mW allowed | not the obstacle |
| converter energy per read | 1.6 pJ (58 fJ per step at 8.8 GS/s) | up to 36 pJ allowed / up to 36 pJ allowed | up to 36 pJ allowed / up to 36 pJ allowed | up to 36 pJ allowed / up to 36 pJ allowed | 0.92 pJ (1.79 ×) / 0.92 pJ (1.79 ×) | not the obstacle against the card |
| all outer parts of a read together | - | 3.77 × / 7.68 × | 5.01 × / 13.4 × | 2.19 × / 3.86 × | 150 × / 305 × | - |
| heat that one of 64 tiers can lose | 0.71 to 2.75 W/cm² for 40 K (lane physics) | not asked at the card's 253 W | - | - | - | yes, for the held version at the memory's 1,219 tokens/s: with today's sources in the tiers it is 25 / 51 W/cm² |
| memory traffic of cache and state | 4 pJ per bit: 0.079 J at 32 k, held | enough | enough | enough | left out on both sides | every machine with its cache outside pays this |

**Table 7. What the laws allow a read: a receiver whose only noise is that of a resistance at 290 K, and the arms' own noise** [arithmetic on a field calculation; arms' noise: one kinetic program]

| cells on a tap | signal of one count, nW per strip | F wanted (less than one wrong read per token) | shortest read at 290 K, ps | reader A needs (noise alone), ps | ratio | F from the arms' noise: one period; three periods |
|---|---|---|---|---|---|---|
| 1 | 481 / 223 | 6.91 | 0.10 / 0.21 | 5 / 12 | 54 / 55 | 36.0 / 24.2; 52.1 / 36.6 |
| 2 | 229 / 106 | 6.81 | 0.20 / 0.44 | 13 / 27 | 62 / 62 | - |
| 4 | 112 / 52 | 6.71 | 0.40 / 0.87 | 36 / 76 | 88 / 88 | 18.0 / 12.1; 26.1 / 18.3 |
| 16 (one tap: no real strip) | 27 / 13 | 6.50 | 1.54 / 3.32 | 409 / 872 | 265 / 263 | 9.0 / 6.0; 13.0 / 9.1 |

**Table 8. The error model again: an ideal reader and equal arms. Counts are counts of the two codes (first ; second), test reads at thermal noise with held weights; the bound is 3 / N; F of hot arms and the wrong reads per token (in brackets) are normal estimates** [counts and F at 353 K: in-model, two codes, recounted; hot arms: in-model, one program (kinetic)]

| version | wrong of reads, 0.85 / 0.40 ps | bound on the rate | F, arms at 353 K: first ; second code | F for less than one wrong read per token | hot arms, read of one period | hot arms, read of three periods | first sitting, F of hot arms |
|---|---|---|---|---|---|---|---|
| D1, one cell, sign, parity | 0 ; 0 of 16,384 each / 0 ; 0 of 16,384 each | 1.8 × 10^-4 / 1.8 × 10^-4 | 67.7 ; 67.9 / 48.4 ; 49.9 | 6.9 | 36.0 (6.3 × 10^-273) / 24.2 (6.0 × 10^-118) | 52.1 (0) / 36.6 (1.3 × 10^-281) | not in it |
| D2, two cells | 0 ; 0 of 8,192 each / 0 ; 0 of 8,192 each | 3.7 × 10^-4 / 3.7 × 10^-4 | 47.8 ; 48.7 / 34.3 ; 34.8 | 6.8 | 25.5 (3.8 × 10^-132) / 17.1 (1.4 × 10^-54) | 36.9 (1.2 × 10^-286) / 25.9 (1.7 × 10^-136) | not in it |
| **D4, four cells** | 0 ; 0 of 4,096 each / 0 ; 0 of 4,096 each | 7.3 × 10^-4 / 7.3 × 10^-4 | 33.2 ; 34.3 / 24.2 ; 24.5 | 6.7 | 18.0 (7.8 × 10^-62) / 12.1 (5.8 × 10^-23) | 26.1 (3.6 × 10^-139) / 18.3 (5.2 × 10^-64) | not in it |
| D8 | 0 ; 0 of 2,048 each / 0 ; 0 of 2,048 each | 1.5 × 10^-3 / 1.5 × 10^-3 | 23.5 ; 24.0 / 17.1 ; 17.7 | 6.6 | 12.7 (9.3 × 10^-27) / 8.6 (3.1 × 10^-7) | 18.4 (1.7 × 10^-65) / 12.9 (7.6 × 10^-28) | 17.0 / 11.3 |
| D16 | 0 ; 0 of 1,024 each / 0 ; 0 of 1,024 each | 2.9 × 10^-3 / 2.9 × 10^-3 | 16.2 ; 17.2 / 12.0 ; 12.5 | 6.5 | 9.0 (2.7 × 10^-9) / 6.0 (19) | 13.0 (9.6 × 10^-29) / 9.1 (7.7 × 10^-10) | 12.0 / 8.0 |
| D16, bursts on or off, nearest count | 0 ; 0 of 1,024 each / 0 ; 0 of 1,024 each | 2.9 × 10^-3 / 2.9 × 10^-3 | 8.0 ; 8.2 / 5.9 ; 5.9 | 6.5 | 5.6 (253, 76 dB) / 4.0 (9.1 × 10^5, 40 dB) | 7.7 (2.1 × 10^-4) / 5.7 (165, 77 dB) | 6.0 / 4.0 |
| D32 | 0 ; 0 of 512 each / 0 ; 0 of 512 each | 5.9 × 10^-3 / 5.9 × 10^-3 | 11.8 ; 12.3 / 8.2 ; 8.6 | 6.4 | 6.4 (1.2) / 4.3 (1.2 × 10^5) | 9.2 (1.9 × 10^-10) / 6.5 (0.6) | 8.5 / 5.7 |
| A2, taps of 4 | 0 ; 0 of 2,048 each / 0 ; 0 of 2,048 each | 1.5 × 10^-3 / 1.5 × 10^-3 | 10.9 ; 11.0 / 7.9 ; 7.9 | 6.6 | 6.5 (1.6) / 4.6 (8.8 × 10^4, 58 dB) | 9.2 (8.7 × 10^-10) / 6.9 (0.1) | not in it |
| A2, rows of 16 | 0 ; 0 of 512 each / 0 ; 0 of 512 each | 5.9 × 10^-3 / 5.9 × 10^-3 | 5.5 ; 5.5 / 4.0 ; 4.0 | 6.4 | 3.5 (2.9 × 10^6, 44 dB) / 2.3 (1.2 × 10^8, 24 dB) | 5.0 (3,520, 77 dB) / 3.5 (2.6 × 10^6, 41 dB) | 4.0 / 2.7 |
| A8, rows of 16 | no count | - | 23.6 ; 23.5 dB / 21.2 ; 21.9 dB | - | 19.0 dB / 15.5 dB | 22.2 dB / 19.1 dB | 24.2 / 21.1 dB cold; 21.5 / 17.9 dB hot |

**Table 8b. The versions against Part III's line (42.5 dB) with lane design's whole budget of fixed errors, hot arms and an ideal reader: expected wrong reads per token, and dB of a dot product where below 90; read of one ; three periods** [normal estimates on one kinetic and one design program; last column: in-model, one program (design)]

| friction, ps | tolerances | trim | D4 (taps of 4) | D8 | D16 | A2, taps of 4 | A2, rows of 16 | A8 | counted by lane design, rows of 16 at 353 K, all errors at once (interim): wrong, nearest and parity |
|---|---|---|---|---|---|---|---|---|---|
| 0.85 | tight | no trim | below 10^-4 ; below 10^-4 | below 10^-4 ; below 10^-4 | 1.8 × 10^-2 ; below 10^-4 | 3,521 (77 dB) ; 11 | 2.3 × 10^7 (**fails** 37 dB) ; 2.4 × 10^6 (48 dB) | 19 dB ; 22 dB | 0 and 0 of 4,096; F 9.5 |
| 0.85 | tight | trimmed | below 10^-4 ; below 10^-4 | below 10^-4 ; below 10^-4 | below 10^-4 ; below 10^-4 | 7.3 ; below 10^-4 | 4.2 × 10^6 (44 dB) ; 1.7 × 10^4 (68 dB) | 19 dB ; 22 dB | 0 and 0 of 4,096; F 14.8 |
| 0.85 | middle | no trim | below 10^-4 ; below 10^-4 | 0.3 ; 5.9 × 10^-3 | 2.2 × 10^4 (60 dB) ; 2,801 (75 dB) | 4.2 × 10^6 (46 dB) ; 1.4 × 10^6 (52 dB) | 2.3 × 10^8 (**fails** 27 dB) ; 1.4 × 10^8 (**fails** 30 dB) | 18 dB ; 21 dB | 35 and 0 of 4,096; F 5.3 |
| 0.85 | middle | trimmed | below 10^-4 ; below 10^-4 | below 10^-4 ; below 10^-4 | 1.7 × 10^-4 ; below 10^-4 | 356 (86 dB) ; 5.6 × 10^-2 | 1.2 × 10^7 (**fails** 40 dB) ; 4.7 × 10^5 (55 dB) | 19 dB ; 22 dB | 0 and 0 of 4,096; F 10.9 |
| 0.85 | loose | no trim | 6,462 (64 dB) ; 3,277 (80 dB) | 4.8 × 10^6 (**fails** 34 dB) ; 3.4 × 10^6 (**fails** 36 dB) | 1.1 × 10^8 (**fails** 21 dB) ; 8.8 × 10^7 (**fails** 23 dB) | 5.4 × 10^8 (**fails** 23 dB) ; 4.7 × 10^8 (**fails** 24 dB) | 1.3 × 10^9 (**fails** 18 dB) ; 1.3 × 10^9 (**fails** 18 dB) | 16 dB ; 17 dB | 728 and 25 of 4,096; F 2.7 |
| 0.85 | loose | trimmed | below 10^-4 ; below 10^-4 | 2.0 × 10^-3 ; below 10^-4 | 1,612 (72 dB) ; 69 (81 dB) | 1.1 × 10^6 (52 dB) ; 2.1 × 10^5 (61 dB) | 1.4 × 10^8 (**fails** 29 dB) ; 6.8 × 10^7 (**fails** 33 dB) | 18 dB ; 21 dB | 27 and 0 of 4,096; F 5.8 |
| 0.40 | tight | no trim | below 10^-4 ; below 10^-4 | 8.2 × 10^-3 ; below 10^-4 | 3,313 (65 dB) ; 0.3 | 1.4 × 10^6 (49 dB) ; 7,276 (74 dB) | 2.3 × 10^8 (**fails** 22 dB) ; 3.5 × 10^7 (**fails** 34 dB) | 15 dB ; 19 dB | 0 and 0 of 4,096; F 7.6 |
| 0.40 | tight | trimmed | below 10^-4 ; below 10^-4 | below 10^-4 ; below 10^-4 | 46 (83 dB) ; below 10^-4 | 1.4 × 10^5 (57 dB) ; 1.2 | 1.4 × 10^8 (**fails** 24 dB) ; 4.3 × 10^6 (**fails** 41 dB) | 16 dB ; 19 dB | 0 and 0 of 4,096; F 11.2 |
| 0.40 | middle | no trim | 1.6 × 10^-3 ; below 10^-4 | 2,002 (66 dB) ; 29 (85 dB) | 1.9 × 10^6 (**fails** 38 dB) ; 2.1 × 10^5 (49 dB) | 4.9 × 10^7 (**fails** 34 dB) ; 1.3 × 10^7 (**fails** 41 dB) | 6.4 × 10^8 (**fails** 19 dB) ; 3.5 × 10^8 (**fails** 24 dB) | 15 dB ; 18 dB | 83 and 0 of 4,096; F 4.6 |
| 0.40 | middle | trimmed | below 10^-4 ; below 10^-4 | 2.4 × 10^-4 ; below 10^-4 | 546 (73 dB) ; 1.0 × 10^-3 | 5.0 × 10^5 (53 dB) ; 320 (87 dB) | 1.8 × 10^8 (**fails** 23 dB) ; 1.5 × 10^7 (**fails** 37 dB) | 16 dB ; 19 dB | 0 and 0 of 4,096; F 8.7 |
| 0.40 | loose | no trim | 2.6 × 10^5 (45 dB) ; 1.0 × 10^5 (47 dB) | 3.2 × 10^7 (**fails** 26 dB) ; 2.0 × 10^7 (**fails** 28 dB) | 2.9 × 10^8 (**fails** 17 dB) ; 2.2 × 10^8 (**fails** 18 dB) | 1.1 × 10^9 (**fails** 20 dB) ; 8.8 × 10^8 (**fails** 21 dB) | 1.8 × 10^9 (**fails** 15 dB) ; 1.6 × 10^9 (**fails** 16 dB) | 14 dB ; 16 dB | 967 and 69 of 4,096; F 2.4 |
| 0.40 | loose | trimmed | below 10^-4 ; below 10^-4 | 11 (89 dB) ; 2.2 × 10^-3 | 1.3 × 10^5 (50 dB) ; 1,702 (72 dB) | 1.1 × 10^7 (**fails** 41 dB) ; 8.9 × 10^5 (53 dB) | 4.1 × 10^8 (**fails** 21 dB) ; 1.4 × 10^8 (**fails** 28 dB) | 15 dB ; 18 dB | 29 and 0 of 4,096; F 5.5 |

**Table 9. Existing chips are better than the unit. What exists, in one unit, the cheapest first. Energy per ternary product (weight times 8-bit activation) and per token of 25.6 × 10^9 of them; scaling in Section 3** [published work, scaling inferred; Part III external; this Part: design arithmetic (one program)]

| machine | year | technology | precision | published | per ternary product | per token, scaled | what the number covers | evidence | label | source (sources.md) |
|---|---|---|---|---|---|---|---|---|---|---|
| digital compute-in-memory compiler, INT8 | 2026 | 3 nm | 8-bit weights x 8-bit activations | 125 TOPS/W | 2 to 4 fJ | 0.0512 to 0.102 mJ | arithmetic of the macro alone | test chip of the maker, presumed measured (only title and first lines read) | published work; scaling inferred | no. 11 |
| digital compute-in-memory macro, 6163 TOPS/W per bit | 2023 | 4 nm | 8-bit weights x 8-bit activations | 96.3 TOPS/W | 2.6 to 5.19 fJ | 0.0665 to 0.133 mJ | arithmetic of the macro alone | ISSCC paper, presumed measured; excerpt read | published work; scaling inferred | no. 12 |
| **this Part: the arms' clock at the gates, perfect reader, lossless source** | - | arms of Part VII | ternary x 8 bit | - | 3.46 fJ / 5.72 fJ | 0.0886 mJ / 0.146 mJ | clock at the gates alone | kinetic program | design arithmetic (one program) on one kinetic program | machine9.py |
| Part III's adder tree in plain logic, 248 full adders per 32 products | 2021 | 7 nm | ternary x 8 bit | INT8 addition 0.007 pJ | 6.78 fJ | 0.174 mJ | additions alone | estimate from published energies | design arithmetic on published energies | no. 1 |
| analogue SRAM macro (quoted in lane physics' source 22) | 2023 | 12 nm | 8-bit weights x 8-bit activations | 70.85 TOPS/W | 3.53 to 7.06 fJ | 0.0903 to 0.181 mJ | arithmetic of the macro alone | ISSCC paper, presumed measured; as quoted by another paper | published work; scaling inferred | physics 22 |
| digital compute-in-memory macro, 254 TOPS/W | 2022 | 5 nm | 4-bit weights x 4-bit activations | 254 TOPS/W | 3.94 to 7.87 fJ | 0.101 to 0.202 mJ | arithmetic of the macro alone | ISSCC paper, presumed measured; excerpt read | published work; scaling inferred | no. 14 |
| resistive memory macro, 8 Mb | 2023 | 22 nm | 8-bit weights x 8-bit activations | 21.6 TOPS/W | 11.6 to 23.1 fJ | 0.296 to 0.593 mJ | arithmetic of the macro alone | JSSC paper, presumed measured; excerpt read | published work; scaling inferred | no. 15 |
| Slim-Llama, ternary weights | 2025 | 28 nm | 2-bit weights x 8-bit activations | 60 TOPS/W | 16.7 to 33.3 fJ | 0.427 to 0.853 mJ | arithmetic of the macro alone | silicon (ISSCC), quoted | published work; scaling inferred | no. 6 |
| Part III's lane (7 lanes) | 2026 | gain cells nobody has built | ternary x 8 bit | 29 to 39 fJ per multiply-accumulate at 300 K | 29 to 39 fJ | 0.9 to 2 mJ | lanes alone; the weights' way from memory adds 0.18 J | in-model | external (Part III) | Part III, Section 4.5 and Table T6 |
| 64-core phase-change memory chip (HERMES) | 2023 | 14 nm | about 3 to 4-bit weights x 8-bit activations | 9.76 TOPS/W | 205 fJ | 5.25 mJ | arithmetic of the macro alone | measured | published work; scaling inferred | no. 13 |
| VitaLLM, ternary weights streamed, 3 x 10^9 weights | 2026 | 16 nm | ternary weights, 8-bit activations | 0.933 mJ per token at 3.3 billion weights | 283 fJ | 7.24 mJ | chip without its external memory | post-layout simulation | published work; scaling inferred | no. 5 |
| BitROM, ternary weights in read-only memory | 2025 | 65 nm | 2-bit weights x 8-bit activations | 5.2 TOPS/W | 192 to 385 fJ | 4.92 to 9.85 mJ | arithmetic of the macro alone | post-layout simulation | published work; scaling inferred | no. 4 |
| 3-D NAND flash bonded to a logic die | 2026 | 14 nm logic | about 3 to 4-bit weights x 8-bit activations | 4.2 TOPS/W | 238 to 476 fJ | 6.09 to 12.2 mJ | arithmetic of the macro alone | measured | published work; scaling inferred | no. 16 |
| TOM, ternary weights in read-only memory, 2 x 10^9 weights | 2026 | 7 nm | ternary weights, FP8 activations | 1.61 mJ per token at 2.0 billion weights | 806 fJ | 0.0206 J | whole chip | synthesis and simulation, not silicon | published work; scaling inferred | no. 3 |
| Taalas HC1, Llama 3.1 8B fixed in the chip | 2026 | 6 nm | 3- and 6-bit weights | 14.7 mJ per token at 8.0 billion weights | 1.84 pJ | 0.0471 J | card, cache on the chip | silicon; speed: maker's claim (a writer measured 15,000 to 16,000); power: two writers | published work; scaling inferred | no. 8 |
| **this Part: the same from the supply of the best published source (0.2 %)** | - | arms of Part VII | ternary x 8 bit | - | 1.73 pJ / 2.86 pJ | 0.0443 J / 0.0732 J | clock alone | kinetic program and a published source | design arithmetic (one program) on published devices | machine9.py |
| hard-wired gpt-oss 120B, 16 chips | 2026 | 5 nm | 4-bit weights | 27.8 mJ per token at 5.1 billion weights | 5.45 pJ | 0.139 J | system with its memory stacks | post-layout, not silicon | published work; scaling inferred | no. 9 |
| NorthPole, 16 cards, 3 x 10^9 weights | 2024 | 12 nm | 4-bit weights and cache | 23.7 mJ per token at 3.0 billion weights | 7.9 pJ | 0.202 J | cards, cache on the chip | measured silicon | published work; scaling inferred | no. 7 |
| resistive memory stacked on logic, LLaMA2-7B | 2026 | 55 nm | compressed weights | 123 mJ per token at 7.0 billion weights | 17.6 pJ | 0.451 J | chip and memory interface | chip (ISSCC) | published work; scaling inferred | no. 17 |
| the same with the multi-token head, same power | 2026 | graphics processor | ternary weights | 0.81 J per token | 31.7 pJ | 0.812 J | whole board with its memory | inferred | inferred from the whitepaper's rate, p. 7 | Part III, 3.1; whitepaper |
| the same card with Ternary Bonsai 2.5, plain decoding, same power | 2026 | graphics processor | ternary weights | 1.55 J per token | 60.7 pJ | 1.55 J | whole board with its memory | inferred | inferred from the whitepaper's rate, p. 5 | Part III, 3.1; whitepaper |
| graphics card RTX 5090, model of September (Part III) | 2026 | graphics processor | ternary weights | 1.95 J per token | 76.2 pJ | 1.95 J | whole board with its memory | measured board energy | external (Part III, Section 3.1) | Part III, 3.1; whitepaper |
| NorthPole, 84 cards in 6 servers, 8 x 10^9 weights | 2025 | 12 nm | 4-bit weights, 8-bit cache | 967 mJ per token at 8.0 billion weights | 121 pJ | 3.09 J | whole servers | measured silicon | published work; scaling inferred | no. 7 |
| **this Part: the unit with published parts, taps of 4, Part III's line, trimmed** | - | arms of Part VII, published mixer, source, converter | ternary x 8 bit | - | 160 pJ / 235 pJ | 4.09 J / 6.02 J | reads and clock from the supply; no memory, no host | arithmetic | design arithmetic (one program) on published devices | machine9.py |
| **this Part: the unit with published parts, taps of 4, Part III's line, no trim** | - | arms of Part VII, published mixer, source, converter | ternary x 8 bit | - | 160 pJ / 282 pJ | 4.09 J / 7.21 J | reads and clock from the supply; no memory, no host | arithmetic | design arithmetic (one program) on published devices | machine9.py |
| **this Part: the unit with published parts, taps of 4, less than one wrong read per token, trimmed** | - | arms of Part VII, published mixer, source, converter | ternary x 8 bit | - | 275 pJ / 560 pJ | 7.04 J / 14.3 J | reads and clock from the supply; no memory, no host | arithmetic | design arithmetic (one program) on published devices | machine9.py |
| **this Part: the unit with published parts, taps of 4, less than one wrong read per token, no trim** | - | arms of Part VII, published mixer, source, converter | ternary x 8 bit | - | 365 pJ / 977 pJ | 9.35 J / 25 J | reads and clock from the supply; no memory, no host | arithmetic | design arithmetic (one program) on published devices | machine9.py |

**Table 10. The traffic, worked out again: unchanged (weights 5.67 GB per token)** [design arithmetic (one program) on Part III's external numbers]

| context | KV cache read, GB per token | traffic with swapped weights, GB | traffic with held weights, GB | share taken away | bound at 3 TB/s, swapped, tokens/s | bound, held, tokens/s |
|---|---|---|---|---|---|---|
| 4k | 0.27 | 6.25 | 0.58 | 91 % | 480 | 5152 |
| 32k | 2.15 | 8.13 | 2.46 | 70 % | 369 | 1219 |
| 262k | 17.18 | 23.16 | 17.49 | 24 % | 130 | 171 |

**Table 11. Heat in 64 tiers of the held version (5.32 cm² each). Allowed for 40 K: 0.71 W/cm² in every tier (bonded wafers), 1.48 (without wiring oxide), 2.75 (monolithic), lane physics** [design arithmetic (one program) on published interfaces]

| target | where the 1-THz sources sit | W/cm² per tier at 1,219 tokens/s | tokens per second that the heat allows |
|---|---|---|---|
| less than one wrong read per token, trimmed | sources outside the stack | 0.38 / 0.47 | 2274 to 8772 / 1864 to 7190 |
| less than one wrong read per token, trimmed | sources in the tiers | 25.17 / 51.27 | 34 to 133 / 17 to 65 |
| less than one wrong read per token, no trim | sources outside the stack | 0.41 / 0.59 | 2123 to 8189 / 1472 to 5677 |
| less than one wrong read per token, no trim | sources in the tiers | 33.45 / 89.50 | 26 to 100 / 10 to 37 |
| Part III's line, no trim | sources outside the stack | 2.22 / 0.38 | 391 to 1507 / 2267 to 8743 |
| Part III's line, no trim | sources in the tiers | 14.61 / 25.79 | 59 to 229 / 34 to 130 |
| analogue 2 bit, less than one wrong read per token, trimmed | sources outside the stack | 0.53 / 1.08 | 1649 to 6361 / 805 to 3105 |
| analogue 2 bit, less than one wrong read per token, trimmed | sources in the tiers | 120.33 / 289.08 | 7 to 28 / 3 to 12 |
| analogue, one slot per activation, the line by noise alone | sources outside; in the tiers | 14; 4,104 / 29; 8,826 | 63 to 244; below 1 / 30 to 114; below 1 |
| perfect reader, one slot per read | sources in the tiers, the arms' clock alone | 0.16 / 0.26 | 5479 to 21133 / 3314 to 12784 |

**Table 12. The tiers of the held version** [design arithmetic (one program) on published connections]

| item | now | first sitting |
|---|---|---|
| tiers | 64, one block of the model each, and 4 for the output head | the same |
| area of a tier | 5.32 cm² (200 nm on all sides) | 3.97 cm² (between arms only) |
| taps in a tier | 96 million, 191 million mixers | 23.9 million readers |
| connections of a unit to a tier of electronics below it | 672: 32 clock lines, 128 strip ends of the taps, 512 held nodes; a pitch of 0.73 µm (1.5 µm without the held nodes) | 3.3 µm (lane physics: 32 lines) |
| published pitch | 0.4 µm (2023), 0.2 µm (2026), wafer to wafer (physics 18) | - |
| loss of a 1-THz line across a tier | 25 to 198 dB over 23 mm | 22 to 171 dB over 20 mm |
| results of all taps of the largest matrix step | 1.07 Gbit, 1,920 times the sums: converters and adders have to sit under the units | not counted |
| lines over an edge at 1,219 tokens/s | 174 at 1 Gbit/s for the sums | 175 |
| what the zigzag carries from tier to tier | 5,120 values per block, 0.66 MB per token: data, not the wave | the same |
| what stacking does not save | 2.46 GB of cache and state per token at 32 k; 5.1 × 10^10 decisions; 6.4 × 10^9 taps; the supply power of the 1-THz sources | traffic, reads, readers |

