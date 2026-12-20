# Role: the cell with drift gain and a half adder by gain control (first code)

Read `BRIEF3.md` first, completely. This file is your task.

Your folder: `gain\`. Write nowhere else. Do not open `study3\phase\`.
Your share of the computer: the graphics processor if you need it, and three processor processes at a time. The other subagent runs three processor processes.
Aim: about 120 minutes. Order of work = order of the tasks. If time runs short, drop from the end, and say what you dropped.

## What you are to find out

The author wants the cell of Parts I to III (a cell under a top gate that amplifies a 1-THz wave by a drift current) with Part V's S gates under it, and hopes that voltages on the S gates let it work as a half adder by gain control or phase control (BRIEF3, Sections 1 and 2). You answer, with the first code:

1. Does the dual-stacked cell G0 amplify as Part I's cell does: its threshold, its gain at 0.7 of the threshold, its compression, its room under the velocity ceiling?
2. How strongly does a voltage on an S gate control the gain? What swing, in density and in millivolts, switches a cell from amplifying to not amplifying, and how fast?
3. Can two such cells, each taking the two input bits as voltages on its two S gates, give SUM and CARRY (a half adder by gain control), with thermal noise, under the ceiling?
4. What would a second stage need: how large a voltage would a 1-THz output wave have to put on an S gate?

## What is already in your folder

A subagent with this same role worked in your folder for about 15 minutes this evening (from 20:22) and was then stopped by the orchestrating session, because the brief had to be corrected in one point: the force term now carries the mass of the carriers (BRIEF3, Sections 4.1 and 4.6), there is a second cell G1 and a rule for the main cell (Section 4.3), a '1' is now A1 (Section 4.5), and the control value for the cell GI is 0.1477 (Section 4.10). Your folder holds what that subagent left: `NOTES.md`, a skeleton `REPORT.md`, the copied code in `code\`, new files it began (`code\ha\g_engine.py`, `g_lib.py`, `g_passive_check.py`, `g_growth.py`, `g_cw.py`), the regression run in `runs\reg\` (it passed at 1e-12 with the copied code before any change; repeat it after you have changed the force term), and runs that were cut off when it was stopped (`runs\growth\`: growth scans for G0 and GI; `runs\npp\`: a check of 400 against 750 steps per period): their outputs may be missing or partial, so do not rely on them. Read `NOTES.md` and those files first. Keep and use what is right, change what the corrected brief changes, and say in `NOTES.md` what you took over and what you redid. The work is yours to answer for: check anything you keep. Nothing of that subagent is still running.

## Tasks

**C0. Start (first 15 minutes).** Copy the first code into `code\` (from Part V's package `ha\`, or from `study\map\code\` if you want its tools). Write the skeleton of `REPORT.md` and start `NOTES.md`. Run Part V's regression job with your copy against Part V's stored result with `ha_check.py` at tolerance 1e-12 (in `study\map\code\ha\` the job is `jobs_part5\reg.json` and the stored result `res_part5\reg.json`). If it fails, stop and report.

**C1. The model of BRIEF3, Section 4, in your copy.** The drift current J with the drift term −(q − h J/h_s)/τ; the rest density h_s(x) from S-gate voltages with the stiffness adjusted and the mass factor in the force term (Section 4.6), static and switching in time; a drive at the clamp at any frequency near the carrier, continuous or in bursts; no pump. Check that with J = 0, h_s = 1 and no pump your new code path gives the same numbers as the old one for a passive cell, and write every change into `CHANGES.md`.

**C2. Control on the cell GI, then the common matrix** (BRIEF3, Sections 4.10 and 5). First the cell GI without viscosity on a fine grid: the threshold must come out near 0.1477 (BRIEF3, Section 4.10, on why not 0.1493), and the regenerative gain of a small continuous wave at the carrier at 0.7 of your threshold near +10.6 dB; say how near and why not nearer. Then the whole matrix, with Q1 first for all three cells, because Q1 decides the main cell. Write `MATRIX.md` and `matrix.json`.

**C3. Gain control by the S gates (the main cell of BRIEF3, Section 4.3; viscous; fixed current 0.7 J_th of the unshifted cell).**
- (a) The map: G (in dB against the unshifted cell) and the phase, small-signal continuous wave, over a grid of the two S-gate shifts σ_1 and σ_2 from −0.4 to +0.4 in steps of 0.05 (289 points; batch them). Mark the points where the cell passes its threshold and where the ceiling or the Landau ceiling is passed. Repeat the map with a '1' drive (A1). If the main cell is G1, make the small-signal map for G0 as well.
- (b) From the map: the smallest swing of one S gate, and of both together, that turns the gain down by 10 dB and by 20 dB; in density and in millivolts.
- (c) Do the two S gates act alike? If not, say what unequal swings or what widths of the two S gates would balance them, and test one balanced design by a direct run (the cell's lengths rescaled so that its fundamental stays at the carrier).
- (d) Other working biases: the same questions at 0.5 and 0.8 J_th, on a coarser grid.

**C4. A half adder by gain control.** Two cells. Each takes bit a as a voltage on its source-side S gate and bit b on its drain-side S gate (two levels per gate: the level for 0 and the level for 1), and both are fed the same clock bursts at the clamp. Choose from the map of C3 the four levels of the SUM cell so that it amplifies when exactly one bit is 1 and is turned down when both are 0 or both are 1, and the four levels of the CARRY cell so that it amplifies only when both are 1. The two cells may have different levels and different widths. Say what the worst ratio is between the weakest "on" and the strongest "off" output, for each cell, from static runs first.
Then the dynamic run: Part V's slot (14.49 ps) and window; a clock burst of A1 in every slot; the input bits change every slot in the pattern (1,1) (1,0) (0,1) (0,0) (1,0) (0,1) (0,0) (1,1), repeated; the S-gate voltages switch between slots with a raised-cosine edge that you choose and report (start with the 20 % of the slot in which the window is off). Read |Z| of each cell in each slot.
- Noise-free, 16 slots: the levels of every slot, the worst on/off ratio, the largest fluid speed. Is anything left over from the switching itself (a run with no clock burst shows it)?
- Before any noisy run, fix the read rule in `NOTES.md` (BRIEF3, rule 13): one threshold per cell between "on" and "off", taken from the noise-free row.
- With noise: 8 rows of 16 slots at 0.0038 and 4 rows at 0.0076: the count of wrong SUMs and wrong CARRYs, and the smallest distance of any output from the threshold in units of the spread of that level.
- The slot rate: repeat the noise-free run with slots of 0.75 and 0.5 times the length (window and edges scaled alike). Where does it stop working?
If the map of C3 allows no such levels for one cell (for example because the gain only rises or only falls with the S-gate shifts, so that no single cell can be "on" for one bit and "off" for both), say so, show the best that one cell can do, say what stands in the way (too wide a resonance, the threshold, the ceiling), and then build the half adder from more cells, still by gain control (BRIEF3, Section 2, item 5):
- SUM by difference: cell A is switched by bit a and cell B by bit b (both S gates of a cell move together, or only the stronger one); both are fed the same clock burst; their two drain signals go to the clamp of a third cell through two links of Part V's link formula with equal gains and delays that differ by half a carrier period. The third cell answers only when the bits differ.
- CARRY in series: the clock burst passes cell A and then, through one link, cell B; the output is large only when both are on.
Choose the link gains so that no cell is driven beyond a '1' and say what loss in dB they stand for. Run these with the same slot pattern, switching edges, read rule, noise rows and slot rates as above. Count the cells and the links.

**C5. What a second stage would need** (short; numbers from your runs, the rest inferred). The swing on an S gate that switches a cell (C3 b), against what the output of a cell could deliver: the size of the output density wave at the drain for a '1', and the gate voltage that corresponds to that density (parallel-plate rule). The answer of the cell to a 1-THz voltage on an S gate (matrix Q7): could one cell's output drive the next cell's S gate directly, as a wave input? Could a detector segment that rectifies the output deliver the static swing, and what voltage gain would it need (Part I, Section 5, quotes 8 to 17 times behind a biased detector segment for its own cell)?

**C6. If time is left: the bias and the heat.** For G0 and G1 against GI at 0.7 J_th: the drift speed in units of the Fermi velocity, and the Joule heat per area, n m* v0²/τ, as a ratio of the two cells (arithmetic from your thresholds; Part I's `results.json` gives 1.27 kW/cm² for its cell).

## Report

`REPORT.md` in your folder, and the same text as your final message. First line: the model you are running as. Then: a summary of ten lines at most that answers the four questions at the top; one section per task with the numbers, each with its kind (in-model, inferred, design, arithmetic) and the file it comes from; "What I did not do or could not check"; "Processes" (every process you started; none may be left running unless named). Also `MATRIX.md`, `matrix.json`, `CHANGES.md`, `NOTES.md`.
