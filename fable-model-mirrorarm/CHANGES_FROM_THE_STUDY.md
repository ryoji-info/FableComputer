# Changes from the study

The package was assembled on 24 and 25 December 2026 by AI agents (Claude Opus 5.6) from the study folder of Part VII (written `<work folder>` below), keeping its layout: `contact/` is the contact test, `model/`, `model2/` and `model3/` are
rounds 1, 2 and 3. This file has one part for each stage of the assembly. In every stage the files were copied and checked by SHA-256 before any change; every line keeps the line ending that it has in the study. No numerical code and no
stored number is changed anywhere: programs differ from the study only in the way they find their folders, row files only in what is left out of them. In the repository the `.json` files are stored gzip-compressed.
The study's eight recounts are called blind here, as in the paper; its Appendix D.4 names the points in which they were not.

## Stage 1: the contact test and round 1

Of the 2,783 files of `contact/` and `model/`, 1,930 are in the package: 1,700 byte for byte, 189 with an absolute path replaced or removed (sections 1.1 and 1.2), 39 row files in a reduced form (section 1.3) and 4 from
which the model name of the graphics card is taken out (section 1.7; two of these also had a path removed). The other 853 are left out by groups (section 1.4). `PROVENANCE.md` and this file were written for the package.

### 1.1 Programs: absolute paths replaced (164 files, 265 lines)

These programs found their data through absolute paths of the study's computer. Each such path is now an expression that starts from the folder of the program itself (`os.path.dirname(os.path.abspath(__file__))`), so the package can lie
anywhere. The packages of Parts V and VI are looked for beside this one (`fable-model-dualgate`, `fable-model-driftgate`, in their plain, unpacked form); the environment variables `DUALGATE` and `DRIFTGATE` give another place. Where a program did
not import `os` before the path was used, `import os; ` now stands in front of its first import, on the same line. Fourteen programs compared the packages of Parts V and VI, or the contact test's folder, with hash lists that are not in this package, to
show that nothing in them was changed; this they cannot do from here, and they are kept as a record: in `contact/` `first2/package_check.py`, `gap/check_package.py`, `recount_first/p1_package_check.py`, `recount_second/check_package.py`,
`ref2/package_check.py`, `review/t13_package.py`, `second2/check_package.py`; in `model/` `first/verify.py`, `gain/s90_packages.py`, `gaincheck/check_packages.py`, `merge/check_packages.py`, `recount_first/check_packages.py`, `recount_second/check_end.py`,
`second/check_end.py` (three of them take the place of the work folder from the environment variable `WORK_FOLDER`).

"lines": changed lines (as many were removed as added); "paths": path expressions in them; "+ os": `import os` was added.

| folder | files (lines; paths) |
|---|---|
| `contact/first/` | `contact_first.py` (1; 1), `rows_first.py` (1; 1), `t2_no_contact.py` (1; 1) |
| `contact/first2/` | `contact_first.py` (1; 1), `package_check.py` (1; 1), `package_seeds.py` (1; 1), `patch_law.py` (3; 2 + os), `rows2_first.py` (1; 1) |
| `contact/gap/` | `analyse.py` (1; 1), `check_package.py` (1; 2), `gap_third.py` (1; 1), `regress.py` (1; 1), `section8_read.py` (1; 1), `test_first.py` (1; 1) |
| `contact/merge/` | `merge.py` (1; 1) |
| `contact/recount_first/` | `c1_compare.py` (2; 2), `c2_exact.py` (2; 2), `c3_slots_and_frozen.py` (2; 2), `c4_report_tables.py` (2; 2), `c6_few_wrong.py` (1; 1), `m1_recount.py` (3; 3), `m2_plain_python.py` (2; 2), `p1_package_check.py` (4; 4), `r1_check_rows.py` (1; 1), `r2_contact_used.py` (1; 1), `r3_noise_used.py` (1; 1), `r5_second_code_seeds.py` (1; 1), `t1_common.py` (1; 1), `t1_reader_on_part6.py` (1; 1), `t3_two_ways.py` (1; 1) |
| `contact/recount_second/` | `check_package.py` (1; 2), `check_rows.py` (1; 1), `test_against_part6.py` (1; 1) |
| `contact/ref/` | `held_check.py` (1; 1), `lin_passive.py` (4; 3 + os), `third_regress.py` (1; 1) |
| `contact/ref2/` | `clock_noise2.py` (1; 1), `clock_noise2_sum.py` (1; 1), `copies_check_noise.py` (1; 1), `held2_tables.py` (1; 1), `package_check.py` (2; 2), `predictions.py` (1; 1), `predictions_test.py` (1; 1), `r3_drift.py` (1; 1) |
| `contact/review/` | `t10_graph_logic.py` (1; 1), `t13_package.py` (1; 2), `t14_sizes.py` (1; 1), `t1_waves.py` (1; 1), `t2_noise_seeds.py` (2; 2), `t3_same_noise.py` (1; 1), `t4_reading.py` (1; 1), `t5_stored_rows.py` (1; 2), `t6_exact_waves.py` (1; 1), `t7_drivers_short.py` (1; 1), `t9_totals.py` (2; 1 + os) |
| `contact/second/` | `contact_second.py` (1; 1), `drive_rows.py` (1; 1), `t1_read.py` (1; 1), `t2_read.py` (1; 1) |
| `contact/second2/` | `check_package.py` (1; 1), `compare_part6.py` (1; 1), `contact_second.py` (1; 1), `drive2.py` (1; 1) |
| `model/first/` | `analysis.py` (1; 1), `cellmodel.py` (2; 2), `contact_first.py` (1; 1), `make_card2.py` (1; 1), `t1_held_again.py` (1; 1), `t2345.py` (1; 1), `t_second.py` (2; 2), `verify.py` (1; 2) |
| `model/first/second_sitting_checks/` | `why_grid.py` (1; 1) |
| `model/gain/` | `d0_free.py` (1; 1), `d0_known.py` (1; 1), `s90_packages.py` (2; 3) |
| `model/gaincheck/` | `c1_noise.py` (2; 1 + os), `c3_scan.py` (2; 1 + os), `c3_scan_read.py` (2; 1 + os), `check_packages.py` (2; 3), `es2d.py` (2; 1 + os), `fd2d.py` (2; 1 + os), `mkstart2.py` (1; 1), `mkstart3.py` (2; 1 + os), `mkstart4.py` (2; 1 + os), `next_cells.py` (2; 1 + os), `next_cells2.py` (2; 1 + os), `speeds.py` (3; 2 + os), `speeds_geo.py` (3; 2 + os), `t5_coarse10.py` (2; 1 + os), `t6_grid.py` (2; 1 + os), `w_load.py` (2; 1 + os) |
| `model/merge/` | `check_packages.py` (1; 1), `merge.py` (1; 1) |
| `model/mirror/` | `c4_count_fine.py` (1; 1), `cellnoise.py` (2; 1 + os), `chk_factor.py` (3; 2 + os), `d200.py` (3; 2 + os), `dbg_q.py` (1; 1), `fdt_again.py` (3; 2 + os), `lin.py` (1; 1), `mk_nr.py` (2; 1 + os), `mk_nr3.py` (2; 1 + os), `mk_nrF.py` (2; 1 + os), `mk_q3.py` (2; 1 + os), `mk_seq3.py` (2; 1 + os), `mk_seq4.py` (2; 1 + os), `mk_seq5.py` (2; 1 + os), `near3.py` (1; 1), `noise_on.py` (3; 2 + os), `t0_known.py` (2; 1 + os), `t5_steps.py` (1; 1), `t6_grid.py` (1; 1), `t8_dlaw_ref.py` (3; 2 + os), `t9_look.py` (2; 1 + os) |
| `model/physics/` | `p1_arm.py` (1; 1), `p1_edges.py` (2; 1 + os), `p1_strong.py` (2; 2), `p1_tests.py` (2; 1 + os), `p3_contact_diag.py` (2; 1 + os), `p3_pump.py` (1; 1), `p3_pump2.py` (1; 1) |
| `model/recount_first/` | `check_driver_report.py` (3; 2 + os), `check_driver_summary.py` (2; 2 + os), `check_packages.py` (3; 6), `check_rows.py` (5; 5), `compare_grids.py` (1; 1), `compare_own.py` (3; 4), `compare_with_driver.py` (3; 2 + os), `compare_wrong_slots.py` (2; 2 + os), `explain_differences.py` (2; 1 + os), `final_check.py` (1; 2), `make_table.py` (3; 2 + os), `noise_check.py` (6; 5 + os), `noise_unique.py` (1; 1), `own_against_rows_F.py` (2; 1 + os), `own_rest.py` (2; 1 + os), `proof_contact_form.py` (5; 4 + os), `proof_same_history.py` (2; 1 + os), `read_own_noise.py` (1; 1), `recount_main.py` (2; 2), `recount_main_version1.py` (2; 2), `small_checks.py` (2; 1 + os), `survey.py` (1; 1), `test_reader.py` (2; 1 + os) |
| `model/recount_second/` | `check_end.py` (1; 1), `compare.py` (1; 1), `compare_details.py` (1; 1), `rowsio.py` (1; 1), `test_against_part6.py` (1; 1) |
| `model/second/` | `bridge.py` (1; 1), `cell2.py` (1; 1), `check_end.py` (1; 1), `compare_C.py` (1; 1), `driveb.py` (1; 1), `held_more.py` (1; 1), `kwide.py` (2; 1 + os), `lin_port.py` (2; 2), `restC.py` (1; 1), `stage1.py` (3; 3), `stage1b.py` (3; 3), `t0_quick.py` (1; 1), `t5_mirror960.py` (1; 1), `t5m960_cpu.py` (1; 1), `t_kwall.py` (1; 1) |

### 1.2 Reports, notes, logs and data: the path prefix removed (25 files, 42 lines)

In these files the prefix `<work folder>` was cut off, so that a path reads from the package's top folder (`contact\second2\result_second.json`). Other folders of the work folder read `..\`, the Python program of the computer `python`, its scratch
folder `<scratch folder>`. In the two `.json` files only the two path strings differ. Because of this change the SHA-256 of these files differs from the values that a report or a hash list of the study may give for them. In two of the reports one more line is changed (section 1.7).

| file | lines changed (removed / added) |
|---|---|
| `contact/PLAN.md` | 1 / 1 |
| `contact/first2/REPORT.md` | 1 / 1 |
| `contact/gap/REPORT.md` | 1 / 1 |
| `contact/physics/REPORT.md` | 1 / 1 |
| `contact/physics/sources.md` | 3 / 3 |
| `contact/recount_first/c2_exact.log` | 1 / 1 |
| `contact/recount_second/compare.log` | 1 / 1 |
| `contact/recount_second/compare_result_second.json` | 1 / 1 |
| `contact/ref2/REPORT.md` | 1 / 1 |
| `contact/second/logs/t8_driver_tiny.log` | 2 / 2 |
| `contact/second/rows_tiny/read.json` | 1 / 1 |
| `contact/second2/REPORT.md` | 1 / 1 |
| `contact/second2/logs/eig2.log` | 3 / 3 |
| `model/PLAN.md` | 1 / 1 |
| `model/gaincheck/t2_b9_a.log` | 3 / 3 |
| `model/gaincheck/t2_b9_b.log` | 3 / 3 |
| `model/physics/p3_contact_high.out` | 3 / 3 |
| `model/recount_first/check_packages.log` | 3 / 3 |
| `model/recount_first/final_check.log` | 3 / 3 |
| `model/recount_first/own_rest_noise.log` | 3 / 3 |
| `model/recount_first/recount_main.log` | 1 / 1 |
| `model/recount_first/recount_main_version1.log` | 1 / 1 |
| `model/recount_second/REPORT.md` | 1 / 1 |
| `model/second/REPORT.md` | 1 / 1 |
| `model/second/logs/driveb_before_1931.py.txt` | 1 / 1 |

### 1.3 Row files in a reduced form (39 files: 11.0 MB compressed instead of 47.7 MB)

A reduced row file keeps the description of every row (set, kind, arm, pair, clock, noise scale, seed, levels or bits, width, lost or not, largest speed, lowest density) and the arrays that the blind recounts need, with every digit unchanged.
An array that no row needs is left out; a single value that is not kept is `null`, so that every place keeps its index. **In these files `null` at a read end that is not kept does not mean a failed row.** Each file says at its top, under
`reduced_for_the_package`, what was done.

| files | kept in every row without noise | kept in the tuning rows with noise | kept in the test rows | left out |
|---|---|---|---|---|
| `contact/second2/rows/` `tune_*`, `test_*`, `less_*` (11) | everything | everything but `umax_slot` | the output `Z` at the read ends 38.864 and 42.864 (every set was frozen at one of them), all scalars | `umax_slot`; `Z` of the test rows at 46.864, 50.864 and 54.864 |
| `model/first/rows2/` `tune_*`, `test_*`, `half_*` of the seven sets QB0, QB150, QV150, M50, M220, MC1, MC2 (16) | the output `Zre`, `Zim`, both ends `Zright`, `Zleft`, Part VI's read `Y` | output and both ends at all five read ends | output and both ends at the frozen read end of the set | `Yright`, `Yleft`; `Y` of the rows with noise; the other read ends of the test rows |
| `model/second/rows/` `tune_*`, `test_*`, `less_*` (12) | everything | the output `Z` and both ends `Z_ends` at all five read ends, all scalars | the same at the frozen read end of the set | the same rows read in four other ways (`Z_plan_y`, `Z_wave`, `Z_part6`, `Z_cell`), `umax_slots`, `umax_40fs_slots`; the other read ends of the test rows |

The rows of the contact test's first code (`contact/first2/rows/`) are whole. The lanes' own readers of the contact test (`contact/first2/rows2_first.py result`, `contact/second2/drive2.py read`) work on the package's rows and give the stored
results. Those of round 1 (`model/first/rows2.py result`, `model/second/driveb.py read`) also want rows and arrays that are not here, and stop with an error; for round 1 use the programs of the two recounts. What cannot be made again from the reduced files:
the same rows read in other ways (`model/second/driveb.py`) and with Part VI's read (`model/first/rows2.py`, `model/recount_first/recount_main.py`); the results are stored (`result_second.json`, `result2_first.json`, `recount_first.json`).

