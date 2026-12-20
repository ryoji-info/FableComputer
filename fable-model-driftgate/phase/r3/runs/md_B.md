## R4 (b) refinement and (c) (job B, m 1783; noise-free pairs decide; read end of D1 42.864 for the scan)

| d | mV (5 nm) | max abs Z_D equal bits | m_S new | m_C new | m_O new | min(m_S, m_C) |
|---|---|---|---|---|---|---|
| +0.0950 | +25.9 | 0.0312 | 0.1746 | 0.1771 | 0.1768 | 0.1746 |
| +0.1000 | +27.2 | 0.0347 | 0.1753 | 0.1767 | 0.1764 | 0.1753 |
| +0.1050 | +28.6 | 0.0383 | 0.1754 | 0.1763 | 0.1760 | 0.1754 |

Best d = +0.1050 (+28.6 mV on a 5-nm gate, parallel plates: 0.2725 V per unit). (c) Tuning at this d (8 thermal rows, 128 slots): t_r 46.864, m_S 0.1739, m_C 0.1629, m_O 0.1649, spreads 0.0156/0.0146/0.0147, F_S 11.12, F_C 11.13, F_O 11.22, wrong 0/0/0 of 128.

| case | noise | rows x slots | wrong SUM | wrong CARRY | wrong OR | lowest right S/C/O | spread S/C/O | umax | margin under 0.429 |
|---|---|---|---|---|---|---|---|---|---|
| R4 trimmed | 1 x thermal | 20 x 16 = 320 | 0 | 0 | 0 | 0.78/0.74/0.72 | 0.0159/0.0153/0.0154 | 0.357 | 0.169 |
| R4 trimmed | 2 x thermal | 10 x 16 = 160 | 0 | 0 | 0 | 0.48/0.72/0.58 | 0.0310/0.0300/0.0301 | 0.367 | 0.145 |

## R5. The slot scaled by x (D1; 1 noise-free + 8 thermal rows per arm, 128 slots, noise 0.00384; job B)

| x | slot (units) | t_r | m_S | m_C | m_O | F_S | F_C | F_O | wrong S/C/O of 128 | umax thermal | min(F_S,F_C) at the five read ends |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 (D1, job A) | 58.58 | 42.864 | 0.1861 | 0.1861 | 0.1858 | 12.22 | 10.97 | 10.96 | 0/0/0 | 0.355 | 10.75/10.97/10.80/10.12/6.73 |
| 0.5 | 29.29 | 21.432 | 0.1665 | 0.1696 | 0.1659 | 10.74 | 10.23 | 9.99 | 0/0/0 | 0.356 | 9.75/10.23/10.17/9.35/8.45 |
| 0.75 | 43.94 | 32.148 | 0.1841 | 0.1841 | 0.1838 | 12.77 | 12.53 | 12.51 | 0/0/0 | 0.354 | 11.86/12.53/12.24/9.75/7.39 |
| 1.5 | 87.87 | 58.296 | 0.1855 | 0.1856 | 0.1852 | 12.04 | 12.68 | 12.66 | 0/0/0 | 0.357 | 12.04/11.47/10.67/7.07/3.06 |

## R6. The control curve at D1's working point (single G1 cells held in one state, J = 0.5 J_th, burst clock 0.060 through the top gate in every slot, noise-free, 5 slots; slot 4; job B)

