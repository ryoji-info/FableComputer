# Lane err, round 1, second sitting on the graphics card: working notes

Subagent of lane err (PLAN8.md, Section 7), second sitting. The system prompt named Claude Opus 5.6 at the start; a later
system message named Opus 5.5 (claude-opus-5-5). Folder: `model\err`. Processor threads: 2.
My files: names beginning with `g_`, the folder `card\`, this file, `REPORT_G.md`. At the end one short section in REPORT.md
and FOR_THE_PAPER.md. The first sitting's stored files are not changed.

Label of everything: a small ternary network (one program). It is not Ternary Bonsai 2.5 27B.

## Log (times from the computer's clock, JST)

- 10:25:10 start. Folder holds the first sitting's work (04:42 to 10:20); no file named g_*, no card\, no notes_g.md,
  no REPORT_G.md: nobody with my task worked here before me.
- 10:25 read RULES8.md, PLAN8.md (amendments A0, A1, A1a), err\REPORT.md, err\notes.md, common\with_gpu.py.
- 10:25:28 card test (rule 14): PY_VENV `import torch` works; torch 2.6.0+cu124, numpy 2.4.6, cuda available True,
  NVIDIA graphics processor; the test took 3.0 s.
- 10:26 to 10:33 read the first sitting's programs (net8, unitnet8, common8, train8, data8, pack8, cases8, d1_cases, d1_sweep,
  d1_single, d3_layers, d3_train, noise8, d2_seeds, collect8), FOR_THE_PAPER.md, physics\REPORT.md (form of 10:22:04, the parts
  on P2 noise, P3 line and reader A), common\plan8_values.json, common\result_schema8.md. The card's lock was free (last job
  recountsecond_rows, released 10:12:20).
- The first sitting's 196 cases (out\cases8.json, 09:25:56) by state of its stores: 81 ran; 58 placed with a rate below 1e-9;
  12 placed with a rate above 5e-2; 45 not reached (9 D16 fixed, 18 D16-SG-plain fixed, 18 A2 fixed).
- Wrote g_engine.py (card port of unitnet8.py: same pass, same error rules and seeds; generators on the card; Fixed for all
  rows of a matrix at once, noise on every read), g_common.py (store in card\, run_case as common8), g_g1.py (G1), g_cases.py
  (case list from the files as they stand now; arch\reader8.py not opened: its 12 cases copied from out\cases8.json).
- 10:33 g_cases.py -> card\g_cases.json: 228 cases = the 196 of the first sitting, all with the same numbers (the second code's
  file is newer, 09:48:45 against 09:22:44, the physics report newer, 10:22:04, but no number of a case changed), and 32 new
  ones from the final form of physics\REPORT.md (P2 kinetic noise of hot arms; P3 the strip as a line, taken as a normal error
  of every read: inferred). result8_first.json is still the form of 06:34:56 (base sets).
- 10:34 to 10:35 G1 on the card (job err_g1, about 60 s of the card): card\g1_test.json, card\g1_test.log.
  Clean pass, card (float32) against the first sitting's processor engine (float32): mean KL 4.3e-5, same top byte 99.80 %,
  loss 1.96883 against 1.96870 nats per byte (stored 1.96860); 8-bit values of the first matrix's input identical (0 of
  1,048,576); top bytes of window 0 identical (128 of 128); largest difference of the 24 stored logits 0.057.
  64-bit pass on the card against 64-bit on the processor (both g_engine): KL 3.1e-18, largest logit difference 2.8e-14.
  So the engine is exact; float32 sums in another order give the floor the first sitting described.
  Cases, 20 draws, z = difference of means over the standard error of the difference: rate D16 1e-3: KL 1.510e-3 +- 3.9e-5
  against 1.552e-3 +- 8.0e-5 (z -2.09), same top z -0.48, wrong reads identical (110,029,677; same numpy binomial);
  A8 20 dB: KL 1.017e-2 against 1.026e-2 (z -0.78), same top 95.69 against 95.33 % (z 2.95); D16 0.85 ps arms 2 % unequal:
  KL 2.32e-3 against 2.26e-3 (z 1.25), wrong reads 80,825,576 against 80,836,459. All three within one sd: passed.
  Extras: p = 1e-1, A2 1e-3, D1 1e-4, A8 2 % unequal passed; p = 1e-6 FAILED the z test (KL z 2.65; same top 99.62 against
  99.42 %, z 4.8): at the floor the difference between engines is systematic (which 8-bit values turn over), not covered by
  the spread over draws.
  Times: a clean pass of 16 windows 0.026 s on the card, 0.71 s on the processor (2 threads); a case of 20 draws on 2,048
  positions 0.9 to 3.0 s on the card (the first sitting: 50 to 55 s on one thread); the fixed case of 2 % arms 14.8 s
  (first sitting: 903 s).
- 10:36 to 10:44 G1b job 1 (err_g1b; it first waited for design_g1gen): 78 cases to do (45 never reached, 1 placed inside the
  sweep: D16 0.40 ps physics reader A 10 slots, rate 7.2e-2; 32 new); fixed cases take 6.5 to 15 s each on the card.
- 10:42 dry run of g_train.py and g_pack.py on the processor (tag test_tiny_cpu, 1 block of width 128, 12 steps, with a pause
  and a resume): works. Its two checkpoints (mine, made a minute before) were removed; its log, summary and packed file stay.
- 10:43 a chain in the background: its first step (more G1b jobs) failed at once because two jobs wrote to one log file
  (PowerShell: file in use); the chain went on to the trainings (t6x384, then t8x512, 3300 steps each, jobs of 7 minutes,
  at most 45 minutes of the card each). The rest of G1b was queued again with its own log (card\g1b_cases_2.log).

## Second subagent with the same task (started after the computer was shut down and turned on again)

- 16:56:17 start (27 December 2026). The system prompt names Opus 5.6 at the start, a later system message Opus 5.5. Found the files of the first subagent with my task (10:25 to about 10:46): G1 done and passed; G1b 42 of 78 cases in card\g1b_cases.jsonl (38 in job 1, 4 in job 2, then cut off); the training (err_train, t6x384) never got the card (card\t6x384.out); card\ck empty. No python process runs. I take over its files, check them, redo nothing finished.

- 16:56 to 17:00 read RULES8.md, PLAN8.md in full (amendments A0 to A2a; A1c says the first subagent of this sitting was stopped by the
  orchestrating session at 10:46 to save the usage window; A2a: the author's hold of 10:50 is on the second sitting of lane arch, not on
  this one), err\REPORT.md, err\notes.md, err\FOR_THE_PAPER.md, the first subagent's g_ programs, check\REPORT.md and check\findings.json
  (E1 to E19, B1), physics\REPORT.md (P2 noise table, rows of 16 hot cells, P3 strip as a line, reader A table).
- Card shared with lane design's second sitting (lock held by design_t1free at 16:56:36).
- Files as they stand at 17:00 (used for G1b and the case lists): result8_first.json 10:56:26, sha256 5667B48D...A08F (now all twelve
  sets in full size); result8_second.json 09:48:45, sha256 8305A0DA...0D1D (full size); physics\REPORT.md 10:22:04, sha256
  64B7CC54...31B2 (final form); design_choice8.json 05:59:15; arch\error_model.json 04:41:19.
- 17:02 g_cases2.py -> card\g_cases2.json (log card\g_cases2.log): 298 cases = the first sitting's 196 (164 with the same numbers as
  then; 32 changed: 28 of the first code's sets only in their counted test reads, the spread frozen as before, so the rate is the
  same; 4 A8 cases of the first code with a new spread from its full size: sigma_cell 0.02063 -> 0.02152 at 0.85 ps K = 16, etc.),
  the 32 new cases of physics' final form made at 10:33, and 70 new kinetic cases (G1c): every case that used Part VII's F = 24 / 16
  for hot arms again with physics P2 (a cell 0.0278 / 0.0413 steps): 56 fixed cases, D16-OO, and lane arch's published reader (its
  stored total split into the hot part and the rest: inferred).
- 17:03 g_g1b2.py (from g_g1b.py): dry run on the processor with 0 minutes: part 196: 50 cases (45 never reached, 1 placed inside the
  sweep, 4 run with numbers changed since), 42 done before, 8 left; all: 152 cases, 110 left.
- 17:05 g_chain.py started in the background (card\chain.json, card\chain.log): g1b196, train t6x384, pack, train t8x512, pack,
  g1ball (kinetic and new cases), train f8x512 (full-precision twin), pack. Training settings: the first sitting's recipe
  (AdamW 3e-3, betas 0.9/0.95, 100 warm-up, cosine to 5 %, dropout 0.1, wd 0.05, B 16 x T 256, seed 1, 3,300 steps) with the best
  state on a selection set of held-out windows that do not overlap the 16 test windows; jobs of 7 min, at most 45 min of the card.
- Correction of a time: the chain started at 17:03:30 (card\chain.log), not 17:05 as written above (that time was not read from the clock).
- 17:03:30 to 17:04:14 job g1b196 (44 s of the card): the last 8 of the 50 cases of the first sitting's list done (card\g1b196.out):
  3 fixed cases of the second code's set U, D16 0.40 ps physics reader A 10 slots (placed by the first sitting; KL 0.104, top byte
  changed at 13.8 %), and the first code's 4 A8 cases again with its full-size spread (key '<id> | files of 17:00').
- g_table196b.py -> card\g1b_table196.md and .json: of the 196: 77 first sitting (processor), 46 card, 4 card with the numbers of the
  files of 17:00, 69 placed by their rate (58 below 1e-9, 11 above 1e-1).
- PowerShell's Set-Content -Encoding utf8 writes a byte-order mark: chain.json got one at 17:05 and would have stopped the chain at
  its next read; repaired at 17:07 with Python (utf-8 without mark). chain.json is now written only by g_chainplan.py.
- 17:06:10 training t6x384 on the card: 0.102 s per step (9,048,960 parameters; 459 selection windows, 117,504 bytes). The selection
  loss stops falling near 2.09 from step 900 on, while the loss on the 16 test windows still falls (2.00 at step 1600): the test
  windows hold text that also stands in the training text (check finding E19); the kept state is chosen by the selection windows.
- 17:08 g_chainplan.py: full order of the card jobs (G2 trainings, D1 parts of G3 on both new networks, base of the old networks and the
  twin, G1c kinetic cases, D3 (d) trainings from the first step, D2/D3 parts, the cases, a second seed of D3 (d), the other cases).
  Written 17:09:06.
- 17:11:47 t6x384 finished: 3,300 steps in 5.6 min of the card (0.102 s per step); best selection loss 2.0582 at step 1,900 (then it
  rises to 2.086 while the training loss falls from 1.16 to 1.01: overfitting of the small text); kept: step 1,900.
- 17:12 the evaltest job waits: lane design holds the card (design_g3a since 17:11:49).
- 17:13 packed t6x384 on the processor (g_pack.py, PY_VENV, 2 threads): card\net\t6x384.npz, 2,111,829 bytes, sha256 76ee5cf5...46ae,
  9,048,960 parameters, 8,945,664 ternary weights, 31.3 % zeros. g_tpack.py (processor): engine on the packed file against the
  training form on the 16 test windows: mean KL 6.2e-5 (limit 1e-4 as in the first sitting), same top 99.51 %, loss 1.9353 / 1.9351:
  passed (card\tpack_t6x384.json).
- 17:13 card\g1c_findings.md: the G1c table (E1 to E19, B1, A3), numbers of E4 and E6 to come from the card.
- g_eval.py: new part "dead" (check finding B1: dead and stuck cells, shares 1e-5 to 1e-2, 20 patterns each).
  Written 17:14:13.
- 17:16:17 the evaltest job got the card (design_g3a had held it from 17:11:49): g_eval.py on the first sitting's network with 2 draws
  (store card\evaltest_ternary.jsonl, a test only): base, pass, single, last and the cases run without an error; a case of 2 draws
  takes 0.1 to 1.4 s on the card. "last" gives the first sitting's D2 (a) numbers again to the digits shown (T = 1: equal noise 1.769
  logits, KL 0.0278; the unit's noise 0.429 steps, KL 0.1476; with top-k 20 and top-p 0.95: 1.547 and 0.0069; 0.507 and 0.0230).
  The search for the temperature that the unit stands for has its lower end at T = 0.02: "0.020" means 0.02 or less.
- Held-out windows: data8.windows(parts, 256, 100000) gives 475 windows of 257 bytes without overlap, 121,600 scored positions (the
  same count as lane check's 121,600 held-out bytes); they are the 459 selection windows and the 16 test windows.
  Written 17:17:32.
- 17:17:29 to 17:21:59 lane design held the card (design_g3b); 17:21:59 training t8x512 started: 0.199 s per step (about 11 min for
  3,300 steps, two jobs).
- 17:19 the order of the card jobs was changed to the task's order of worth (g_chainplan.py, second form): G2 (t8x512, f8x512) first,
  then D1 of G3 on both new networks, the clean bases, the fast G1c cases, D3 (d) seed 1, D2/D3 on both, the fixed G1c cases of D16
  and A8, the cases, seed 2, the rest. g_g1b2.py got the parts fast / d16 / all.
- Headers of g_cases2.py, g_g1b2.py, g_eval.py and g_table196b.py carried times that were not read from the clock (17:10 to 17:25);
  corrected at 17:18 to the times of the files.
- New programs (not run yet): g_g1c.py (pairs of hot-arm cases, old and kinetic), g_d3sum.py (D3 (d) differences draw by draw),
  g_g4.py (G4 table).
  Written 17:23:37.
- 17:29:02 t8x512 paused at step 2,111 (best selection loss so far 2.0684 at step 1,900); design_g4 holds the card from 17:29:07. 17:30 order changed again: the second seed of D3 (d) before the G1c fixed cases and the cases; g_g5.py written (G5: the main fixed cases on all 16 windows in place of 4). Written 17:30:48.
- 17:29:07 to 17:36:38 lane design held the card (design_g4, 7.5 min). 17:36:42 t8x512 went on from step 2,111; 17:40:38 it ended:
  3,300 steps in 10.9 min of the card (0.198 s per step), 21,242,368 parameters; best selection loss 2.0416 at step 2,900 (the selection
  loss fell again while the learning rate decayed: 2.0684 at 1,900, 2.0444 at 2,400, 2.0416 at 2,900, 2.0417 at 3,200), kept: 2,900.
  Packed by the chain (17:40:43): card\net\t8x512.npz 4,752,047 bytes, sha256 9dfac9f7...ebb1, 21,102,592 ternary weights, 30.7 % zeros.
  g_tpack.py (processor, 1 thread beside the card job): mean KL 9.2e-5 (limit 1e-4), same top 99.71 %, loss 1.9114 / 1.9107, largest
  logit difference 1.01: passed, near its limit (16-bit scales and embedding).
- The packed files of the two larger networks (2.1 and 4.75 MB) do not fit the plan's 3 MB for the folder that may be published;
  they are working files of this sitting.
- 17:40:43 training f8x512 (full-precision twin) started.
  Written 17:42:16.
- 17:40:43 to 17:45:33 design_g2, then f8x512 to step 2,656 (17:52:36), 17:52:38 to 18:00:07 design_g5a (7.5 min), 18:00:11 f8x512 on to
  the end (18:01:54): 3,300 steps in 8.7 min of the card (0.158 s per step); best selection loss 2.0580 at step 3,300 (the last).
  The ternary 8 x 512 has 2.0416 on the same selection windows: the ternary network is better than its full-precision twin there.
- 18:01 g_cpujobs.py: short jobs on the processor with ONE thread beside the card jobs (so that they do not each give the card away for
  a turn of 5 to 8 minutes to lane design): eval_ternary_base (0.3 min), eval_full_base (0.2 min) done; g1b_fast running; g1b_fast is
  marked skip in chain.json. g_eval.py and g_g1b2.py take ERR_THREADS.
- Loss on all 475 held-out windows (121,600 positions), processor: the first sitting's ternary network 2.0784, its full-precision
  reference 2.1231 nats per byte (from position 128 on: 2.0408 and 2.0778). On the 2,048 scored positions: 1.9687 and 1.9594. So on all
  held-out text the ternary network is the better one, as lane check found (its 2.061 and 2.109 on its own windows; finding E11).
- 18:02:00 eval_t8x512_D1 waits: design_g6a holds the card from 18:01:55.
  Written 18:02:56.
- 18:03 the processor with one thread does a case of the small network in 11 to 17 s (PY_VENV, MKL), so the G1c cases (fast, d16, all), the f8x512 base and the small network's dead cells go to the processor (g_cpujobs.py, one after another) and are marked skip in chain.json; the card keeps the trainings and the measurements of the larger networks. First kinetic results (processor): A8 0.85 ps hot arms kinetic KL 1.305e-2 +- 4.0e-4, top changed 5.0 % (lane check: 1.30e-2, 4.85 %); A2 0.85 ps kinetic 2.43e-4 (check 2.42e-4); D16 0.40 ps kinetic (normal estimate 2.0e-9 per read): 199 wrong of 1.1e11 reads (217 expected), KL 2.7e-6 +- 2.8e-6, on the floor. Written 18:03:42.
- 18:07:55 to 18:12:26 eval_t8x512_D1 on the card (271 s): card\eval_t8x512.jsonl, single_t8x512.json, layers_t8x512.json. First look
  (card\g4_table.md): loss 1.911 on the 2,048 positions and 2.042 on all held-out windows (4 x 256: 1.969 and 2.078); the 8-bit blocks
  against none KL 5.8e-3 (4 x 256: 1.4e-4), their own signal to error 33.8 dB (48.0), with the down matrices at 21 to 39 dB (the inputs
  of the down matrices are heavy-tailed and the odd form has no zero level; the Q8_0 form against none: 9.3e-4). Wrong counts: the KL at
  p = 1e-7 to 1e-3 is the same as the small network's within the spread (1.54e-3 against 1.55e-3 at 1e-3), smaller at 1e-2 and 1e-1
  (9.7e-3 against 1.4e-2; 0.071 against 0.147), larger at 1e-9 and 1e-8 (more reads per token). A8: smaller at 20 dB and below (10 dB:
  0.052 against 0.105), a little larger at 42.5 and 50 dB. One wrong read: total KL 1.8e-4 (8.8e-4), 61 % from the first block (79 %).
- 18:14 g1b_fast (processor) stopped at its 7-minute rule after 12.9 min with 16 of 46 fast cases; 18:16 g_cpuseq.py (processor, one
  thread, no time rule of 7 minutes): f8x512 base, the small network's dead cells, then the G1c cases fast, d16, all.
- 18:15 g_eval.py: part floor64 (the same pass in 64-bit against 32-bit floats on the card), added to the D1 step of t6x384 and to the
  D2D3 steps.
  Written 18:15:04.
- From 18:18:24 a third lane (tag figd_final) also uses the card. 18:19:27 to 18:21:44 eval_t6x384_D1 (137 s; it had waited since 18:12:27
  and was started with the old list of parts, so floor64 comes with its D2D3 step).
- 18:22 g_multi.py: several short steps in one job on the card (one hold of the lock); chain plan: multi_d3_1 (t4c1, t4a1 and their
  packs), multi_e1 (d3all_1, D2D3 of t6x384), D2D3 of t8x512, multi_d3_2 (seed 2), multi_e2 (d3all_2, cases of t6x384), cases of t8x512.
- D1 on all three networks (card\g4_table.md): clean loss falls with size (2,048 positions 1.969, 1.935, 1.911; all held-out windows
  2.078, 2.059, 2.042); the 8-bit blocks against none grow (KL 1.4e-4, 1.1e-3, 5.8e-3; own signal to error 48.0, 41.8, 33.8 dB);
  wrong counts at p = 1e-7 to 1e-3 cost the same KL within about 25 % in all three; at 1e-2 and 1e-1 less in the larger networks
  (1e-1: 0.147, 0.089, 0.071); A8 at 30 to 50 dB the same, at 20 dB and below less (10 dB: 0.105, 0.066, 0.052); pass lines 1.3e-4 to
  2.7e-4 without a trend; one wrong read 8.8e-4, 3.7e-4, 1.8e-4; first block's share 79, 77, 61 %.
  Written 18:22:36.
- Processor (g_cpuseq.py, one thread): f8x512 base 1.3 min: loss 1.9948 on the 2,048 positions, 2.0596 on all 475 held-out windows
  (the ternary 8 x 512: 1.911 and 2.042): the ternary network beats its full-precision twin, as in the small pair (2.078 against
  2.123). The small network's dead and stuck cells (20 patterns): dead 1e-5 ... 1e-2: KL 1.05e-4, 2.38e-4, 1.41e-3, 1.28e-2 (lane
  check, 10 patterns: 1.1e-4, 2.2e-4, 1.3e-3, 1.2e-2); stuck 1.12e-4, 3.35e-4, 2.61e-3, 2.49e-2 (check 1.1e-4, 3.2e-4, 2.6e-3, 2.5e-2):
  agree.
- 18:22:25 multi_d3_1 on the card: t4c1 at 0.047 s per step.
  Written 18:23:25.
- 18:22:25 to 18:28:36 multi_d3_1 on the card (372 s): t4c1 (control, 4 x 256 on the card, seed 1) 3,300 steps in 2.7 min, best
  selection loss 2.0531 at step 2,200; t4a1 (the same with A8 noise of 10 dB in every ternary matrix from the first step) 3,300 steps
  in 3.2 min, best (clean) selection loss 2.0967 at step 2,900. Packed: t4c1_last, t4c1_best (card), t4a1_last (714,513 bytes),
  t4a1_best (714,707) on the processor at 18:29 (2 threads for about 10 s beside the one-thread processor sequence: 3 threads briefly).
- 18:29 the chain's second try of multi_d3_1 would only have waited a turn of the card to find everything done: marked done by hand in
  card\multi_d3_1.out and its waiting process (with_gpu, pids 7172 and 5844, mine) stopped; it held no lock.
- Note: the card-trained 4 x 256 control (selection loss 2.0531) is better on the selection windows than the 6 x 384 (2.0582) and close
  to the 8 x 512 (2.0416), with the same recipe, seed and order of batches. So the size trend of the clean loss is to be judged with
  this control too (its loss on all held-out windows comes from d3all).
  Written 18:30:00.
- 18:31 base of t4c1_best on the processor (one thread, 0.5 min; card\eval_t4c1_best.jsonl): 1.9611 on the 2,048 positions, 2.0538 on all held-out windows; 8-bit blocks against none KL 1.16e-4, their signal to error 47.9 dB (down matrices 41.6 to 42.2 dB): like the first sitting's network. So the growth of the blocks' error in the larger networks is an effect of the size, not of training on the card; and with the same recipe and selection the clean loss on all held-out windows hardly moves with size (2.054, 2.059, 2.042). Written 18:31:45.
- 18:34:29 to about 18:42 multi_e1 (first try) on the card: d3all_1 (card\d3all.jsonl; g_d3sum.py -> card\d3_summary.md). Seed 1, all 475
  held-out windows, 20 draws with the same seeds for both networks: the network trained with A8 at 10 dB from the first step against its
  control: last states: clean +0.0372, kinetic hot noise 0.85 ps +0.0364, 0.40 ps +0.0355, 10 dB +0.0259 +- 0.0005, 5 dB -0.0419 +- 0.0005,
  D16 at 1e-2 +0.0362 nats per byte; best states: +0.0451, +0.0440, +0.0424, +0.0321, -0.0227. What the error costs the control: 0.0014 to
  0.005 (hot), 0.022 (10 dB), 0.136 to 0.149 (5 dB). So training with the errors on from the first step does not win the loss back at
  its own noise; it wins back a part only under stronger noise (5 dB). One seed; seed 2 queued.
  Written 18:42:54.
- 18:50:28 to 18:52:29 eval_t6x384_D2D3 inside multi_e1 (try 2). t6x384: errors in one block only: the first block costs more than the
  last (D16 1e-3: 4.1e-4 against 2.6e-4; A8 25 dB 7.6e-4 against 5.7e-4), the opposite of the small network (lane check E2); the down
  matrices still cost most (8.4e-4). D2 (a): equal noise for T = 1: 1.80 logits, KL 0.030; the unit's noise 0.502 steps, KL 0.147; with
  top-k 20, top-p 0.95: 1.57 and 0.0075; 0.594 and 0.022; the unit as it is, hot arms: T 0.037 (Part VII's noise), 0.049 / 0.071
  (kinetic, 0.85 / 0.40 ps). D2 (b): A8 20 dB: best T 1.009, removes 6 % of the KL, a T per position leaves 72 %; 10 dB 1.084, 32 %,
  45 %; D16 1e-3 1.001, 1 %, 84 %. 64-bit against 32-bit KL 4.6e-5. Dead cells 1e-5 ... 1e-2: 7.8e-5, 1.9e-4, 1.1e-3, 9.0e-3; stuck
  8.4e-5, 2.8e-4, 2.0e-3, 1.6e-2.
- 18:52 the processor finished the fast G1c cases (g1b_fast) and started g1b d16 (28 fixed cases of D16 and A8 with kinetic noise).
  Written 18:53:14.
- 18:59:50 eval_t8x512_D2D3 got the card. 19:01 on the processor a fixed case of rounded reads (D16 with the kinetic noise) took 499 s on one thread (A8 fixed 14 s): the processor sequence (my pids 12716, 7304, 11740, 9020) was stopped at 19:02; the A8 fixed kinetic cases run on the processor (g_g1b2.py part a8), the D16 fixed kinetic cases go to the card inside multi_e2 (with d3all_2); the t6x384 cases with fixed errors follow in multi_e3. Written 19:02:58.
- 18:59:50 to 19:03:23 eval_t8x512_D2D3 (214 s). t8x512: first block 4.1e-4 against last 3.0e-4 (D16 1e-3); A8 25 dB 8.0e-4 / 6.7e-4; all down 9.4e-4. D2 (a): equal noise 1.76 logits, KL 0.027; unit's noise 0.496 steps, KL 0.170; filter 1.54 / 0.0068, 0.621 / 0.028; the unit as it is T 0.035 / 0.051 (Part VII), 0.046 / 0.067 (kinetic). D2 (b): 20 dB 1.010, 6 %, 67 %; 10 dB 1.080, 37 %, 40 %; D16 1e-3 1.002, 1 %, 73 %. 64-bit against 32-bit KL 1.1e-4. Dead 1.0e-4, 2.4e-4, 1.2e-3, 8.4e-3; stuck 1.1e-4, 3.5e-4, 2.0e-3, 1.4e-2. 19:04:04 multi_cr (reads and A8 cases of both larger networks) on the card. Written 19:05:27.
- 19:03 to 19:06 the processor ran the 14 A8 cases with fixed errors and the kinetic noise (g1b_a8.out; 12 to 14 s each). 19:08 the processor (one thread) runs the A8 cases with fixed errors of the main list on t6x384 and then t8x512 (g_eval.py part cases_a8, card\cpu_cases_a8.out), beside multi_cr on the card (both append to eval_<net>.jsonl; checked at the end). Written 19:08:02.
- 19:03:24 to 19:17:17 multi_cr on the card (two jobs): the reads and A8 cases of the main list on t6x384 and t8x512 done (eval_<net>.jsonl, keys 'case ...'). The A8 fixed cases with kinetic noise on the first sitting's network (processor): KL 8.2e-3 to 3.0e-2, top 4.4 to 8.0 % (Part VII's noise: 4.8e-3 to 2.2e-2, 3.2 to 7.0 %). 19:17:32 multi_d3_2 (seed 2 of D3 (d)) on the card. Written 19:19:27.
- 19:17:32 to 19:24:11 multi_d3_2: t4c2 (control, seed 2) and t4a2 (A8 10 dB from the first step, seed 2) trained and packed (last states); t4a2 best selection loss 2.0868 at step 3,100. 19:24:41 multi_e2 (d3all_2, then the G1c D16 fixed cases with kinetic noise) on the card. Written 19:25:54.
- 19:24:41 to 19:28:57 d3all_2: seed 2 (last states): clean +0.0251, kinetic hot +0.0239 / +0.0222, 10 dB +0.0133 +- 0.0004, 5 dB -0.0537 +- 0.0006, D16 1e-2 +0.0240; the same signs as seed 1. Then g1b_d16 (G1c D16 fixed kinetic) inside multi_e2. Written 19:30:26.
- 19:28:57 to 19:31:30 g1b_d16 on the card (inside multi_e2): the 14 D16 fixed cases with kinetic noise (10 to 13 s each): arms 0.5 to 1 % and trimmed budgets KL 0 to 2.2e-4; arms 2 % 3.0e-3 / 1.28e-2; loose budget untrimmed 6.4e-3 / 1.72e-2 (0.85 / 0.40 ps). 19:30 chain plan: the steps after multi_e3 (t6x384 main cases) are skipped; the chain ends after it. g_g1c.py, g_table196b.py refreshed (55 of the 102 new cases run or placed). Written 19:32:52.
- 19:33:56 appended the section 'Second sitting, on the card' at the end of REPORT.md (sha256 before 88188A1E...FC22) and FOR_THE_PAPER.md (before 0B76D44D...E552); nothing else in them changed (the text before the new section is byte for byte the same).
- 19:31:40 to 19:39:21 multi_e3 (one job): the t6x384 main cases with D16 fixed errors (arms 0.5 and 2 %, middle budget, codes' sets U;
  34 to 46 s each); its five kinetic twins not reached. 19:38 the second try of multi_e3 was set to skip; 19:39:21 the chain ended
  ('nothing left to run'). Card jobs of this sitting: 17:03:30 to 19:39:21.
- 19:39 all tables made again (g_table196b, g_g1c, g_d3sum, g_g4, g_fixedtab -> card\fixed_three.md); all 1,096 lines of the stores
  card\*.jsonl parse. The processor job (A8 fixed cases of t8x512) is finishing its last cases.
  Written 19:40:26.
- 19:43:11 the processor job ended (all 18 A8 fixed cases of the main list on t6x384 and t8x512: card\cpu_cases_a8.out). No process of
  mine runs any more (checked at 19:44:23). Final tables made again; 1,099 lines of card\*.jsonl, all parse.
- Final state: REPORT_G.md (final form), the section 'Second sitting, on the card' at the end of REPORT.md and FOR_THE_PAPER.md.
  Not run: D16 fixed cases on t8x512, the five kinetic twins of the D16 fixed cases on t6x384, the 'rest' lists, the 28 G1c fixed
  cases of rows without the parity and A2, G5, D3 (d) on the larger networks.
  Written 19:44:42.
