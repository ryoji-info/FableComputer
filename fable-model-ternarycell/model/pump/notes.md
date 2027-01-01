# Lane pump (amendment A3): notes

Made by: one subagent (Claude Opus 5.6), started 27 December 2026, 17:08 JST (clock read 17:08:39). The folder did not
exist before; nothing was taken over. Threads allowed: 2. Python: PY_VENV (numpy 2.4.6, scipy 1.17.1), always -B -X utf8.
No network, no git, nothing installed.

## Log

- 17:08 folder made; RULES8, PLAN8 with A3, result_schema8, plan8_values read in full.
- 17:09-17:12 Part IV read in full as text (1,902 lines).

## Part IV's facts that this lane uses (file: part6\sources\parts\Fable-Computer-Part-IV.txt; section)

- 1-THz-class pair: carrier 1.076 THz, pump 2.152 THz at 25 % of the supply level (235 mV), supply 0.94 V, slot 14.5 ps
  (69 GHz), edges 3 ps, on for 0.75 of the slot, junction 0.52 fF, delay 21 fs, contact 12 ohm, tank 3.35 fF and
  5.5 pH per half, quality factor 4 (Tables R3, R21).
- Oscillates by itself from 0.97 to 1.14 V. At 0.94 V with 25 % pump: 193 mV per half (Table R4). 10.5 mA while on;
  7.2 mW on average per pair, before the pump; 0.10 pJ per pair and slot (Section 12.1).
- Pump: 235 mV and 6.1 mA, almost all reactive (0.72 mVA); through a resonant feed of quality 5 to 10: 0.07 to 0.15 mW
  of real power per pair (Sections 2.4, 11.6). At 0.94 V the pair gives back 0.006 mW (at 225 GHz), at 0.88 V it
  absorbs 0.05 mW (Section 6.3).
- Input seed of the logic: 0.4 mA at the carrier, aligned with the pump's axis (Table R3).
- Settling: within 10 degrees of the two phases 29 to 38 ps after the start of a 28.7-ps seed in the 225-GHz design,
  so at most about 10 ps after the seed ends (Section 6.1); divided by 4.78 in the 1-THz class. Linear rates at 0.95 V
  with a 20 % pump: +0.14 and -0.23 per ps (an analysis, 225-GHz units; Section 6.2).
- Noise: thermal at 353 K and full shot noise (assumed); the 1-THz-class cell has 4.78 times the noise power of the
  225-GHz design against the same signal (Section 11.1).
- Missing: a source near 2.15 THz. 0.6 uW at 2.06 THz [34], 0.4 uW at 1.92 THz ([8], [13]) on a chip: 170 to 250
  times short of 0.1 mW per pair; 60 uW at 1.95 THz from a multiplier chain off the chip [35]; difference-frequency
  lasers have a wall-plug efficiency of 0.8e-6 [33] (Sections 11.6, 12.1). The canon array: about 1 % at 450 GHz [4].
- Missing: locking data for RTDs near 1 THz (Section 3 and 11.6, with Part III 8.1(e)). No RTD was found that settles on
  two set phases at half a pump frequency (Section 3).
- The diode of the 1-THz-class cell asks 3.3 to 5 times the peak current per capacitance of the fastest published diode
  (Section 11.5).

---

## Second subagent of this lane (Claude Opus 5.6), started 27 December 2026, clock read 2026-12-27 17:16:10

The first subagent was cut off at about 17:11 (last file time 17:11:11). Taken over from it: the facts of Part IV above
(to be checked again at the text), four copies of package programs (p4_*.py, checked below against the originals) and the
finished run u1_r1_rerun.out (63 of 63 entries of table P-1 equal). My task text has a new part U0 (the cloud record
RTD_PAIR_RECORD.md) and the orchestrating session's message of a cloud folder that may arrive later.

### Log of the second sitting
- 17:17:32 copies p4_*.py compared line by line with the package: only the marked lines differ. u1_r1_rerun.out has the same
  SHA-256 as the package's r1_pair.out (43AEFA5D7F65E0E5...: byte-identical), so U1's test passes with a largest difference of 0.