| state | |Z| at t_r = 42.864 | phase vs unshifted (deg) | |Z| at the five read ends | phase vs unshifted at the five read ends | umax | slowest wave (v_F) |
|---|---|---|---|---|---|---|
| drain -0.20 | 0.4396 | +5.40 | 0.439/0.440/0.398/0.273/0.179 | +5.4/+5.4/+5.8/+7.6/+9.7 | 0.325 | 1.184 |
| drain -0.10 | 0.4562 | +2.27 | 0.456/0.456/0.415/0.292/0.196 | +2.3/+2.3/+2.4/+3.1/+4.1 | 0.296 | 1.225 |
| drain +0.10 | 0.4611 | -1.38 | 0.461/0.461/0.420/0.297/0.200 | -1.4/-1.4/-1.5/-1.9/-2.7 | 0.293 | 1.262 |
| drain +0.20 | 0.4552 | -2.04 | 0.455/0.455/0.415/0.290/0.194 | -2.1/-2.0/-2.2/-2.9/-4.0 | 0.295 | 1.262 |
| drain +0.40 | 0.4358 | -1.94 | 0.436/0.436/0.395/0.269/0.172 | -2.0/-1.9/-2.0/-2.6/-4.2 | 0.287 | 1.262 |
| source -0.30 | 0.3724 | -25.60 | 0.372/0.372/0.336/0.246/0.171 | -25.9/-25.6/-28.3/-43.1/-61.5 | 0.356 | 1.135 |
| source -0.25 | 0.3950 | -22.85 | 0.395/0.395/0.358/0.264/0.185 | -23.1/-22.8/-25.1/-37.4/-52.5 | 0.350 | 1.160 |
| source -0.20 | 0.4157 | -19.41 | 0.416/0.416/0.378/0.278/0.197 | -19.6/-19.4/-21.2/-31.0/-43.0 | 0.340 | 1.184 |
| source -0.15 | 0.4336 | -15.32 | 0.434/0.434/0.395/0.289/0.204 | -15.5/-15.3/-16.7/-24.1/-33.0 | 0.328 | 1.205 |
| source -0.10 | 0.4478 | -10.65 | 0.448/0.448/0.408/0.297/0.207 | -10.7/-10.6/-11.6/-16.6/-22.4 | 0.315 | 1.225 |
| source -0.05 | 0.4575 | -5.50 | 0.458/0.457/0.417/0.300/0.206 | -5.6/-5.5/-6.0/-8.5/-11.4 | 0.302 | 1.244 |
| source +0.00 | 0.4623 | -0.00 | 0.462/0.462/0.422/0.299/0.202 | -0.0/-0.0/-0.0/-0.0/-0.0 | 0.288 | 1.262 |
| source +0.05 | 0.4617 | +5.73 | 0.461/0.462/0.421/0.293/0.194 | +5.7/+5.7/+6.2/+8.7/+11.7 | 0.285 | 1.262 |
| source +0.10 | 0.4557 | +11.49 | 0.455/0.456/0.415/0.284/0.184 | +11.5/+11.5/+12.5/+17.6/+23.4 | 0.284 | 1.262 |
| source +0.15 | 0.4447 | +17.11 | 0.444/0.445/0.405/0.272/0.171 | +17.1/+17.1/+18.7/+26.4/+35.2 | 0.282 | 1.262 |
| source +0.20 | 0.4293 | +22.43 | 0.429/0.429/0.390/0.257/0.157 | +22.4/+22.4/+24.6/+35.0/+46.7 | 0.278 | 1.262 |
| source +0.25 | 0.4106 | +27.29 | 0.411/0.411/0.373/0.241/0.142 | +27.2/+27.3/+30.1/+43.2/+57.9 | 0.272 | 1.262 |
| source +0.30 | 0.3898 | +31.59 | 0.390/0.390/0.354/0.223/0.127 | +31.4/+31.6/+35.0/+50.8/+69.1 | 0.265 | 1.262 |
| source +0.35 | 0.3681 | +35.24 | 0.369/0.368/0.333/0.206/0.112 | +34.9/+35.2/+39.3/+58.0/+80.0 | 0.256 | 1.262 |
| source +0.40 | 0.3467 | +38.23 | 0.347/0.347/0.313/0.187/0.099 | +38.0/+38.2/+42.9/+64.8/+90.0 | 0.246 | 1.262 |
| source +0.45 | 0.3261 | +40.63 | 0.326/0.326/0.294/0.170/0.088 | +40.4/+40.6/+45.8/+71.0/+98.9 | 0.235 | 1.262 |
| source +0.50 | 0.3067 | +42.49 | 0.307/0.307/0.276/0.155/0.078 | +42.3/+42.5/+48.2/+76.4/+107.0 | 0.225 | 1.262 |

## R7. The working point of D1 in numbers (from R6's rows s = -0.20 and +0.40; read end 42.864 of slot 4; job B; and D1's switched noise-free rows of job A)