| file | rows | study, compressed | package, compressed |
|---|---|---|---|
| `contact/second2/rows/less_01.json` | 426 | 0.77 MB | 0.28 MB |
| `contact/second2/rows/less_02.json` | 427 | 0.77 MB | 0.28 MB |
| `contact/second2/rows/less_03.json` | 427 | 0.77 MB | 0.28 MB |
| `contact/second2/rows/test_01.json` | 554 | 1.00 MB | 0.39 MB |
| `contact/second2/rows/test_02.json` | 555 | 1.00 MB | 0.38 MB |
| `contact/second2/rows/test_03.json` | 555 | 1.01 MB | 0.38 MB |
| `contact/second2/rows/test_04.json` | 554 | 1.00 MB | 0.38 MB |
| `contact/second2/rows/test_05.json` | 555 | 1.01 MB | 0.38 MB |
| `contact/second2/rows/test_06.json` | 555 | 1.01 MB | 0.38 MB |
| `contact/second2/rows/tune_01.json` | 567 | 1.01 MB | 0.93 MB |
| `contact/second2/rows/tune_02.json` | 567 | 1.02 MB | 0.93 MB |
| `model/first/rows2/half_QB150.json` | 128 | 0.40 MB | 47 kB |
| `model/first/rows2/half_QV150.json` | 128 | 0.40 MB | 46 kB |
| `model/first/rows2/test_M220.json` | 256 | 2.38 MB | 0.26 MB |
| `model/first/rows2/test_M50.json` | 256 | 2.39 MB | 0.26 MB |
| `model/first/rows2/test_MC1.json` | 256 | 1.30 MB | 0.15 MB |
| `model/first/rows2/test_MC2.json` | 256 | 2.35 MB | 0.25 MB |
| `model/first/rows2/test_QB0.json` | 256 | 0.80 MB | 0.09 MB |
| `model/first/rows2/test_QB150.json` | 256 | 0.81 MB | 0.09 MB |
| `model/first/rows2/test_QV150.json` | 256 | 0.81 MB | 0.09 MB |
| `model/first/rows2/tune_M220.json` | 90 | 0.84 MB | 0.43 MB |
| `model/first/rows2/tune_M50.json` | 90 | 0.84 MB | 0.44 MB |
| `model/first/rows2/tune_MC1.json` | 90 | 0.84 MB | 0.43 MB |
| `model/first/rows2/tune_MC2.json` | 90 | 0.83 MB | 0.43 MB |
| `model/first/rows2/tune_QB0.json` | 18 | 0.06 MB | 34 kB |
| `model/first/rows2/tune_QB150.json` | 18 | 0.06 MB | 33 kB |
| `model/first/rows2/tune_QV150.json` | 18 | 0.06 MB | 33 kB |
| `model/second/rows/less_01.json` | 256 | 1.46 MB | 0.07 MB |
| `model/second/rows/less_02.json` | 256 | 1.46 MB | 0.07 MB |
| `model/second/rows/test_01.json` | 512 | 3.74 MB | 0.37 MB |
| `model/second/rows/test_02.json` | 384 | 2.22 MB | 0.11 MB |
| `model/second/rows/test_03.json` | 384 | 2.12 MB | 0.11 MB |
| `model/second/rows/test_04_MC2.json` | 256 | 2.08 MB | 0.20 MB |
| `model/second/rows/test_05.json` | 384 | 2.22 MB | 0.11 MB |
| `model/second/rows/test_06.json` | 384 | 2.18 MB | 0.11 MB |
| `model/second/rows/test_07.json` | 256 | 1.10 MB | 0.11 MB |
| `model/second/rows/tune_01.json` | 288 | 2.06 MB | 0.88 MB |
| `model/second/rows/tune_02_MC2.json` | 90 | 0.75 MB | 0.36 MB |
| `model/second/rows/tune_03.json` | 90 | 0.75 MB | 0.36 MB |

### 1.4 What is left out (853 files, 4541 MB), by groups

| group | files | size | reason | how it is made again |
|---|---|---|---|---|
| Wave files and raw records in `.npz` form | 62 | 4355.60 MB | size; the results that the reports take from them are stored in the `.json` files and logs of the same folder | see the table below |
| Round 1, first code: rows of the checks on finer grids and with smaller time steps, rows at the other admissible clocks, rows of the extra sets with the pressure kept at the source end (sets with `p`) | 45 | 129.66 MB | size; no table of the paper counts them; their results are in `model/first/result2_first.json` and `model/recount_first/recount_first.json` | in `model/first/`: `rows2.py run step\|same\|own\|fine\|more [set ...]` and `rows2.py run tune\|test\|half QB0p QB150p QV150p`; graphics processor, 1899 s of computing in all here |
| Round 1, first code: rows made before the plan's added part of 23 December, 18:05 | 24 | 19.54 MB | they do not count; replaced by `rows2/` | `model/first/rows_first.py run tune`, `choose`, `run test`, `run half`; graphics processor, 37 s, 123 s and 43 s here |
| Round 1, second code: rows of the set MC1 that ran with a wrong stiffness | 7 | 13.45 MB | thrown away by the lane itself (`model/second/REPORT.md`, section 10); the right rows are in the package | not made again: the fault is corrected in the program |
| Every design that the searches of the design program tried | 9 | 8.48 MB | size; the best designs are in `seq_*.json` and `design_choice.json` | `model/mirror/opt.py <tag> <settings>` with the settings in `cfg_*.json`; processor, up to 16 min each here |
| Raw time records of three failed held states and one raw row file of a grid check | 4 | 7.16 MB | size; results in `contact/first/REPORT.md`, section T7, and `model/second/gridcheck_read.json` | `contact/first/t7_failures.py density\|published\|wave`, processor, 128 to 229 s each here; `model/second/gridcheck.py run`, graphics processor, about 290 s here |
| A table of plain arithmetic of the gain study | 1 | 1.94 MB | made again byte for byte on 24 December from the program | `model/gain/s15_couple.py`; processor, 46 s here |
| Files that a report, a note or their own name marks as not used, invalid, stopped, a draft or a first try | 53 | 1.01 MB | not used by the study | - |
| Earlier versions of a report, a program or a result | 11 | 1.45 MB | replaced by the lane; the last version is in the package | - |
| Pieces of text from which reports were put together, and the programs that put them together | 77 | 0.57 MB | the finished reports are in the package | - |
| One-time programs that edited a report or made one program out of another | 67 | 0.20 MB | the finished files are in the package | - |
| Small programs to look at stored files | 45 | 0.11 MB | they made no stored result | - |
| Word lists over the text of Part VI and the programs that made them | 4 | 0.06 MB | they need Part VI's manuscript file, which is not in a package | - |
| A dry run of a driver | 4 | 13 kB | not a result | `model/second/t_dry.py` |
| Hash lists of the packages of Parts V and VI and of the contact test | 4 | 0.25 MB | made only to show that these folders were not changed | - |
| State files and the first version of the lock of the graphics processor | 3 | 3 kB | `contact/common/with_gpu.py` and `model/common/with_gpu.py` are in the package | - |
| A start script and its record | 2 | 1 kB | they belong to one computer | - |
| Logs, and tables in the folders `logs/` | 362 | 0.97 MB | no report names them; most are run logs that hold only times | printed again by the program of the same name |
| Logs that repeat a result file | 67 | 0.24 MB | every number in them stands in the `.json` file of the same name, which is in the package (compared number by number) | printed again by the program of the same name |
| Empty files | 2 | 0 | nothing in them | - |

The wave files (`.npz`) one by one:

| files | number | size | what they hold | program and command | device | time here |
|---|---|---|---|---|---|---|
| `contact/ref2/`: `clock_noise2_source.npz`, `clock_noise2_thermal.npz` | 2 | 0.68 MB | every phasor of the third program's noise runs with the clock on | `contact/ref2/clock_noise2.py thermal 16 25`, `clock_noise2.py source 16` | processor | 1,312 s and 1,381 s |
| `contact/review/`: `t3_first.npz`, `t3_second.npz` | 2 | 8.63 MB | the reviewer's runs of both codes with one and the same noise | `contact/review/t3_same_noise.py first`, `second` | processor | 245 s and 396 s |
| `contact/second/raw/`: `rest_traces.npz` | 1 | 17.49 MB | noise at rest, time records | `contact/second/runs.py rest` | graphics processor | 428 s |
| `contact/second/raw/`: `t7_cpu.npz`, `t7_gpu.npz` | 2 | 1.76 MB | test of the graphics processor against the processor | `contact/second/t7_gpu.py cpu`, `t7_gpu.py gpu` | both | graphics processor 117 s; processor not recorded |
| `model/first/`: `t6_mirror_17.npz`, `t6_mirror_2.npz`, `t6_quarter_17.npz`, `t6_quarter_2.npz`, `t6b_mirror.npz`, `t6b_mirror_17.npz`, `t6b_mirror_nint2.npz`, `t6b_quarter.npz`, `t6b_quarter_17.npz`, `t6b_quarter_nint2.npz`, `t6c_designs.npz` | 11 | 0.24 MB | test rows on the processor, compared with the graphics processor | `model/first/t6_card_against_processor.py cpu <kind> <slots>`, `t6b_card_against_processor.py cpu <case>`, `t6c_designs.py cpu` | processor | 79 to 1,074 s each |
| `model/gain/`: `t2_modal.npz` | 1 | 8 kB | output of the first form of a second solver, which the lane replaced | not made again | - | - |
| `model/mirror/`: `nr_3.npz`, `nr_FC.npz`, `nr_FM.npz`, `nr_test.npz` | 4 | 0.20 MB | design program: rows with noise for the later checks (`nr_3`, `nr_FC`, `nr_FM`) and a small test (`nr_test`); the six files that `predict3.py` reads are in the package | `model/mirror/noisy4.py` or `noisy6.py <in.json> <out stem> 100 <seed> float32`; `noisy2.py` for `nr_test` | processor | 453 s, 827 s, 648 s; `nr_test` not recorded |
| `model/recount_first/`: `own_MC_230.npz`, `own_MC_460.npz`, `own_M_198.npz`, `own_noise_M220_n1.npz`, `own_noise_M220_n2.npz`, `own_noise_M50_n1.npz`, `own_noise_MC1_n1.npz`, `own_noise_MC1_n2.npz`, `own_noise_MC2_n1.npz` | 9 | 0.36 MB | rows of the recount's own program | `model/recount_first/own_runs.py <M or MC> <cells> <steps> <out>`, `own_noise.py` (arguments in its head) | processor | not recorded; stored between 20:35 and 21:08 |
| `model/second/raw/`: `t12_quarter.npz`, `t1_pressure.npz`, `t3_mirror.npz`, `t4_charge.npz`, `t5_mirror.npz`, `t5_pressure.npz`, `t5_quarter.npz` | 7 | 1262.68 MB | second code, tests of the first sitting: held states, charge, thermal noise at rest | `model/second/stage1.py run a`, `run b`, `run c` | graphics processor | stored between 17:06 and 17:19 |
| `model/second/raw/`: `t6_full_mirror2_cpu.npz`, `t6_full_mirror_cpu.npz`, `t6_full_quarter_cpu.npz`, `t6_short_mirror2_cpu.npz`, `t6_short_mirror_cpu.npz`, `t6_short_quarter_cpu.npz`<br>`model/second/raw2/`: `t6b_mirror2_cpu.npz`, `t6b_mirror_cpu.npz`, `t6b_quarter_cpu.npz`, `t6b_quarter_p_cpu.npz`, `t6c_cpu.npz` | 11 | 19.92 MB | second code, test rows on the processor, compared with the graphics processor | `model/second/t6_devices.py cpu <end> <tag> <batch>`, `t6b.py cpu <end> <batch>`, `t6c.py cpu` | processor | 131 to 400 s each |
| `model/second/raw2/`: `t12.npz`, `t3.npz`, `t4.npz` | 3 | 76.94 MB | second code, tests of the second sitting: held states, charge | `model/second/stage1b.py run held` | graphics processor | 18 s |
| `model/second/raw2/`: `t5f_density.npz`, `t5f_pressure.npz`, `t5m.npz`, `t5m960_cpu.npz`, `t5q_density.npz`, `t5q_pressure.npz` | 6 | 2673.50 MB | second code, thermal noise at rest, time records of all ends | `model/second/stage1b.py run noise240`, `run noise480`; `t5m960_cpu.py run 10` for `t5m960_cpu.npz` | graphics processor; `t5m960_cpu` on the processor | 401 s, 624 s; 2,421 s |
| `model/second/raw2/`: `restC_MC1.npz`, `restC_MC1_oldK.npz`, `restC_MC2.npz` | 3 | 293.21 MB | second code, noise at rest of the designs MC1 and MC2 (`restC_MC1_oldK` with the wrong stiffness) | `model/second/restC.py run` | graphics processor | not recorded |

File names of the other groups (the logs by folder and number only):

