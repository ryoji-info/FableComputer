# Notes of the physics check, round 2

2026-12-24 05:28:40 JST: start. The folder physics\ did not exist before; I made it. Nobody worked here before me. Read so far: PLAN2.md, plan2_values.json, result_schema2.md, round 1's physics REPORT.md.

05:29 to 05:35: read design\REPORT.md, design_choice2.json, law_reference.json, core.py, core2.py, lin2.py, gain\REPORT.md (form of 05:04), gain\notes.md, gain\e2_volts.py, RESULT_ROUND1.md, PLAN.md, round 1's physics programs and outputs.
Copied from round 1 (SHA-256 equal to the originals): kin_arm.py, kin_nl.py, kin_nl2.py, p1_strip.py. New: a85.py (shared numbers), q1_lin.py, q1_fluid.py, q1_kin.py, q1_poles.py, kin_ft.py.

Slip: REPORT.md's first form said "First form 05:40 JST". That time was guessed. The clock read 05:29:07 before and 05:31:16 after the file was written (file time 05:31:12). Corrected; listed under rule breaks.

Found in round 1's programs p1_contact.py and p1_strong.py: share of entering electrons t = 57.2/R_c. Right is R_c = R_s (1/t - 1/2), R_s = 114.38 ohm um/(sqrt(n) F(n,T)): t = 0.55 in place of 0.38 at density 1. The extra friction under the contact was too small in those programs. a85.py uses the right relation. (p1_strip.py itself takes t as an input and is not touched by this; the 0.32 per ps of the plan belongs to t = 0.55.)

05:33:45 q1_lin.out complete (linear kinetic scan of the common length factor for A85 at 0.85 and 0.40 ps and for M220, 0 K and 353 K).
05:33:50 to 05:35 q1_fluid_t4.out complete: test T4 with the design subagent's core2.run: variant `plan` repeats law_reference.json within 0.1 %; variant `nu10` (collisions ten times more frequent); variant `hyd` (nu10 plus the wave speed of the kinetic equation with frequent collisions).
05:34 to 05:35:20 q1_poles.out complete: free waves, fluid and kinetic.
05:35 to 05:37 q1_fluid_arm.out complete: A85 and M220, laws G and M, three variants.  Fluid with nu10 failed (nan) at the nominal clock: speed 1.00 v_F reached; only the plan's own collision time is meant to be used there.

First answer of Q1 (T4, `q1_kin_t4.out` against `q1_fluid_t4.out`): with collisions of 0.0083 ps and the same lengths the kinetic run gives R2 0.4565, 0.4587, 0.4411, 0.3842 at the clocks 0.005, 0.02, 0.06, 0.10; law G in the variant hyd gives 0.4619 (0.002), 0.4609, 0.4408, 0.3847; law M in the same variant 1.036, 1.096, 0.880, 0.740.  So law G is the right limit for frequent collisions, within 1 %, and the two programs check each other.