- state s-0.20: |Z| 0.4157, phase -132.44 deg (against the clock's sin(w0 t)); y over the period ending at the read end: min -0.3749, max +0.4163; mean of h(L,t) - h_s(L) over it +0.04525 (the top-gate swing averages to 0 over a whole period inside the flat window); largest fluid speed 0.340 at x/L = 0.356, at t = 17.76 (17.76 units into slot 0; the window is on 0 ... 46.86).
- state s+0.40: |Z| 0.3467, phase -74.79 deg (against the clock's sin(w0 t)); y over the period ending at the read end: min -0.3642, max +0.3602; mean of h(L,t) - h_s(L) over it +0.01000 (the top-gate swing averages to 0 over a whole period inside the flat window); largest fluid speed 0.246 at x/L = 0.440, at t = 37.24 (37.24 units into slot 0; the window is on 0 ... 46.86).
- phase difference (s1 against s0) +57.64 deg; |Z1 - Z0| = 0.3725; |Z0| / |Z1| = 1.199.
- switched noise-free row of D1 (job A, G09 E6) arm A: largest fluid speed 0.341 at x/L = 0.356, t = 604.00 = 18.18 units into slot 10 (during the burst); per slot: 0.340/0.334/0.333/0.334/0.246/0.340/0.246/0.340/0.333/0.246/0.341/0.246/0.246/0.246/0.246/0.246/0.341.
- switched noise-free row of D1 (job A, G09 E6) arm B: largest fluid speed 0.341 at x/L = 0.356, t = 721.24 = 18.27 units into slot 12 (during the burst); per slot: 0.340/0.334/0.246/0.340/0.333/0.334/0.246/0.246/0.246/0.341/0.246/0.246/0.341/0.334/0.246/0.246/0.341.

## R3. Ports that feed cells (D1; output cells X_S, X_C: unshifted G1 at 0.5 J_th, no clock, own clamp noise at the row's level; links fed from the stored arm waves of job A, group D1_R3; job B)

Gains by the rule: g_D = 0.0600 / 0.3725 = 0.1611, g_P = 0.0600 / 0.8316 = 0.0721 (largest |Z_D|, |Z_P| of the counted slots of D1's noise-free tuning row at t_r = 42.864). Read ends of the output cells: 38.907, 42.907, 46.907, 50.907, 54.907.

Tuning (1 noise-free + 4 thermal rows, 64 slots): F_S / F_C / F_O at the five read ends: 8.26/6.24/5.93; 9.25/6.08/5.76; 10.63/5.98/5.64; 10.91/6.21/5.75; 10.93/6.24/5.63. Read ends chosen: SUM 4, CARRY 4, OR 0 (index 0 = -8). Margins there: m_S 0.2063, m_C 0.1028, m_O 0.0876; noise-free wrong S/C/O: 0/0/0.

| output | noise | rows x slots | wrong (output cell) | lowest right (cell) | spread (cell) | F (cell) = tuning margin / spread | wrong (port, same rows) | lowest right (port) | spread (port) | F (port) | umax output cells |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SUM | 1 x thermal | 20 x 16 = 320 | 0 | 0.68 | 0.0207 | 9.99 | 0 | 0.77 | 0.0154 | 12.08 | 0.315 |
| CARRY | 1 x thermal | 20 x 16 = 320 | 0 | 0.64 | 0.0141 | 7.28 | 0 | 0.75 | 0.0162 | 11.49 | 0.315 |
| OR | 1 x thermal | 20 x 16 = 320 | 0 | 0.61 | 0.0147 | 5.95 | 0 | 0.80 | 0.0162 | 11.48 | 0.315 |
| SUM | 2 x thermal | 10 x 16 = 160 | 0 | 0.51 | 0.0409 | 5.04 | 0 | 0.61 | 0.0335 | 5.56 | 0.323 |
| CARRY | 2 x thermal | 10 x 16 = 160 | 0 | 0.23 | 0.0293 | 3.51 | 0 | 0.61 | 0.0304 | 6.11 | 0.323 |
| OR | 2 x thermal | 10 x 16 = 160 | 0 | 0.30 | 0.0314 | 2.79 | 0 | 0.56 | 0.0304 | 6.10 | 0.323 |

## B3. The stack 10/2/2 with the repaired edge (D1's settings on my 10/2/2 cut, 325.0 nm, J = 0.5 x 0.1143968; job B; one code)

Tuning (8 thermal rows, 128 slots): t_r 42.864, m_S 0.1800, m_C 0.1800, m_O 0.1798, spreads 0.0156/0.0151/0.0151, F_S 11.55, F_C 11.92, F_O 11.88, wrong 0/0/0 of 128, umax 0.321, slowest wave s0/s1 1.063/1.127 v_F. Gate levels (parallel plates): 10/2/2 -21.8 / 43.6 mV (swing 65.4 mV; 0.1090 V per unit) against 5/5/5 -54.5 / 109.0 mV (swing 163.5 mV; 0.2725 V per unit).

| case | noise | rows x slots | wrong SUM | wrong CARRY | wrong OR | lowest right S/C/O | spread S/C/O | umax | margin under 0.429 |
|---|---|---|---|---|---|---|---|---|---|
| B3 10/2/2 | 1 x thermal | 20 x 16 = 320 | 0 | 0 | 0 | 0.72/0.80/0.78 | 0.0153/0.0151/0.0151 | 0.325 | 0.243 |
| B3 10/2/2 | 2 x thermal | 10 x 16 = 160 | 0 | 0 | 0 | 0.57/0.54/0.54 | 0.0326/0.0320/0.0321 | 0.333 | 0.225 |
