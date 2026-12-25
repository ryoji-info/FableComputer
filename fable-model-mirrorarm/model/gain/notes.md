# Lane D, notes (subagent "gain", Claude Opus 5.6)

Started 23 December 2026, PC clock 16:27 (first file listing). Processor only. Own folder: part7\model\gain.

## Read before starting
PLAN.md, plan_values.json, result_schema.md; contact\RESULT.md; third.py, third_fast.py, third_swing.py, held_swing.py, lin_swing.py, lin_cell.py, noise_fdt.py (head);
Part V: MODEL.md, source_end\README.md, ends.md, tables.md, cell_third.py, part5.md Sections 2 to 5, 8, 10, Appendix A;
Part VI: Sections 2 to 5, 6.6 to 6.11, 7, 8, Appendix A and Tables B9, B10; part6-ideas\mirror_cell.py and check_physics\findings.md.
Not opened: first, second, recount folders, mirror, physics.

## How the pump of Part V enters (MODEL.md, section 3 and 4)
h_ref = 1 + p P(x) E(t) sin(2 w0 t), P = +1 over the source-side S stretch, -1 over the drain-side one, 10-nm edges; K stays; the clamp at x = 0 follows it.
That is the plan's form P with two electrodes (S1: +p, S2: -p) at 2 THz. Form V differs only at the edges of the gates, where K steps (h_s = 1 everywhere): the
potential m K dh_ref is smooth in form V and has a step of 11 % (2/2/2) or 19 % (5/5/5) of its local value at b0 and b1 in form P.

## Reading taken where the plan is open
- Form V for an S gate: "C_e/C_all = 1/2 over its own stretch, 0 elsewhere" together with W_e(x) with 10-nm edges. Taken: the potential m K dh_ref = A (m K)_S1 W_e(x), so W_e alone
  cuts the gate off (no second jump at the end of the stretch).

## By hand, before any run (perturbation theory of the uniform lossless cell, to be tested by the runs)
Odd wave a_o sin(k x), even wave a_e cos(2 k x), k = pi/2L. From H = int [h u^2/2 + K (h-h_ref)^2/2]: growth of the odd wave = (3/8) w0 A_e, A_e = size of the free even wave at 2 w0.
Needed A_e = (8/3) (decay rate of the odd wave)/w0 = 0.33 of the rest density with the decay 0.19 per unit (tau 0.85 ps); its fluid speed is s A_e = 0.20 (5/5/5), 0.16 (2/2/2).
Pump at resonance: A_e = p 1.185 w_e/(2 decay_e) = about 7 p, so p about 0.045 in the mirrored cell against 0.146 in Part V's.
D3(b): an even clock at w0 makes the resonant even wave at 2 w0 only if it has a part that is even about the middle of each half as well as one that is odd about it:
the square of cos(pi x/L) has no part cos(pi x/L). So Si in antiphase to So (shape of the even wave) should make NO resonant second harmonic in a cell with equal S stretches; Si alone should.
Estimate for the product: A_e(2 w0) = (3/32) w0 A1 A2/decay_e = 0.57 A1 A2, needs A1 A2 = 0.57 where A1 + A2 < 1 (density above zero). So D3(b) looks out of reach, but higher orders are not in this.
D3(c) idea: the 1-THz clock used directly as the pump of a cell twice as long whose odd wave is at 0.5 THz (bits at 0.5 THz). Needed A_e = (8/3) 0.159/0.777 = 0.55: high.
D3(c) idea: a clocked mirrored cell as a doubler: its two ends joined give 2 THz only.

## 23 December, first runs (PC clock at the time of writing: see the line below)

D0, passed: Table B9 at 105 cells (d0_b9_m5.json) and Part V's onset (d0_onset_m5.json): both 0.14615, pressure 0.14586, density 0.14356; form V: both 0.14648, density 0.14392.

CORRECTION of the hand estimate at the top of this file. "Growth of the odd wave = (3/8) w0 A_e" is WRONG for this cell. It keeps only the 1-THz and the 2-THz wave.
- t3_free_even.py (uniform cell, no losses, no pump, known answer): the reverse process (odd wave makes the even wave) is 0.977 of theory at A1 = 0.01, so the coupling in cell.py is right.
  But a small odd wave on a free even wave of 0.01, 0.02, 0.04 does NOT grow (rates -0.001 to -0.002 per time unit where the estimate says +0.006, +0.011, +0.023), at 126 and 252 cells.
- Reason: the resonances are nearly equally spaced (1.007, 2.027, 3.13, 4.25), so the 2-THz wave also lifts 1 THz to 3 THz, 5 THz ... All these steps are resonant together.
  For waves running one way: d_t + (v d)_x = -g d + nu d_xx for a small disturbance d, and the integral of |d| can only shrink, whatever the pump v(x) is.
  So a closed, nearly uniform cell cannot give the odd wave gain by an even wave of any size (in this approximation). Bound: rate <= -1/(2 tau) = -0.588 per period at 0.85 ps.

INVALID, do not use: the first scan d2_onset_m3.json. The odd seed of 1e-6 falls below rounding (about 1e-16) inside the fit window. At 0.40 ps this is so for every row: the three "onsets"
it printed for 2/2/2 at 0.40 ps (0.0671, 0.1182, 0.0853) are fits to rounding noise, not onsets. At 0.85 ps the rates are roughly right (-0.69 to -0.80) but scatter by up to 0.05.
To be run again with a rescaled odd part.

Not usable: t2_modal.py (first version of an independent modal solver). It agrees with cell.py without pump (-0.7732 both) but is unstable with the pump (phase wanders, wave about 1e-2). It neither
confirms nor refutes cell.py. To be repaired (filter for the highest modes) or replaced.
Written at 2026-12-23 16:50:46

modalmap.py (linear Floquet model with 5 odd modes) thrown away: growth of +25 per period in some cells, an artefact of the cut-off of the small scales. Not used for any number.
Searches started 17:00:28: search_d2.json (2 THz pump) and search_d3b.json (even 1-THz clock alone), 0.85 ps, 28 generations of 240 rows each.

## Second sitting (new subagent "gain", Claude Opus 5.6), PC clock 2026-12-23 18:11:45

Read: PLAN.md with its second part, plan_values.json, result_schema.md, these notes, REPORT.md, all programs and data files of the first sitting in this folder.
State found:
- D0 done (d0_b9_m5, d0_onset_m5, d0_free, d0_mirror). d1_contact_m3.json is COMPLETE: 17 cases x 14 pump values = 238 rows, all there (the sitting was cut off after the file was written, before the text output was used).
- search_d2.json and search_d3b.json: 28 generations x 240 rows each, complete. Best rates: 2-THz pump -0.116 (5/5/5, lengths 144/148/183, speed 0.307), others -0.18 to -0.30; even 1-THz clock -0.23 (not settled, spread 0.36), settled ones -0.37 to -0.46.
- d3a_wave.py was written but there is no result file: D3(a) has not been run. No run of candidate.py either.
- No list of hashes of the first sitting exists. Its files are not changed by me; hashes as found are written to sitting2_found.sha256.
Plan of this sitting: (1) quarter cell with the same settings (power iteration, 63/126 cells); (2) mirrored cell with a point contact at x = 0 of R ohm um, R = 0 = two of Part V's cells; (3) R upward, then the shunts of the plan;
why; then D3(a), D3(b), searches with static levels, D4.

18:20. New programs of the second sitting: mid.py (class Pair: two quarter cells of cell.py that meet at a node at x = 0, tied to the lead by Rm ohm um), s1_hold.py (tests 1 to 3), half.py (second, separately written
program: right half only, even state nonlinear + odd wave linearised exactly, velocity form, energy budget of the odd wave), s2_half_test.py. The first sitting's REPORT.md is kept as REPORT_first_sitting.md.
First numbers (63 cells per half, power iteration): quarter cell onset 0.1451 (both), 0.1445 (density), 0.1449 (pressure) on 2/2/2; 0.1151 / 0.1147 / 0.1151 on 5/5/5 with the main lengths.
Two halves with Rm = 0: onset 0.1451 and 0.1151, the same. Rm = 5: 0.1377 and 0.1104; Rm = 10 on 5/5/5: 0.1075. So a small resistance LOWERS the onset at first.
half.py at 42 cells: hold 0: -0.4160 at p 0.08, -0.0329 at 0.14 (cell.py -0.416, -0.033); closed cell -0.7265 at p 0.02 (cell.py -0.728).
Energy budget of the odd wave at the onset of Part V's cell (2/2/2, p about 0.145): the flow through the middle +0.66 per period, pump work in the bulk +0.43, losses -1.10.

