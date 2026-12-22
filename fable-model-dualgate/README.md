# fable-model-dualgate

The cell model behind **The Fable Computer, Part V: A Half Adder of Pumped Graphene-Plasmon Phase Cells Between Two
Gate Layers**: two independent codes of a one-dimensional electron-fluid model of a pumped graphene-plasmon cell, the
job files of every half-adder, programmable-gate and accumulator run of Part V, the stored results of those runs,
the tables read from them, and scripts that recount the paper's numbers from the stored results. The folder
`source_end/` holds the half-adder runs of Section 5.9, with the right number of conditions at the source end.

## Status

- This is a **model**. Nothing in it has been built or measured; every number is an estimate inside the cell model and
  under its assumptions (see *Limits* below).
- It is **not one of the released model chains of Parts I to III** and not Part IV's circuit model. It imports nothing
  from them and **changes no number of those Parts**.
- The files in `ha/`, `va/` and `ref/` are unchanged byte-for-byte copies of the files of the study that produced
  Part V (`CHANGES_FROM_THE_STUDY.md` lists what was left out and why). The study itself, with its other cells and
  questions, is not part of this package.
- `source_end/` was added on 23 December 2026, four days after the rest. It puts another source end into both codes from
  outside; no file of `ha/`, `va/` or `ref/` was changed for it.

## Requirements

- Python 3.11 and numpy: enough for the recount, the tables and the checks of stored results (`recount/`, `tables/`,
  `ha/ha_check.py`, `va/va_tab.py`, `va/va_sum.py`, `va/va_regcmp.py`, `source_end/check_all.py`).
- PyTorch in addition, to run a job (`ha/ha_run.py`, `va/va_circ.py`; in `source_end/` the scripts `run_*`, `cell_first.py`,
  `cell_second.py`, `ends.py`, `ends_test.py`, `front.py` and `links.py`). No graphics processor is needed: every job runs on
  the processor with the physics unchanged; a graphics processor only makes the large batches faster.
- Tested on 19 December 2026 on Windows 11 with Python 3.11.6, numpy 2.4.6, PyTorch 2.6.0+cu124 (scipy 1.17.1 is
  installed but not used). The study's cloud machine ran Python 3.11 with numpy, scipy and PyTorch on the processor;
  their versions were not recorded.

## How the results are stored

In the repository every `.json` file of this package (job files, configurations, calibrations, results and tables, 570
files) is stored gzip-compressed as `.json.gz`: about 24 MB instead of about 66 MB. Part IV's package stores its runs in the
same way. One more reason applies here: the repository's sweep for retired claims (`ledger_sweep.py`) reads every plain
`.json` file as text, and one of its patterns, a group of four digits, occurs by accident in long lists of stored
numbers. The codes and the listings read plain `.json` files, so they are run in a working copy:

    python unpack.py ../../dualgate-work     # a new or empty folder outside the repository
    cd ../../dualgate-work

`unpack.py` (standard library only) copies the package, unpacks every `.json.gz` and checks each unpacked file against
`STORED.sha256`. The unpacked files of `ha/` and `va/` are byte for byte the files of the study. `python unpack.py --check`
checks the package as it is stored, against `MANIFEST.sha256` and `STORED.sha256`, and writes nothing; run in a working copy,
it checks the plain `.json` files against `STORED.sha256`.

## Commands

