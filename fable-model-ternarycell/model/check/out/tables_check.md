**Table 2. Entries that lane arch prints as "exact" and what its own error model expects** (hot arms of Part VII, ideal reader; design arithmetic, a second program: sum over the probabilities of all reads) [`out\c7_exact.json`].

| table of arch | friction time, ps | case | version | wrong of drawn reads (arch) | expected per read | expected per token |
|---|---|---|---|---|---|---|
| 14 | 0.40 | loose, trimmed | D16 | 0 of 2,048,000 | 4.9 × 10^-7 | 6,226 |
| 9 | 0.85 | arms 1.0 % unequal | D16 | 0 of 3,840,000 | 2.9 × 10^-7 | 3,660 |
| 14 | 0.85 | middle, no trim | D16 | 0 of 2,048,000 | 2.4 × 10^-7 | 3,110 |
| 9 | 0.85 | arms 2.0 % unequal | D1 | 0 of 61,440,000 | 1.4 × 10^-8 | 2,819 |
| 14 | 0.85 | loose, trimmed | D16 | 0 of 2,048,000 | 5.2 × 10^-8 | 660 |
| 14 | 0.40 | tight, trimmed | D32 | 0 of 1,024,000 | 5.8 × 10^-8 | 373 |
| 14 | 0.85 | tight, trimmed | D16 plain | 0 of 2,048,000 | 2.1 × 10^-8 | 273 |
| 9 | 0.40 | arms 0.0 % unequal | D32 | 0 of 1,920,000 | 1.5 × 10^-8 | 99 |
| 14 | 0.85 | tight, no trim | D32 | 0 of 1,024,000 | 1.2 × 10^-8 | 77 |
| 9 | 0.85 | arms 0.5 % unequal | A2 K4 | 0 of 7,680,000 | 1.6 × 10^-9 | 41 |
| 14 | 0.40 | middle, no trim | D8 | 0 of 4,096,000 | 1.5 × 10^-9 | 39 |
| 9 | 0.85 | arms 0.0 % unequal | D16 on/off | 0 of 3,840,000 | 2.0 × 10^-9 | 25 |
| 9 | 0.85 | arms 0.5 % unequal | D32 | 0 of 1,920,000 | 1.7 × 10^-9 | 11 |
| 9 | 0.40 | arms 1.0 % unequal | D8 | 0 of 7,680,000 | 3.4 × 10^-10 | 9 |
| 14 | 0.40 | tight, no trim | D16 | 0 of 2,048,000 | 5.0 × 10^-10 | 6 |
| 9 | 0.40 | arms 0.5 % unequal | D16 | 0 of 3,840,000 | 2.8 × 10^-10 | 4 |

**Table 3. Drawn dB values of arch that lie more than 1.5 dB from the expected value** [the same file].

| table | friction time, ps | case | version | arch prints | from wrong reads | expected, dB |
|---|---|---|---|---|---|---|
| 9 | 0.85 | arms 0.5 % unequal | D16 on/off | 60 dB | 5 | 58.5 |
| 9 | 0.40 | arms 0.0 % unequal | A2 K4 | 89 dB | 1 | 69.8 |
| 9 | 0.40 | arms 0.5 % unequal | D32 | 58 dB | 11 | 53.7 |
| 9 | 0.40 | arms 1.0 % unequal | D16 | 45 dB | 53 | 48.5 |
| 14 | 0.85 | tight, trimmed | A2 | 49 dB | 119 | 46.4 |
| 14 | 0.85 | middle, trimmed | D16 plain | 58 dB | 6 | 59.5 |
| 14 | 0.85 | loose, trimmed | D32 | 47 dB | 42 | 45.1 |
| 14 | 0.40 | tight, no trim | D32 | 58 dB | 9 | 50.8 |
| 14 | 0.40 | middle, trimmed | D32 | 89 dB | 1 | 60.0 |

**Table 4. What a read of published parts needs, at Part III's line and for less than one wrong read per token** (lane arch's reader model, rebuilt; loads 0.2 to 0.5 fF; stage of 1 W) [`out\c1_budget.json`, exact_tokens].

