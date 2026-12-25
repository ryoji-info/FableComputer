# Notes, lane B (Part VI's second code), model work of Part VII, round 1

Subagent "second" (Claude Opus 5.6), 23 December 2026. Times are JST.

## Log

- before 16:33 read: PLAN.md, plan_values.json, result_schema.md, with_gpu.py; contact\second2 (REPORT, ROWS, modules, driver), contact\second
  (REPORT), Part VI's Appendices A and C, the package's phase code and recount.py, the reference's programs named in the brief and its
  report. Nothing run, nothing written.
- 16:34 folder is empty. PLAN.md read again (its time line was corrected at 16:35, nothing else changed).
- 16:40 start of the build. No compiler on this PC, no numba. PyTorch ships NVIDIA's runtime compiler (nvrtc64_120_0.dll), so the long
  runs can use one kernel of my own instead of about 60 small PyTorch operations per step.

- 16:44 `t0_quick.py`: the new module without its additions equals the contact test's fast engine to rounding (12 rows, R 0 / 57.2 / 150, clocks 0.120 / 0.400).
- 16:49 `lin2.py study` (linear, my own time step, level 0, quarter cell, W = 1 um), file `lin2_study.json`. Two findings, both repaired before any run in time:
  (a) Part VI's y (density of the last grid cell) has 1.37 / 1.51 / 1.67 times the reference's noise at R = 0 / 57.2 / 150. The excess mean square is the
  same for the three contacts and grows with the number of cells: it is the density that the random stress of the last grid cells makes there, no wave.
  The density of the wave at the wall, V/(K + nu s), has 1.0001 / 1.0003 / 1.0008 times the reference's value. So the read of rows with noise uses that (decision 6).
  (b) While fluid flows out at x = 0 the contact test's end condition continues the stress from inside to x = 0. A random stress on the first faces
  then does work on the cell: 7.0 / 3.5 / 2.3 times too much noise. Without a random stress on the first 10 faces (15 nm): 1.065 / 1.020 / 1.009 with fluid
  flowing out, 1.000 / 1.000 / 0.999 with fluid flowing in (decision 3). The end condition itself is not touched, so that the bridge sets differ from
  this morning's rows by the noise only.
- 16:54 `lin2.py mirror`, file `lin2_mirror.json`: mirrored arm at rest, W = 1 um, level 0: 0.005821 (none), 0.005821 (c50), 0.005795 (c220).
  `..\mirror\fdt_mirror.json` was there by then (made 16:33, opened by me 16:55, after my own values): 0.0058207, 0.0058204, 0.0057946.
- 16:58 seed formula and decisions 3 and 6 written, before the first run with noise.

## Seeds (written before the first run with noise)

