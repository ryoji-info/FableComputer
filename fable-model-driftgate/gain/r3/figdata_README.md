# Figure data of round 3 (first code, design D1)

All values are in-model results of the first code (G1, N = 99, 400 steps per half carrier period, viscous) with ideal clamps, gate
voltages and bias. Nothing is built. Model units unless said: time unit 0.24735 ps (one carrier period = 4.0429 units = 1.000 ps),
density in units of the rest density 1e12 cm^-2, speed in units of 2.3312e6 m/s (Fermi velocity 0.429), x in nm.
D1: bias 0.5 J_th (J = 0.05975), source-side S gate -0.20 / +0.40, drain-side gate 0, clock 0.060 through the top gate, read end 42.864.

## r3\traces_D1.npz (from run r3\runs\p1\p1.json and, for the output cells, r3\runs\r3\r3.json)
Slots 3 to 9 of the 17-slot row (BRIEF4 bit sequences), every 8th time step = 100 samples per carrier period; 10,143 samples.

| array | shape | what |
|---|---|---|
| t | (10143,) | absolute time (units); slot j starts at Tset + j x slot |
| Tset, slot, dt_step, t_r | scalars | 150.0, 58.58, the time step, D1's read end after the slot start (42.864) |
| clock | (10143,) | the top-gate swing of h_ref, A E(t) sin(w0 t) (the same for both arms) |
| sA_nf, sB_nf | (10143,) | rest-density shift under the source-side S gate of arm A / arm B (noise-free row; -0.20 or +0.40 with the E6 edges) |
| sA_th, sB_th | (10143,) | the same for the thermal row (identical levels; stored for completeness) |
| yA_nf, yB_nf | (10143,) | drain wave y = h(L,t) - h_ref(L,t) of arm A / B, noise-free row |
| yA_th, yB_th | (10143,) | the same with thermal clamp noise 0.0038 (seeds 1180000 for A, 1180500 for B) |
| diff_nf, sum_nf | (10143,) | y_A - y_B and y_A + y_B, noise-free |
| diff_th, sum_th | (10143,) | y_A - y_B and y_A + y_B, thermal |
| t_out | (10143,) | time axis of the R3 row (same sampling; equals t) |
| yXS_nf, yXC_nf | (10143,) | drain waves y of the output cells X_S (behind the difference port) and X_C (behind the sum port), noise-free R3 row |
| yA_r3_nf, yB_r3_nf | (10143,) | the arm drain waves of the same R3 row (equal to yA_nf, yB_nf: the output cells do not act back on the arms) |

The ports are formed from the arm phasors directly (BRIEF4 2); diff and sum are the corresponding waves. X_S's links: from A delayed 1 carrier
period and from B delayed 1.5 periods, gain 0.1514; X_C's: from A and B delayed 1 period, gain 0.0705 (Part V's link formula).

## r3\profiles_D1.npz (from run r3\runs\r6\r6.json: single cells held in one state, 5 slots, noise-free)
32 equally spaced times over the carrier period that ends at D1's read end in slot 4 (t from t_read_end - T_c to t_read_end - T_c/32).

| array | shape | what |
|---|---|---|
| t | (32,) | absolute times (units) of the snapshots (nearest time step) |
| t_read_end, carrier_period | scalars | 150 + 4 x 58.58 + 42.864 = 427.184; 4.0429 |
| x_nm | (100,) | node positions 0 ... 357.402 nm (nodes 1..N+1 of the grid) |
| states | (3,) | 'R6s-0.20', 'R6s+0.40', 'R6s+0.00' (source-side level; the last is the unshifted cell, for reference) |
| hs_s020m, hs_s040p, hs_s000 | (100,) | the rest density profile h_s(x) of the state |
| dh_s020m, dh_s040p, dh_s000 | (32, 100) | h(x,t) - h_s(x) (density in units of 1e12 cm^-2; includes the top gate's own swing of h_ref) |
| u_s020m, u_s040p, u_s000 | (32, 100) | fluid speed u = q/h (speed units; the drift J/h_s included) |
| gate_edges_nm | (4,) | 0, 136.056, 221.346, 357.402: source end, end of the source-side S gate, start of the drain-side S gate, drain end (the S-gate edges are 10-nm tanh edges centred there) |
