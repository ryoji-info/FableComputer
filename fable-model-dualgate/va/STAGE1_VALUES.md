# VA STAGE 1 VALUES (blind)
Engine: package H's PEngine (study/va/va_h_core.py = study/vg/vg_h_core.py, import line only), driver va_circ.py (VG's
driver + additions), Richtmyer two-step, RM240 = 240 grid cells per cell, float64, unless a line says otherwise.
Read: READ_RULE.txt (06:20:10 UTC). Levels in units of L1 (median |L| of the level-1 cell of VA's own noise-free plain row
at the same depth). Ceiling 0.429 over all cells of a circuit from t = 0. Every number: an estimate of this study.
All COMPUTED (VA, H's engine, RM240 f64) unless marked.

## Item 1: regression
- va_circ.py with VG's cfg_vg_I1_p0.1407.json reproduces study/vg/vg_circ_I1_p0.1407.json bit-for-bit (max diff 0 in
  every slot phasor, slot max |u|, row max |u|, non-finite flag; 33 rows, 449,334 steps).
- Checkpoint stop/resume = straight run to the last digit.
- Single-layer closed form: K 0.319649 | 0.487298, 130.843 | 82.023 | 130.843 nm (equal to TASK.md).

## Onsets (VB method, continuous pump, RM240)
- 2/2/2: 0.1392 (package VB). Depths 0.1259 / 0.1407 / 0.1555 = 0.904 / 1.011 / 1.117 x 0.1392.
- Single layer (VA, va_cw_D_onset_single_RM240.json): 0.1199 (bracket 0.1175 rate -0.00420/unit, 0.1200 +0.00018/unit).
  0.109086 / 0.115503 / 0.121919 = 0.910 / 0.963 / 1.017 x 0.1199; 0.85 / 0.90 / 0.95 x 0.1199 = 0.101915 / 0.107910 / 0.113905.

## Item 2: A without noise (RM240)
Read axis phi / L1: 0.1259: -18.36 deg / 0.2615; 0.1407: -20.49 deg / 0.3147; 0.1555: -22.28 deg / 0.3602. Plain rows: all 5 cells read the source's bit in 16 of 16 slots.
| depth | wrong CARRY AND/c2/c3 | wrong SUM XOR/s3/s4 | lowest correct (L1) AND/c2/c3 ; XOR/s3/s4 | max |u| (cell, slot) | margin |
|---|---|---|---|---|---|
| 0.1259 | 0/0/0 of 16 | 0/0/0 of 16 | 0.94/0.82/0.73 ; 0.52/0.53/0.57 | 0.3508 (AND, 6) | 0.0782 (18.2 %) |
| 0.1407 | 0/0/0 | 0/0/0 | 0.95/0.87/0.81 ; 0.69/0.74/0.79 | 0.3831 (OR, 8) | 0.0459 (10.7 %) |
| 0.1555 | 0/0/0 | 0/0/0 | 0.96/0.89/0.84 ; 0.77/0.81/0.84 | 0.4108 (OR, 8) | 0.0182 (4.2 %) |
OR: 0 wrong, lowest 0.94/0.95/0.95. Sources/constants 1.12 to 1.24 L1. Weakest: XOR at input (0,0).

## Item 3: A with noise (RM240)
| depth | noise | rows (slots) | wrong CARRY AND/c2/c3 | wrong SUM XOR/s3/s4 | lowest correct AND/c2/c3 ; XOR/s3/s4 (L1) | max |u| (cell, slot) | margin |
|---|---|---|---|---|---|---|---|
| 0.1407 | 0.00384 | 20 (320) | 0/0/0 | 0/0/0 | 0.83/0.79/0.65 ; 0.50/0.53/0.69 | 0.3878 (OR, 7) | 0.0412 (9.6 %) |
| 0.1259 | 0.00384 | 8 (128) | 0/0/0 | 0/0/0 | 0.79/0.69/0.61 ; 0.32/0.25/0.23 | 0.3559 (OR, 0) | 0.0731 (17.0 %) |
| 0.1555 | 0.00384 | 8 (128) | 0/0/0 | 0/0/0 | 0.88/0.81/0.78 ; 0.72/0.72/0.75 | 0.4144 (OR, 8) | 0.0146 (3.4 %) |
| 0.1407 | 0.00768 | 10 (160) | 0/0/0 | 0/1/1 | 0.69/0.64/0.63 ; 0.24/-0.07/-0.05 | 0.3906 (AND, 3) | 0.0384 (9.0 %) |
| 0.1555 | 0.00768 | 8 (128) | 0/0/0 | 0/0/0 | 0.75/0.72/0.68 ; 0.63/0.42/0.11 | 0.4178 (OR, 8) | 0.0112 (2.6 %) |
Near miss 2th 0.1555 row s1 slot 7 (inputs (1,1), before (0,0)): XOR -0.96, s3 -0.42, s4 -0.11 L1 (right).

