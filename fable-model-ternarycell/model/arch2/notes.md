# Notes, lane arch, second sitting (`arch2\`)

Model: Claude Opus 5.6 (as my system prompt names it). Started 27 December 2026, 17:00:51 JST (clock read).
Folder did not exist when I started; nothing taken over from an earlier sitting of this task.

Order of worth (task text): M1, M3, M4, M2, M8, M5, M7, M6.
Threads: 2. No card. Web reading only for M5.

## Log
- 17:00 RULES8.md, PLAN8.md read in full (amendments A0 to A2b). First form of REPORT.md at 17:01.
- then read: arch\REPORT.md and its programs; check\REPORT.md, findings.json, out\c1_budget, c8_energy, c1_netlist, c3b_repeat;
  physics\REPORT.md, outer_components8.json, sources.md, p3_reader8.py, p67_8.py, p2_noise_summary, p2_rows_summary, p3_field8, p3_line8,
  p4_lines8, p5_hold8; merge\COMPARE8.md; design\REPORT.md, design_choice8.json; both recount reports; err\REPORT.md;
  design\REPORT_G.md and err\REPORT_G.md (interim forms: nothing counted in the first, G1 done in the second); RESULT_ROUND1.md.

## Findings that are mine (M1): A1 to A16 (16) and B1 (shared: "both reports"). Findings of lane err alone: E1 to E19.

## The design idea for M3 (to be put into numbers)
- rows of 16 as four taps of 4 cells; every tap is decoded by itself (parity rule, 5 valid counts); logic adds the four counts.
  That is not physics' "16 cells with 4 taps", which adds the four mixers' outputs at base band: there the noise of four mixers is on one count.
  Decoding each tap by itself needs about a quarter of the read time (K = 4 on one tap: 5 / 10 slots for 1e-9, against 21 / 47).
- with taps of 4 the fixed errors halve too: check whether the trim can go (A12).
- slow input: one common burst (a pulse, no data) of N slots per nanosecond; the data only choose the sign of a line in the pause (about 1 GBd).
  Then the slow input costs no energy. (own proposal: design, inferred)
- three error targets side by side: Part III's line (520,808 wrong reads per token); less than one wrong read per token; 1e-9 per read (physics).
- two accounts side by side: at the devices; from the supply (0.2 % at 1 THz).

## Programs (all mine, PY_VENV, -B -X utf8)
- reader9.py: physics' reader arithmetic written again; test against p3_reader8.json (t_reader9).
- machine9.py: M3, M4, M6, M7.
- make_error_model2.py with unit9.py: M2.

## Things to watch
- RESULT_ROUND1.md, line 72, says "With a perfect reader one read of a row of 16 on one tap lasts 61 / 139 slots": that is the published reader A
  (physics P3), not a perfect one. A slip in the summary of the orchestrating session; to be named in my report.

## 17:16 JST (clock; I had first written 17:20 without looking), first numbers of M3, M4, M6, M7 (out\machine9.json, out\machine9.out)
- reader9 repeats physics' table: 48 of 48 slot counts, energies within 7e-4 (that lane used clock powers rounded to 0.1 uW), F of 180 rows to 3e-16.
- taps of 4, each decoded by itself: 5 / 10 slots for 1e-9 (physics: 21 / 47 for four taps added at base band), 5.9 / 12.0 J from the supply (24.4 / 55.8).
- less than one wrong read per token: 6 / 12 slots with a trim, 8 / 21 without; 7.1 / 14.4 J and 9.4 / 25.1 J per token in all (held, 32 k). Part III's line: 3 / 5 (6 without trim) slots, 4.2 / 6.1 (7.3) J.
- without a trim a row of 16 decided as ONE count cannot reach less than one wrong read per token at any read time (fixed error 0.177 / 0.205 above 1/6.5); taps of 4 can.
- oscillators of the mixers are 94 to 95 % of the supply energy.
- two bits per slot: 59 / 140 slots with a trim (33.7 / 80.9 J), never without. One slot per activation: 8,204 / 17,587 slots for the line by noise alone; fixed errors stop it at 34 / 33 dB (trimmed) and 25 / 24 dB.
- perfect reader, one slot per read: 0.0443 / 0.0732 J from the supply: physics' 0.04 / 0.07 confirmed; memory 0.079 J (held) is already more.
- at the gates 0.089 / 0.146 mJ; the whole adder tree of Part III at 7 nm: 0.174 mJ; adders saved by taps of 4: 0.045 mJ, by rows of 16: 0.123 mJ.
- heat with the sources in the tiers allows 26 to 100 (0.85 ps) and 10 to 37 (0.40 ps) tokens/s (no trim); sources outside: 1,500 to 8,000.
- KV cache in the gates costs 206 / 550 times the traffic it saves.
- slip corrected at once: fixed errors in A8 first had the formula of the noise (23 dB); right: 33.8 / 32.5 dB.