seed of a row = 700,000,000 + 10,000,000 x S + 1,000,000 x kind + 10,000 x (index of the clock in the set's list) + 10 x (pair number from 0) + arm (0 = A, 1 = B).
S: QB0 0, QB150 1, QV150 2, M50 3, M220 4, MC1 5, MC2 6; test 5: 90; test 6: 91. kind: 0 tuning rows, 1 test rows at scale 1, 2 test rows at scale 2, 3 step 4b (scale 0.5).
A row's random numbers come from `numpy.random.default_rng(seed)`: one 63-bit start state per grid cell ("lane"), then a xorshift64* generator per lane.
The driver stops if two rows of all sets have the same seed.

## Decisions taken before any run (reasons in the report)

1. Two programs for the same scheme: `cell2.py` (PyTorch arrays, runs on the processor) and `cell2_gpu.py` (one kernel, graphics card).
   Test 6 compares them.
2. Thermal noise, strengths (derived below). Random numbers are held for 8 steps (0.0092 time units, 1/438 of a carrier period), the random
   voltage of a series contact for 32 steps (1/109 of a carrier period, white up to about 50 THz; the classical limit k_B T / h is 7.4 THz).
3. No random stress on the faces that are walls or ends (x = 0 of a quarter cell, x = L, both ends of a mirrored arm). The stress there stands
   for half a grid cell. Also none on the first 10 faces (15 nm) at the source end of a quarter cell (finding (b) above). A mirrored arm has no such end.
4. Read: least squares over one carrier period as in Part VI (constant, 1 THz, 2 THz), but on the mean of y over each block of 32 steps instead
   of one sample per block, because one sample per block folds noise from 109 times the carrier into the read. The mean's factor
   (1 - 1.3e-4) and its time shift are taken out. Both reads are stored.
5. Largest fluid speed of rule 9 as the plan says: largest |q/h| in the grid cells after every step. Stored beside it: the largest speed
   averaged over 33 cells (49 nm), because with random forces in every grid cell the first number contains noise of the grid.
6. Which read counts: the density of the wave at the wall ("wave", class Wall in cell2.py): from the total momentum flux at the wall, V = m K (h_face - h_ref) - (m/h) P,
   the density h_w is found that a wave without random stress has there. Without noise this is Part VI's y itself (to the accuracy of the grid; checked in test 5);
   with noise it is the reference's reading "pres / wave", which the plan names for test 5. Used for all rows of stage 3, noise-free ones too. Part VI's y
   (density of the last cell) is read from the same rows and stored beside it ("cell"), and the report counts both ways.
7. The random current of the shunt takes a second number from the lanes under the contact of that row only, so that a row does not depend on the other rows of its batch.

## Thermal noise: strengths

Energy of the cell in units of n0 LU W m* SU^2 (W the width): E = integral of [ m K (h - h_ref)^2 / 2 + m q^2 / (2 h) + m tau_ee P^2 / (2 nu0 h) ] dx.
theta = k_B T / (n0 LU W m* SU^2), m* = hbar k_F / v_F at n0 = 10^12 per cm^2; 353 K.

- friction: dq/dt = - q/tau + f. In equilibrium <q^2> dx = theta h / m. So <f f'> = 2 theta h / (m tau) delta(x-x') delta(t-t').
- viscosity: dP/dt = [nu0 h du/dx - P]/tau_ee + s. In equilibrium <P^2> dx = theta nu0 h / (m tau_ee). So <s s'> = 2 theta nu0 h / (m tau_ee^2) delta delta.
  Loss: d/dt [m q^2/(2h)] from dP/dx plus d/dt [m tau_ee P^2/(2 nu0 h)] = - m P^2/(nu0 h), so this pair is the right one.
- series contact: m K (h - H0) = - Z (q - J) + v, <v v'> = 2 theta Z delta(t-t').
- shunt: dh/dt + dq/dx = - G phi + c, <c c'> = 2 theta G delta(x-x') delta(t-t').
- noise scale n: all amplitudes times n, theta times n^2, W = 0.686 um / n^2.

On the grid (cell dx, numbers held for s steps of dt): standard deviation of the rate = sqrt(strength / (dx s dt)), of the voltage sqrt(2 theta Z / (s dt)).

---

# Second sitting (new subagent "second", Claude Opus 5.6), 23 December 2026, start 18:07 JST

- 18:07 to 18:12 read: PLAN.md with its added part (18:05), plan_values.json, result_schema.md, with_gpu.py; all files of the first sitting in this folder; contact\second2
  (REPORT, ROWS, contact_second, contact_fast, drive2), contact\second (REPORT, first half), Part VI's Appendices A, C, D; contact\ref\noise_fdt.py and .log, third_fast.py;
  contact\ref2\third_swing.py, clock_noise2.py; mirror\fdt_mirror.json. design_choice.json is not there yet.
- 18:10 hashes of all files that the first sitting left: `first_sitting.sha256`. None of them is changed from here on. There is no log of the first sitting's runs of stage 1 in the
  folder, only the raw arrays and the two .json files. So nothing of stage 1 is taken over on trust: all six tests are run again with the new module (they are cheap on the card).
- Strengths of the thermal noise derived again on paper (energy, dissipation, fluctuation): the same as in the first sitting's section above. theta (W = 1 um) = 8.3206e-6 by hand.
- 18:15 tests 1 to 4 run again with the extended module on the card (raw2\t12, t3, t4; logs\stage1b_held.log); 1, 2 and 4 pass as before.
- 18:21 test 3 looked at read end by read end (t3_detail.json, logs\t3_detail.log). The first sitting's 15.0 % and 12.5 % (and the same numbers of my stage1b.py) are the largest difference of the
  five read ends divided by the SMALLEST size of the five; the last two read ends lie after the end of the clock window, where the wave is small. Read end by read end the arm differs from the
  quarter cell with the density form by 2.9 % (bit 0) and 2.6 % (bit 1) of the phasor, -0.97 % and -0.87 % in size, -1.6 and -1.4 degrees; from the pressure form by 0.08 % and 0.04 % (at most 0.19 %
  at any read end); from "density given, no stress, in both directions of the flow" by the same 0.08 % and 0.04 %.
- Decision 8 (read, part A of the added plan). Checked on paper and on the noise-free rows: decision 6 and part A are the same physics but not the same formula.
  (1) Part A's formula as written gives y + c x (phasor of the clock's swing h_ref - h_s at the wall), c = nu^ s/(K + nu^ s) = 0.0290 + 0.0494 i at density 1. Reason: the stress belongs to the whole
      change of the density, y + swing, and not to y alone. So the sentence "without noise this read equals Part VI's y to the accuracy of the grid" does not hold when a clock lies on the gate over
      the wall: the difference is 0.057 times the clock (0.023 at the clock 0.400). The term is the same for both bits, so it drops out of the difference port, and in the sum port it only shifts the
      axis values of CARRY and OR; margins, F, counts and the wave for unequal bits do not change. Sizes and the angle do.
  (2) Part A takes h_s in the stress term, decision 6 the density of the moment.
  Main read of all files from here on: the formula as written in part A (key "plan"; both codes must use the same). Beside it: Part VI's y (key "part6"), part A's formula without the swing term
  ("plan_y") and decision 6's read ("wave").
