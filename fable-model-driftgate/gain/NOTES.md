# NOTES (gain role, study3, first code)

Model: Claude Opus 5.5

## Taken over from the first subagent (20:22-20:35, stopped by the orchestrating session)
2026-12-19 20:25  (first subagent) copied study\map\code\ha (*.py, cc_cells.json, cal\, jobs_part5\reg.json, res_part5\reg.json) and study\map\code\ref to code\.
2026-12-19 20:25  (first subagent) C0 regression PASS at 1e-12 (runs\reg\reg.json).
Its runs runs\growth\ and runs\npp\ were cut off (empty logs): NOT used. runs\growth\test.json (a 30-unit test) not used for numbers.

## This subagent (from 20:36)
20:36 read BRIEF3, ROLE_GAIN, the old NOTES/CHANGES and the code. Kept: copied code (unchanged ha_engine.py etc.), g_engine.py structure,
      g_lib.py (cw, growth drivers), g_burst.py. Old g_engine (without mass) kept as code\ha\g_engine_v0_nomass.py.txt.
20:37 closed-form check (code\chk\kcheck.py, arithmetic): K_S/K_gap G0 0.240009/0.265803, G1 0.361032(0.3610317)/0.430922: verified.
      K_S(0.9), K_S(1.1): G0 0.262391/0.221555, G1 0.389290/0.337462: verified. One-way time x f0: G0 0.24993, G1 0.25000.
      V per unit sigma: 0.10901 V (2 nm), 0.27252 V (5 nm).
20:38 g_engine.py changed: (1) cells G0, G1, GI with the brief's exact lengths; (2) g0 of Eq.(1) per node by stretch (S / gap) for
      K = K0 f(h_s); (3) mass factor m = sqrt(h_s): potential m K (h - h_ref), force (h/m) d[...]/dx.
