# Changes from the study

The package was assembled on 20 December 2026 by an AI agent (Claude Opus 5.5) from the study folder of Part VI
(written `<study folder>` below), keeping its layout (`gain\`, `phase\`, `check\`). Of the study's 884 files, 488 are in
the package: 437 byte for byte, 51 with a changed line (sections 1 and 2). The files written for the package, the control that
was run after the study, the figure scripts and the briefs are listed in section 3. The rest is left out by groups (section 4).
Section 5 lists what was corrected and what was added after the first publication. Every file was copied and
checked by SHA-256 before any change; line endings are as in the study. In the repository the `.json` files are stored
gzip-compressed; unpacked with `unpack.py`, they are the files described here, byte for byte.

## 1. Code: absolute paths replaced by paths relative to the script (9 files, 10 lines)

Each of these scripts found its data through an absolute path of the study folder. The line now builds the same path
from the folder of the script itself (`os.path.dirname(os.path.abspath(__file__))`). Nothing else in them is changed.

| file | kind | lines changed (removed / added) |
|---|---|---|
| `gain/code/ha/g_matrix.py` | top folder of the first code's role (`R`) | 1 / 1 |
| `gain/code/chk/kcheck.py` | import path of `gain/code/ref` | 1 / 1 |
| `gain/code/chk/lin_j0.py` | import path of `gain/code/ha` | 1 / 1 |
| `check/g1_numbers.py` | import path of `check` | 1 / 1 |
| `check/r2_edge_test.py` | import path of `phase/code` | 1 / 1 |
| `check/r2_g06.py` | top folder (`BASE`) | 1 / 1 |
| `check/r2_myread.py` | top folder (`BASE`) | 1 / 1 |
| `check/r3_myread.py` | top folder (`BASE`) | 1 / 1 |
| `check/p5_base_diff.py` | Part V's package is now the first argument (default: `../../fable-model-dualgate` from the script); top folder from the script | 2 / 2 |

No file of the second code (`phase/code/`) carried an absolute path; none is changed.

## 2. Stored data and notes: the study's path prefix removed (42 files)

In `.json` and `.md` files the prefix of the study folder (`<study folder>\`) was removed from every string, so that a
stored path reads relative to the package's top folder (for example `gain\r2\runs\grid\gridC.json`). One Markdown line
named a folder of a set-aside start outside the study folder; its prefix was replaced by `..\` (`gain/CHANGES.md`,
line 3). In the JSON files only string values were changed, as parsed values: 128,638 values compared, 36 strings
changed (only the prefix), every other value equal, and the files are written back with the study's own layout (one
line changed in each, two in `gain/r3/design3.json`). In Markdown files 9 lines changed.

| file | kind | lines changed (removed / added) |
|---|---|---|
| `gain/CHANGES.md` | note | 1 / 1 |
| `gain/REPORT.md` | report | 1 / 1 |
| `gain/r2/REPORT2.md` | report | 1 / 1 |
| `gain/r3/REPORT3.md` | report | 1 / 1 |
| `phase/REPORT.md` | report | 1 / 1 |
| `phase/r2/REPORT2.md` | report | 2 / 2 |
| `phase/r3/REPORT3.md` | report | 2 / 2 |
| `gain/r2/post_e2.json` | table (source file names) | 1 / 1 |
| `gain/r2/runs/post/design.json` | table (source file name) | 1 / 1 |
| `gain/r3/design3.json` | design record (source file names, 2) | 2 / 2 |
| `gain/runs/ha/hb.cfg.json`, `hbst.cfg.json`, `hc4.cfg.json`, `hf50.cfg.json`, `hf75.cfg.json`, `hs150.cfg.json` | burst configurations (output path) | 1 / 1 each |
| `gain/runs/ha/hb_CARRY_an.json`, `hb_CARRY_an0.json`, `hb_SUM_an.json`, `hb_SUM_an0.json`, `hc4_CARRY_an.json`, `hc4_CARRY_an0.json`, `hf50_CARRY_an.json`, `hf50_SUM_an.json`, `hf75_CARRY_an.json`, `hf75_SUM_an.json`, `hs150_CARRY_an.json`, `hs150_SUM_an.json` | burst analyses (source path) | 1 / 1 each |
| `phase/runs/cfg_CKTEST_mass.json`, `cfg_CKTEST_straight.json` | regression configurations (output path) | 1 / 1 each |
| `phase/runs/va_circ_CKTEST_straight.json`, `va_circ_CKTEST_straight_mass.json` | regression results (configuration echoed) | 1 / 1 each |
| `phase/r2/runs/cfg_CKTEST_K0a.json`, `cfg_CKTEST_K0b.json`, `va_circ_CKTEST_K0a.json`, `va_circ_CKTEST_K0b.json` | the same, round 2 | 1 / 1 each |
| `phase/r3/runs/cfg_CKTEST_K0a.json`, `cfg_CKTEST_K0b.json`, `va_circ_CKTEST_K0a.json`, `va_circ_CKTEST_K0b.json` | the same, round 3 | 1 / 1 each |
| `phase/r3/runs/cfg_B.json` | job B configuration (path of the link table `links_R3.npz`) | 1 / 1 |
| `phase/r3/runs/arm_B.json` | job B result (configuration echoed) | 1 / 1 |

Proof of the replacement: the package's work folder kept, for every changed JSON file, the comparison of all parsed
values before and after (no value other than the 36 path strings differs), and for every Markdown file the changed
lines. After the change no file of the package holds an absolute path of the study's computer or a user name (search of
all text files; `.npz` files hold only numbers). The figure scripts were added after that search; one of them,
`figures/src/fc6_common.py`, names the standard font folder of Windows as a fallback.

The orchestrating session compared the finished package with the study folder once more, file by file: 488 files of the
package have a study file of the same path; 437 are equal byte for byte; 51 differ, in 55 lines in all: 9 scripts
(10 lines), 35 `.json` files (36 lines) and 7 Markdown files (9 lines), the files of the two tables above.

## 3. New files

| file | what |
|---|---|
| `README.md`, `MODEL.md`, `PROVENANCE.md`, `CHANGES_FROM_THE_STUDY.md` | written for the package from the code, the stored files, the logs and the notes of the study |
| `recount/recount.py` | the half adder's counts recounted from the stored rows (numpy only); built on the orchestrating session's `check/r3_myread.py` and `check/r3_myread2.py`, with the names of the paper |
| `recount/compare_recount.py` | compares the recount with both codes' `r3.json` and with the values printed in the paper |
| `check/sheet_arithmetic.py`, `check/phase_reference.py`, each with its log | written by the orchestrating session after the third round of checks on the paper; neither runs the model. The other files of `check/` are the study's |
| `control/` (74 files, without `control/ends/`) | the control without the drift current (paper, Section 7.9), the calculations read beside it and the test of the source end (Section 6.11): planned, run and read on 20 December 2026 by the orchestrating session (Claude Opus 5.5) in a folder of its own beside the study folder, after the three rounds. The files are copies without a change, except `README.md` there (section 5). Its scripts call the codes of `gain/` and `phase/` from their files as they are (`source_forms.py` replaces parts of both in memory, to test the source end); `control/README.md` lists them |
| `control/ends/` (28 files) | runs of 23 December 2026 at the ends of the cell, made under a later orchestrating session (paper, Appendix D): 19 result files as they were stored, byte for byte; six files with rows of the half adder, reduced to the rows of the paper; `read.py`, which reads them, with its output `read.log`; and `README.md`, which says what each file holds and what was left out of the six. `read.py` and `README.md` were written on 24 December 2026. The programs that made the runs are not in this package |
| `figures/README.md`, `figures/src/` (16 files) | the Blender scripts of the paper's figures, written by the agent that made the figures (Claude Opus 5.5) in its own folder beside the study folder, with the data file `fc6_data.json` that `extract_data.py` writes from the stored results; added by the orchestrating session. Rebuilt from the package, `fc6_data.json` is equal byte for byte |
| `briefs/README.md`, `briefs/` (9 files) | the briefs of the three rounds and the role files of the two subagents of each round, from the folder above the study folder; added by the orchestrating session with the changes below |
| `unpack.py`, `MANIFEST.sha256`, `STORED.sha256` | for the form in which the repository stores the package: every `.json` file gzip-compressed as `.json.gz`; `unpack.py` makes a working copy with plain files; `MANIFEST.sha256` lists the SHA-256 of every file as stored, `STORED.sha256` that of every unpacked `.json` file (`README.md`, "How the results are stored") |

The briefs, changed lines (a path of the study's computer replaced by a name in angle brackets / a line replaced by a
note): `BRIEF3.md` 4 / 1 of 127 lines; `ROLE_GAIN.md` 1 / 0 of 54; `ROLE_PHASE.md` 1 / 0 of 48; `BRIEF4.md` 0 / 0 of
123; `ROLE2_FIRST.md` 2 / 0 of 41; `ROLE2_SECOND.md` 2 / 0 of 39; `BRIEF5.md` 0 / 0 of 98; `ROLE3_FIRST.md` 2 / 0 of
37; `ROLE3_SECOND.md` 2 / 0 of 37. The one line replaced by a note, in Section 3 of `BRIEF3.md`, named a folder outside
this work that the subagents were told not to open; nothing of it is used. In one of its four changed lines, rule 11, the
model of the graphics processor is left out as well. `briefs/README.md` says what the names in
angle brackets stand for.

In the figure scripts, comments that pointed to working files of the manuscript were reworded to point to the paper or
to the briefs, and one label of the figure of the open step was changed ("Panel (b)" for "Inset"); that figure was rendered
again after that. After the third round of checks on the paper the labels of Figures 3, 4 and 5 and of the open step were
changed, and after the supplementary round Figure 3 (the height of the clock; a white ground behind the labels), Figure 4 (b)
(two carrier periods instead of four), Figure 6 (b) (the second code's size of the SUM wave), Figure 8 (white grounds) and
the open step (a) (the points of the four biases set apart sideways). With the control came a new Figure 11
(`F11_control.py`); the open step, until then Figure 11, is now Figure 12 (`F12_openstep.py`). The scripts here are the ones
the printed figures were made with. `recount/compare_recount.py` was changed once after it was first run: five values of the paper that differed in
their last printed digit were corrected in the paper, and the script now holds the corrected values.

## 4. Left out

| group | files | size | reason |
|---|---|---|---|
| run logs (`*.log`, `*.err`) and process lists (`pids.txt`) outside `check/` | 263 | 0.26 MB | their lines carry local paths; what they record (device, rows, steps, run time, time of day) is in `PROVENANCE.md`. The logs of `check/` are kept: they are the reference output of the check scripts and hold no path |
| Part V's stored configurations, results and tables that the study kept next to the second code (`phase/code/cfg_va_*.json` except the regression configuration, `va_circ_*.json` and `*_tab.json` except the regression result, `va_axis_*.json`, `va_cw_*.json`, `va_item0_cells.json`) | 68 | 6.02 MB | read by no script of this study; they are in Part V's package `fable-model-dualgate/`. Kept: `cfg_va_CKTEST_straight.json` and `va_circ_CKTEST_straight.json`, the regression pair of the second code |
| Part V's notes next to the second code (`TASK.md`, `READ_RULE.txt`, `STAGE1_VALUES.md`, `RUNLOG.txt`) | 4 | 0.02 MB | Part V's task and run notes, read by no script; in Part V's study record |
| scripts of the first concept of this Part (`gain/code/ha/p6_*.py`, `p6m_*.py`) | 37 | 0.06 MB | the first concept was set aside before round 1; no file of the three rounds imports them |
| `gain/code/ha/g_engine_v0_nomass.py.txt` | 1 | 0.01 MB | the engine before the mass factor, from the first start of round 1, which was stopped; no result uses it |
| `gain/code/ref/va_cell.py` | 1 | 0.00 MB | no file of the first code imports it, and it cannot run there (its modules are in the second code); the second code's copy `phase/code/va_cell.py` is kept |
| first start of round 1: `gain/runs/growth/test.json`, `gain/runs/npp/npp400.job.json`, `npp750.job.json`, `gain/runs/passive_check/passive_check.json`, `phase/runs/old_predecessor/matrix_lin.json` | 5 | 0.02 MB | from the start of round 1 that was cut off; not used (the first code's reports cite `passive_check2`). Kept: `phase/runs/old_predecessor/d1check.json`, because the second code's report cites its row without drift as a check (`phase/REPORT.md`, D1); its row with drift was no check and was made again in the second start (`phase/runs/d1check2.json`) |
| smoke tests of the round-3 driver (`gain/r3/runs/smoke/`) | 4 | 2.31 MB | tests of the driver before the runs, not quoted |
| launch scripts (`gain/code/launch*.ps1`) | 3 | 0.00 MB | scripts for the study's computer; `README.md` gives the commands |
| wave files not needed to repeat a number or a figure without running the model | 10 | 69.84 MB | see the list below |

The wave files left out, and how each is made again:

| file | size | made again by |
|---|---|---|
| `phase/r3/runs/links_R3.npz` | 24.26 MB | `python phase/code/r3_links.py` from the stored `arm_A.json`, `axes_r3.json` and `arm_A_y.npz` (no model run, seconds); needed only to re-run job B (`cfg_B.json` names it relative to the package's top folder) |
| `gain/r2/traces_best.npz` | 1.14 MB | `python gain/code/ha/g2_postan.py e6` from the stored `gain/r2/runs/post/j1.json` (no model run; run from the package's top folder, because `design.json` names its source relative to it); `gain/r2/traces_README.md` describes it |
| `phase/r2/runs/arm_tune_y.npz`, `arm_test_y.npz`, `arm_extra_y.npz`, `arm_f3_y.npz`, `arm_f4_y.npz` | 17.33, 11.82, 3.59, 1.94, 2.10 MB | drain traces of the second code's round-2 jobs; read by no script; re-running the job (`phase/code/r2_grid.py phase/r2/runs/cfg_<name>.json`, 7 to 11 minutes each on a graphics processor) writes them again |
| `phase/runs/d4_nf_traces.npz`, `matrix_td_G1_traces.npz`, `matrix_q5_GI_G0_G1_traces.npz` | 5.30, 1.82, 0.55 MB | traces of round-1 runs of the second code; read by no script; written again by `d4_ha.py`, `matrix_td.py`, `matrix_q5.py` |

Kept wave files: `gain/r3/traces_D1.npz` and `gain/r3/profiles_D1.npz` (figures of the final design),
`phase/r3/runs/arm_A_y.npz` (14.58 MB, read by `r3_links.py`) and `phase/r3/runs/arm_B_y.npz` (7.1 MB, read by `r3_B.py`).

## 5. Corrected and added after the first publication

On 25 December 2026 five documents were corrected: `README.md`, `MODEL.md`, `PROVENANCE.md`, `control/README.md` and this file. `MODEL.md`
had given the number of conditions at the source end as the cause of the differences between the two codes, and `README.md` the
source end. The paper (Section 6.11) now names two main causes that are not independent of each other, the number of conditions and
the place half a grid cell outside the end where the second code sets the density, and smaller ones at both ends of the cell.
`MODEL.md` now says where each code sets its conditions, and `README.md` quotes the corrected Section 9. `MODEL.md`, `README.md`
and `control/README.md` now say that the runs in `control/` with the right number of conditions also move the second code's density
to x = 0 itself.

On the same day the folder `control/ends/` was added (28 files; section 3). It holds the runs of 23 December 2026 on which
Tables B11 and B12, the last three rows of Table B10 and the additions in Sections 6.11 and 8 of the corrected paper rest, and a
script that reads them. The five documents name it. Its files were searched for paths of a computer and names of persons before
they were added; none was found. No code, no job file, no earlier stored result and no log was changed. `MANIFEST.sha256` and
`STORED.sha256` were made again.