- Seeds: S = 92 test 5 on 240 cells (quarter) and 480 (mirror) and the rows of test 4; S = 93 test 5 on twice the cells; S = 7, 8, 9: QB0, QB150, QV150 with the pressure form of the source end.
- 18:10 slip against rule 4: while making first_sitting.sha256 a file was written to the temp folder of Windows for a moment, copied here and removed at once.
- 18:22 to 18:36 test 5 with the read of part A on both grids (raw2\t5q_*, t5m, t5f_*; logs\stage1b_noise240.log, stage1b_noise480.log, stage1b_read4.log; stage1b.json). Quarter cell, twice the cells over the
  plan's grid: density form 1.026, 0.997, 1.003; pressure form 0.987, 0.987, 0.998 (one standard deviation 0.0095): the read at rest does not change with the grid. Against the reference the density form at
  R = 0 fails on both grids (1.048 and 1.075), everything else passes. The density of the last cell grows by 16 to 25 % from one grid to the other.
- 18:30 linear noise of the mirrored arm on 960 cells (lin2_mirror_960.json, logs\lin2_mirror_960.log): 0.005819, 0.005604, 0.005650 (none), 0.005793, 0.005591, 0.005629 (c220); on 480 cells 0.005821, 0.005609,
  0.005651, 0.005795, 0.005596, 0.005630. The same to 0.1 %.
- 18:24 the reader of driveb.py on this morning's rows of the same code: 76 numbers of contact\second2\result_second.json come out again without any difference (logs\driveb_check.log).
- 18:28 mirror\design_choice.json exists. It is not opened before the five sets are done (the brief says so).
- QB0 with the density form: part A orders this form for the bridge sets, test 5 fails for it at R = 0 by 5 %. It is run and labelled so; the pressure form, which passes, is run beside it (extra keys).
- 18:47 test 6 on the card (t6b.json, logs\t6b_gpu.log): 15 rows of three slots with noise and switching bits, card against processor. 14 rows live on both: largest difference of any recorded number 8.5e-14, of the
  read phasors 7e-16. One row (mirrored arm, 150 ohm um side contact over 220 nm, clock 0.24, twice the noise, 1-THz and form V) runs out of density on both devices in the same block (151 of 4759); up to 40 blocks before
  its first number that is not finite the two devices agree to 5e-12. Passed.
- 18:48 to 18:51 my first job of stage 2 (held_01) was stopped by me while it waited for the card; it had not begun. Its job file and log were removed. Reason: every job waits for one of the other code's jobs, so the steps
  held, tune, choose, test, less now run in one hold of the card (driveb.py chain), at most about 14.5 minutes; the choice of each set is written to its file before its first test row, as before.
- 18:57 to 19:09 one hold of the card (logs\chain_main1.log, 711 s): held states (152 rows, held_second.json), tuning rows of all sets with the pressure forms (288), choices frozen for M220, M50, QB150, QV150, QB0,
  their test rows (1,280) and step 4b for QB150 and QV150 (256). SHA-256 of each file in the log. result_second.json written 19:09:29.
  M220 works (clock 0.140, 0/0/0 wrong at scale 1, F 6.3), M50 works (clock 0.100, 0/0/0, F 3.5), QB0 works (0/0/0, F 8.9), QB150 fails (41/14/23; 0/0/0 at half the noise), QV150 fails (230/137/128; 49/24/16 at half).
  At scale 2 (0.17 um) rows run out of density: M220 93 of 128, QB0 44, M50 11, QV150 2, QB150 1. By the rule these rows failed and their pairs are not counted (failed_rows.py lists them).
- 19:09 mirror\design_choice.json opened (once), after the five sets.
  status READY; designs MC1 and MC2 written into designs_C.json by hand (19:10): arm lengths 255 / 50 / 110 nm, contact l_c 250 nm, g_c 0.8248, form V; five clocks each. Both can be run by this code.
