# Drawings F3, F4, F13 and F14 of Part VIII: how to rebuild them

Needed: Blender 5.3 (the figures were made with it), Arial (`arial.ttf`, `arialbd.ttf`), and any Python 3 for the first step. No other package is needed.

| file | what it does |
|---|---|
| `extract_data.py` | reads the stored results of the study and writes `fc8_data.json`, with file and key beside every number. It stops if a number or its words are not found |
| `fc8_data.json` | the only data file that the figure scripts read |
| `fc8_common.py` | colours, fonts, camera, render settings, helpers for drawings, the layout check and the check of the lengths |
| `fc8_layout.py` | a piece of the unit as one list of rectangles in nm, used by both views of F4 and by F13 |
| `F3_cell.py`, `F4_unit.py`, `F13_tiers.py`, `F14_outer.py` | one script per figure |
| `check_figures.py` | after a build: every number in the pictures against `fc8_data.json`, every stored number against its source, overlaps, lengths, paths |
| `render_all.ps1` | rebuilds all four |

**1. The data** (only needed if the stored results changed; `fc8_data.json` is stored here):

    python extract_data.py <folder that holds "model"> <folder that holds Part VII's "model2" and "model3">

Without arguments the script looks for the two folders above its own folder; Part VII's may stand beside it under the name `part7` or `fable-model-mirrorarm` (Part VII's package). With `-list` it prints every file it read, with its size and the figures that need it; with `-md` the table of all numbers; with `-check` it compares the stored `fc8_data.json` with the results and writes nothing.

**2. One figure:**

    blender --background --factory-startup --python F3_cell.py -- final gpu

`final` writes `F3.png`, 1800 pixels wide, into the folder `out` beside `src`. `full` (final size, few samples) and `preview` (800 pixels) write into the folder `work`. `gpu` and `cpu` choose the device, `t4` the number of processor threads. A figure takes 5 to 40 seconds.

Then `python check_figures.py` checks all four (see below).

**3. All four:**

    $env:BLENDER = "<path of blender.exe>"
    .\render_all.ps1 final

If the fourth argument names the folder with the stored results (and the fifth that of Part VII's), `extract_data.py` runs first.

Every script prints a line `FC8 LAYOUT ...`. It must end with `0 problems`: no text overlaps another one, leaves the picture, is crossed by a line, or is smaller than 50 layout units. A line `FC8 SCALE ...` gives the largest difference between a length in the finished scene and the stored length it stands for, and the number of overlaps inside a level. `check_figures.py` reads these results from the folder `work` and compares the numbers in the pictures with `fc8_data.json`; it needs the stored results of the study, too (same two arguments as `extract_data.py`). It notices most wrong digits, not all, because small numbers can match another entry by chance.
After rendering, the script writes each picture once more (`pack` in `fc8_common.py`): the colours of flat areas stay exact, the shades of smoothed edges are rounded to steps of 16, and no text or time is stored in the file. Two builds on the same device give the same file; the processor and the graphics card differ in single edge pixels.
Set `FC8_FONT_DIR` if Arial is not in the Windows font folder.
