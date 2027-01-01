# Figures F2, F9, F10, F11, F12 and F15: how to rebuild them

Needed: Blender 5.3 (the figures were made with it), Arial (`arial.ttf`, `arialbd.ttf`), and any Python 3 for the first step. No other package is needed.

| file | what it does |
|---|---|
| `extract_data.py` | reads the stored results of the study and writes `fc8_data.json`, with the source beside every block of numbers. It stops if two sources of the same number differ |
| `fc8_data.json` | the only data file that the figure scripts read |
| `fc8_common.py` | colours, fonts, camera, render settings, charts, and the layout check |
| `F2_token.py`, `F9_analogue.py`, `F10_forms.py`, `F11_errors.py`, `F12_machine.py`, `F15_physics.py` | one script per figure |
| `render_all.ps1` | rebuilds all six |

**1. The data** (only needed if the stored results changed; `fc8_data.json` is stored here):

    python extract_data.py <folder that holds the folder model>

Without an argument the script looks for this folder above its own folder. With `-list` it also prints every file it read, with its size and the figures that need it. With `-check` it compares the stored results with `fc8_data.json` and writes nothing.

**2. One figure:**

    blender --background --factory-startup --python F2_token.py -- final cpu

`final` writes `F2.png`, 1800 pixels wide, into the folder `out` beside `src`. `full` (final size, few samples) and `preview` (800 pixels) write into the folder `work`. `cpu` and `gpu` choose the device; `t6` limits the processor threads to six. All six finished figures were rendered on the processor; one takes about 15 seconds.

**3. All six:**

    $env:BLENDER = "<path of blender.exe>"
    .\render_all.ps1 final

If the fourth argument (`-data`) names the folder with the stored results, `extract_data.py` runs first.

Every script prints a line `FC8 LAYOUT ...`. It must end with `0 problems`: no text overlaps another one, leaves the picture, is crossed by a line, or is smaller than 50 layout units.
Every script also writes the value and the position of each plotted mark into `work\F*_marks.json`.
Set `FC8_FONT_DIR` if Arial is not in the Windows font folder.
