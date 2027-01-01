# Notes, Part VIII, round 1, first code, first sitting

- 2026-12-27 03:30:32 JST: started (clock read by command). The folder `part8\model\first` did not exist; nothing to take over.
  Read so far: RULES8.md, PLAN8.md (Section 11: no amendments yet), plan8_values.json, result_schema8.md; of `part7\model3\first`:
  HANDOVER3.md, notes.md, REPORT.md, the first 170 lines of REPORT_C2.md, cell4.py, sim4.py, card4.py, arms4.py, ladder4.py, rows4.py, tests4.py, lin4.py, grid4.py, row_check4.py, example4.py, verify4.py;
  `part7\model3\PLAN3.md` with A1 to A8, `part7\model2\PLAN2.md`, plan3_values.json, result_schema3.md.
- Processor: <processor model>, 6 cores, 12 threads. My share: 3 threads.
- 03:32:03 the card is not back: `import torch` in PY_VENV fails with error 4551 after 33 s (rule 14). So everything of this sitting runs on the processor with PY_VENV
  (Python 3.11.6, numpy 2.4.6, scipy 1.17.1). No compiler, no numba on this PC; PyTorch of PY_SYS has no LLVM (`torch._C._llvm_enabled()` False).
- 03:40:19 make8.py: cell8.py and sim8.py from Part VII's cell4.py and sim4.py by 5 + 7 named replacements. New: the clock factor g of a slot. sim8.py is the slow reference.
- 03:42 to 03:55 fast8.py: the same step written for speed (one thread, numpy and scipy's daxpy, 32 rows at once). Against sim8.py, four rows of three slots with both kinds, both friction times, levels that change,
  g = 1, 0, -1, 0.3, -0.7, noise 0, 1 and 2 (Part VII's random numbers): largest difference of an output 3.9e-15, of the largest speed 3.4e-15, of the lowest density 5.1e-15 (scratch script; it is repeated in tests8.py).
  Time of one thread with other work on the PC: 1.07 s per arm row of 17 slots without noise, 1.45 s with noise, in batches of 32 (sim8.py: about 15 s). So a group of 32 arm rows takes about 47 s on one thread.

## Generators and seeds (written before the first row with noise of a set)

- Noise of an arm row: `numpy.random.Generator(numpy.random.SFC64(seed)).standard_normal`, numbers in the order [interval of 8 steps][force, stress, contact current][place], 249 places (215 nodes and 17 beyond each end), from time 0 on.
  This is not Part VII's generator (Philox and a table), because that one takes about as long as the physics on the processor. fast8.py still has Part VII's generator for the tests (source "philox").
- `seed = 20,000,000,000 + 100,000,000 set + 1,000,000 what + 1,000 group + 2 cell + kind`
  set: R-SG-85 1, R-SG-40 2, R-OO-85 3, R-OO-40 4, U-85 5, U-40 6, S-SG-85 7, S-SG-40 8, B2-SG-85 9, B2-SG-40 10, B2-OO-85 11, B2-OO-40 12, A8-85 13, A8-40 14; what: tuning with noise 1, test at scale 1 2, test at scale 2 3; group 1, 2, ...; cell 1 ... 16; kind P 0, N 1.
- Trits, inputs (and length errors) of a group: `numpy.random.default_rng(d)`, `d = 30,000,000,000 + 100,000,000 set + 1,000,000 w + 1,000 group`, w: tuning 0 (the same trits and inputs with and without noise), test at scale 1 2 (also its noise-free twin in A8), test at scale 2 3.
  Order of the draws: trits `integers(-1, 2, 16)` (resident) or `integers(-1, 2, (16, 16))` = [cell][slot 1 ... 16] (swapped); then the inputs [cell][slot 1 ... 16]: bits `integers(0, 2, (16, 16))`, two-bit digits `integers(0, 4, (16, 16))` (index into -3, -1, 1, 3 or 0, 1, 2, 3),
  8-bit activations `integers(0, 256, (16, 16))`; then for U the length errors `choice(5 values, (16, 2), p)` = [cell][P, N].
- The base test groups are the first groups of the full size.
- Seeds of tests: 29,000,000,000 and up. Part VII used numbers up to 9,755,000,000.

## Readings of the plan (before the first counted row)

1. T0's step, axis and zeros come from held arms (third counted slot, g = +1), because T0 runs before the tuning rows of the R sets. The sets use the axis and step of their own noise-free tuning rows (1.3).
2. A row of K cells below 16 is a run of a group of 16. The zero cells alternate over the whole group (its first zero cell is zero-high), so a run may begin with a zero-low cell.
3. Joined groups (K = 32, 64): each group begins its own count of zero cells.
4. "Lowest right" for the plain read: 1 - 2 |v - c|; for the parity read: 1 - |v - c| (units of half the distance between valid counts); over the rightly decoded reads.
5. T0 (c): the "nine pairs of trits" are run as all 16 changes between the four states +1, -1, zero-high, zero-low (four of them change nothing).
6. An arm with a length error eps keeps 214 cells of the grid (each (1 + eps) times as long) and the same time step. Its contact is (1 + eps) times as long and keeps 150 ohm um at each edge, so g_c = 0.5279 (1 + eps); the conductance per area under it is unchanged.
7. The plain count is not clipped to -K ... K.

- 2026-12-27 03:58:09 to 03:59:08 T0 (t0_8.py run, 300 arm rows, t0_first.json): step 0.57907 at -33.68 deg (0.85 ps) and 0.40212 at -45.60 deg (0.40 ps); N against minus P at most 3.9e-10 steps; histories at most 2.9e-6 and 1.3e-5 steps;
  first slot after a change of weight at most 0.0014 (0.85 ps) and 0.0020 (0.40 ps) steps along, 0.0009 and 0.0012 across; clock sizes that change in every slot at most 7.4e-6 steps off the held table; no row lost.
- 04:02:10 to 04:03:31 T0 run once more with the largest speed and lowest density looked at in every step (the first run looked at every second one; with noise that can miss up to 1.3e-4 of a density): all outputs the same to the last stored digit; the first run's files are in superseded\.
- 03:59:25 to 04:04:24 tests8.py (tests8.log), all passed: (i) six stored rows of Part VII's sets HS (both friction times, noise 0, 1, 2) with Part VII's random numbers: 6.8e-13 (stored with 12 digits), largest speed and lowest density to the stored digits;
  fast8.py against sim8.py, 8 rows, also with lengths of +-2 %: 6.9e-15; (iii) step on 214, 428, 642 cells 0.57907, 0.57130, 0.56979 (0.85 ps) and 0.40212, 0.39691, 0.39591 (0.40 ps), so 214 cells are 1.84 % and 1.77 % above fine cells; (iv) read by hand: 2.2e-16.
- table8.json (table of clock sizes, g_1, g_2) frozen 03:59:23, SHA-256 161a56d34a6dad0d18e7ae248ba3595d4ebe7b012d86422b3c9bb17f942251e9.
- The plan's Section 11 read again right before the first counted run (time below): only A0, a correction of times.
- 04:04:42 to 04:10:25 noise-free tuning rows of the four R sets (512 arm rows, run_r1.log), no row lost. 04:10:26 and 04:10:27 axes frozen (cut8_R-..json, freeze_r.log), before any row with noise: step 0.57907, 0.40212 (sign), 0.57907, 0.40211 (on or off); theta -33.679, -45.600 deg; zeros below 2e-7 steps; largest |y| at g = 0 1.4e-6.
- Time: with the other lanes at work (processor at about 80 %) an arm row without noise takes 1.3 to 2.0 s of one thread and one with noise about 2.4 s (10 to 11 us per row and step); batches of 24 to 32 rows are the fastest (8: 13 to 15, 16: 11 to 11.5, 24: 9.5 to 11, 32: 10 to 12, 48: 11 to 13 us).
  With three processes a noisy arm row therefore costs about 0.8 s of the clock: 3,584 rows (the rest of the four R sets in base size) about 50 minutes.
- 04:11:21 the noisy rows of the four R sets in base size started in the background (run_r2.log): R-SG-85, R-SG-40, R-OO-85, R-OO-40.
- 04:14 to 04:16 dry8.py: the whole counting chain (all sets of the plan, in base size, on made-up outputs; dry8.log): two arms pushed on purpose are found at their places, check8.py (second reader) gives the driver's numbers in all sets. One mistake found and mended
  (sets with two tuning groups have no read of 64 cells). The parity rule is given only for signed inputs (null for bursts on or off).
- 04:17 noise8.py on the tuning rows of R-SG-85: spread of a cell 0.01482 steps, spread over root K 0.0135 to 0.0150 for K = 1 to 64, neighbouring slots and the two arms of a cell not correlated (-0.002, -0.003).
- 04:28 R-SG-85 complete (1,024 arm rows): counted at 04:29, no wrong read at scale 1 for any K, F plain 33.7 (K = 1) to 8.6 (K = 16).
- 04:39 the other lanes load the processor more now (86 %): 3.9 s of one thread per noisy arm row. Two short timings (one process, about 10 s each, beside my three): batches of 16 rows are 10 to 20 % faster than 32 under this load; 32 is faster when the PC is quieter.
  The batch size can now be set with the environment variable FIRST_BATCH (rows8.py; the running job has 32).
- 04:41 held8.py, a form of the engine for rows with held levels (one vector for the rest state): the same outputs to 2e-15, but slower (18 against 13 us per row and step). Not used; kept in superseded\.
- 05:14:58 the four R sets are complete in base size (4,096 arm rows, run_r1.log and run_r2.log), no row lost. 05:15:52 the card tested once more: not back.
- 05:16 set U started (table, trim, counted rows; batches of 16 rows).
- 05:16:08 to 05:28:41 set U in base size: table 80 held rows, trim 402 held rows (run_u1.log, run_u2.log), 512 counted rows (run_u3.log); no row lost. 05:28:44 counted (count_u.log): K = 16: 0 and 2 wrong plain of 128 (0.85 and 0.40 ps), 0 with parity.
- 05:29 to 05:31:47 rows_again.py: 36 stored rows (two of every kind of row of six sets) in mixed batches in another order: 6.8e-13; four rows with noise through sim8.py with the same random numbers: 6.9e-13. contact8.py: the reading of the contact (reading 6) changes an arm's output by at most 0.0009 steps at 2 %.
- 05:16 and 05:32 second readers: check8.py 64,896 reads of the R sets, check_u8.py table, trim and 15,872 reads of set U: no difference (3.4e-14).
- 05:34 result8.py got tables for A8 and B2, tried in the dry run (dry8.log).

- 2026-12-27 05:35:34 last build of the first sitting: REPORT.md, result8_first.json (SHA-256 06d018dca9dacd7e85c04790ed707563cf35923be3b35f927eddb01aab88aad4), HANDOVER8.md, ROWS8.md. No process of mine is running. The plan's Section 11 still holds A0 alone. Next: the second sitting (HANDOVER8.md, Section 6).

# Second sitting

- 2026-12-27 05:37:06 JST: second sitting started (clock read by command). Read first: RULES8.md, PLAN8.md (Section 11: only A0), plan8_values.json, result_schema8.md, HANDOVER8.md, notes.md, REPORT.md, ROWS8.md of the first sitting.
- 05:37:50 to 05:38:10 sitting2_check.py: four stored rows (drawn with another seed; sets R-SG-85, R-OO-40, R-SG-40, R-OO-85; noise 0, 1 and 2) run again in one batch: largest difference of an output 6.3e-13 (stored with 12 digits), of speed and density 4.4e-13. All 248 row files were made with the same three engine files that lie here; table8.json has its hash 161a56d3... So I get the first sitting's numbers.
- 05:39:28 the card tested once: not back (error 4551, now at shm.dll). Everything of this sitting runs on the processor with PY_VENV (Python 3.11.6, numpy 2.4.6, scipy 1.17.1), three processes of one thread.
- 2026-12-27 05:40:38 the plan's Section 11 read again right before the first counted row of this sitting: only A0 (PLAN8.md SHA-256 9A72812F07C5CDD9D7961CCB5A216F4D7D0C3778C7287884164CF1AD67B43735). sets8.py read against the plan's 2.4 to 2.6: trits, zero cells, digits, inputs and decoding are as the plan says.
- The base sets that are left are started in one chain (batches of 16 rows, FIRST_BATCH=16): run_s1.log (S-SG tuning without noise), freeze_s.log (axes), run_s2.log (S-SG with noise, B2-SG, A8, B2-OO in this order).
- 05:40:41 to 05:43:21 noise-free tuning rows of S-SG (128 arm rows, 2.3 to 2.7 s of one thread each with the other lanes at work, no row lost). 05:43:22 axes frozen, before any row with noise of the set (cut8_S-SG-85.json SHA-256 36510a9b..., cut8_S-SG-40.json 1ef1e00f...): step 0.57871 and 0.40173 (0.06 and 0.10 % below resident weights), theta -33.670 and -45.565 deg, zeros below 7e-5 steps. The largest speed without noise at 0.40 ps is 0.3603, 0.0003 above the 0.36 of rule 1.6 (reported, not used for a choice).
- 05:43:25 the 84 groups (2,688 arm rows) that are left of the base sets started (run_s2.log).
- Written beside the run: extra8.py (additions from stored rows: read ends, reads of 128 cells, noise against the size of the burst, pooled spreads) and check_a8.py (second reader for A8 and for g_1, g_2; the second readers of the first sitting do not cover A8).
- 05:43:25 to 06:28:25 the base sets S-SG, B2-SG, A8, B2-OO at both friction times (2,688 arm rows in 45.0 minutes of the clock, 1.00 s of the clock per arm row with three processes, 1.7 to 4.1 s of one thread by the load of the other lanes), no row lost. **All base sets of the plan are stored.**
- 06:29:50 the card tested once: not back. PLAN8.md has the same hash as at 05:40 (Section 11: only A0).
- 06:28:50 to 06:30:50 time per arm row with noise measured on three groups of R-SG-85's full size, three processes at once with batches of 32, 16 and 11 rows: 3.21, 3.40, 3.74 s of one thread, so 1.07 s of the clock with three processes. A set R in full size (2,304 more rows) then takes 41 minutes, its part at noise scale 1 (1,536 rows) 27 minutes; U 14, S-SG 21, B2-SG 14, A8 12, B2-OO 7 minutes for each friction time.
- Decision before any row of the full sizes was read: the order of the plan (R-SG, R-OO, U, S-SG, B2-SG, A8, B2-OO), but the parts of the four R sets at noise scale 2 (14 minutes each) come last, so that no piece takes more than 40 minutes and the counts at thermal noise come first. One run, run_f1.log, from 06:31.
- 06:31:08 the full sizes run (531 files, 16,800 arm rows).
- 06:32 sets8.py: `count base` counts the base size alone (sets_base.json); while a run is on, a count takes only the groups that are there without a gap. check8.py and check_a8.py take a file and set names. Counts, checks and additions beside the run are started at low priority (`start /low`), so that they take only what the three processes leave.
- 06:33 base size of the new sets counted (count_base.log) and counted again by the second readers (check8_base.log: 35,904 reads, 5e-14, 0 complaints; check_a8_base.log: 320 reads, 6e-11, 0 complaints): S-SG no wrong read for any K, plain or parity, at noise scale 1 and 2; B2-SG parity 0 wrong everywhere, plain 7 of 128 wrong at K = 16 and 0.40 ps, 1 of 256 at K = 8; B2-OO 3 of 64 wrong at K = 16 and 0.40 ps, 0 of 64 at 0.85 ps; A8 K = 16: 29.5 and 26.2 dB with noise.
- 06:34 extra8.py run once on what is there (extra8.log). 06:35 interim REPORT.md and result8_first.json (base size); the first sitting's versions of the files that were written anew are in superseded\*_sitting1.*. HANDOVER8.md got Section 7 (state of the second sitting).
- 06:37 to 06:45 fine8.py written and tested: fast8.py with three named replacements for a grid of 428 cells with half the time step and noise (a random number is held for the same time as in the sets); two rows of three slots with noise against sim8.py: 5.6e-15 (outputs), 1.1e-14 (density). It is for an addition that the plan does not ask for: is the noise of a cell the same on a finer grid. Planned after the full sizes: 4 groups per friction time. Seeds of its rows 28,000,000,000 and up, of its trits and inputs 38,000,000,000 and up (written here before its first row).
- 06:31 to 08:30 R sets at noise scale 1 in full size (64 groups each); 08:30 to 08:49 set U in full size (32 groups each). Up to 11 threads of the four lanes are busy: 2.2 to 5.1 s of one thread per noisy arm row.
- 08:45 first count of the full R sets (count_now.log): K = 16: 0 wrong plain of 1,024 in all four sets; K = 64 plain: 0, 1 (sign) and 1, 1 (on or off) wrong of 256 at 0.85, 0.40 ps; parity 0 everywhere.
- 09:05:42 set U counted in full size (count_u.log), 09:05:52 counted again by the second reader (check_u8.log: 64,512 reads, 6e-16, 0 complaints): K = 16: 0 and 8 wrong plain of 512 at 0.85 and 0.40 ps, K = 32: 9 and 16 of 256; parity 0 everywhere. The arithmetic from the table says 0.4 and 1.6 % at K = 16 and 4.4 and 9.0 % at K = 32.
- 08:49 to 10:04 S-SG, B2-SG, A8, B2-OO in full size; 10:04 to 10:37:53 the R sets at noise scale 2 (32 groups each). **All sets of the plan are stored in full size**: run_f1.log, 531 files, 16,800 arm rows in 4 h 07 min, no row lost. 10:38 everything counted (count_all.log, count_u.log).
- 10:38:17 the three second readers on the full sizes: check8.py 319,680 reads (5e-14), check_u8.py 64,512 reads (6e-16), check_a8.py 1,280 reads (5e-11); 0 complaints; 19,328 seeds of the R, S and B2 sets all different.
- 10:38:25 to 10:49:35 fine8.py run 1-4 (256 arm rows on 428 cells, 5.9 to 7.7 s of one thread each): rms of a cell 1.007 (0.85 ps) and 0.997 (0.40 ps) times that of the sets, chance 0.023 (fine8.json). No row lost.
- 10:50 to 10:52 rows_again.py fast: 84 stored rows of all 14 sets in mixed batches: 6.9e-13; rows_again.py slow new: four rows with noise of S-SG, B2-SG and A8 through sim8.py: 6.4e-13.
- extra8.py has a test of the tails: up to 3.5 times the rms as many reads as a Gaussian gives, beyond 4 times 14 against 8 (one cell, 122,880 reads) and 2 against 0.1 (64 cells, 1,920 reads).
- 10:56 last build: result8_first.json, REPORT.md, ROWS8.md, FOR_THE_PAPER.md; HANDOVER8.md Section 8.
- Time of the full sizes from run_f1.log, minutes of the clock with three processes: R-SG-85 42 (with its three timing groups), R-SG-40 39, R-OO-85 35, R-OO-40 34, U-85 10, U-40 11, S-SG-85 20, S-SG-40 21, B2-SG-85 9, B2-SG-40 7, A8-85 5, A8-40 7, B2-OO-85 5, B2-OO-40 4; 1.0 to 3.9 s of one thread per arm row by the load of the other lanes.