## 17:30 JST (clock), M2, M5, M1 numbers stored; what is left: collect9.py (result_arch2.json, tables), REPORT.md, FOR_THE_PAPER.md, sources.md
- error_model2.json (make_error_model2.py): 10 of 10 tests of the closed forms against drawn reads; two earlier forms failed (digits taken as equally frequent in all places: 3 dB off; places taken as
  independent: 1 to 1.4 dB off with fixed errors) and were replaced by the expectation of every read.
- two bits per slot, rows of 16, hot arms, read of one period: 44.5 dB drawn (44.4 expected) at 0.85 ps, 24.0 at 0.40 ps. So lane check's A3 ("about 39 dB, no longer pass at 0.85 ps") is taken for the noise and refused
  for this conclusion: the top place holds only 15 % full-size digits for such activations, and small bursts are quieter. It stands on the line within the error of the noise (3 % of the noise = 2 dB).
- chips9.py: existing chips are better (0.047 J Taalas scaled, 0.20 J NorthPole scaled, against 7 to 25 J).
- t_machine9.py: 44 of 44 by a second way (first run 43 of 44: I had typed a fixed error from memory).
- lane design's second sitting (still running) has counted its budget with all errors at once: F 0.95 to 1.01 of its budget; I set its counts into error_model2.json (interim, 17:22:34).
- lane err's second sitting (still running): no number of it is used; its interim report says parity rows stay near the floor for arms 1 % unequal, plain rows and A2 cost 50 to 100 times more.

## 17:42:15 JST (clock), end of the sitting
- all parts M1 to M8 done and stored; nothing skipped. Tests: reader 48 of 48, second way 44 of 44, closed forms 10 of 10, layout and word limit passed (out\t_layout9.json).
- order of the rebuild: chips9 (needs machine9.json) -> machine9 (needs chips9.json for M4 against chips) -> make_error_model2 -> t_a2_drawn -> extra9 -> t_machine9 -> m1_9 -> collect9 -> paper9 -> report9 -> t_layout9.
- for the paper: the three readings that contradict other lanes are in REPORT.md, 'Against the plan's expectations and against other lanes'.
- SHA-256 (first 16 digits), time of the last change, file:
- 454BB95673BED006  17:42:14  REPORT.md
- 94BC76E8B18B22DD  17:42:14  result_arch2.json
- CBA869A808C8DC9E  17:40:51  error_model2.json
- E6B98FA35E66E850  17:42:14  FOR_THE_PAPER.md
- F504CC70B3E9114C  17:37:25  sources.md
- D8A2705A465D3568  17:18:19  reader9.py
- 57A45D08C18B916C  17:24:59  machine9.py
- 2E05B872867230DF  17:39:52  make_error_model2.py
- 046949E824A84F59  17:42:12  chips9.py
- E06467D41415E34D  17:30:48  extra9.py
- 7B0C9955E2E67F28  17:42:12  collect9.py