18:42. Tests 1 to 3 (s1_hold.py, 63 cells per half): onset lost between 35 and 57 ohm um at the middle (both stacks), log files s1_hold_222.log (complete), s1_hold_555.log (stopped by me after 200 ohm um; json holds what ran).
half.py: first version (now half_u.py) had the momentum equation in the velocity form. In closed cells with a strong pump the even wave has a steep front; there that form gave other rates (-0.57 to -0.69 against -0.78 of cell.py).
Second version in the form of the plan (conservative): first with the density at the face x = 0 extrapolated from two cells: wrong by up to 0.8 per period at steep fronts; with the mean of the two cells beside x = 0
(what cell.py does) it gives cell.py's rates: 2/2/2 p 0.08: -0.7759 and -0.7759; 5/5/5 p 0.12: -0.7006 and -0.7008; the same on 42, 63 cells and with smoothing 0.1, 0.2, 0.4. So the rates in closed cells are sound.
search3 runs started before 18:42 used the velocity form: not used (log overwritten).

18:58. Runs since 18:42 (all with the conservative half.py, 0.85 ps unless said):
- s5_holdscan (63 cells, fine scan of the resistance R at the middle, with the energy budget of the odd wave): 2/2/2: onset 0.1450 (R 0), lowest 0.1298 (15 ohm um), 0.1834 (40), none at 45 and above (best -0.104 at 45, -0.303 at 57.2).
  5/5/5: 0.1151 (0), lowest 0.1061 (15), 0.1680 (50, speed 0.23), none at 57.2 (best -0.097). Side contacts c220 and c50, plan and real momentum rule: none (-0.72 to -0.81). 0.40 ps, 2/2/2: 0.2474 (5), none at 45.
  At the onset the flow through the middle gives +0.62 to +0.88 per period, the pump work in the bulk +0.32 to +0.8, the losses -0.96 to -1.4.
- s7_side (42 cells): a STRONG side contact at the middle (l_c 20 and 50 nm, 170 to 5.7 ohm um) with Part V's pump: no growth in any of 32 x 7 rows, although its resistance is far below 40 ohm um.
  Best -0.045 (5/5/5, 50 nm, 5.7 ohm um, plan rule, p 0.30); with the 'real' momentum rule always worse than without pump. So not the resistance alone decides, but what the entering and leaving fluid does with its motion.
- s8_mom, s9_mom2: momentum rule u_s = (a in, b out) x u for a short strong side contact: only a rule in which the entering fluid brings momentum helps (best -0.14); none has an onset.
- s11_head (42 cells): the quarter cell with the source end holding phi/m + a u^2/2 (entering) and + b u^2/2 (leaving): (0,0) = Part V's end, onset 0.1440 (2/2/2), 0.1146 (5/5/5); (0.25,0.25): 0.1753, 0.1399;
  (0.5,0.5): 0.2404, 0.1884; (1,1) and (1,0): NO onset up to p 0.40 (best about -0.60). The end's work on the odd wave is zero with (1,1), as the energy budget says it must be.
  So Part V's onset exists only because its ideal source end keeps the DENSITY fixed also while fluid runs through it at 2 THz. The energy comes out of the held end. NOT YET TESTED: the head option of half.py is new (18:54). Test it
  (derivative of the even state) and repeat it with cell.py before it is quoted.
- s10_disp: closed cells with the third resonance moved off by levels (f3/f1 from 2.6 to 3.8), 720 rows on two grids: no growth, best -0.53.
- search3 p2_085, generation 20: best so far -0.33 (5/5/5, c220, plan rule), -0.36 (free stack, no contact).

18:59. search3 p2_085 stopped by me after generation 25 (its file is complete to that generation) to free a place for D3(b). It can go on with start=search3_p2_085.json.

19:12. D3(b) on the plan's cells (s13_d3b.py, .log, .json; complete 19:06): even 1-THz clock on T, So+Si-, Si, So, TC+TO-, TC; two stacks, lengths x 0.80 to 1.20, contacts none / c50 / c220, 0.85 and 0.40 ps, A 0.05 to 0.60:
4,608 rows, each on 42 and 63 cells per half. NO row grows on both grids, at any speed. The clock makes the odd wave decay faster (5/5/5, So+Si-, A 0.45: -1.42 per period against -0.76 without clock).
The second harmonic stays small: density at 2 THz at x = 0 0.06 at A 0.45 with 0.59 at 1 THz (a direct 2-THz pump of p 0.05 makes 0.24). Reason as in the hand estimate: the clock's wave has the shape cos(pi x/L), its square drives
cos(2 pi x/L), which is the 4-THz resonance, not the 2-THz one. The 72 best rows again on 63 and 84 cells with both programs: equal within 0.02.
Head option of half.py: tested against cell.py (s12_headcheck, 42 and 84 cells). First version of the option had a wrong mirror value in the smoothing at the node (rates too low by 0.01 at p 0.14, 0.09 at p 0.28); fixed 19:07;
now equal within 0.005 for p up to 0.20 (0.08 at p 0.28 with steep fronts). Result unchanged: no onset with the head held, (1,1) or (1,0), in both programs.
Two-wave theory from the linear wave shapes (s15_couple.py, 5,437 closed cells with f2 = 2 f1, 0.85 ps): an even wave with a density swing of 0.35 of the rest density would be needed in a uniform cell (but there the equal spacing of the
resonances undoes the gain), of 0.48 or more in cells whose third and fourth resonance are off by 0.4 and 0.3 THz, at a speed of 0.22 to 0.24. So an onset in a closed cell is not excluded in principle, but it needs a wave of half the rest density.