- Rows of the checks, the other clocks and the extra sets of round 1, first code: `model/first/rows2/`: `fine_M220.json`, `fine_M50.json`, `fine_MC1.json`, `fine_MC2.json`, `fine_QB0.json`, `fine_QB0p.json`, `fine_QB150.json`, `fine_QV150.json`, `half_QB150p.json`, `half_QV150p.json`, `more_M220.json`, `more_M50.json`, `more_MC1.json`, `more_MC2.json`, `own_M220.json`, `own_M50.json`, `own_MC1.json`, `own_MC2.json`, `own_QB0.json`, `own_QB0p.json`, `own_QB150.json`, `own_QB150p.json`, `own_QV150.json`, `own_QV150p.json`, `same_M220.json`, `same_M50.json`, `same_MC1.json`, `same_MC2.json`, `same_QB0.json`, `same_QB0p.json`, `same_QB150.json`, `same_QB150p.json`, `same_QV150.json`, `same_QV150p.json`, `step_M220.json`, `step_M50.json`, `step_QB0.json`, `step_QB150.json`, `step_QV150.json`, `test_QB0p.json`, `test_QB150p.json`, `test_QV150p.json`, `tune_QB0p.json`, `tune_QB150p.json`, `tune_QV150p.json`.
- Round 1, first code: rows made before the plan's added part of 23 December, 18:05: `model/first/rows/`: `half_QB150.json`, `half_QB150p.json`, `half_QV150.json`, `half_QV150p.json`, `test_M220.json`, `test_M50.json`, `test_QB0.json`, `test_QB0p.json`, `test_QB150.json`, `test_QB150p.json`, `test_QV150.json`, `test_QV150p.json`, `tune_M220.json`, `tune_M50.json`, `tune_QB0.json`, `tune_QB0p.json`, `tune_QB150.json`, `tune_QB150p.json`, `tune_QV150.json`, `tune_QV150p.json`; `model/first/rows_extra/`: `grid2_M220.json`, `grid2_M50.json`, `grid2_QB0.json`, `grid2_QB150.json`.
- Round 1, second code: rows of the set MC1 that ran with a wrong stiffness: `model/second/rows_wrong_K/`: `choice_MC1.json`, `test_04.job.json`, `test_04.json`, `test_04.log`, `tune_02.job.json`, `tune_02.json`, `tune_02.log`.
- Every design that the searches of the design program tried: `model/mirror/`: `opt_c220_a.jsonl`, `opt_c220_s1.jsonl`, `opt_c220_s2.jsonl`, `opt_c220_s4.jsonl`, `opt_c220_s5.jsonl`, `opt_none_a.jsonl`, `opt_none_b.jsonl`, `opt_r1.jsonl`, `opt_w1.jsonl`.
- Raw time records of three failed held states and one raw row file of a grid check: `contact/first/`: `t7_density_99.json`, `t7_published_99.json`, `t7_wave_99.json`; `model/second/raw2/`: `gridcheck.json`.
- A table of plain arithmetic of the gain study: `model/gain/`: `s15_couple.json`.
- Files marked as not used: `contact/first2/`: `draft.py`, `draft_report.md`, `draft_result.json`; `contact/gap/`: `small_second_60.json`; `contact/ref/`: `clock_noise_thermal.json`, `clock_noise_thermal.log`, `clock_noise_thermal_pressure.json`, `clock_noise_thermal_pressure.log`; `model/gain/`: `invalid_d2_onset_m3.json`, `invalid_wrongnames_search3_w2_085.json`, `invalid_wrongnames_search3_w2_085.log`, `modalmap.py`, `modalmap_0.85_1.json`, `s19_noise.py`, `s19_noise_222.log`, `s19_noise_222_R20_p0.14_m3.json`, `stopped_gen10_s87_r1_085.json`, `stopped_gen10_s87_r1_085.log`, `stopped_gen10_s87_r2_085.json`, `stopped_gen10_s87_r2_085.log`, `stopped_gen20_search3_x3_085.json`, `stopped_gen20_search3_x3_085.log`, `stopped_gen2_s82_T_085.json`, `stopped_gen2_s82_T_085.log`, `stopped_gen2_s87_r4_085.json`, `stopped_gen2_s87_r4_085.log`, `stopped_s100_free.log`, `stopped_s100_ring.log`, `stopped_s100_smoothK_free.json`, `stopped_s82_T25_085.json`, `stopped_s82_T25_085.log`, `stopped_s87_r3_085.json`, `stopped_s87_r3_085.log`; `model/gaincheck/`: `failed_noise_wire.log`, `stopped_search_c2_B.json`, `stopped_search_c2_T.json`, `stopped_search_c2_T.log`, `stopped_search_c3_1a.json`, `stopped_search_c3_1a.log`; `model/mirror/`: `mk_nrt.py`, `nr_test.json`, `nr_test_in.json`, `pred_try1.json`, `pred_try2.json`, `pred_try3.json`, `pred_try4.json`, `pred_try5.json`, `pred_try6.json`, `sw.py`, `sw_1_in.json`; `model/second/`: `lin_port_oldK.json`, `restC_lin_oldK.json`, `restC_oldK.json`.
- Earlier versions of a report, a program or a result: `contact/ref/`: `held_ref_first100.json`; `model/first/`: `result2_interim.log`; `model/gain/`: `REPORT_2226_before_last_edit.md`, `REPORT_2354_before_edit24.md`, `make_gain_json_2030.py`, `make_gain_json_2303.py`; `model/mirror/`: `predict2.py`, `rep_1_old.md`, `rep_2_old.md`, `rep_5_old.md`; `model/second/logs/`: `result_before_split.json`.
- Pieces of reports: `contact/first/`: `make_report.py`, `report_text.md`; `contact/first2/`: `make_report2.py`, `report_end.md`, `report_findings.md`, `report_static.md`, `report_text2.md`, `report_values.json`, `report_values.py`, `report_words.json`; `contact/gap/`: `make_report.py`, `report_body.md`; `contact/recount_first/`: `w1_report.py`; `contact/recount_second/`: `make_report.py`, `report_text.md`; `contact/ref/`: `REPORT_src.md`, `all_done.txt`, `report_build.py`, `report_parts.json`, `report_parts.py`, `report_tables.py`, `report_words.json`, `report_words.py`; `contact/ref2/`: `report_parts.json`, `report_parts.py`, `report_tables.json`, `report_tables.py`, `report_text.md`, `report_words.py`; `contact/second/`: `make_report.py`, `report_template.md`; `contact/second2/`: `make_report.py`, `report_text.md`, `text_tests.md`; `model/first/`: `make_report.py`, `report_text.md`, `report_words.md`; `model/gain/`: `files_table.md`; `model/mirror/`: `build_report.py`, `mk_rep6.py`, `rep_1.md`, `rep_2.md`, `rep_3.md`, `rep_4a.md`, `rep_4b.md`, `rep_4c.md`, `rep_5.md`, `rep_6.md`; `model/recount_first/`: `build_report.py`, `report_words.md`; `model/recount_second/`: `build_report.py`, `report_parts.md`, `report_text.md`; `model/second/`: `add_note.py`, `make_report.py`; `model/second/notes_parts/`: `note_1925.txt`, `note_1942.txt`, `note_1953.txt`, `note_1959.txt`, `note_2004.txt`, `note_2006.txt`, `note_2010.txt`; `model/second/report_text/`: `01_head.md`, `02_sets.md`, `03_built.md`, `04_tests.md`, `05_held.md`, `06_tuning.md`, `07_test.md`, `08_failed.md`, `09_reads.md`, `10_designs.md`, `11_grid.md`, `12_times.md`, `13_files.md`, `14_end.md`, `15_not_done.md`.
- One-time programs: `contact/ref2/`: `report_edit_once.py`, `report_edit_twice.py`; `model/gain/`: `s80_patch.py`, `s82_edit.py`, `s82_edit2.py`, `s94_edit.py`, `s94_pairs1.py`, `s94_pairs10.py`, `s94_pairs11.py`, `s94_pairs12.py`, `s94_pairs13.py`, `s94_pairs14.py`, `s94_pairs15.py`, `s94_pairs16.py`, `s94_pairs17.py`, `s94_pairs18.py`, `s94_pairs19.py`, `s94_pairs2.py`, `s94_pairs20.py`, `s94_pairs21.py`, `s94_pairs22.py`, `s94_pairs23.py`, `s94_pairs24.py`, `s94_pairs25.py`, `s94_pairs26.py`, `s94_pairs27.py`, `s94_pairs28.py`, `s94_pairs29.py`, `s94_pairs3.py`, `s94_pairs30.py`, `s94_pairs31.py`, `s94_pairs4.py`, `s94_pairs5.py`, `s94_pairs6.py`, `s94_pairs7.py`, `s94_pairs8.py`, `s94_pairs9.py`, `s95_json_edit.py`, `s96_json_edit2.py`, `s98_json_edit3.py`; `model/gaincheck/`: `hash_files.py`, `mk_search2.py`; `model/mirror/`: `fix1.py`, `fix10.py`, `fix11.py`, `fix12.py`, `fix13.py`, `fix14.py`, `fix15.py`, `fix16.py`, `fix17.py`, `fix2.py`, `fix3.py`, `fix4.py`, `fix5.py`, `fix6.py`, `fix7.py`, `fix8.py`, `fix9.py`, `mk_dbg4.py`, `mk_lg2.py`, `mk_mir4.py`, `mk_mir5.py`, `mk_mir6.py`, `mk_p3.py`, `mk_run3.py`; `model/second/`: `patch_k.py`.
- Small programs to look at stored files: `contact/first2/`: `peek.py`, `peek_tests.py`, `reread_try.py`; `contact/gap/`: `look_growth.py`, `look_matrix.py`, `look_stored.py`, `show.py`; `contact/physics/tools/`: `pdftext.py`; `contact/recount_first/`: `s0_look.py`, `s1_look_package.py`, `s2_look_held.py`, `s3_look_driver.log`, `s3_look_driver.py`; `contact/recount_second/`: `look.py`; `contact/second2/logs/`: `after_tuning.md`, `partial_after_tune_01.md`, `peek_final.log`; `contact/second2/`: `peek.py`; `model/gain/`: `s14_show.py`, `s74_shapes.py`, `s82_debug.py`, `s82_try.py`, `s91_keys.py`, `t0_time.py`; `model/gaincheck/`: `look_U.py`; `model/mirror/`: `cnt.py`, `g6.py`, `look_F.py`, `look_dead.py`, `look_dead_Q.py`, `look_dead_Q2.py`, `look_drift.py`, `look_pred.py`, `print_s.py`, `prof.py`, `show_s2.py`, `top.py`; `model/recount_first/`: `driver_result_structure.log`, `look_layout.py`; `model/recount_second/`: `look_layout.py`, `look_states.py`; `model/second/logs/`: `look_choice.py`, `look_fdt.py`, `look_schema.py`, `look_speed.py`.
- Word lists over the text of Part VI and the programs that made them: `contact/gap/`: `check_quotes.py`, `places.py`, `places_codes.txt`, `places_part6.txt`.
- A dry run of a driver: `model/second/logs/`: `t_dry.log`; `model/second/raw2/`: `dry_held.job.json`, `dry_held.json`; `model/second/`: `t_dry.py`.
- Hash lists of the packages of Parts V and VI and of the contact test: `contact/common/`: `package_before.sha256`; `model/common/`: `contact_before.sha256`, `part5_package_before.sha256`, `part6_package_before.sha256`.
- State files and the first version of the lock of the graphics processor: `contact/common/`: `gpu.last`, `with_gpu_v1.py`; `model/common/`: `gpu.last`.
- A start script and its record: `model/mirror/`: `queue.log`, `queue.ps1`.
- Logs, and tables in the folders `logs/`: `contact/first/` 13, `contact/first2/` 13, `contact/gap/` 20, `contact/ref/` 27, `contact/ref2/` 22, `contact/second/logs/` 12, `contact/second/rows_tiny/` 2, `contact/second2/logs/` 9, `contact/second2/rows/` 11, `model/first/` 30, `model/first/second_sitting_checks/` 2, `model/gain/` 80, `model/mirror/` 52, `model/recount_first/` 13, `model/second/logs/` 45, `model/second/rows/` 11.
- Logs that repeat a result file: `contact/ref/` 3, `contact/ref2/` 2, `model/first/` 1, `model/gain/` 12, `model/gaincheck/` 1, `model/mirror/` 36, `model/physics/` 2, `model/recount_second/` 10.
- Empty files: `model/gaincheck/`: `search_c3_1b.log`; `model/mirror/`: `opt_c220_s5.log`.

### 1.5 Logs that are in the package (431 files, 1.63 MB)

Most tests of the study print their result and store no other file. A log is in the package if a report names it, or if it is the only stored output of a program of the package, and if at least one of its numbers stands in no `.json` file of the same name.

- `contact/first/`: `check_jobs.log`, `check_read.log`, `check_rest.log`, `check_rest_linear.log`, `short.log`, `small_cpu_gpu.log`, `small_signal.log`, `step1_held.log`, `step2_rest.log`, `t0_quick.log`, `t3_reflection.log`, `t4_power.log`, `t7_look.log`, `t_gpu.log`, `t_gpu_compare.log`, `tiny.log`;
- `contact/first2/`: `a4_same.log`, `b_grid.log`, `check_jobs2.log`, `check_read2.log`, `check_schema.log`, `expected.log`, `package_check.log`, `quarter.log`, `reread.log`, `result.log`, `tails.log`, `test.log`, `tune.log`;
- `contact/physics/`: `p1_bits.out`, `p1_bits_kin.out`, `p1_bits_kin2.out`, `p1_cell.out`, `p1_cell2.out`, `p1_drift.out`, `p1_kinetic_tests.out`, `p1_local.out`, `p1_step.out`, `p1_step_first_run.out`, `p1_stub.out`, `p1_table.out`, `p2_ballistic.out`, `p4_noise.out`;
- `contact/recount_first/`: `c1_compare.log`, `c2_exact.log`, `c3_slots_and_frozen.log`, `c4_report_tables.log`, `c5_tails.log`, `c6_few_wrong.log`, `c7_large_values.log`, `m1_recount.log`, `m2_plain_python.log`, `p1_package_check.log`, `r1_check_rows.log`, `r2_contact_used.log`, `r3_noise_used.log`, `r4_noise_from_seed.log`, `r5_second_code_seeds.log`, `t1_reader_on_part6.log`, `t2_reader_wrong_slots.log`, `t3_two_ways.log`;
- `contact/recount_second/`: `beside.log`, `check_held.log`, `check_package.log`, `check_rows.log`, `compare.log`, `compare_details.log`, `expected.log`, `make_tables.log`, `normal.log`, `rerun.log`, `test_against_part6.log`, `test_reader.log`;
- `contact/ref/`: `clock_noise_sum.log`, `lin_ref.log`, `noise_drift.log`, `noise_drift_sum.log`, `noise_forms.log`, `noise_ref.log`, `third_steps.log`;
- `contact/ref2/`: `clock_noise2_blocks.log`, `clock_noise2_blocks2.log`, `clock_noise2_source.log`, `clock_noise2_sum.log`, `clock_noise2_thermal.log`, `lin_swing.log`, `noise_check.log`, `package_check.log`, `predictions_test.log`;
- `contact/review/`: `t10_graph_logic.log`, `t11_slowest.log`, `t12_waves_in.log`, `t13_package.log`, `t14_sizes.log`, `t15_more.log`, `t16_chatter.log`, `t17_table_keys.log`, `t1_waves.log`, `t2_noise_seeds.log`, `t3_same_noise.log`, `t4_reading.log`, `t5_stored_rows.log`, `t6_exact_waves.log`, `t7_first.log`, `t7_second.log`, `t8_incomplete.log`;
- `contact/second/logs/`: `small_look.log`, `t0_quick.log`, `t1_read.log`, `t2_again.log`, `t2_drift.log`, `t2_read.log`, `t3_reflection.log`, `t4_again.log`, `t4_power.log`, `t6_read.log`, `t7_cpu.log`, `t7_gpu.log`, `t7_time.log`, `t8_driver_selftest.log`, `t8_driver_tiny.log`, `t8_time_step.log`, `t8_whole_plan.log`, `t9_blowup.log`, `timing.log`;
- `contact/second2/logs/`: `check_package.log`, `check_schema.log`, `drive2_check.log`, `drive2_check_final.log`, `eig2.log`, `read_again.log`, `run_regress_held2.log`, `t_book.log`, `t_book_final.log`, `t_law.log`, `t_rows_compare.log`, `t_rows_stored.log`;
- `model/first/`: `choose.log`, `compare_lane_C.log`, `f_chance.log`, `f_two_reads.log`, `failed_bits.log`, `failed_rows.log`, `first_sitting_files_check.log`, `grid_check.log`, `hashes.log`, `hashes2.log`, `held2.log`, `held_states.log`, `lin_answer.log`, `lin_designs.log`, `linear_F.log`, `packages_check_1.log`, `packages_check_2.log`, `read_check.log`, `result.log`, `result2.log`, `s2_look.log`, `s2_shift_M220.log`, `s2_shift_dt.log`, `schema_check.log`, `seeds2.log`, `t1_held_again_card.log`, `t1_held_again_cpu.log`, `t234_card.log`, `t3_grids.log`, `t5_card.log`, `t6_card_17.log`, `t6_card_2.log`, `t6b_card.log`, `t6c_card.log`, `t_second_card.log`, `take_design.log`;
- `model/first/second_sitting_checks/`: `friction_rows_2.log`, `noise_friction.log`, `noise_pressure.log`, `read_ends.log`, `why_grid.log`;
- `model/gain/`: `make_gain_json.log`, `s100_free.log`, `s100_load.log`, `s100_ring.log`, `s102_bestchain_40.log`, `s103_finalcheck.log`, `s11_head.log`, `s12_headcheck_m2.log`, `s12_headcheck_m2b.log`, `s12_headcheck_m4.log`, `s20_verify_p1_early.log`, `s28_closed.log`, `s2_half_test.log`, `s30_head_edge_cell.log`, `s30_head_edge_half.log`, `s31_breakdown.log`, `s3_cross.log`, `s47_choke_first.log`, `s48_exact_check_m2.log`, `s4_feed.log`, `s52_verify_x2_085.log`, `s55_smoothing_m3.log`, `s59_check_y2_085.log`, `s5_holdscan.log`, `s63_early_w2_085.log`, `s66_early_v2_m3.log`, `s66_simple040_SS_m3.log`, `s66_simple040_Si_m3.log`, `s66_simple040_So_m3.log`, `s66_simple040_T_m3.log`, `s66_simple_So_m3.log`, `s66_simple_So_m5_sm005.log`, `s66_v2_free_m3.log`, `s68_simple_So.log`, `s68_t2_f05.log`, `s68_v2_free.log`, `s69_simple_T_m3.log`, `s69_v2_free_m3.log`, `s70_u36_040.log`, `s70_u36_085.log`, `s71_t2_m4.log`, `s76_loadtest.log`, `s7_side.log`, `s80_chaintest.log`, `s83_fix_Si.log`, `s83_fix_T.log`, `s83_free_Si.log`, `s83_free_Si_fine.log`, `s85_scan1.log`, `s85_scan2.log`, `s86_ring_T.log`, `s86_ring_T_theta0.log`, `s88_slot_half.log`, `s8_mom.log`, `s90_packages_final.log`, `s92_chain2test.log`, `s93_Sifree_085.log`, `s93_T_085.log`, `s95_check.log`, `s9_mom2.log`;
- `model/gaincheck/`: `breakU_90.log`, `breakW_100.log`, `c1_break_a.log`, `c1_break_b.log`, `c1_break_d.log`, `c1_grid_a.log`, `c1_look_a.log`, `c1_slot_b.log`, `c2_A_a.log`, `c2_closed_a.log`, `c3_C_a.log`, `c3_scan.log`, `es2d.log`, `fd2d_B_b.log`, `fd2d_W_a.log`, `fd2d_W_b.log`, `fd2d_W_c.log`, `fd2d_W_d.log`, `fd2d_slot_B_a.log`, `fd2d_slot_B_b.log`, `fd2d_slot_W_a.log`, `fd2d_slot_W_b.log`, `fd_B.log`, `fd_B2.log`, `fd_c2_U.log`, `fd_c2_W.log`, `grow_c2_U.log`, `grow_c2_W.log`, `loadsearch_LA_first.log`, `loadsearch_LB.log`, `next_cells.log`, `noise_W.log`, `noise_W_80.log`, `noise_W_90.log`, `noise_cells.log`, `noise_cells_closed.log`, `noise_rest.log`, `noise_rest2.log`, `noise_wire.log`, `search_c2_B.log`, `search_c2_U.log`, `search_c2_W.log`, `search_c3_05a.log`, `search_c3_1c.log`, `sharp_c2_W_g0.log`, `sharp_c2_W_g1.log`, `sharp_c2_W_g1b.log`, `sharp_c2_W_g2.log`, `sharp_runB_g1.log`, `slotgeo_runB_g1.log`, `speeds.log`, `speeds_geo.log`, `stop_c2_W.log`, `stopped_loadsearch_LW.log`, `t2_b9_a.log`, `t2_b9_b.log`, `t2_b9_c.log`, `t2_b9_d.log`, `t2_onset_a.log`, `t2_onset_b.log`, `t2_onset_c.log`, `verify_c2_B_early.log`, `verify_c2_U.log`, `verify_c3_05a.log`, `verify_load_LB.log`, `w_load.log`, `width_c2_U.log`, `width_c2_W.log`, `width_c2_W_g24.log`;
- `model/mirror/`: `c4_count_fine.log`, `cellnoise.log`, `cellnoise2_100.log`, `cellnoise2_200.log`, `cellnoise2_test.log`, `d200.log`, `dbg_lost4_mc1_100.log`, `dbg_lost4_mc1_rest.log`, `fdt_again.log`, `lin_again.log`, `look_F.log`, `loss_200_0.log`, `loss_200_30.log`, `near3_r.log`, `near3_w.log`, `noise_on.log`, `opt_r1.log`, `opt_w1.log`, `recount_lost.log`, `robust_MC1.log`, `robust_MC2.log`, `t0_known_100.log`, `t12_end.log`, `t13_contact_rest.log`, `t5_steps.log`, `t8_dlaw_ref.log`;
- `model/physics/`: `kin_nl2_test.out`, `kin_nl_test.out`, `p1_2d.out`, `p1_arm_main.out`, `p1_arm_scale.out`, `p1_contact.out`, `p1_edges.out`, `p1_hot.out`, `p1_strip.out`, `p1_strong_fluid.out`, `p1_strong_kin.out`, `p1_strong_kin40.out`, `p1_strong_sh.out`, `p1_tests.out`, `p1_thermal.out`, `p2_poles.out`, `p3_contact_dc.out`, `p3_contact_fine.out`, `p3_contact_high.out`, `p3_contact_hydro.out`, `p3_contact_test.out`, `p3_contact_wave.out`, `p3_pump2_fluid.out`, `p3_pump2_kin.out`, `p3_pump_fluid.out`, `p3_pump_kin.out`, `p5_chain.out`, `p5_strip.out`, `p6_load.out`, `p6_numbers.out`;
- `model/recount_first/`: `cell_noise_estimate.log`, `check_driver_report.log`, `check_driver_summary.log`, `check_packages.log`, `check_rows.log`, `checks_and_more_table.log`, `compare_grids.log`, `compare_own.log`, `compare_with_driver.log`, `compare_wrong_slots.log`, `definition_differences.log`, `explain_differences.log`, `final_check.log`, `lane_C_lost_rows.log`, `make_table_first_check.log`, `noise_check.log`, `noise_unique.log`, `own_against_fine_MC1.log`, `own_against_rows_F.log`, `own_noise_test.log`, `own_profile.log`, `own_rest.log`, `own_rest_noise.log`, `proof_contact_form.log`, `proof_same_history.log`, `read_own_noise.log`, `recount_main.log`, `recount_main_version1.log`, `small_checks.log`, `survey.log`, `test_reader.log`;
- `model/recount_second/`: `check_design.log`, `check_end.log`, `check_physics_v1.log`, `check_rerun.log`, `check_rows.log`, `check_scale.log`, `check_scale_v1.log`, `compare.log`, `compare_details.log`, `compare_details_v1.log`, `finer_MC1_480.log`, `finer_MC1_960.log`, `grid_noise.log`, `look_fail15.log`, `look_failed.log`, `look_failed2.log`, `look_memory.log`, `look_when_failed.log`, `noise.log`, `own_phasor.log`, `recount.log`, `rerun_MC1.log`, `scheme_linear.log`, `short_waves_480.log`, `short_waves_480_W68.log`, `source_end.log`, `test_against_part6.log`, `test_reader.log`;
- `model/second/logs/`: `check_rows.log`, `driveb_check.log`, `gridcheck_run.log`, `stage1b_noise240.log`, `stage1b_noise480.log`, `t5m960_cpu.log`, `t_kpoly.log`, `t_kwall.log`, `t_need.log`.

