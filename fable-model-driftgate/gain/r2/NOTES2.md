# NOTES2 (round 2, first code, gain folder)

Model: Claude Opus 5.5

22:10 read ROLE2_FIRST, BRIEF3, BRIEF4, round-1 REPORT, CHANGES, NOTES, g_engine.py, g_burst.py, g_lib.py, ha_engine.py (parts).
22:13 K0 regression before any round-2 change started: pid 11552 (r2\reg0). All pids also in r2\pids.txt.

## Plan
- New driver `code\ha\g2_row.py` (arm rows: top-gate clock with slot window, S-gate bit levels switched with a 6-unit raised-cosine edge
  centred 54.0 after the slot start, y = h(L) - h_ref(L), phasors at the five read ends, 256-tone noise per row seed).
- Engine change (g_engine.py): optional drain read y = h(L) - h_ref(L) (flag `yref`; default off = round 1 unchanged).
- Analysis `code\ha\g2_an.py`: the read rule of BRIEF4 Section 4 exactly.

22:17 K0 before changes: Part V reg with my copy PASS at 1e-12 (max |dZ| 8.0e-16, max |d umax| 6.7e-16). r2\reg0\reg.json vs code\ha\res_part5\reg.json.
22:14 engine change: g_engine.py flag yref (drain y = h(L) - h_ref(L)); default off. New files g2_row.py, g2_mk.py, g2_an.py.

## Seed ranges (fixed 22:18, before any noisy run; every seed used once)
Arm A row k of a set: seed0 + k; arm B: seed0 + 500 + k.
- Tuning rows, grid point Gnn (nn = 1..10): seed0 = 100000 + 1000 nn.
- Test rows of the grid (best point and G01): thermal seed0 = 200000 + 1000 nn, twice thermal seed0 = 200000 + 1000 nn + 100 (k < 100, so no overlap).
- E1 tuning rows: 300000 + 1000 i (i = candidate number); E1 test: 400000 + 1000 i (+100 for twice thermal).
- E2: thermal 500000, twice thermal 510000. E3: arm rows 600000 (+100 twice thermal), output-cell clamp noise 650000 (+100).
- E4: 700000 + 1000 i (slot scale i). E6 thermal row: 800000. Timing tests: 990000 (not results).

## Read rule: BRIEF4 Section 4 as written (implemented in code\ha\g2_an.py before any run)
- Phasor of y = h(L,t) - h_ref(L,t) over one carrier period ending t_r after the slot start; t_r in {38.864, 42.864, 46.864, 50.864, 54.864}.
- Axes, thresholds and margins from the noise-free row pair (A, B) of the design point, at each t_r; SUM = |v_S| > c_S, CARRY = v_C > c_C.
- t_r of a point: the largest min(F_S, F_C) on its 8 thermal tuning rows; frozen.
- Lowest right level: smallest (distance of a right decision from its threshold)/margin over right decisions; I report also the smallest
  over all decisions (negative = a wrong one).
- Admissible: noise-free m_S > 0 and m_C > 0 at the frozen t_r; umax of the thermal tuning rows <= 0.386; static slowest wave >= 0.429 in both states.
- umax of a row: the largest |q/h| over the whole run (settling included; the settling has no drive).