Every command below was run in a working copy of this package, from its top folder, and gave the result stated.
On another processor or with another version of numpy the last digits of some numbers can differ (in a test with numpy's AVX2
loops switched off, by 5e-16 at most, and no count changed). `recount/check_va_tables.py`, `tables/build_tables.py` and, after
`source_end/check_all.py`, `unpack.py --check` then report it. `python` is Python 3.11. On Linux or macOS write `/` for `\` and `export NAME=value` for `$env:NAME = 'value'`.

**(a) Recount the paper's numbers from the stored results** (numpy only, about 1 s):

    python recount/recount.py                   # every table of the first code, recounted under rules R1 to R8
    python recount/recount.py large             # the large batches only; also: small
    python recount/count_sum_errors_by_input.py # Section 5.6: where the wrong SUM outputs fall
    python recount/compare_tables.py            # recount against the study's own reader ha/ha_tab.py: 2,231 numbers, 0 differences
    python recount/compare_noisefree.py         # noise-free rows run on several machines: largest difference 4.1e-15

`recount/recount.py` is written independently of `ha/ha_tab.py` and shares no code with it. Section 5.6 gives 440
wrong SUM outputs in the five jobs; 437 are a FALSE read as TRUE with equal inputs (326 with (0,0), 111 with (1,1)).

**(b) Run one small stored job again on the processor and compare it with the stored result.** Write the result
outside this folder (`HA_OUT`); `ha_run.py` skips a job whose result already exists in its output folder.

    $env:HA_DEVICE = 'cpu'; $env:HA_OUT = "$HOME\ha_rerun"
    python ha/ha_run.py reg                                            # 59,046 steps, about 90 s
    python ha/ha_check.py $HOME\ha_rerun\reg.json ha/res/reg.json         # stored cloud run (processor): PASS, max |dZ| 8.0e-16
    python ha/ha_check.py $HOME\ha_rerun\reg.json ha/r11_out/reg.json     # stored workstation run (graphics processor): PASS, 1.2e-15

`reg` is the 3-cell, 2-slot check job. The same works for any job of `ha/jobs` (small runs; `ha1_x0.95_f0`, the
half adder at 0.1407 with 17 rows, takes about 17 minutes on one processor core) and of `ha/r11_jobs` (large batches;
set `$env:HA_JOBS = 'ha\r11_jobs'`; these took 6 minutes to 3.3 hours each, see `PROVENANCE.md`). `ha_run.py`
stops after 1,080 s of wall time, saves a checkpoint next to the result and goes on from it when called again; a
second argument sets that limit, for example `python ha/ha_run.py ha1_x0.95_f0 100000`. The agreement is to rounding
(1e-15), not bit for bit, between machines.

For the second code, from `va/` (`cd va`):

    python va_regcmp.py va_circ_CKTEST_resumed.json va_circ_CKTEST_straight.json   # stop-and-resume = straight run: max |dZ| 0
    python ../recount/check_va_tables.py                                          # every stored table of the second code read again: 17 of 17 equal

and a circuit of the second code runs with `python va_circ.py <cfg_va_TAG.json>` after the field `out` of a copy of the
configuration file has been set to a path outside this folder. Run in this way, `cfg_va_CKTEST_straight.json`
(17 rows, 188,861 steps, about 7.5 minutes) agreed with the stored `va_circ_CKTEST_straight.json` to 9e-16
(`python va_regcmp.py <new result> va_circ_CKTEST_straight.json`); the first code's `ha1_x0.95_f0` agreed with the
stored cloud run to 8e-15 and with the stored workstation run to 1.2e-14, with no reading changed.

**(c) Rebuild the tables** (numpy only, a few seconds):

    python tables/build_tables.py          # rebuilds every table and compares it with tables/tables.md and tables.json
    python tables/build_tables.py --write  # writes them again

`tables/tables.md` and `tables/tables.json` hold every table of the first code (rules R1 to R8, read by
`ha/ha_tab.py`) and of the second code (read rule `va/READ_RULE.txt`, summarised by `va/va_sum.py`).
`tables/all_tables.json` holds the tables of the large batches as they were read on 18 December 2026;
`build_tables.py` checks that its rebuild equals them.

**(d) Section 5.9: the source end with the right number of conditions** (numpy only, about half a minute):

    python source_end/check_all.py         # ten listings: the results counted in two ways, Tables B7 to B10, the numbers of Section 5.9

Each listing must print what its stored log holds. `source_end/README.md` gives the result, the commands that run its jobs
again and compare them with the stored results, and what was not done.

**The seal of the blind values.** The second code closed its blind stage at 09:45:31 UTC on 18 December 2026 by saving
`va/STAGE1_VALUES.md` and recording its SHA-256 in its report, before it opened the first code's report. The recorded
value is

    07053d671f43884aa13884eebf56a2cc32f902b427b87482e9b890a0882e24ad

and a reader repeats the check with any one of

    python recount/check_seal.py
    Get-FileHash va\STAGE1_VALUES.md -Algorithm SHA256      # PowerShell
    sha256sum va/STAGE1_VALUES.md                           # Linux

The report in which the value was recorded is the study's and is not part of this package; the value above is copied
from it. The copy in this package matches it.

**Integrity of the package:** `MANIFEST.sha256` lists the SHA-256 of every file as it is stored in the repository, and
`STORED.sha256` that of every unpacked `.json` file, both in the format of `sha256sum` (`sha256sum -c MANIFEST.sha256`
in the package, `sha256sum -c STORED.sha256` in a working copy). `python unpack.py --check` does the same in either
place.

## Which checks can be repeated from this package

| check (Section 4.2 to 4.4, Appendix D) | from this package |
|---|---|
| graphics processor against stored cloud runs, 1e-15 and 6e-15 | yes: `python ha/ha_check.py ha/r11_out/reg.json ha/res/reg.json` (9.9e-16) and the same for `ha1_x0.95_f0` (5.6e-15) |
| noise-free rows on several machines, 5e-15 | yes: `python recount/compare_noisefree.py` (44 pairs; largest 4.1e-15) |
| the same job files run on a processor with the physics unchanged | yes: command (b) |
| the tables were read with the reader and rules R1 to R8 | yes: `python tables/build_tables.py`; independently `python recount/recount.py` and `recount/compare_tables.py` |
| this Part's own count of Section 5.6 | yes: `python recount/count_sum_errors_by_input.py` |
| second code: a run stopped and resumed equals the straight run | yes: `va_regcmp.py` on the two `CKTEST` results (above) |
| second code: its read rule applied to its stored results | yes: `python recount/check_va_tables.py` |
| blind values sealed by a hash | yes: `python recount/check_seal.py` (the value is quoted from the study's report) |
| the first code reproduces its predecessor's regression run bit for bit; the cross-check against the predecessor engine, 3 cells x 3 rows | **no**: the predecessor engine and the cross-check script are not in the package |
| the second code's driver reproduces the earlier gate check bit for bit | **no**: the earlier gate check's stored output is not in the package (the result of that run, `va/va_circ_REG_I1_p0.1407.json`, is) |
| the second code's agent kept to its barriers (blind stage) | **no**: rests on the agent's report and the times in `va/RUNLOG.txt` |
| Section 5.9: with both conditions at all times the changed programs give stored results again, 2e-13 | yes: `python source_end/regression.py` (11 comparisons) |
| Section 5.9: the half-adder results counted in two ways | yes: `python source_end/recount.py`, then `python source_end/count_part5.py` (2,784 numbers, 0 differences); Table B10: `python source_end/ends_count.py` |
| the read rules were fixed before the runs | in part: the times are in `ha/RUNLOG.txt` and `va/READ_RULE.txt`; the file times and the repository's history are not in the package |

## Files

| path | what |
|---|---|
| `README.md`, `MODEL.md` | this file; the model with every equation, value and rule, and where each is in the code |
| `PROVENANCE.md` | for every stored result: job, machine, device, time steps, run time |
| `CHANGES_FROM_THE_STUDY.md` | what was left out of the study's folders, and why (no file was changed) |
| `unpack.py` | makes a working copy with plain `.json` files, or checks the package as stored |
| `MANIFEST.sha256`, `STORED.sha256` | the SHA-256 of every file as stored, and of every unpacked `.json` file |
| `ha/ha_engine.py` | first code: the engine (`Sim`, MacCormack, processor or graphics processor) |
| `ha/ha_run.py` | first code: runs one job file, reads the drain phasors per cell and slot, writes the result |
| `ha/ha_jobs.py` | writes the job files (circuits, depths, noise, links) |
| `ha/ha_tab.py` | the first code's table reader: rules R1 to R8 |
| `ha/ha_check.py` | compares two results of the same job |
| `ha/ha_r11.py` | runs the large batches one after another (as on the workstation) |
| `ha/ha3_job.py`, `ha/ha3_cal.py`, `ha/ha_fa_core.py` | onset and axis of the cells (single-cell runs) |
| `ha/cc_cells.json` | the closed-form cells, among them `2/2/2` and `inf/2/2` (single layer) |
| `ha/RUNLOG.txt` | the first code's run log with the read rules R1 to R8 |
| `ha/cal/` | the calibration (axis, P0) of the 2/2/2 cell on MC99 and MC159 |
| `ha/jobs/`, `ha/res/` | job files and results of the small runs (cloud, processor), with the study's tables `tab_*.json` |
| `ha/r11_jobs/`, `ha/r11_out/` | job files and results of the large batches (workstation) |
| `va/va_c_core.py`, `va/va_h_core.py` | second code: the engine (Richtmyer two-step) |
| `va/va_circ.py`, `va/va_run.py`, `va/va_cw.py`, `va/va_cell.py`, `va/va_mk.py` | second code: circuit driver, checkpointed run, continuous pump (onset), cell, configuration maker |
| `va/va_tab.py`, `va/va_sum.py`, `va/va_regcmp.py` | second code: table reader, summary, comparison of two results |
| `va/TASK.md`, `va/READ_RULE.txt`, `va/STAGE1_VALUES.md`, `va/RUNLOG.txt` | second code: its task, its read rule, its sealed blind values, its run log |
| `va/cfg_va*.json`, `va/va_circ_*.json`, `va/va_circ_*_tab.json`, `va/va_axis_*.json`, `va/va_cw_*.json`, `va/va_item0_cells.json` | second code: configurations, results, tables, read axes, onset run, cells |
| `ref/sbg_ref.py` | closed forms for gated graphene (Part I's Eq. (1)) used by the second code's cell |
| `recount/` | the independent recount and the checks listed above |
| `tables/` | every table as JSON and Markdown, and the script that rebuilds them |
| `figures/` | the Blender scripts of the eleven figures of Part V (`figures/README.md`) |
| `source_end/` | Section 5.9: the half adder in both codes with the right number of conditions at the source end; scripts, results and counts (`source_end/README.md`) |

## Names

- **ha** ("half adder"): the first code and its runs. **va**: the second code and its runs (the study's name for the
  package of the second agent). **ref**: shared reference formulas.
- **r11**: the author's workstation, on which the large batches ran; `r11_jobs` and `r11_out` are its job files and
  results. Results in `ha/res` ran on the study's cloud machine.
- **MC99, MC159**: the first code's grids (MacCormack, 99 or 159 grid cells along a cell, 750 or 1,200 time steps per
  pump period). **RM240, RM360**: the second code's grids (Richtmyer, 240 or 360 grid cells).
- **s2_2_2, 2/2/2**: the dual-stacked cell (hBN 2 nm under the top gate, 2 nm between sheet and S gates, 2 nm between
  S gates and back gate). **sinf_2_2, inf/2/2, single**: the single-layer control (top gate removed).
- Job names: `ha1` half adder, `ha1x` with 12 rows per noise level, `ha1long` 128-slot rows, `ha3_sinf` and
  `dual_sinf` the single layer, `pg` programmable gate, `acc` accumulator, `scan` depth scan; `x0.95` = 0.95 times the
  onset; `f0` every link 10 dB, `f3b` 13 dB on the gate inputs, `f3` the first, unbalanced split; `s64` 64 rows per
  noise level. Second code: `A` half adder, `B` programmable gate, `C` accumulator, `D` single layer, `n0` no noise,
  `th` thermal, `2th` twice thermal, `p0.1407` the absolute depth.
- Code comments name earlier packages of the study by letters (LG, CC, VV, T2, VB, VG, H, D); they are not needed here.

## Who checked what

Every check of the study and of this package was made by an AI agent; no human has repeated them.

- The first code, its runs and the read rules R1 to R8: written and run by an AI agent of the study.
- The second code and its blind re-derivation: written and run by another AI agent of the study, without access to
  the first code's results until it had sealed its own.
- The large batches: run on the author's workstation by an AI agent with the study's scripts unchanged.
- This package (19 December 2026): assembled by an AI agent (Claude Opus 5.5), which copied the files, wrote
  `recount/` independently of the study's readers, ran commands (a) to (c) and the checks above, re-ran `reg` and
  `ha1_x0.95_f0` and the second code's `CKTEST_straight` on a processor, and compared the recount with the
  manuscript.
- A further AI agent (Claude Opus 5.5) ran every command of this README again in a working copy, ran `ha1_x0.95_f0`
  and `CKTEST_straight` again on a processor, and compared the cells of the paper's tables with the stored results,
  the code and the study's reports.
- Before the package entered the repository, one more AI agent (Claude Opus 5.5) checked it as it is stored: it ran
  `python unpack.py --check`, made a working copy with `unpack.py`, ran there the commands of this README except
  `sha256sum` and the re-runs of whole jobs, ran `reg` again on a processor, and compared `ha/`, `va/` and `ref/` with
  the study's files (219 of 219 equal). After its check only this README, `figures/README.md` and one comment in
  `figures/src/F1_carrier.py` were changed, and `MANIFEST.sha256` was made again. An agent on Claude Fable 5.2 had
  begun the same check and was cut off before it reported.
- The session that directed these agents (Claude Fable 5.2) compared every file of `ha/`, `va/` and `ref/` with the
  study's file of the same path (219 of 219 equal), packed the `.json` files, and, in a working copy made by
  `unpack.py`, ran commands (a) and (c), the seal check and the checks of stored results again and re-ran `reg`.
- The figures (`figures/`): made by another AI agent (Claude Opus 5.5) with Blender.
- The folder `source_end/` and the sentences that name it (20, 22 and 23 December 2026): made by another Claude session, which ran on
  Claude Opus 5.5 and from the second day on Claude Opus 5.6. Subagents on both models checked them; `source_end/README.md` says what they
  found. The session compared `ha/`, `va/` and `ref/` with the files published before (219 of 219 equal), made the two lists of
  checksums again, and ran `unpack.py --check`, the recount, the seal check, the check of the figures' numbers and the listings of
  `source_end/` in a fresh working copy.

## Limits, in the paper's words (Part V, Section 8)

"Every result of Sections 2 to 7 holds only inside the cell model and under its assumptions." "None of it has been
tested by a second kind of model or by an experiment." In particular:

- "One cell model, one dimension, for every circuit. No circuit was run at the field level or in any device model
  (design; open)."
- "Ideal ends: the density is imposed at the source (the clamp), and no current leaves the drain." "Both conditions are
  set at all times, which is one too many while fluid flows out of the cell there. Of the circuits of this Part only the
  half adder was run again with the right number (Section 5.9)."
- "A link is a one-way formula with a chosen loss and phase. It reads a drain without loading it, has no back-action,
  and its delay is exact (design)."
- "Every input and every constant line is an ideal wave at the carrier, locked in phase to the pump. The coherent
  reference at the carrier that Part I named as needed is assumed here, not supplied".
- "Fan-out costs nothing in the headline runs (Section 5.7)."
- "From 3/3/3 down the local model is not credible, and the true wave is probably faster, which would lengthen the
  cells and reduce the margins (inferred; by how much was not computed)."
- "Leakage through 2 nm of hBN was not assessed."
- "The thermal size of the clamp noise was set by one rule; on an earlier cell another rule gave a size about three
  times larger, and the study does not settle which applies (open)."
- "The large batches ran in one code. The blind check covered the small runs only (Section 4.3)."
- "The two codes' onsets differ by 6 %. This comes from the codes' grids at the two ends of the cell, most of it from the
  source end, where the second code sets the density half a grid cell outside. With the conditions set at the source end
  itself the onsets differ by at most 2.7 % in Tables B9 and B10, and both codes lose SUMs with thermal noise at 0.85 times
  the first code's onset (in-model, two codes; Section 5.9)."

The labels in brackets are the paper's own (Part V, "Labels").

## Licence

Code: Apache-2.0. Documentation and figures: CC BY 4.0. See `LICENSING.md` at the top of the repository.
