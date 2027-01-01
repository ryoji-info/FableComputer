# The figures of The Fable Computer, Part VIII

Every figure of the paper (Figures 1 to 15) is a Blender scene, modelled and rendered in Blender, the charts included. The pictures themselves stand with the paper; this folder holds what makes them. The programs were written and run by AI subagents (Claude Opus 5.6) on 27, 28 and 31
December 2026, and they are here byte for byte as they made the printed pictures.

| figure | what it shows | program | rendered on |
|---|---|---|---|
| 1 | from one arm to a unit | `plots_a/src/F1_steps.py` | graphics card |
| 2 | what one token asks | `plots_b/src/F2_token.py` | processor |
| 3 | the ternary cell, to scale | `drawings/src/F3_cell.py` | graphics card |
| 4 | the row and the unit | `drawings/src/F4_unit.py` | graphics card |
| 5 | how a cell multiplies and a row adds | `plots_a/src/F5_cell_row.py` | graphics card |
| 6 | the slots of a row | `plots_a/src/F6_slots.py` | graphics card |
| 7 | room and counts against noise | `plots_a/src/F7_room.py` | graphics card |
| 8 | unequal arms, the trim, the weight on one gate | `plots_a/src/F8_unequal.py` | graphics card |
| 9 | the analogue versions | `plots_b/src/F9_analogue.py` | processor |
| 10 | weights held, in between, or swapped | `plots_b/src/F10_forms.py` | processor |
| 11 | what errors do in small ternary networks | `plots_b/src/F11_errors.py` | processor |
| 12 | energy per token, and what would have to be true | `plots_b/src/F12_machine.py` | processor |
| 13 | tiers and the zigzag | `drawings/src/F13_tiers.py` | graphics card |
| 14 | what a unit needs around its arms | `drawings/src/F14_outer.py` | graphics card |
| 15 | the row as a line, the reader, the hot cell, power at 1 THz | `plots_b/src/F15_physics.py` | processor |

Three makers made them, so there are three folders, each with a `README.md`, its own `fc8_common.py` (colours, fonts, camera, light, charts, layout check), its own data and a `render_all.ps1`.

## The data

- `extract_data.py` in each folder reads the stored results of this package and writes `fc8_data.json`, the only file that the figure programs read. Every number stands there with its file and key. `-list` names every file read; `-check` compares the stored `fc8_data.json` with the results and writes nothing. It stops when two sources of a number differ.
- `plots_a/src/traces_F6.npz` holds the waves in time of Figure 6 and of one curve of Figure 1: sixteen stored arm rows of the first code, run again by `record_traces_F6.py` (`traces_README.md`). This is the only model run made for a figure.

## Making them again

In a working copy of the package (`README.md` of the package, "How the results are stored"), from its top folder, with Part VII's package beside it under the name `part7`:

    python figures/drawings/src/extract_data.py -check
    python figures/plots_a/src/extract_data.py -check
    python figures/plots_b/src/extract_data.py -check
    blender --background --factory-startup --python figures/drawings/src/F3_cell.py -- final gpu

`final` writes a picture 1,800 pixels wide into the folder `out` beside `src`. A figure took 10 to 50 seconds here. Every program prints a line `FC8 LAYOUT ...` that must end with `0 problems`. The font is Arial; `FC8_FONT_DIR` names its folder if it is not the Windows font folder. `render_all.ps1` in each folder makes all of its figures.

On 31 December 2026 all of them were rendered from the files of this package, on the devices named above, and set beside the pictures of the paper: 15 of 15 are equal in every pixel, 15 of them byte for byte (the programs write no time into a picture). The three data files agree with the stored results of the package: 327 entries of the drawings, 0 differ; 0 and 0 differences in the two others. On another device single pixels at edges may differ.
