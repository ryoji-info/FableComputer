# G4. The small network against the two larger ones

Made by g_g4.py at 2026-12-27 19:44:32. **Label: a small ternary network (one program) - three small networks trained on the series' own papers, not the 27-billion-parameter model of the request; nothing here is extrapolated to it.** Spread: +- the standard deviation over the draws (20, or 64 in D2 (b)); the standard error of a mean is that over the root of the draws. KL per byte. The first column is the first sitting's network and numbers (processor), the other two this sitting's (card); G1 showed that the card's engine gives the first sitting's numbers within their spread.

| group | measure | 4 x 256 (first sitting) | 6 x 384 (card) | 8 x 512 (card) |
|---|---|---|---|---|
| network | parameters; ternary weights (share of zeros) | 2,754,816; 2,686,976 (0.326) | 9,048,960; 8,945,664 (0.313) | 21,242,368; 21,102,592 (0.307) |
| network | training steps kept (of the run); minutes | 3,300 (last state); 62.9 (processor, 3 threads) | 1900 of 3300 (best selection loss 2.058); 5.6 (card) | 2900 of 3300 (best selection loss 2.042); 10.9 (card) |
| network | packed file, bytes | 715,182 | 2,111,829 | 4,752,047 |
| clean | loss on the 2,048 scored positions, nats per byte | 1.9687 | 1.935 | 1.911 |
| clean | loss on all held-out windows (all positions), nats per byte | 2.078 (121600 positions) | 2.059 (121600 positions) | 2.042 (121600 positions) |
| clean | top byte right (2,048 positions) | 57.3 % | 55.3 % | 56.7 % |
| clean | 8-bit blocks against none: KL; same top byte | 1.37e-04; 99.51 % | 0.00107; 98.58 % | 0.00584; 96.68 % |
| clean | 8-bit blocks' own signal to error, all matrices (power mean), dB | 48 | 41.8 | 33.8 |
| clean | loss-optimal temperature; loss there | 1.52; 1.778 | 1.41; 1.809 | 1.5; 1.747 |
| D1 wrong counts (rows of 16, parity) | p = 1e-09: KL; top byte changed | 9.39e-07 +- 1e-06; 0.01 +- 0.03 % | 1.45e-06 +- 1e-06; 0.02 +- 0.04 % | 3.06e-06 +- 3e-06; 0.02 +- 0.03 % |
| D1 wrong counts (rows of 16, parity) | p = 1e-08: KL; top byte changed | 1.22e-05 +- 5e-06; 0.08 +- 0.05 % | 1.97e-05 +- 4e-06; 0.22 +- 0.09 % | 2.43e-05 +- 6e-06; 0.16 +- 0.06 % |
| D1 wrong counts (rows of 16, parity) | p = 1e-07: KL; top byte changed | 5.92e-05 +- 6e-06; 0.36 +- 0.09 % | 4.99e-05 +- 3e-06; 0.46 +- 0.09 % | 5.74e-05 +- 7e-06; 0.35 +- 0.11 % |
| D1 wrong counts (rows of 16, parity) | p = 1e-06: KL; top byte changed | 8.48e-05 +- 4e-06; 0.58 +- 0.12 % | 5.87e-05 +- 3e-06; 0.44 +- 0.09 % | 6.51e-05 +- 6e-06; 0.31 +- 0.09 % |
| D1 wrong counts (rows of 16, parity) | p = 1e-05: KL; top byte changed | 1.08e-04 +- 4e-06; 0.58 +- 0.16 % | 8.20e-05 +- 1e-05; 0.49 +- 0.14 % | 1.02e-04 +- 2e-05; 0.40 +- 0.08 % |
| D1 wrong counts (rows of 16, parity) | p = 1e-04: KL; top byte changed | 2.55e-04 +- 1e-05; 0.71 +- 0.11 % | 2.28e-04 +- 4e-05; 0.70 +- 0.14 % | 2.74e-04 +- 5e-05; 0.65 +- 0.16 % |
| D1 wrong counts (rows of 16, parity) | p = 1e-03: KL; top byte changed | 0.00155 +- 8e-05; 1.74 +- 0.24 % | 0.00131 +- 1e-04; 1.73 +- 0.18 % | 0.00154 +- 2e-04; 1.66 +- 0.18 % |
| D1 wrong counts (rows of 16, parity) | p = 1e-02: KL; top byte changed | 0.014 +- 6e-04; 5.13 +- 0.40 % | 0.0112 +- 8e-04; 4.79 +- 0.32 % | 0.00971 +- 5e-04; 4.64 +- 0.40 % |
| D1 wrong counts (rows of 16, parity) | p = 1e-01: KL; top byte changed | 0.147 +- 0.004; 16.58 +- 0.80 % | 0.0893 +- 0.003; 14.73 +- 0.69 % | 0.0705 +- 0.002; 12.38 +- 0.59 % |
| D1 dense noise (A8) | 50.0 dB (nominal scale of lane arch): KL; top byte changed; the network's own signal to error, dB | 1.10e-04 +- 3e-06; 0.54 +- 0.11 %; 55.6 | 9.49e-05 +- 8e-06; 0.48 +- 0.13 %; 56.4 | 1.42e-04 +- 3e-05; 0.52 +- 0.09 %; 57.1 |
| D1 dense noise (A8) | 42.5 dB (nominal scale of lane arch): KL; top byte changed; the network's own signal to error, dB | 1.68e-04 +- 6e-06; 0.62 +- 0.13 %; 48.1 | 1.54e-04 +- 1e-05; 0.67 +- 0.15 %; 48.9 | 2.42e-04 +- 4e-05; 0.62 +- 0.15 %; 49.6 |
| D1 dense noise (A8) | 35.0 dB (nominal scale of lane arch): KL; top byte changed; the network's own signal to error, dB | 4.51e-04 +- 2e-05; 0.94 +- 0.21 %; 40.6 | 4.16e-04 +- 5e-05; 0.87 +- 0.20 %; 41.4 | 5.62e-04 +- 9e-05; 1.00 +- 0.20 %; 42.1 |
| D1 dense noise (A8) | 30.0 dB (nominal scale of lane arch): KL; top byte changed; the network's own signal to error, dB | 0.00115 +- 4e-05; 1.57 +- 0.17 %; 35.6 | 0.00105 +- 1e-04; 1.46 +- 0.16 %; 36.4 | 0.00122 +- 2e-04; 1.50 +- 0.20 %; 37.1 |
| D1 dense noise (A8) | 25.0 dB (nominal scale of lane arch): KL; top byte changed; the network's own signal to error, dB | 0.00333 +- 1e-04; 2.53 +- 0.28 %; 30.5 | 0.00288 +- 3e-04; 2.50 +- 0.23 %; 31.4 | 0.00298 +- 2e-04; 2.29 +- 0.28 %; 32.1 |
| D1 dense noise (A8) | 20.0 dB (nominal scale of lane arch): KL; top byte changed; the network's own signal to error, dB | 0.0103 +- 3e-04; 4.67 +- 0.38 %; 25.5 | 0.00802 +- 7e-04; 4.30 +- 0.43 %; 26.4 | 0.00753 +- 4e-04; 4.04 +- 0.30 %; 27.1 |
| D1 dense noise (A8) | 15.0 dB (nominal scale of lane arch): KL; top byte changed; the network's own signal to error, dB | 0.032 +- 0.001; 7.98 +- 0.51 %; 20.5 | 0.0228 +- 0.001; 7.13 +- 0.40 %; 21.4 | 0.0194 +- 8e-04; 6.60 +- 0.44 %; 22.1 |
| D1 dense noise (A8) | 10.0 dB (nominal scale of lane arch): KL; top byte changed; the network's own signal to error, dB | 0.105 +- 0.004; 13.85 +- 0.72 %; 15.5 | 0.0657 +- 0.002; 12.36 +- 0.70 %; 16.4 | 0.0519 +- 0.002; 10.81 +- 0.58 %; 17 |
| D1 dense noise (A8) | 5.0 dB (nominal scale of lane arch): KL; top byte changed; the network's own signal to error, dB | 0.388 +- 0.01; 27.66 +- 0.71 %; 10.3 | 0.207 +- 0.007; 22.16 +- 0.73 %; 11.3 | 0.16 +- 0.005; 18.87 +- 0.74 %; 12 |
| D1 pass lines (lane arch) | D1: KL; top byte changed | 1.59e-04 +- 8e-06; 0.42 +- 0.12 % | 1.31e-04 +- 1e-05; 0.55 +- 0.12 % | 2.71e-04 +- 2e-04; 0.60 +- 0.10 % |
| D1 pass lines (lane arch) | D8: KL; top byte changed | 1.60e-04 +- 7e-06; 0.67 +- 0.16 % | 1.30e-04 +- 1e-05; 0.57 +- 0.11 % | 1.72e-04 +- 3e-05; 0.52 +- 0.16 % |
| D1 pass lines (lane arch) | D16: KL; top byte changed | 1.58e-04 +- 9e-06; 0.64 +- 0.18 % | 1.36e-04 +- 2e-05; 0.66 +- 0.11 % | 1.66e-04 +- 2e-05; 0.49 +- 0.08 % |
| D1 pass lines (lane arch) | D32: KL; top byte changed | 1.61e-04 +- 8e-06; 0.65 +- 0.14 % | 1.37e-04 +- 2e-05; 0.63 +- 0.11 % | 1.78e-04 +- 3e-05; 0.52 +- 0.12 % |
| D1 pass lines (lane arch) | A2: KL; top byte changed | 1.62e-04 +- 6e-06; 0.62 +- 0.12 % | 1.32e-04 +- 1e-05; 0.60 +- 0.13 % | 1.76e-04 +- 3e-05; 0.57 +- 0.13 % |
| D1 one wrong read (D16) | mean total KL of one wrong read +- standard error; share that changes a later top byte | 8.80e-04 +- 4.7e-05; 5.6 % | 3.72e-04 +- 2.7e-05; 2.9 % | 1.82e-04 +- 1.9e-05; 1.4 % |
| D1 one wrong read (D16) | share of its total KL from the first block (by samples) | 79 % | 77 % | 61 % |
| D1 one wrong read (D16) | KL per position if single wrong reads added up, against the sweep | predicted 1183 p; measured / predicted at 1e-6: 0.072, at 1e-3: 0.0013 | predicted 1665 p; measured / predicted at 1e-6: 0.035, at 1e-3: 7.9e-04 | predicted 1924 p; measured / predicted at 1e-6: 0.034, at 1e-3: 8.0e-04 |
| D3 (c) damping (layers) | D16 p=1e-3 put into block 0: error over signal after block 0 -> after the last block (factor); logits over last norm; sum rule | 0.0014 -> 3.2e-04 (x0.23); head 0.25; KL single blocks / all 1.19 | 0.0014 -> 2.6e-04 (x0.19); head 0.19; KL single blocks / all 1.29 | 6.5e-04 -> 3.1e-04 (x0.48); head 0.2; KL single blocks / all 1.59 |
| D3 (c) damping (layers) | analogue 25 dB put into block 0: error over signal after block 0 -> after the last block (factor); logits over last norm; sum rule | 0.0032 -> 6.3e-04 (x0.19); head 0.23; KL single blocks / all 1.09 | 0.0032 -> 5.1e-04 (x0.16); head 0.18; KL single blocks / all 1.25 | 0.0015 -> 5.6e-04 (x0.38); head 0.2; KL single blocks / all 1.58 |
| D3 (c) damping (layers) | analogue 15 dB put into block 0: error over signal after block 0 -> after the last block (factor); logits over last norm; sum rule | 0.032 -> 0.0053 (x0.17); head 0.21; KL single blocks / all 1.02 | 0.031 -> 0.004 (x0.13); head 0.17; KL single blocks / all 1.16 | 0.015 -> 0.0029 (x0.2); head 0.18; KL single blocks / all 1.46 |
| D1 where | D16 p=1e-03 in one place only: first block; last block; all down matrices (KL) | first 4.39e-04 +- 3e-05; last 4.82e-04 +- 2e-05; all down 8.93e-04 +- 4e-05 | first 4.11e-04 +- 6e-05; last 2.58e-04 +- 2e-05; all down 8.43e-04 +- 1e-04 | first 4.10e-04 +- 4e-05; last 3.04e-04 +- 2e-05; all down 9.44e-04 +- 1e-04 |
| D1 where | analogue 25 dB in one place only: first block; last block; all down matrices (KL) | first 8.81e-04 +- 4e-05; last 0.00103 +- 4e-05; all down 0.0019 +- 6e-05 | first 7.57e-04 +- 9e-05; last 5.72e-04 +- 3e-05; all down 0.00169 +- 1e-04 | first 8.03e-04 +- 1e-04; last 6.67e-04 +- 5e-05; all down 0.00178 +- 2e-04 |
| D2 (a) last read noisy | T = 1.0, no filter: equal noise size (logits); KL from sampling; unit's own noise (steps per cell); KL | 1.77; 0.0278; 0.429; 0.148 | 1.8; 0.03; 0.502; 0.147 | 1.76; 0.0272; 0.496; 0.17 |
| D2 (a) last read noisy | T = 1.0, top-k 20, top-p 0.95: equal noise size (logits); KL from sampling; unit's own noise (steps per cell); KL | 1.55; 0.00691; 0.506; 0.023 | 1.57; 0.00745; 0.594; 0.022 | 1.54; 0.00681; 0.621; 0.028 |
| D2 (a) last read noisy | T = 0.5, no filter: equal noise size (logits); KL from sampling; unit's own noise (steps per cell); KL | 0.789; 0.00992; 0.263; 0.026 | 0.8; 0.0116; 0.308; 0.024 | 0.791; 0.0102; 0.321; 0.0307 |
| D2 (a) last read noisy | the unit as it is, 0.85 ps, hot arms: temperature it stands for; clean top byte kept | 0.0427; 98.5 % | 0.0369; 98.4 % | 0.0347; 98.6 % |
| D2 (a) last read noisy | the unit as it is, 0.85 ps, hot arms, kinetic noise (physics P2): temperature it stands for; clean top byte kept | - | 0.0486; 97.9 % | 0.0457; 98.2 % |
| D2 (a) last read noisy | the unit as it is, 0.40 ps, hot arms: temperature it stands for; clean top byte kept | 0.063; 97.7 % | 0.0545; 97.7 % | 0.0511; 98.0 % |
| D2 (a) last read noisy | the unit as it is, 0.40 ps, hot arms, kinetic noise (physics P2): temperature it stands for; clean top byte kept | - | 0.0713; 97.0 % | 0.0667; 97.4 % |
| D2 (b) noise inside | analogue 20 dB, 64 passes: best T of the mean output; share of its KL that T removes; a T for every position leaves | 1.013; 22 %; 56 % | 1.009; 6 %; 72 % | 1.01; 6 %; 67 % |
| D2 (b) noise inside | analogue 10 dB, 64 passes: best T of the mean output; share of its KL that T removes; a T for every position leaves | 1.139; 46 %; 32 % | 1.084; 32 %; 45 % | 1.08; 37 %; 40 % |
| D2 (b) noise inside | rate D16 p=1e-03, 64 passes: best T of the mean output; share of its KL that T removes; a T for every position leaves | 1.002; 3 %; 82 % | 1.001; 1 %; 84 % | 1.002; 1 %; 73 % |
| clean | the same pass in 64-bit against 32-bit floats: KL | 7.0e-5 (numpy, first sitting, out\t_round8_ternary.json) | 4.55e-05; same top 99.56 % | 1.13e-04; same top 99.51 % |
| B1 dead and stuck cells | dead cells, share 1e-05: KL; top byte changed | 1.05e-04 +- 1e-05; 0.59 +- 0.15 % | 7.79e-05 +- 9e-06; 0.48 +- 0.12 % | 9.95e-05 +- 1e-05; 0.36 +- 0.10 % |
| B1 dead and stuck cells | dead cells, share 1e-04: KL; top byte changed | 2.38e-04 +- 6e-05; 0.76 +- 0.12 % | 1.88e-04 +- 2e-05; 0.75 +- 0.17 % | 2.41e-04 +- 3e-05; 0.63 +- 0.18 % |
| B1 dead and stuck cells | dead cells, share 1e-03: KL; top byte changed | 0.00141 +- 1e-04; 1.67 +- 0.23 % | 0.00111 +- 1e-04; 1.50 +- 0.21 % | 0.00119 +- 1e-04; 1.52 +- 0.24 % |
| B1 dead and stuck cells | dead cells, share 1e-02: KL; top byte changed | 0.0128 +- 0.001; 4.99 +- 0.55 % | 0.00902 +- 6e-04; 4.30 +- 0.29 % | 0.00842 +- 4e-04; 4.12 +- 0.42 % |
| B1 dead and stuck cells | stuck cells, share 1e-05: KL; top byte changed | 1.12e-04 +- 2e-05; 0.53 +- 0.12 % | 8.38e-05 +- 1e-05; 0.47 +- 0.11 % | 1.08e-04 +- 2e-05; 0.45 +- 0.11 % |
| B1 dead and stuck cells | stuck cells, share 1e-04: KL; top byte changed | 3.35e-04 +- 4e-05; 0.86 +- 0.16 % | 2.82e-04 +- 6e-05; 0.84 +- 0.24 % | 3.51e-04 +- 6e-05; 0.78 +- 0.19 % |
| B1 dead and stuck cells | stuck cells, share 1e-03: KL; top byte changed | 0.00261 +- 4e-04; 2.24 +- 0.30 % | 0.00199 +- 3e-04; 2.03 +- 0.20 % | 0.00205 +- 3e-04; 1.91 +- 0.22 % |
| B1 dead and stuck cells | stuck cells, share 1e-02: KL; top byte changed | 0.0249 +- 0.001; 6.95 +- 0.57 % | 0.0161 +- 0.001; 5.84 +- 0.48 % | 0.0144 +- 8e-04; 5.52 +- 0.45 % |
| cases | A8 0.85 ps code first, set A8-85, K = 16: KL; top byte changed | 0.00454 +- 2e-04; 3.09 +- 0.35 % | 0.00378 +- 4e-04; 2.86 +- 0.35 % | 0.00383 +- 2e-04; 2.77 +- 0.28 % |
| cases | A8 0.40 ps code second, set A8-40, K = 16: KL; top byte changed | 0.00676 +- 3e-04; 3.74 +- 0.35 % | 0.00555 +- 5e-04; 3.40 +- 0.38 % | 0.00525 +- 4e-04; 3.25 +- 0.41 % |
| cases | A8 0.85 ps hot arms: KL; top byte changed | 0.00735 +- 2e-04; 3.72 +- 0.33 % | 0.006 +- 4e-04; 3.60 +- 0.34 % | 0.00569 +- 3e-04; 3.39 +- 0.23 % |
| cases | A8 0.85 ps hot arms, kinetic noise: KL; top byte changed | 0.013 +- 4e-04; 5.00 +- 0.40 % | 0.0101 +- 5e-04; 4.60 +- 0.42 % | 0.00915 +- 4e-04; 4.33 +- 0.30 % |
| cases | A8 0.40 ps hot arms, kinetic noise: KL; top byte changed | 0.0286 +- 0.001; 7.41 +- 0.49 % | 0.0204 +- 9e-04; 6.63 +- 0.47 % | 0.0172 +- 7e-04; 6.00 +- 0.42 % |
| cases | A2 0.40 ps hot arms: KL; top byte changed | 0.00226 +- 1e-04; 2.20 +- 0.24 % | 0.00206 +- 2e-04; 2.07 +- 0.26 % | 0.0022 +- 2e-04; 2.08 +- 0.21 % |
| cases | A2 0.40 ps hot arms, kinetic noise, read of one period: KL; top byte changed | 0.00611 +- 3e-04; 3.52 +- 0.40 % | 0.00512 +- 4e-04; 3.23 +- 0.36 % | 0.00494 +- 3e-04; 3.21 +- 0.34 % |
| cases | D16-SG-plain 0.40 ps hot arms, kinetic noise, read of one period: KL; top byte changed | 0.00108 +- 4e-05; 1.51 +- 0.23 % | 9.73e-04 +- 1e-04; 1.41 +- 0.22 % | 0.00114 +- 1e-04; 1.42 +- 0.12 % |
| cases | D16 0.40 ps hot arms, kinetic noise, read of one period: KL; top byte changed | 2.72e-06 +- 3e-06; 0.01 +- 0.02 % | 5.58e-06 +- 3e-06; 0.05 +- 0.05 % | 5.73e-06 +- 3e-06; 0.05 +- 0.05 % |
| cases | D16 0.85 ps arms 2.0 % unequal, no trim: KL; top byte changed | 0.00226 +- 1e-04; 2.27 +- 0.56 % | 0.00173 +- 3e-04; 2.03 +- 0.56 % | - |
| cases | D16 0.40 ps arms 2.0 % unequal, no trim: KL; top byte changed | 0.0097 +- 6e-04; 5.01 +- 0.77 % | 0.00676 +- 9e-04; 3.96 +- 0.59 % | - |
| cases | D16 0.85 ps code first, set U: KL; top byte changed | 1.03e-05 +- 8e-06; 0.11 +- 0.15 % | 1.11e-05 +- 7e-06; 0.15 +- 0.19 % | - |
| cases | D16 0.40 ps code second, set U: KL; top byte changed | 5.78e-05 +- 5e-06; 0.57 +- 0.23 % | 3.47e-05 +- 5e-06; 0.32 +- 0.21 % | - |
| cases | D16 0.85 ps budget middle, no trim: KL; top byte changed | 5.37e-05 +- 4e-06; 0.51 +- 0.23 % | 3.36e-05 +- 4e-06; 0.28 +- 0.16 % | - |
| cases | D2 0.85 ps published parts, one slot per read, 0.5 fF: KL; top byte changed | 3.71e-05 +- 5e-06; 0.25 +- 0.09 % | 3.76e-05 +- 4e-06; 0.38 +- 0.06 % | 4.21e-05 +- 4e-06; 0.30 +- 0.11 % |
| cases | D1 0.85 ps published parts, one slot per read, 0.5 fF: KL; top byte changed | 4.68e-04 +- 2e-05; 0.89 +- 0.15 % | 4.15e-04 +- 4e-05; 0.89 +- 0.15 % | 6.78e-04 +- 2e-04; 1.10 +- 0.23 % |
| cases | D1-SG 0.40 ps physics reader A, 1 slot per read: KL; top byte changed | 9.02e-05 +- 4e-06; 0.50 +- 0.09 % | 6.27e-05 +- 3e-06; 0.42 +- 0.10 % | 7.10e-05 +- 7e-06; 0.34 +- 0.08 % |
| cases | D16 0.85 ps physics reader A, 10 slots per read: KL; top byte changed | 0.00985 +- 4e-04; 4.37 +- 0.47 % | 0.00801 +- 5e-04; 4.03 +- 0.32 % | 0.00737 +- 3e-04; 4.01 +- 0.35 % |
| cases | D16 strip as a line, head 200 x 100 nm, one tap in the middle: KL; top byte changed | 0.0144 +- 5e-04; 5.50 +- 0.43 % | 0.0113 +- 4e-04; 4.89 +- 0.28 % | 0.0101 +- 4e-04; 4.57 +- 0.37 % |
