# Round 3, role "first code": the final design on the first code, its tolerances, and the data for the figures

Read `BRIEF3.md` (model, cells, rules), `BRIEF4.md` (the two-cell half adder, rows, read rule) and `BRIEF5.md` (this round) completely before you start. This file says what is yours.

## Your code, your folder, your share of the computer

- **Folder:** `gain\`. It holds rounds 1 and 2 of the first code. Read `r2\REPORT2.md`, `CHANGES.md` and the end of `r2\NOTES2.md` first. Do not change the result files of rounds 1 and 2; write round 3 into the new subfolder `r3\` (code changes stay in `code\`, each recorded in `CHANGES.md`).
- **Do not open** `phase\` or anything in it.
- **Computer:** up to 3 processor processes at a time, never more, also not for short checks. The graphics processor belongs to the other role in this round; do not use it.
- **Time:** about 150 minutes. Follow the order of BRIEF5 rule 5.

## What round 2 of this code left you

- The driver `code\ha\g2_row.py` runs arm rows as BRIEF4 asks (clock through the top gate, switched S-gate levels with the raised-cosine edge E6, the 256-tone noise, phasors at the five read ends); `code\ha\g2_an.py` holds the read rule; `code\ha\g2_e3.py` ran output cells behind the ports for your candidate C6.
- **D1 of BRIEF5 is your grid point G09; D2 is your candidate C6.** Their tuning rows, axes, thresholds and read ends are frozen as in `r2\grid.json` and `r2\e1_tune.json`. Your stored batches of 1,024 counted slots at thermal and twice thermal noise (D2: `r2\runs\post\j1.json`, `j2.json`; D1: `x1.json`, `x2.json`) stand; round 3 does not repeat them.
- Your round-2 tasks E3 (output cells), E4 (slot) and E5 (unequal arms) were run for C6. Round 3 runs them for D1, by the definitions of BRIEF5 (R3, R5, R4), which follow yours closely. Read the definitions; where they differ from what you did in round 2, BRIEF5 holds.

## Tasks

### R. The common matrix of BRIEF5 Section 4 — first

R0, R1 (the OR axis for D1 and D2 from the stored noise-free tuning rows), R2 (D1: 20 thermal and 10 twice-thermal new rows; D1 and D2: 32 rows each at 3 and at 4 times thermal; OR also on the stored batches, marked as BRIEF5 says), R4, R3, R5, R6, R7.

### A. Your own tasks (one-code results; in this order as far as time allows)

- **A1. The form of the switching edge (D1).** The edge forms E3 and EH of BRIEF5 Section 2 in place of E6: for each, one noise-free row and 8 thermal rows per arm. Report (i) margins, figures of merit and the largest fluid speed with axes derived by the rule from these rows, beside those of E6; (ii) the wrong counts of the 128 slots when D1's frozen E6 axes and thresholds are used unchanged. Does the form of the edge matter?
- **A2. Tolerances (D1), time domain.** One thing off at a time: (i) arm B's clock 5 % stronger; (ii) both clocks 10 % weaker; (iii) both clocks 10 % stronger; (iv) arm B's bias current 2 % larger; (v) both levels of arm B's source-side gate 0.02 higher (5.45 mV). For each: the noise-free row pair (with D1's frozen axes: is every slot right, and what is the lowest right level of SUM, CARRY and OR; and the margins with axes derived anew), and 8 thermal rows with D1's frozen axes (wrong counts of 128). One line per case on what it costs.
- **A3. Data for the figures (D1).**
  - `r3\traces_D1.npz`: as your `r2\traces_best.npz`, for D1: one noise-free row pair and one thermal pair, slots 3 to 9, 100 samples per carrier period: time, the clock, the two source-side S-gate levels, y_A, y_B, y_A - y_B, y_A + y_B; and, if R3 is done, the drain waves of the two output cells X_S and X_C of the noise-free row over the same slots.
  - `r3\profiles_D1.npz`: for the two held states of D1 (s = -0.20 and s = +0.40; R6's rows): h(x,t) - h_s(x) and u(x,t) = q/h on all nodes at 32 equally spaced times over the carrier period that ends at D1's read end in slot 4; x in nm, the rest density profile h_s(x), and the positions of the S-gate edges.
  - `r3\figdata_README.md`: the arrays, their shapes and units.
- **A4. Heat and physical units.** With your `code\chk\heat.py` of round 1: the heat per area of an arm cell at D1 and at D2 in both states, against Part I's working point (1.27 kW/cm2) and against your round-1 value for G1 at 0.7 J_th. Then a table for D1 and D2 in physical units, with the arithmetic written out: bias current per unit width (A/m), the two gate levels and the swing in millivolts (parallel plates, 5 nm), the clock swing in density and in millivolts on a 5-nm top gate by the same rule, the slot, the window and the read end in picoseconds, the cell length and the S-gate widths in nanometres.

## Report

Your final message is `r3\REPORT3.md`: first line "Model: <the model you run as>"; then a summary of at most 12 lines; then R0 to R7 (tables; every count with its number of slots, noise level and design), A1 to A4 as far as done, "What I did not do or could not check", and "Processes" (every process you started is ended, or named). Every number with its kind (in-model first code, inferred, arithmetic, design) and its file. Counts are counts. Nothing is built.