| version | friction time, ps | slots at the line (arch) | joules per token (arch) | wrong reads per token at the line | slots for less than one | joules then |
|---|---|---|---|---|---|---|
| D1 | 0.85 | 1 to 2 | 4.5 to 7.8 | 520,808 | 2 to 3 | 5.9 to 8.9 |
| D1 | 0.40 | 2 to 3 | 5.9 to 8.9 | 520,808 | 3 to 6 | 8.9 to 17.8 |
| D2 | 0.85 | 1 | 2.3 to 3.9 | 520,808 | 1 to 2 | 2.3 to 3.9 |
| D2 | 0.40 | 1 to 2 | 2.3 to 3.9 | 520,808 | 2 to 3 | 3.0 to 4.5 |
| D4 | 0.85 | 2 | 1.5 to 1.9 | 520,808 | 3 to 4 | 2.2 to 3.0 |
| D4 | 0.40 | 3 to 4 | 2.2 to 3.0 | 520,808 | 6 to 8 | 4.5 to 5.9 |
| D8 | 0.85 | 4 to 5 | 1.5 to 1.9 | 520,808 | 10 to 11 | 3.7 to 4.1 |
| D8 | 0.40 | 9 to 10 | 3.3 to 3.7 | 520,808 | 20 to 23 | 7.4 to 8.5 |
| D16 | 0.85 | 14 to 15 | 2.6 to 2.8 | 520,808 | 34 to 36 | 6.3 to 6.7 |
| D16 | 0.40 | 29 to 32 | 5.4 to 5.9 | 520,808 | 71 to 77 | 13.2 to 14.3 |

