Model: Claude Opus 5.5

# Part VI, study3, round 3, second code (phase folder): report (final, 01:40)

Folder: phase\r3\ (REPORT3.md, R3.md with all tables, r3.json with 115 records,
NOTES3.md; job, result and read files in r3\runs\). Code: phase\code\ (new:
r3core.py, r3_rows.py, r3_mkcfg.py, r3_read.py, r3_A.py, r3_B.py, r3_links.py, r3_b1.py, r3_b2.py, r3_bmd.py, r3_final.py,
t_r3edge.py, t_r3chk.py, t_r3link.py; CHANGES.md section 4). The other role's folder was not opened.
Nothing is built: every number is a model result with ideal clamps, gate voltages and bias. "In-model" = Part V's second code
with the mass factor (CHANGES.md 1), G1 at 240 cells, viscous, J_th = 0.119222 (round 1), edge E6 unless said. Job A
(`r3\runs\cfg_A.json`, `arm_A.json`, read `read_A.json`) ran at m = 1751 (round 2's step); job B (`cfg_B.json`,
`arm_B.json`, `read_B.json`) at m = 1783 (needed by the 10/2/2 cell; dt 1.8 % smaller).

## Summary
1. The edge defect is real (my own test agrees with the orchestrator's). Repaired (E6), EH kept and reproduces round 2 to
   1e-15. The repair changes margins and F by <= 1 % at every grid point; it removes the edge kick in the fluid speed: G06
   0.408 -> 0.316 (now admissible), its slots 8 / 10 0.381 / 0.385 -> 0.295 / 0.302. The rule still chooses G09 (10.97; G10 10.93).
2. D1 counts (axes frozen): 0 wrong SUM, CARRY, OR of 1,024 slots at thermal and of 1,024 at twice thermal noise; at 3x
   1 SUM of 512; at 4x 2 SUM, 0 CARRY, 3 OR of 512. D2: 0 / 0 / 0 of 1,024 and 1,024; 3x 1 SUM; 4x 1 / 1 / 1 of 512.
   G01 (E6): 0 of 320 at thermal; 7 SUM, 3 CARRY, 7 OR of 160 at twice thermal.
3. D2 has the larger figure of merit in this code: F 13.2 / 13.3 / 13.2 against D1's 12.2 / 11.0 / 11.0 (SUM/CARRY/OR).
4. R3: output cells behind the ports (links fed from stored arm waves; checked against a direct coupled run to 0.8 %): 0 wrong
   SUM, CARRY, OR of 320 (thermal) and of 160 (twice thermal); F of the cells 10.0 / 7.3 / 6.0 against 12.1 / 11.5 / 11.5 of
   the ports in the same rows. The output cell's own noise costs CARRY and OR more than SUM.
5. R4: a 1 % longer arm B leaves 9.5 % of the SUM level for equal bits, still right without trim; the rule's trim d = +0.105
   (28.6 mV) sits at the edge of the range run; with it 0 wrong of 320 and of 160.
6. R5: slot x 0.5 / 0.75 / 1.5 all 0 wrong of 128; F (min) 10.2 / 12.5 / 12.0 against 11.0 at x = 1.
7. R6/R7: source gate -0.30 ... +0.50 turns the phase -25.6 ... +42.5 deg at D1's read end; D1's pair: 57.6 deg, |Z1 - Z0| 0.373.
8. B1: the largest usable steady shift a port-size wave makes in a following cell is 0.126, 2 to 5 x short of any S-gate swing.
9. B2: the cell length is the tight tolerance (0.6 % for a 10 % share); B3: 10/2/2 works (0 wrong of 320 / 160) at 65 mV swing
   but with its slowest wave only 1.06 v_F.

## The repair
- **The defect, confirmed (in-model test of the code; `code\t_r3edge.py`, `r3\runs\t_r3edge.json`).** Round 2's
  `R2Engine.prof_t` (levels -0.20 / +0.40, edge t_c = 54.0): at t - t_c = -3.5, -3, -2, -1, -0.001, 0, +1, +2, +3, +3.5 it
  gives -0.20, -0.20, -0.20, -0.20, -0.20, +0.10, +0.25, +0.35981, +0.40, +0.40; BRIEF5's E6 gives -0.20, -0.20, -0.15981,
  -0.05, +0.09984, +0.10, +0.25, +0.35981, +0.40, +0.40. The same on a falling edge. Round 2's function equals EH to 1.1e-16.
  I agree with the orchestrating session. (Also: round 1's p6core.TEngine.prof_t has the same slot-index form, so round 1's
  switched rows ran with EH as well; not repaired, round 1's record.)
- **The repair** (`code\r3core.py`, R3Engine; r2core.py unchanged): slot index floor((t - t_c + w/2)/S) + 1 with w/2 = 3.0
  (E6), 1.5 (E3), 0 (EH). New function = BRIEF5 formula for E6, E3 and EH to 0.0 at all ten offsets, both edges.
- **EH reproduces round 2:** bit for bit against round 2's engine (2 rows, one with noise, 105696 steps, max |dy| = 0;
  `r3\runs\t_r3chk.json`); the stored round-2 noise-free rows of G06 and G09, both arms, repeated with EH in job A: max |dZ|
  over 17 slots x 5 read ends 0.8e-15 ... 1.2e-15 (relative <= 2.6e-15), max d(slot umax) <= 2.0e-15.
- **What the repair changed in the grid** (round 2's tuning seeds; full old-against-new table in R3.md, R1): t_r unchanged at
  every point; m_S, m_C, spreads, F_S, F_C within 1 % (largest: G03 m_S +0.8 %, G06 m_S +0.7 %); 0 wrong of 128 at every
  point, old and new. Fluid speed of the thermal rows: G06 0.408 -> **0.316**, G07 0.301 -> 0.273, G09 0.367 -> 0.355, G03
  0.306 -> 0.293, the others within 0.003. **All ten points are now admissible.** The rule chooses **G09** (min(F_S, F_C)
  10.97), then G10 10.93, G04 9.14, G08 9.11; G06 has 8.16.
- **G06, arm A, noise-free, largest fluid speed per slot** (in-model; `arm_A.json`, R3.md): EH 0.301 0.295 0.295 0.296 0.214
  0.303 0.214 0.304 **0.381** 0.224 **0.385** 0.227 0.214 0.214 0.214 0.214 0.298; E6 0.301 0.295 0.295 0.295 0.215 0.302 0.215
  0.302 **0.295** 0.215 **0.302** 0.215 0.214 0.214 0.214 0.214 0.302. Slots 8 and 10 now equal the other bit-0 slots: the
  abrupt edge caused G06's inadmissible fluid speed (confirmed). Arm B with EH had 0.308 in slot 1; with E6 0.295.

## R0. Regression (`r3\runs\va_circ_CKTEST_K0a.json`, `K0b.json`, `code\va_regcmp.py`)
Before any round-3 change (00:01) and after the code changes (00:36), against Part V's stored `va\va_circ_CKTEST_straight.json`:
max |dZ| 9.0e-16 (rel 3.2e-15), max d umax 8.9e-16, 0 bad flags differing, 188861 steps in both. No file of Part V's code,
nor p6core.py or r2core.py, was changed.

## R1. Tuning rows of D1 and D2 (in-model; job A; 1 noise-free + 8 thermal rows per arm, 128 slots, noise 0.00384)
| design | t_r | m_S | m_C | m_O | spread S / C / O | F_S | F_C | F_O | wrong S/C/O of 128 | umax thermal | slowest s0/s1 (v_F) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 (= G09 with E6, round-2 tuning seeds) | 42.864 | 0.1861 | 0.1861 | 0.1858 | 0.0152 / 0.0170 / 0.0170 | 12.22 | 10.97 | 10.96 | 0/0/0 | 0.355 | 1.184 / 1.262 |
| D2 (new seeds 3010010+) | 38.864 | 0.1912 | 0.1914 | 0.1909 | 0.0145 / 0.0144 / 0.0144 | 13.18 | 13.26 | 13.23 | 0/0/0 | 0.365 | 1.215 / 1.234 |
Axes and thresholds: D1 th_S -4.45 deg, c_S 0.1861, th_C = th_O = 355.5 deg, c_C 0.0476, c_O -0.3246; D2 th_S 1.08 deg, c_S
0.1916, th_C = th_O = 1.0 deg, c_C -0.0510, c_O -0.4342 (`r3\runs\axes_r3.json`). The OR axis equals the CARRY axis for both.

## R2. Counts with fresh seeds (in-model; axes frozen from R1; SUM, CARRY, OR from the same rows; job A)
| design | noise | rows x slots | wrong SUM | wrong CARRY | wrong OR | lowest right S/C/O | spread S/C/O | umax | margin under 0.429 |
|---|---|---|---|---|---|---|---|---|---|
| D1 | 1 x (0.00384) | 64 x 16 = 1024 | 0 | 0 | 0 | 0.72/0.77/0.75 | 0.0157/0.0154/0.0154 | 0.357 | 0.167 |
| D1 | 2 x (0.00768) | 64 x 16 = 1024 | 0 | 0 | 0 | 0.44/0.47/0.44 | 0.0334/0.0302/0.0302 | 0.375 | 0.126 |
| D1 | 3 x (0.01152) | 32 x 16 = 512 | 1 | 0 | 0 | 0.20/0.24/0.11 | 0.0481/0.0509/0.0509 | 0.383 | 0.107 |
| D1 | 4 x (0.01536) | 32 x 16 = 512 | 2 | 0 | 3 | 0.01/0.24/0.09 | 0.0623/0.0634/0.0634 | 0.402 | 0.063 |
| D2 | 1 x | 64 x 16 = 1024 | 0 | 0 | 0 | 0.72/0.77/0.78 | 0.0153/0.0151/0.0151 | 0.367 | 0.146 |
| D2 | 2 x | 64 x 16 = 1024 | 0 | 0 | 0 | 0.36/0.49/0.47 | 0.0315/0.0311/0.0311 | 0.379 | 0.118 |
| D2 | 3 x | 32 x 16 = 512 | 1 | 0 | 0 | 0.17/0.24/0.37 | 0.0490/0.0445/0.0445 | 0.384 | 0.104 |
| D2 | 4 x | 32 x 16 = 512 | 1 | 1 | 1 | 0.19/0.26/0.18 | 0.0608/0.0641/0.0641 | 0.392 | 0.086 |
| G01 (E6) | 1 x | 20 x 16 = 320 | 0 | 0 | 0 | 0.16/0.32/0.07 | 0.0284/0.0299/0.0298 | 0.286 | 0.334 |
| G01 (E6) | 2 x | 10 x 16 = 160 | 7 | 3 | 7 | 0.01/0.08/0.01 | 0.0528/0.0645/0.0644 | 0.321 | 0.251 |
Wrong slots (row, slot, input pair, output): D1 3x: r216 s4 (1,0) SUM. D1 4x: r309 s5 (0,0) SUM; r314 s2 (0,1) SUM; r304 s1
(0,0) OR; r317 s1 (0,0) OR; r331 s16 (0,0) OR. D2 3x: r230 s3 (0,0) SUM. D2 4x: r313 s10 (0,1) SUM; r302 s7 (0,1) CARRY;
r304 s3 (0,0) OR. G01 2x: listed in R3.md (17 decisions in 10 rows). Row r uses seeds base + 10 r (arm A) and + 1 (arm B);
bases in NOTES3.md. Inferred: both designs start to fail near 3 x thermal noise (spread about a quarter of the margin);
at 4 x the fluid speed of D1 reaches 0.402, above the 0.386 admissibility line, D2 0.392.

## R3. Ports that feed cells (D1; in-model; job B; `code\r3_links.py`, `r3\runs\links_R3.json`)
- Method: the arms are not acted on by the output cells, so the arm rows ran first (job A, group D1_R3, own seeds 3400000+),
  their drain waves were stored every 32 steps (0.037 units, 109 per carrier period), and the output cells' clamps were fed
  by BRIEF5's link formula from those waves (linear interpolation; y = 0 before t = 0). Output cells: unshifted G1, 0.5
  J_th, no clock, own clamp noise at the row's noise level (seeds 3450000 + 10 r, + 1). Gains: g_D = 0.0600 / 0.3725 =
  0.1611, g_P = 0.0600 / 0.8316 = 0.0721. Read ends 38.907 ... 54.907 (t_r + T_c + {-8 ... +8}).
- **Check against a direct coupled run** (`code\t_r3link.py`, `r3\runs\t_r3link.json`): the round-1 engine's one-way link
  (p6core.TEngine; arm with static level -0.20, clamp clock 0.06 in the window, gain 1, delay 1 period) against my
  stored-wave route: output-cell phasors agree to 0.76 % of the largest (|Z| within 0.06 %, phase within 0.44 deg); the two
  engines' arm phasors differ by 0.18 %. (Not a check with switching arms or the top-gate clock: TEngine has neither.)
- Tuning (1 noise-free + 4 thermal rows): each output took its own read end: SUM +8 (index 4), CARRY +8, OR -8; margins
  0.2063 / 0.1028 / 0.0876; noise-free row right in every slot.

| output | noise | slots | wrong (cell) | lowest right (cell) | spread (cell) | F (cell) | wrong (port, same rows) | lowest right (port) | spread (port) | F (port) | umax cells |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SUM | 1 x | 320 | 0 | 0.68 | 0.0207 | 9.99 | 0 | 0.77 | 0.0154 | 12.08 | 0.315 |
| CARRY | 1 x | 320 | 0 | 0.64 | 0.0141 | 7.28 | 0 | 0.75 | 0.0162 | 11.49 | 0.315 |
| OR | 1 x | 320 | 0 | 0.61 | 0.0147 | 5.95 | 0 | 0.80 | 0.0162 | 11.48 | 0.315 |
| SUM | 2 x | 160 | 0 | 0.51 | 0.0409 | 5.04 | 0 | 0.61 | 0.0335 | 5.56 | 0.323 |
| CARRY | 2 x | 160 | 0 | 0.23 | 0.0293 | 3.51 | 0 | 0.61 | 0.0304 | 6.11 | 0.323 |
| OR | 2 x | 160 | 0 | 0.30 | 0.0314 | 2.79 | 0 | 0.56 | 0.0304 | 6.10 | 0.323 |
(F = margin / spread of these test rows; the cells' margins are from their tuning rows, the ports' from D1's.) Inferred: the
output cell keeps the decisions right but lowers F, most for CARRY and OR, whose margin in the cell (0.10 / 0.09) is about
half of the SUM margin (0.21) while the cell adds its own clamp noise.

## R4. Unequal arms (D1; arm B every stretch 1 % longer, 137.417 / 86.143 / 137.417 nm; in-model)
- (a) Noise-free pair, no trim (job A, read end 42.864): largest |Z_D| of the equal-bit slots 0.0355 = 9.5 % of the mean SUM
  level 0.3724; every slot right with the matched pair's frozen axes (lowest right level 0.84 for S, C, O); axes anew m_S
  0.1579, m_C 0.1802, m_O 0.1801 (matched 0.1861 / 0.1861 / 0.1858).
- (b) Scan of d (job A, steps of 0.01 from -0.04 to +0.10): min(m_S, m_C) rises monotonically to 0.1753 at the end (+0.10).
  Refinement by 0.005 around it (job B): 0.1746 (+0.095), 0.1753 (+0.100), **0.1754 (+0.105)**: best d = **+0.105 = 28.6 mV**
  on a 5-nm gate (parallel plates, 0.2725 V per unit), again at the edge of what was run, so the rule's optimum may lie a
  little further out. The equal-bit residue is smallest near d = +0.05 ... +0.06 (0.019, 5 % of the SUM level), and is
  0.038 at +0.105: the rule trims for the balance of m_S and m_C, not for the residue (inferred).
- (c) At d = +0.105 (job B, seeds 3501010+): tuning t_r 46.864, m_S 0.1739, m_C 0.1629, m_O 0.1649, F 11.12 / 11.13 / 11.22,
  0 / 0 / 0 wrong of 128. Test: **0 SUM, 0 CARRY, 0 OR wrong of 320** (thermal; lowest right 0.78 / 0.74 / 0.72; umax 0.357)
  and **0, 0, 0 of 160** (twice thermal; 0.48 / 0.72 / 0.58; umax 0.367).

## R5. The slot (D1; 1 noise-free + 8 thermal rows per arm, 128 slots, 0.00384; in-model, job B)
| x | slot (units) | t_r | m_S | m_C | m_O | F_S | F_C | F_O | wrong S/C/O of 128 | umax |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 29.29 | 21.432 | 0.1665 | 0.1696 | 0.1659 | 10.74 | 10.23 | 9.99 | 0/0/0 | 0.356 |
| 0.75 | 43.94 | 32.148 | 0.1841 | 0.1841 | 0.1838 | 12.77 | 12.53 | 12.51 | 0/0/0 | 0.354 |
| 1 (D1, job A) | 58.58 | 42.864 | 0.1861 | 0.1861 | 0.1858 | 12.22 | 10.97 | 10.96 | 0/0/0 | 0.355 |
| 1.5 | 87.87 | 58.296 | 0.1855 | 0.1856 | 0.1852 | 12.04 | 12.68 | 12.66 | 0/0/0 | 0.357 |
Inferred: the half slot (7.2 ps, about 7 carrier periods of window) costs 10 % of the margin; from x = 0.75 on the margin is
saturated. The F differences between 0.75, 1 and 1.5 (11.0 to 12.5) are within the scatter of an rms from 128 slots (about 6
%, inferred) plus different noise rows; x = 1.5 is the only one whose best read end is the earliest.

## R6. The control curve at D1's working point (in-model, job B; single cells, 0.5 J_th, burst clock 0.060 on the top gate, noise-free, slot 4)
| source-side level s | -0.30 | -0.25 | -0.20 | -0.15 | -0.10 | -0.05 | 0 | +0.05 | +0.10 | +0.15 | +0.20 | +0.25 | +0.30 | +0.35 | +0.40 | +0.45 | +0.50 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| abs Z at t_r 42.864 | 0.372 | 0.395 | 0.416 | 0.434 | 0.448 | 0.458 | 0.462 | 0.462 | 0.456 | 0.445 | 0.429 | 0.411 | 0.390 | 0.368 | 0.347 | 0.326 | 0.307 |
| phase vs s = 0 (deg) | -25.6 | -22.9 | -19.4 | -15.3 | -10.7 | -5.5 | 0 | +5.7 | +11.5 | +17.1 | +22.4 | +27.3 | +31.6 | +35.2 | +38.2 | +40.6 | +42.5 |
| umax | 0.356 | 0.350 | 0.340 | 0.328 | 0.315 | 0.302 | 0.288 | 0.285 | 0.284 | 0.282 | 0.278 | 0.272 | 0.265 | 0.256 | 0.246 | 0.235 | 0.225 |
| slowest wave (v_F) | 1.135 | 1.160 | 1.184 | 1.205 | 1.225 | 1.244 | 1.262 | 1.262 | ... | | | | | | | | 1.262 |
Drain-side level (source gate 0): -0.20 0.440, +5.4 deg; -0.10 0.456, +2.3 deg; +0.10 0.461, -1.4 deg; +0.20 0.455, -2.0 deg;
+0.40 0.436, -1.9 deg. All five read ends: R3.md. Inferred: the phase turns smoothly, nearly linearly from -0.20 to +0.20
(about 1.05 deg per 0.01) and saturates above +0.40; |Z| peaks at s = 0 ... +0.05; the drain-side gate does little.

## R7. The working point of D1 in numbers (in-model; job B rows s = -0.20 and +0.40, slot 4, read end 42.864; job A switched rows)
- s0 = -0.20: |Z| 0.4157, phase -132.4 deg against the clock's sin(w0 t); y over the period ending at the read end -0.375
  ... +0.416; mean of h(L,t) - h_s(L) over it +0.0453; largest fluid speed 0.340 at x/L = 0.356 (inside the source-side S
  stretch, near its end at 0.381), 17.8 units into the slot, during the burst.
- s1 = +0.40: |Z| 0.3467, phase -74.8 deg; y -0.364 ... +0.360; mean +0.0100; largest fluid speed 0.246 at x/L = 0.440, 37.2
  units into the slot, during the burst.
- Phase difference +57.6 deg; |Z1 - Z0| = 0.3725 (= the largest |Z_D| of the switched noise-free pair, 0.3725).
- Switched noise-free rows of D1 (E6): largest fluid speed 0.341 (arm A slot 10, arm B slot 12), at x/L = 0.356, 18.2 units into
  the slot: during the burst, not at a switching edge (the edges are at 51-57). Per slot it takes 0.246 (bit 1) or 0.333-0.341
  (bit 0).

## B1. What a port wave can make as a steady level in a following cell (in-model, one code; `r3\runs\b1.json`; table in R3.md)
- Detector cell (unshifted G1, no clock) with a continuous wave at the carrier on its clamp, 400 units, averages over the last
  8 periods (the 8 before agree to all printed digits). Steady drain shift h(L) - 1, for amplitudes 0.02 / 0.05 / 0.10 / 0.20
  / 0.40: at 0 J_th 0.003 / 0.016 / 0.049 / 0.115 / 0.244; at 0.3 J_th 0.005 / 0.026 / 0.064 / 0.126 / 0.256; at 0.5 J_th
  0.009 / 0.035 / 0.069 / 0.126 / 0.254; at 0.7 J_th 0.015 / 0.039 / 0.065 / 0.111 / 0.231. Not usable (fluid speed > 0.429):
  every 0.40 case, and 0.20 at 0.5 and 0.7 J_th.
- Largest usable steady shift 0.126 (0.3 J_th, 0.20; drain value; the drain-side S stretch mean is 0.111). Against the swing
  an S gate needs: D1 0.60 -> 21 % (5 x short), D2 0.45 -> 28 % (4 x), 0.20 -> 63 % (2 x) (arithmetic).
- Scale (arithmetic): m* = hbar sqrt(pi n0) / v_F = 1.0546e-34 x sqrt(pi x 1e16) / 1.0001e6 = 1.869e-32 kg; m* u0^2 / e =
  1.869e-32 x (2.3312e6)^2 / 1.602e-19 = 0.634 V per unit. Largest usable (iii) K (h - h_ref) at the drain 0.0457 = 29 mV,
  against S-gate swings of 164 mV (D1, 5/5/5) / 65 mV (10/2/2), 123 / 49 mV (D2), 55 / 22 mV (swing 0.20).
- In two sentences (inferred): a wave of the size a link without gain can deliver makes at most a fifth to a half of the
  steady shift an S gate needs, and the strongest waves break the fluid-speed ceiling first. The rest would have to come from
  a stage with gain at DC (a rectifier followed by an amplifier, or a gate driven by an external circuit), which is outside
  this model.

## B2. Tolerances of D1, linear (in-model, one code; `r3\runs\b2.json`, `code\r3_b2.py`; T = top-gate clock -> y at the carrier)
| error in one arm | T at s0: dB, deg | T at s1: dB, deg | left for (0,0) / (1,1), share of the SUM level | allowed for a share under 10 % |
|---|---|---|---|---|
| (i) source-side level +0.02 | +0.25, +3.02 | -0.25, +0.31 | 0.070 / 0.018 | 0.029 in level (7.8 mV, 5 nm) |
| (ii) drain-side level +0.02 | -0.05, -0.40 | +0.01, -0.30 | 0.011 / 0.003 | 0.18 in level (50 mV; far outside the linear step) |
| (iii) bias current +2 % | +0.15, -0.95 | +0.07, +0.23 | 0.028 / 0.005 | 7.1 % |
| (iv) cell 1 % longer | -0.85, -6.46 | +0.43, -5.00 | 0.165 / 0.063 | 0.61 % |
| (v) source-side S stretch 1 % longer | -0.37, -2.88 | +0.18, -1.78 | 0.075 / 0.023 | 1.34 % |
Nominal |T| 11.28 at -124.3 deg (s0) and 5.94 at -64.6 deg (s1); SUM level 9.74 per unit clock. The allowed error is a linear
scaling (arithmetic). Inferred: the cell length is the tight tolerance (0.6 %, about 2 nm of 357 nm), mostly through the
source-side S stretch; the bias matters little (one current feeds both arms anyway). The time-domain R4 shows the 1 % longer
cell at 9.5 % residue (linear 16.5 % for (0,0)): compression shrinks it (inferred).

## B3. The stack 10/2/2 with the repaired edge (in-model, one code; job B; my 10/2/2 cut, 325.0 nm, J = 0.5 x 0.1143968)
- Tuning (8 thermal rows, 128 slots): t_r 42.864, m_S 0.1800, m_C 0.1800, m_O 0.1798, spreads 0.0156 / 0.0151 / 0.0151, F 11.55
  / 11.92 / 11.88, 0 / 0 / 0 wrong of 128 (round 2 with EH: F 11.44 / 10.89).
- Test: **0 SUM, 0 CARRY, 0 OR wrong of 320** (thermal; lowest right 0.72 / 0.80 / 0.78; umax 0.325, margin 0.243) and **0, 0, 0
  of 160** (twice thermal; 0.57 / 0.54 / 0.54; umax 0.333).
- Slowest wave against the drift 1.063 v_F (s0) / 1.127 v_F (s1) against 1.184 / 1.262 on 5/5/5. Gate levels (parallel
  plates): -21.8 / +43.6 mV, swing 65.4 mV (0.1090 V per unit) against -54.5 / +109.0 mV, swing 163.5 mV on 5/5/5.
- Inferred: the same adder at 2.5 x less S-gate voltage and a lower fluid speed, but its slowest wave is within 6 % of the
  Fermi velocity, where the local wave model is close to not credible (BRIEF3 rule 14).

## One line on a better design found by the way (not run, BRIEF5 rule 2)
D2 has a higher F than D1 in this code (13.2 against 11.0); R5 suggests a slot of 0.75 S costs nothing. Nothing else.

## What I did not do or could not check
- The R3 link route was checked against a direct coupled run only for a static arm with the clock at the clamp (the round-1
  engine has no top-gate clock and the old edge); not for switching arms.
- R3's output cells carry noise at the row's level (1 x or 2 x thermal); BRIEF5 says "their own thermal clamp noise", which
  could also be read as always 1 x. I chose the row's level.
- R4: the rule's best trim lies at the edge of both scans (+0.10, then +0.105); I did not extend the scan beyond +0.105.
  Job B (refinement and (c)) ran at m = 1783, the coarse scan at m = 1751; at d = +0.100 the two give min(m_S, m_C) 0.1753
  both (same to 4 digits).
- Job B (R3 cells, R4 (c), R5, R6, B3) ran at m = 1783, job A at 1751; the D1 axes used in R3 for the ports come from job A.
- The GPU was checked against the CPU in round 2 (1.3e-14), not again in round 3; R3Engine with EH reproduces round 2's GPU
  rows to 1e-15.
- B1's "usable" uses the fluid speed of the whole run, including the onset of the wave; B2 is linear only; (ii)'s allowed error
  is an extrapolation far outside the step used.
- E3 is in the code and tested (level function) but no task of mine ran it.
- BRIEF3 rule 14 holds for every number (Galilean drift law of the released solver; threshold at 353 K open; 10/2/2's slowest
  wave near the Fermi velocity). S-gate voltages are by the parallel-plate rule (Part V's field work found about twice that on
  2/2/2).

## Processes
All started by me (each PID is the venv launcher with one python child): 19200 (R0 before), 7544 (job A first start; stopped
by me at 00:11 during set-up, with its child 18060; no result), 11560 (job A), 5108 (B2), 18096 (B1), 8228 (R3 link check),
13140 (R0 after), 11360 (job B); foreground: t_r3edge.py, t_r3chk.py, r3_mkcfg.py, r3_links.py, r3_A.py, r3_B.py, r3_bmd.py,
r3_final.py, va_regcmp.py. All have ended; no python process was running at 01:31 (checked by command line).