- Part IV read in full again (1,902 lines), MODEL.md and README.md of the package read. The first sitting's facts above agree.
  Added: noise power of the 1-THz-class cell = scale 1 in the model's units; wall-plug 0.8e-6 of [33] is at 3.4 THz, CW;
  Canon's array 1 % at 0.446 THz (11.8 mW from 1.12 W); 60 uW at 1.95 THz off the chip [35]; 2.2 uW at 1.74 THz [17];
  the pair as run on a constant supply returns 0.006 mW to the pump source at 0.94 V (Section 6.3).
- physics REPORT.md, RESULT_ROUND1.md and COMPARE8.md read. Numbers for this lane: a held strip gives 80 / 54 uA (peak)
  per count for every K; own capacitance of a strip 0.41 / 0.87 / 1.78 / 3.61 / 7.26 fF for K = 1 / 2 / 4 / 8 / 16;
  a tap serves 4 cells; clock 42 / 69 uW per cell at 104 / 151 mV per gate half; 16 cells are 6 / 7 ohm;
  spread of a cell with hot arms 0.0278 / 0.0413 steps, cold codes 0.0148 ; 0.0147 / 0.0207 ; 0.0201 (K = 1).
- First thoughts on U2 (to be run): with the sign input and parity the distance from a valid count to the threshold is one
  count = 80 / 54 uA, twice the margin of the cloud record (which read one arm's two bits). A ladder in parallel splits the
  current; a ladder in time (one pair used again) does not. The factor m is bounded by the strip's own capacitance, which has
  to fit into the pair's tank (3.35 fF per half at m = 1).
- 17:22:22 read: arch REPORT, check REPORT, design_choice8.json, outer_components8.json, physics sources.md, p3_reader8.py, p3_field8.py,
  p4_lines8.py, Part VII Sections 3, 9 (Table 12), 11 (Table 15, 16), 13.3-13.5, the package's fourth code (rtdsim.py) and runs3.py, arch2\notes.md
  (its own numbers so far: taps of 4 decoded by themselves 5 / 10 slots for 1e-9 and 5.9 / 12.0 J per token from the supply at 0.2 %;
  the whole adder tree of Part III at 7 nm 0.174 mJ per token).
- exact inputs (physics lane): held strip 80.38 / 54.21 uA peak per count; strip capacitance 0.4147 / 0.8713 / 1.7844 / 3.6107 fF for K = 1 / 2 / 4 / 8
  (p3_field8.json); cell on one clock line 3.808+9.294i / 3.034+8.327i mS at 104.4 / 150.6 mV, 41.6 / 68.8 uW (p4_lines8.json);
  spread of a hot cell 0.02776 / 0.04134 steps (p2_noise_summary.json).
- cloud folder part8-cloud-rtd-pair: not there at 17:22:22.

### Plan of the programs (all mine unless marked)
- pairfast.py: my own integrator (exact propagation of the linear circuit by its matrix exponential, second-order treatment of the
  diode, noise kicked in at mid-step, stub merged into the pad) = the second way to integrate. Tested against p4_fdtd3.PairFabric.
- pump_fab.py: p4_fdtd3.PairFabric extended (a load at the pads) and driven with seeds; = the extended program of Part IV.
- u0_*.py: the cloud record's claims; u2_*.py: loads, memory of the last decision, ladder; u3_*.py: counts; u4_energy.py: the token.
- Noise of a pair as a current: from linear runs (noise power times 1e-4) and from counted wrong decisions; both.
- 17:31:15 the cloud folder part8-cloud-rtd-pair is there (it was not at 17:22). Rule: read a program before running it, copy it under a new name, copy no notes or hand-over files.
- 17:33:36 t_pairfast.out: my integrator against Part IV's: 194.95 / 195.43 mV on a held supply, own range 0.97 to 1.14 V in both, 283.2 mV at 1.06 V in both;
  clocked pair with 0.4 mA: phasors apart by at most 4.6 mV of 260 (the stub is merged into the pad); 1.9 s per slot for 4,000 runs against 24 s.
- u0_noise.out: noise as a current, linear method = counted signs, both engines (15.5 to 15.9 uA at 25 %; 11.9 to 13.0 at 35 %, seed that lasts).
- u0_claims.out: claims 1, 2, 4, 5, 7, 10 of the record run (see REPORT). u3_scan.out: V 0.88 to 0.97, pump 20 to 40 %, edge 1.5 to 100 ps.
  What helps is a slow growth (pump near its upper end), not a slow edge: 0.94 V, 40 %: 9.7 uA but 12 ps to 100 mV; 25 %: 16.6 uA and 7 ps.
- the record's pairread.py has ton = 8 ps and the burst ends at 11.59 ps: a slowly growing pair (35 %) then loses its seed before it has decided.
  That explains 15 to 16 uA there against 12 to 13 here (edge at 5 ps).
- cl_*.py: copies of the record's pair programs; p4pkg\: Part IV's modules under their own names for them. Their notes files were not copied.
- idea to run later if time allows: the record's joint.py takes several arms on one pair, so a tap of 2 or 4 ternary cells on one pair can be run.
- 17:38:01 u2_memory2.out: a pair used again after a pause of 3.6 ps keeps 0.08 to 0.14 uA of its last decision (a count is 54 to 80 uA): no limit.
- u2_load.out: load of n cells inside the tank (its capacitance replaces metal of the 2.83-fF tank capacitor, its conductance replaces the damping):
  one pair (m = 1) feeds at most 5 cells at 0.85 ps (208 uW) and 3 at 0.40 ps (206 uW) from 9.7 mW = 2.1 %; noise of size 1.2 %, of phase 0.6 deg.
  With the damping resistor gone the junctions get more bias (R_L x 5 mA) and the pair then rings without the pump: the supply has to be tuned again (to do).
- u3_counts_codes.out (first counted job, 2,000 taps per case): one wrong decision per 2,000 to 3,000 at 0.40 ps, none at 0.85 ps, as the normal law says.
- 17:38 started: u3_counts A (6,000 taps per case), then B, C and P4 on the second thread.
- 17:38:25 arch2\REPORT.md (17:37:39) and result_arch2.json (17:37:38, SHA-256 7EA1E51671D30CBB) exist and are used from now on: taps of 4 each decoded, less than one wrong read per token asks F = 6.7 (5.12e10 reads), 6 / 12 slots, 7.1 / 14.4 J from the supply trimmed, 9.4 / 25.1 J without a trim, 0.19 / 0.21 J at the devices; adders 0.00013 J, memory 0.079 (held) / 0.260 J (swapped), host 0.005 J. Look again before the end.
- 17:46:50 while the counted jobs run: written u2_load2.py (supply tuned to the load), u4_ops.py, u4_energy.py, u3_points.py (the unit's own points), u3_more.py (no seed; tail; sensitivity; unequal diodes),
  joint8.py + u2_joined.py (kinetic arms and pair stepped together: a ternary tap, a clock line of several cells; the record's joint.py with multiplicities), u0_record.py (A: the record's stored cases again; B: its sweeps with my integrator).
- thought to keep for U5: a tap of 4 cells saves the logic one full adder per read (248 - 184 = 64 per 256 bit products), about 0.9 fJ at 7 nm; the pairs take several hundred fJ for the same read. So the objection of Part VII holds with an ideal pump too.
- the model's pair turns 2.1 % of its direct power into wave at the cells; the best published tunnelling diode near 1 THz 0.2 %. To be said beside every number of the line pairs.
- 17:59:42 FINDING about Part IV (Section 6.3, r1_pair.out): "6.1 mA ... on balance the pair returns 0.006 mW to the pump source" was read over 11 ps = 23.67 pump periods, so direct current leaks into the
  reading. Over whole periods the same run gives 6.26 mA and +0.0215 mW: the pair takes power from the pump (t_pumpread.json). Its arithmetic of 0.07 to 0.15 mW per pair is hardly touched.
- u4_pump.out: at 38 / 42 / 43 % the pump carries 1.60 / 1.97 / 2.07 mVA and gives 0.11 to 0.12 mW: the slow, quiet reader needs 2 to 3 times the pump power of Part IV's bias.
- the pads carry a common voltage that the record left out: about 47 mV direct and 91 mV (25 %) to 142 mV (43 %) at the pump's frequency, as large as the arms' clock (104 / 151 mV). joint8.py now has the option 'even' to let it act on the strips.
- u3_counts A, B done (24 + 18 cases); C nearly done. Rule slip to report: u4_pump.py and t_pumpread.py ran for 8 and 5 s as a third process.
- 18:04:33 FIRST ENERGY TABLE (u4_table.out, u4_table.md): held weights, trimmed, less than one wrong read per token, 0.85 / 0.40 ps:
  taps of 4: 0.16 / 0.25 J without the pump, 1.3 / 3.5 mJ of pump at 2.15 THz; 1,670 / 4,330 J with the laser kind of source (0.8e-6); the card's 1.95 J at 0.075 / 0.204 % ; electronic chain 7.1 / 14.4 J.
  taps of 2: 0.13 / 0.17 J, 0.42 / 1.6 mJ, 525 / 2,010 J, 0.023 / 0.090 % ; electronic chain 5.4 / 9.4 J.
  A tap of 4 saves the logic one full adder per read (0.9 fJ), pairs and latches take 1.4 / 3.2 pJ for that read. Pairs and latches per token: 430 / 950 times Part III's whole adder tree at 7 nm.
- u2_load2.out: with the supply 30 mV below the loaded pair's threshold one pair feeds 3 cells (0.85 ps, 125 uW, 1.3 %) or 2 (0.40 ps, 138 uW, 1.45 %); at 0.94 V, above its own threshold, 5 or 3 (u2_load.out, 2.1 %).
- u3_points_main.out: 0 of 40,000 taps of 4 wrong at each friction time (0.85: 38 %, one slot; 0.40: 42 %, two slots) with fixed errors of the trimmed budget.
- queued on thread 2 after P4 and 'more': joined runs 'hold' (one thread each), u3_points unit, u0_record A. Thread 1: points main, record B, zero, sens, offset, tail.
- 18:18:52 u0_record_B.out done: every sweep of the record comes out again with my integrator at the record's own timing (edge at 8 ps): 1.08 % (its 0.82 to 1.20), 35 %: 0.48 % (0.32 to 0.63), edge 12 ps 6.0 % (5.7), phase -30 deg 2.6 % (2.6), m 5: 0.202 % of 48,000 (0.21).
- joined runs: strips held equal the record's hs_85.txt in every printed digit (fine grid). One arm and step cost 10 ms on one thread, so the ladder and line runs use the coarser grid of lane physics' t_grid8 (dx 7.3 nm, dp 1/3; count 79.55 against 80.32 uA).
- report programs: collect_pump.py -> u4_table.py -> report_pump.py -> report_tables.py -> assemble_pump.py (REPORT_new.md; becomes REPORT.md when complete).
- 18:29:07 FINDING AGAINST MY OWN ASSUMPTION (u2_joined_ladder_85.out, kinetic arms and pair together): a pair as Part IV has it on a tap of 4 cells (m 1.25) reaches only 31 / 48 mV, on a tap of 2 (m 2.5) 83 mV. The arms draw power from the strips
  (0.23 / 0.17 mS per arm, from lane physics' p3_scale8.json: free strips follow 0.834 at -9 deg / 0.848 at -7 deg) and damp the tank by a third. The counts of U3 took Part IV's pair as it is.
  Way out: cut the tank for the load (R_L x 0.61 / 0.71, supply 30 mV below the new threshold): level 190 mV again, noise 17.1 uA against 16.8 (u2_reader_cell.out).
  What the first decision leaves in the arms for the second: 0.014 and 0.025 of a count: no limit.
- The first joined ladder at 0.40 ps was stopped (it would show the same). First energy tables rest on the unloaded pair: to be redone with the loaded cell and with room for wires: K 4 with m 1, K 2 with m 2 (u4_points.py).
- u3_more: no seed 10107 and 10040 of 20,000 (mine), 2013 of 4,000 (Part IV's); at 42 % only 360 of 20,000 runs pass 50 mV without a seed (an amplifier, not a latch). sens: the points stand supply +-2 %, pump -10 to +5 %, L +-3 %, R +-10 %, phase +-30 deg.
  offset of unequal diodes: 5 % apart gives up to 8.4 uA (25 %, edge 1.5 ps), 4.3 (38 %), 1.1 (42 %).
- 18:38:46 SECOND FORM OF THE ENERGY (u4_points.py, u4_energy2.py): reader pair cut for the arms' load, with room for wires (0.8 fF at K 4, m 1; 0.4 fF at K 2, m 2). Trimmed, 0.85 / 0.40 ps:
  taps of 2: 40 % one slot / 46 % two slots: 2 / 4 slots per read, 0.130 / 0.178 J without the pump, 0.77 / 1.98 mJ of pump, the card at 0.042 / 0.112 %, laser 960 / 2,480 J.
  taps of 4: 30 % / 40 %, one slot, vote of three: 12 / 12 slots, 0.32 / 0.36 J, 3.0 / 5.1 mJ, 0.18 / 0.32 %, laser 3,750 / 6,330 J.
  The first form (u4_energy.py, u4_table.py: unloaded pair, m 1.25 and 2.5) is superseded; kept.
- u3_more tail: 0.40 ps, 25 %, m 1.25: 23 of 200,000 wrong where the normal law with the linear method's noise says 54: the estimates are on the safe side (F 3.68 counted, 3.46 estimated).
- u4_line_pump.out: the pump current goes to 6.26 mA in both integrators at fine steps; my 2.5-fs reading is 3.9 % high (corrected in u4_energy2.py).
- queued: thread 2 joined ladders at the unit's points (tags _K2, _K4) after the line runs; thread 1 u3_final.py (counts, doubled noise), u0_engines.py after record A.
- 18:53:44 SECOND FINDING FROM THE KINETIC RUNS (u2_joined_ladder_85_K2.out: 113 mV where u4_points has 196). Not the arms: the strips hang at the far end of the pair's short stub (1.33 pH). With 1.7 to 1.8 fF there the pump, at twice the carrier, reaches the junctions more strongly:
  a pair alone in the joined program (Part IV's integrator) gives 219 mV at a 25 % pump but 40 mV at 40 %; the same capacitance in the tank gives 209 and 133 mV. My integrator merged the stub into the pad (right for Part IV's own cell), so u4_points.py, u3_final.py and u4_table2.py had it wrong.
  Taking more metal out of the tank does not bring it back. A weaker pump does. New integrator pairstub.py keeps the stub; points, counts and energy to be done again with it (u4_points3.py ...). The forms up to 18:52 are kept.
- capacitance budget: latch (record: 0.3 fF onto 1.12 fF at 190 mV) and at least 0.15 fF for wires now have to fit beside the strip (u4_energy2.py). Taps of 2 at 0.40 ps then need three votes.
- lines with kinetic arms, sheet's capacitance taken out (tag _cx): one cell 105 / 149 mV (104 / 151 wanted), three cells at 0.85 ps 97, two at 0.40 ps 134; five cells at 0.94 V collapse.
- cloud folder: a new record PHOTONIC_READ_RECORD.md (17:58) read; no number for this lane.
- 19:08:26 third form under way.  pairstub.out: my integrator with the stub against Part IV's with 1.784 fF at the stub's end: levels within 4.3 mV, noise 12.68 / 12.81 +- 0.20 uA (20 %), 11.37 / 11.42 +- 0.18 (25 %).
  u4_points3.out: with the strips there the pair needs a pump of 10 to 28 % only: 0.85 ps, 4 cells, 24 %: 227 mV ; 2 cells, 10 %: 215 mV.  R_L 5.1 / 6.1 ohm, supply 0.910 / 0.915 V.
  F: the estimate at 90 mV (forms 1 and 2) was too small by 10 to 35 %.  A run that ends on the border stays small to the end, so the noise counts at the time of the read.  Checked at the true noise: 3.79 against 3.68 (3.58 to 3.80) counted, 4.48 against 4.56 (4.19 to 5.28).
  Counts at 2 to 3.5 times the noise give 0 to 13 % more F than the linear noise at the read.  The energy table takes the smaller of the two (count: lower end of the interval).
- lines on kinetic arms: 0.85 ps, three cells, 25 % pump: 106 mV (104 wanted) ; 0.40 ps, two cells, 30 % pump: 156 mV (151 wanted), 1.6 %.  15 and 20 % give less.
- 19:18:15 THIRD FORM, THE ONE THAT COUNTS (u4_points3.py, u3_raised.py, u3_linear3.py, u4_energy3.py, u4_table3.py, t_energy3.py): held weights, trimmed, less than one wrong read per token, 0.85 / 0.40 ps:
  taps of 4: 24 % one slot / 28 % two slots, one vote: 4 / 8 slots per read, 0.163 / 0.260 J without the pump, 0.89 / 3.10 mJ of pump ; 1,110 / 3,880 J with the laser kind of source ; the card at 0.050 / 0.184 %.
  taps of 2: 10 % / 26 %, one slot, one vote: 2 / 2 slots, 0.131 / 0.138 J, 0.30 / 0.73 mJ ; 376 / 912 J ; 0.017 / 0.040 %.
  pairs as readers only, clock from the published 1-THz source: taps of 2: 0.20 / 0.26 J and 0.034 / 0.22 mJ ; 43 / 280 J with the laser kind of source.
  t_energy3.out: 84 numbers, largest difference 1.5e-4 ; wrong reads within 5e-8 ; 14 of 14 operating points found again.  (Its first run put three numbers of wrong reads of 1e-8 outside: rounding in the test's own normal law, repaired.)
- u3_final3_engines.out: a decision with the strip at the stub's end, raised noise: mine 168 of 24,000 and Part IV's integrator 62 of 8,000 (0.7 chance errors), 5 of 24,000 and 4 of 8,000 (1.3).
- u3_sens3_points.out: supply +-2 %, pump +-10 %, inductance +-3 %, damping +-10 %, strip +-0.1 fF, phase +-15 deg: at worst -17 % of F (0.40 ps, 4 cells, pump -10 %).
- u2_joined_ladder_85_K2c.out: kinetic arms and the pair as set for them: 213 / -213 mV in the first decision (my circuit model: 215), -208 / -208 in the second ; the first leaves 0.029 of a count.
- 19:36:32 all runs ended.  Kinetic arms and the pair set for them, first / second decision: 0.85 ps, 4 cells 240, -253 / -249, -249 mV ; 0.40 ps, 2 cells 251, -251 / -245, -246 ; 0.40 ps, 4 cells 244, -252 / -201, -207 ; 16 of 16 signs right ; left in the arms 0.01 to 0.06 of a count.
- counts at the unit's points (u3_final3_direct_*.out): 0 of 260,000 taps wrong (8 cases).
- u0_engines_run.out: 27.1 uA again with new random numbers: Part IV's integrator 633 of 16,000, mine 3,952 of 96,000 (0.9 chance errors) ; noise 15.51 +- 0.12 and 15.69 +- 0.06 uA.  The first count (2.5 chance errors apart) was chance.
- u0_record_A_more.out: the record's own programs give their stored numbers again (largest difference 1.5e-5 ; the static latch 15 of 15 lines).
- arch2\result_arch2.json looked at again at 19:30: unchanged (17:42:14, same SHA-256).  Cloud folder: nothing new since PHOTONIC_READ_RECORD.md.
- final files: collect_pump3.py, then make_report3.py (REPORT.md, FOR_THE_PAPER.md, result_pump.json).  Marker files go1.txt, go2.txt and the draft REPORT_new.md, all mine, were removed.
