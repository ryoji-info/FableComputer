# The figures of The Fable Computer, Part VII

Every figure of the paper (Figures 1 to 13) is a Blender scene, modelled and rendered in Blender, the charts included. The pictures themselves
stand with the paper; this folder holds what makes them. The programs were written and run by AI subagents (Claude Opus 5.6) on 24 and
25 December 2026, and they are here byte for byte as they made the printed pictures.

| figure | what it shows | program |
|---|---|---|
| 1 | the cells of the series | `plots_a/src/F1_cells.py` |
| 2 | what a real contact and graphene's own drift law did to the earlier half adders | `plots_b/src/F2_old_adders.py` |
| 3 | one arm of the half adder, to scale | `drawings/src/D1_arm.py` |
| 4 | the half adder of two arms | `drawings/src/D2_half_adder.py` |
| 5 | how the arm works | `plots_a/src/F5_arm.py` |
| 6 | the slot | `plots_a/src/F6_slot.py` |
| 7 | one read of several arms | `plots_a/src/F7_one_read.py` |
| 8 | room against noise | `plots_b/src/F8_room.py` |
| 9 | stored state | `plots_b/src/F9_state.py` |
| 10 | where a chain gets its gain | `plots_b/src/F10_gain.py` |
| 11 | Part II's analogue unit on the arm | `plots_b/src/F11_analogue.py` |
| 12 | what has to stand around the half adder | `drawings/src/D3_outer.py` |
| 13 | as modelled and as to be built | `plots_b/src/F13_kinetic.py` |

Three subagents made them, so there are three folders. Each has its own `fc7_common.py` (colours, fonts, camera, light, charts, layout check),
its own data and a `render_all.ps1`. The two folders of plots have a README of their own.

## The data

- **Plots** (`plots_a`, `plots_b`): `extract_data.py` reads the stored results of this package and writes `fc7_data.json`, the only file that the
  figure programs read; every block names the stored files it comes from. Any Python 3 with numpy will do.
- **Traces** (`plots_a/src/traces_F6.npz`): the clock, the levels and the wave in time, for Figure 6 and one curve of Figure 5. The stored rows do
  not hold them, so `record_traces_F6.py` ran four stored rows of the first code again (two with noise, two without), compared every output with
  the stored one and kept the traces (`plots_a/src/traces_README.md`).
- **Drawings** (`drawings`): every number stands in `fc7_data.py`, beside its source; `fc7_layout.py` holds the plan of the two arms. Parts that are
  layout of the drawing and not in the model are drawn pale and are called `layout` there.
- **The author's earlier study** (not published): a few of its counts are typed into `plots_b/src/extract_data.py` for Figure 11 (d). The paper prints
  them there and in its Table 14. No file of that study was read.

## Making them again

In a working copy of the package (`README.md` of the package, "How the results are stored"), from its top folder:

    python figures/plots_a/src/extract_data.py
    python figures/plots_b/src/extract_data.py
    python figures/drawings/src/fc7_data.py .
    python figures/plots_a/src/record_traces_F6.py model3/first model3/first/rows/random1_HS-85.json traces_again.npz

The first two write the two data files, in seconds. The third sets every number of the drawings beside the stored file it comes from. The
fourth (numpy and scipy, about 95 s) is only needed to make the traces anew. Result on 25 December 2026, from the rows of this package: both
data files byte for byte those that are stored here; 146 numbers of the drawings, 0 differ; all 28 arrays of the traces equal.

The pictures, with Blender 5.3 and the font Arial (`FC7_FONT_DIR` names its folder if it is not the Windows font folder):

    blender --background --factory-startup --python figures/plots_b/src/F2_old_adders.py -- final gpu

`final` writes a picture 1,800 pixels wide into the folder `out` beside `src`; `full` (few samples) and `preview` (800 pixels) write into the folder
`work`. `gpu` or `cpu` chooses the device. `render_all.ps1` in each folder makes all of its figures; it takes the path of Blender from the
environment variable `BLENDER`. Every program prints a line `FC7 LAYOUT ...` that must end with `0 problems`.

All thirteen were rendered again on 25 December 2026 from the files of this package (graphics processor, 70 s together) and set beside the
pictures of the paper: twelve are equal in every pixel; in Figure 4, 116 of 3,888,000 pixels differ by 1 of 255, which is the noise of its render.
Compare pixels and not hashes: Blender writes the time of the render into the file.

## Which stored files the figures read

`python figures/plots_a/src/extract_data.py --files` and `python figures/plots_b/src/extract_data.py -list` print every one, 107 files in all.

| figure | from |
|---|---|
| 1 | `model2/common/plan2_values.json`, `model2/design/design_choice2.json`, `model3/common/plan3_values.json`; the lengths of Parts I and V are typed in with their source |
| 2 | `contact/`: `first/held_first.json`, `first/small_first.json`, `second/held_second.json`, `second/small_second.json`, `first2/result_first.json`, `second2/result_second.json`, `merge/merge.json` and both recounts; `model/mirror/drift_law.json`; `model2/`: `first/stageB_first.json`, `first/t3.json`, `second/stageB_second.json`, `second/t3_drift_240_10.json` and both recounts |
| 5 | `model2/first/held_first.json`, `model2/merge/merge2.json`, `model3/common/plan3_values.json`, `model3/first/c2_tables.json`, `model3/second/c2_tables.json`; the traces |
| 6 | the traces; thresholds of `model3/first/result3_first.json` |
| 7 | the stored rows of the final arm (`model2/`, both codes) and of the sets G3 and G7 (`model3/`, both codes); `result3_first.json`, `result3_second.json` |
| 8 | `model2/first/result_first.json`, `model2/second/result_second.json`, `model2/merge/merge2.json`; `model3/first/result3_first.json`, `c2_result3_first.json`; `model3/second/result3_second.json`, `c2_result3_second.json`; `model3/design/one_read_limits.json` |
| 9 | the loop rows of both codes at 0.85 ps (`model3/first/c2_rows/`, `model3/second/rows/`), `c2_result3_first.json`, `c2_result3_second.json`, `model3/physics/outer_components3.json` |
| 10 | `stageB_first.json`, `stageB_second.json`, `b_free.json` of `model2/`; 8 files of `model2/gain/` and 15 of `model2/gaincheck/`; `model2/physics/outer_components.json`, `model3/physics/outer_components3.json` |
| 11 | `c2_result3_first.json`, `c2_result3_second.json` |
| 13 | `model2/design/design_choice2.json`; `model2/physics/`: `q1_fluid.json`, `q1_kin.json`, `q3_ft.json`; `model3/physics/`: `runs_a85_076_85_p1.json`, `runs_a85_076_40_p1.json` |
| 3, 4, 12 | `model3/physics/outer_components3.json`, `model3/common/plan3_values.json`, and passages of `model3/PLAN3.md`, `model3/first/cell4.py`, `model3/physics/p2_numbers.py`, `model2/physics/REPORT.md`, `model3/physics/REPORT.md` and the lists of literature `model/physics/sources.md`, `model2/physics/sources.md` |
