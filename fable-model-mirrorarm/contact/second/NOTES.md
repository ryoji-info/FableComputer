# Notes: Part VI's second code with a real contact at the source end

Subagent "second" of the contact test, 23 December 2026. Working notes, newest last. The report is REPORT.md.

- The brief gives my folder as `contact\${own}` (a name that was not filled in). My task is the second code, the folder
  `contact\second` was there and empty, and the brief lists it among the subagents' folders. I use it.
- Read: PLAN.md, plan_values.json, Part VI Sections 4.1, 6.11, 7.9, Appendices A and C, MODEL.md, va_h_core.py, p6core.py, r2core.py,
  r3core.py, control/ (source_forms, source_closure, source_rows, second_rows, run_control, source_third, speed_place), recount.py,
  and the public source_end/ (README.md, forms.py, ends.py). Not opened: part6-ideas, the other subagents' folders.

## The source end (derived before coding)

Waves at x = 0 (u = fluid speed there, c^2 = K h, k = nu0/tau_ee, D = c^2 + k - u^2):  l^3 - 2 u l^2 - D l + k u = 0.
Fast into the cell: l > 0.  Fast out of the cell: g < 0.  Slow: speed s u with s = -k/(l g) (product of the three speeds = -k u).
Stress per unit of density: fast Pl = -k (1 - u/l); slow Ps = -k - l g.
State at x = 0 = inside state continued in a straight line (hi, qi, Pi) + a (1, l, Pl) + b (1, s u, Ps).
Contact: mK (h - H0) + Z (q - J) = 0.  Fluid flows in: this and stress 0 give a and b.  Flows out: b = 0 and
    a = - [mK (hi - H0) + Z (qi - J)] / (mK + Z l),     mK + Z l > 0 for every Z >= 0.
So h and q at the end are solved together and no loop through the step before is left. Z = 0 gives the ideal end, Z -> infinity gives q = J.

Reflection of a small wave (no friction, viscosity, drift): density A running out, B running in, q = c (B - A):
    mK (A + B) = - Z c (B - A)   ->   B/A = (Z - Z0)/(Z + Z0),   Z0 = mK/c = mK/sqrt(K h).

## Log

- 09:14 T0 passed (logs/t0_quick.log). First try of its check 3 failed for rows with drift (2.8e-7): the steady state was searched with the corrected drain also
  for rows that ask for the published drain. Repaired in Engine.__init__; now rounding.
- 09:20 T3 passed (logs/t3_reflection.log). What is left of the difference on fine grids goes with the height of the pulse (2.3e-3 at 1e-3, 2.3e-6 at 1e-6).
- 09:30 T2 done on 120, 240, 480 cells (logs/t2_read.log). Package numbers repeated to 1e-13; corrected ends close to the third program.
- 09:42 T1 passed (logs/t1_read.log): 24 stored rows of 17 slots and 4 held states come out again to 1e-15.
- 09:42 T4 done on 240 and 480 cells (logs/t4_power.log). The brief's balance leaves out the kinetic energy that the fluid carries through the end
  (third order in the wave). With it the balance closes to 0.3 % with a contact on 480 cells, to 0.5 - 1.2 % without a contact.
- contact_fast.py: the same step with fewer operations, for the long rows. Processor: 4,352 steps, 1e-13 against the reference when both take the wave speeds at
  x = 0 once per step. Once against twice per step: 4e-6 of the density.
- drive_rows.py: reader checked against control/source_rows/read.json (168 numbers, 4e-15), row builder against the stored jobs (1,206 rows, the same).
- 09:44 held states on 240 cells done: 312 rows. 7 of them have no result: all with drift, bit 1, clock 0.200 and more, no contact or 10 ohm um.
  t9_blowup.py (logs/t9_blowup.log): in these states the drain runs empty. The density in the last cell falls to a few percent of the rest density, the fluid there
  becomes faster than the waves, and the density turns negative at the same moment with half the time step (t 12.39 and 12.38; 8.18 and 8.19). With 10 ohm um and the
  clock 0.260 half the time step gets through the slot, with 6 % of the density left at the drain.
- 09:55 contact_fast.py takes the wave speeds twice per step like the reference. (The first form took them once: up to 8e-4 of the density in rows with a strong clock and
  0 or 10 ohm um, 5e-7 with 57 ohm um and more.) Processor, 65,000 steps with the first form: 5e-10 against the reference with the same choice.
- 09:57 noise at rest and T6 started on the graphics processor with contact_fast.py.
- 10:05 noise at rest done (160 rows). 10:10 rest_second.json completed for the first time, SHA-256 c04e1f7206a0ac0f0cfa162fd7a0aef57fafddb1ae8598d6bd050592155b510f.
  k(R) as mean square over both bit states: 2.49 without a contact, 0.866 at 57.2 ohm um (rows, all read ends); 2.553 and 0.870 from the tones, without the scatter of the seeds.
- 10:10 T6 done: 16 rows at 200 and 1000 ohm um, none blew up (logs/t6_read.log).
- The 5e-10 between the fast step and the reference after 65,000 steps comes from the clock time: the reference adds the step to it one by one, the fast form in blocks of 32
  (the two sums differ by 9e-11 after 65,000 steps).
- 10:29 driver ran the tiny job from end to end (logs/t8_driver_tiny.log).
- 10:52 timing done (raw/timing.json): 768 rows of 17 slots in one batch 15.4 min, 1.2 s per row. Whole plan of steps 3 and 4 about one hour.
- 10:59 small clock done; 11:03 small_second.json completed for the first time, SHA-256 4dc87f50cccb3f8cb353fcae92c515dd7ed4ae71d9973d47a22ccae922907be9.
  Drift gain at 0.5 of the threshold, level 0: 6.29 dB without a contact, 0.54 dB with 57.2 ohm um, below 0 from 100 ohm um on.
- 11:04 held states on 480 cells done; held_second.json (364 rows) completed for the first time,
  SHA-256 bc51dcda7e24ebe9b90c46fd02077bb032d25c1db1c7c0f864e4ec06258fbd49. T5: wave for unequal bits at 57.2 ohm um changes by -0.22 % (N, 0.140) and +0.04 % (D, 0.060).
  D, bit 1, no contact, clocks 0.200 and more: no result on 480 cells either.
- 11:06 T7 passed: graphics processor with CUDA graph against processor 6e-15 after 64,992 steps (logs/t7_gpu.log). t7_time.py: the 5e-10 between the fast step and the reference is the way the clock
  time is added up; with the same way 1.6e-13.
- 11:09 T3 and 11:11 T0 run again with the final module: the same numbers as in the morning (first logs kept as logs/t3_reflection_0920.log and logs/t0_quick_0914.log).
- 11:12 t8_whole_plan.py: the driver's book-keeping for the whole plan with made-up rows, passed; the rows are removed. t8_time_step.py: m = 1751 is enough for every row of the plan (needed 1704).
- small_look.py: without a contact the wave in the slot window is still changing when it is read (up to 8.4 % between the two read ends at 0.7 of the threshold), so the drift gain is taken from the
  rows with the clock on all the time.
- REPORT.md is built by make_report.py from report_template.md and the tables in logs/.
- 11:24 T2 (240 cells, graphics processor) and 11:26 T4 (240 cells, processor) run again with the final module: the same to the last bit (logs/t2_again.log, logs/t4_again.log).
- Package checked again after all runs: 601 files, all with the hashes from before the test, no __pycache__.
