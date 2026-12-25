# fable-model-driftgate: the model of The Fable Computer, Part VI

The model package of "The Fable Computer, Part VI: A Two-Cell Half Adder by Phase Control in Drift-Gain
Graphene-Plasmon Cells with Segment Gates Below the Sheet".

**Status.** Every result here is in-model: a one-dimensional electron-fluid model of a cell, run by two codes. Nothing
has been built or measured, and no field-level or device model was run. The package holds the study of 19 and
20 December 2026 as it was run: the two codes, their job files, the stored results of the three rounds, the reports
and tables read from them, the orchestrating session's check scripts, and a recount of the half adder's counts from the
stored rows. It also holds three pieces of work made after the study (`control/`): a control, the same half adder without
its drift current; a test of the model's source end; and, in `control/ends/`, the stored results of the runs of
23 December 2026 that put every error at the ends of the cell right, alone and together, with a script that reads them.
The programs that made those runs are not in this package. The package was assembled on 20 December 2026 by an AI
agent (Claude Opus 5.5) from the study folder, and the orchestrating session added `control/`; what was changed and what was
left out is listed in `CHANGES_FROM_THE_STUDY.md`. On 25 December 2026 five documents were corrected in what they say about the
ends of the cell, and `control/ends/` was added (section 5 there). The equations and values, as the code has them, are in
`MODEL.md`; where and on which device each stored result was computed is in `PROVENANCE.md`.

The two codes are copies of the two codes of Part V's package `fable-model-dualgate/` with the drift current, the
shifts of the rest density under the S gates and the mass factor added. The first code (folder `gain/`) is Part V's
MacCormack code; the second code (folder `phase/`) is Part V's Richtmyer code. They share no code except the closed
form of the plasmon speed.

## Requirements

