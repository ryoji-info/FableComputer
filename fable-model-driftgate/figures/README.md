# Figure scripts of "The Fable Computer, Part VI"

Every figure of the paper (Figures 1 to 12; scripts `F1_...` to `F12_...`) is a Blender scene, modelled and rendered in
Blender, the charts included. The pictures themselves are in the paper; this folder holds what makes them.

| file | what |
|---|---|
| `src/extract_data.py` | reads the stored results of this package and writes `src/fc6_data.json`, the only data file the Blender scripts read |
| `src/fc6_data.json` | the numbers and arrays the figures show, each block with the stored file it comes from (field `src`) |
| `src/fc6_common.py` | colours, fonts, camera, light, render settings, drawing helpers, the chart class and the layout check |
| `src/F1_cell.py` ... `src/F12_openstep.py` | one script per figure; each rebuilds its figure from nothing |
| `src/render_all.ps1` | rebuilds all twelve figures (PowerShell) |

## Rebuild

1. Work in a copy of the package with plain files (in the repository the `.json` files are stored gzip-compressed;
   `python unpack.py <folder>` makes that copy).
2. Rebuild the data file (any Python 3 with numpy):

       python figures/src/extract_data.py

   Without an argument the script takes the nearest folder above it that holds `gain/` and `phase/`, which is the
   package's top folder; a folder can also be given as the first argument. Checked on 20 December 2026: run from the
   package, it writes a `fc6_data.json` equal, byte for byte, to the one from which the paper's figures were rendered.
3. Render with Blender 5.3 (made and checked with Blender 5.3 on Windows; Cycles on an NVIDIA graphics processor with
   OptiX, the processor as a fallback):

       blender --background --factory-startup --python figures/src/F8_noise.py -- final

   or all twelve: set `$env:BLENDER` to the Blender executable and run `figures/src/render_all.ps1 final`. The pictures
   go to `figures/out/` (`F1.png` ... `F12.png`, 1800 pixels wide); `full` renders the final size with few samples into
   `figures/work/`, `preview` a small picture. Each run also writes a layout check (`figures/work/F*_layout.json`: text
   sizes, overlaps, margins).
4. Fonts: Arial, from the folder in the environment variable `FC6_FONT_DIR` or the Windows font folder. Without Arial,
   Blender's built-in font is used and the layout may differ slightly.

No script holds a path of the computer it was made on; no `.blend` file is saved; render stamps are off.

## The stored files that the figures read

Only `src/extract_data.py` opens them. Paths from the package's top folder.

| file | figures | what is read |
|---|---|---|
| `gain/r2/runs/grid/gridC.json` | 5, 6 | rows G09_A_nf, G09_B_nf: Zre, Zim, bits, levels (arm phasors of the final design, first code) |
| `gain/r3/design3.json` | 5, 6, 7 | D1: frozen axes, thresholds, margins, read end |
| `phase/r3/runs/arm_A.json` | 5, 6 | rows of group G09, kind nf: Z, bits, levels, edge (arm phasors, second code) |
| `phase/r3/runs/axes_r3.json` | 5, 8, 9 | D1: axes, thresholds, margins m_S, m_C, m_O (second code) |
| `gain/r3/post_r6.json` | 3, 4, 5, 10 | table (control curve), R7 (held states, largest fluid speed and where) |
| `phase/r3/r3.json` | 3, 4, 8, 9 | items R6, R7 (control curve), R2 (counts, spreads, lowest right levels, fluid speed), R4 (trim scan), B2 (linear allowances) |
| `gain/r3/traces_D1.npz` | 7 | traces of the final design (clock, levels, drain and port waves) |
| `gain/r3/profiles_D1.npz` | 4, 10 | held-state profiles: h_s(x), h - h_s and u over one carrier period, gate edges |
| `gain/matrix.json` | 3 | G1 records Q3 (source end) and Q8 (top gate), J = 0 and 0.7 J_th |
| `phase/matrix.json` | 3 | G1 records Q3 (source end) and Q8 (top gate), J = 0 and 0.7 J_th |
| `gain/runs/c3d/G1_0.5_summary.json` | 3 | absZ0_over_A (small signal at 0.5 J_th, fed at the source end) |
| `gain/r3/post_r2.json` | 8 | D1 per noise level: n, wrong_S/C/O, F_S/C/O, lowest_right_S/C/O, umax |
| `gain/r3/post_r4c.json` | 9 | scan: d, m_S, m_C, m_O, resid_eq_max; best_d (first code) |
| `gain/r3/post_a2.json` | 9 | A2i to A2v: nf_frozen low_S/C/O, thermal_frozen wrong counts |
| `control/choice.json` | 11 | tuning tables of both codes: clocks, smaller F of SUM and CARRY, largest fluid speed; the chosen clocks |
| `control/first/tune.json`, `control/second/tune.json` | 11 | noise-free rows of arm B: phasors at the read end (drain waves of the two bit states without drift) |
| `gain/r2/grid_tune.json`, `phase/r3/r3.json` | 11 | the final design's F and largest fluid speed on its tuning rows (the diamonds) |
| `phase/r3/runs/b1.json` | 12 | 20 rows: f, A, hL_minus1, umax_run, usable |
| `gain/r2/runs/cw/q8q9.json` | 12 | q9.drain_minus_rest for the clocks 0.0197 and 0.040 (first code, round 2, Q9) |
| `phase/r2/runs/q9.json` | 12 | rows A = 0.0197, 0.040: drain_minus_hs (second code, round 2, Q9) |

Figures 1, 2 and 6 (a) read no stored file: their numbers (lengths, levels, millivolts) are written in the scripts with
their sources (`briefs/BRIEF3.md`, Sections 4.3 and 4.6; `gain/r3/a4_heat_units.json`, which the scripts do not open).

## What is drawn and what is schematic

Figures 1, 2, 3 (a) and 6 (a) are schematic, and each says so in the picture. Figures 3 (b), 4, 5 and 7 to 12 draw
stored values only; lines between points only join them. The paper's captions say for each panel which code it shows.