## Item 5: single layer without noise (RM240; axis per depth from own plain row; plain rows all right)
| depth (x 0.1199) | phi / L1 | wrong CARRY ; SUM (gate/f/f) | lowest correct AND/c2/c3 ; XOR/s3/s4 | max |u| (cell, slot) | margin |
|---|---|---|---|---|---|
| 0.101915 (0.85) | -17.60 / 0.2326 | 0/0/0 ; 0/0/0 | 0.94/0.78/0.67 ; 0.43/0.37/0.35 | 0.3806 (AND, 6) | 11.3 % |
| 0.107910 (0.90) | -18.67 / 0.2567 | 0/0/0 ; 0/0/0 | 0.94/0.81/0.73 ; 0.53/0.53/0.57 | 0.3979 (OR, 8) | 7.3 % |
| 0.109086 (0.910) | -18.87 / 0.2609 | 0/0/0 ; 0/0/0 | 0.94/0.82/0.74 ; 0.55/0.57/0.61 | 0.4010 (OR, 8) | 6.5 % |
| 0.113905 (0.95) | -19.70 / 0.2782 | 0/0/0 ; 0/0/0 | 0.95/0.84/0.77 ; 0.62/0.65/0.71 | 0.4126 (OR, 8) | 3.8 % |
| 0.115503 (0.963) | -19.96 / 0.2839 | 0/0/0 ; 0/0/0 | 0.95/0.85/0.77 ; 0.63/0.68/0.72 | 0.4162 (OR, 8) | 3.0 % |
| 0.121919 (1.017) | -21.00 / 0.3044 | 0/0/0 ; 0/0/0 | 0.95/0.86/0.80 ; 0.70/0.73/0.78 | 0.4316 (OR, 8) | -0.6 % (ceiling broken) |

## Item 4: programmable gate B at 0.1407 (RM240)
| noise | rows (slots) | wrong G/f2/f3 | lowest correct G/f2/f3 (L1) | G where P decides min/median | max |u| (cell, slot) | margin |
|---|---|---|---|---|---|---|
| 0 | 1 (16) | 0/0/0 | 0.95/0.87/0.77 | 0.97/1.01 | 0.3831 (G, 7) | 10.7 % |
| 0.00384 | 8 (128) | 0/0/0 | 0.86/0.72/0.69 | 0.88/1.00 | 0.3877 (G, 0) | 9.6 % |
| 0.00768 | 8 (128) | 0/0/0 | 0.78/0.63/0.52 | 0.78/1.02 | 0.3911 (G, 7) | 8.8 % |

## Item 5: single layer with thermal noise (RM240, 4 rows per depth)
| depth | rows (slots) | wrong CARRY ; SUM | lowest correct AND/c2/c3 ; XOR/s3/s4 | max |u| (cell, slot) | margin |
|---|---|---|---|---|---|
| 0.109086 | 4 (64) | 0/0/0 ; 0/0/0 | 0.82/0.68/0.66 ; 0.29/0.35/0.39 | 0.4064 (AND, 6) | 5.3 % |
| 0.115503 | 4 (64) | 0/0/0 ; 0/0/0 | 0.80/0.81/0.62 ; 0.41/0.51/0.43 | 0.4217 (OR, 15) | 1.7 % |
WRONG outputs (item 3): twice thermal 0.1407 row s0, slot 6, inputs (0,0), slot before (0,1): XOR -0.24 L1 (right), s3 +0.065 L1 (wrong), s4 +0.045 L1 (wrong); OR there -0.72, AND -1.17. No other wrong output in item 3 (0 of 320 thermal 0.1407; 0 of 128 thermal 0.1259, 0.1555; 0 of 128 twice thermal 0.1555).
Twice thermal at 0.1407: 10 rows (160 slots), not 20 (time). Thermal 0.1259: all SUM reads < 0.45 L1 are in (0,0) slots; weakest 0.23 L1.

