# traces_F6.npz: time traces and profiles for the figures F5 (a) and F6

Made by `record_traces_F6.py` on 24 December 2026, 20:57 JST, on the processor (86 s; a first run at 20:49 gave the same arrays, without `clock_swing`). It repeats four stored arm rows of the first code (round 3, `model3/first`, set HS-85: the half adder of two arms with the strip read, friction time 0.85 ps, clock 0.260, graphene's own drift law, test group 17) with that code's modules `cell4.py`, `sim4.py` and `arms4.py` as they are, and records what the stored rows do not hold.

**Check.** All 17 slots of the four rows, three read ends each, strip read and wall read, against `model3/first/rows/random1_HS-85.json`: largest difference 6.5e-13 (the stored numbers have 12 digits). Largest speed and lowest density of every row are the stored ones to the last stored digit.

Command: `python -B record_traces_F6.py <folder of cell4.py, sim4.py, arms4.py> <random1_HS-85.json> traces_F6.npz`

Rows, in this order: arm a and arm b without noise (`HS-85_c0.260_random_twin1_g17_a`, `_b`), then the same two arms, with the same bits, with thermal noise (`HS-85_c0.260_random_n1_g17_a`, `_b`). Kept: slots 4 to 7, inputs (a, b) = (0, 0), (1, 0), (1, 1), (0, 1).

| array | what |
|---|---|
| `t` | time in units (0.24735 ps) from the start of slot 0; slot k starts at 58.58 k; 50 samples per carrier period |
| `clock_TL`, `clock_TR` | clock voltage on the left and on the right half of the top gate, in units of the rest density that it would shift under a gate stretch |
| `levels_a`, `levels_b` | levels of the S gates of the two arms: [time][Si, SoL, SoR] |
| `strip_right`, `strip_left` | [time][row]: mean of the density above its rest value over the last 60 nm of the right and of the left end (what a strip sees) |
| `wall_right`, `wall_left` | [time][row]: the same at the end walls |
| `y_strip`, `y_wall` | [row][slot]: the output of the arm in every slot of the row at the read end 42.864 (complex; strip read, which counts in this set, and wall read) |
| `bits_a`, `bits_b` | bit of each arm in slots 0 to 16 |
| `x_nm` | places along the arm, nm from the middle |
| `t_profiles`, `h`, `u` | density and fluid speed along the arm of the two rows without noise, [time][row a, b][place], every 0.101 units from 38.5 to 43.2 units after the start of slots 4 to 7 (fluid speed in units of 2.33e6 m/s) |
| `rest_density` | [arm a, arm b][slot 4 to 7][place]: density at rest at the levels of that slot |
| `clock_swing` | [arm a, arm b][slot 4 to 7][place]: the part of the density that follows the clock voltage at once (h_ref less the rest density in the read of the plan, V / (m K)), as the factor of the clock's sine; 0 under the strips |
| `slot_units`, `unit_ps`, `read_end`, `period_units`, `clock_amplitude`, `slots`, `rows`, `names`, `largest_difference` | constants, names, result of the check |
