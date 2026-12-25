# Notes of the physics check, round 1 (model work, Part VII)

23 December 2026. Subagent "physics" (Claude Opus 5.6). First sitting of this folder: it was empty at 21:10 JST.

- 21:10 start. Read: PLAN.md (both parts), plan_values.json, result_schema.md, mirror\REPORT.md, mirror\design_choice.json, gain\REPORT.md,
  contact\physics\REPORT.md and sources.md, its programs p1_kinetic.py, p1_cell.py, p1_bits_kin.py.
- 21:11 notes begun.

## Plan of my own work
1. first form of REPORT.md (from what the earlier kinetic check left about the mirrored cell)
2. P1: own kinetic solver for a mirrored arm with any level on each S gate; test against p1_bits_kin.py; own linear fluid line, test against mirror\lin.py
3. P2..P6: web reading and short calculations
4. packages compare at the end
- 21:19 P1 programs written: kin_arm.py (kinetic arm, any level per stretch, complex frequency, side contact as an exchange), fluid_arm.py (abrupt-edge fluid line),
  p1_tests.py/.out. T1 repeats four stored numbers of contact\physics (3.501, 4.655, 2.927, 4.143) exactly. T3: with one density everywhere kinetic = fluid to 4 digits at very frequent collisions,
  the side contact included, but only if the electrons that leave take their momentum with them.
- first version of fluid_arm.py had twice the viscosity (V = g0 + 2 S); corrected before any use.
- p1_edges.out: the plan's fluid with 10-nm edges loses extra energy at density steps, and the loss grows when the edge is made narrower (viscous stress nu h d(q/h)/dx). So 'abrupt edges' is not a limit of the plan's model.
- first run of p1_arm.py main: odd poles good, even poles failed (Muller started at a bad place, drive 'V' even couples badly) -> run again with drive Si and start values from t10_modes.log.
- the web tool stores a fetched PDF in its own cache (.claude\projects\...\tool-results); I read the text from there with the earlier check's pdftext.py and keep no copy.
- P2, Barcons Ruiz et al. read at the source (arXiv 2301.07399, text and supplement): plasmon lifetime 0.5-1 ps = 1/Gamma, amplitude, at 4.25 THz, both devices (Fig. S6, Suppl. Note 5). tau = 0.44 ps (device 1, near gate) and 0.30 ps (device 2)
  = momentum relaxation time worked out FROM that damping (Table S1). By their Eq. (S8) Gamma = 1/(2 tau): 0.88 and 0.60 ps. So both quotes hold, they are two quantities.
- 21:21 p1_arm_scale.out/.json complete. Kinetic D at the plan's lengths against the model's linear D (1 THz, form V, 353 K): M0 c220 0.63, MC1 0.64, MC2 0.51, MC3 0.59. All lengths x 0.90 (MC1, MC3) or 0.88 (MC2, M0): same angle as the model, D 0.98, 0.95, 1.01, 0.77 of it.
  Largest kinetic D: MC1 3.91 at x 0.83, MC2 3.32 at x 0.785, MC3 3.73 at x 0.82, M0 c220 2.05 at x 0.91.
- side contact: M0 none / c50 / c220: model 2.981 / 2.975 / 2.584, kinetic 2.328 / 2.162 / 1.626. In the kinetic picture the electrons that leave take their momentum with them; the plan's shunt does not have that.
- idea to check: the sheet is 0.686 um wide. Standing wave ACROSS the width with both edges alike: s/W = 2.04 THz (model speed), next to the even resonance of the closed cell and to the second harmonic. Not in the 1-D model.
- 21:27 p1_strip.out: side contact as a rough absorber at the two edges of a 686-nm sheet. Extra friction X at 1 THz: 0.15 (t 0.25), 0.26 (0.445), 0.32 (0.55), 0.41 (0.73), 0.54 (1.0) per ps, against 1.18 per ps bulk; the uniform exchange I first used took 0.78. Rough etched edges with t = 0.5 turn 0.85 ps into 0.68 ps at this width.
- 21:27 p1_contact.out/.json: D kinetic at the plan's lengths, no contact / density exchange only / + strip's momentum loss / full exchange: M0 c220 2.328/2.103/1.927/1.626; MC1 2.719/2.615/2.505/2.300; MC2 1.459/1.424/1.372/1.273; MC3 2.450/2.350/2.245/2.048.
  With the strip's loss: largest D 2.53 (x 0.911), 4.43 (0.836), 3.98 (0.789), 4.29 (0.825). The model's angle between the two bits comes back at x 0.922, 0.911, 0.907, 0.907 with D 2.51, 3.87, 2.50, 3.66 (= 0.97, 1.07, 1.00, 1.06 of the model). [by linear interpolation in the printed rows]
