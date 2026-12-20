# Brief 3 for "The Fable Computer, Part VI": the revised concept, as corrected by the author (shared by all subagents)

Working folder: `<work folder>`. Written 19 December 2026 (evening) by the orchestrating session (Claude Fable 5.2).

This brief is the only one in force. `BRIEF.md`, `BRIEF2.md`, the files `ROLE_DEVICE.md`, `ROLE_SYSTEM.md`, `ROLE_MAP.md`, `ROLE_SECOND.md`, `ROLE_PUMP.md`, `ROLE_GEOM.md` and the folders `study\` and `study2\` belong to earlier readings that were set aside. They stay on disk. Do not follow them, and use from them only what this brief or your role file names.

The paper is made in rounds. In each round two subagents (Claude Opus 5.5) work side by side, each with a role file next to this brief. Where this brief says "verify", check the source before you rely on it, and report any difference.

## 1. What the author asked for

The task (19 December 2026, morning; it still holds): a paper titled "The Fable Computer, Part VI", made by two subagents working side by side, stored in the repository's `papers` folder with its companion files as in earlier Parts, figures in Blender.

The concept, as revised by the author on the evening of 19 December 2026, in his words:

> I would like to revise the concept of Part VI. I would like to try to make a model based on Parts I–III for a half-adder. The cell will have a top gate placed on graphene in a lattice pattern. The S (sub?) gates from Part V will be placed under each top gate. However, their width will be designed so that they can be pumped at 1 THz. When voltages are applied to the S gates, they can support pumping of the top gates. I hope this structure can function as a half-adder using gain or phase control.

The orchestrating session first read "pumped at 1 THz" as a pump at twice a carrier of 0.5 THz. The author corrected this, in his words:

> Please set the carrier 1THz so that it does not mean part 5's pump but gain?

Note on the name: in Part V "S" stands for "segment" ("The S gates are the segment gates below the sheet", Part V, Names).

## 2. The orchestrating session's reading (a starting point: test it, and say where it is wrong)

1. **The carrier is 1 THz. There is no pump at twice the carrier anywhere in this study.**
2. **"Gain" is the gain of Parts I to III.** Every cell carries a DC drift current and is biased below its self-oscillation threshold, so that it amplifies a wave at 1 THz (Part I, Section 5: "a resonant DS cell — a gated-graphene cavity with asymmetric boundary conditions (source side density-clamped, drain side current-clamped) carrying a DC drift ... biased below its self-oscillation threshold"; working point M/M_th = 0.7; Part I, Section 6.1: "A uniform DC drift bias supplies the gain"). In Part I's own design equation the word "pump" names the 1-THz clock pulse that the cell amplifies (Eq. (5): "A_pump is the clock-pulse amplitude the cell amplifies"). "Pumped at 1 THz" is read in that sense: the cell is fed a 1-THz clock wave and amplifies it.
3. **The structure.** The platform of Parts I to III: a graphene sheet under a lattice of metal top-gate segments, one per cell, with a back gate (Part I, Section 3.1). Under each top-gate segment lie the S gates of Part V: segment gates below the sheet, two per cell with a gap between them (Part V, Section 3.1, "dual stacking"). "Their width will be designed so that they can be pumped at 1 THz" is read as: the cell with its S gates is cut so that its fundamental is at 1 THz at its working bias, and the widths of the S gates are free design values.
4. **"When voltages are applied to the S gates, they can support pumping of the top gates"** is read as: a voltage on an S gate shifts the density under it, and this changes how much the cell amplifies and with what phase. Part I's design model works exactly so (Eq. (5): n_local = n_bias − β·A_in; "The input couples to the cell's density through a gate segment"). The public record then found that the released cell has no such coupling from a wave input: "Inversion as a bias choice therefore holds only for an external bias swing (−0.20·n gives ≥ 10 dB on the drain density at fixed current ...)" and "the cell compresses, it does not threshold" (Part I, Section 5). The S gates, 2 nm below the sheet, are a strong external control of the density.
5. **"Function as a half-adder using gain or phase control"** is read as: the S-gate voltages control the gain of a cell (it amplifies the clock wave or it does not) or the phase of what it amplifies, and a half adder (SUM = a XOR b, CARRY = a AND b) is built from that. First candidates, to be tested and improved:
   - by gain: a cell has two S gates, so it can take the two input bits as two voltages. Part I found the cell's gain against density to be "a resonance curve with no plateau on either side, not a sigmoid". A resonance can be set so that the cell amplifies when exactly one input is high (SUM), and another cell so that it amplifies only when both are high (CARRY);
   - by phase: a cell detuned to one side or the other of its resonance shifts the phase of the wave one way or the other at equal gain; phases add along a chain of cells; a phase can be read against a fixed axis as in Part V;
   - by difference: two cells fed by the same clock, one controlled by bit a and one by bit b, with their outputs brought together in antiphase. The combined wave is zero when the bits are equal and not zero when they differ (SUM). The control may be of the gain (the two outputs differ in size) or of the phase (they differ in phase; an interferometer);
   - in series: two cells one after the other, the first switched by bit a and the second by bit b, pass the clock only when both are on (CARRY);
   - Part I's own half adder of five cells (Part I, Section 6.5).
6. **Inputs as voltages or as waves.** In the first candidates the input bits are voltages on S gates and the outputs are 1-THz waves. A computer needs the output of one gate to become the input of the next. This round characterises the cell and tries the half adder with voltage inputs; it also measures what a wave would have to deliver to act on an S gate. Which way the paper goes is decided after this round.
7. **Nothing is assumed to work.** A result that the structure does not work as a half adder, or works only with a caveat, is a result.

## 3. Sources (all read-only)

| what | where |
|---|---|
| Parts I to IV and the Introduction as plain text (one paragraph per line); Part V as Markdown | `sources\parts\` |
| the released model chain of Parts I to III: `solver.py` (the released shallow-water solver of the cell with a drift current), `regen.py` (the closed form of the regenerative gain), `ds_cell.py`, `constants.py`, `results.json` (the released numbers) | `<the repository>\fable-model-chain\` |
| Part V's package in plain form: the two codes of its cell model (`ha\` = first code, `va\` = second code; both take a drift current J, which Part V set to 0), job files, stored results, `MODEL.md` (the model as the codes implement it), `README.md` | `<Part V's package>\` |
| copies of the two codes made earlier today, with small tools (first code: per-row material values, see `study\map\CHANGES.md`; second code: settable material values and the scripts `va_ax.py`, `va_axfit.py`, `onset_fit.py`, see `study\second\CHANGES.md`). You may copy from them instead of from the package. Start nothing in those folders. | `study\map\code\`, `study\second\code\` |

(One line is left out here for the package: it named a folder outside this work that the subagents were told not to open. Nothing of it is used.)
The Read tool cannot open PDFs on this computer. You should not need any.

## 4. The model (these definitions bind both codes)

**4.1 Equations.** The equation family of Part I's released solver, in the form Part V generalised it (`MODEL.md`, Section 3), now with a drift current:

    dh/dt + dq/dx = 0
    dq/dt + d(q^2/h - Pi)/dx + (h/m) d[m K(x) (h - h_ref)]/dx = -(q - h J / h_s)/tau
    tau_ee dPi/dt + Pi = nu0 h du/dx,     u = q/h

h is the density in units of the rest density 10¹² cm⁻², q the current, Pi the viscous stress, K(x) the stiffness of a stretch (the square of its wave speed in the speed unit, divided by its rest density), h_s(x) the rest density set by the gates (1 unless an S-gate voltage shifts it), h_ref the density the gates ask for (equal to h_s unless a gate swings), and m(x) = √h_s the mass of graphene's carriers in units of their mass at the rest density (Section 4.6). Where h_s = 1, m = 1 and the equations are Part V's. J is the drift current; the term on the right is the released solver's way of holding the drift against friction, written so that h = h_s, q = J is the rest state when h_s is not uniform (the second code's form, `va_h_core.py`; for h_s = 1 it is the first code's and the released solver's form). Source end x = 0: the density is imposed (a clamp), h(0, t) = h_ref(0, t) + drive + noise. Drain end x = L: the current is imposed, q = J. This is the asymmetric pair of boundaries of Part I's cell. The output is the density at the drain. There is no pump: p = 0 everywhere.

Let a cell settle with its drift on before you drive it, and say how you checked that it had settled.

**4.2 Units and material values.** Part V's, unchanged (carrier 1 THz): f0 = 0.247350 per time unit; time unit 0.24735 ps; length unit 576.62 nm; speed unit 2.3312e6 m/s; velocity ceiling 0.429 (the Fermi velocity). Lifetime 3.4359 (0.85 ps, Part I's value at 353 K), viscosity 0.01544, stress relaxation 0.3356 (`MODEL.md`, Section 2). Where a task says "inviscid", the viscous stress is switched off, as in the released solver.

**4.3 Cells.**
- **G0, the dual-stacked cell**: Part V's cell `s2_2_2` (stack 2/2/2: top gate 2 nm above the sheet, S gates 2 nm below it, back gate 2 nm below the S gates): S stretch 109.967 nm, gap 68.936 nm, S stretch 109.967 nm, 288.869 nm in all; K = 0.240009 over the S stretches and 0.265803 over the gap.
- **G1, the same cell on the stack 5/5/5** (top gate, S gates and back gate each 5 nm from the next layer): S stretch 136.056 nm, gap 85.290 nm, S stretch 136.056 nm, 357.402 nm in all; K = 0.361032 over the S stretches and 0.430922 over the gap (the closed form; wave speeds 1.4007 and 1.5303 times the Fermi velocity; the proportions of G0, cut so that the one-way time without drift is a quarter of the carrier period). Verify the two K values with the closed form before you use them.
- **GI, the cell of Part I**: one stretch, 576.62 nm, K = 1 (the first code's cell `rec`; a single gate 10 nm from the sheet). It is the control against the released numbers.

Use exactly these lengths in the common matrix, so that the two codes run the same cells.

**The main cell.** G0 is the author's cell as he named it (Part V's S gates). Its waves are slow (1.14 times the Fermi velocity), and a drift slows the wave that runs against it further. Rule: if your own Q1 shows that at 0.7 J_th the slowest wave of G0, √K − J, is below the Fermi velocity 0.429, then G0 is outside Part I's Landau ceiling and **G1 is the main cell**; otherwise G0 is. The maps and the half adders are run on the main cell.

**4.4 The bias.** The drift is given as the current J. Quote it also as the Mach number over an unshifted S stretch, M = J / √K, and as a fraction of the cell's own threshold current J_th, which your code finds (the current at which a small disturbance neither grows nor decays, with no drive). The working point is 0.7 J_th of the cell with no S-gate voltage (Part I's ratio). Part I's usable window is 0.5 to 0.8 of the threshold. When an S-gate voltage changes, the current J stays fixed, because the bias is a current.

**4.5 The drive (Part I's "pump").** The 1-THz clock wave enters at the source clamp: drive = A E(t) sin(w0 t + phi), with E = 1 for a continuous wave or Part V's slot window for a burst (slot 58.58 units = 14.49 ps, on for 0.8 of the slot, raised-cosine edges of 4 units; `MODEL.md`, Section 5). "Small signal" means A = 0.002. Part V's '1' was A = 0.0197 on a cell without gain; a cell with drift gain answers several times more strongly and will compress it. So in this study **a '1' is A1, the clamp amplitude at which the gain of the main cell at its working point (continuous wave, at the carrier) is 1 dB below its small-signal gain.** Find A1 in Q4, say what it is, and use it for the maps "with a '1' drive" and for the noise-free half adders. The thermal noise at a clamp (Section 4.9) does not shrink when the drive shrinks, so run every noisy half adder at two drives, A1 and Part V's 0.0197, and say which serves better and why.

**4.6 A voltage on an S gate.** h_s(x) = 1 + σ_1 W_1(x) + σ_2 W_2(x), with W_1 = 0.5 [1 − tanh((x − b0)/w)] (1 over the source-side S gate) and W_2 = 0.5 [1 + tanh((x − b1)/w)] (1 over the drain-side S gate); b0 and b1 are the two boundaries between an S stretch and the gap of the cell at hand, and w is the edge width of Part V's pump profile (`MODEL.md`, Section 4; 10-nm edges). σ is the shift of the rest density under that S gate as a fraction of the rest density (the real density of carriers there). h_ref = h_s. The local drift speed is J / h_s. Two properties of graphene follow the density, and the model must carry both where a gate has shifted it:
- **The wave speed.** In this model the small-signal wave speed of a stretch with rest density h_s is √(K h_s). The closed form of the package (`ref\sbg_ref.py`, `speed_eq1`; Part I's Eq. (1)) gives the wave speed of graphene at a density n. For a stretch with a shifted rest density, set K = [s(h_s n₀)/s₀]² / h_s, point by point with the gate distances of the stretch the point lies in, so that the small-signal speed equals the closed form at the local density. For h_s = 1 this is Part V's K. (For the S stretch of G0 this gives K = 0.262391 at h_s = 0.9 and 0.221555 at h_s = 1.1; for G1, 0.389290 and 0.337462. Verify.)
- **The mass.** The mass of graphene's carriers grows with the density, m* = ħ k_F / v_F, so m = √h_s in units of the mass at the rest density. The force on the fluid is the slope of the electrochemical potential divided by the mass. In the model's terms the electrochemical potential is m K (h − h_ref), so the force term is (h/m) d[m K (h − h_ref)]/dx (Section 4.1), and at a step of the rest density it is m K (h − h_ref) that is continuous, together with the current q. Without the factor m the model would treat the sheet as a fluid of fixed mass and would overstate how strongly a wave is reflected at a density step: the wave impedance of a stretch would go as n^−0.92, where graphene's goes as about n^−0.42. (Found by the orchestrating session's linear check, `study3\check\`, which you need not open.) m follows the static or slowly switched rest density h_s, not a 1-THz swing of h_ref (Q7, Q8).
This is one change to the code you copy: the force term. Write it into `CHANGES.md`, and show that for h_s = 1 your copy still gives Part V's stored result.
A shift σ takes a gate voltage of σ × e n₀ / C. With parallel plates, C = ε₀ × 3.32 / d, this is 0.1090 V per unit σ for a gate 2 nm from the sheet, so σ = 0.1 is 10.9 mV, and 0.2725 V per unit σ for a gate 5 nm from the sheet, so σ = 0.1 is 27.3 mV (arithmetic). Part V's field-level work found about twice that on 2/2/2 (Part V, Section 3.2: 23.5 mV for a swing of 10 %). Quote voltages by the parallel-plate rule and say so.
When an S-gate voltage switches in time, σ(t) moves between its levels with a raised-cosine edge, and K moves with it.

**4.7 Reading.** The drain phasor Z of the density at the carrier, over one carrier period: for a continuous wave after the cell has settled; for a burst as Part V's read rule R1 (the period ending 8 time units before the cell's window closes; `MODEL.md`, Section 9). Gain G = |Z| / A. Regenerative gain = G with drift over G without drift, in dB. Phase = arg Z against the drive.

**4.8 The ceiling.** The largest fluid speed |u| = |q/h| anywhere in the cell over the whole run, the drift included, must stay below 0.429; margin = 1 − umax/0.429. Give also the slowest wave against the drift, √(K h_s) − J/h_s, against 0.429 (Part I, Section 5, calls the drift at which that wave slows to the Fermi velocity the Landau ceiling).

**4.9 Noise.** Clamp noise as in Part V: 0.0038 ("thermal") and 0.0076 ("twice thermal") in the first code's form, 0.00384 and 0.00768 in the second code's (`MODEL.md`, Section 8).

**4.10 Known values for control** (public): Part I's cell at 353 K: threshold M_th = 0.14708 by Eq. (3); 0.149313 is the exact inviscid threshold of the released equations on a fine grid; the released solver at N = 240 gives 0.16894 because of its numerical diffusion; with the kinetic viscosity Part I quotes 0.165 (band 0.154 to 0.169) (`results.json`). Mind the units: the released solver's cell is the quarter wave without drift (582.80 nm; `ds_cell.cell_length` with M = 0), so its lifetime is 3.400 in its own units, and 0.149313 belongs to that. The cell GI of this brief is 576.62 nm with the lifetime 3.4359, and for it the same linear equations give a threshold of 0.14768 without viscosity (the orchestrating session's linear check; with the lifetime set to 3.400 it gives 0.14929). So your control on GI without viscosity is 0.1477, and the regenerative gain of a small continuous wave at the carrier at 0.7 of that threshold is about +10.6 dB in the same linear check. Regenerative gain at 0.7 of the threshold: +9.66 dB by the closed form of `regen.py` for a continuous wave; about +8 dB per pulse, and +9.2 dB per pulse at the design cavity length (Introduction, Section 3; Part I, Section 6.3). Compression of 1 dB at a drive of about 1 % (Part I, Section 5). Part V's cell without a pump and without drift answers a clamp burst in its slot window with |Z|/A = P0 = 4.6898 at the drain (first code, `MODEL.md`, Section 6) and 4.6428 (second code).

## 5. The common matrix (both subagents compute it, each with its own code, without seeing the other's numbers)

For the cells GI, G0 and G1, with viscosity and (Q1 to Q3 only) inviscid:

- **Q1 threshold.** J_th with the two currents that bracket it, as J and as M; the drift speed at 0.7 J_th and the slowest wave against it, √K − J over an S stretch, both over the Fermi velocity. This decides the main cell (Section 4.3).
- **Q2 decay.** The decay or growth rate of a small disturbance at J = 0, 0.5, 0.7 and 0.9 J_th.
- **Q3 small-signal response.** Continuous wave, A = 0.002, at J = 0 and at 0.7 J_th: G and phase at the carrier, the regenerative gain in dB, and G and phase at drive frequencies 0.90, 0.95, 0.98, 1.00, 1.02, 1.05, 1.10 times the carrier (the resonance curve and its width).
- **Q4 compression.** Continuous wave at 0.7 J_th with A = 0.005, 0.01, 0.0197, 0.05: G, phase and the largest fluid speed; and the A1 of each cell, the amplitude at which its G is 1 dB below its small-signal G (to two figures).
- **Q5 bursts.** Part V's slot window at 0.7 J_th, a burst of A1 in the slots with the bits 1, 0, 0, 1, 1, 0 (no drive in a '0' slot): |Z| in each slot, so the level of a '1', what a '1' leaves in the next slot, and the largest fluid speed.
- **Q6 a static S-gate voltage (G0 and G1).** At the fixed current 0.7 J_th of the unshifted cell, small-signal continuous wave: G in dB against the unshifted cell, and the phase shift, for both S gates shifted alike by σ = −0.2, −0.1, −0.05, +0.05, +0.1, +0.2, and for one S gate alone shifted by ±0.1 (source-side; drain-side). Mark any case in which the cell passes its own threshold.
- **Q7 an S gate as an input (G0 and G1).** A swing of 0.002 at the carrier frequency on the source-side S gate alone, and on the drain-side S gate alone (h_ref swings under that gate only, with the shape W_1 or W_2 of Section 4.6; the source clamp follows h_ref at x = 0, as in Part V), with no other drive: the drain phasor per unit swing, at J = 0 and at 0.7 J_th.
- **Q8 the clock through the top gate (G0 and G1).** The author speaks of "pumping of the top gates". A 1-THz voltage on the top gate swings h_ref by the same amount at every point of the cell, and the clamp follows it. A swing of 0.002 at the carrier frequency, with no other drive: the drain phasor per unit swing, at J = 0 and at 0.7 J_th. Compare it with the clamp drive of Q3: is feeding the clock through the top gate the same as feeding it at the source, in size and in phase?

Write the matrix as `MATRIX.md` (tables) and `matrix.json` (a list of records with the keys `cell`, `visc`, `q` (Q1 ... Q8), `case`, and the values) in your folder. Use `null` where a value does not exist.

## 6. Rules

1. **Private data.** Never put the author's name, e-mail address or any other personal data into any HTTP request, URL, header or payload.
2. **No web.** You need none for this round.
3. **Read-only outside your folder.** Change nothing outside your own folder under `part6` (see your role file). Do not change Part V's package, the repository or the folders `study\` and `study2\`; copy what you need.
4. **No agents of your own.** Do not start subagents.
5. **Every number has a source**: a run whose job file and result file are in your folder, a statement of Parts I to V with its section, or arithmetic that is written out. No number from memory.
6. **Say what kind of statement it is**: in-model (computed by the cell model; say which code), inferred (an argument from computed results), design (a choice), external (Parts I to V, with the section), arithmetic, open.
7. **Counts are counts.** "0 wrong of 128" is a count, not a rate. Give the number of slots, the noise level and the bias with every count.
8. **Nothing is built.** Everything is a model result with ideal clamps, ideal gate voltages and an ideal bias. Say so. A negative result is a result and is reported as plainly as a positive one.
9. **Plain English.** Short sentences. Define a term once and keep to it.
10. **Save early and often.** Write your files as you go and keep a running `NOTES.md`, so that a cut-off leaves something usable. Write the first form of `REPORT.md` in the first ten minutes and fill it in.
11. **Programs.** Python is `<the study computer's python.exe>` (3.11 with numpy 2.4, scipy 1.17, PyTorch 2.6 with CUDA, pytest; no matplotlib). Install nothing. The shell is Windows PowerShell 5.1. Start long runs without a window (`Start-Process -WindowStyle Hidden` with output redirected to a log file in your folder), note every process id you start in `NOTES.md`, and stop only processes that you started. Leave nothing running when you finish, unless your report names it, its log and what it is for. The computer has 6 processor cores (12 threads) and one graphics processor (`<model>`, 12 GB), shared by both subagents: see your role file for your share.
12. **The record of the model.** Copy the code you run into your folder, change as little as possible, and write every change down (`CHANGES.md`: file, line, old, new, why). Before any new run, show that your copy still gives a stored result of Part V at Part V's values. Then show the control of Section 4.10 on the cell GI.
13. **Rules fixed beforehand.** Before you run a half adder with noise, write down in `NOTES.md`, with the time, how its outputs will be read and what counts as wrong. Do not change that rule after you have seen noisy results; if you must, report both.
14. **Known limits to carry, not to repair.** The drift law of the model is that of the released solver (Galilean); Part I, Section 5, says that graphene's electron fluid does not follow it and that whether the cell has a threshold at 353 K is open. On a 2-nm stack the local wave model puts the wave near the Fermi velocity, where it is not credible (Part V, Sections 3.3 and 8). The model's large-signal nonlinearity is that of the released solver. Do not change the model for these; name them where they matter.

## 7. Folders

`study3\gain\` is written by the gain role only, `study3\phase\` by the phase role only. Neither role opens the other's folder in this round.
