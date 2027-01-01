# Figures F1, F5, F6, F7 and F8 of Part VIII: how to rebuild them

Needed: Blender 5.3 (the figures were made with it), Arial (`arial.ttf`, `arialbd.ttf`), and for the first step and the checks a Python 3 with numpy.

| file | what it does |
|---|---|
| `extract_data.py` | reads the stored results of the study and writes `fc8_data.json`, one block for each figure, with the sources in its entry `src`. It stops if a count differs from a result file, from the blind recount of that code or from the comparison of the two codes |
| `stored_rows.py` | a small reader of the stored arm rows of the two codes, written from the study's plan; used by `extract_data.py` |
| `traces_F6.npz`, `record_traces_F6.py`, `traces_README.md` | the time traces of F6 (and of F1 (a)): sixteen stored arm rows of the first code, run again; how they were made and checked |
| `fc8_data.json` | the only data file that the figure scripts read |
| `fc8_common.py` | colours, fonts, camera, render settings, helpers for drawings and charts, the layout check |
| `F1_steps.py`, `F5_cell_row.py`, `F6_slots.py`, `F7_room.py`, `F8_unequal.py` | one script per figure |
| `check_figures.py` | after a build: every plotted mark and every pair of numbers in the pictures against the stored results, the layout, paths |
| `render_all.ps1` | rebuilds all five |

**1. The data** (only needed if the stored results changed; `fc8_data.json` is stored here):

    python extract_data.py <folder that holds "model"> <folder that holds Part VII's "model3">

Without arguments the script looks for the two folders above its own folder; Part VII's may stand beside it under the name `part7` or `fable-model-mirrorarm` (Part VII's package). The stored arm rows have to be there in their plain form (`model/first/rows/<set>/*.json`, `model/second/rows/*.json`). With `-list` it prints every file it read, with its size and the figures that need it; with `-check` it compares the stored `fc8_data.json` with the results and writes nothing.

**2. One figure:**

    blender --background --factory-startup --python F5_cell_row.py -- final gpu

`final` writes `F5.png`, 1800 pixels wide, into the folder `out` beside `src`. `full` (final size, few samples) and `preview` (800 pixels) write into the folder `work`. `gpu` and `cpu` choose the device, `t4` the number of processor threads. On the processor of the study's computer a figure took 16 to 20 seconds.

**3. All five:**

    $env:BLENDER = "<path of blender.exe>"
    .\render_all.ps1 final

If the fourth argument names the folder with the stored results (and the fifth that of Part VII's), `extract_data.py` runs first.

**4. The checks:** `python check_figures.py` (same two arguments as `extract_data.py`). It reads what the last build wrote into the folder `work` (`F*_marks.json`: every plotted mark with its value and its place; `F*_layout.json`: every text with its box) and ends with `checks: all passed`.

Every figure script prints a line `FC8 LAYOUT ...`. It must end with `0 problems`: no text overlaps another one, leaves the picture, is crossed by a line, or is smaller than 50 layout units. After rendering, the script writes each picture once more (`pack` in `fc8_common.py`): the colours of flat areas stay exact, the shades of smoothed edges are rounded to steps of 16, and no text or time is stored in the file.

**5. The traces** need the first code's modules and a few minutes on the processor; see `traces_README.md`. They are stored here, so nobody has to run them.
