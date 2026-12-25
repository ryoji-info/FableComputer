# Figures F2, F8, F9, F10, F11 and F13: how to rebuild them

Needed: Blender 5.3 (the figures were made with it), Arial (`arial.ttf`, `arialbd.ttf`), and any Python 3 for the first step. No other package is needed.

| file | what it does |
|---|---|
| `extract_data.py` | reads the stored results of the study and writes `fc7_data.json`, with the source beside every number. It stops if two sources of the same number differ |
| `fc7_data.json` | the only data file that the figure scripts read |
| `fc7_common.py` | colours, fonts, camera, render settings, charts, and the layout check |
| `F2_old_adders.py`, `F8_room.py`, `F9_state.py`, `F10_gain.py`, `F11_analogue.py`, `F13_kinetic.py` | one script per figure |
| `render_all.ps1` | rebuilds all six |

**1. The data** (only needed if the stored results changed; `fc7_data.json` is stored here):

    python extract_data.py <folder that holds contact, model, model2 and model3>

Without an argument the script looks for these four folders above its own folder. With `-list` it also prints every file it read, with its size and the figures that need it. A few numbers of the author's earlier study (unpublished) are typed into the script by hand; no file of that study is read.

**2. One figure:**

    blender --background --factory-startup --python F2_old_adders.py -- final gpu

`final` writes `F2.png`, 1800 pixels wide, into the folder `out` beside `src`. `full` (final size, few samples) and `preview` (800 pixels) write into the folder `work`. `gpu` and `cpu` choose the device. One figure takes a few seconds.

**3. All six:**

    $env:BLENDER = "<path of blender.exe>"
    .\render_all.ps1 final

If the fourth argument (`-data`) names the folder with the stored results, `extract_data.py` runs first.

Every script prints a line `FC7 LAYOUT ...`. It must end with `0 problems`: no text overlaps another one, leaves the picture, is crossed by a line, or is smaller than 50 layout units.
A second build gave the same pixels. The files themselves differ in a few bytes, because Blender writes its render time into them.
Set `FC7_FONT_DIR` if Arial is not in the Windows font folder.