### 1.6 Checks of stage 1 (24 December 2026)

They were made before the change of section 1.7. The first three were made again after it (section 5.2).

- **Copies**: 1,702 files with the SHA-256 of the study's file.
- **Path changes**: a program that shares no code with the one that made the change read both forms of every changed file. The 164 programs have the same syntax tree as in the study except for the 230 path expressions and 49 added `import os`; each
  expression was worked out for a package in another place and names the same file or folder. In the other 25 files only lines with the prefix differ (40 of 6,011 lines), in the two `.json` files only the two path strings (453 values compared).
- **Reduced row files**: read with every number as text: 1,655,472 values are the study's, digit by digit; 1,649,648 numbers are replaced by `null` at the places named in section 1.3; nothing else differs.
- **The blind recounts**, run again on the rows of the package (from a copy, on the processor): `contact/recount_first/m1_recount.py`, `contact/recount_second/recount.py`, `model/recount_second/recount.py` as they are, and the function `whole_set` of
  `model/recount_first/recount_main.py` for the seven sets. 150,524 whole numbers and 58,385 decimal numbers compared with the stored results: every one is equal to the last bit.
- **The readers of the contact test's two code lanes** on the package's rows: 24,257 whole numbers and 11,060 decimal numbers compared with the stored results: every one is equal to the last bit.
- **Rows run again** from a copy of the package on the processor, 17 slots, both arms without noise: first code, set MC2 at the clock 0.150 (226,941 steps, 220 s): largest difference from the stored outputs 7.6e-16; second code, set MC2 at the clock 0.130
  (863,520 steps, 490 s): 7.0e-13, which is the rounding of its stored values (12 decimals).
- `model/gain/s15_couple.json`, which is left out, came out again byte for byte.

### 1.7 Four files from which the model name of the graphics card is taken out

The package says of the computer that it has one NVIDIA graphics processor with 12 GB (`README.md`, `PROVENANCE.md`) and leaves out the model, as Part VI's package does. Three reports and one result file of the study name it. In each of them one line is changed, and no number of a result.
The SHA-256 of these files differs from the values that the study may give for them.

| file | what was done |
|---|---|
| `contact/second/REPORT.md` | line 693 ("Measured times"): the name is left out of the brackets behind "on the graphics processor" |
| `contact/second2/REPORT.md` | line 549 ("Times on the card"): the name reads "One graphics processor"; the path of section 1.2 is in another line |
| `model/second/REPORT.md` | line 710 ("Times on the card"): the name reads "graphics processor"; the path of section 1.2 is in another line |
| `contact/second/raw/timing.json` | line 3: the value of the key `device` reads "one NVIDIA graphics processor with 12 GB". The program that writes this file, `timing.py`, enters there the name of the card on which it runs |

## Stage 2: rounds 2 and 3

Put together on 25 December 2026. Of the 3,066 files of `model2/` and `model3/`, 1,991 are in the package: 1,644 byte for byte, 196 with an absolute path replaced or removed (sections 2.1 and 2.2), 149 row files in a reduced form (section 2.3) and 4 from which
numbers of another study are taken out (section 2.4; two of these also had a path removed). The other 1,075 are left out by groups (section 2.5). The study's own lists of its files with their hashes, as they stood when the model work ended, are in the package
(`model2/merge/model2_files.sha256`, `model3/merge/model3_files.sha256`): they also list what is left out here, and the files of sections 2.1 to 2.4 have other hashes here.

### 2.1 Programs: absolute paths replaced (130 files, 189 lines)

As in section 1.1. The two codes of these rounds need Part VI's package `fable-model-driftgate` in its plain, unpacked form beside this one, or its place in the environment variable `DRIFTGATE`: the first code takes the read rules from its `recount/recount.py`, the second code
constants and functions from its `phase/code/`. Fourteen programs compared the packages of Parts V and VI, and round 1's folder, with hash lists that are not in this package; this they cannot do from here, and they are kept as a record: in `model2/` `design/end_checks.py`,
`first/verify.py`, `gain/check_packages.py`, `gaincheck/s2_end_checks.py`, `recount_first/end_checks.py`, `recount_second/end_checks.py`, `second/b_closing.py`, `second/closing.py`; in `model3/` `design/end_checks.py`, `first/verify4.py`, `recount_first/end3.py`,
`recount_second/end_checks3.py`, `second/c2_closing.py`, `second/closing4.py` (four of them take the place of the work folder from the environment variable `WORK_FOLDER`). `model3/recount_first/compare3b.py` looks a bit sequence up in the text of Part V, which is not in a package; it takes the
place of that text from the environment variable `PART5_TEXT`. In 5 sentences of programs a path was shortened as in section 2.2.

"lines": changed lines (as many were removed as added); "paths": path expressions in them; "+ os": `import os` was added.

| folder | files (lines; paths) |
|---|---|
| `model2/design/` | `end_checks.py` (3; 4), `lin.py` (1; 1), `lin2.py` (1; 1) |
| `model2/first/` | `arms3.py` (1; 1), `b_closed.py` (1; 1), `verify.py` (4; 6) |
| `model2/gain/` | `check_packages.py` (3; 4), `e1c_wired.py` (2; 1 + os), `e2_arm_design.py` (2; 1 + os), `e2_row.py` (2; 1 + os), `gtools.py` (1; 1), `make_wired_start.py` (1; 1), `t0_bridge.py` (1; 1), `t1_half_bridge.py` (1; 1), `t4_second.py` (2; 1 + os), `t5_load_bridge.py` (2; 1 + os), `t5_noise.py` (3; 2 + os) |
| `model2/gain/scratch/` | `estimate.py` (1; 1), `mk_start.py` (1; 1), `mkstart.py` (1; 1), `smoke.py` (2; 1 + os) |
| `model2/gaincheck/` | `arm2.py` (1; 1), `s2_end_checks.py` (1; 1), `s2_three_loaded.py` (4; 3 + os), `t1_tests.py` (1; 1) |
| `model2/merge/` | `freeze_list.py` (1; 1), `merge2.py` (1; 1) |
| `model2/physics/` | `a85.py` (1; 1), `q3_phase.py` (2; 1 + os), `q4_kappa_fluid.py` (2; 1 + os), `q5_components.py` (1; 1), `q7_2d.py` (1; 1), `q7_final.py` (1; 1) |
| `model2/recount_first/` | `check_rows2.py` (1; 1), `compare2.py` (1; 1), `compare2b.py` (1; 1), `compare_b.py` (1; 1), `compare_b2.py` (1; 1), `compare_lane_c.py` (1; 1), `end_checks.py` (1; 1), `growth2.py` (1; 1), `growth_fn.py` (1; 1), `noise2.py` (1; 1), `noise_rest.py` (1; 1), `own2_nf.py` (1; 1), `own2_noise.py` (1; 1), `reader_plain.py` (1; 1), `recount2.py` (1; 1), `rerun_nf.py` (2; 2), `tables2.py` (1; 1), `test_reader2.py` (2; 1 + os) |
| `model2/recount_second/` | `compare_stageB.py` (1; 1), `driver_direct.py` (1; 1), `end_checks.py` (4; 8), `proof_B.py` (3; 3), `rerun_rows.py` (1; 1), `rowfiles.py` (1; 1), `second_reading.py` (1; 1), `stageB_recount.py` (1; 1), `test_hread.py` (2; 2) |
| `model2/second/` | `b_closing.py` (6; 7), `b_held.py` (1; 1), `b_mk_rows.py` (1; 1), `cell3.py` (1; 1), `closing.py` (6; 7), `cmp_design.py` (1; 1 + os), `mk_rows.py` (1; 1), `t0_regress.py` (1; 1), `t3_why.py` (1; 1), `tests3.py` (1; 1) |
| `model2/second/b_scratch/` | `s13.py` (2; 1 + os), `s4.py` (1; 1), `s6.py` (3; 2 + os), `s9.py` (1; 1) |
| `model2/second/scratch/` | `coarse.py` (2; 3 + os), `ctl.py` (2; 2), `design_terms.py` (1; 1), `fin1.py` (2; 2 + os), `lost26.py` (1; 1 + os), `qtest.py` (1; 1), `s21.py` (1; 1) |
| `model2/second/versions/` | `cell3_all_rows.py` (1; 1) |
| `model3/design/` | `d0_check.py` (1; 1), `d4_limits.py` (1; 1), `d5_circuits.py` (1; 1), `end_checks.py` (1; 1), `lin.py` (1; 1), `lin2.py` (1; 1) |
| `model3/first/` | `c0.py` (1; 1), `c2_make_rows_md.py` (1; 1), `schema_check4.py` (2; 1 + os), `verify4.py` (2; 4) |
| `model3/merge/` | `freeze_list.py` (1; 1), `merge3.py` (1; 1) |
| `model3/physics/` | `a85.py` (1; 1), `p4_components.py` (1; 1), `p4_components2.py` (1; 1), `p4_line_single.py` (4; 3 + os), `q5_components.py` (1; 1), `t_line.py` (1; 1) |
| `model3/recount_first/` | `check_rows3.py` (1; 1), `compare3.py` (2; 2), `compare3b.py` (2; 2), `cuts3.py` (2; 2), `end3.py` (1; 1), `every_row3.py` (1; 1), `noise3.py` (1; 1), `own3_grid.py` (1; 1), `own3_nf.py` (1; 1), `pairs3.py` (1; 1), `reader_plain3.py` (2; 2), `recount3.py` (2; 2), `rerun3.py` (1; 1), `schema3.py` (1; 1), `tables3.py` (1; 1) |
| `model3/recount_second/` | `end_checks3.py` (2; 3), `reader3.py` (2; 2) |
| `model3/second/` | `c2_closing.py` (2; 3), `cell4.py` (1; 1), `closing4.py` (2; 3) |
| `model3/second/scratch/` | `c2_arms_independent.py` (1; 1), `c2_held_changing.py` (1; 1), `c2_noise_points.py` (2; 1 + os), `c2_other_threshold.py` (1; 1), `c2_own_check.py` (1; 1), `c2_stage_noise.py` (1; 1), `c2_stage_numbers.py` (1; 1), `class_ranges.py` (1; 1), `compile_check.py` (1; 1), `ref_check.py` (1; 1) |

