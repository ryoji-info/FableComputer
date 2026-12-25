# Figure scripts F1, F5, F6 and F7 of "The Fable Computer, Part VII"

Each of these figures is a Blender scene, modelled and rendered in Blender, the charts included. One script per figure, a shared module and one data file:

| file | what |
|---|---|
| `extract_data.py` | reads the stored results of the study and writes `fc7_data.json`, the only data file the Blender scripts read. It holds a reader of its own for the read of several arms (F7) and stops if a number differs from the result files of the two codes |
| `fc7_data.json` | the numbers and arrays the figures show, one block per figure, each with the stored files it comes from (`src`) |
| `traces_F6.npz`, `traces_README.md` | time traces and profiles of four stored arm rows of the first code, for F6 and for the wave in F5 (a) |
| `record_traces_F6.py` | the program that made `traces_F6.npz`: it repeats the four stored rows with the first code's own modules, compares every output with the stored one, and records what the rows do not hold |
| `fc7_common.py` | colours, fonts, camera, light, render settings, drawing helpers, the chart class, the layout check |
| `F1_cells.py`, `F5_arm.py`, `F6_slot.py`, `F7_one_read.py` | one script per figure; each rebuilds its figure from `fc7_data.json` and nothing else |
| `render_all.ps1` | rebuilds all four (PowerShell) |

## Rebuild

1. Unpack the stored results of the package first (its `.json` files are stored gzip-compressed).
2. Only if the traces are to be made anew (any Python 3 with numpy and scipy, about a minute and a half on the processor):

       python -B record_traces_F6.py <model3\first> <model3\first\rows\random1_HS-85.json> traces_F6.npz

   `arms4.py` reads `plan3_values.json` from the folder `common` beside `first`.
3. Rebuild the data file (Python 3 with numpy, a few seconds):

       python extract_data.py <folder that holds model2\ and model3\>

   Without an argument the script looks for that folder above its own folder. `--files` lists every stored file it reads.
4. Render with Blender 5.3 (made and checked with Blender 5.3 on Windows; Cycles on an NVIDIA graphics processor with OptiX, or on the processor with `cpu`):

       blender --background --factory-startup --python F5_arm.py -- final

   or all four: set `$env:BLENDER` to the Blender executable and run `render_all.ps1 final`. The pictures go to `..\out\` (1800 pixels wide); `full` renders the final size with few samples into `..\work\`, `preview` a small picture. Each run writes a layout check (`..\work\F*_layout.json`: text sizes, overlaps, margins, lines that run through text), and F1 and F5 also a check of the drawn lengths (`..\work\F*_scale.json`).
5. Fonts: Arial, from the folder in the environment variable `FC7_FONT_DIR` or the Windows font folder. Without Arial, Blender's built-in font is used and the layout may differ slightly.

Blender writes the number of samples and the render time into each PNG, so the SHA-256 of a rebuilt picture differs from run to run. No script holds a path of the computer it was made on; no `.blend` file is saved; render stamps are off.
