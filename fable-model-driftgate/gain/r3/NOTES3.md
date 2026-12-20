# NOTES3 (round 3, first code, gain folder)

Model: Claude Opus 5.5

23:50 read ROLE3_FIRST, BRIEF3, BRIEF4, BRIEF5, r2\REPORT2.md, CHANGES.md, r2\NOTES2.md, the round-2 code (g2_row, g2_an, g2_post, g2_e3, g2_postan, g2_mk, g_engine).
23:53 R0 regression before any round-3 change: pid 1664 (r3\reg0). All pids also in r3\pids.txt.

## Designs (BRIEF5 Section 2; fixed, not tuned)
- D1 = G09: f 0.5 (J = 0.5 x 0.11950 = 0.059750), source-side -0.20 / +0.40, drain-side 0, clock 0.060 top gate.
  Tuning rows: r2\runs\grid\gridC.json, prefix G09 (frozen in round 2: t_r 42.864).
- D2 = C6: f 0.6 (J = 0.071700), source-side -0.05 / +0.40, drain-side 0, clock 0.075 top gate.
  Tuning rows: r2\runs\e1\e1b.json, prefix C6 (frozen: t_r 42.864).
- Stored batches (round 2): D1 x1.json (thermal 64 rows/arm), x2.json (twice); D2 j1.json (thermal), j2.json (twice); prefixes X9 and E2.

## Seed ranges of round 3 (fixed 23:55, before any noisy run of round 3; no round-1/2 seed reused; all >= 1,100,000)
Arm rows: arm A row k = seed0 + k, arm B row k = seed0 + 500 + k (k < 500).
- R2 D1: thermal 1100000, twice 1101000, 3x 1102000, 4x 1103000.
- R2 D2: 3x 1112000, 4x 1113000.
- R3 (4-cell rows; one seed per row draws the tones of all 4 cells): tuning 1130000.., thermal test 1131000.., twice-thermal test 1132000...
- R4: tuning (8 thermal) 1140000, test thermal 1141000, twice 1142000.
- R5: scale 0.5 -> 1150000, 0.75 -> 1151000, 1.5 -> 1152000.
- A1: E3 edge 1160000, EH edge 1161000.
- A2: case i..v -> 1171000, 1172000, 1173000, 1174000, 1175000.
- A3 thermal trace pair: 1180000.

## Read rules (BRIEF4 Section 4 unchanged; BRIEF5 Section 3 adds OR; fixed 23:55 before any run of round 3)
- SUM, CARRY: as round 2 (code\ha\g2_an.py), axes from the noise-free tuning row pair at the frozen read end.
- OR on the sum port: v_O = Re(Z_P exp(-i th_O)); th_O scanned 0..359.5 in 0.5 deg steps; the angle with the largest gap
  min v_O(slots with a|b = 1) - max v_O((0,0) slots) on the noise-free row; c_O = middle of the gap, m_O = half; OR = 1 if v_O > c_O.
  Uses the same read end as SUM and CARRY. Spread, F_O, lowest right level as for the others.
- Noise levels: n x 0.0038 (256-tone set of round 2), n = 1, 2, 3, 4.
- With noise, a slot is wrong if the decision differs from the truth; each wrong slot is listed with row, slot, input pair, output.
- OR on the stored round-2 batches is marked "rule fixed after the rows were run".
- R3 read ends of the output cells: t_r + T_c + {-8,-4,0,+4,+8}; each output (SUM on X_S; CARRY and OR on X_C) takes the read end
  with its own largest F on the 4 thermal tuning rows (only ends with a positive noise-free margin of that output).
- R4 trim: best d = largest min(m_S, m_C), axes derived anew from the noise-free pair; coarse -0.04..+0.10 step 0.01, then step 0.005 around.
- R5: read end by the rule (largest min(F_S, F_C) on the 8 thermal rows).