### 2.2 Reports, notes, logs and data: the path prefix removed (66 files, 185 lines)

As in section 1.2. In 12 `.json` files only the path strings differ. Two sentences name the Windows folder of the computer; it reads `<Windows folder>`. File (changed lines):

- `model2/`: `PLAN2.md` (2);
- `model2/design/`: `d4_graded.log` (1);
- `model2/first/`: `REPORT.md` (3), `b_verify.log` (3), `design_taken.json` (1), `verify.log` (3);
- `model2/gain/`: `check_packages.json` (1), `gain2.json` (1);
- `model2/gain/logs/`: `survey_1.log` (5);
- `model2/gaincheck/logs/`: `c1_p5r57_a.log` (6), `c1_runs_a.log` (3), `s2_c1_p5r57_b.log` (6), `s2_halfload_test.log` (3), `s2_load_noise_failed.log` (9), `s2_load_noise_failed2.log` (3), `s2_load_noise_failed3.log` (10), `s2_mid_a.log` (2), `s2_more2_size.log` (3), `s2_pre.log` (3), `s2_search_A2.log` (3), `s2_search_B80.log` (6), `s2_search_D5.log` (3), `s2_search_F84.log` (6), `s2_search_L1.log` (5), `s2_search_L2.log` (3), `s2_search_L3.log` (3), `s2_verify_A2g35_elem.log` (2), `s2_verify_A2g35_grids.log` (2), `s2_verify_F84_slot.log` (2), `s2_verify_F84_tau.log` (2);
- `model2/merge/`: `merge2.txt` (4);
- `model2/physics/`: `endcheck.ps1` (4), `outer_components.json` (1), `q5_components.out` (1);
- `model2/recount_first/`: `recount2.log` (1);
- `model2/recount_second/`: `end_checks_final.log` (8), `notes.md` (1);
- `model2/second/`: `HANDOVER.md` (2), `REPORT.md` (2), `ROWS.md` (1), `ROWS_B.md` (1), `design_in_my_terms.json` (1);
- `model3/`: `PLAN3.md` (3);
- `model3/design/`: `REPORT.md` (1), `d1_coarse.json` (1), `d1_confirm.json` (1), `d1_pairs_40.json` (1), `d1_pairs_85.json` (1), `d3_write.log` (1), `d4_limits.log` (1), `end_checks_3.log` (3), `notes.md` (1);
- `model3/first/`: `HANDOVER3.md` (1), `ROWS3.md` (3), `c2_ROWS3.md` (1), `verify4.log` (3);
- `model3/merge/`: `merge3.txt` (5);
- `model3/physics/`: `endcheck.ps1` (6), `endcheck2.ps1` (7), `outer_components3.json` (1), `outer_components3_base.json` (1), `round2_outer_components.json` (1);
- `model3/recount_second/`: `end_checks3.log` (7), `own3_A85S_0.40.log` (1), `own3_A85S_0.85.log` (1);
- `model3/second/`: `HANDOVER3.md` (1).

### 2.3 Row files in a reduced form (149 files: 19.7 MB compressed instead of 86.7 MB)

As in section 1.3: the description of every row and the arrays that the blind recounts need are kept with every digit; an array that no row needs is left out; a single value that is not kept is `null`. **In these files `null` at a read end that is not kept does not mean a failed row.** Each file says at
its top, under `reduced_for_the_package`, what was done. The rows of round 3's first code (`model3/first/rows/`, `model3/first/c2_rows/`) are whole.

| files | rows without noise | tuning rows with noise | test rows and the variants of the model | left out |
|---|---|---|---|---|
| `model2/first/` `rows/`, `b_rows/`, `b_rows_consv/` | the output `Z_re`, `Z_im` at all five read ends | the same | the final arm: the same; the other sets and the variants (`old_`, `kap1_`, `fine_`, `half_`, `finehalf_`): the output at the read ends that the blind recount used | `Zright`, `Zleft` (the two ends), `Y` (Part VI's read), `Z1` (round 1's read), `second_harmonic_even_at_42_864` |
| `model2/second/` `rows/`, `b_rows/` | everything | both ends `Z_ends` at all five read ends; the output `Z` = (right - left)/2 for the final arm, `null` in the other sets | the final arm: the same; the other sets and the variants: both ends at the read ends that the blind recount used | `umax_slots`, `density_min_slots`; `Z_plan`, `Z_part6`, `Z2_even` hold `null` in every place |
| `model3/second/rows/` | everything but `umax_slots`, `density_min_slots` | the output `y` at all three read ends; levels; for the loops what the stage read, added, decided and wrote | the same | `y_right`, `y_left`, `y_wall`, `umax_slots`, `density_min_slots`, `umax_at`, `density_min_at` |

| folder | sets | files | rows | study, compressed | package, compressed |
|---|---|---|---|---|---|
| `model2/first/b_rows/` | Part VI's cell | 14 | 1,460 | 8.73 MB | 0.66 MB |
| `model2/first/b_rows_consv/` | Part VI's cell | 4 | 292 | 1.75 MB | 0.12 MB |
| `model2/first/rows/` | final arm (sets A85-G-85, A40-G-40) | 7 | 1,098 | 6.53 MB | 0.98 MB |
| `model2/first/rows/` | other sets | 13 | 2,134 | 12.61 MB | 0.89 MB |
| `model2/second/b_rows/` | Part VI's cell | 8 | 584 | 3.47 MB | 0.52 MB |
| `model2/second/rows/` | final arm (sets A85-G-85, A40-G-40) | 6 | 968 | 7.10 MB | 3.04 MB |
| `model2/second/rows/` | other sets | 13 | 2,138 | 15.30 MB | 2.08 MB |
| `model3/second/rows/` | part 2 (`c2_*`) | 61 | 8,260 | 20.55 MB | 7.80 MB |
| `model3/second/rows/` | part 1 | 23 | 4,384 | 10.62 MB | 3.57 MB |

**Use the programs of the blind recounts to read the reduced rows.** They work on them and give the stored results (section 2.9). What the lanes' own programs can still do:

- They work as they are: round 3's first code (`rows4.py result`, `c2_analogue.py count`, `c2_loop.py count`, `c2_full.py`, `c2_reader.py`); round 3's second code, second part (`c2_final.py quick`; it ends with an error after the counts, because a program that writes the report is not here); both
  comparisons (`model2/merge/merge2.py`, `model3/merge/merge3.py`). `model3/second/drive4.py read` works when the files `c2_*` are taken out of its folder `rows/`: they were made after its last use, and it does not know them.
- They stop, because they also want arrays that are not here: `model2/first/rows3.py result`, `b_make.py`, `b_make2.py` (want `Y`); `model2/second/drive3.py read`, `b_drive.py read` (want `Z` in every row); of the recounts' further checks `model2/recount_first/check_rows2.py` and `reader_plain.py` (want the
  two ends), `model2/recount_second/check_rows.py` (its last test wants `umax_slots`), `compare_rest.py` and `look_otherreads.py` (want `Z_plan`), `rerun_rows.py` and `model3/recount_second/rerun3.py` (want `umax_slots` at the end), `model3/recount_second/make_recount3.py` (before it joins the two parts of the
  recount it checks `y` against the two ends in every row). Their results are stored.

### 2.4 Four files from which numbers of another study are taken out

The paper compares Part II's unit with the author's earlier study, which is not published (Section 10.4, Table 14 and Figure 11 (d) of the paper). Three files of round 3's design lane say more about that study than the paper does: more of its counts, and how its cells were set up. The plan of round 3 named two sections of its report by their numbers. These places are taken out here.
In the three files of the design lane every place says so; in the plan one sentence is worded anew. No number of Part VII's own model work is touched. What the paper uses of that study also stands in `model3/RESULT_ROUND3.md`, in the report of the design lane and in the data of Figure 11 (`figures/plots_b/src/`); it cannot be checked from this package.

| file | what was done |
|---|---|
| `model3/design/REPORT.md` | in the table "Part II's ladder beside the earlier study" the column with that study's numbers reads "(left out)"; in the names of the rows the words "(one code only)", which were said of that study, are gone; two lines below the table that describe that study's cells read "(left out)" |
| `model3/design/improvement.json` | the value of the key `earlier_study` in the entry on Part II's ladder is replaced by a note |
| `model3/design/d5_write.py` | the same values, typed into the program that writes `improvement.json`, are replaced by the same note |
| `model3/PLAN3.md` | line 238 ("What will be said"): the words that named the two sections read "Two groups of that study's results were run in one code only"; the rest of the sentence and every other line are as they were, but for the paths of section 2.2 |

### 2.5 What is left out (1,075 files, 1,214 MB), by groups

| group | files | size | reason | how it is made again |
|---|---|---|---|---|
| Wave files and raw records in `.npz` form | 199 | 1122.52 MB | size; the results that the reports take from them are stored in the `.json` files and logs of the same folder | see the table below |
| Dry runs of the counting programs with made-up outputs, and dry runs of the programs that write a result | 194 | 85.80 MB | no result: made-up numbers | `model3/first/`: `dry4.py`, `c2_dry2.py`, `c2_dry2.py big`; processor |
| Earlier versions of a report, a program or a result | 30 | 2.05 MB | replaced by the lane; the last version is in the package | - |
| Copies: 60 of the 62 files of `model2/gain/repeat/` are byte for byte the files of the folder above; `t3_round1.json` there differs only in run times, and `e1_slots_loaded_tau.json` is the first part of the finished file; `model2/second/stageA_final/` holds copies of four files | 66 | 0.55 MB | the originals are in the package | - |
| Hash lists of the packages of Parts V and VI and of round 1's folder | 5 | 0.46 MB | made only to show that these folders were not changed | - |
| Pieces of text from which reports were put together, and the programs that put them together | 44 | 0.49 MB | the finished reports are in the package | - |
| Every design that the two searches of the design program tried | 2 | 0.20 MB | size; the best designs are in `design_choice2.json` and in the candidate files `*_in.json` | `model2/design/opt2.py s85a 0.85 34 24 75 <seed>`, the same with `s40a 0.40`; processor |
| The orchestrating session's own files: the closing messages of the subagents as it received them, the script that started them, records of its use | 9 | 0.19 MB | they are about the session, not about the model | - |
| One-time programs that edited a report or a program | 45 | 0.08 MB | the finished files are in the package | - |
| Small programs to look at stored files | 49 | 0.26 MB | they made no stored result | - |
| Files that a report, a note or their own name marks as wrong or not used | 6 | 44 kB | not used by the study | - |
| State file of the lock of the graphics processor | 1 | 1 kB | `common/with_gpu.py` is in the package | - |
| Start scripts, job lists and marks of finished jobs | 89 | 3 kB | they belong to one computer | - |
| Logs, and tables in the folders `logs/` | 262 | 0.83 MB | no report names them; most are run logs that hold only times | printed again by the program of the same name |
| Logs that repeat a result file | 37 | 0.25 MB | every number in them stands in the `.json` file of the same name, which is in the package (compared number by number) | printed again by the program of the same name |
| Empty files | 37 | 0 | nothing in them | - |

The wave files (`.npz`) one by one; programs in the same folder:

