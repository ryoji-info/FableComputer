# Round 2, role "second code": the two-cell half adder by phase control on the second code, blind, and what the linear picture says

Read `BRIEF3.md` (model, cells, rules) and then `BRIEF4.md` (this round) completely before you start. This file says what is yours.

## Your code, your folder, your share of the computer

- **Folder:** `phase\`. It holds round 1 of the second code: `REPORT.md`, `NOTES.md`, `CHANGES.md`, `MATRIX.md`, `matrix.json`, `STACKS.md`, the code in `code\` (`va_h_core.py` with the mass factor, `p6core.py` with the cells, the linearised one-step map and the batched time-domain engine TEngine, and the drivers `matrix_*.py`, `d3*.py`, `d4_*.py`, `d56_*.py`), and the runs in `runs\`. Read `REPORT.md`, `CHANGES.md` and the end of `NOTES.md` first. Do not change round 1's result files; write round 2 into the new subfolder `r2\` (code changes stay in `code\`, each recorded in `CHANGES.md`).
- **Do not open** `gain\` or anything in it: the other role works there with the first code, and you are blind to its round-2 results.
- **Computer:** up to 3 processor processes at a time. Your time-domain engine is the slow part (round 1: about 3 seconds per cell and slot on the processor). You may try it on the graphics processor: first show on one short job that the graphics-processor run agrees with the processor run to 1e-9 relative, then use at most one such job at a time and stay under 4 GB of its memory (the other role uses it too). If it does not agree or is not faster, stay on the processor and say so.
- **Time:** about 150 minutes. Plan for it: the common grid and its test rows first (BRIEF4 rule 3). One design point of the grid is 2 arms x 9 rows x 17 slots; batch the rows.

## What round 1 of this code left you

- The model of BRIEF3 Section 4 runs in `p6core.py` on Part V's second code with the mass factor. Part V's regression agreed to rounding before and after the change.
- Your J_th of the unshifted G1 is 0.119222 (240 cells). The S-gate maps of G1 are in `runs\d3map_lin_G1.json` (linearised, 289 points) and `runs\d3map_a1_G1.json`.
- Round 1's half adder (`code\d4_ha.py`, `code\d4_read.py`) had four cells: two arms, a SUM cell behind the difference of the arms, and a chain cell for CARRY. Round 2 drops the two following cells and reads at the ports of the two arms (BRIEF4 Section 2), CARRY from the sum port. The read rule is that of BRIEF4 Section 4; it is close to round 1's but not the same (five read ends, the port phasors, the figure of merit). Do not carry the old thresholds over.
- Use the cell lengths of BRIEF3 4.3 for G1 (136.056 / 85.290 / 136.056 nm), as round 1's matrix did.

## Tasks

### K. The common grid (BRIEF4 Section 5) — first

- **K0.** Regression: Part V's stored job (`va_regcmp.py`, as in round 1) before you change anything in round 2 and again after your changes.
- **K1.** What the grid needs in the code: the clock through the top gate with the slot window (BRIEF4 Section 2); arm rows with the bit sequences of BRIEF4 Section 3; the drain wave as y = h(L,t) - h_ref(L,t); phasors at the five read ends. Then the checks of BRIEF4 5.4.
- **K2.** The ten grid points with their tuning rows; `r2\GRID.md` and `r2\grid.json`.
- **K3.** The choice by the rule, then the test rows for the best point and for G01.
- **K4.** Q9 (BRIEF4 5.5).

### F. Your own tasks (one-code results; do them in this order as far as time allows)

- **F1. What the linear picture predicts.** With the linearised one-step map, compute for each state of each grid point the response T(f) of the cell across the noise band (f0 +- 25 %), for the clock (top gate) and for the clamp noise. From it: the steady level of each state for a small clock, and the spread per quadrature that thermal clamp noise makes at the drain (a stationary estimate: the noise power through |T(f)|^2). Predict F_S and F_C of each grid point as |T(s1) - T(s0)| A_clk / (2 sqrt(N(s0)^2 + N(s1)^2)) and compare with the tuning rows. Where do they differ, and is the difference compression, the burst, or memory from slot to slot? Then use the linear estimate as a map: over bias 0.4 to 0.8 J_th and levels s0, s1 on the source-side gate, where is the figure of merit largest per unit clock, and what does the map say about the trade between voltage swing, speed (the decay rate of the slower state) and noise?
- **F2. Unequal arms, linear.** How much do the size and the phase of T at the carrier change for a 1 % longer cell (every stretch times 1.01), for a 1 % longer source-side S stretch alone, and for a 1 % larger bias current? What offset on the source-side S gate takes the phase error of the 1 % longer cell out, in density and in millivolts (parallel plates, 5 nm)? What is left on the difference port for equal bits before and after that trim, as a share of the SUM level?
- **F3. The stack 10/2/2.** Round 1 found that 10/2/2 needs 2.5 times less S-gate voltage. Run the best point of your grid on the 10/2/2 cell (your own cut of round 1) at the same fractions of its own threshold and the same shifts: tuning rows only. F_S, F_C, fluid speed, slowest wave, and the bit voltage in millivolts against 5/5/5.
- **F4. Clock at the clamp.** The best point of your grid with the clock at the source clamp instead of the top gate: tuning rows. Is it the same half adder?

## Report

Your final message is `r2\REPORT2.md`: first line "Model: <the model you run as>"; then a summary of at most 12 lines; then K0 to K4 (the grid table with every point, the choice, the test counts), F1 to F4 as far as done, "What I did not do or could not check", and "Processes" (every process you started is ended, or named). Every number with its kind (in-model second code, inferred, arithmetic, design) and its file. Counts are counts. Nothing is built.