- 19:10 cell2b.phasor: the second read Z_plan_y now uses the exact divisor K + nu^ s/h_s and nu^ s/h_s for the swing; at h_s = 1 (all sets so far) it is the same as before. The main read is not touched.
- 19:11 linear noise at rest of lane C's arms from this code's own step (restC.py lin): MC1 bit 0 came out 26 % under lane C's value, the three others within 2.3 %.
- 19:11 next hold of the card asked for (second_main2): noise at rest of MC1 and MC2, tuning, choice and test rows of MC1 and MC2, test rows of the pressure forms.
- 19:14 lin_port.py: the linear noise by two ways (random sources in every cell; Nyquist's formula at the ends). Without viscosity both are the same to 0.02 % in all seven states. With viscosity they differ by up to 1.9 % for M0 and
  5.6 % for MC1, because the model's viscous force is not a pure loss at a step of the rest density.
- 19:18 FOUND: the 26 % come from the stiffness K in the time step. Part VI's polynomial Kpoly was fitted on rest densities 0.5 to 1.5. Design MC1 puts S gates at 2.0; there the polynomial gives 0.3369 in place of 0.2240 (50 % too
  large; t_kpoly.py, logs\t_kpoly.log). All other sets stay within 0.5 to 1.5, where the error is below 2e-6: M0 0.8 to 1.4, quarter cell the same, MC2 0.7 to 1.5. So only MC1 is hit.
- 19:18 the chain second_main2 got the card 40 s before I knew this. The other code was waiting for the card already, and MC2 and the pressure forms in the same chain are right, so the chain goes on. ALL ROWS OF MC1 IN THIS CHAIN ARE
  WRONG (K too large) and are not used: they stay on file, the reader leaves them out, MC1 is run again with new seeds (S = 10).
- 19:21 kwide.py: new fit of the same degree over the rest densities that the rows use, relative error 8e-6 up to 2.0; every run of driveb.py will check K over its whole range from now on (limit 1e-4). Linear noise of MC1 with
  the right K: bit 0 0.004658, bit 1 0.005096; lane C 0.004853, 0.005251 (4.0 % and 3.0 % more). MC2 as before 0.005124, 0.005343; lane C 0.005243, 0.005389.
- 19:22 rows at rest in time (restC.py read, W = 1 um): MC2 bit 0 0.005058 (ratio to the own linear value 0.987), bit 1 0.005241 (0.981), one standard deviation 1.1 %: passed. MC1's rows are those with the wrong K; to be run again.
- 19:22 held_more.py on the processor: lane C's arms without noise at all their clocks on 480 and 960 cells, and M0 on 960 cells.
- 19:31 chain second_main2 done (799 s on the card, logs\chain_main2.log). Valid from it: MC2 (tuning, choice 0.130, test rows), test rows of QB0p, QB150p, QV150p and step 4b of QB150p and QV150p. Not valid: MC1 (wrong K).
  MC2: clock 0.130, wave for unequal bits 0.2592, smaller F 13.9 tuning, 12.8 test, 0/0/0 wrong at scale 1, 0/0/0 of 720 at scale 2 (22 rows failed there), largest speed without noise 0.306. No step 4b needed.
  QB0p 0/0/0 at scale 1, F 9.1; QB150p 27/9/23, 0/0/0 at half the noise; QV150p 254/109/127, 34/24/15 at half.
- 19:31 driveb.py replaced by its repaired copy (patch_k.py; the version before: logs\driveb_before_1931.py.txt): K checked and if needed fitted anew over the rest densities of each job; the rows of MC1 in tune_02.json and
  test_04.json are never read; MC1 has S = 10 (seeds from 800,000,000). rows\choice_MC1.json of the wrong rows renamed to choice_MC1_oldK.json.
- 19:32 result_second.json rewritten with MC2 and the pressure forms (without MC1), SHA-256 b6b38db904385a02a194947d5752a1c4bd719466aeb0cd43ea4426860305d782.
- 19:37 held_more.py (processor): lane C's arms without noise. Wave for unequal bits (Part VI's y) over lane C's expected value 0.974 to 0.982 for MC1 and 0.988 to 1.006 for MC2 on 480 cells; on 960 cells the read of part A
  changes by -1.0 % (MC1) and -0.5 % (MC2).