| files | number | size | what they hold | program and command | device | time here |
|---|---|---|---|---|---|---|
| `model2/design/`: `n_A85_200.npz` | 1 | 44 kB | design program: rows with noise of the final arm on twice the cells | `rows17.py n_A85_200_in.json n_A85_200 200 <seed> <float32 or float64>` | processor | 703 s |
| `model2/design/`: `q_known_M.npz` | 1 | 11 kB | design program: pairs without noise of the two known arms under the model's law | `rows17.py q_known_M_in.json q_known_M 100 <seed> float64` | processor | 104 s |
| `model2/first/`: `a85_cpu.npz` | 1 | 3 kB | pair of the final arm without noise on the processor | a command typed by hand; the same rows are in `rows/tune_A85-G-85.json` | processor | 84 s |
| `model2/first/`: `b_profile_card.npz` | 1 | 1.41 MB | profiles of the pumped cells | `b_profile.py card` | graphics processor | 174 s |
| `model2/first/`: `b_profile_cpu_332_2400_0.002.npz`, `b_profile_cpu_332_2400_0.008.npz` | 2 | 0.13 MB | the same from a second program | `b_profile.py cpu 332 2400 0.002`, `cpu 332 2400 0.008` | processor | not recorded |
| `model2/first/`: `fit_check_198.npz`, `fit_check_396.npz` | 2 | 0.18 MB | time records behind a check of the fits of test T6 | `fit_check.py` | processor | not recorded |
| `model2/first/`: `t7_cpu.npz` | 1 | 0.11 MB | test rows on the processor, compared with the graphics processor | `t7_card_cpu.py cpu` | processor | not recorded |
| `model2/recount_second/`: `rerun_A85G1036_record.npz`, `rerun_A85G_record.npz`, `rerun_M220M0_record.npz`, `rerun_M220MR_record.npz`, `rerun_MC2G_record.npz`, `rerun_MC2M0_record.npz`, `rerun_MC2MR_record.npz`, `rerun_MC2M_record.npz`, `rerun_QG_record.npz` and the same with M in place of G | 10 | 17.68 MB | time records of the stored rows that the recount ran again | `rerun_rows.py <job>` | processor | 188 to 737 s each |
| `model2/recount_second/`: `driver_direct_M_record.npz` | 1 | 3.11 MB | time records of a noise test | `driver_direct.py M` | processor | 881 s |
| `model2/second/b_raw/`: `b1_held_G.npz`, `b1_held_M.npz`, `b1_step17.npz` | 3 | 0.12 MB | second code, stage B: held states of Part VI's cell with a contact | `b_held.py run` | graphics processor | part of a job of 111 s |
| `model2/second/b_raw/`: `b2_fctl_G.npz`, `b2_fctl_M.npz`, `b2_fine_G.npz`, `b2_fine_M.npz`, `b2_finef_G.npz`, `b2_finef_M.npz`, `b2_free_20_G.free.npz`, `b2_free_40_G.free.npz`, `b2_free_40_G_480.free.npz`, `b2_free_40_M.free.npz`, `b2_free_40_M_480.free.npz`, `b2_free_G.free.npz`, `b2_free_G_480.free.npz`, `b2_free_G_control.free.npz`, `b2_free_G_control_480.free.npz`, `b2_free_M.free.npz`, `b2_free_M20_control.free.npz`, `b2_free_M20_control_480.free.npz`, `b2_free_M20_more.free.npz`, `b2_free_M_control.free.npz`, `b2_known_control.npz`, `b2_known_density.npz`, `b2_main_G.npz`, `b2_main_M.npz`, `b2_nctl_G.npz`, `b2_nctl_M.npz`, `b2_near_M.npz`, `b2_nearf_M.npz`, `b2_nearf_M_step.npz`, `b2_slow_G.npz`, `b2_slow_M.npz`, `b2_slowf_G.npz`, `b2_slowf_M.npz`, `b2_wctlR_G.npz`, `b2_wctlR_M.npz`, `b2_wctl_G.npz`, `b2_wctl_M.npz`, `b2_wfade_G.npz`, `b2_wfade_M.npz`, `b2_wide_G.npz`, `b2_wide_M.npz` | 41 | 9.00 MB | phasors, factors and pumped states of Part V's cell; phasors and factors stand in `b_phasors.json` | `b_pump.py run <batch>`; the `.free` files `b_job1.py` with the step `pump:<name>` | graphics processor | in five jobs of 111 to 382 s |
| `model2/second/b_raw/`: `b2diag_G_240.npz`, `b2diag_G_480.npz`, `b2diag_G_960.npz`, `b2diag_G_c240.npz`, `b2diag_G_c480.npz`, `b2diag_G_c960.npz`, `b2diag_M20_240.npz`, `b2diag_M20_480.npz`, `b2diag_M40_240.npz`, `b2diag_M40_480.npz`, `b2shape_slow_G_0.005.npz`, `b2shape_slow_M_0.005.npz`, `b2shape_try.npz`, `b2shape_wfade_G_0.005.npz`, `b2shape_wfade_M_0.005.npz`, `b2shape_wide_G_0.005.npz`, `b2shape_wide_M_0.005.npz` | 17 | 10.08 MB | two checks of the pumped states | `b_diag.py run <name>`, `b_shape.py run <batch>` | graphics processor | in two jobs of 339 and 158 s |
| `model2/second/b_raw/`: `b2indep_G20_in_120.npz`, `b2indep_G20_in_120b.npz`, `b2indep_G20_in_240b.npz`, `b2indep_G40_in_120.npz`, `b2indep_G40_in_240.npz`, `b2indep_G57_in_120b.npz`, `b2indep_G_all_240.npz`, `b2indep_G_in_120.npz`, `b2indep_G_in_240.npz`, `b2indep_M20_in_120.npz`, `b2indep_M20_in_120b.npz`, `b2indep_M20_in_240b.npz`, `b2indep_M40_all_240.npz`, `b2indep_M40_in_120.npz`, `b2indep_M40_in_240.npz`, `b2indep_M57_in_120b.npz`, `b2indep_M_in_120.npz`, `b2indep_M_in_240.npz`, `b2indep_tryG.npz`, `b2indep_tryM.npz` | 20 | 0.78 MB | the same cell with an independent program | `b_indep2.py <name> <law> <R> <85 or 40> <cells> <in, all or free> <seed> <periods> <ramp> <pump depths>` | processor | not recorded; stored between 07:06 and 07:22 |
| `model2/second/b_raw/`: `b3_cell_W_G.npz`, `b3_cell_W_G_x2.npz`, `b3_cell_W_M.npz`, `b3_cell_W_M_x2.npz`, `b3_law_G_closed_G.npz`, `b3_law_G_closed_G_x2.npz`, `b3_run_B_G.npz`, `b3_run_B_G_x2.npz`, `b3_run_B_M.npz`, `b3_run_B_M_x2.npz` | 10 | 0.20 MB | closed pumped cells: rates and one slot | `b_closed.py run <cell>:<law>`, on twice the cells with `:2` | graphics processor | 9 to 30 s each |
| `model2/second/b_raw/`: `b3_law_G_loaded_286.npz`, `b3_law_G_loaded_574.npz` | 2 | 0.62 MB | the closed cell with the next gate as its load | `b_loaded.py run 286`, `run 574` | processor | not recorded |
| `model2/second/b_raw/`: `btest_cpu.npz` | 1 | 0.37 MB | tests of the forms of the source end, processor's side | `b_test.py cpu` | processor | not recorded |
| `model2/second/b_scratch/`: `b2_dry.npz`, `b3_run_B_G.npz` | 2 | 35 kB | dry runs with very few periods | not made again | processor | - |
| `model2/second/raw/`: `rate_cell_W_G.npz`, `rate_cell_W_M.npz`, `rate_cell_W_M_x2.npz`, `rate_part5_G_006.npz`, `rate_part5_G_seeds.npz`, `rate_part5_M.npz`, `rate_part5_M_006.npz`, `rate_part5_M_seeds.npz`, `rate_part5_M_step_006.npz`, `rate_run_B_G.npz`, `rate_run_B_M.npz`, `rate_run_B_M_x2.npz` | 12 | 26.10 MB | growth rates of pumped cells: time records | `rate3.py run`, `step`, `fine` | graphics processor | in four jobs of 13 to 81 s |
| `model2/second/raw/`: `t_t5_m_G_1.npz`, `t_t5_m_G_2.npz`, `t_t5_m_M_1.npz`, `t_t5_q_G_1.npz`, `t_t5_q_G_2.npz`, `t_t5_q_M_1.npz` | 6 | 923.21 MB | thermal noise at rest: time records | `tests3.py run t5a`, `run t5b` | graphics processor | 419 s and part of a job of 784 s |
| `model2/second/raw/`: `t_t1_M220.npz`, `t_t1_MC2.npz`, `t_t2bm_G.npz`, `t_t2bm_M.npz`, `t_t2bq_G.npz`, `t_t2bq_M.npz`, `t_t2m_G.npz`, `t_t2m_M.npz`, `t_t2q_G.npz`, `t_t2q_M.npz`, `t_t3_G.npz`, `t_t3_M.npz`, `t_t3b_G.npz`, `t_t3b_M.npz`, `t_t4_G.npz`, `t_t4_M.npz`, `t_t4f_G.npz`, `t_t4f_M.npz`, `t_t7c_G.npz`, `t_t7c_M.npz` | 20 | 85.69 MB | tests T1 to T4 and T7 of the second code: time records | `tests3.py run held`, `run charge`; `tests3b.py run` for `t_t2b*`, `t_t3b*` | graphics processor | 66 s for `held` |
| `model2/second/raw/`: `t7_mG_cpu.npz`, `t7_mGlong_cpu.npz`, `t7_mM_cpu.npz`, `t7_mMlong_cpu.npz`, `t7_oM_cpu.npz`, `t7_pG_cpu.npz`, `t7_pGlong_cpu.npz`, `t7_pM_cpu.npz`, `t7_qG_cpu.npz`, `t7_qGlong_cpu.npz`, `t7_qM_cpu.npz` | 11 | 4.10 MB | test T7: test rows on the processor, compared with the graphics processor | `t7_gpu.py cpu <end> <batch>` | processor | not recorded; stored between 04:20 and 04:44 |
| `model3/design/`: `d1_coarse.npz`, `d1_confirm.npz` | 2 | 19 kB | design program: strip-read arm at the clocks around its nominal clocks | `d1_confirm.py d1_coarse 100 ...`, `d1_confirm.py d1_confirm 200 ...` (all arguments in the `.json` files) | processor | 241 s, 733 s |
| `model3/design/`: `d1_pairs_40.npz`, `d1_pairs_85.npz` | 2 | 49 kB | the same, more clocks | `d1_pairs.py d1_pairs_85 0.85 200 float64 ...`, `d1_pairs_40 0.40 ...` (all arguments in the `.json` files) | processor | 839 s, 834 s |
| `model3/design/`: `d2_tables_40.npz`, `d2_tables_85.npz` | 2 | 25 kB | tables of the analogue unit on 200 cells per half, read by `d2_write.py` | `d2_tables.py d2_tables_85 0.85 200`, `d2_tables_40 0.40 200` | processor | 474 s, 392 s |
| `model3/design/`: `d3_modes.npz`, `d3_table.npz` | 2 | 0.19 MB | arm rows behind predictions: tables on the grid of the rows with noise; program modes | `d3_rows.py table d3_table <seed>`, `d3_rows.py modes d3_modes <seed>` | processor | 97 s, 357 s |
| `model3/design/`: `d3_ana_40.npz`, `d3_ana_40_x.npz`, `d3_ana_85.npz`, `d3_ana_85_x.npz`, `d3_strip_40.npz`, `d3_strip_40_x.npz`, `d3_strip_85.npz`, `d3_strip_85_x.npz` | 8 | 1.30 MB | arm rows behind the predictions for the analogue unit, read by `d3_read.py` | `d3_ana.py <stem> <seed> <friction time> <rows> [strip]` | processor | 1,099 s and 896 s; 252 s and 202 s |
| `model3/design/`: `d3_acc_a.npz`, `d3_hold96.npz`, `d3_ser_a.npz`, `t_loop_noisy_stage.npz` | 4 | 0.60 MB | the loops with the design program | `d3_loop.py <acc, ser or hold96> <stem> <seed> <rows>` | processor | 393 s, 456 s, 590 s, 214 s |
| `model3/design/`: `t_pool200.npz` | 1 | 0.06 MB | check of the grid behind the predictions | `t_pool200.py t_pool200 <seed>` | processor | 332 s |
| `model3/first/`: `tc5_cpu.npz` | 1 | 38 kB | test rows on the processor, compared with the graphics processor | `tests4.py cpu5` | processor | 36 s |
| `model3/recount_first/`: `own3_nf_A85S_40_214.npz`, `own3_nf_A85S_85_214.npz`, `own3_nf_A85_40_214.npz`, `own3_nf_A85_85_214.npz` | 4 | 32 kB | stored rows against the recount's own program | `own3_nf.py cases A85 214`, `cases A85S 214` | processor | about 64 s for each of 22 cases of the strip-read arm |
| `model3/recount_second/`: `part_analogue_slots.npz`, `part_ladder_slots.npz` | 2 | 1.41 MB | every slot of the test rows as the recount read it | `recount3_ladder.py`, `recount3_analogue.py` | processor | 3 s each |
| `model3/recount_second/`: `rerun3_A85S_record.npz`, `rerun3_A85_record.npz`, `rerun3_test_record.npz` | 3 | 32.94 MB | time records of the stored rows that the recount ran again | `rerun3.py A85`, `A85S`, `test` | processor | 664 s, 426 s, 365 s |
| `model3/second/raw/`: `tc4_noise.npz` | 1 | 0.79 MB | thermal noise at rest of arms of three widths | `tests4.py run noise` | graphics processor | not recorded |
| `model3/second/raw/`: `tc5_card.npz`, `tc5_processor.npz` | 2 | 2.07 MB | test rows on both devices | `tests4.py run short`, `tests4.py cpu` | both | 46 s on the graphics processor, 205 s on the processor |

**Which `.npz` files are in the package, and why.** Ten files of the design program, 2.00 MB together: `model2/design/`: `n_A85.npz`, `n_A85_2.npz`, `n_M220_G.npz`, `n_M220_M.npz`, `n_MC2_G.npz`, `n_MC2_G2.npz`, `n_MC2_M.npz`, `q_cand.npz`, `q_known_G.npz`; `model3/design/`: `d3_pool.npz`. A program of the package needs them for numbers of the paper: `model2/design/predict4.py` makes the predictions of Table D2 and of Section 6.2 from the first nine;
`model3/design/d3_pool.py` makes the predictions of Table B11 from `d3_pool.npz`; `model3/design/d4_limits.py` makes the limits of one read (Figure 8(c)) from `d3_pool.npz`, `n_A85.npz` and `n_A85_2.npz`. All three were run on the files of the package and give the stored numbers. The programs of the figures read no `.npz` file of the study.
The other 157 small ones (under 1.5 MB, 42.93 MB together) are left out: no program needs them for a number or a figure of the paper. Five programs of the package need some of them and stop without them, or need the command of the table first: `d2_write.py`, `d3_ana.py`, `d3_read.py`, `d3_modes.py` of `model3/design/` (their results are stored;
the paper does not quote them) and `model3/recount_second/compare3_rest.py` (run `recount3_ladder.py` and `recount3_analogue.py` first).

File names of the other groups (the logs, copies, dry runs and marks by folder and number only):

- Dry runs: `model2/second/b_scratch/` 1, `model2/second/scratch/rows_test/` 1, `model3/design/` 4, `model3/first/` 3, `model3/first/c2_dry/` 17, `model3/first/c2_dry/c2_rows/` 28, `model3/first/c2_dry2/` 19, `model3/first/c2_dry2/big/` 19, `model3/first/c2_dry2/big/c2_rows/` 42, `model3/first/c2_dry2/c2_rows/` 42, `model3/first/dry/` 5, `model3/first/dry/rows/` 13.
- Earlier versions of a report, a program or a result: `model2/first/`: `b_old_stageB_first_0707.json`; `model2/gain/`: `gain2_first_sitting.json`, `three_runs_first_sitting.json`; `model2/recount_second/`: `compare_v1.log`, `compare_v1.py`, `noise_rows_0924.json`, `own_direct_v1.py`; `model3/first/`: `tables_try.txt`; `model3/physics/`: `outer_components3_first_subagent.json`, `p1_levels_85_first.json`, `p1_levels_85_first.out`, `p1_levels_both_first.json`, `p1_levels_both_first.out`; `model3/recount_first/`: `recount3_try1.json`, `recount3_try1.txt`; `model3/recount_second/`: `compare3_rest_v1.log`, `noise3_first.log`, `rerun3_read_v1.log`, `test_compare3_v1.log`; `model3/second/scratch/c2_state_1251/`: `REPORT_C2.md`, `c2_analogue.md`, `c2_first.md`, `c2_looptest.txt`, `c2_recheck.txt`, `c2_report_text.md`, `c2_result3_second.json`, `c2_schema_check.txt`, `c2_stage_numbers.md`, `c2_state.md`, `c2_tables_look.md`.
- Copies: `model2/gain/repeat/` 62, `model2/second/stageA_final/` 4.
- Hash lists of the packages of Parts V and VI and of round 1's folder: `model2/common/`: `part5_package_before.sha256`, `part6_package_before.sha256`, `round1_before.sha256`; `model3/common/`: `part5_package_before.sha256`, `part6_package_before.sha256`.
- Pieces of reports: `model2/first/`: `make_report.py`, `report_text.md`, `report_words.json`; `model2/physics/`: `finish_report.py`, `hash_table.py`, `report_tail.md`; `model2/recount_second/`: `make_report.py`, `report_tables.md`, `report_text.md`; `model2/second/`: `mk_report.py`, `report_template.md`, `report_texts.py`; `model3/design/`: `report_tables.py`; `model3/first/`: `c2_report.py`, `c2_report_text.md`, `final_text4.py`, `final_text4b.py`, `report_text4.md`, `rows_text4.md`; `model3/physics/`: `hash_table3.py`, `make_report3.py`, `report_template.md`, `rule_breaks.md`; `model3/recount_first/`: `make_report3.py`, `notdone3.json`, `pieces3.json`, `pieces3.py`, `report_text3.md`, `verdict3.md`, `verdict3.py`; `model3/recount_second/`: `make_report3.py`, `report_text3.md`, `text_closing.md`, `text_notdone.md`, `text_ownmodel.md`, `text_rulebreaks.md`; `model3/second/`: `c2_build_report.py`, `c2_make_report.py`, `c2_report_text.md`, `c2_report_text2.md`, `c2_report_text3.md`, `make_report.py`, `report_parts.md`, `report_text.md`.
- Records of the searches: `model2/design/`: `opt2_s40a.jsonl`, `opt2_s85a.jsonl`.
- The orchestrating session's own files: `model2/merge/`: `agent_summaries.txt`, `usage_log.txt`; `model2/recount_second/`: `count_sleeps.py`; `model3/merge/`: `round3_main_as_launched_second.js`, `summaries_first.txt`, `summaries_second.txt`, `summaries_side.txt`, `watch_journal.ps1`; `model3/`: `round3_main.js`.
- One-time programs: `model2/first/`: `b_edit.py`, `b_edit_1.json`, `b_edit_2.json`, `b_edit_3.json`, `b_edit_4.json`, `b_edit_5.json`, `b_edit_6.json`, `b_edit_7.json`, `b_edit_make2.py`; `model2/gain/`: `add_run4.py`, `tidy_report.py`, `upd_three.py`, `verify_report.py`, `verify_report2.py`, `verify_report3.py`, `write_hashes.py`, `write_hashes2.py`; `model2/second/scratch/`: `br.py`, `dl.py`, `pc.py`, `s1.py`, `s10.py`, `s11.py`, `s12.py`, `s13.py`, `s14.py`, `s16.py`, `s17.py`, `s18.py`, `s19.py`, `s2.py`, `s20.py`, `s22.py`, `s23.py`, `s24.py`, `s25.py`, `s3.py`, `s4.py`, `s5.py`, `s6.py`, `s7.py`, `s8.py`, `s9.py`, `sch.py`, `v1.py`.
- Small programs to look at stored files: `model2/first/`: `b_look.py`; `model2/gain/scratch/`: `bigs.py`, `centre.py`, `debug1.py`, `debug2.py`, `freq.py`, `hist.py`, `look_chain.py`, `rowtab.py`, `smoke2.py`, `smoke3.py`, `tenlines.md`, `tolmax.py`, `verify4.py`; `model2/gaincheck/`: `prof.py`; `model2/recount_first/`: `look_layout.log`, `look_layout.py`; `model2/recount_second/`: `look_driver.log`, `look_driver.py`, `look_layout.py`; `model2/second/b_scratch/`: `s1.py`, `s10.py`, `s11.py`, `s12.py`, `s2.py`, `s3.py`, `s5.py`, `s7.py`, `s8.py`; `model2/second/scratch/`: `g1.py`, `k1.py`, `pt.py`, `r1.py`, `r2.py`, `r3.py`, `r4.py`, `show_law_ref.py`, `t3why.py`, `t5q.py`, `t5r.py`; `model3/recount_first/`: `look_driver.py`, `look_layout3.py`; `model3/recount_second/`: `look_driver3.log`, `look_driver3.py`, `look_layout.log`, `look_layout.py`; `model3/second/scratch/`: `bits_check.py`, `low_density.py`, `show_row.py`.
- Files marked as wrong or not used: `model2/recount_first/`: `own2_noise_version2_faulty.json`, `own2_noise_version2_faulty.log`; `model2/recount_second/`: `WRONG_drain_own2_P6D-G.json`; `model3/design/`: `d3_ana_85.log`, `d3_pool_rows.log`, `kern_not_used.cs`.
- State file of the lock of the graphics processor: `model2/common/`: `gpu.last`.
- Start scripts, job lists and marks: `model2/gain/` 4, `model2/gain/logs/` 82, `model2/recount_second/` 2, `model3/second/scratch/` 1.
- Logs, and tables in the folders `logs/`: `model2/design/` 30, `model2/first/` 28, `model2/gain/logs/` 34, `model2/recount_first/` 2, `model2/recount_second/` 48, `model2/second/b_logs/` 24, `model2/second/logs/` 19, `model3/design/` 15, `model3/first/` 15, `model3/physics/` 17, `model3/recount_first/` 12, `model3/recount_second/` 4, `model3/second/logs/` 14.
- Logs that repeat a result file: `model2/design/` 4, `model2/first/` 12, `model2/gaincheck/logs/` 2, `model2/physics/` 1, `model2/recount_second/` 2, `model3/design/` 11, `model3/first/` 1, `model3/physics/` 2, `model3/recount_first/` 2.
- Empty files: `model2/design/` 29, `model2/gaincheck/logs/` 2, `model2/recount_second/` 2, `model3/design/` 2, `model3/recount_first/` 2.

