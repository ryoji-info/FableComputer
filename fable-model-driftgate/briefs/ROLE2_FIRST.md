# Round 2, role "first code": the two-cell half adder by phase control, design search and large counts

Read `BRIEF3.md` (model, cells, rules) and then `BRIEF4.md` (this round) completely before you start. This file says what is yours.

## Your code, your folder, your share of the computer

- **Folder:** `gain\`. It holds round 1 of the first code: `REPORT.md`, `NOTES.md`, `CHANGES.md`, `MATRIX.md`, `matrix.json`, the code in `code\ha\` (`g_engine.py` with class GSim, `g_lib.py` and the drivers `g_*.py`) and `code\chk\`, and the runs in `runs\`. Read `REPORT.md`, `CHANGES.md` and the end of `NOTES.md` first. Do not change round 1's result files; write round 2 into the new subfolder `r2\` (code changes stay in `code\`, each recorded in `CHANGES.md`).
- **Do not open** `phase\` or anything in it: the other role works there with the second code, and each role is blind to the other's round-2 results.
- **Computer:** the graphics processor (keep your use under 7 GB; the other role may use up to 4 GB of it) and up to 3 processor processes at a time.
- **Time:** about 150 minutes. Plan for it: the common grid and its test rows first (BRIEF4 rule 3).

## What round 1 of this code left you

- The model of BRIEF3 Section 4 runs in `g_engine.py`: drift, rest density from the S gates (static or switched), stiffness by Part I's Eq. (1), the mass factor, bursts, noise, links. Part V's regression passed at 1e-12 before and after the changes.
- Thresholds, gains, compression and the S-gate maps of G1 are in `MATRIX.md` and `runs\map\`. Your J_th of the unshifted G1 is 0.11950.
- The burst driver had a bug in its clock mask, fixed at 21:12 (see `NOTES.md`); use the fixed driver.
- Round 1 read its half adder by the size of the drain wave with a threshold at a geometric mean. Round 2 reads by projection against the clock phase (BRIEF4 Section 4). Do not carry the old read rule over.

## Tasks

### K. The common grid (BRIEF4 Section 5) — first

- **K0.** Regression: Part V's job `reg` with your copy before you change anything in round 2 and again after your changes (tolerance 1e-12).
- **K1.** What the grid needs in the code: the clock through the top gate with the slot window (BRIEF4 Section 2); arm rows with the bit sequences of BRIEF4 Section 3; the drain wave as y = h(L,t) - h_ref(L,t); phasors at the five read ends; a noise tone set that does not recur within a row. Then the checks of BRIEF4 5.4.
- **K2.** The ten grid points with their tuning rows; `r2\GRID.md` and `r2\grid.json`.
- **K3.** The choice by the rule, then the test rows for the best point and for G01.
- **K4.** Q9 (BRIEF4 5.5).

### E. Your own tasks (one-code results; do them in this order as far as time allows)

- **E1. A wider search.** The grid has ten points; the space is larger: bias 0.5, 0.6, 0.7 J_th (and 0.4 if 0.5 turns out best), levels s0 from -0.30 to 0 and s1 from +0.10 to +0.40 on the source-side gate, the drain-side gate as a second knob, clocks from 0.0197 up to where the fluid speed reaches its limit. A cheap way to screen: single cells held in one state with the burst clock, without switching, give the level Z(s) and the noise spread N(s) of each state at each clock and bias; from them estimate |Z(s1) - Z(s0)| / (2 sqrt(N(s0)^2 + N(s1)^2)) for every pair, and then run the best few pairs as switched tuning rows by the rule of BRIEF4. Say what you screened and how. If a point beats the grid's best on its tuning rows and is admissible, give it test rows with new seeds (320 and 160 counted slots) and report it beside the grid's best.
- **E2. A large batch for the best design** (the grid's best, or E1's if it is better): 64 rows with thermal noise and 64 rows with twice thermal noise, new seeds, 1,024 counted slots each. Wrong SUM, wrong CARRY, lowest right levels, largest fluid speed.
- **E3. Ports that feed cells.** The same design with one output cell behind each port: an unshifted G1 at the same bias, without a clock of its own, with its own clamp noise, fed through Part V's links (difference port: delays of 1 and 1.5 carrier periods; sum port: both 1 period). Choose the link gain by a rule you state before running (for instance: the largest input of the output cell equals the arm clock A_clk). Read SUM and CARRY at the drains of the output cells by the rule of BRIEF4 Section 4 with axes and thresholds from a noise-free row (the read ends may lie one link delay later; say what you used). 20 thermal and 10 twice-thermal rows. How much do the output cells cost against the ports themselves?
- **E4. The slot.** The best design at 0.75, 1.0 and 1.5 times Part V's slot (window, edges, switching edge and read ends scaled alike): noise-free margins, and 8 thermal rows each (F_S, F_C, wrong counts of 128).
- **E5. Unequal arms.** Make arm B 1 % longer (every stretch times 1.01) and run the best design's noise-free row: what is left on the difference port when the bits are equal, and what happens to m_S and m_C? Then find the offset added to both levels of arm B's source-side S gate that brings the equal-bit level back down (a short search), and report the offset in density and in millivolts (parallel plates, 5 nm) and the margins after it. One sentence on what this says about how closely two arms must match, and whether a gate voltage can trim it.
- **E6. Traces for figures.** For the best design, one noise-free row and one thermal row: store every 8th time step of the clock, the two S-gate levels, y_A, y_B, y_A - y_B and y_A + y_B over slots 3 to 9 in `r2\traces_best.npz` (numpy), with a short `r2\traces_README.md` naming the arrays and units.

## Report

Your final message is `r2\REPORT2.md`: first line "Model: <the model you run as>"; then a summary of at most 12 lines; then K0 to K4 (the grid table with every point, the choice, the test counts), E1 to E6 as far as done, "What I did not do or could not check", and "Processes" (every process you started is ended, or named). Every number with its kind (in-model first code, inferred, arithmetic, design) and its file. Counts are counts. Nothing is built.
