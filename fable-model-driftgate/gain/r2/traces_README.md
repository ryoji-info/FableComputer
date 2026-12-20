# traces_best.npz (E6, round 2, first code)

Traces of the best design (named in `r2\runs\post\design.json` and in REPORT2.md, E6), one noise-free row pair and one thermal row pair (noise 0.0038, seed 800000 for arm A and 800500 for arm B), over slots 3 to 9 of the 17-slot row of BRIEF4 Section 3. In-model, first code (GSim, G1, N = 99, npp = 400, viscous). Job `r2\runs\post\j1.job.json` (rows tagged E6_*), result `r2\runs\post\j1.json`. Written by `code\ha\g2_postan.py e6`. Nothing is built.

Every 8th time step is stored (time step dt_step = half a carrier period / 400 = 0.005054 units, stored in the file; 8 steps = 0.0404 units, 100 samples per carrier period).

| array | meaning | unit |
|---|---|---|
| `t` | time from the start of the run (the settling time Tset = 150 comes first; slot j starts at Tset + j x slot) | model time unit (0.24735 ps) |
| `Tset`, `slot`, `dt_step` | settling time, slot length (58.58), time step of the run | model time unit |
| `clock` | the top-gate clock swing of h_ref, A_clk E(t) sin(w0 t) (the same for both arms) | rest density (10^12 cm^-2) |
| `sA_nf`, `sB_nf` | source-side S-gate shift sigma_1(t) of arm A (bit a) and arm B (bit b) | fraction of the rest density |
| `sA_drain`, `sB_drain` | drain-side S-gate shift sigma_2(t) (zero unless the design moves it) | fraction of the rest density |
| `yA_nf`, `yB_nf` | drain output y = h(L,t) - h_ref(L,t) of arm A and B, noise-free | rest density |
| `yA_th`, `yB_th` | the same with thermal clamp noise | rest density |
| `diff_nf`, `sum_nf` | y_A - y_B and y_A + y_B (the difference and sum ports, formed directly from the drains; the links of the design add a delay and a gain) | rest density |
| `diff_th`, `sum_th` | the same for the thermal rows | rest density |

Shift to volts on a 5-nm gate by the parallel-plate rule: 0.2725 V per unit of sigma (BRIEF3 4.6).
Slots 3 to 9 carry the input pairs (a,b) = (0,0) (1,0) (0,0) (1,1) (0,1) (0,1) (1,0).