### 2.6 Programs that need a file that is not in the package

Every module that a program of `model2/` and `model3/` imports is in the package. The programs that want arrays of the reduced rows are named in section 2.3, those that want hash lists in section 2.1. These programs also want a wave file or another file of section 2.5:

- **Do not start these in the package itself**: `model2/second/b_result.py`, `rate3.py read`, `tests3.py read t5`, `b_diff.py`; `model2/recount_second/own_read.py`; `model3/second/tests4.py read`. Without the wave files they do not stop, but write a stored result anew with less in it or with nothing: `stageB_second.json`, `b_phasors.json` and
  `b_logs/b_tables.md`; `rate3.json`; `tests3_t5.json`; `b_diff.json`; `own_read.json`; `tests4.json` and `logs/tests4.md`. All programs of the package write their results into their own folder, over the stored ones: work in a copy;
- wave files of `model2/second/b_raw/` and `raw/`: the `show` and `read` steps of `b_pump.py`, `b_diag.py`, `b_shape.py`, `b_closed.py`, `b_loaded.py`, `b_held.py`, `b_check.py`, `tests3.py`, `tests3b.py`, `t7_gpu.py`; `model2/recount_second/` `stageB_recount.py`, `recount_held.py`, `proof_B.py`; `model3/recount_second/` `noise3.py`,
  `rerun3_read.py`. The rates of `stageB_recount.py` can be counted again from `b_phasors.json` (section 2.9);
- the processor's side of a test on both devices, which the first command of the same program makes: `model2/first/t7_card_cpu.py`, `model2/second/b_test.py`, `model3/first/tests4.py`;
- a piece of a report or an earlier version of a result: `model3/first/tables4.py report`, `model3/second/c2_final.py`, `model3/recount_second/test_compare3.py`, `model2/second/scratch/s21.py`, `model2/first/b_compare_old.py`;
- the time of a file: `model3/recount_first/check_rows3.py` and `model3/recount_second/check_rows3.py` also check that the tables, cases and thresholds were stored before the rows that use them were run. In a copy the files have other times, so these checks fail (52 of 270,684 values; 1 of 49 tests). The times of the study stand in `model3/merge/model3_files.sha256`.

### 2.7 The orchestrating session's summaries

`model2/RESULT_ROUND2.md` and `model3/RESULT_ROUND3.md` are what the author was shown after each round. They are in the package as they are; they are not sources, and the reports and result files count where they differ. `RESULT_ROUND2.md` is not in the study's list `model2/merge/model2_files.sha256`, which was made before it was
finished, and it was corrected in three places after it was first sent (its text says where, at 21:45 and 22:55 on 24 December). The package has it as it was at the end: 18,495 bytes, SHA-256 `d8887842a2e2de86bc85e804d99840392ddd97567d15993066da12c451ea8212`. `RESULT_ROUND3.md` has the hash of the study's list. Links in the two files to folders outside `model2/` and `model3/` lead to places that are not in this package.

### 2.8 Logs that are in the package (391 files, 1.69 MB)

Chosen as in section 1.5.

- `model2/design/`: `d4_graded.log`, `predict4.log`;
- `model2/first/`: `b_again_card.log`, `b_again_cpu_G2.log`, `b_b2_run.log`, `b_check2.log`, `b_checks1.log`, `b_checks6.log`, `b_compare.log`, `b_compare_old.log`, `b_cons_166.log`, `b_cons_332.log`, `b_cons_old_166.log`, `b_cons_old_332.log`, `b_diff.log`, `b_diff2.log`, `b_indep.log`, `b_indep2_old_way_r0.log`, `b_indep2_old_way_r20.log`, `b_indep2_r0.log`, `b_indep2_r20.log`, `b_indep2g_G.log`, `b_indep2g_M.log`, `b_lost.log`, `b_lost3.log`, `b_lost3b.log`, `b_make.log`, `b_make2.log`, `b_onset_b3.log`, `b_profile_cpu.log`, `b_profile_cpu2.log`, `b_rows_run.log`, `b_spec.log`, `b_spec2.log`, `b_spec3.log`, `b_verify.log`, `b_wire2.log`, `b_wire2b.log`, `b_wire_rates.log`, `b_wire_slots.log`, `fit_check.log`, `rows_bridge.log`, `rows_old.log`, `rows_setsA.log`, `rows_t9_kap1.log`, `rows_test_a.log`, `rows_tune.log`, `verify.log`;
- `model2/gain/logs/`: `chain_A85_40_bigs.log`, `check_A85.log`, `cma_A.log`, `gw_test2.log`, `gw_test3.log`, `gw_test4.log`, `r0_bridge.log`, `r1_half.log`, `r3_round1.log`, `r5_load.log`, `slope_40.log`, `slope_60.log`, `slope_A.log`, `slope_C.log`, `slope_D.log`, `slope_F.log`, `slope_S.log`, `slope_V.log`, `slope_W3.log`, `survey_1.log`;
- `model2/gaincheck/logs/`: `c1_best_a.log`, `c1_p5r0_a.log`, `c1_p5r20_a.log`, `c1_p5r57_a.log`, `c1_p5side_a.log`, `c1_runs_a.log`, `c2_e_main_a.log`, `c2_e_main_b.log`, `c2_f_lawM_150.log`, `c2_f_main_100.log`, `c2_f_main_200.log`, `c3_graded_48.log`, `c3_rest_48.log`, `fd2_test_100.log`, `fd2_test_240.log`, `fd2_test_240f.log`, `lin2.log`, `s2_c1_best_b.log`, `s2_c1_p5r57_b.log`, `s2_c1_slots_closed.log`, `s2_c1_slots_loaded.log`, `s2_c2_e_main_c.log`, `s2_chain_a.log`, `s2_end_checks.log`, `s2_fd3_edge.log`, `s2_fd3_len.log`, `s2_fd3_main.log`, `s2_fd3_main_b.log`, `s2_fd3_tau.log`, `s2_fdw_noise.log`, `s2_fdw_size.log`, `s2_fdw_test.log`, `s2_grow_D5.log`, `s2_grow_F84.log`, `s2_half_test.log`, `s2_half_test2.log`, `s2_halfload_test.log`, `s2_load_noise_failed.log`, `s2_load_noise_failed2.log`, `s2_load_noise_failed3.log`, `s2_mid_555.log`, `s2_mid_a.log`, `s2_more2_dt.log`, `s2_more2_other.log`, `s2_more2_read.log`, `s2_more2_size.log`, `s2_more2_steady.log`, `s2_pre.log`, `s2_row_fine1.log`, `s2_row_key1.log`, `s2_row_key2.log`, `s2_row_spread2.log`, `s2_row_t40.log`, `s2_search_A2.log`, `s2_search_B80.log`, `s2_search_D5.log`, `s2_search_F84.log`, `s2_search_L1.log`, `s2_search_L2.log`, `s2_search_L3.log`, `s2_side.log`, `s2_t0_algebra_repeat.log`, `s2_verify_A2g35_elem.log`, `s2_verify_A2g35_grids.log`, `s2_verify_B80_elem_a.log`, `s2_verify_B80_grids.log`, `s2_verify_D5_break.log`, `s2_verify_D5_elem_a.log`, `s2_verify_D5_grids.log`, `s2_verify_D5_tau.log`, `s2_verify_F84_break.log`, `s2_verify_F84_elem_a.log`, `s2_verify_F84_elem_b.log`, `s2_verify_F84_grids.log`, `s2_verify_F84_slot.log`, `s2_verify_F84_tau.log`, `s2_vload_L3_grids.log`, `s2_vload_L3_grow.log`, `s2_vload_L3_slot.log`, `t0_algebra.log`, `t1_a.log`, `t1_b_smoke.log`, `t1_c.log`, `t1_d.log`, `t1c_channel.log`;
- `model2/physics/`: `endcheck_1.out`, `endcheck_2.out`, `kin_ft_rest.out`, `q1_fluid_arm.out`, `q1_fluid_t4.out`, `q1_kin_a85.out`, `q1_kin_t4.out`, `q1_lin.out`, `q1_poles.out`, `q2_lin.out`, `q3_batch1.out`, `q3_batch2.out`, `q3_batch3.out`, `q3_energy.out`, `q3_linT.out`, `q3_linT2.out`, `q3_linT3.out`, `q3_phase.out`, `q3_test_lin.out`, `q4_finite.out`, `q4_finite2.out`, `q4_kappa_fluid.out`, `q4_patch_test.out`, `q4_patch_test2.out`, `q5_components.out`, `q5_strip.out`, `q7_2d.out`, `q7_final.out`;
- `model2/recount_first/`: `check_rows2.log`, `compare2.log`, `compare2b.log`, `compare_b.log`, `compare_b2.log`, `compare_lane_c.log`, `critical_speed.log`, `end_checks.log`, `growth2.log`, `local_noise.log`, `local_noise_2.log`, `noise2.log`, `noise_rest.log`, `own2_diag.log`, `own2_diag2.log`, `own2_nf2_grid.log`, `own2_nf2_wrong.log`, `own2_nf_1.log`, `own2_nf_2.log`, `own2_nf_law.log`, `own2_nf_tau.log`, `own2_noise_A40.log`, `own2_noise_A85.log`, `reader_plain.log`, `recount2.log`, `rerun_nf_all.log`, `rerun_nf_extra.log`, `rerun_nf_extra2.log`, `rerun_nf_wrong_part1.log`, `rerun_nf_wrong_part2.log`, `tables2.log`, `test_reader2.log`;
- `model2/recount_second/`: `check_rows.log`, `compare.log`, `compare_rest.log`, `compare_stageB.log`, `driver_direct_M.log`, `end_checks_final.log`, `look_drift.log`, `look_otherreads.log`, `look_readends.log`, `look_source_flow.log`, `make_recount.log`, `noise_rows.log`, `noise_streams.log`, `own2_P6N-G_240.log`, `own2_soft_widths.log`, `own2_switch.log`, `own_direct_P6D-M.log`, `own_direct_switch_P6N-G_bit0.log`, `own_read_3.log`, `own_replay_P6N-G_bit0.log`, `own_rest_quarter.log`, `own_row_by_row_P6N-G_bit0.log`, `stageB_recount.log`, `test_hread.log`;
- `model2/second/b_logs/`: `repeat_drive3_check.log`;
- `model2/second/logs/`: `chain1.log`, `chain9.log`, `ctl.log`, `tests3_run_held.log`, `tests3_run_t5a.log`;
- `model3/design/`: `d1_why.log`, `d1_write.log`, `d2_tables_40.log`, `d2_tables_85.log`, `d2_write.log`, `d3_early.log`, `d3_modes.log`, `d3_pool.log`, `d3_strip_write.log`, `d3_write.log`, `d4_limits.log`, `d5_circuits.log`, `d5_write.log`, `end_checks_3.log`, `lin3.log`, `t_leap_100.log`, `t_noise.log`, `t_pool200.log`;
- `model3/first/`: `c0.log`, `c2_run1.log`, `c2_run3.log`, `c2_tables.log`, `loop_cpu.log`, `plan_check.log`, `verify4.log`;
- `model3/physics/`: `endcheck2.out`, `lane2.log`, `lev_076_40_iso.out`, `lev_076_40_p0.out`, `lev_076_40_p1.out`, `lev_076_40_p1_tenth.out`, `lev_076_85_iso.out`, `lev_076_85_p0.out`, `lev_076_85_p1.out`, `lev_076_85_p1_tenth.out`, `levs_076_40_p1.out`, `levs_076_85_p1.out`, `p1_ladder.out`, `p1_levels.out`, `p1_memory.out`, `p1_more2.out`, `p1_steady.out`, `p1_tnoise.out`, `p2_field.out`, `p2_float_40.out`, `p2_float_85.out`, `p2_numbers.out`, `p2_slow.out`, `p2_stage.out`, `p3_band.out`, `p3_budget.out`, `p3_constant.out`, `p3_constant2.out`, `p3_converter.out`, `p3_drift.out`, `p3_drift2.out`, `p3_reader.out`, `p4_components.out`, `p4_components2.out`, `p4_line.out`, `rep_a85_076_85_p1.out`, `runs_a85_076_40_p1.out`, `runs_a85_076_85_p1.out`, `runs_a85_100_40_p1.out`, `runs_a85_100_85_p1.out`, `runs_a85s_068_40_p1.out`, `runs_a85s_072_40_p1.out`, `runs_a85s_072_85_p1.out`, `runs_a85s_076_40_iso.out`, `runs_a85s_076_40_p0.out`, `runs_a85s_076_40_p1.out`, `runs_a85s_076_40_p1_rare.out`, `runs_a85s_076_40_p1_slow.out`, `runs_a85s_076_40_p1_strip60.out`, `runs_a85s_076_40_p1_tenth.out`, `runs_a85s_076_85_iso.out`, `runs_a85s_076_85_p0.out`, `runs_a85s_076_85_p1.out`, `runs_a85s_076_85_p1_rare.out`, `runs_a85s_076_85_p1_slow.out`, `runs_a85s_076_85_p1_strip60.out`, `runs_a85s_076_85_p1_tenth.out`, `runs_a85s_080_85_p1.out`, `runs_a85s_082_40_iso.out`, `runs_a85s_086_85_iso.out`, `runs_a85s_100_40_p1.out`, `runs_a85s_100_85_p1.out`, `t_cooling.out`, `t_field_grid.out`, `t_float_lin.out`, `t_line.out`;
- `model3/recount_first/`: `check_rows3.log`, `compare3.log`, `compare3b.log`, `coverage3.log`, `coverage3b.log`, `cuts3.log`, `end3.log`, `every_row3.log`, `noise3.log`, `noise_rest3.log`, `own3_grid.log`, `own3_noise_A85S.log`, `pairs3.log`, `reader_plain3.log`, `rerun3_held.log`, `rerun3_wrong.log`, `rerun3_wrong2.log`, `schema3.log`, `tables3.log`, `tables3b.log`, `test_reader3.log`;
- `model3/recount_second/`: `check_rows3.log`, `check_text3.log`, `compare3.log`, `compare3_rest.log`, `end_checks3.log`, `make_corrected3.log`, `make_recount3.log`, `mean_shift3.log`, `noise3.log`, `own3_A85S_0.40.log`, `own3_A85S_0.85.log`, `own3b_A85S.log`, `prove_labels3.log`, `recount3_analogue.log`, `recount3_ladder.log`, `rerun3_A85.log`, `rerun3_A85S.log`, `rerun3_read.log`, `test_compare3.log`, `test_planted3.log`, `test_reader3.log`;
- `model3/second/logs/`: `c2_job1.log`, `c2_job3.log`, `c2_job4.log`, `c2_job5.log`, `c2_job6.log`, `c2_job7.log`, `c2_job8.log`, `c2_job9.log`, `c2_tables.log`, `g340_g785.log`, `g385_1.log`, `g740_hs85.log`, `hs.log`, `tc4_g340_1.log`, `tests4_short.log`.

