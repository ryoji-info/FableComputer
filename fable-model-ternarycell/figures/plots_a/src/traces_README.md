# traces_F6.npz: time traces for figure F6

Made by `record_traces_F6.py` on 27 December 2026, 19:32:58 to 19:35:11 JST, on the processor (132 s for the run, Python 3.11.6, numpy 2.4.6). It repeats sixteen stored arm rows of the first code (set R-SG-85: held weights, the sign of the burst as input, friction time 0.85 ps, clock 0.260, graphene's own drift law; tuning group 4, cells 1 to 4, arms P and N, first without noise and then with thermal noise) and records what the stored rows do not hold.

The run drives unchanged copies of that code's modules `cell8.py`, `sim8.py` (its reference engine), `fast8.py` (only for the random numbers, which the stored rows were drawn with) and `arms8.py`. Nothing was added to them: `sim8.py` can keep what the ends of an arm see, and the script asks for it.

**Check.** All 17 slots of the sixteen rows at the three stored read ends against `model/first/rows/R-SG-85/tune_nf_g04.json` and `tune_n1_g04.json`: largest difference of an output 6.6e-13 (the stored numbers have 12 digits), for the rows with noise as for those without. Largest speed and lowest density of every row are the stored ones to 1e-12. No row was lost.

Command: `python -B record_traces_F6.py <folder of the four modules> <folder rows/R-SG-85> traces_F6.npz`. The modules look for `../common/plan8_values.json` and for Part VII's `model3/common/plan3_values.json` in the places that the study's folders have.

Rows, in this order: P1, N1, P2, N2, P3, N3, P4, N4 without noise (`_nf`), then the same arms with thermal noise (`_noise`). Kept: slots 5 to 9. Weights of the cells: +1, 0 (both arms at the high set), -1, -1. Counts in the five slots: -3, +1, -3, +3, -1.

| array | what |
|---|---|
| `t` | time in units (0.24735 ps) from the start of slot 0; slot k starts at 58.58 k; 50 samples per carrier period |
| `clock_TR`, `clock_TL` | [time][cell]: clock voltage on the right and on the left half of the top gate of arm P of the cell, with the sign of its input, in units of the rest density that it would shift under a gate; arm N has the two exchanged |
| `strip_right`, `strip_left` | [time][arm row]: mean of the density above its rest value over the last 60 nm of the right and of the left end: what a read strip sees |
| `y` | [arm row][slot 0 to 16]: the output of the arm at the read end 42.864 (complex) |
| `trit`, `zero`, `g`, `levels` | weight of each cell, kind of its zero, clock factor of its clock line in slots 0 to 16, level set of each of the eight arms (H high, L low) |
| `slot_units`, `unit_ps`, `read_end`, `period_units`, `clock_amplitude`, `slots`, `cells`, `group`, `names`, `largest_difference` | constants, names, result of the check |

Size of the thermal noise in these traces (half the difference of the two strips, in units of the rest density): one arm 0.011 root mean square, 0.046 at most; one cell 0.015 and 0.066; the sum of the four cells 0.031 and 0.119, beside a crest of 1.90 at a count of 3.