05:50:03 (clock read): results so far
- q1_kin_a85.out (running): A85 kinetic at 0 K, lengths x 0.914, 0.85 ps: wave per clock 4.664, 4.198, 3.486 at the clocks 0.005, 0.1, 0.185 (kept 0.748), D 0.6449 at 0.185; 0.40 ps: 2.122, 2.048, 1.768 at 0.255 (kept 0.833), D 0.4509.  Limit test (0.0083 ps, same lengths, the fluid's kappa): 4.985, 4.423, 3.627 against law G hyd 5.140, 4.504, 3.634.
- T4 at x 0.9215 (free odd wave where the fluid's is): R2 0.763, 0.745, 0.633, 0.534 at 0.005, 0.02, 0.06, 0.10.
- Repeat of a test of round 1 (rule 14): M0 c220, x 0.930, clocks 0.005 and 0.140: D 0.0120 and 0.2430, kept 0.725; round 1 (p1_strong_kin.out) 0.0125 and 0.2505, 0.71, with the too small extra friction. Agrees within 4 %; the difference has the sign of the larger friction.
- kin_ft.py (new program, 353 K, own heating): first version failed after 0.1 ps (explicit step unstable for the shortest waves of the plasma, 4 nm grid, 5 fs).  Repaired by leaving the shortest waves (below about 30 nm) out of the electric force; rest state kept.  Rest test (kin_ft_rest.out): density 1.096103 -> 1.096098 after 2 ps, temperature 353.0 K.
- q3_test_lin.out: against the linear program with the thermal part: sizes 3.048/4.694 against 3.009/4.557, D per clock 3.918 against 3.733 (sharp gate edges there, 10 nm wide here).
- q2_lin.out complete 05:45:10.
- q3_batch1.out: x 0.86, 0.85 ps, nominal clock: electrons held at 353 K D 0.6188; cooling 1.0 / 2.5 / 5.0 ps: 0.5459 / 0.4382 / 0.3726 at the read; temperatures 449/529, 521/667, 570/741 K (bits 0/1).

05:57:27 (clock read)
- 05:54:14 q1_kin_a85.out complete.  A85 at 0 K, 0.083 ps: x 0.941, 0.85 ps: 4.598, 4.137, 3.435 per clock (kept 0.747), D 0.6356; lengths as modelled (x 1.00): 3.931, 3.594, 3.064 (kept 0.779), D 0.5668.  Limit test at 0.40 ps: 2.048, 1.996, 1.770, D 0.4513 against law G hyd 2.084, 2.036, 1.844, D 0.4702.
- 05:57 q3_batch1.out complete.  D at the read (own heating, 353 K, nominal clock), cooling 1.0 / 2.5 / 5.0 ps:  0.85 ps: x 0.86: 0.546 / 0.438 / 0.373 (held at 353 K: 0.619); x 0.80: 0.567 / 0.501 / 0.443.  0.40 ps: x 0.82: 0.404 / 0.337 / 0.297 (held: 0.481); x 0.86: 0.380 / 0.310 / 0.271.
  Temperatures at 2.5 ps, bits 0/1: 0.85 ps x 0.80: 557/645 K; 0.40 ps x 0.82: 595/720 K.
- q4_patch.py: first test failed (nan; the values at the walls were extrapolated, unstable).  I stopped that job of mine (task bvd3opt4g) at 05:56, wrote the wall values by the mirror image, repeated: no contact, 10-nm grid: 0.23 % off kin_arm.solve.  The failed output is kept: q4_patch_test.out; the new one is q4_patch_test2.out.
- The process list that I read at 05:56:07 to check my own job also showed the command lines of the other subagents' programs.  I opened none of their folders.

06:04:23 (clock read)
- 06:00:22 q4_strip.out complete (strip values for widths 343, 686, 1029 nm, densities 0.8, 1.0, 2.0, 0 and 353 K, both friction times).
- 06:03:15 q4_patch_test2.out complete: without contact 0.23 % (10-nm grid) and 0.25 % (5-nm grid) off kin_arm.solve.  Contact along the whole length: both grids give the same 0.556+1.780i; the one-dimensional program with the strip's extra friction gives 0.176+1.738i: size 7 % less, 12 degrees apart.  The single number X that would match is -0.35+0.34i, so it is not the friction that differs but the exchange: the sheet itself stands between its middle and the lead (its own resistance and inertia across the width).  New program q4_finite.py measures both at the edge.
- 06:03:57 q5_strip.out complete, 06:04 q7_2d.out complete.
- q3_batch2.out (running): x 0.74, 0.85 ps: D 0.507 / 0.504 / 0.478 for 1 / 2.5 / 5 ps; x 0.76, 0.40 ps: 0.421 / 0.371 / 0.333; collisions that become more frequent as (T/353)^2, x 0.80, 0.85 ps, 2.5 ps: 0.582 in place of 0.501.
- First pass of q5_numbers.py (short job): power from the gate current and power from the density agree within 0.3 % in every row.
- PMC now shows a bot check (reCAPTCHA) for PMC4598362; not passed, not tried again.  The same paper was read in its arXiv form (1507.07140, ar5iv).

06:05:06 (clock read): correction.  In the entry above I wrote three times from memory.  The files' own times are: q4_patch_test2.out 06:03:16, q5_strip.out 06:03:37, q7_2d.out 06:03:55.

06:10:49 (clock read)
- q4_finite.out complete.  Contact of 160 nm in two dimensions, 353 K, extra friction measured at the edge over the contact: density 0.8: 0.388 per ps (kappa 0.490), 1.0: 0.356 (0.503), at 0 K 0.332 (0.469); width 343: 0.782 (0.494), 1029: 0.257 (0.487) at density 0.8.  Exchange 0.78 to 0.82 of the one-dimensional value.  The wave at the end differs by 0.5 % at most between the two-dimensional sheet and the one-dimensional program with the strip's friction.
  FAILED: the three cases with density 2.0 (the numbers grew without limit: time step too long for the faster wave).  Step shortened, repeated in q4_finite2.out.  The failed lines are kept in q4_finite.out and q4_finite.json and must not be used.
- q4_kappa_fluid.out: the fluid's weak-clock wave changes by -0.9 % when kappa goes from 0.45 to 0.50.
- q3_batch2.out (running): x 0.70, 0.40 ps: 0.402 / 0.382 / 0.355 for 1 / 2.5 / 5 ps.  Convergence run (x 0.80, 0.85 ps, 2.5 ps; steps 0.0025 ps, 0.2, 4 nm): 0.4991 against 0.5013.  Clock 0.06, 0.10, 0.14, 0.185: D 0.226, 0.354, 0.447, 0.501.
- Choice of one factor "as to be built" for both friction times: 0.76 (parabola through the three factors, 2.5 ps of cooling: best at 0.767 for 0.85 ps, near 0.70 for 0.40 ps).

06:13:11 (clock read)
- q3_batch2.out complete.  Lengths as modelled (x 1.00) with heat: 0.85 ps: D 0.364 / 0.284 / 0.239 for 1 / 2.5 / 5 ps; 0.40 ps: 0.272 / 0.219 / 0.190.
- q4_finite2.out (running): the density-2 cases with the shorter step are fine now: kappa 0.538 (686 nm), 0.541 (343 nm), 0.537 (1029 nm) at 353 K.
- Started: q3_batch3.out (x 0.76, both friction times, own heat and held at 353 K, and with collisions that become more frequent when hot), then q3_energy.out (energy balance).

06:18:36 (clock read)
- q3_batch3.out complete.  Lengths x 0.76, nominal clock, collisions held at 0.083 ps: 0.85 ps: D 0.535 / 0.513 / 0.474 for 1 / 2.5 / 5 ps of cooling, held at 353 K 0.517; 0.40 ps: held at 353 K 0.459 (own heat: 0.421 / 0.371 / 0.333 in q3_batch2.out).  Collisions in proportion to T^2 (2.5 ps): 0.635 and 0.413.
- q3_linT.out: collisions in proportion to T (the measured law): 0.85 ps: 0.587 / 0.579 / 0.535.
- q3_energy.out: power balance closes within 2.0 and 2.5 %; 20 % (bit 0) and 15 % (bit 1) of the heat leaves through the side contact (cooling time 1.0 ps).
- endcheck_1.out (06:17:17): both packages unchanged (601 and 665 files), nothing in round 1's folder later than 03:39:11, no __pycache__.
- REPORT.md: Q4, Q5, Q6, Q7 written; outer_components.json written for the first time at 06:15:21 (it will be written again with both collision laws).

06:25:12 (clock read)
- q3_linT.out complete (06:18:36): 0.40 ps, x 0.76, collisions in proportion to T: D 0.450 / 0.391 / 0.348 for 1 / 2.5 / 5 ps.  q3_linT2.out complete (06:20:28): 2.5 ps: x 0.80: 0.543 (0.85 ps), 0.360 (0.40 ps); x 0.72: 0.564, 0.416.
- outer_components.json written again at 06:19:20 with both collision laws (the first form of 06:15:21 is replaced).
- REPORT.md is complete in all sections (06:25:06); still running: q3_linT3.out (the measured law at x 1.00, 0.86, 0.82, 0.68), its rows go into the table of Q2.
- endcheck_2.out (06:25:01): both packages and round 1's folder unchanged.
- Hashes that I took when the runs ended: 33 of 33 equal to the files now (hash_table.py).

06:29:38 (clock read)
- q3_linT3.out complete (06:27:07 by the run's own line; file time in the hash table).  Measured collision law, 2.5 ps: 0.85 ps: x 1.00: D 0.286, x 0.86: 0.454; 0.40 ps: x 1.00: 0.217, x 0.82: 0.344, x 0.68: 0.423.  So at 0.40 ps the best factor is near 0.68 (0.423 against 0.391 at the common factor 0.76); at 0.85 ps near 0.75.
- Second look at the sources of Q5 and Q6 through the records of a reference data base (abstracts): corrections needed:
  * source 13 (lines at 0.75 to 1.1 THz): the abstract gives 0.13 to 0.39 per mm (Goubau line) and 0.68 to 0.99 per mm (coplanar), that is 1.1 to 3.4 and 5.9 to 8.6 dB per mm.  The report says 2.9 and 7.4 as lowest values: wrong, to be corrected.
  * source 20 (Schottky mixer): the journal paper (IEEE Trans. MTT 58, 1917, 2010) gives 9.25 dB and 2660 K at 850 GHz at room temperature.  The 8.0 dB came from an excerpt of the conference paper and could not be confirmed.  Report: use 9.25 dB.
  * source 21: heterodyne detection with barrier diodes at 0.3 THz needs only 6 to 70 uW of clock (11 to 40 GHz of bandwidth, 3e-19 to 7e-18 W/Hz).  Not at 1 THz.  To be added.
  * source 31: authors found (K. Ishii and others 2003; M. Ida and others 2003).  Source 25, 27, 26, 28, 30, 12, 14, 22: reference data and abstracts read.

06:33:37 (clock read)
- All runs ended; no process of mine is left.  REPORT.md final: Q2 and Q3 with the rows of q3_linT3.out; Q5 and Q6 with the measured collision law, the corrected line losses (source 13), the corrected mixer (source 20, 9.25 dB) and the barrier-diode mixers (source 21).
- sources.md corrected (06:31:35): reference data and abstracts of sources 12 to 31 read in the data base OpenAlex.
- outer_components.json written again at 06:33:08 (new: what the strip picks up for each bit alone).
- Small corrections after a cross-check against the output files: width changes kappa by up to 0.014 in the strip calculation; exchange of the codes 8 to 14 % too strong; even 2-THz part 0.04 to 0.10.
- Last end check (endcheck_2.out, 06:33:19): packages of Parts V and VI and round 1's folder unchanged, no __pycache__.