- 21:27 p1_2d.out: two-dimensional sheet with contacts on its side edges: D 0.6 to 0.9 % larger than with the 1-D shunt; size uniform across the width within 0.3 % at 1 THz. At 1.6 to 2.2 THz the even wave does ring across the width (largest/mean 1.3 to 1.9, up to 4 where the mean is small); one wavelength across 686 nm is 1.82 THz (kinetic-like speed), 2.04 THz with the model's speed.
- P2: Xu et al. (nano-THz, 0.5-1.5 THz, 300 K, hBN encapsulated, 1.1e12, back gate far): plasmon lifetime 0.75 ps (0.72 in Fig. 3d) = 2/Gamma_d -> momentum time 0.36-0.38 ps; 1.8 ps at 170 K; 4.75 ps at 55 K. Read: arXiv 2311.11502 text (web tool's cache). PMC page was behind a robot check: left alone.
- 21:31 P5 p5_strip.out/.json (field, 5/5/5): strip over the last l1 nm of cell 1 and under l2 nm of cell 2: density asked for in cell 2 per swing in cell 1: 60/60 0.159, 110/110 0.180, 136/60 0.306 (-10.3 dB), 200/60 0.395, 300/60 0.495; with 2 nm over cell 1: 110/60 0.335, 200/60 0.478. Parallel plates alone 0.200, 0.200, 0.362, 0.455, 0.556. Lead 0.1 fF/um: 0.395 -> 0.370.
- 21:31 P5 p5_chain.out/.json (two arms and a strip solved together): see file. Strip under the closed end of cell 2 works, strip at its node does not. The strip takes 2 to 9 % of the power. But the clock loses its hold on the stretch the strip covers.
- P2 sources read so far: Barcons Ruiz 2023, Xu 2024, Purdie 2018 (PMC), Caridad 2024 (PMC), Principi 2014 (abstract), Chen 2008 (abstract + search text). P3: Sun, Basov, Fogler 2022 (ar5iv, first 100000 characters).
- P6 sources seen as search results: Asada & Suzuki review 2021 (0.7 mW at 1 THz, RTD array), Mei 2015 (InP HEMT amplifier 9 dB at 1 THz), JPL multiplier chains (> 1 mW at 0.9 THz, 0.7 mW at 1.6 THz), UTC-PD 10.9 uW at 1 THz, GFET mixers 29-34 dB loss at 200 GHz, Schottky mixers at 1.2 THz 10.5-15 dB and 2800-6000 K DSB.
- 21:33 P3, the size of the nonlinearity. The plan's equations (Part VI, App. A.1) take the mass from the REST density under the S gates only (m = sqrt(h_s)); a quick swing of the density does not change the mass. That is a fluid of constant mass (Galilean).
  Sun, Basov, Fogler (PNAS 2018, arXiv 1704.07334, ar5iv text): second-order weight in the hydrodynamic regime D_h = -(1/2)(e^3 n/m^2)(1 - C_ise), C_ise = 1/2 for graphene -> HALF of a constant-mass fluid; collisionless regime at low T: half of that again.
  Mikhailov (arXiv 1102.5216, ar5iv): parabolic 3 n e^3 q^4/(2 m^2 w^4), graphene 3 e^3 g q^4 v^2/(32 pi hbar^2 w^4). Put n = g kF^2/4pi, m = hbar kF/v: ratio 1/4. The two sources agree.
  Own check: uniform squeeze along x of a Fermi circle by delta: Drude weight along x changes by delta x 1 (constant mass), 1/2 (many collisions, D ~ sqrt n), 1/4 (no collisions; integral pi - 3 pi/4).
  So everything that lives on the quadratic term (pump at 2f, second harmonic as pump, D3(c)) should need a 2 to 4 times larger pump than the plan's model says. Idea: check it by a nonlinear kinetic run (Fermi contour) of the arm.
- 21:36 p1_thermal.out/.json (running, first parts done). THERMAL SPREAD: electrons of different energy have different mass; collisions among them (0.083 ps) turn a part of the current into heat. Two-part form of Sun et al. 2018 / Xu et al. 2024 Eq. 3.
  At 353 K, density 1: D_k 0.903, D_h 0.771 -> extra rate 0.55 - 0.67i per ps: friction time of the current 0.64 instead of 0.85 ps, inertia x 1.107. Not in the plan's model, not in my first kinetic runs.
  With it the largest D: M0 c220 2.23 at x 0.863, MC1 4.02 at x 0.809, MC2 3.53 at x 0.751, MC3 3.87 at x 0.795 (without it 2.53/0.911, 4.43/0.836, 3.98/0.788, 4.29/0.824).
- 21:36 HOT ELECTRONS: arms cut for 353 K; when the electrons are hotter D and its angle: MC1 353 K 4.02 (51 deg), 450 K 4.10 (70), 550 K 3.91 (91), 650 K 3.34 (112); MC2 3.53 (31), 3.67 (59), 3.28 (88), 2.48 (115); M0 c220 2.23 (23), 2.35 (58), 1.96 (93), 1.38 (121).
  p6_numbers.out: sheet power 4.0 to 5.1 kW/cm^2 at the working clocks (linear, kinetic). With 2.5 ps cooling (Tielrooij 2018 for hBN at room temperature) the electrons go to about 600-680 K in the burst. So the phase of the wave turns by 40 to 100 deg while the burst heats the sheet.
- P2: phonon limit: Park et al. 2014 (ar5iv): optical/zone-boundary phonons 30 % (LDA) to 50 % (GW) of the resistivity at 300 K (at 2.86e13); Purdie 2018: 32-33 ohm measured/calculated at 290 K.
- P3 names found: parametron (Goto), adiabatic quantum flux parametron (Takeuchi review 2022), Josephson bifurcation amplifier (Siddiqi 2004; Vijay 2009), internally pumped OPO (Lodahl, Bache, Saffman 2001; Bache 2002), Kerr symmetry breaking (Del Bino 2017), temporal control of graphene plasmons (Wilson, Santosa, Min, Low 2018), luminal metamaterial (Galiffi 2019), entangled plasmons / parametric thresholds (Sun, Basov, Fogler 2022), adiabatic amplification (Sun 2016).
- 21:41 REPORT.md second form (all six points answered from what is known now) and sources.md written. p2_poles.out: decay time against friction time.
- next: nonlinear kinetic run of the arm (Fermi contour, T = 0) for the strong clock; if time allows a pump test with it.
- 21:49 kin_nl_test.out (nonlinear kinetic program, whole arm, clock 0.01): |y1 - y0| 2.7651 / 2.7569 / 2.7600 on grids 4 nm x 24, 3 nm x 32, 2 nm x 48 angles; linear program with abrupt edges 2.6823. So 4 nm x 24 is good to 0.3 %.
  (The third row of that test had unequal bits in the two halves of one arm. The plan's arm never has that: both halves carry the same bit. Row not used.)
- 21:49 p1_strong_fluid.out: lane C's program repeats its D: MC1 0.155 -> 0.4302, MC2 0.165 -> 0.2813; share of the weak-clock D (first slot, 100 cells): M0 c220 0.36, MC1 0.72, MC2 0.67, M0 none 0.37.
- own derivation, second-order answer of a plane wave (leading order in q): constant-mass fluid 3/2, graphene with many collisions 3/4, without collisions 3/8 (units q b1^2/w). So 1/2 and 1/4; the pump at 2f has the same factors (checked for w3 = w, 2w - w).
- 21:50 p6_load.out/.json: load that a balanced line sees at the two clock gates (0.686 um): MC1 bit 0 219+482i ohm, bit 1 165+84i; MC2 351+442i, 256+64i; M0 c220 273+109i, 140+120i. Power per arm at the working clock: MC1 6.1 uW (bit 0), 37.3 uW (bit 1); MC2 9.7 / 32.2; M0 20.0 / 26.1. So the arm's bit pulls on the clock, and the sheet is hotter with bit 1 (MC1: 1.2 against 7.2 kW/cm^2).
  Check passed: electrical power = work on the density (6.1 = 6.1 and so on).
- p1_strong_kin.out, first arm: MC1, lengths x 0.924, zero temperature: D 0.2967 / 0.4319 / 0.5461 at the clocks 0.075 / 0.115 / 0.155 = 0.96 / 0.91 / 0.85 of the weak clock (model 0.90 / 0.81 / 0.72); largest speed 0.61 v_F at 0.155 (model 0.75 to 0.81 v_F).
- p1_strong_sh.out (running): 2-THz density over the square of the 1-THz density, unbiased cell: model 2.12 at a weak clock, kinetic (x 0.86) 0.64.
- 21:52 p1_strong_kin.out complete (zero temperature, 0.85 ps). D kinetic (share of the weak clock) against the model (share), largest speed in v_F:
  MC1 x 0.924, clock 0.155: 0.546 (0.85) against 0.430 (0.72); 0.61 against 0.75
  MC2 x 0.922, clock 0.165: 0.353 (0.83) against 0.281 (0.67); 0.62 against 0.80
  M0 c220 x 0.930, clock 0.140: 0.2505 (0.71) against 0.1326 (0.36); 0.70 against 0.71. The angle between the bits closes from 32 to 27 deg (model 33 to 18).
  So the loss at a strong clock is to a large part a property of the plan's constant-mass law, above all in M0.
- 21:52 second harmonic at equal resonance (kinetic lengths x 0.88 to 0.90): 0.70 to 0.75 against 2.12 of the model: 0.33 to 0.35.
- 21:55 p1_strong_sh.out/.json complete: 2-THz density over the square of the 1-THz density (middle, clock 0.01, unbiased cell, kinetic lengths x 0.88): model 2.12; kinetic with collisions 0.0083 ps 1.31, 0.083 ps 0.70, 0.83 ps 0.43. Ratios 0.62, 0.33, 0.20 (theory without the pressure part: 1/2 to 1/4).
- 21:55 p3_pump_fluid.out/.json: pump at 2 f on the S gates (inner +, outer -), passive middle, small odd seed, the plan's model: decay rate of the odd wave without pump 0.76 per ps; with a pump at most 0.13 per ps lower (0.10 at 2 x 1.06 THz, speed 0.65 v_F), and at 0.20 the speed is above v_F. No growth. Agrees with lane D (passive middle: no gain).
- read (search texts): Konczykowska et al., Electron. Lett. 55, 242 (2019), DOI 10.1049/el.2018.7545: 212-Gbit/s selector, 240 / 730 mV differential at 0.5 / 0.8 W; Hersent et al. 2022, DOI 10.1109/LMWC.2022.3161706: 108 GHz, > 2 V differential. Yao et al., Nat. Photonics 12, 22 (2018): difference-frequency plasmons 4.7 to 9.4 THz. Tollerton et al., Sci. Rep. 2019: second-order conductivity three orders below what experiments implied. Principi et al., PRB 99, 075410 (2019). Yoshioka et al., Nat. Electron. 7, 537 (2024): 4 K, 1.2-ps packets, 35 % conversion. De Fazio et al., arXiv:2601.16604: CVD graphene, 0.05 to 0.13 ps, 6 K.
- pages of nokia.com (403), hal-cea (access denied), pmc (browser check): left alone.
- 21:57 p1_strong_kin40.out complete (friction 0.40 ps, zero temperature): D (share of the weak clock), largest speed: MC1 0.155: 0.3005 (0.95), 0.50 v_F; MC2 0.165: 0.1923 (0.94), 0.49; M0 c220 0.140: 0.1284 (0.92), 0.52.
- 21:57 p3_pump_kin.out (running): 2 x 0.94 THz: decay rate of the odd wave 0.80 per ps without pump, 0.81 / 0.86 / 1.00 / 1.02 with pump 0.025 / 0.05 / 0.10 / 0.20: the pump costs, it does not help.
- p1_hot.py started: electron temperature bit by bit, with the heat that leaves through the side contact.
- 22:00 kin_nl2_test.out: nonlinear program against exact second-order theory: first order 0.9992, second order 0.9960 on the working grid (4 nm, 24 angles), 0.9988 to 0.9990 on 48 angles. PASSED.
- 22:00 p1_hot.out/.json complete. 0.85 ps, 2.5 ps of cooling, best lengths: MC1 419/611 K, D 4.02 -> 3.14 per clock, turned by 49 deg; MC2 476/618 K, 3.53 -> 2.12, 72 deg; M0 490/558 K, 2.23 -> 1.40, 71 deg. 0.40 ps: MC1 2.34 -> 1.98, MC2 1.83 -> 1.38, M0 1.04 -> 0.87.
- 22:00 to 22:17 p3_pump_kin, p3_pump2_fluid, p3_pump2_kin complete: pump at 2 f, passive middle: no growth. Model: 0.763 per ps without pump, best 0.635. Kinetic: 0.795 without pump, best 0.714.
- 22:10 REPORT.md third form written; then every number compared with its output file (corrections: 18.5 %, strip 200/60 for 10 dB, M0's gate current, phase errors, the reference of the contact's resistance).
- 22:12 p3_contact.py: sheet of 315 nm, S gates over all of it, source end ideal (density held, electrons enter with the drift) or metal, drain end with a held current, zero temperature.
  test: ideal end, no drift = closed cell of twice the length (1.032 THz, 0.795 per ps, both). hydro: collisions 0.010 ps, no friction: change of the rate by a drift 0.1/0.2/0.3: +0.158/+0.315/+0.475 per ps; exact formula of the Dirac fluid (own derivation, c = +-s + u/2 for small u) +0.159/+0.323/+0.493; constant mass +0.316/+0.625/+0.918. PASSED.
  first try failed: ideal end at a drift of 0.45 (mirror rule gives negative numbers), finer grid with +-0.45.
- 22:20 p3_contact_wave: rate of the quarter wave at drift 0/0.10/0.20/0.30: ideal end -0.795/-0.652/-0.535/-0.450 per ps; perfect metal contact -4.08/-3.99/-3.97/-4.01; metal of 150 ohm um: no 1-THz wave left, what rings at 2.1 THz decays with 4 to 6 per ps.
- 22:23 p3_contact_dc: the lead must add E_F (0.806 b + 0.025 b^2 + 0.118 b^3): 58.7 ohm um at rest, +3.7 ohm um per v_F of drift (lane D's arithmetic 57.2 and -8.4). Same on 4 nm x 24 and 2.5 nm x 48.
- literature: Svintsov, Vyurkov, Ryzhii, Otsuji 2013 (arXiv:1310.3963, ar5iv): s+- = u/2 +- s for degenerate graphene, increment smaller than in semiconductors. Crabb et al. 2021 (arXiv:2106.01296): the same, growth u/(2L), threshold L/tau. Dong et al. and Zhao et al., Nature 594 (2021): drag of plasmons by a drift measured (wavelength 3.6 %).
- lane C's G4 (fluid with graphene's law): threshold 0.48 (friction on the momentum) or 0.43 v_F (on the velocity). My run is the kinetic check of it.
- caveat found: measured Drude weights of graphene lie above the non-interacting value, most at low density (Xu et al., arXiv:2601.10493, accepted by PRL in Nov 2026, abstract; theory: Abedinpour et al., PRB 84, 045429, 2011). Waves are then faster than with v_F = 1.0e6 m/s: 10 % more weight = 5 % more length.
- 22:28 p3_pump3_kin.out: kinetic, side contact 220 nm x 0.88: decay 0.930 per ps without pump, best 0.824 (pump 0.05 at 2 x 1.06 THz). No growth.
- 22:30 p3_contact_fine / high: ideal end, 0.85 ps, collisions 0.083 ps: rate at the currents 0/0.1/0.2/0.3/0.35/0.40: -0.795/-0.652/-0.535/-0.450/-0.424/-0.412 per ps (finer grid at 0.30: -0.448): no threshold up to 0.40. Collisions 0.0083 ps: threshold at 0.45 v_F (lane C's fluid with graphene's law: 0.43 to 0.48). Collisions 0.83 ps: -0.197 at 0.30. Friction 1.7 ps: -0.115 at 0.30; 0.40 ps: -1.211 at 0.30. Runs at 0.45 and more fail with 0.083 ps.
- the contact's resistance for a small wave at 0.30 v_F: 72.8 x (0.806 + 2 x 0.025 x 0.3 + 3 x 0.118 x 0.09) = 62 ohm um. "Density kept" against an end without losses: constant mass 72.8 b, graphene 72.8 (b/2)(1 - b^2)^(-5/4): 21.8 and 12.3 ohm um at b = 0.30.
- 22:32 both packages compared: 601 of 601 and 665 of 665 files, no difference; no __pycache__ anywhere.
- 22:34 REPORT.md last form, sources.md complete.

## Two derivations used in the report

Units: rest density 1, v_F = 1, force F per electron over the rest mass, wave exp(i(qx - wt)), b1 = size of the first-order drift, n1 = q b1 / w. Leading order in q (no pressure).

1. Second-order current J2 of a plane wave, in units of q b1^2 / w.
   - Constant mass: dt u + u dx u = F. Second order: -2iw u2 + iq b1^2 = 0, u2 = 1/2. J2 = n1 u1 + u2 = 1 + 1/2 = 3/2.
   - Graphene, many collisions: momentum n^(3/2) b, its flux n^(3/2) (1/3 + (3/4) b^2) to second order in b.
     dt(b2 + (3/2) n1 b1) + dx((3/4) b1^2) = n1 dt b1, so b2 = -1/4. J2 = 1 - 1/4 = 3/4.
   - Graphene without collisions: Boltzmann equation of the Fermi line to second order: 3/8. (Same ratios as Sun, Basov, Fogler 2018 and Mikhailov 2011: 1/2 and 1/4 of the constant-mass fluid.)
   - Pump at 2w with the wave at w: the product of the pump and the conjugate wave gives the same factors (checked for w3 = w).
2. Waves on a drift b in graphene's fluid (exact in b). g = (1 - b^2)^(-1/2). Momentum density n^(3/2) g1, g1 = g^(1/2) b; its flux n^(3/2) g2, g2 = g^(1/2) b^2 + g^(-3/2)/3; force of the gates -(G/2) n dx n.
   With db = (c - b) dn (continuity), c = w/q:   -g1' c^2 + c (-(3/2) g1 + b g1' + g2') + (3/2) g2 - b g2' + G/2 = 0.
   Small b: c = +- s + b/2, s^2 = (1 + G)/2. Constant mass: c = +- s + b.
   Quarter wave, density held at the source, current held at the drain: size per round trip times c+/|c-|, round trip L/c+ + L/|c-|.
   The program's function `speeds` in p3_contact.py solves this equation.