22:19 grid launched: gridA (G01-G04, pid 7324), gridB (G05-G07, 5216), gridC (G08-G10, 11544); ~700 s each on CPU (B = 54-72).
22:20 stopped my own timing test t18_cuda (5676 + child 20452): the GPU is at 100 % (other role); CPU only from here.
22:25 noise check (code\chk\noise2.py -> r2\noise_check.json): rms of the 256-tone set / 0.0038 = 0.65-0.72 over 5 seeds (expected 0.707,
      Part V's 64-tone set 0.70-0.71); correlation of x(t) with x(t + 126 carrier periods): 64-tone set -1.000 (recurs), 256-tone set 0.03,
      like a chance reference of 4096 random tones (0.04). The largest |corr| over lags 1..260 periods is at lag 1 (0.68; reference 0.75):
      the band's own short-time correlation. Exact recurrence of the 256 set: 510 periods with sign change (arithmetic).
22:33 grid analysed (g2_grid.py -> r2\grid_tune.json, r2\GRID.md): all ten points admissible; BEST = G09 (F_S 11.96, F_C 11.53, t_r 42.864).
      G01: F 3.32 / 3.40, 1 wrong SUM of 128 in tuning. Choice written into GRID.md before the test rows.
22:33 launched g01clamp (19856), q8q9 (10496), test_G09 (16488). test_G01 next.

22:37 K1 check (BRIEF4 5.4), r2\runs\cw\q8q9.json (g2_cw.py, npp 400): top-gate swing 0.002 CW on unshifted G1 at 0.7 J_th, |Z|/swing:
      read h(L) - h_s(L) (= round 1's Q8 read, h minus the rest density): 19.491, -91.98 deg; clamp drive 18.618, -91.82 deg; ratio 1.0469, -0.16 deg
      (round 1, npp 750: 19.404, -92.43 deg; ratio 1.0470, -0.15 deg). Read y = h(L) - h_ref(L): 19.551, -94.91 deg (ratio 1.0501, -3.09 deg).
      Q9 (same file): averages over 8 carrier periods after 250 units of CW through the top gate:
      A = 0.0197: drain h - 1 = +0.01661, cell mean h - 1 = +0.00790, K (h - h_ref) at the drain = +0.00600;
      A = 0.040: +0.03509, +0.01672, +0.01267; no clock: 0, 0, 0. (small swing 0.002: +0.00030, +0.00014, +0.00011).
22:37 launched test_G01 (18096).
22:38 E1 screen jobs made (r2\runs\screen\scr_f{0.4,0.5,0.6,0.7}.job.json): held states (no switching), clock through the top gate in every slot,
      9 slots (8 counted), f = 0.4, 0.5, 0.6, 0.7 J_th; source-side level s = -0.30 .. 0.00 (step 0.05) and +0.10 .. +0.40 (step 0.05),
      drain-side 0; A = 0.03, 0.045, 0.06, 0.075; per state 1 noise-free + 2 thermal rows; seeds 350000 .. 350447 (fixed now).

22:40 G01 clamp vs top check done (r2\runs\grid\g01clamp.json): margins within 1-2 %, axes about 3 deg apart (REPORT2 K1).
22:40 launched screen scr_f0.5 (13496).

## E3 rule (fixed 22:42, before any E3 run)
- Design: the best design (G09 unless E1 gives a better one by its tuning rows). One row = 4 cells: arm A, arm B, output D (behind the difference
  port), output P (behind the sum port); output cells unshifted G1 at the same J, no clock, own clamp noise (independent tones, same level).
- Link gains: gD = A_clk / max_k |Z_D[k]|, gP = A_clk / max_k |Z_P[k]| (k = 1..16, noise-free tuning pair of the design at its frozen t_r):
  the largest input of an output cell equals the arm clock A_clk (before the link's own mean removal).
- Read ends of the output cells: t_r* + 1 TC + {-8, -4, 0, +4, +8} units (t_r* = the design's frozen t_r; 1 TC = 4.043 = the link delay).
  For each output separately: axes and thresholds by BRIEF4 Section 4 from the noise-free row (SUM on W_D with |v|, CARRY on W_P with the angle scan);
  the read end = the one with the largest F of that output on 4 thermal tuning rows (seeds 660000 .. 660003); then frozen.
- Test: 20 thermal rows (seeds 600000 .. 600019) and 10 twice-thermal rows (600100 .. 600109); one seed per row draws the tones of all 4 cells.
- Cost of the output cells: the same rows read at the ports (Z_D, Z_P of the arms in the same rows, design axes) against the output cells.

22:42 G09 test rows (r2\runs\grid\test_G09.json, analysis r2\test_G09.json): thermal 0 wrong SUM, 0 wrong CARRY of 320; twice thermal 0 and 0 of 160;
      lowest right levels 0.725/0.704 (thermal), 0.539/0.582 (twice); umax 0.374 (thermal), 0.387 (twice thermal; margin 0.098 under 0.429).
22:45 G01 test rows: thermal 0 and 0 of 320 (lowest right 0.079/0.124); twice thermal 7 wrong SUM, 0 wrong CARRY of 160; umax 0.292/0.324.
      GRID.md test section and grid.json written (g2_gridjson.py).
22:47 K0 after the change: Part V reg PASS at 1e-12 (max |dZ| 8.0e-16), r2\reg1\reg.json.
22:49 screen f0.4, f0.5 done (370 s each); f0.6 (16460), f0.7 (1580) running. Partial: best estimates E (|dZ|/(2 sqrt(N0^2+N1^2))) 17.0 (f0.5 A0.06
      -0.25/+0.40), 16.6 (f0.4 A0.075 -0.15/+0.35), 16.1 (f0.5 A0.075 -0.15/+0.40). G09's own pair gives E = 14.5 against its switched tuning
      min F 11.5: the screen is optimistic by about 25 % (2 noisy rows per state; no switching).
22:50 drain-side screen (r2\runs\screen_d\scrd.job.json, pid 8628): static drain-side shift sd = -0.2, -0.1, +0.1, +0.2 in both states, for
      f0.5 s {-0.25,-0.20,-0.15,+0.35,+0.40} A {0.06, 0.075} and f0.4 s {-0.25,-0.15,+0.35} A 0.075; seeds 360000 .. 360103.

22:56 E1 candidates (rule fixed now, before their runs): from the screen of f 0.4-0.6 (f0.7 still running; the grid shows 0.7 behind), the six pairs
      with the largest estimate E whose held-state umax <= 0.375 (room for switching; G09 held 0.355 -> switched 0.369-0.387) and slowest wave
      >= 0.429: C1 f0.5 A0.06 -0.25/+0.40 (E 17.0), C2 f0.4 A0.075 -0.15/+0.35 (16.6), C3 f0.4 A0.075 -0.25/+0.35 (15.7), C4 f0.5 A0.075
      -0.10/+0.35 (15.4), C5 f0.6 A0.075 -0.05/+0.30 (15.4), C6 f0.6 A0.075 -0.05/+0.40 (15.4). Switched tuning rows by BRIEF4's rule
      (nf + 8 thermal per arm), seeds 300000 + 1000 i. Jobs r2\runs\e1\e1a (C1-C3), e1b (C4-C6).
      A candidate replaces G09 as "best design" for E2-E6 only if its tuning min(F_S, F_C) > 11.53 and it is admissible.

22:58 passive check after the yref change (r2\runs\passive\passive_check.json; g_passive_check.py, round-1 path yref = False): GSim vs Part V's Sim,
      max |dy| = 0.0 and d umax = 0.0 on s2_2_2 and rec (bit for bit), as in round 1.
22:57 drain-side screen analysed (r2\runs\screen_d\screen_an.json): best estimates with a static drain-side shift 17.0 (sd -0.2, f0.5 A0.075
      -0.25/+0.40, held umax 0.377), 16.8, 16.6 (sd -0.1) against 17.0 and 16.6 without it (r2\runs\screen\screen_an.json): no gain beyond
      the screen's own scatter (2 noisy rows per state, about +-12 % in N). The drain-side gate as a second knob does not help (inferred).
      f0.7 screen: best estimate 12.2 (A0.06, 0.00/+0.40): behind f0.4-0.6.

23:04 E1 tuning (r2\e1_tune.json; switched rows, BRIEF4 rule, 128 counted slots each, thermal): min(F_S, F_C) C1 13.11 (umax 0.385), C2 10.43,
      C3 12.86, C4 12.34, C5 10.10, C6 13.33 (F_S 13.80, F_C 13.33, t_r 42.864, umax 0.380); all admissible, 0 wrong of 128 in all.
      C6 (f 0.6, source-side -0.05/+0.40, A_clk 0.075) beats G09 (11.53) on its tuning rows -> it is the best design for E2-E6.
      (The spreads come from 128 slots each; C1, C3, C4 and C6 lie within about 10 % of each other, about the statistical scatter.)
23:05 launched C6 test rows (seeds 406000.., 406100..), post jobs j1 (E2 thermal + E6) and j2 (E2 twice thermal + E4 slot 1.0 + E5) for C6
      (g2_post.py; r2\runs\post\design.json). E3 link gains from C6's tuning noise-free pair at t_r 42.864.

23:12 C6 test rows (r2\runs\e1\test_C6.json, analysis r2\test_C6.json): thermal 0 wrong SUM, 0 wrong CARRY of 320 (F 13.06/12.78, lowest right 0.702/0.779,
      umax 0.385); twice thermal 0 and 0 of 160 (F 6.41/6.17, lowest right 0.619/0.650, umax 0.392 = margin 0.086 under 0.429, above the 0.386 of the
      admissibility rule, which BRIEF4 applies to the thermal tuning rows).
23:12 launched E3 (j5, pid 14384).

23:15 E2 (C6; r2\post_e2.json): thermal 0 wrong SUM, 0 wrong CARRY of 1024 (64 rows x 16), lowest right 0.743/0.790, F 12.89/13.15, umax 0.382;
      twice thermal 0 and 0 of 1024, lowest right 0.509/0.441, F 6.63/6.48, umax 0.391 (margin 0.088).
23:15 E5 first search (offsets -0.04..+0.04 on both levels of arm B's source-side gate; r2\post_e5.json): equal arms resid 0.0004; arm B x 1.01 with no
      offset: equal-bit residual on the difference port max 0.0465 (mean 0.0460), m_S 0.2078 -> 0.1650, m_C 0.2078 -> 0.2004; the residual falls
      monotonically with a positive offset to max 0.0242 (mean 0.0154) at +0.04: the minimum lies beyond. Second search j6: +0.045 .. +0.09.
23:15 E6 traces written: r2\traces_best.npz (10143 samples x 4 rows, slots 3-9), README r2\traces_README.md.

23:22 E4 (C6; r2\post_e4.json; slot, window, edges, switching edge and read ends scaled alike; each scale: nf + 8 thermal rows, own t_r by the rule):
      0.75 x: m 0.204/0.196, F 13.51/13.28, 0/0 wrong of 128, umax 0.385; 1.0 x: m 0.208/0.208, F 12.74/13.10, 0/0, umax 0.383;
      1.5 x: m 0.208/0.208, F 13.05/14.38, 0/0, umax 0.378. The slot is not the limit between 0.75 and 1.5 x.
      Extra (not asked; one code): 0.5 x (j7, seeds 704000..) and 0.35 x (j8, seeds 705000..) to find where it breaks.
23:22 E3 (r2\post_e3.json; gD 0.1801, gP 0.0678 by the rule fixed 22:42; read ends picked on 4 tuning rows: SUM at t_r + 1 TC + 8 = 54.907,
      CARRY at t_r + 1 TC = 46.907): output cells noise-free margins m_S 0.231, m_C 0.108; thermal 0 wrong SUM, 0 wrong CARRY of 320
      (F 9.35/6.97, lowest right 0.578/0.530); twice thermal 0 and 0 of 160 (F 4.99/3.60, lowest right 0.415/0.238). The same rows read
      at the ports: F 13.81/13.04 (thermal), 7.03/6.23 (twice). umax 0.389 (thermal) / 0.403 (twice), set by the output cells.

23:27 E5 second search (j6): with one offset on both levels of arm B's source-side gate the equal-bit residual on the difference port is smallest
      at +0.055 (15.0 mV): max 0.0222 (untrimmed 0.0465), m_S 0.1912 (equal arms 0.2078, untrimmed 0.1650), m_C 0.1945. Per state: the (0,0)
      residual goes through zero near +0.044 (0.0042 at +0.045), the (1,1) residual has a floor of 0.022 near +0.055: one knob on the source-side
      gate cannot null both states (at the '1' level the phase control saturates). Third search (j9, not asked, one code): bit-0 level +0.044,
      bit-1 level +0.045/+0.055/+0.065 with a drain-side shift of arm B in the '1' state of -0.2 .. +0.2.

23:26 E4 extra (one code, not asked): 0.5 x slot: m 0.194/0.188, F 12.49/12.58, 0/0 of 128, umax 0.381; 0.35 x slot (5.07 ps): m 0.162/0.153,
      F 10.02/9.39, 0/0 of 128, umax 0.386. The design still separates at 0.35 x; the margins begin to fall below 0.75 x.
23:26 extra (not asked): E2-size batch also for the grid's best G09 (x1: 64 thermal rows/arm, seeds 520000..; x2: 64 twice-thermal, seeds 530000..),
      read with G09's frozen tuning axes (tag prefix X9).

23:30 E5 third search (j9; r2\post_e5t.json): bit-0 level offset +0.044 nulls (0,0) (residual 0.0044); for (1,1) the residual stays >= 0.022 for bit-1
      offsets +0.045..+0.065 and a drain-side shift in the '1' state of -0.2..+0.2 (smallest at drain 0); best m_S 0.1948, m_C 0.2004 (o1 +0.065, drain 0).
      The drain-side gate does not trim the (1,1) residual. Fourth search (j10): both S gates of arm B offset by delta = 0.01..0.08 in both states.

23:35 extra G09 batch (r2\post_x9.json): thermal 0/0 of 1024 (lowest right 0.753/0.779, umax 0.377); twice thermal 0/0 of 1024 (0.543/0.550, umax 0.390).

23:36 E5 fourth search (j10): both S gates of arm B offset alike: (0,0) nulls near +0.05 (0.0035), (1,1) floor 0.0229; m_S at most 0.1914. Per-slot: the (1,1) residual is equal in all four (1,1) slots within 0.0002 (static mismatch, not memory).

23:38 REPORT2.md final. No process of mine running (checked 23:37). Note: the noise check (foreground numpy, ~22:22) ran beside the three grid jobs: four processes for a few minutes.
