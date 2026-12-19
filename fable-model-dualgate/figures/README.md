# The figures of Part V

The eleven figures of the paper are Blender scenes, the charts included. `src/` holds one script per figure
(`F1_carrier.py` ... `F11_dual.py`), the shared module `fc5_common.py`, the gate builder `fc5_gates.py`, the numbers of
Figures 9 to 11 in `fc5_data.py`, and `check_data.py`, which compares those numbers with the tables of the package. The
pictures themselves are in the paper and are not stored here.

Made with Blender 5.3.0 on Windows 11 (engine Cycles; the fonts Arial and Arial Bold are read from the system's font
folder; the path of Blender is written in `render_all.ps1`).

    & src\render_all.ps1                        # all eleven figures, 1800 px wide, into out\
    & src\render_all.ps1 preview                # previews, 800 px wide, into work\
    & src\render_all.ps1 final F9_depth         # one figure

A script writes its picture into `out/` (previews into `work/`) beside `src/`, and stops if its own layout check finds
text that is too small, parts that overlap or parts that touch the frame.

    python figures/src/check_data.py tables/all_tables.json     # in a working copy: 254 numbers compared, 0 differ

The numbers drawn in the figures that are not in `tables/all_tables.json` can be found in `ha/cc_cells.json` (the cell
lengths of Figures 1, 2 and 11), in `ha/res/ha3_cal.json` (the onsets of Figure 11) and in `tables/tables.md` (the counts
of the programmable gate in Figure 10). The strips of Figure 10 are logic and arithmetic on the input sequences of
`ha/ha_jobs.py`, not runs. Everything else in Figures 1 to 8 is schematic.

The comments at the head of the scripts name the sources their author worked from. Where they say "report", "REPORT",
`stage15-ha-report.txt` or `stage16-va-report.txt`, they mean the study's own reports, which are not part of this
package. `FIGURES.md` and `NOTES_FOR_FIGURES` were working notes and are not included either. `study/ha/cc_cells.json`
is `ha/cc_cells.json` here.
