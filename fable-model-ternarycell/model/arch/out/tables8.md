T1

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

T2

| context | prompt as token numbers | activations into the matrices, per token | KV cache read per token | recurrent state, read and written | traffic with weights streamed | traffic with weights held | share taken away | products of attention (host) |
|---|---|---|---|---|---|---|---|---|
| 4k | 9 kB | 2.17 MB | 0.268 GB | 0.314 GB | 6.251 GB | 0.582 GB | 91 % | 0.8 G |
| 32k | 73 kB | 2.17 MB | 2.147 GB | 0.314 GB | 8.130 GB | 2.461 GB | 70 % | 6.4 G |
| 262k | 587 kB | 2.17 MB | 17.180 GB | 0.314 GB | 23.162 GB | 17.494 GB | 24 % | 51.5 G |

T3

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

T4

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

T5

| tokens per loading | traffic, GB per token | tokens/s, all streams | share of the held version | tokens/s per stream | units | caches and states kept, GB |
|---|---|---|---|---|---|---|
| 1 | 8.13 | 369 | 30 % | 369 | 5 | 2 |
| 2 | 5.30 | 567 | 46 % | 283 | 7 | 5 |
| 4 | 3.88 | 774 | 63 % | 193 | 9 | 9 |
| 8 | 3.17 | 946 | 78 % | 118 | 11 | 18 |
| 16 | 2.82 | 1065 | 87 % | 67 | 13 | 37 |
| 64 | 2.55 | 1177 | 97 % | 18 | 14 | 147 |
| 256 | 2.48 | 1208 | 99 % | 5 | 15 | 590 |

T6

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

T7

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

T8

| version | K | 0.85 ps, 0.5 fF | 2 fF | 6 fF | 0.40 ps, 0.5 fF | 2 fF | 6 fF |
|---|---|---|---|---|---|---|---|
| D1 | 1 | 2 (2.00) | 8 (8.00) | 54 (54.00) | 3 (3.00) | 17 (17.00) | 117 (117.00) |
| D2 | 2 | 1 (0.50) | 3 (1.50) | 15 (7.50) | 2 (1.00) | 6 (3.00) | 32 (16.00) |
| D4 | 4 | 2 (0.50) | 5 (1.25) | 18 (4.50) | 4 (1.00) | 9 (2.25) | 38 (9.50) |
| D8 | 8 | 5 (0.62) | 9 (1.12) | 25 (3.12) | 10 (1.25) | 18 (2.25) | 53 (6.62) |
| D16 | 16 | 15 (0.94) | 21 (1.31) | 43 (2.69) | 32 (2.00) | 45 (2.81) | 91 (5.69) |
| D32 | 32 | 51 (1.59) | 62 (1.94) | 94 (2.94) | 107 (3.34) | 129 (4.03) | 200 (6.25) |

T9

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

T10

| number of the cloud record | here | record | why |
|---|---|---|---|
| clock energy per token, bursts on or off, 0.85 ps, mJ | 0.04915 | 0.08 | the record takes 0.81 fJ, which holds 0.33 fJ of S-gate charging that a held weight does not need; the clock alone is 0.48 fJ |
| clock energy per token, bursts on or off, 0.40 ps, mJ | 0.08191 | 0.12 | the record takes 1.13 fJ, which holds 0.33 fJ of S-gate charging that a held weight does not need; the clock alone is 0.80 fJ |
| sums that leave unscaled at 16 bits, GB per token | 1.6 | 0.4 | the record sends one sum per weight group of 128; with activation blocks of 32 it is one per block, 800 M |
| cells of one tier, one block per tier, M | 380.1 | 400 | 400 M is all cells over 64; the LM head (1.27 G) needs 3 to 4 tiers of its own, so 68 tiers of 372 to 383 M cells |
| what moves between tiers, MB per token at 16 bits | 0.6554 | 8.3 | 8.3 MB is every output of every matrix; from tier to tier only the 5,120 values between two blocks climb, 0.66 MB |
| readers and burst switches sit in the two edge columns of a tier | not possible | stated | rows are 16 cells (28 um) long, so every unit needs its own readers; a 1-THz burst loses 1.1 to 8.6 dB per mm (Part VII, Table 15) and a tier is 20 mm wide, 22 to 171 dB. Only digital data can cross a tier. |

T11

| row | one count on a strip | noise allowed on a strip | noise of Part VII's parts | needed | energy per read at which the saving of held weights is used up | area of a row |
|---|---|---|---|---|---|---|
| D4, 0.85 ps | 5.56 mV | 1.24 mV | 1.54 mV | 1.2 times less | 3.5 pJ | 4.1 µm² |
| D16, 0.85 ps | 1.65 mV | 0.38 mV | 1.54 mV | 4.1 times less | 14.2 pJ | 16.6 µm² |
| D4, 0.40 ps | 3.82 mV | 0.83 mV | 1.54 mV | 1.9 times less | 3.5 pJ | 4.1 µm² |
| D16, 0.40 ps | 1.14 mV | 0.24 mV | 1.54 mV | 6.5 times less | 14.2 pJ | 16.6 µm² |

T12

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

T14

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

T13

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

TIME

04:42

STATE_OTHER

From lane design only the parts that were finished are used (its predictions and its budget of a row; its report was still an interim form of 04:20 JST, and its choice of the unit was open). Lane physics had not started, so its reader, its source and its tiers are not in these numbers.