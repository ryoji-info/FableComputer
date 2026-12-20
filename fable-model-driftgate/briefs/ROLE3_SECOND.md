# Round 3, role "second code": repair the switching edge, repeat the grid, confirm the final design, and the step from a wave to a gate voltage

Read `BRIEF3.md` (model, cells, rules), `BRIEF4.md` (the two-cell half adder, rows, read rule) and `BRIEF5.md` (this round) completely before you start. This file says what is yours.

## Your code, your folder, your share of the computer

- **Folder:** `phase\`. It holds rounds 1 and 2 of the second code. Read `r2\REPORT2.md`, `CHANGES.md` and the end of `r2\NOTES2.md` first. Do not change the result files of rounds 1 and 2; write round 3 into the new subfolder `r3\` (code changes stay in `code\`, each recorded in `CHANGES.md`).
- **Do not open** `gain\` or anything in it.
- **Computer:** the graphics processor is yours in this round (one job at a time; the other role does not use it), and up to 3 processor processes at a time, never more.
- **Time:** about 150 minutes. Follow the order of BRIEF5 rule 5.

## The defect to repair first

`code\r2core.py`, `R2Engine.prof_t`: the slot index is `k = floor((t - tc) / slot) + 1`, so before the centre of an edge the code still takes the old pair of levels with the ramp variable clamped to 1 (the old level), and at the centre it moves to the new pair with the ramp variable at 0.5. The level therefore jumps by half the swing at t_c = (j-1) S + 54.0 and then follows the second half of the raised cosine. The orchestrating session tested your function directly (levels -0.20 / +0.40): at t - t_c = -1.0 it returns -0.20000 where BRIEF4's edge gives -0.05000; at -0.001 it returns -0.20000 against +0.09984; from 0 on the two agree. All switched rows of your round 2 (grid, test rows, F3, F4, X1, X2) ran with this abrupt edge. Check this yourself before you change anything, and say whether you agree.

What it may have caused, for you to confirm or refute after the repair: in your round-2 grid the point G06 was not admissible because of a fluid speed of 0.408. In your stored noise-free row of G06, arm A, the largest fluid speed of a slot is 0.30 in most bit-0 slots but 0.381 and 0.385 in slots 8 and 10, which are bit-0 slots followed by a bit-1 slot in even-numbered slots (the edge kick adds to the ringing wave in one carrier phase and not in the other). After the repair, give the same per-slot values again.

Repair it so that the edge is E6 of BRIEF5 Section 2, keep the abrupt form selectable as EH (so that round 2 can be reproduced exactly: show that the EH switch reproduces one stored round-2 row to rounding), and add E3. Record the change in `CHANGES.md`.

## Tasks

### R. The common matrix of BRIEF5 Section 4 — first

R0, R1 (the test of the level function; the ten grid points again with round 2's tuning seeds, old against new; what the rule would choose; D2's tuning rows), R2 (D1 and D2: 64 rows each at thermal and twice thermal, 32 rows each at 3 and 4 times thermal; G01: 20 and 10 rows), R4, R3, R5, R6, R7.

For R3 your round-2 engine has no links. One way that needs no coupling inside the engine: the arms are not acted on by the output cells, so run the arm rows first, store their drain waves at every recorded sample (your blocks of 32 steps are fine enough to interpolate), and feed the output cells' clamps from the stored waves by the link formula of BRIEF5. Say what you did, and check it on one case against a direct coupled run if you can (your round-1 engine has links).

### B. Your own tasks (one-code results; in this order as far as time allows)

- **B1. Q10: what a port wave can make as a steady level in a following cell.** A detector cell: unshifted G1 with no clock of its own, at a bias of 0, 0.3, 0.5 and 0.7 J_th, fed at its source clamp by a continuous wave at the carrier of amplitude 0.02, 0.05, 0.10, 0.20 and 0.40 (0.40 is about the size of D1's port wave for a '1'; a link without gain cannot deliver more). After settling, averaged over 8 carrier periods, as in Q9: (i) h(L) - 1 at the drain; (ii) the mean of h - 1 over the cell; (iii) K (h - h_ref) at the drain; and (iv) the mean of h - 1 over the drain-side S stretch; with the largest fluid speed of each case. Mark every case whose fluid speed passes 0.429 as not usable. Then, as arithmetic: the largest usable steady shift against the swing an S gate needs for D1 (0.60), for D2 (0.45) and for the smallest swing of any admissible grid point (0.20). As a scale only, give (iii) in millivolts (potential per carrier = m* u0^2 x the model value / e, with m* = hbar sqrt(pi n0) / v_F at the rest density and u0 the speed unit; write the arithmetic out) beside the gate swings in millivolts on 5/5/5 and on 10/2/2. One or two sentences: how far is a wave from setting a following S gate, and what would have to supply the rest?
- **B2. Tolerances of D1, linear.** With the linearised map at D1's two states: the change of the top-gate response T at the carrier (in dB and degrees) for (i) the state's source-side level 0.02 higher; (ii) the drain-side level 0.02 higher; (iii) the bias current 2 % larger; (iv) the cell 1 % longer; (v) the source-side S stretch alone 1 % longer. For each, what it leaves on the difference port for equal bits as a share of the SUM level |T(s1) - T(s0)|, and how large the error may be if that share is to stay under 10 %.
- **B3. The stack 10/2/2 with the repaired edge.** D1's settings on your 10/2/2 cut at the same fraction of its own threshold: tuning rows, then 20 thermal and 10 twice-thermal test rows (SUM, CARRY, OR). Fluid speed, slowest wave against the drift, and the gate levels in millivolts against 5/5/5.

## Report

Your final message is `r3\REPORT3.md`: first line "Model: <the model you run as>"; then a summary of at most 12 lines; then the repair (what you found, the test, what the repair changed in the grid), R0 to R7 (tables; every count with its number of slots, noise level and design), B1 to B3 as far as done, "What I did not do or could not check", and "Processes" (every process you started is ended, or named). Every number with its kind (in-model second code, inferred, arithmetic, design) and its file. Counts are counts. Nothing is built.