## Item 6: accumulator C (RM240; latch L continuous at 0.1555; gated cells at 0.1407 (VA's choice); axis of 0.1407)
| row | noise | latch reads wrong | wrong updates | XOR/x3 wrong (min) | latch min/median (L1) | other wrong | max |u| (cell, slot) | margin |
|---|---|---|---|---|---|---|---|---|
| a0=1, b seq | 0 | 0/24 | 0/23 | 0/0 (0.74/0.79) | 1.01/1.21 | 0 (AND min 0.12) | 0.3890 (OR, 15) | 9.3 % |
| a0=0, b seq | 0 | 0/24 | 0/23 | 0/0 (0.69/0.81) | 1.02/1.22 | 0 (AND min 0.11) | 0.3899 (AND, 0) | 9.1 % |
| hold a0=1 | 0 | 0/24 | 0 | 0/0 (0.70/0.88) | 1.16/1.27 | 0 | 0.3817 (L, 1) | 11.0 % |
| hold a0=0 | 0 | 0/24 | 0 | 0/0 (0.81/0.86) | 1.10/1.17 | 0 | 0.3899 (AND, 0) | 9.1 % |
| L alone a0=1/0 | 0 | 0/24, 0/24 | - | - | 0.75/0.75 | - | 0.3588/0.3589 (L, 0) | 16.4 % |
| a0=1 b seq x2 | 0.00384 | 0/48 | 0/46 | 0/0 (0.28/0.78) | 0.54/1.19-1.24 | AND 3/48 | 0.3930 (OR, 11) | 8.4 % |
| a0=1 b seq x2 | 0.00768 | 0/48 | 0/46 | 0/0 (0.16/0.51) | 0.80/1.20-1.22 | AND 1/48 | 0.3957 (AND, 3) | 7.8 % |
AND wrong reads all at a_k=1, b_k=0. Hold: 24 of 24 slots in every row (96-slot hold not run). Noise rows 2+2, not 8+8.

## Item 7: A at 0.1407 on RM360 (no noise; own RM360 plain row: phi -20.12 deg, L1 0.3122; plain row all right)
| grid | wrong CARRY ; SUM | lowest correct AND/c2/c3 ; XOR/s3/s4 | max |u| (cell, slot) | margin |
|---|---|---|---|---|
| RM360 | 0/0/0 ; 0/0/0 | 0.96/0.88/0.81 ; 0.67/0.72/0.78 | 0.3836 (OR, 8) | 0.0454 (10.6 %) |
| RM240 (item 2) | 0/0/0 ; 0/0/0 | 0.95/0.87/0.81 ; 0.69/0.74/0.79 | 0.3831 (OR, 8) | 0.0459 (10.7 %) |
RM360 with thermal noise: not run (time).

## Not run in stage 1 (time)
Twice thermal 0.1407 rows 11-20; single-layer thermal except 4 rows at 0.115503 and 0.109086; accumulator noise rows
beyond 2 + 2; 96-slot hold; RM360 with noise; gated accumulator cells at other depths than 0.1407.

## Blind summary (stage 1)
- Half adder (2/2/2): logically right at 0.1259 / 0.1407 / 0.1555 without noise and with thermal noise (0 wrong of
  16 / 320 / 128 slots per output; 0.1259 thermal 0 of 128); twice thermal: 0 of 128 at 0.1555, SUM wrong 1 of 160 after
  each follower at 0.1407 (gate right). Inside the ceiling everywhere (margins 18.2 / 10.7 / 4.2 % noise-free).
- Programmable gate: 0 wrong (16 + 128 + 128 slots).
- Accumulator: 0 wrong latch reads, 0 wrong updates (24-slot rows, noise-free a0 = 1 and 0, 2 thermal, 2 twice thermal);
  latch holds 24 of 24 slots with and without the write loop; internal AND wrong 4 of 96 with noise.
- Single layer: logically right at all six depths without noise; ceiling margin 11.3 to -0.6 % (broken at 0.121919);
  thermal 4 rows at 0.109086 and 0.115503: 0 wrong, margins 5.3 / 1.7 %.
- RM360 = RM240 to 0.02 L1 and 0.0005 in |u| (headline, no noise).

STAGE 1 CLOSED at Fri Dec 18 09:45:31 UTC 2026