20:40 C0 again: Part V reg with my copy: PASS at 1e-12 (max |dZ| 8.0e-16) runs\reg2\reg.json (ha_engine.py unchanged anyway).
20:40 C1 passive check with the NEW (mass) path: GSim (J=0, h_s=1) vs old Sim, burst 0.0197: max |dy| = 0.0 on s2_2_2 and rec
      (bit for bit), runs\passive_check2\passive_check.json. (P0 there 4.6627 is that script's own read, 1 demeaned period at
      0.8 S - 8 with axis 76.89 deg; not Part V's calibration read; only the old/new equality matters.)
20:40 growth scans Q1 started: grG0 (pid 4968), grG1 (pid 16728), grGI N=200 (pid 9600). T = 80, seed 1e-4, fit over 40-80.

## Processes started (all also in runs\pids.txt)
2776 reg2 (done), 17976 passive_check2 (done), 4968 grG0, 16728 grG1, 9600 grGI

20:42-20:44 Q1/Q2 refine runs grG0b (8872), grG1b (9332), grGIb (10880). Thresholds (in-model): GI visc 0.16342, inv 0.14752 (control 0.1477: -0.1 %);
      G0 visc 0.10739, inv 0.07506; G1 visc 0.11950, inv 0.09318. G0 viscous: sqrt(K_S) - 0.7 J_th = 0.4147 < 0.429 -> G1 IS THE MAIN CELL
      (inviscid G0 would pass with 0.4374).
20:44 q3 CW jobs (Q3, Q4, Q6, Q7, Q8): GI (812/7504), G0 (19808/16972), G1 (10224/13108) on CPU, G1 npp=400 (20472/10748) on cuda (npp check).
      Each venv python launch makes a child base-python process; both pids noted in runs\pids.txt.
20:51 results: GI inviscid regen gain at 0.7 J_th +10.56 dB (control +10.6). A1: GI 0.0101, G0 0.0138, G1 0.0118 (use 0.0118 for G1).
      G1 S-gate control WEAK: both +0.2 -> -5.0 dB, both -0.2 -> -2.7 dB (peak near -0.05, +0.5 dB); drain-side gate alone +-0.1 -> < 0.3 dB;
      source-side gate does nearly everything. Phase moves strongly (-50 to +29 deg for -0.2..+0.2).
20:52 maps started (npp 750, Tset 60, Tdrv 200): G1 small (18228), G1 A1=0.0118 (14624), G0 small (20256).
      Note on design (inferred): if G(dB) is close to separable g(s1)+h(s2), a single-cell XOR is impossible (sum of the two 'on'
      states = sum of the two 'off' states); a weak drain gate also kills a one-cell CARRY. Plan: fallback by difference + in series.
20:53 g_burst.py: clock may go to a list of cells (dcell list); per-cell read offset 'roff' (units, scaled with the slot).

## READ RULE for every noisy half-adder run (fixed 2026-12-19 20:54, before any noisy run; BRIEF3 rule 13)
- Output of a cell in a slot = |Z|, the drain phasor at the carrier over one carrier period ending 8 units (x fs) before the slot window
  closes (R1), plus the cell's read offset if one is set in the job (the same offset for the noise-free and the noisy rows).
- One threshold per output cell (SUM cell, CARRY cell) and per drive (A1, 0.0197): the geometric mean of the weakest 'on' and the
  strongest 'off' |Z| of the NOISE-FREE row of the same job, over its 16 slots. Truth: SUM = a XOR b, CARRY = a AND b of that slot.
- A slot is read '1' if |Z| > threshold, else '0'. Wrong = read differs from the truth. Every slot counts (16 per row), also the first.
- Distance: (|Z| - threshold) x (+1 if truth 1, -1 if truth 0), in units of the spread of that level; spread of a level = rms over all
  noisy slots of that truth level (same job, same noise level, same drive) of (|Z| noisy - |Z| noise-free of the same slot).
  Reported: the smallest distance over all noisy slots.

21:08 C4 single cell (in-model, from the A1 map of G1, exhaustive search over the 4 levels, g_onecell.py): best SUM worst on/off +0.20 dB
      (reliable points) / +0.58 dB (all points); best CARRY +3.47 dB / +4.69 dB. A one-cell half adder by gain control does not work.
      -> fallback (ROLE C4): SUM by difference (cells A, B switched by a, b; links to C with equal gain, delays d and d + TC/2), CARRY in series.
      Switch levels (both S gates together): bit 1 -> sigma 0, bit 0 -> sigma +0.40 (109 mV, parallel plates 5 nm). A1 map: on/off 8.0 dB,
      |Z_on - Z_off| = 0.1468 at A1. Link gains: SUM 0.0804 (-21.9 dB) at A1, 0.0560 at 0.0197; CARRY 0.0605 (-24.4 dB) at A1, 0.0422 (-27.5 dB) at 0.0197
      (so that no cell is driven beyond A1). Base link delay d = 1 carrier period (4.043 units).
      Half-adder runs use npp = 400 (q3 check: max 1.4 %, median 0.46 % in |Z| against npp = 750; runs\q3\G1n400.json).
READ-RULE ADDITION (fixed before any noisy run): the read offset of the OUTPUT cell of a job is the value of the scan (-16, -12, -8, -4, 0, +4, +8 units x fs)
      that gives the largest worst on/off ratio in the NOISE-FREE A1 row of that job; that offset is used for every row of the job.

21:06 maps done. G1 small: no point past threshold; sigma_1 < -0.1 not settled after 200 units (near-threshold, detuned): flagged S.
      -10 dB not reached by one gate on the settled side; both +0.4: -9.0 dB (small), -8.0 dB (A1). -20 dB nowhere.
21:06 Q5 (q5\G1, G0, GI; pids 8872, 7800, 11600), C3c (G1w, G1n on cuda; pids 19552, 16672) done.
      Q5 G1: '1' 15.4 x A1, next slot 1.04 x A1 (6.7 %), two slots later 0.3 %. G0 5.0 %, GI 9.6 %.
      C3c: G1w (S widths 0.6/1.4): source +0.2 -4.4 dB, drain -0.2 -2.6 dB, drain +0.2 +0.1 dB; G1n (1.4/0.6): source +0.2 -5.8 dB,
      drain +-0.2 -0.5/-0.2 dB. Widening the drain-side gate does not balance the two gates.
21:12 BUG in g_burst.py (inherited): the slot mask did not broadcast per time for B > 1 (crash) and for B = 1 zeroed the clock in the
      chunk that spans t = Tset (first ~1.1 unit of slot 0's 4-unit rising edge in Q5). Fixed. Q5 values kept (slot 0 = 15.40 vs slot 3 = 15.43:
      the effect is below 0.2 %); first HA launches (21:09, 21:11) crashed at once and were relaunched 21:12:
      hb_SUM 8596, hb_CARRY 3144, hb_SUMst 18400, hb_CARRYst 15012; C3d G1 0.5 J_th on cuda 1928.

21:15 static HA (hb_SUMst, hb_CARRYst): SUM by difference steady slots: on 12.66-13.07 x A1, off 0.19-0.43 x A1 -> worst ratio 29 (29 dB) at A1, 28 at 0.0197.
      CARRY 2-cell series: on 13.8, off up to 6.2 x A1 -> worst ratio 2.23 (7.0 dB): weak. Built a 4-cell CARRY chain (a, a, b, b), expected (G_on/G_off)^2.
21:18 linchk (pid 1964): time-domain J=0 inviscid with shifted gates vs the linear frequency-domain solution WITH mass:
      |Z|/A 6.7870/6.7862, 6.8430/6.8456, 6.2495/6.2438, 6.6163/6.6178; phases within 0.2 deg. Without mass the linear solution would give
      5.685 (source -0.2) and 5.724 (drain -0.2): the mass factor is in the code as intended.
21:18 hc4_CARRY launched.

21:23-21:26 dynamic HA (16 slots, pattern (1,1)(1,0)(0,1)(0,0)(1,0)(0,1)(0,0)(1,1) x2, npp 400) analysed with g_haan.py.
      Read offset chosen by the rule (noise-free A1 row, max worst ratio over the scan): +8 for both SUM and CARRY (the end of the scan: the
      read at the moment the window closes). Results at +8 (roff 0 also stored, *_an0.json):
      SUM (3 cells): noise-free worst on/off 4.73 (A1), 4.94 (0.0197); noise 0.0038: wrong 23/128 (A1), 8/128 (0.0197); 0.0076: 28/64, 20/64.
      CARRY (2 cells): noise-free 1.87 (A1), 1.84; noise 0.0038: wrong 5/128, 2/128; 0.0076: 9/64, 6/64.
      Cause (inferred from the cell levels): cell C (and B) are slow (time constant 18.7 units): the SUM output must reverse phase between
      (1,0) and (0,1) and must decay in a (0,0) or (1,1) slot after an 'on' slot: memory 1.8 x A1 off vs 9-13 x A1 on. Noise: the
      output cell amplifies its own clamp noise; its signal input is capped at A1 by the link rule, so the larger drive 0.0197 helps little.
      No-clock run: switching alone leaves at most 4.2e-3 (SUM) / 2.5e-3 (CARRY) at the output (2-4 % of an 'on').

21:30 hc4_CARRY (4 cells a,a,b,b): fails even noise-free (worst 0.44 at A1, +8): latency (each cell ~ 1 time constant) and memory along the chain.
      hf75_CARRY (slot x 0.75, noise-free): worst 1.32 (2.4 dB) at +8 (A1), 1.35 at 0.0197. C3d 0.5 J_th map: both +0.4 -5.9 dB, all settled.
      launched hf50_CARRY (4136), hf50_SUM (5732); hf75_SUM (20068) and C3d 0.8 (13800, cuda) still running.

21:33 hf75_SUM noise-free worst 0.84 (A1) / 1.09 (0.0197): SUM fails at 0.75 slot. hf50_CARRY 0.59 / 0.62: CARRY fails at 0.5 slot.
      C3d 0.8 J_th: -10 dB at both +0.36 (98 mV); sigma_1 <= -0.3 past threshold (self-oscillation, unsettled); (0,0) settle 1.8e-2.
21:33 launched hs150_SUM (4908), hs150_CARRY (17516): slots x 1.5, full noise rows (does a slower slot help?); grGI400 (cuda): GI N=400 control.
21:40 grGI400 (cuda, 17128): GI inviscid N=400 threshold 0.14751: grid-converged (N=200: 0.14752).

21:47 hs150 (slot x 1.5): noise-free SUM 32 / 33, CARRY 2.30 / 2.07 (A1 / 0.0197) at +8 (rule). Noise 0.0038 (rule): SUM 40/128, 29/128;
      CARRY 2/128, 2/128; 0.0076: SUM 29/64, 28/64; CARRY 4/64, 4/64.
      POST HOC (not the rule, reported separately): arithmetic-mean threshold: hb SUM 12/4 of 128, CARRY 4/2; hs150 SUM 3/1, CARRY 3/1 (A1/0.0197, 0.0038).
21:48 all my runs finished; no process of mine running (checked below before the report).
