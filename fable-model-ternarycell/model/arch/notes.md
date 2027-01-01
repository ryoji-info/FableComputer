# Lane arch, round 1 of Part VIII: working notes

Lane: arch (PLAN8.md, Section 6). Subagent on Claude Opus 5.6 (as its system prompt names it).
Label of everything here unless said otherwise: design arithmetic (one program); published work (whitepaper, with page);
external (Part III, Part VII, with section).

## Clock (27 December 2026, JST, read from the computer)

- 03:30 start; the folder did not exist. RULES8.md and PLAN8.md read in full.
- 03:45 `error_model.json`, first form (SHA-256 EE20D424...FEB63; kept as `out\error_model_first_form_0345.json`).
- 03:51 workload and unit arithmetic. 04:00 machine, netlist, cached keys, check of the cloud record.
- 04:09 first full form of REPORT.md. 04:12 plan read again: amendment A0 only corrects two times of the plan.
- 04:12 interim files of lane design read (noise and lengths): they agree with the cloud record's values used here.
- 04:15 `error_model.json`, second form (SHA-256 3217544D...DA770). 04:18 slots per read tested by draws; report rebuilt.
- 04:23 lane design's predictions found (stored 04:16:46, SHA-256 8D415F5F...8829BA) and its budget of a row; taken over with
  `take_design8.py` into `design_numbers8.json`; they replace the cloud record's noise, slopes and clock table.
- 04:41 `error_model.json`, final form (SHA-256 043A94BD...0C213C), with lane design's whole budget; everything rebuilt.
- PY_VENV (Python 3.11.6, numpy 2.4.6), 2 threads, everywhere. No PyTorch, no graphics card, no network.

## Files of this folder

| file | what |
|---|---|
| `REPORT.md` | the report; built by `collect8.py` from `report_text.md`, `state_other.txt` and the result files |
| `result_arch.json` | every result of the lane with labels, inputs and tests |
| `error_model.json` | the error model for lane err, final form of this lane; `make_error_model.py` writes it |
| `FOR_THE_PAPER.md` | text of 700 words, two tables, claims with labels and sources |
| `unit8.py` | bit-exact arithmetic of the unit, six input codes, errors in the reads; `t_unit8.py` tests it (10 of 10) |
| `reader8.py` | reader of published parts from Part VII's numbers (17 reference values met within 2 %) |
| `work8.py` | workload and input data (11 of 11 checks against Part III and the whitepaper) |
| `arith8.py` | cloud cases again (24 of 24 agree), versions, drawn dot products with unequal arms |
| `machine8.py` | cells, area, reads, clock, traffic, held / in between / swapped, tiers, comparison; `t_machine8.py` works 31 numbers out a second way (all the same) |
| `netlist8.py` | adders left for the electronics (14 netlists, all exact; Part III's 236 + 12 in 8 stages met) |
| `kv8.py` | cached keys held as trits or as one level |
| `slots8.py` | slots per read tested by drawn dot products (25 of 26 on the expected side, one on the edge) |
| `check_cloud8.py` | the cloud record's arithmetic number by number (40 of 46 the same) |
| `take_design8.py`, `design_numbers8.json` | the numbers taken from lane design, with the hashes of their files |
| `collect8.py` | gathers everything; order to repeat: take_design8 (needs lane design's folder), t_unit8, work8, arith8, machine8, t_machine8, netlist8, kv8, slots8, check_cloud8, make_error_model, collect8 |
| `out\` | outputs of all programs; `out\tables8.md` holds all tables |

## Sources read

- Whitepaper extract, all 10 pages. Part III as text, lines 1 to 714 (Sections 1 to 9), and `digital_lane_bonsai.py` with its
  output. Part VII, Sections 3, 4, 7 to 14.1; its physics reports of rounds 2 and 3 in the parts on reader, stage and energy.
- Cloud record: counts.py, u1_unit.py and their outputs, s1_read.out, s1b_trim.out, s2_read_*.out, k2_read.txt, the notes and
  the hand-over note (read, not copied). None of its programs was run here.
- Lane design: notes.md and noise8_85_100.json, noise8_40_100.json (interim, 04:12); REPORT.md (interim form of 04:20),
  predictions8.json, predictions_tables.md, q_d_read.log, q_d_budget.json (04:23).

## Findings in short

1. With Part VII's published parts the reads cost 1.5 to 8.9 J per token (rows of up to 16); a whole graphics card 1.95 J.
2. With one comparator per cell the electronics behind the reads add as much as without arms (248 full adders per 32 products),
   behind single cells twice as much (504). Only a binary converter on longer rows saves adders.
3. Held weights take 91 / 70 / 24 % of the traffic away at 4 k / 32 k / 262 k; one stream 369 -> 1,219 tokens/s at 3 TB/s (32 k).
4. 16 tokens per loading: 13 swapped units reach 87 % of the held version's total rate.
5. The zigzag can carry data, not the wave (22 to 171 dB across a tier); four matrix steps per block: out, back, out, back.
6. A2 (two bits per slot, rows of 16): 49 / 27 dB with hot arms, fails with arms 0.5 % unequal; A8: 22 / 18 dB. With lane design's
   whole budget and a trim: D16 with the parity 0 wrong of 2.05 million in all three classes, A2 passes at 0.85 ps in two of them.
7. The cheapest row length hangs on the reader's load: 2 to 4 cells at 0.5 fF, 8 at 2 fF, 16 at 6 fF.

## Caution for whoever goes on

- "Short rows are cheapest to read" holds for a reader with fixed noise and fixed load. A receiver matched to each row would
  lose less with long rows. Lane physics should decide.
- Part VII's "about 1 W" per stage is a flip-flop (0.5 W) and a selector as driver (0.5 to 0.8 W); a read needs no driver, and
  the amplifier's power is not in Part VII's list. The joules of the reads are an order of magnitude, not a design value.
- All noise and slopes here: lane design's (one program) and Part VII's hot arms. `error_model.json`, to_replace_later, says
  which numbers of the two codes should take their place.
- One reader for several tiers (only one block works at a time for one stream) was not worked out.
- Slips that were put right: twice a time stood in these notes that the clock had not reached yet; the exactness test's last
  line first did not depend on its result; a first count of the agreeing cloud cases said 23, it is 24.