19:15. D3(a) (d3a_wave.py 3, complete 19:10, SHA-256 of d3a_wave_m3.json 0F37BC1F...): strong odd clock on TR/TL, weak odd input on SoR/SoL. Largest differential gain inside the ceiling, best phase of the input: 1.19 (5/5/5), 1.20 (2/2/2) at 0.85 ps,
1.07 at 0.40 ps, at lengths x 0.80 (cell above resonance), clock 0.10; at the worst phase 0.82, 0.92. At the plan's lengths the clock LOWERS the response (0.81 and 0.60 at clock 0.05; 0.61 and 0.34 at 0.15). No fold: every row settles.
Hand rule (area): the best a bunching without gain can do is 4/pi = 1.27 of the passive response. The runs stay below it. Finer scan with contacts running (s18).
Drift (s17_drift_head.py 3): quarter cell with steady drift J. Density kept at the source: -0.759 per period at J 0, zero at J about 0.12 (0.28 of the Fermi velocity: Part VI's threshold), +0.65 at 0.25 (5/5/5).
HEAD kept: -0.759, -0.765, -0.770, -0.787, -0.825, -0.899 at J 0 to 0.25: NO drift gain at all. 2/2/2 the same. With 20 ohm um: density kept -1.57 to +0.07; head kept -1.57 to -1.45. The rows at 57.2 ohm um are not usable (wave under
rounding in the fit window). So the drift gain of Part VI lives on the same assumption as Part V's pump gain: a source end that keeps the density although fluid runs through it.
Energy view (by hand): an end at a fixed potential delivers the power q phi_lead. The density-keeping end puts q (phi_lead + u^2/2) into the sheet: the kinetic energy comes from nowhere. That extra power is the gain.
Contact test (RESULT.md): 57.2 ohm um is the limit of any metal contact at this density, zero temperature.

19:36. D3(a) wide scan (s18): largest differential gain inside the ceiling 1.47 (5/5/5, lengths x 0.64, clock 0.25, speed 0.42) and 1.49 (2/2/2, x 0.60, clock 0.35). The response there is 0.6 to 0.7 per unit input, against 3.2 and 2.8 of the
same cell in tune without clock. No clock raises the response of a tuned cell. No fold.
Ideal pumped candidate in one slot (cand.py 3, cand_m3.log): middle keeps the density through 20 ohm um, 2/2/2, p 0.14: input 0.01 odd on SoR/SoL gives |Z| 0.166 at the best phase, 0.036 at the worst (0.028 without pump), opposite inputs give opposite
outputs (sum/difference below 1e-4), speed 0.31. 5/5/5, p 0.11: 0.152, speed 0.33. Above p 0.15 (2/2/2) and 0.12 (5/5/5) the speed passes the design limit; from p 0.19 (0.15) on rows die.
First noise test (s19_noise.py): FAILED its own test at rest (0.01455 against 0.00823): the read was the density at the wall, which contains the random stress of the last cells (plan, part A). To be done again with the plan's wall read
and without random stress within 15 nm of x = 0.
NEW: search3 p1_085 (even 1-THz clock alone, levels free, two grids): with the middle kept at the density through 15 ohm um it finds GROWTH inside the design limit: +0.19 (5/5/5), +0.35 (2/2/2), +0.20 (free stack) at generation 30.
The odd wave changes sign from one clock period to the next (lock 180 degrees): it is a wave at 0.5 THz. The cells have their odd resonance at 0.49 to 0.53 and the even one at 1.00 to 1.07 THz, half length 550 to 760 nm.
So the clock is the pump of a bit wave at half its frequency: Part V's cell, twice as long. Checked on 42 and 63 cells with both programs: +0.26/+0.27, +0.41/+0.40, +0.27/+0.27 and +0.24/+0.24, +0.41/+0.40, +0.21/+0.21.
Closed cells in the same search: -0.47 to -0.49; c220 with the plan's rule -0.12 (not settled).

19:47. s20_verify.py on the early winners of p1 (search3_p1_085_early.json), density kept through 15 ohm um, even 1-THz clock alone, both programs, 42 / 63 / 84 / 105 cells per half:
  5/5/5: half +0.264 / +0.242 / +0.226 / +0.214, cell +0.267 / +0.245 / +0.229 / +0.216;  2/2/2: +0.406 / +0.408 / +0.411 / +0.391, cell +0.396 / +0.400 / +0.401 / +0.375;  free: +0.266 / +0.206 / +0.165 / +0.135, cell +0.270 / +0.209 / +0.168 / +0.136.
  With the HEAD kept: -0.48, -0.37, -0.59 (both ways), -0.49, -0.37, -0.62 (in only): no growth. R 0: -0.19, +0.02, -0.28; R 5: +0.12, +0.20, -0.07; R 10: +0.23, +0.38, +0.09.
search3 p1_085 ended (40 generations, 19:45).

19:52. s20 (rest): with R 25: +0.24, +0.36, +0.32; R 40: +0.16, dead, dead; R 57.2: -0.25, dead, dead; no contact -0.53; 0.40 ps: -0.50, -0.26, -0.55. Voltages x 0.8: +0.03, +0.25, -0.07; x 1.1: +0.32, +0.45, +0.34.
s22_half.py 4 (84 cells, half.py): Part V's cell with all lengths x 1.9, stack 2/2/2, 1-THz clock on Si (+p) and So (-p), bit wave at 0.5 THz. Density kept: onset p 0.246 (speed 0.32) at R 0, 0.208 (speed 0.22) at R 10 and 15, 0.215 at R 20,
none at R 30 (-0.007), 40, 57.2 (-0.33), 100. Best inside the design limit +0.26 per ps at p 0.30, R 10. Head kept: none (-0.53). Closed -0.61, c220 -0.62 (plan) and -0.63 (real). 0.40 ps: none (-0.27 at p 0.45).
s23_element.py 2 (linear): a conductance that feeds the wave at the two ends of the passive mirrored cell keeps it alive from 1.50 mS/um (5/5/5) and 1.94 mS/um (2/2/2) on at 0.85 ps, 2.5 and 3.5 at 0.40 ps (1/G 666, 516, 401, 289 ohm um).

19:53. s22_half (5/5/5, all lengths x 2.0, 1-THz clock as pump, density kept): onset p 0.185 (speed 0.30) at R 10, 0.195 at 15, 0.205 at 20, 0.227 (0.32) at 30, none at 0, 40 (-0.10), 57.2 (-0.34), 100 (-0.47). Best inside the design limit +0.07 (R 30, p 0.25, speed 0.36), inside the ceiling +0.25 (R 10, p 0.25, 0.41).
Head kept: none (-0.52 R 0, -0.48 R 15). Closed -0.58. c220 -0.62 / -0.63. 0.40 ps: none (-0.33, -0.38).
s19b_noise (a): the plan's wall read at rest gives 0.00815 per quadrature against the known 0.008232 (ratio 0.990): PASSED.

19:56. s24_halfslot.py 3 (108 s; one slot, 1-THz clock and weak odd 0.5-THz input in the plan's window, middle density kept through 15 ohm um): 2/2/2 x 1.9: output per input 1.82 without clock, 9.4 (best phase), 1.9 (worst) at clock 0.22;
5/5/5 x 2.0: 1.99 without, 8.7 / 1.2 at 0.19. The search's cells: 12.5 and 17.5 at full voltages (best phase), but the speed in the slot passes the ceiling (0.51; rows fail). Opposite inputs give opposite outputs.
Noise, 2/2/2, R 20, p 0.12, W 0.686 um (s19b): spread of the odd output on the amplified axis 0.026; input 0.005: 3 of 128 wrong; 0.010: 0 of 128; no failed row. Median of the largest speed 0.19 to 0.25.
Started: cand.py 3 head.

20:00. cand.py 3 head (cand_head_m3.json): the pumped mirrored cell in one slot when the middle keeps the HEAD (entering fluid pays with its density, leaving fluid does not): output per input 2.71 without pump, at most 3.6 to 3.75 (2/2/2) and 4.2 to 4.4 (5/5/5, 3.07 without pump)
at the best phase, 1.4 to 0.9 at the worst. With the density kept the same cells give 16.6 and 15.2. So a pump on a passive cell buys a factor 1.3 to 1.4 in one phase and loses 2 to 3 in the other.
s25_numbers.py 3: the pump has to feed 5.4 uW (2/2/2, p 0.13) and 6.5 uW (5/5/5, p 0.11) into a mirrored cell 0.686 um wide at 2 THz (R 20 at the middle takes the larger part); 13 and 22 uW at 1 THz for the 0.5-THz cells.
Pump voltage on 2/2/2, p 0.13: 14 mV (plate rule), 31 mV with the sheet's own capacitance; 5/5/5, p 0.11: 30, 44 mV. S gate load 0.55 fF (outer), 1.10 fF (inner). Ideal synchronous detector on both ends of a mirrored cell at a wave of 0.195: 68 mV.
Area rule, exact form (by hand): with a = sqrt(K/h), c = sqrt(K h), r+- = v +- a eta and d+- = r+- h^(1/4):  d+-_t + [(u +- c) d+-]_x = - nu/2 d+-  + coupling to the other wave with the factor (1/4 D-+ ln h - nu/2) for uniform K (D-+ : change along
the path of the other wave).  In a closed cell the only part of that coupling that stays in step with a 1-THz wave is a density change that is the same everywhere and has 2 THz; a closed cell cannot have it, its charge is constant.

20:08. s24b_halfslot.py 3 (one slot, 0.5-THz input 0.01, middle 15 ohm um): density kept, 2/2/2 x 1.9: 1.82 without clock; 4.0 (clock 0.14, speed 0.15), 6.0 (0.18, 0.21), 7.5 (0.20, 0.25), 9.4 (0.22, 0.29); 5/5/5 x 2.0: 1.99; 4.1 (0.12), 5.6 (0.15, 0.23), 6.9 (0.17, 0.28), 8.7 (0.19, 0.32).
  head kept: at most 2.27 (from 1.80) and 2.42 (from 1.97).
s26_plan_slot.py 3 (the plan's own cells, one slot, input 0.01, form V): 5/5/5 0.85 ps: 3.14 without pump, at most 3.93 (best phase, p 0.05) with 1.34 at the worst; c50 3.90, c220 3.72 (2.92 without). 2/2/2: 2.76 -> 3.52, 3.49, 3.27 (2.55). 0.40 ps: 1.81 -> 2.13, 1.68 -> 2.00. Opposite inputs opposite to 1e-14.
s27_rule.py 4: flow needed at the middle by the area rule: 1 THz, 0.85 ps: 0.104 (2/2/2), 0.113 (5/5/5) with the full loss; found at the onset 0.124, 0.128. 0.40 ps: 0.181, 0.206; found 0.233, 0.252. 0.5 THz, 0.85 ps: 0.164, 0.184; found 0.22, 0.30. 0.5 THz, 0.40 ps: 0.283, 0.334; no onset found.
  Uniform stiffness, closed cell: all rates below friction alone (-0.70 to -0.88 against -0.588; -1.28 to -1.55 against -1.250), as the rule says. HEAD kept: 5/5/5 goes above it by up to 0.13 (-0.459 at p 0.30, speed 0.44; -1.123 at 0.40 ps), 2/2/2 by 0.085 (-0.503, speed 0.37):
  my expectation "must stay below" FAILED there. An open middle lets the charge of the cell change at 2 THz, so the coupling of the two directions is not zero. It stays far from zero rate.
s5_holdscan at 0.40 ps, 5/5/5: onset 0.2130 (R 0, speed 0.25), 0.2073 (5), 0.2110 (10), 0.2226 (15), 0.2406 (20), 0.2453 (25), 0.2468 (30, speed 0.33), none from 35 (-0.05), -0.26 at 40, -0.75 at 57.2.

20:12. s11_head.py 3 (corrected half.py, 63 cells): density kept onset 0.1451 / 0.1152 (R 0), 0.1304 / 0.1082 (R 20); a quarter of the head 0.1757 / 0.1399, 0.1736 / 0.1431; half of the head 0.2378 / 0.1864, 0.2525 / 0.2170 (2/2/2 / 5/5/5).
  Whole head: none on 2/2/2 (best -0.62, -0.54). 5/5/5: none at R 0 (best -0.50 at p 0.30, speed 0.43). BUT 5/5/5, R 20, (1,1): +0.12 at p 0.26, speed 0.39, after -0.52 at p 0.22 and before a failed row at 0.30.
  This would contradict my statement "head kept: no onset at any pump". Being checked now: s30_head_edge.py (fine steps, grids 63/84/105, both programs).
s28_closed.py, first grid (63 cells, both programs agree): best closed or contacted cells of the searches: 2-THz pump: free stack -0.35, 5/5/5 -0.43, 2/2/2 -0.55, 5/5/5 with c220 -0.28 (plan's momentum rule), -0.91 with fluid that leaves with its own velocity.
  1-THz clock: 5/5/5 -0.46 (0.5-THz wave), 2/2/2 row fails, c220 -0.43 (search had -0.12: grid artefact), -1.04 (real).
s29_contact.py (arithmetic): kinetic estimate of an ideal metal contact (entering electrons from a lead at rest, leaving ones with the distribution of the moving fluid, T = 0): drop / E_F = 0.785 b - 0.058 b^2 (b = u/v_F). The linear part is the known 57.2 ohm um.
  The quadratic part is near 0, so such a contact nearly keeps the density, but pays 57.2 ohm um in the path of the wave. Its small-signal resistance against the head stays positive up to a speed of 0.30 (graphene's fluid) or 0.335 (model's fluid).
  Part V's ideal end has a small-signal resistance of -u/h x 169.75 ohm um against the head: -21 at its onset (speed 0.124), -34 at 0.2. That is an active element. No passive end can have it.

20:22. The row with growth although the head is kept (5/5/5, R 20, p 0.26) is an edge of failure, not a gain: s30_head_edge.py (steps of 0.01, R 0 to 40, half.py on 63/84/105, cell.py on 63/84 cells): the row fails in both programs with normal time steps; cell.py has no growing row with the head kept (best -0.43);
half.py has two more next to the failing range (R 40), whose rates change with the grid (+0.83/-0.10/-0.33; +9.5/+4.1/+2.7) and which fail in cell.py. s31_breakdown.py: the even state alone breaks there (p 0.25 runs, 0.26 breaks after 1.6 periods, same on 63 and 105 cells and with half the time step), front at the middle.
s28_closed.py finished (63, 84, 105 cells): best closed cells -0.35 (free stack, speed 0.48 on 105 cells), -0.41 (5/5/5), -0.49 (2/2/2); c220 with the plan's rule -0.32, with leaving fluid that keeps its velocity -0.88. 1-THz clock closed: -0.47, -0.44; c220: not settled, -0.32 / -0.47 (spread 0.6 / 1.5), real -1.06.
D4 written into the report.

20:30. Final form of the report. New since 20:22: s90_packages.py (both packages unchanged at 20:21:43), make_gain_json.py -> gain.json and files_table.md, s93_searchinfo.py (all searches of both sittings were at 0.85 ps), s32_buildup.py (growth above the onsets from the stored scans),
s33_head11_slot.py 3 (one slot, WHOLE head kept, (1,1); cand.py head and s24b used (1,0)): 2/2/2 R 20: 2.77 without pump, 3.88 / 1.65 (best / worst phase) at p 0.14, 4.16 / 1.22 at 0.22; 5/5/5: 3.16, 4.28 / 2.01 at 0.11, 4.74 / 1.42 at 0.19; 0.5 THz: 1.82 -> 2.46 / 0.88 at 0.26, 1.99 -> 2.65 / 1.05 at 0.22.
  So with the whole head kept at most x 1.5 in one phase. The density rows of cand.py and s24b came out the same (16.60, 15.16, 9.36, 8.69).
s34_runC_cell.py 4 (simple 0.5-THz cells with cell.py): same rates as half.py within 0.013 (density), 0.023 (head); same signs, same failed rows.
20:35. Check of the report against the data (s95_check.py, s95_check.log): several sentences corrected (D2: the pump slows the decay a little, -0.76 to -0.69 and -0.87 to -0.73; not "same or faster").
s36_side_high.py 2,3 (stronger pumps and side contacts at the middle): my sentence "a strong side contact does not bring the onset back" was WRONG for the plan's momentum rule: 5/5/5, 50 nm: onset near p 0.32 at 5.7 ohm um (speed 0.385), near 0.23 at 2.8 ohm um (speed 0.24); none at 11.3; 2/2/2 none (best -0.14).
  With fluid that leaves with its own velocity: none at any strength (best -0.75). The gain is made by the rule (momentum of the leaving fluid stays in the sheet), at contacts 10 to 20 times better than the smallest possible one. Report corrected; the test is listed as failed.
20:36. Started (background, two processes): s37_headsearch.py, tags h2_085 (2-THz pump) and h1_085 (1-THz clock): the search of search3.py with a middle that keeps the HEAD (free lengths, levels, stack). It tries to break the main statement: if a passive (head-keeping) middle can grow in some cell, the statement is wrong.
  Until it ends, the report says "in the cells that were run". Any growing row must be repeated with cell.py on finer grids.
20:38. Hand estimate BEFORE the run s38_tau.py (friction time that a pumped cell with a passive middle would need). From the exact form of the area rule: a density that swings at 2 THz by s, the same everywhere, adds (pi/2) s per period to the rate of a 1-THz wave (coupling (1/4) d ln h/dt, resonant part w0 s/4).
  Its charge must run through the middle: speed about pi c s with c = 4 L f (0.617 on 5/5/5, 0.503 on 2/2/2). Needed at 0.85 ps: s = 0.76/1.571 = 0.48 and 0.87/1.571 = 0.55, that is a speed of 0.94 and 0.87, twice the ceiling.
  At the ceiling 0.429: s = 0.22 and 0.27, gain 0.35 and 0.43 per ps, so the best rates would be about -0.41 and -0.44. Found with the head kept inside the ceiling: -0.38 to -0.43 (5/5/5), -0.50 (2/2/2). PREDICTION: onset below the ceiling only from a friction time of about 2.9 ps (5/5/5) and 3.3 ps (2/2/2) on.
20:41. s39_limit.py (arithmetic): best rate with a passive middle at 0.85 ps, any stack and bit frequency: -0.415 per ps at the ceiling, -0.45 at the design limit; needed friction time 2.9 and 3.6 ps. PREDICTION for the two searches that run now (speed limit 0.386): best about -0.45, no growth.

20:45. Both searches with the head-keeping middle STOPPED by me after generation 10 to 12 (files stopped_gen10_search3_h2_085, _h1_085): three islands of each had run into rows with rates of +2 to +22 per ps, far above anything a pump can give (the same kind as the rows of s30 at R 40). They must be checked with cell.py; the search needs a guard against steep fronts.

20:50. s41_uniform.py (independent small linear program, uniform swing of the density, no viscosity): with 5-percent steps of the detuning too coarse to test the hand formula (the resonance is only s/4 wide: 1.3 percent at s 0.05). It must be repeated with fine steps. Checked by first-order perturbation theory by hand: head kept (pi/2) s per period, density kept (3 pi/2) s, so the end adds pi s = the largest flow at the middle over c... for a smooth wave (4 u/c only for a bunched pulse, 2 u/c for a sine).
It shows explosive rates (+10 to +80) with the head kept when the flow at the middle comes near the wave speed (0.8 to 0.94 c): there the condition 'head kept' has no smooth solution (choked inflow: q at most 0.544 h0 c0).

20:53. s47_choke.py: the false growth of half.py (+3 to +34 per ps) comes from the middle at the critical speed. Rows on which half.py and cell.py agree have a largest M^2 = u0^2/(K h0) at the middle of 0.40 or less; the false ones 0.67 to 1.8 (one row: 2.4 inside the cell, time step). There the three substitutions of the head relation do not converge (both programs), and half.py's exact derivative has a pole at M^2 = 1. The guarded searches (g2, g1) stopped by me after generation 5 to 8 (files stopped_gen5_*): 555:k15 had again +0.05 at M^2 0.72 (double precision -0.23, cell.py -0.38).
Next: head relation solved to the end in both programs, a middle with M^2 above 0.8 (head within 0.5 percent of the smallest one that can deliver the current) counts as failed; then the searches again.
20:50. s46_pattern.py (small linear model, eigenvalues): for weak pumps the gain per period agrees with the hand formulas (closed 2.356 U/c, head kept 0.5 U/c, density kept 1.5 U/c). With viscosity and a strong pump the passive middles stop gaining: closed at most 0.14 to 0.37 per period at U/c 0.5 (hand 1.18), head kept at most 0.05, then negative; density kept goes on to 0.41 to 0.55. Reason: the same flow lifts the wave from f to 3 f, 5 f, where viscosity takes it.

21:00. exacthead.py (head relation solved to the end in both programs; choked middle = failed). s48_exact_check.py 2 ab: the stored head-kept rates of the plan's cells change by at most 0.005 up to M^2 0.53 (0.021 at M^2 0.71); all four falsely growing rows of the stopped searches CHOKE in both programs; the others agree (-0.423/-0.421, -0.439/-0.440, -0.481/-0.481, -0.529/-0.537, -0.370/-0.360, -0.403/-0.407, -0.530/-0.530, -0.425/-0.425), except free:k15 of g2 (-0.339 / -0.844) and 222:k15 of h2 (-1.45 / -1.80, steep).
s38_tau.py 2 (friction time 0.85 to 4.8 ps, plan's cells, 2-THz pump, passive middles): NO onset up to 4.8 ps. Best at 4.8 ps: head kept R 0 -0.043 (5/5/5), R 20 -0.061. My prediction (onset from about 2.9 / 3.3 ps, s39) FAILED: too optimistic. The distance to friction alone hardly depends on the friction time (+0.06 to +0.08 per ps for R 0).
Searches running with the exact relation: x2_085 (since 20:55:27; generation 5: -0.330, -0.497, -0.218, -0.251), x1_085 (since 20:59:40).

21:02. s46_pattern.py 18 (12 cells give the same within 0.005 for viscous loss 0.1 and more): largest growth per period minus friction alone at the same detuning. Closed: -0.003/+0.010/+0.020/+0.044 at U/c 0.1/0.2/0.3/0.5 (viscous loss 0.1), -0.050/-0.006/+0.009/+0.042 (0.2), -0.125/-0.041/-0.005/+0.033 (0.3). Head kept, uniform swing: always below friction alone (-0.17 to -0.25 at 0.2). Density kept: -0.067/+0.040/+0.129/+0.286 (0.2). So a third program confirms the area rule: the pump wins back viscosity, not friction.
Distance of the plan's cells to friction alone (s38, m 2): closed -0.10 (5/5/5), -0.14 (2/2/2) at EVERY friction time 0.85 to 4.8 ps; c50 real -0.11, -0.15; c220 real -0.15, -0.22; head kept R 0 +0.06 to +0.08, -0.02.

21:04. Correction of the entry 21:00: not all falsely growing rows choke. Of the six rows with a positive rate in the stopped searches three choke in both programs (h2 free:k0, h1 free:k15, h1 free:k0), one breaks down inside the cell in both (h2 free:k15), one decays in both (h2 222:k15, -1.45/-1.80), one (g2 555:k15, +0.05) decays in half.py (-0.29) and chokes in cell.py. Report section 'How much the pump itself can give when the middle is passive' written (parts a, b, c).

21:13. Searches with the exact head relation ended. x2_085 (2-THz pump, 30 generations of 4 x 24, 2,880 cells): 5/5/5 R 15 -0.263, 2/2/2 R 15 -0.413, free stack R 15 -0.131, free stack R 0 -0.173 (search's own numbers; still improving slowly). x1_085 (1-THz clock, wave at 0.5 THz): -0.327, -0.350, -0.382, -0.356. So an open middle that keeps the head WITHOUT loss does much better than a closed one (-0.35 to -0.41), and comes near the onset. Running now: s52_verify_fine.py on the x2 rows (both programs, fine grids), and x3_085, an independent search from new random starts (free stack, R 5, 10, 20; 35 generations; since 21:11:55).

21:23. s52 (fine grids) and s54_which.py: the best rows of x2_085 do NOT hold. free:k0: half.py -0.21 / -0.47 / -0.55 on 84 / 126 / 168 cells, cell.py -0.49. free:k15: half.py -0.131 / -0.128 / -0.147, but cell.py -0.37 (63 cells), and half.py with a quarter of the artificial smoothing -0.74 (42 cells) and -0.85 (63 cells). With half the voltages all agree (-0.446). So these rows live from steep fronts whose width is set by the artificial smoothing. x3_085 stopped by me after generation 20 (same flaw). Next: s55_smoothing.py: all key results of the report with the smoothing x 2, 1, 1/2, 1/4.

21:29. s55_smoothing.py 3 (half.py, artificial smoothing x 2, 1, 1/2, 1/4; 63 cells). NOT dependent on it: Part V's onset (rates within 0.002 near the onset), growth above it (within 0.04), the plan's closed cells (within 0.01), the 0.5-THz cells at R 10 and 15 (within 0.02; searched cells within 0.03 / 0.06 / 0.11). DEPENDENT: 5/5/5 x 2.0 at R 30 (+0.05 -> -0.29: the onset 0.227 of the report at R 30 does not stand); head kept, plan's cells (5/5/5 R 0 p 0.28: -0.52 -> -0.54 -> chokes; R 20 p 0.24: -0.45 -> -0.58 -> chokes): less smoothing makes them WORSE; best closed rows of the searches (5/5/5 -0.43 -> -0.82, 2/2/2 -0.45 -> -0.69, free -0.35 -> -0.45); best open row x2 free:k15 (-0.19 -> -0.85). Independent: the open rows of x1 (-0.31, -0.32, -0.38, -0.36).
Now running: y2_085 (s56_headsearch4.py: second judgement with a quarter of the smoothing on the finer grid; 2-THz pump; islands 555:k15, free:k15, free:k0, free closed; 25 generations; since 21:24:06) and s57_edge.py 3 a,c,b (up to which R is there an onset, with three strengths of smoothing).

21:32. s57_edge.py 3 (density kept; smoothing 0.2 / 0.1 / 0.05): onset at 0.85 ps on 2/2/2 up to R 35 in all (0.157 to 0.159), at 40: 0.185 / 0.201 / none (best -0.003), 45 none in all; on 5/5/5 up to 45 in all (0.160, 0.158, 0.155), at 50: 0.170 / none / none, 57.2 none in all. At 0.40 ps on both stacks only up to R 15 in all (2/2/2 0.265, 5/5/5 0.221); at 20 with 0.2 and 0.1 only; at 25 and 30 with 0.2 (and partly 0.1) only: CORRECT the report (it says 25 and 30). 0.5-THz cells: 2/2/2 x 1.9 up to R 25 in all (30 not tested here); 5/5/5 x 2.0 up to 20 in all (at 20 the best is +0.005 with 0.05), 25 with 0.2 and 0.1 only, 30 with 0.2 only: CORRECT.

21:36. y2_085 ended (25 generations, strict judge): see search3_y2_085.log. s58_smooth_cell.py 3 ad: D3(a) does not depend on the smoothing (1.474/1.474, 1.189/1.190, 1.493/1.500, 1.198/1.199); cell.py with the head kept 5/5/5 R 20 p 0.24: -0.478 -> -1.146 with a quarter of the smoothing. s40_fold.py 2 (clock up and down, 50 periods each, 64 cells): NO fold; up against down differs by at most 0.096 (2/2/2, x 1.00, A 0.30), the lag of a linear cell (A 0.001) in the same sweep is up to 0.053; 6 rows of 5/5/5 at A 0.30 fail. Running: s59_check_open.py on the y2 rows.

21:41. s59 on y2_085, row 555:k15 (5/5/5, 237/61/40 nm, R 15, head kept): half.py 84/126/168 cells -0.270/-0.280/-0.289, with a quarter of the smoothing -0.273/-0.296/-0.318; cell.py 63 cells -0.250/-0.247: HOLDS. Friction time (sm 0.2): 1.0 ps -0.200, 1.2 -0.124, 1.5 -0.047, 2.0 +0.030, 3.0 +0.108: a searched cell with a head-keeping middle WOULD grow from about 1.8 ps on (to be checked with sm 0.05). Density kept +0.675. s94_pairs8 applied to REPORT.md (edge in R, smoothing table, fold). Strict search goes on (z2_085, free stack): generation 15 -0.081 with R = 0 (lossless open middle), -0.225 with R = 15.

21:47. IMPORTANT, s59 on y2_085, row free:k15 (stack 11.8/5.3/49.8, 301/166/61 nm, levels, 2-THz voltages on Si, So and T, R 15, HEAD kept): half.py 84/126/168 cells -0.139/-0.122/-0.122, with a quarter of the smoothing -0.248/-0.202/-0.186; cell.py 63 cells -0.164/-0.288. Friction time (126 cells, sm 0.2): 1.0 ps -0.027, 1.2 ps +0.063, 1.5 +0.151, 2.0 +0.238, 3.0 +0.324. R (head kept): 28.6 -0.122, 40 -0.152, 57.2 -0.206 (speed 0.25!). Density kept only +0.144. Closed -0.646, c50 real -0.558, c220 real -0.476, 57 ohm um over 50 nm real -0.408. So with FREE stack, lengths and levels an open passive middle comes near the onset at 0.85 ps, and it would grow from 1.1 to 1.2 ps on. z2_085 (search goes on) at generation 30: R 0 -0.042, R 15 -0.082. The report's first line must be changed if this crosses zero in both programs. The way it works: the open middle lets the charge of the whole cell swing at 2 THz (the route of the two-wave estimate s15: density swing of 0.35 of the rest density everywhere), which a closed cell cannot do.

21:49. z2_085 ended (40 more generations): free:k0:lev **+0.007** (R 0, whole head kept, speed 0.366, stack 29.4/4.1/17.3, 39/226/162 nm, levels), free:k15:lev -0.030 (R 15). First row with a passive middle that reaches the onset at 0.85 ps. Being checked in both programs (s59_check_z2_085.log). New search w2_085 (s61_headsearch5.py) with contacts that physics allows: head kept through 28.6 ohm um, and a side contact of 57.2 ohm um over 50 nm with the 'real' rule; start from the R 15 row.

21:51. The first start of w2_085 had wrong contact names (k28.6 was read as 8.6 ohm um with the density kept): stopped after about 1 min, files renamed to invalid_wrongnames_*. Restarted with k28p6 and s57p2 and a guard.

21:54. s59 on z2_085, free:k0 row: half.py 84/126/168 cells -0.033/-0.097/-0.317, with a quarter of the smoothing -0.016/-0.105/-0.440: does NOT hold on fine grids. Check stopped by me (the k15 row is superseded by w2). w2_085 (contacts that physics allows): generation 10: head kept through 28.6 ohm um (both halves together) +0.014; side contact of 57.2 ohm um in total over 50 nm, 'real' rule: -0.049. NOTE: gc and hold count for both halves together (half.py line 77: each half gets half of G).
s62_exchange.py 84 (exchange.py = half.py + exchange of electrons between sheet and metal under the contact: every electron leaves at the rate g/C_q and is replaced by one at rest; the plan's contact does not have it): the free wave of the plan's cells decays faster: 5/5/5 c50 -0.760 -> -0.810, c220 -0.823 -> -1.025; 2/2/2 c50 -0.861 -> -0.922, c220 -0.940 -> -1.180; 57.2 ohm um over 50 nm -0.771 -> -1.666. Hand formula (4.043 x 0.0920 x 169.75/R/(2L)) agrees within 2 % for 50 nm. Important for the other lanes: M220 loses 25 % more.

21:57. VERY IMPORTANT, s63_early_w2_085.log: free:k28p6 (stack 27.9/5.3/41.7 nm, lengths 317/240/51 nm, rest density Si 1.39 gap 1.38 So 1.33, 2 THz on Si 0.347@252, So 0.473@220, T 0.226@224, whole head kept through 28.6 ohm um for both halves): half.py 84/126/168 cells +0.062/+0.063/+0.044 (speed 0.37 to 0.39), with a quarter of the smoothing +0.003/-0.007/+0.021 (0.39 to 0.41): AT THE ONSET at 0.85 ps with a passive middle. With 1.2 ps +0.23/+0.16, 2.0 ps +0.36/+0.24. The SAME CELL CLOSED: +0.040/+0.036 (speed 0.50/0.52, above the ceiling)! With the exchange of electrons in a strip of 28.6 ohm um: -0.99 at 0.85 ps, -0.65 at 3 ps: a real strong contact kills it. free:s57p2: -0.041 to -0.054 on 84 and 126 cells, both smoothings. So a CLOSED cell of this kind may grow: my statement 'a closed cell stays without gain at any pump' is WRONG for free stacks and three voltages. w2 stopped by me at generation 25 (files stopped_gen25_*); new search v2_085 (s64_contactsearch.py): closed cell, and a real contact with exchange and free R, start from this row.

22:03. s65_early_w2.log (first program): the held cell (28.6 ohm um, head kept) at 63 cells: cell.py +0.015 (speed 0.38), half.py +0.045: growth in both programs. Stopped by me (100 s per point). v2_085 (closed free cell, strict judge) generation 23: **-0.084** (speed 0.37) with stack 26.6/5.6/46.9 nm (top gate 26.6 nm away, S gates 5.6 nm away, gap nearly unscreened: K 0.54 over S, 1.66 in the gap), lengths 334/232/47 nm. Real contact with exchange: best R goes to 947 ohm um, -0.120. s66_slot_closed.py on the closed row of generation 15 (rate -0.114), cell.py, 63 cells per half, from rest, plan's window: output per input 1.20 without pump -> **4.58** with pump in the best phase (0.56 worst), speed 0.38; the same at an input of 0.03; with c50 4.34; 0.40 ps 0.70 -> 1.05; 1.2 ps 1.52 -> 10.0 (speed 0.43). So a CLOSED cell amplifies x 3.8 in one slot at 0.85 ps. The plan's cell: x 1.28. Started u2_085: closed cells on 5/5/5 and 2/2/2 from this shape (start s67_start_u2_085.json).

22:06. v2_085 generation 45: closed free cell -0.072, real contact with exchange -0.078. u2_085 generation 10: closed 5/5/5 -0.353, 2/2/2 -0.451. Written: s68_closed_final.py (checks and variations of a closed row), s69_noise_closed.py (thermal noise in one slot, wall read). Plan: s68, s66, s69 for the best closed row; then the same search with f=0.5 (1-THz clock pumps a closed cell for 0.5-THz bits), start from the same x.

22:08. v2_085 ended (60 generations, 3,360 cells): closed free cell -0.064 (speed 0.377; coarse -0.064, fine with a quarter of the smoothing -0.057), stack 27.6/5.9/50.5, lengths 318/282/53, density swing at 2 THz 0.68 (ends) and 0.42 (middle). Real contact with exchange: -0.063 with R = 1,483 ohm um, the upper end of its range: a contact does not help, closed is best. Volts (plate rule; with the sheet's capacitance): Si 0.107; 0.144, So 0.144; 0.193, T 0.296; 0.397. s68 running on it.

22:10. **s68_v2_free.log: the closed cell HOLDS**: half.py 84/126/168 cells -0.064/-0.067/-0.085, a quarter of the smoothing -0.063/-0.057/-0.084; cell.py 63 cells -0.066/-0.044; speed 0.38 to 0.40; without pump -0.672. Friction time: 0.40 ps -0.86, 0.60 -0.34, 1.0 +0.03, 1.2 +0.12, 2.0 +0.29. One voltage is enough: only Si -0.070 (speed 0.44), only T -0.138 (0.34), only So -0.183 (0.30). Levels not needed (uniform density -0.055). Lengths x 0.95 -0.047, x 1.05 -0.35. c50 with exchange -0.105, c220 with exchange -0.267. What counts is the stack: top gate 28 nm away, gap nearly unscreened (K 0.56 over S, 1.73 in the gap). u2_085 stopped by me at generation 25: closed 5/5/5 -0.340, 2/2/2 -0.339 (see log). Next: t2 (f 0.5, 1-THz clock), s66 and s69 on this row, s70 simple version.

22:14. s66_v2_free_m3.log (closed cell, one slot, from rest, cell.py): output per input 1.38 without pump -> 5.80 in the best phase, 0.63 in the worst (speed 0.39); voltages x 0.9: 5.03 (speed 0.34); input 0.03: 5.64 and 4.96; c50 5.61; 0.40 ps 0.78 -> 1.21; 1.2 ps 1.79 -> 12.9. s69 (thermal noise, W 0.686 um): check at rest 0.00577 against 0.00582 expected; voltages x 0.9: input 0: spread 0.0152 on the amplified axis (0.0041 on the other), input 0.010: 0.0501 +- 0.0145, 0 of 128 wrong, no failed row, speed with noise 0.344. u2_085 had 30 generations when stopped: 5/5/5 -0.340, 2/2/2 -0.324. t2 (0.5-THz bits, 1-THz clock) starts at -0.637 per 2 ps.

22:18. s69 complete for voltages x 0.9: input 0.020 -> 0.0964 +- 0.0117, 0.030 -> 0.1433 +- 0.0127, no wrong sign in 128, no failed row; without pump: spread 0.0059 per quadrature at input 0, clean output 0.0138 at 0.01; then stopped by me. REPORT.md has the new section 'A closed mirrored cell that amplifies'. t2_085_f05 ended (45 generations, not converged): closed cell for 0.5-THz bits with the 1-THz clock as pump: -0.592 per 2 ps (= -0.30 per ps), stack 16.7/4.0/33.2, lengths 485/429/80 nm, speed 0.378. s71_t2_m4.log, one slot, 84 cells: output per input 0.78 without clock -> 1.50 in the best phase (0.42 worst) at 0.85 ps; 0.40 ps 0.48 -> 0.61; 1.2 ps 1.01 -> 2.49. s70 (simple cells: one voltage, one rest density, stack 28/6/50 nm, speed limit 0.36): after 15 generations only So -0.081, Si+So in phase -0.112, only T -0.137, only Si -0.187.

22:23. s68_t2_f05.log: the 1-THz clock cell holds: -0.583 to -0.609 per 2 ps on 84/126/168 cells and both smoothings, without clock -1.296; onset at about 1.6 ps friction time but over the ceiling (0.48 to 0.53).
**s70_u36_085.log (30 generations, 24 cells per kind): SIMPLE closed cells, stack 28/6/50 nm, one rest density, ONE 2-THz voltage, speed limit 0.36:** So only -0.065 (340/202/58 nm, density 1.224, voltage 0.351; 126 cells -0.077/-0.075), Si+So in phase -0.067 (357/216/50, 1.490, 0.446; -0.075), T only -0.137 (354/167/67, 1.211, 0.214; -0.161/-0.164), Si only -0.185 (270/337/60, 1.293, 0.313; -0.167). One slot (s66_simple_*_m3.log, cell.py): output per input without -> with pump: So 1.36 -> 5.28 (speed 0.36), SS 1.21 -> 4.69, T 1.38 -> 5.21 (0.34), Si 1.68 -> 5.11 (0.35); at 0.40 ps x 1.4 to 1.5 only. s72_modes.log: odd and even resonances: 5/5/5 1.01, 2.03, 3.13, 4.25 THz; new cells 0.96, 1.79, 2.51, 3.33: the third one is far from 3 THz.

22:26. s68_simple_So.log complete: closed, 28/6/50 nm, 339.5/202.0/57.8 nm, density 1.224, one 2-THz voltage 0.3512 on both outer S gates: half.py 84/126/168 cells -0.069/-0.077/-0.080, a quarter of the smoothing -0.068/-0.075/-0.077; cell.py 63/84 cells -0.074/-0.076, a quarter -0.081/-0.079; speed 0.36 to 0.37; without pump -0.690; friction 0.40 ps -0.91, 0.60 -0.37, 1.0 +0.03, 1.2 +0.12, 2.0 +0.32 (0.47). c50 with exchange -0.157, c220 with exchange -0.440. s69_simple_T_m3.log (top gate alone pumps, thermal noise): input 0.010 -> 0.0501 +- 0.0123, 0.020 -> 0.0978 +- 0.0124, 0.030 -> 0.1446 +- 0.0095, 0 of 128 wrong each, no failed row, speed with noise 0.35 to 0.36. s73: pump power 26 uW (So) to 39 uW per cell of 0.686 um; volts (plate rule; model's stiffness): So 0.115; 0.153, T 0.327; 0.437. Voltage gain S gate -> end without load = 0.80 x output/input. Now: final text of the report.

22:36. s70_u36_040.log (0.40 ps, 30 generations, speed limit 0.36): simple closed cells reach only -0.71 (Si), -0.73 (Si+So), -0.75 (So), -0.76 (T) per ps (friction alone is -1.25); one slot runs of them follow. Load at the ends: load.py, s75_load.py, s76_loadtest.log: a capacitor as large as the next outer S gate (worth 62 nm of sheet) at each end puts the simple So cell out of tune: -0.73 to -1.13 instead of -0.07; shortened lengths bring back only -0.65 to -0.99, and these numbers depend on the grid (the flow into the last grid cell makes a viscous loss). So a loaded cell has to be designed anew. Next: end with a passive node, search for the loaded gain in one slot, then a chain of three cells if it promises something. First gain.json.

22:38. gain.json written anew with everything up to s76 (84 data files), table of the data files in the report renewed. Ten lines, D4, tests, not done, rule breaks are up to date. Now: closed cell WITH a load (end with a passive node), then a chain of three cells.

22:45. chain.py: cell.py's program with a wire at each end (passive node: whole head kept; the last grid cell is the node); tests in s80_chaintest.log. s81_loadsearch.py: closed cells searched for the voltage gain in one slot WITH the next cell's outer S gate as the load at each end and 57.2 ohm um in series. A first trial generation had 1.73 (pump on Si; 63 cells: 1.77). Running: tag fix_085 (stack 28/6/50; Si, So, T) and free_085 (free stack; Si, So), 24 generations each. I stopped my own trial run (process ids 26692, 28176).

22:58. s81 results (load = the next cell's outer S gate at each end, 57.2 ohm um in series, 0.85 ps; voltage gain S gate to S gate in one slot; 63 cells): fixed stack 28/6/50: pump on Si 2.64 (speed 0.40), So 1.94 (0.37), T 1.84 (0.38; 2.36 at 0.9 of the voltage), without pump 0.80, 0.76, 0.80; free stack: Si 2.86 (0.37), So 2.50 (0.36), without pump 0.75, 0.86. A quarter of the smoothing: 2.60, 1.92, 1.87. So with its load the cell still has a voltage gain above 2, and below 1 without the pump.
Wired chain: s82_chain.py, s84_longchain.py. A wire between two cells works both ways; two equal cells wired over the whole outer gate exchange their energy within 2 to 3 ps (s80_chaintest.log). So the input gate of the next cell must cover only a part (zeta) of the outer stretch. Next: search of a chain of three cells.

23:04. Report: section 'With the next cell as a load' (s81, s83). Running: chain searches s82 T4_085 and Si4_085 (four cells in a row, the last one is only the load; window of each cell a quarter slot after the one before; 22 generations of 12 chains). Stopped before: s82 T_085 (half a slot later: the second cell loses the wave after the first cell's window has ended), T25_085 (last cell with a load that is too heavy). Files renamed stopped_*.

23:13. Chain of directly wired cells: s85 scans: the wave falls from cell to cell (third over second at most 0.82). By hand: wires give no power, so a chain below the onset of its cells cannot keep a bit; the voltage gain with load is paid for by the source at the input. Ring of four cells (s86): best -0.026 per ps at speed 0.38 with all pumps in step (zeta 0.45, inner lengths x 0.95, 0.9 of the voltage), single cells -0.13. Running: s87_ringsearch.py r1_085 (28/6/50; T, Si) and r2_085 (free stack, Si), speed limit 0.36: does an endless wired chain come over the onset?

23:18. s88_slot_half.py: the second program gives the same one-slot output of the simple closed cells: So 1.37 -> 5.56 (63 cells), 5.36 (105, a quarter of the smoothing); T 1.39 -> 5.20; 4.89 (cell.py: 1.36 -> 5.28; 5.22 and 1.38 -> 5.21; 4.99). In the report.

23:22. Ring searches s87: r1_085 (28/6/50; T, Si) and r2_085 (free stack, Si), speed limit 0.36, stopped by me at generation 10: best -0.085 (T, speed 0.36), -0.091 (Si, 0.36), -0.122 (free, 0.35); files stopped_gen10_s87_*. r4_085 (free stack, T, limit 0.386) stopped at generation 2 (-0.119). r3_085 (28/6/50, T, limit 0.386) is running. Ring of four at longer friction times (s86_ring_T_theta0_tau1.0.log, _tau1.2.log): over the onset at 1.0 ps, +0.036 per ps at speed 0.36 and +0.082 at 0.42; at 1.2 ps +0.144 at 0.38. Next: the same on a finer grid.

23:26. ERROR FOUND in my own searches s87 (r1 to r4): they judge a ring of ONE cell. That allows only the wave with the same phase in all cells. The same cell in a ring of FOUR (phase steps of 0, 90, 180, 270 degrees allowed) has -0.026 instead of -0.528 per ps (s89_ring.log, 0.85 ps, 0.9 of the voltage). So the s87 searches looked at the wrong class of waves and say nothing about the best wave of a chain. Their results may not be used as 'no chain comes over the onset'. r3 stopped. Next: which phase step it is (s91_modes.py), whether ring of 4 with equal seeds repeats the ring of 1, then a search with a ring that allows the right wave.

23:28. s91_modes: ring of 4 with equal starts = ring of 1 (-0.528), with + - + - = ring of 2 (-0.343): program consistent. Least decaying wave: 90 degrees from cell to cell (rings of 4 and 8: -0.026; rings of 1, 2, 3, 6: -0.53, -0.34, -0.12, -0.10). Report corrected at once (placeholders RINGGRID, RINGSEARCH, RINGLINE to be filled). Second point: s89_ring.log, 63 cells per half gives another pumped state (speed 0.43 against 0.38): the input gate covers whole grid cells and leaves out the last grid cell, so its real length changes with the grid. Next: chain2.py with a gate of fixed length in nm, and a ring of two with one crossed link (= phase steps of +-90 degrees).

23:33. chain2.py + s92_chain2test.py: energy without losses 0.980 after 20 periods; ring of 2 with one crossed link = ring of 4 started with + 0 - 0 to all printed digits (-0.023; -0.024; +0.051); 40 -> 63 cells: -0.023 -> -0.030 (0.85 ps x 0.9), -0.024 -> -0.038 (x 1.0), +0.051 -> +0.045 (1.0 ps x 0.75); but the speed at the same voltage rises by 7 to 10 % (0.415 -> 0.444). Input gate only 17 nm long with a contact of 13 nm. Started 23:32: s93_twistsearch.py T_085 (28/6/50, top gate, limit 0.36, 18 generations of 22). s93 uses the right wave (90 degrees per cell).

23:29:58 (PC clock). My hand-written time stamps since 23:13 run 2 to 4 minutes ahead of the PC clock; the search s93 T_085 was started at 23:29, not 23:32. From here on the stamps come from the clock.

23:33:17. s97_gridstudy (crossed ring of two, T cell, zeta 0.45): 0.85 ps x 0.75: -0.054, -0.056, -0.070 on 40, 63, 84 cells (speed 0.344, 0.373, 0.383); x 0.9: -0.023, -0.030, -0.056; 1.0 ps x 0.75: +0.051, +0.045, +0.027; 1.2 ps x 0.75: +0.148, +0.139, +0.117. 126 and 168 cells are running. Search s93_T_085: -0.071 (0.352) at generation 6.

23:35:31. 126 cells: -0.094 (0.85 ps x 0.75, speed 0.401), -0.093 (x 0.9, 0.471), -0.002 (1.0 ps x 0.75, 0.428), +0.086 (1.2 ps x 0.75, 0.461). So the coarse grid is too favourable for the wired chain by 0.04 to 0.07 per ps: the value -0.026 of s86 (40 cells) is NOT confirmed. Likely reason: the input gate is only 17 nm long and its edges are 10 nm wide; 40 cells per half have 9 nm per cell there.

23:37:20. 168 cells: -0.109 (0.85 ps x 0.75, speed 0.399), -0.108 (x 0.9, 0.456), -0.018 (1.0 ps, 0.432), +0.069 (1.2 ps, 0.462). Not settled, but every refinement makes it worse. Report corrected (s94_pairs22). Started: s93 Sifree_085 (14 generations of 24, free stack, pump on Si). Next: where does the grid dependence come from (input gate, wire or cell)? And the load table on 168 cells.

23:40:35. s99_loadgrid (load table on finer grids, 63 -> 126 cells): pump on Si 2.57 -> 2.58 (28/6/50; but speed 0.43 -> 0.48, over the ceiling) and 2.78 -> 2.80 (free stack, speed 0.37 -> 0.39); both So 1.86 -> 1.45 and 2.47 -> 2.11; top gate 2.07 -> 1.77. So only the Si cells hold. Idea for the reason: the sharp step of K (factor 3 in 28/6/50) with viscosity: loss of the speed jump grows as 1/dx. Test: s100_smoothK.py (K changes over 10 to 30 nm). s93 T_085: search ended at -0.036 (speed 0.353) on 40 cells, checks on finer grids are running.

23:44:43. s93 T_085 finished (18 generations of 22, not converged): best endless chain -0.036 per ps at speed 0.353 (40 cells), -0.033 (63), -0.038 (84); voltage x 0.9 -0.070, x 1.1 -0.010 (speed 0.414); 0.60 ps -0.362; 0.40 ps -0.949; no pump -0.683. So the best wired chain just misses the onset at 0.85 ps; the first scanned cell (-0.11 on 168 cells) was a poor one. Report corrected again (s94_pairs23). Running: s100_smoothK (ring, load, free), then finer grids of this chain.

23:47:17. Best chain (s93 T_085), more variants: 1.0 ps +0.076 (speed 0.403), contact 100 ohm um -0.069, contact 20 ohm um +0.004 (0.363). My stop of the first s100 job left its shell running, so two s100 jobs ran beside each other for ten seconds; the second (shell 25928) stopped by id, its files are named stopped_s100_*. The first one runs on: load, then free.

23:51:47. s100_smoothK load (K changes over 10 or 20 nm instead of a sharp step): 20 nm, 63 -> 126 cells: Si 2.47 -> 2.55, both So 2.01 -> 1.95, top gate 2.32 -> 1.96, free stack Si 2.71 -> 2.79, free So 2.23 -> 2.21 (no pump 0.70 to 0.83). So the gain does not hang on the sharp step, and the sharp step is why the So cells depend on the grid. But the highest speed of the Si cells rises with the grid (0.45 -> 0.54; 0.38 -> 0.44): s101_where.py looks where it is.

23:51:58. s101_where: the rise of the highest speed is in the last grid cells at the wire only (0.443 -> 0.501 on 63 -> 126 cells); elsewhere in the sheet 0.37 to 0.39 on both grids (fixed Si), 0.37 to 0.39 (free Si), 0.36 to 0.37 (T). s100 free (without load, step 0/10/20 nm): see log. Running: s100 ring (0 and 20 nm; 63 and 126 cells).

23:53:08. Report: finer grids and smooth step of K for the simple cells and the load table, both chain searches, D4 and the ten lines (s94_pairs24). s100 free: pump on So 5.32 on 63 and 126 cells (sharp), 5.13/5.18 (10 nm), 4.84/4.94 (20 nm); top gate 5.13/4.78, 5.74/5.69, 5.84/5.76. Open: ring of the best chain on 126 cells and with the smooth step, tests table, not done, rule breaks, gain.json, final checks.

23:56:04. s100 ring (best chain of s93): sharp step -0.033 (63 cells, speed 0.363), -0.056 (126, 0.394); step over 20 nm -0.007 (63, 0.404). So the best endless chain lies at -0.01 to -0.06 per ps, depending on the grid and on the step of K: at the edge of the onset, not safely below it and not above it. s93 Sifree: best -0.065 (speed 0.360), 84 cells -0.065, 1.0 ps +0.027, 0.60 ps -0.338, 0.40 ps -0.847. Next: s102_bestchain.py, five wired cells in a row, one slot each.

23:56:20. s100 ring, last value: step over 20 nm, 126 cells: -0.028 (speed 0.456, highest at the wire). All eight runs of the best endless chain lie between -0.007 and -0.056. In the report (s94_pairs26). s102 (five cells in a row) is running.

23:58:40. s102_bestchain_40: best chain cell in a row of five: 0.27 to 0.56 of the wave per hand-over (delay up to 0.2 slot), after three hand-overs at most 0.11 left at 0.85 ps, 0.18 at 1.0 ps, 0.02 without pump. In the report (s94_pairs27). gain.json rebuilt (s98_json_edit3.py, make_gain_json.py).

2026-12-24 00:00:23. Finished. Report complete (s94_pairs30: three statements made weaker, because their values come from the coarse grid or from searches only). gain.json: 107 data files, hashes agree. Packages (23:59:47): Part V 665 and Part VI 601 files, 0 changed, 0 missing, 0 new. First sitting's 38 files: 0 differ. No program of mine is running.