### 2.9 Checks of stage 2 (25 December 2026)

- **Copies**: 1,644 files with the SHA-256 of the study's file. The study's file of every one of the 1,991 files has the hash of the study's own list (`RESULT_ROUND2.md` and the two lists themselves are in no list).
- **Path changes** (checked by a program that shares no code with the one that made the change, as in stage 1): 130 programs have the same syntax tree as in the study except for 184 path expressions, 20 added `import os` and 5 sentences; each expression names the same file or folder. In 53 other files only lines with the prefix differ
  (172 of 5,365 lines), in 12 `.json` files only 12 path strings (55,935 values compared).
- **Reduced row files**: read with every number as text: 4,038,343 values are the study's, digit by digit; 3,492,022 numbers are replaced by `null` at the places named in section 2.3; only the arrays named there are missing.
- **The blind recounts**, run again on the rows of the package from a copy: `model2/recount_first/` `recount2.py`, `growth2.py`; `model2/recount_second/recount.py` (both parts), `make_recount.py`; `model3/recount_first/recount3.py`; `model3/recount_second/` `recount3_ladder.py`, `recount3_analogue.py`, `make_recount3.py` (the last without its
  check of `y` against the two ends in the rows with noise). 16,085 whole numbers and 32,758 decimal numbers compared with the stored results: every one is equal to the last bit.
- **The recount of the second code's growth rates** (`model2/recount_second/stageB_recount.py`), with its own functions, from the phasors in `model2/second/b_phasors.json` (8 digits) in place of the wave files: 712 rates, largest difference 1.1e-07 per ps (its other estimates of the same rates to 5e-07; the one estimate without its cut for data that lie nearly on a line needs all digits of the wave files and cannot be repeated for 256 of the rates); 69 cases of Part V's cell, the same 35 onsets to 3e-10; 32 rates of the closed cells to 5e-10.
- **Rows run again** from a copy on the processor, without noise, 17 slots. The final arm (round 2, stage A), both rows of bits, at 0.85 ps and at 0.40 ps: first code largest difference from the stored outputs 6.6e-13 (65 s), second code 7.0e-13 (813 s). Round 3, group 0 of the set G3-85 (three arms on one read) and of the set HS-85 (two strip-read
  arms): first code 6.7e-13 (128 s), second code 6.7e-13 (1,560 s); the levels of all 16 counted slots are decoded rightly with the stored axis and thresholds. All these differences are the rounding of the stored values (12 digits or decimals).
- **The other programs**, each once on a small stored case, on the processor. Design: `model2/design/core2.py` (the wave for unequal bits, speed and density of five cases on 100 and 200 cells, `chk400.json`): equal to the last bit; `model3/design/d1_confirm.py` (the strip-read arm at the clock 0.236, `d1_coarse.json`): 53 numbers, largest difference 1e-16; `predict4.py`: 2,092 numbers, all equal to the last bit;
  `d3_pool.py`: 394 numbers, all equal to the last bit; `d4_limits.py`: 586 numbers, all equal to the last bit. Kinetic: `model2/physics/q1_kin.py` (the final arm at 0 K, lengths times 0.914, three clocks): equal to the last bit; `model3/physics/r1.py` (the final arm at 353 K with its own heat, lengths times 0.76, `rep_a85_076_85_p1.json`): 1,106 numbers, all equal to the last bit. Gain: `model2/gain/gfast.py` (the best closed cell at 0, 0.95 and
  1.0 of its voltages, 63 cells, `check_best_E85.json`): three rates equal to the last bit; the checker's `model2/gaincheck/s2_half.py` (cell D5 at four voltages, 84 cells, `s2_verify_grids_D5.json`): four rates, largest difference 3e-09 per ps.
- **The lanes' own readers and table makers that work here** (section 2.3 and `model2/gain/make_gain2b.py`, `make_answers2.py`, `model3/design/d5_write.py`, `model3/physics/p4_components2.py`): 117,267 numbers compared with the stored results: every one is equal to the last bit.
- **The data behind the paper's figures**: the two programs that collect them from the study's files (111 files are named in their lists) were run on the files of the package and gave the same two data files byte for byte; the 143 numbers of the scale drawings stand in the package's files as the drawings say.

## Stage 3: the documents, the recount and the figures

Put together on 25 December 2026, after the paper's second draft. Sections, tables and figures of the paper are named by that draft's numbers, here and in the parts above.

### 3.1 Files written for the package

| file | what it is |
|---|---|
| `README.md`, `MODEL.md` | the way through the package; the model as the two codes have it |
| `unpack.py` | Part VI's program of the same name; one sentence of its head is changed |
| `recount/recount.py`, `compare_recount.py`, `paper_values.json` | the recount of the paper's tables from the stored rows, built on the readers of the eight blind recounts (its head says which part comes from where), and its comparison with both codes' results and with the paper as printed |
| `recount/recount.json`, `recount.log`, `compare_recount.log` | what the two programs wrote and printed |
| `recount/rerun_row.py`, `compare_json.py` | tools for a reader: stored rows of the final arm run again; two result files set beside each other |
| `figures/README.md` | how the figures are made again |
| `PROVENANCE.md`, sections 5 and 6 | these files; the known slips of the orchestrating session's summaries |

### 3.2 The figures (30 files, byte for byte)

`figures/drawings/src/`, `figures/plots_a/src/` and `figures/plots_b/src/` are the folders in which three subagents kept the programs and data of the pictures, as they were after the last change of the pictures (25 December 2026, 04:01). Left out: the pictures, which stand with the paper; earlier versions; the folders
with trial pictures; the makers' reports, notes and draft captions.

### 3.3 What was changed in the files of stages 1 and 2

| file | change |
|---|---|
| `model3/design/improvement.json`, `model3/design/d5_write.py` | the note of section 2.4 names Table 14 and Figure 11 (d) of the paper; it named Table 15 of a draft |
| this file | section 2.4: the same, and the data of Figure 11 are named; section 2.5: Section 6.2 in place of Section 6.3; the date in the first line |
| `PROVENANCE.md` | sections 5 and 6 added at the end; sections 1 to 4 as they were |

Every other file has the hash that it had when stage 2 ended.

### 3.4 Checks of stage 3 (25 December 2026)

- **The recount** against both codes' own result files: 3,231 whole and 4,847 decimal numbers, 0 differences (largest relative difference 2.5e-9). Against the paper as printed (18 tables, 15 sentences): 1,734 numbers, 0 differences.
- **The commands of `README.md`**, run from a working copy that `unpack.py` had made of the packed package: the results stand there. The two arms of the half adder run again on the processor differ from the stored outputs by at most 6.3e-13 (first code, 51 s) and 6.1e-13 (second code, 780 s).
- **Two readers of the blind recounts of round 3** on the same copy: 18,548 numbers, every one equal to the last bit. The strip-read arm in the design program: 53 numbers, largest difference 1.1e-16. The final arm in the kinetic program: 1,246 numbers, all equal.
- **`MODEL.md`** was read twice against the modules of round 3. A script checked that the 68 files and 150 functions, classes and constants it names exist, and worked out 43 of its numbers again from the modules.
- **The figures**: both data files were made again from the rows of the package, byte for byte the same; 146 numbers of the drawings agree with the stored files they name; the traces of Figure 6 were computed again, 28 arrays equal; all thirteen pictures were rendered again: twelve equal the printed ones in every pixel, and in
  Figure 4 116 pixels differ by 1 of 255.
- **The summaries** of the orchestrating session: 486 numbers of their tables beside the recount, 9 differ in the last digit (`PROVENANCE.md`, section 6).

## Stage 4: after the last check of the paper

Put together on 25 December 2026, when the text of the paper was final. Its sections, tables and figures still have the numbers of the second draft. Its references were numbered anew; the package names none of them but those in the quoted Section 12 (`README.md`).

### 4.1 A run that is not part of the study: `model2/edge_check/` (6 files)

On 25 December 2026 a subagent that checked the facts of the paper's text ran the design program of round 2 for the final arm with other widths of the gate edges than the study's 10 nm. Its role allowed no model run, and nobody had planned this one. The paper names the result in Appendix A.3, so the two scripts and their three
outputs are here. They come from the checker's folder, not from the study's. The outputs are byte for byte; each script has one changed line, the path of the design program (as in section 2.1). `README.md` in the folder was written for the package. The subagent that put the folder into the package ran both scripts once more from
here on the processor (3.5, 68 and 107 s): all 200 printed numbers came out the same. No second program has repeated the run.

### 4.2 What was changed in the files of stages 1 to 3

| file | change |
|---|---|
| `model3/PLAN3.md` | one sentence (section 2.4) |
| this file | the head of stage 2's part and section 2.4: four files in place of three; the first paragraph: the sentence on the recounts; this part |
| `README.md` | the run of 4.1 in three places; the sentence of the plan; where the numbers of Table 2 come from; how many subagents put the package together; Section 12 of the paper in its final words |
| `PROVENANCE.md` | how to read the tables: what "blind recount" covers; section 5: the run of 4.1, and a pointer to it at the head of section 3; "its author" for a subagent in two places is now "the subagent" |
| `MODEL.md` | section 3: a pointer to `model2/edge_check/`; section 13: the rule for a clock in the contact test in full (it had left out the speed of the slowest wave, as a draft of the paper's Section 5.4 had), and that of round 1 |
| `recount/compare_recount.py` | the sentence of the paper's Section 2.1 on half the noise, as the final text has it: the smallest and the largest F of all sets, 3.2 and 7.4 (before: of the contacts of 100 to 200 ohm um, 3.2 and 5.5) |
| `recount/paper_values.json`, `compare_recount.log` | made again from the final text. One cell differs from before: the row of Table 2 with 150 ohm um in the path now prints waves (they come from held states, which the recount does not cover) |

Every other file has the hash that it had when stage 3 ended.

### 4.3 Checks of stage 4 (25 December 2026)

- **`model2/` and `model3/` against the study**, all files, as in section 2.9: 1,644 copies equal byte for byte; 130 programs and 12 `.json` files that differ by a path only; 52 other files in which only lines with a path differ (169 of 5,040 lines); 149 reduced row files with 4,038,343 values digit by digit; the four files of section 2.4 equal outside
  the places named there. The scripts of `model2/edge_check/` have the syntax trees of the checker's files but for the path.
- **The recount** against both codes' own result files: 3,231 whole and 4,847 decimal numbers, 0 differences; against the final text: 1,734 numbers (18 tables, 15 sentences), 0 differences.
- **`MODEL.md`**: the 70 files and 150 functions, classes and constants that it names exist, and 43 of its numbers were worked out again from the modules.
- **The packed form**, made as for the repository, checked, unpacked as a reader would do it: 1,645 packed files, none different. In that copy the recount and its comparison, the data of the figures (146 numbers of the drawings; both data files byte for byte) and the first script of `model2/edge_check/` were run again.
- **No section number of the earlier study** stands in any file of the package. Every text file was searched for such numbers, and every place that speaks of that study was read.

## Stage 5: after the check of the files that enter the repository

Put together on 25 December 2026. A subagent had read the files that enter the repository with the paper, this package among them, beside the final text. Another subagent applied its five findings on the package here.

### 5.1 What was changed in the files of stages 1 to 4

| file | change |
|---|---|
| the four files of section 1.7 | the model name of the graphics card |
| this file | the head of stage 1's part: 1,700 files byte for byte in place of 1,702, and the four files; one sentence in section 1.2 and two in section 1.6; section 1.7; this part |
| `README.md` | "What is needed": the programs that write file names with the Windows separator; "What is not in the package": the task texts of the subagents; who made these last corrections |
| `PROVENANCE.md` | section 6: the first row says which F the paper's tables print; the row on line 119 of `model2/RESULT_ROUND2.md` gives the times of the second code too |
| `recount/paper_values.json`, `compare_recount.log` | made again from the final text. Only the SHA-256 of the text differs from before; every value is the same |

Every other file has the hash that it had when stage 4 ended.

### 5.2 Checks of stage 5 (25 December 2026)

- **`contact/` and `model/` against the study**, all files, as in section 1.6: 1,700 copies equal byte for byte; 164 programs and 2 `.json` files that differ by a path only; 23 other files in which only lines with a path differ (40 of 6,011 lines), and in two of them the line of section 1.7; 39 reduced row files with 1,655,472 values digit by digit. In the four files
  of section 1.7 no other line differs, and in `timing.json` all other 85 values are equal. **`model2/` and `model3/`** were compared once more as in section 4.3, with the same result.
- **The recount** against both codes' own result files: 3,231 whole and 4,847 decimal numbers, 0 differences; against the final text: 1,734 numbers (18 tables, 15 sentences), 0 differences.
- **The name of the card**: all 3,972 files were searched for it, the `.npz` files too. None has it.
- **The packed form**, made as for the repository, checked, unpacked as a reader would do it: 1,645 packed files, none different. In that copy the recount and its comparison were run again.
