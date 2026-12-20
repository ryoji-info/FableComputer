# Plan of the control without drift (The Fable Computer, Part VI)

Written by the orchestrating session (Claude Opus 5.5) on 20 December 2026 at about 07:15 JST, before any run of this
control. It is not one of the study's three rounds: it was planned and run after them, while the manuscript was being
checked. What was known when it was planned: every result of the three rounds, and the linear map of this folder
(`linmap.log`, the second code's linear map of round 2 continued from 0.4 of the threshold down to no drift).

## The question

The half adder of Part VI sets its bits by the phase of a resonant cell. The drift gain of that cell has never been shown
in an experiment. Does the half adder need it? The study ran biases of 0.5 to 0.7 of the threshold (held cells down to
0.4) and never asked. The linear map says: without drift the same two bit levels turn the wave by 36 degrees instead of 60,
and at the same size of the output wave the room against noise is not smaller (21.8 against 19.3 per unit of output); the
clock must be about 2.2 times stronger. The linear map knows no compression and no velocity ceiling, so both codes are run.

## What is run

Everything as in the final design (main cell 5/5/5, bit levels -0.20 / +0.40 on the source-side S gate, drain-side S gate
at 0, slot, clock window, switching edge, 17-slot rows, read ends, read rules, noise), except:

- drift current J = 0;
- clock through the top gate: 0.060 (the final design's), 0.080, 0.100, 0.120, 0.140.

**Tuning rows** per clock: one noise-free pair and 8 pairs with thermal noise (128 counted slots).
**Choice**, by each code from its own rows, made by the script with the study's rule (the paper's Appendix C, rules 1 to 9):
no wrong output without noise; largest fluid speed of the thermal tuning rows at most 0.386; slowest wave at least the Fermi
velocity (always so without drift); among these the clock with the largest smaller F of SUM and CARRY.
**Test rows** at the chosen clock, new seeds, frozen axes, thresholds and read end: first code 20 pairs with thermal noise,
10 with twice, 32 with three times and 32 with four times thermal noise (320, 160, 512, 512 slots); second code 64, 64, 32
and 32 pairs (1,024, 1,024, 512, 512 slots), as in the paper's Table 4.
**Regression** in each tuning job: the noise-free pair of the final design itself (bias 0.5, clock 0.060), which must equal the
stored rows of round 3.

Codes: the first code's `gain/code/ha/g3_row.py`, unchanged; the second code's engine `phase/code/r3core.py`, unchanged, called
by `second_rows.py` of this folder, which builds the rows as `phase/code/r3_rows.py` does and only writes its result here.
Both on the graphics processor, one after the other.

(07:13 JST: the first start ended after 3 s, before any row was computed: the first code's optional observer `track`, which
records where in the cell the largest fluid speed sits, runs on the processor only. It is now switched off; the largest fluid
speed of every row is recorded without it. Nothing else was changed.)

## Seeds (fixed now; no seed used before, none twice)

- first code: arm A = base + k, arm B = base + 500 + k; tuning base 5,100,000 + 1,000 i (i = 1 ... 5, the clocks in order);
  test bases 5,200,000 (thermal), 5,201,000 (twice), 5,202,000 (three times), 5,203,000 (four times);
- second code: arm A = base + 10 r, arm B = base + 10 r + 1; tuning base 6,100,000 + 1,000 i, r = 1 ... 8; test base 6,200,000,
  r = 1 ... 64 (thermal), 101 ... 164 (twice), 201 ... 232 (three times), 301 ... 332 (four times).

## What will be said

The counts as they come out, with the clock that each code chose, whatever they are. If the half adder fails without drift, the
paper says so and says where; if it does not, the paper says that the drift gain is not what makes the half adder work in this
model, and what the drift changes.

## Added after the runs (20 December 2026; nothing above this line was changed)

- The plan was written between 07:11 and 07:14 JST, not at about 07:15; the run began at 07:14:16 (`run_control.log`).
- "Biases of 0.5 to 0.7 of the threshold (held cells down to 0.4)" is not exact: half adders by phase control also ran at 0.4,
  as two candidates of the first code in round 2 (`gain/r2/runs/e1/e1a.json`, 36 rows) and one setting of the second code
  (`phase/r2/runs/arm_extra.json`, 18 rows). None ran below 0.4.
- Small calculations and held-state runs that the plan does not name were added when the results were read: `lintol.py`,
  `read_phase.py`, `held_heat.py`, `speed_place.py`, `speed_profile.py` and `source_end.py` (see `README.md` of this folder).
  None of them changed a choice, a threshold or a count.
- The search for the cause of the differences between the two codes then led to the source end of the model, where both codes
  impose one condition too many while fluid flows out: `source_waves.py`, `source_forms.py`, `source_closure.py`,
  `source_third.py` and `source_rows.py` with the folder `source_rows/`. These runs have no plan of their own. They repeat held states and stored rows,
  with the same noise seeds, with the right number of conditions; only the control's test rows at the next weaker clock, run with
  the density kept, repeat no stored row. The choices, thresholds and counts of this control and of the study stay as they were, and the new counts stand beside them (paper, Section 6.11, Tables B9 and B10).