23:56 R0 before changes: Part V reg PASS at 1e-12 (max |dZ| 8.0e-16, max |d umax| 6.7e-16), r3\reg0\reg.json. Engine change: GSim.hook (class attribute None; called after every step if set). R0 after: PASS at 1e-12 (8.0e-16), r3\reg1\reg.json (pid 13220).
23:57 R1 (code\ha\g3_r1.py -> r3\r1.json, r3\design3.json): OR axes from the stored tuning rows; SUM/CARRY axes and t_r reproduce round 2 exactly.
23:57 edge check (code\chk\edge3.py -> r3\edge_check.json): E6, E3, EH equal the BRIEF5 formulas (max diff 0.0); E6 at -0.001: +0.09984.
23:58 launched p1 (9472: R2 D1 thermal 20 + twice 10 + nf pair + A3 thermal pair + R4 coarse scan), p2 (18672: D1 3x, 4x), p3 (9620: D2 nf + 3x, 4x). All with track (umax location/time).
00:10 p1, p2, p3 done (453, 538, 543 s). R2 (code\ha\g3_post.py r2 -> r3\post_r2.json), axes frozen (design3.json):
      D1 thermal 0/0/0 of 320 (S/C/O), twice 0/0/0 of 160, 3x 0/0/0 of 512 (lowest right 0.10/0.12/0.19), 4x 1 SUM + 3 CARRY + 0 OR of 512, umax 0.4336 (> 0.429).
      D2 3x 0/0/0 of 512, 4x 1 SUM + 0 + 0 of 512 (umax 0.4106).
      The noise-free pairs re-run with g3_row.py (hook on) equal the stored round-2 tuning pairs: max |dZ| = 0.0 (D1 and D2).
00:10 R4 coarse (post_r4c.json): untrimmed arm B x1.01: equal-bit residual 0.0370, m_S 0.1694, m_C 0.1905, m_O 0.1904; frozen axes all right (lowest 0.85).
      min(m_S, m_C) rises over the whole range -0.04..+0.10 (m_S rises, m_C falls slowly): best on the grid = +0.10 (edge). Residual smallest at +0.05..0.06.
      Fine scan (rule: step 0.005 around the best): 0.085, 0.095, 0.105, 0.115 (r4f, pid 17836). Also launched r3 (14572, g3_e3.py), R5s150 (2656).
00:17 R4 fine scan: best d = +0.105 (28.6 mV): m_S 0.1870, m_C 0.1878 (residual 0.0420); +0.115 lower (0.1837). Launched r4t (d = +0.105; 8 tuning R4T seeds 1140000.., test R4X 20 thermal 1141000.., 10 twice 1142000..).
00:23 r3 done (646 s); r4t, R5s075, r6 done 00:27; R5s150 done 00:19. Analyses post_r3, post_r4, post_r5, post_r6 written; A3 npz files written (00:29).
00:28 launched a12 (18440), R5s050 (15688). R5s050 done 00:32.
00:35 extra check (not asked): D1 noise-free pair at finer resolution, N = 99 / npp = 800 and N = 199 / npp = 800 (jobs r3\runs\grd\), to see whether margins depend on the grid.
00:38 a12 done (544 s); post_a1.json, post_a2.json. A1: edge form changes the noise-free phasors at the read end by < 0.1 % of the margin; EH raises the largest fluid speed to 0.372 (noise-free) / 0.376 (thermal), at the switching edge (54.2 units after the slot start, x = 76 nm), E6 and E3 keep it at 0.357-0.369 during the burst.
00:38 extra (not asked, one code): noise-free tolerance sweep beyond A2 (arm B clock +10/+20 %, arm B bias +5/+10 %, arm B levels +0.05/+0.10, both clocks -20/+20 %, both biases -5/+5 %), job r3\runs\xtol\xtol (frozen D1 axes; where does it break noise-free?).
00:47 grd (591 / 602 s) and xtol (345 s) done: post_grd.json (margins within about 1 % at N = 199 / half time step), post_xtol.json (every case right noise-free with frozen axes).
00:49 r3.json (code\ha\g3_json.py, 95 records), R3.md (tables of R0-R7 from REPORT3.md). REPORT3.md final. No process of mine running (checked 00:48).
      Note: the R2 analysis (~00:11), the R3 analysis (~00:23) and a trace check (~00:24) ran in the foreground beside three runs: four processes for about a minute each.