Python 3.11 with numpy and PyTorch (double precision; the processor is enough for every command below). Tested on
20 December 2026 with Python 3.11.6, numpy 2.4.6 and PyTorch 2.6.0+cu124 on Windows 11, on the processor. The recount
(`recount/`) and the reading of the control (`control/run_control.py read`) need numpy only, and `control/ends/read.py`
needs only Python's standard library; one check script of the first code, `gain/code/chk/lin_j0.py`, and two analysis
scripts of the second, `phase/code/d3_analyze.py` and `phase/code/r2_f2.py`, also need scipy.
Paths inside the scripts use the Windows separator `\` in a few places (stored
job names such as `gain\r2\runs\grid\gridC.json`); run on Windows, or replace the separator.

## How the results are stored

In the repository every `.json` file of this package (job files, configurations, results, records and tables, 370
files) is stored gzip-compressed as `.json.gz`: about 20.3 MB instead of about 68.9 MB; with the other files the package
takes about 44.4 MB in the repository. Parts IV and V store their runs in the same way. One more reason applies here as
there: the repository's sweep for retired claims (`ledger_sweep.py`) reads every plain `.json` file as text, and one of its patterns, a group of four digits, occurs by accident in long lists of
stored numbers. The codes, the check scripts and the recount read plain `.json` files, so they are run in a working copy
(only `control/ends/read.py` reads the packed files as well):

    python unpack.py ../../driftgate-work     # a new or empty folder outside the repository
    cd ../../driftgate-work

`unpack.py` (standard library only) copies the package, unpacks every `.json.gz` and checks each unpacked file against
`STORED.sha256`. `python unpack.py --check` checks the package as it is stored, against `MANIFEST.sha256` and
`STORED.sha256`, and writes nothing; run in a working copy, it checks the plain `.json` files against `STORED.sha256`.
Both lists are in the format of `sha256sum`. The four `.npz` files (stored waves and profiles, 22 MB) and all other
files are stored as they are.

## Tested commands

Run from the top folder of a working copy unless a command says otherwise. Every command below was run on
20 December 2026, and `control/ends/read.py` on 24 December 2026; the results are stated with each. Some scripts write
their output next to the stored results; a working copy is the place for that, and a fresh one can always be made.

(a) Recount of the counts from the stored rows, and its comparison (numpy only, about 2 s):

    python recount/recount.py
    python recount/compare_recount.py

`recount.py` reads the stored arm phasors of both codes (round 2 and round 3 jobs), applies the read rules of the
paper's Appendix C and prints every count, F value, lowest right level and fluid speed of Tables 4, B4 and B5 and of
Sections 6.4 to 6.8 and 7.1. `compare_recount.py` compares them number by number with the codes' own records
(`gain/r3/r3.json`, `phase/r3/r3.json`) and with the values printed in the paper. Result on 20 December 2026: 696 values
against the codes' records, 0 differences; 247 values printed in the paper, 0 differences. The first run of this
comparison, against the draft of the paper, found five printed values that differed in their last digit (four of Table B4
and one of Section 6.7); they were corrected in the paper, and the script now holds the paper's values as printed.

(b) The orchestrating session's own read of the stored rows (rounds 2 and 3) and its other checks:

    cd check
    python r3_myread.py
    python r3_myread2.py
    python r2_myread.py
    python g05_smallsignal.py
    python sheet_arithmetic.py
    python phase_reference.py ..

Each prints the same lines as its stored log (`check/<name>.log`), line by line. One label of `r3_myread.log` is wrong:
for the second code it prints the read ends of the output cells as those of the arms (38.864 ... 54.864); they are
38.907 ... 54.907, one carrier period later (the paper's Appendix C, rule 10). The numbers read at them are not
concerned, and `recount/recount.py` prints the right read ends. `g05_smallsignal.py` gives Table B7 of
the paper (small-signal answers of the bit states from the first code's stored map). `sheet_arithmetic.py` gives the gate
voltages with the sheet's own capacitance, the wave speed with and without collisions between the electrons, the exponents
of the wave impedance and the tilt of the rest density (paper, Sections 3.4, 4.1, 7.7, 8 and 9); `phase_reference.py`
turns the stored phasors of the final design by an angle and reads them again (paper, Section 7.8). The other scripts of `check/`
(`r2_g06.py`, `r2_or.py`, `r2_edge_test.py`, `tm_*.py`) also reproduce their logs. `p5_base_diff.py` compares both codes
with Part V's package and takes its folder as argument: `python p5_base_diff.py <folder of fable-model-dualgate>`. Run
against Part V's package in its plain form (its stored `.json` files unpacked; the repository keeps them packed as
`.json.gz`, unpacked by Part V's `unpack.py`), it reports the same changed files and line counts as its log; the count of
identical files of the second code is smaller (11 instead of 83), because Part V's stored data files that the study
kept next to the second code are not in this package. Against the packed form the counts of identical files are
smaller again (packed files do not compare).

(c) Part V's regression job with each code (the changed engines still give Part V's stored result). The lines with
`set` are for the Windows command prompt; in PowerShell write `$env:HA_JOBS = 'gain\code\ha\jobs_part5'` and so on:

    first code (about 80 s on the processor):
      set HA_JOBS=gain\code\ha\jobs_part5
      set HA_OUT=<an empty folder of your own>
      set HA_DEVICE=cpu
      python gain\code\ha\ha_run.py reg
      python gain\code\ha\ha_check.py <that folder>\reg.json gain\code\ha\res_part5\reg.json 1e-12

    second code (about 450 s on the processor): copy phase\code\cfg_va_CKTEST_straight.json, add a key
    "out" with a new file name, then
      python phase\code\va_circ.py <the copy>
      python phase\code\va_regcmp.py <the new file> phase\code\va_circ_CKTEST_straight.json

Result on 20 December 2026: first code 59,046 steps, largest difference of the phasors 8.0e-16, of the fluid speeds
6.7e-16 (PASS); second code 188,861 steps, largest difference of the phasors 9.0e-16, of the fluid speeds 8.9e-16,
no flag differing.

(d) One small stored row of the final design re-run with each code (the noise-free pair of arm A and arm B):

    first code: from gain\r3\runs\p1\p1.job.json keep the rows R2D1_A_nf and R2D1_B_nf and remove the keys
    "profiles" and "traces"; then (HA_DEVICE=cpu)
      python gain\code\ha\g3_row.py <that job> <out.json>
    and compare Zre, Zim with the two rows of gain\r3\runs\p1\p1.json.

    second code: from phase\r3\runs\cfg_A.json keep the group G09 with its rows of kind "nf", set "tag" to a new name,
    "dev" to "cpu" and "graph" to false; then
      python phase\code\r3_rows.py <that cfg>
    which writes phase\r3\runs\arm_<tag>.json (move it out afterwards), and compare Z with the G09 "nf" rows of
    phase\r3\runs\arm_A.json.

Result on 20 December 2026, both on the processor: first code 314 s, largest difference of the 2 x 5 x 17 phasors
5.2e-16 (phasors up to 0.43); second code 863,520 steps in 1,369 s, largest difference 9.0e-16 (the stored rows ran on
the graphics processor).

(e) The study's own regression runs, compared with Part V's stored result without running the model (seconds):

    python gain\code\ha\ha_check.py gain\r3\reg1\reg.json gain\code\ha\res_part5\reg.json 1e-12
    python phase\code\va_regcmp.py phase\r3\runs\va_circ_CKTEST_K0b.json phase\code\va_circ_CKTEST_straight.json

and the same for `gain\runs\reg`, `gain\runs\reg2`, `gain\r2\reg0`, `gain\r2\reg1`, `gain\r3\reg0` and for
`phase\runs\va_circ_CKTEST_straight.json`, `va_circ_CKTEST_straight_mass.json`, `phase\r2\runs\va_circ_CKTEST_K0a.json`,
`K0b` and `phase\r3\runs\va_circ_CKTEST_K0a.json`. Result on 20 December 2026: all six of the first code 8.0e-16 (PASS),
all six of the second code 9.0e-16, no flag differing.

(f) The control without the drift current (paper, Section 7.9), read again from its stored rows (numpy only, seconds):

    python control/run_control.py read

It applies the same read rules, through the functions of `recount/recount.py`, to the stored rows of both codes and prints the
tables of `control/run_control.log`: no wrong SUM, CARRY or OR at any of the five clocks (128 slots per clock and code), nor in
the test rows at the chosen clock (1,504 slots of the first code and 3,072 of the second, up to four times thermal noise); and
the noise-free pair of the final design, run again with the control, equal to the stored rows of round 3 (largest difference
of a phasor 1.7e-15 in the first code, 0 in the second). `python control/read_phase.py` reads the same rows with a wrong phase
reference. `python control/source_closure.py read` and `python control/source_rows.py read` print the test of the source end
(paper, Section 6.11, Tables B9 and B10): both codes with the right number of conditions there, and the second code with the
density at x = 0 itself instead of half a grid cell outside, for held bit states and for the half adder's own rows.
`python control/source_third.py 100` solves the same held states with a third program, written from the paper alone (numpy
only, about a minute; it writes `source_third.json` anew, so run it in a copy). `python control/ends/read.py` prints Tables
B11 and B12, the last three rows of Table B10 and the additions in Sections 6.11 and 8 from the runs of 23 December 2026
(`control/ends/`; standard library only, about a second). On 24 December 2026 its numbers were compared with those of the
paper: 168 cells of the four tables and 217 numbers in sentences, 0 differences.
`control/README.md` says what the other scripts of that folder do; they run the model and need PyTorch.

## Which checks can be repeated from this package

| check (the paper's Appendix D) | from this package |
|---|---|
| each code gives Part V's stored regression result after its changes | yes: command (c) runs the job again; command (e) compares the study's own stored runs of it |
| the stored counts, figures of merit and levels follow from the stored rows by the read rules | yes: command (a), and the orchestrating session's read, command (b) |
| a stored row of the final design can be computed again | yes: command (d), on the processor |
| the changed files of both codes against Part V's package | yes: `check/p5_base_diff.py` with Part V's package in its plain form, command (b) |
| the second code's switching edge: the defect of round 2 and its repair | the orchestrating session's test: yes, `check/r2_edge_test.py`, command (b). The second code's own tests `phase/code/t_r3edge.py` and `t_r3chk.py` were run again from a working copy and gave their stored outputs `phase/r3/runs/t_r3edge.json`, `t_r3chk.json` exactly (3 s and 440 s) |
| the new path of each code, with the rest density not shifted, equals Part V's code | yes, for two of the three: `gain/code/ha/g_passive_check.py` with `gain/runs/passive_check2/passive_check.json` (no drift, two cells) and `phase/code/d1check2.py` with `phase/runs/d1check2.json` (drift 0.10) were run again from a working copy: the first again found no difference between the two paths (86 s on the processor), and the second gave its stored output exactly (245 s). Not run again: `phase/code/d1check.py` with `phase/runs/old_predecessor/d1check.json` (its row without drift; a run of round 1's first start, made before the mass factor was added) |
| the first code's linear check of the mass factor | in part: the script is in the package (`gain/code/chk/lin_j0.py`, needs scipy), and so are the time-domain rows it is set against (`gain/runs/c3c/linchk.json`); the numbers of both are in `gain/REPORT.md`. One case was run again from a working copy (`python gain/code/chk/lin_j0.py G1 -0.2 0`) and gave the reported values |
| the second code's check of the potential at a density step | yes: `phase/code/t_cells.py` was run again from a working copy and gave the numbers of `phase/runs/t_cells.json`, with one exception that is not a model number: `poly_err`, the error of a polynomial fit of the stiffness, is 5.5e-4 in the stored output and 6.8e-7 with the code as it is (the fit was refitted after the output was stored; `phase/CHANGES.md`). The script writes its output over the stored file, so run it in a working copy |
| size of the noise, and that it does not repeat within a row | yes: `gain/code/chk/noise2.py <a new file>` (289 s) gave the 48 values of `gain/r2/noise_check.json` exactly, and `phase/code/t_r2chk.py` (505 s) gave `phase/r2/runs/t_r2chk.json` exactly, both run again from a working copy on the processor |
| the second code's graphics processor against its processor | script and stored output are in the package (`phase/code/t_r2gpu.py`, `phase/r2/runs/t_r2gpu.json`); repeating it needs a graphics processor |
| the figures draw the stored values | yes: `python figures/src/extract_data.py` writes the figures' data file again from the stored results (`figures/README.md`) |
| the control without the drift current: its clocks and counts follow from its stored rows | yes: command (f). The rows themselves are made again by `python control/run_control.py` in a copy from which the stored `tune.json` and `test.json` of `control/first/` and `control/second/` are taken away (64 min in all on a graphics processor) |
| most of the difference between the two codes comes from the source end of the model | yes: `python control/ends/read.py` prints it from the stored runs of 23 December 2026 that put each error at the ends of the cell right alone and together (paper, Table B11); the programs of these runs are not in this package. The test of 20 December 2026 can also be run again: `control/source_closure.py` runs the held bit states again on the processor, `control/source_third.py` does so with a third program that needs only numpy, and `control/source_rows.py` runs the half adder's rows on a graphics processor; their stored results are beside them: `source_closure.py read` and `source_rows.py read` print them, and `source_third.log` holds what the third program printed. In the second code this test changes two things at once, the number of conditions and the place of the density |
| the half adder with every end of the cell put right (Table B10, last three rows): its margins, F and counts follow from its stored rows | yes: `python control/ends/read.py`. The rows themselves cannot be made again from this package |
| the model, the matrix, the grid and the read rules were fixed before the runs they govern | in part: the briefs are in `briefs/`; the file times and the record of the session are not in the package |
| neither code's subagent saw the other code's numbers of a round before it reported its own (rounds 1 to 3) | **no**: this rests on the subagents' reports and on the orchestrating session's record |

Where the right column names only a script and its stored output, the script was not run again for the package. The repeats named above were made on 20 December 2026 by the fact checker of the paper's third round of checks and, for `noise2.py`, by the orchestrating session; several of these scripts write their output next to the stored one, so a working copy is the place to run them.

## Folders

| folder | what it holds |
|---|---|
| top folder | `README.md`; `MODEL.md` (the equations, values and rules as the codes have them); `PROVENANCE.md` (script, device, rows, time steps and run time of every stored result, as far as the study recorded them); `CHANGES_FROM_THE_STUDY.md` (what was changed for the package and what was left out); `unpack.py`, `MANIFEST.sha256`, `STORED.sha256` (see "How the results are stored") |
| `gain/` | first code's role: `NOTES.md`, `CHANGES.md` (changes against Part V's code), `REPORT.md` (round 1), `matrix.json`, `MATRIX.md` (the common matrix of round 1) |
| `gain/code/ha/` | the first code: Part V's files (`ha_engine.py`, `ha_run.py`, `ha_fa_core.py`, `ha_check.py`, `ha_jobs.py`, `ha_tab.py`, `ha_r11.py`, `ha3_cal.py`, `ha3_job.py`, `cc_cells.json`, `cal/`, `jobs_part5/`, `res_part5/`) and the Part VI files `g_*.py` (round 1), `g2_*.py` (round 2), `g3_*.py` (round 3) |
| `gain/code/chk/`, `gain/code/ref/` | the first code's own checks (closed form, linear response) and Part V's reference closed form |
| `gain/runs/` | round 1 results of the first code (common matrix Q1 to Q8, maps, bursts, growth rates, half adder by gain control) |
| `gain/r2/`, `gain/r3/` | rounds 2 and 3 of the first code: notes, reports, tables (`post_*.json`), the records `r3.json`, `design3.json`; jobs and results in `runs/`; the traces and profiles of the final design (`traces_D1.npz`, `profiles_D1.npz`) |
| `phase/` | second code's role: `NOTES.md`, `CHANGES.md`, `REPORT.md` (round 1), `matrix.json`, `MATRIX.md`, `STACKS.md` |
| `phase/code/` | the second code: Part V's files (`va_*.py`, `sbg_ref.py`, and one stored Part V result, `va_circ_CKTEST_straight.json` with its configuration) and the Part VI files `p6core.py`, `r2core.py`, `r3core.py`, `r2_*.py`, `r3_*.py`, `d*.py`, `matrix_*.py`, `t_*.py` |
| `phase/runs/`, `phase/r2/`, `phase/r3/` | rounds 1, 2 and 3 of the second code: configurations (`cfg_*.json`), results (`arm_*.json` and others), reports, records (`r3.json`); `phase/r3/runs/arm_A_y.npz` and `arm_B_y.npz` hold the drain traces that `r3_links.py` and `r3_B.py` read |
| `check/` | the orchestrating session's check scripts with their logs |
| `recount/` | `recount.py` (numpy only) and `compare_recount.py`, written for the package |
| `control/` | the control without the drift current, run after the study: its plan, its scripts with their logs, the jobs and stored results of both codes, the small calculations read beside them, the test of the source end (`control/README.md`), and the runs of 23 December 2026 at the ends of the cell, stored results with a script that reads them (`control/ends/`, `control/ends/README.md`) |
| `figures/` | the Blender scripts of the paper's twelve figures, the script that reads their numbers from the stored results, and the list of the stored files they read (`figures/README.md`) |
| `briefs/` | the task descriptions of the three rounds (`BRIEF3.md`, `BRIEF4.md`, `BRIEF5.md`) and the role files of the two subagents of each round, which the reports and code comments cite; local paths removed (`briefs/README.md`) |

## Names

| name in the package | name in the paper |
|---|---|
| `gain` (folder), first code | the first code (MacCormack, 99 grid cells); the folder is named after its role in round 1, gain control |
| `phase` (folder), second code | the second code (Richtmyer, 240 grid cells); the folder is named after its role in round 1, phase control |
| G1 | the main cell, stack 5/5/5 |
| G0 | the cell on 2/2/2 (Part V's cell) |
| GI | Part I's cell |
| G01 ... G10 | the ten grid points of round 2 (Table 2) |
| G09, D1 | the final design |
| C1 ... C6 | the candidates of the first code's step E1 in round 2; C6 = D2 = the alternative design |
| C1 ... C5, T, REG in `control/` | the five clocks of the control without the drift current (0.060, 0.080, 0.100, 0.120, 0.140), its test rows, and the final design's noise-free pair that was run again beside them |
| D, C, N in `control/source_rows/` | the final design, the control at the clock 0.140 and the control at 0.120, run with the right number of conditions at the source end, in the second code with the density at x = 0 itself (`*_pressure`: with the pressure kept while fluid flows out; the others: with the density kept) |
| D, N in `control/ends/` | the final design, and the control without the drift current at the clock that each file or row names (0.120 or 0.140) |
| G1L101 | arm B 1 % longer (Section 7.1) |
| E6, E3, EH | switching edge 6 units wide (design), 3 units wide, and the second code's abrupt edge of round 2 |
| Q1 ... Q8 | the items of the common matrix of round 1 (`briefs/BRIEF3.md`, Section 5) |
| Q9 | the steady level that a clock leaves in its own cell, a question of round 2 (`briefs/BRIEF4.md`, Section 5.5) |
| R1 ... R7, B1 ... B3, A1 ... A4 | the items of round 3 (`briefs/BRIEF5.md`, Section 4, and the two role files of round 3), as the reports name them |
| BRIEF3, BRIEF4, BRIEF5 | the briefs of rounds 1, 2 and 3, in `briefs/` |
| `study3` | the study folder; it is this package's top folder |

## Who checked what

Every check was made by an AI agent; no human has repeated any of them. In each round one subagent (Claude Opus 5.5)
worked with each code and checked its own code: the regression job of Part V before and after every change, the
reduction of the new path to Part V's code with no drift and no shift, the size of the noise, and the code-specific
checks listed in the paper's Appendix D. The orchestrating session (Claude Fable 5.2) read the stored rows of both codes
after rounds 2 and 3 (`check/r2_myread.py`, `check/r3_myread.py`, `check/r3_myread2.py`), tested the second code's switching
edge (`check/r2_edge_test.py`), compared the files of both codes with Part V's package (`check/p5_base_diff.py`) and made the
small-signal table B7 (`check/g05_smallsignal.py`). After the third round of checks on the paper the same session, by then
on Claude Opus 5.5, wrote `check/sheet_arithmetic.py` and `check/phase_reference.py`, and planned, ran and read the control
in `control/` alone, with both codes unchanged. The agent that assembled this package (Claude Opus 5.5) ran the
commands (a) to (d) above from the package and wrote `recount/`. The orchestrating session then added the figure
scripts and the briefs, ran command (a) again after the paper's five values were corrected, and rebuilt the figures'
data file from the package (`figures/README.md`).

The runs of 23 December 2026 in `control/ends/` were directed by a later session (an orchestrating session on Claude Fable
5.2). Subagents on Claude Opus 5.6 wrote and ran them: one most of the held states and the cases of Section 8, with both codes;
two others, one for each code, the rows with noise. Two more read the rows with noise again with programs of their own and got
every count again (paper, Appendix D). On 24 December 2026 one subagent checked the corrected text of the paper against the
stored runs, and another put `control/ends/` together, wrote `read.py` there and compared what it prints with the paper, number
by number; none differed.

## The defect of the second code's edge and its repair

In round 2 the second code switched the bit level with an abrupt form of the edge: the old level until the centre of the
edge, then the raised-cosine formula, so that the level jumped by half its step at the centre. The orchestrating session
found this after round 2 by testing the edge against the formula of the brief (`check/r2_edge_test.py`). In round 3 the
second code's new engine `phase/code/r3core.py` carries the edge as the brief writes it (E6), keeps the abrupt form as EH for
comparison, and ran the grid again with E6 (`phase/r3/runs/arm_A.json`); its test `phase/code/t_r3edge.py` shows that EH
reproduces the round-2 rows to 1e-15 and that E6 equals the formula at ten test times. Margins and figures of merit changed
by at most 1 % and the rule chose the same point (paper, Section 4.5). Round 2's engine `r2core.py` is left unchanged
for the record, and the second code's switched rows of round 1 (its first half adder by phase), which used the same
abrupt edge, were not repeated.

## Shared noise seeds

In the second code's last job of round 3 (`phase/r3/runs/cfg_B.json`, result `arm_B.json`) 72 noise seeds were each used by
rows of more than one case: among the three trim candidates of Section 7.1, and between the 10/2/2 stack and the
1.5-times slot (paper, Sections 4.6, 6.8 and 7.7). The job has 420 noisy rows with 332 distinct seeds. Within each
case every seed is used once. The cases that share seeds are therefore not independent of each other.
`recount/recount.py` prints both counts.

## Limits

Quoted from the paper, Section 9 ("What the model leaves out"), without its sub-headings:

> Every result of Sections 2 to 8 holds only inside the cell model and under its assumptions. This section lists what the model does not contain and what was not run. None of it has been tested by a second kind of model or by an experiment.

> - The drift gain of a Dyakonov–Shur graphene cell at room temperature has never been demonstrated in an experiment (external; README; Part I, Section 2).
> - The model's drift law is the Galilean law of the released solver. Graphene's electron fluid does not follow it. Part I's single-rate kinetic run finds no threshold at 353 K when the electrons shed their drift heat (for A ≤ 1; Section 1.3), and whether graphene's own electron fluid has one is open (external; Part I, Sections 5 and 7.5; in-model there). The study carried this limit and did not change the model for it (design).
> - The half adder was also run without this gain (Section 7.9). In the model one stage with voltage inputs does not need it. That says nothing about a chain of such stages, and nothing was run that would (in-model, two codes; open).
> - The model's large-signal nonlinearity is that of the released solver. The half adder runs in compression, with drain waves of about 40 % of the rest density and fluid speeds within 11 to 14 % of the ceiling at thermal noise with the right number of conditions at the source end (11 and 12 % with every end put right and the density kept; 12 and 17 % in the published runs; in-model, two codes; Section 6.11). Its results lean on that nonlinearity (inferred).
> - The model holds the drift by a constant force folded into its friction term, as the released solver does, and it does not feed the voltage that this force stands for back into the rest density (design). With the model's lifetime of 0.85 ps, the carriers' mass at the rest density (0.0205 electron masses) and the final design's drift of 0.139 of the Fermi velocity, that voltage is about 6.8 mV along the 357.4 nm of the cell. Between two gates 5 nm away and held at fixed voltages it would tilt the rest density by about 3.4 % from one end of the cell to the other (5 % by the parallel-plate rule), in both arms alike (this paper's arithmetic; inferred; not modelled).
> - One-dimensional cell model; single cells with ideal ends: the density imposed at the source end, the current imposed at the drain end (design). No contact with a finite impedance. The source contact is also taken as free of viscous stress, as in Part V (design; external, Part V, Section 8). That is one condition too many while fluid flows out there, and the two codes settle it differently: the second sets the density half a grid cell outside the end, the first keeps the stress there small but not at zero. This makes a few percent in the final design, and in the control up to 7 % in the waves and 21 % in the largest fluid speed. With the right number of conditions, set at the ends themselves, they agree to about 2 % (to about 1 % in the two designs), and the half adder works in the model as before (in-model, two codes; Section 6.11). Which condition a real contact keeps while fluid leaves is open.
> - One cell model, two codes. No run at the field level or in any device model (design; open).
> - The wave speed is that of Part I's Eq. (1), the form without collisions between the electrons. If such collisions are frequent, the same gates give a wave that is 6 to 8 % slower on this stack (this paper's arithmetic). Part I's single-rate kinetic run puts the wave of Part I's own cell about 11 % below Eq. (1) at 353 K (external; Part I, Section 7.5; in-model there). On the other side, plasmons measured over a metal gate 5.5 nm from the sheet, close to the 5 nm of this stack, were faster than local theory (external [8]; Part V, Section 3.3). The resonance of the cell is narrow: about 7 % of the carrier wide at 0.7 of the threshold (Section 5.1), and about 12 % at the final design's 0.5 and 24 % without drift (in-model, second code; linear, the unshifted cell). The lengths of Section 3.1 are therefore the model's lengths, and a built cell would have to be cut or trimmed by measurement (inferred). The codes contain neither the nonlocal answer of the sheet nor the Landau damping of a wave near the Fermi velocity (design; as Part V, Section 8, says of its own codes).
> - The lattice of top gates is the author's layout; the model has no coupling between neighbouring cells, and no field-level calculation of the stack 5/5/5 was made (design; open).
> - The gate voltages are ideal, and given by the parallel-plate rule, which leaves out the sheet's own capacitance. With it the bit levels are about −82 and +156 mV (inferred; Section 3.4), and neither value has been computed at the field level for this stack (open). A step of 163.5 mV with an edge of 1.48 ps on a gate 5 nm from the sheet, and its driver, are not modelled (open).
> - The clock is an ideal 1-THz voltage on the top gate, the same for both arms, with no noise in amplitude, phase or timing (design). How a coherent 1-THz clock reaches every top gate of a lattice is not in the model (open).
> - The bias is an ideal current, the same in both arms (design).
> - Leakage through 5 nm of hBN and the field in it were not assessed (open).
> - The difference port and the sum port are the difference and the sum of two computed phasors. Nothing in the model says how two plasmon waves are joined in antiphase or in phase, split, or kept apart (design; open).
> - The read is ideal: the projection of a computed phasor, taken over exactly one carrier period, on a fixed axis of phase, with thresholds set from the noise-free row of the same design. This is a coherent detector with a perfect phase reference, and none is modelled (design; open). CARRY and OR need the phase reference, right to within about 10° at thermal noise (Section 7.8); SUM could in principle be read from the size of a wave (inferred; Section 6.6).
> - The links to the output cells are Part V's one-way formula with chosen gains and exact delays (design).
> - There is no stage that turns a wave back into a gate voltage (Section 8).
> - Only noise at the source end of each cell, as a sum of tones, was run. Its thermal size is Part V's, taken over unchanged and not derived anew for this cell (design). Part V set it by one rule and records another rule that gave about three times more (external; Part V, Section 4.1). The design starts to fail at three to four times the size used (Section 6.9).
> - Every row repeats one fixed order of the 16 input changes, and the slots of a row are not independent samples (Section 6.10).
> - In the second code's last job some noise seeds were shared between cases (Section 4.6).

> **Not run in either code.** A field-level model of the stack 5/5/5; a contact with a finite impedance; a modelled port or link; a stage from wave to voltage; noise on the clock, the bias or the gate voltages; temperatures other than 353 K; any circuit larger than two arms with two output cells; a chain of half adders; a half adder without drift whose levels, lengths or slot were chosen for it.

## Licence

Code: Apache-2.0. Documentation and figures: CC BY 4.0. See `LICENSING.md` at the top of the repository.