- 19:40 t_part6read.py, read_check.py: Part VI's y (one sample every 32 steps) scatters by 0.002 to 0.005 between equal slots of a noise-free row of the mirrored arm; the read of part A by 0.001 or less.
- 19:41 test 6 for lane C's arms with the new K (t6c.json): four rows of three slots, largest difference 1.5e-13, reads 7.5e-16; the row that runs out of density does so on both devices in block 1761. Passed.
- 19:42 noise at rest of MC1 and MC2 in time over the own linear value: 0.974, 0.994, 0.987, 0.981 (one standard deviation 0.011). Passed. (restC.json)
- 19:41 to 19:49 third hold of the card for rows (second_main3, 511 s, logs\chain_main3.log): MC1 again with the right K (tuning 90 rows, choice 0.140 frozen 19:42:38, 256 test rows) and the grid check (gridcheck.py).
  MC1: clock 0.140, wave for unequal bits 0.4065, smaller F 23.3 tuning, 22.5 test, 0/0/0 wrong at scale 1; at scale 2 all 128 rows run out of density in the first slot, so no slot can be read there.
- 19:49 grid check: smaller F with the read of part A, plan's grid and other grid: M50 3.48, 3.64; M220 6.34, 6.70; MC1 22.5, 23.5; MC2 12.8, 13.9 (half the cells); QB0 8.87, 8.69; QB150 1.98, 1.98; QV150 1.01, 0.97
  (twice the cells). With Part VI's y it changes by 14 to 32 %.
- 19:46 held states of M0 on 960 cells: wave for unequal bits at most 0.5 % from 480 cells (held_more.py).
- 19:49 lin_port.py again with the right K (the first log: logs\lin_port_oldK.log).
- 19:51 the two files with the wrong rows of MC1 moved, unchanged, to rows_wrong_K\ ; their valid rows of MC2 written to rows\tune_02_MC2.json and rows\test_04_MC2.json (split_wrong.py). check_rows.py: 3,540 rows, no doubles,
  3,488 seeds all different and by the formula, result_second.json the same as before the move.
- Slips against rule 7: twice (19:41, 19:44) a command waited in a loop that looked at a log every 5 s, for at most 40 s.
- 19:52 lane C's expected values are those of its noise-free pair with switching bits, not of held states: compared with my noise-free pairs (compare_C.py): wave 0.973 to 0.978 (MC1) and 0.985 to 0.993 (MC2) of lane C's,
  largest speed 0.990 to 0.995 (MC1) and 1.059 to 1.085 (MC2; a short peak in the slots with bit 1).
- 19:54 divisor of part A at the ends of these arms: t_divisor.py. 19:57 the four factors in lane C's file are the plan's read over the density, not the other way round as the file says (t_direction.py).
- 19:56 estimate beside the counts (gauss.py): M50 at scale 1 is expected to have 0.26 wrong outputs in 1,024 slots; the counted zero has a chance of 77 %. Where outputs are wrong the estimate gives the counts.
- 19:58 schema_check.py: held_second.json (152 rows) and result_second.json (7 sets, 3 pressure sets) fit the common layout, no problem found. result_second.json: 19:51:46, SHA-256 05833ab7...
- 20:02 lin_passive.py: part of the difference between my linear noise at rest and lane C's comes from the form of the viscous force. Lane C's main value has the passive form (1/m) d(mP)/dx (its file says so), my code has the
  model's dP/dx. With lane C's form in my linear step: M0 0.997 and 0.993 of lane C's value (before 0.990 and 0.986), MC1 0.974 and 0.987 (0.960, 0.970), MC2 0.985 and 0.995 (0.977, 0.991); level 0 1.000.
- 20:04 the second part is the divisor of the read: lane C reads V/(m K + nu^ s/m), that is the exact divisor. lin_passive2.py computes both together (running).
- 20:05 lin_passive2.py: with both definitions of lane C (passive form of the viscous force, exact divisor) my linear program gives 0.990 to 1.000 of lane C's noise at rest in all seven states. So the difference is one of definitions.
- CORRECTION of the note of 19:14: the reason given there is wrong. lin_port.py differs from the sources by 1.9 % already at level 0, where the rest density has no step and where the sources agree with lane C. So lin_port.py itself is off as
  soon as the viscosity is on (it puts the current into the last grid cell); its numbers with viscosity are not used any more.
- 20:09 t5m960_cpu.py (processor, 24 rows, 1,016,640 steps, 2,421 s): noise at rest of the mirrored arm (c220, level 0) on 960 cells in time 0.005860, lane C 0.005795, ratio 1.011 (one standard deviation 0.017); passed. Density of the last cell
  0.00938 on 960 cells against 0.00796 on 480. (t5_mirror960.json)
- 20:10 closing checks and last build of REPORT.md. No job of mine is running any more.