**Table 5. Energy of the reads per token as the two lanes give it, joules** (arch: stage of 1 W, Part III's line; physics: reader A, one wrong read in 10^9, my sums from its table) [`out\c8_energy.json`].

| cells per read | friction time, ps | arch | physics, at the devices | physics, from the supply (0.2 % at 1 THz) |
|---|---|---|---|---|
| 1 | 0.85 | 4.5 to 7.8 | 0.77 (1 tap, 1 slots) | 5 |
| 2 | 0.85 | 2.3 to 3.9 | 0.77 (1 tap, 2 slots) | 5 |
| 4 | 0.85 | 1.5 to 1.9 | 0.10 (1 tap, 5 slots) | 6 |
| 8 | 0.85 | 1.5 to 1.9 | 0.11 (1 tap, 16 slots); 0.12 (2 taps, 10 slots) | 10; 12 |
| 16 | 0.85 | 2.6 to 2.8 | 0.09 (1 tap, 61 slots); 0.16 (4 taps, 21 slots) | 20; 24 |
| 1 | 0.40 | 5.9 to 8.9 | 1.37 (1 tap, 2 slots) | 10 |
| 2 | 0.40 | 2.3 to 3.9 | 0.11 (1 tap, 4 slots) | 9 |
| 4 | 0.40 | 2.2 to 3.0 | 0.12 (1 tap, 10 slots) | 12 |
| 8 | 0.40 | 3.3 to 3.7 | 0.15 (1 tap, 34 slots); 0.16 (2 taps, 21 slots) | 22; 25 |
| 16 | 0.40 | 5.4 to 5.9 | 0.17 (1 tap, 139 slots); 0.21 (4 taps, 47 slots) | 49; 56 |

**Table 6. Lane err's numbers again, from the rebuilt network with an injection of my own** (2,048 positions; KL from the clean output; mean over my draws ± their standard deviation) [`out\c2_damage_*.jsonl`, `out\c2_fixed.jsonl`].

| case | draws | KL here | KL, lane err | ratio | in standard errors | top byte changed: here; err |
|---|---|---|---|---|---|---|
| rate D16 p=1e-06 | 20 | 8.24e-05 ± 3e-06 | 8.48e-05 | 0.971 | -1.9 | 0.47; 0.58 % |
| rate D16 p=1e-04 | 20 | 2.50e-04 ± 1e-05 | 2.55e-04 | 0.981 | -1.2 | 0.71; 0.71 % |
| rate D16 p=1e-03 | 20 | 1.54e-03 ± 5e-05 | 1.55e-03 | 0.993 | -0.5 | 1.65; 1.74 % |
| rate D16 p=1e-02 | 10 | 1.40e-02 ± 6e-04 | 1.40e-02 | 1.001 | +0.0 | 5.32; 5.13 % |
| rate D1 p=1e-04 | 10 | 2.39e-03 ± 1e-04 | 2.38e-03 | 1.005 | +0.3 | 2.16; 2.10 % |
| rate A2 p=1e-03 | 20 | 4.05e-04 ± 2e-05 | 3.98e-04 | 1.016 | +1.2 | 0.91; 0.94 % |
| pass line D16 | 20 | 1.57e-04 ± 7e-06 | 1.58e-04 | 0.997 | -0.2 | 0.63; 0.64 % |
| pass line D1 | 20 | 1.63e-04 ± 9e-06 | 1.59e-04 | 1.022 | +1.4 | 0.45; 0.42 % |
| pass line A2 | 20 | 1.61e-04 ± 6e-06 | 1.62e-04 | 0.992 | -0.6 | 0.63; 0.62 % |
| analogue 42.5 dB | 20 | 1.69e-04 ± 6e-06 | 1.68e-04 | 1.009 | +0.8 | 0.60; 0.62 % |
| analogue 30.0 dB | 20 | 1.16e-03 ± 3e-05 | 1.15e-03 | 1.010 | +1.0 | 1.51; 1.57 % |
| analogue 20.0 dB | 20 | 1.02e-02 ± 3e-04 | 1.03e-02 | 0.993 | -0.7 | 4.39; 4.67 % |
| analogue 10.0 dB | 20 | 1.04e-01 ± 4e-03 | 1.05e-01 | 0.995 | -0.4 | 13.96; 13.85 % |
| A8 hot arms 0.85 | 20 | 7.37e-03 ± 3e-04 | 7.35e-03 | 1.003 | +0.3 | 3.77; 3.72 % |
| A8 hot arms 0.40 | 20 | 1.65e-02 ± 6e-04 | 1.64e-02 | 1.008 | +0.6 | 5.62; 5.55 % |
| K=16 sigma_row=0.25 parity | 20 | 1.93e-04 ± 1e-05 | 1.95e-04 | 0.989 | -0.7 | 0.72; 0.66 % |
| K=16 sigma_row=0.25 plain | 4 | 1.59e-02 ± 4e-04 | 1.59e-02 | 0.997 | -0.2 | 5.55; 5.58 % |
| K=16 sigma_row=0.35 parity | 10 | 6.14e-03 ± 2e-04 | 6.12e-03 | 1.003 | +0.3 | 3.42; 3.33 % |
| K=16 sigma_row=0.35 mean of 2 | 20 | 1.78e-04 ± 8e-06 | 1.78e-04 | 0.997 | -0.2 | 0.63; 0.65 % |
| A8, lane physics' hot arms, 0.85 ps (no case of lane err) | 20 | 1.30e-02 ± 5e-04 | - | - | - | 4.85; - |
| A8, lane physics' hot arms, 0.40 ps (no case of lane err) | 20 | 2.83e-02 ± 1e-03 | - | - | - | 7.21; - |
| A2, lane physics' hot arms, 0.85 ps (F 3.5) (no case of lane err) | 20 | 2.42e-04 ± 1e-05 | - | - | - | 0.72; - |
| A2, lane physics' hot arms, 0.40 ps (F 2.3) (no case of lane err) | 5 | 6.22e-03 ± 1e-04 | - | - | - | 3.76; - |

**Table 6b. Fixed errors of unequal arms (no trim), against lane err** (the KL differs much from window to window: lane err scored 4 windows (512 positions) for D16 and 8 for A8; my 16 windows, and for D16 also err's own 4) [`out\c2_fixed.jsonl`, `out\c2_fixed4.json`].

| case | draws | KL here, 16 windows | KL here, err's windows | KL, lane err | top byte changed: here (16 windows); err | wrong reads: here; err |
|---|---|---|---|---|---|---|
| D16 0.85 ps arms 2.0 % unequal, no trim | 10 | 3.34e-03 ± 1e-04 | 2.44e-03 ± 1e-04 (6 draws) | 2.26e-03 (512 positions, 20 draws) | 2.55; 2.27 % | 3.1 × 10^-3; 2.9 × 10^-3 |
| D16 0.40 ps arms 2.0 % unequal, no trim | 6 | 1.42e-02 ± 6e-04 | 1.02e-02 ± 8e-04 (6 draws) | 9.70e-03 (512 positions, 20 draws) | 5.34; 5.01 % | 1.3 × 10^-2; 1.3 × 10^-2 |
| A8 0.85 ps arms 2.0 % unequal, no trim | 20 | 1.90e-02 ± 7e-04 | 1.20e-02 (8 windows) | 1.21e-02 (1024 positions, 20 draws) | 6.15; 4.99 % | -; 0 |
| A8 0.40 ps arms 1.0 % unequal, no trim | 20 | 2.04e-02 ± 8e-04 | 1.28e-02 (8 windows) | 1.30e-02 (1024 positions, 20 draws) | 6.29; 5.38 % | -; 0 |
| D16 0.85 ps arms 1.0 % unequal, no trim | 6 | 3.75e-05 ± 7e-06 | - | not run | 0.26; - | 4.9 × 10^-8; - |

**Table 7. Only the last read noisy, against sampling at a temperature** (integrals of my own on 2,048 positions; KL from the sampler to the noisy read) [`out\c2_seeds_last.json`].

| case | equal noise: size; KL; total variation | lane err | the unit's own noise: steps per cell; KL; total variation | lane err |
|---|---|---|---|---|
| T=1.00 no filter | 1.751; 0.0278; 0.059 | 1.769; 0.0278; 0.061 | 0.416; 0.1473; 0.096 | 0.429; 0.1475; 0.100 |
| T=1.00 top-k 20, top-p 0.95 | 1.499; 0.0053; 0.029 | 1.547; 0.0069; 0.033 | 0.484; 0.0196; 0.051 | 0.506; 0.0230; 0.058 |
| T=0.50 no filter | 0.791; 0.0099; 0.027 | 0.789; 0.0099; 0.027 | 0.252; 0.0262; 0.039 | 0.263; 0.0260; 0.043 |

The unit as it is, 0.85 ps, hot arms: stands for T = 0.0427 (err 0.0427) and keeps the clean top byte at 98.45 % (err 98.49 %).

The unit as it is, 0.40 ps, hot arms: stands for T = 0.0629 (err 0.0630) and keeps the clean top byte at 97.69 % (err 97.72 %).

**Table 8. Noise inside the network against one temperature** (mean output over the passes) [`out\c2_seeds_inside.json`].

| case | passes here | best T: here; err | share of the KL that T removes: here; err | a T of its own for every position leaves: here; err |
|---|---|---|---|---|
| analogue 20 dB | 64 | 1.014; 1.013 | 20; 22 % | 58; 56 % |
| rate D16 p=1e-03 | 32 | 1.002; 1.002 | 2; 3 % | 89; 82 % |

**Table 9. Detect and repeat: the price in slots when rows share their clock lines** (arithmetic of one read) [`out\c3b_repeat.json`].

| read noise, steps | wrong results | reads of one row (err's price) | slots, unit of 16 rows | slots, one output of 320 rows | slots, FFN gate and up as a whole | beside it: mean of 2; mean of 3 reads |
|---|---|---|---|---|---|---|
| 0.25 | 2.1 × 10^-9 | 1.05 | 1.56 | 2.5 | 6.0 | 1.5 × 10^-8; 4.3 × 10^-12 |
| 0.35 | 2.2 × 10^-5 | 1.18 | 2.31 | 3.9 | 9.5 | 5.3 × 10^-5; 7.5 × 10^-7 |
| 0.46 | 1.5 × 10^-3 | 1.38 | 3.12 | 5.4 | 13.6 | 2.1 × 10^-3; 1.7 × 10^-4 |

**Table 10. Training on with the errors switched on** (my own fine-tunes of lane err's ternary network, which starts at 2.0606 nats per byte; loss of the network trained with noise minus the control of the same seed, all 121,600 held-out bytes, graphics card; the controls reach 2.0441 after 250 steps and 2.0685 after 1,500: longer training overfits this small text) [`out\c4_summary.json`].

| steps | trained with | tested with | seeds | difference | what the noise costs the control |
|---|---|---|---|---|---|
| 250 | noise of hot arms (F 24) | no noise | 6 | +0.0031 ± 0.0015 | 0.0000 |
| 250 | noise of hot arms (F 24) | noise of hot arms (F 24) | 6 | +0.0030 ± 0.0015 | 0.0005 |
| 250 | noise of hot arms (F 24) | 10 dB | 6 | +0.0020 ± 0.0011 | 0.0200 |
| 250 | noise of hot arms (F 24) | 5 dB | 6 | -0.0024 ± 0.0009 | 0.1402 |
| 250 | 10 dB | no noise | 6 | +0.0206 ± 0.0034 | 0.0000 |
| 250 | 10 dB | noise of hot arms (F 24) | 6 | +0.0203 ± 0.0034 | 0.0005 |
| 250 | 10 dB | 10 dB | 6 | +0.0126 ± 0.0031 | 0.0200 |
| 250 | 10 dB | 5 dB | 6 | -0.0251 ± 0.0026 | 0.1402 |
| 1500 | 10 dB | no noise | 6 | +0.0007 ± 0.0014 | 0.0000 |
| 1500 | 10 dB | noise of hot arms (F 24) | 6 | +0.0005 ± 0.0013 | 0.0004 |
| 1500 | 10 dB | 10 dB | 6 | -0.0089 ± 0.0015 | 0.0206 |
| 1500 | 10 dB | 5 dB | 6 | -0.0658 ± 0.0022 | 0.1592 |

**Table 11. The averaged noisy output with a temperature of its own, against the clean output with its own** (one slot per activation, noise in all matrices but the head; 128 windows of the held-out text, 16,384 positions; each temperature is fitted on the other half of the windows; nats per byte) [`out\c2_mean_*.json`].

| noise | passes averaged | T = 1: clean; averaged | best T: clean; averaged | difference at the best T |
|---|---|---|---|---|
| 10 dB | 1 | 1.9985; 2.0081 | 1.8023; 1.8454 | +0.0431 ± 0.0036 |
| 10 dB | 4 | 1.9985; 1.9333 | 1.8023; 1.8120 | +0.0097 ± 0.0023 |
| 10 dB | 16 | 1.9985; 1.9123 | 1.8023; 1.8022 | -0.0002 ± 0.0025 |
| 10 dB | 32 | 1.9985; 1.9075 | 1.8023; 1.8006 | -0.0017 ± 0.0023 |

**Table 12. Dead and stuck cells** (a share of the cells of the small network, 10 patterns each, 2,048 positions; dead cells read 0, stuck cells a random trit) [`out\c2_more_dead.json`].

| kind | share of cells | cells per pattern | KL | top byte changed |
|---|---|---|---|---|
| dead (reads 0) | 1e-05 | 27 | 1.1e-04 ± 2e-05 | 0.59 % |
| dead (reads 0) | 1e-04 | 268 | 2.2e-04 ± 3e-05 | 0.77 % |
| dead (reads 0) | 1e-03 | 2673 | 1.3e-03 ± 1e-04 | 1.48 % |
| dead (reads 0) | 1e-02 | 26830 | 1.2e-02 ± 7e-04 | 4.58 % |
| stuck at a random trit | 1e-05 | 26 | 1.1e-04 ± 2e-05 | 0.56 % |
| stuck at a random trit | 1e-04 | 261 | 3.2e-04 ± 4e-05 | 0.77 % |
| stuck at a random trit | 1e-03 | 2676 | 2.6e-03 ± 3e-04 | 2.37 % |
| stuck at a random trit | 1e-02 | 26872 | 2.5e-02 ± 2e-03 | 6.95 % |
