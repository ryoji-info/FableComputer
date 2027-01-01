# Changes from the study

The package was assembled on 28 and 31 December 2026 and on 1 January 2027 by AI agents (Claude Opus 5.6) from the study folder of Part VIII (`<work folder>\part8` below), keeping its layout: `model/` is the model work of round 1, `cloud/` holds what came from the author's cloud tasks. This file has one part for each stage of the assembly; the later stages changed some of what the earlier ones had built, and say what. Every file was copied byte by byte and checked by SHA-256 before any change. No numerical code and no stored number is changed anywhere, and no row file is reduced. In the repository the `.json` files are stored gzip-compressed.

## Stage 1: the study folders (28 December 2026)

Of the 4,045 files of `model/`, 2,894 are in the package: 1,907 byte for byte, and 987 in which an absolute path of the study's computer is replaced by a relative one, or a name is taken out (sections 1.2 to 1.5). The other 1,151 are left out by groups (section 1.7). `PROVENANCE.md`, this file and `figures/README.md` were written for the package. This is the state at the end of stage 1. **Stage 2 took 70 more files of `model/` in, added `cloud/`, and changed seven files** (Sections 2.1 and 2.3): `model/` now has 2,964 files, 1,961 of them byte for byte those of the study.

### 1.1 How the folders lie, and what a reader puts beside the package

The package's top folder takes the place of `<work folder>\part8`, and the folder that holds the package takes the place of `<work folder>`. The programs look there for earlier packages of the series, in their plain, unpacked form (every `.json.gz` unpacked):

| what | where the programs look for it | what needs it |
|---|---|---|
| Part VII's package `fable-model-mirrorarm` | a folder named `part7` beside this package (a copy, or a link: `mklink /J part7 fable-model-mirrorarm` on Windows, `ln -s fable-model-mirrorarm part7` elsewhere) | the first code (`model/first/arms8.py` reads `part7/model3/common/plan3_values.json`), so also its recount's reruns; tests of both codes and of both recounts against Part VII's rows; `model/design/p7codes.py`; `model/physics/p4_lines8.py`; `model/physics/p7/a85.py` |
| Part VI's package `fable-model-driftgate` | beside this package, or where the environment variable `DRIFTGATE` says | the second code on the processor (`model/second/cell4.py`) and the same file of its recount |
| Part IV's package `fable-model-parametron` | beside this package, or where the environment variable `PARAMETRON` says | `model/pump/collect_pump3.py` (compares `model/pump/u1_r1_rerun.out` with Part IV's stored output). The pump lane's own programs hold what they took from Part IV as files `p4_*.py` |
| Part III's package `fable-model-ternary` | beside this package, or where the environment variable `TERNARY` says | `model/arch/work8.py`, `model/check/c1_workload.py` |

The name `part7` is needed because the first code's files are in the package byte for byte: the head of each of its 878 row files names the SHA-256 of `arms8.py`, `cell8.py` and `fast8.py`. Two installations of Python were used in the study; where a program starts another program, it now calls `python`.

### 1.2 Programs: absolute paths replaced (54 files, 68 lines)

These programs held absolute paths of the study's computer. In code, each such path is now an expression that starts from the folder of the program itself (`os.path.dirname(os.path.abspath(__file__))`); in a comment, a printed sentence or a text it is written relative to the package's top folder. "+ os": `import os` was added in front of the program's first import, on the same line. "words": a path or a name in a sentence or a comment. The number before the semicolon counts changed lines.

| folder | files (lines; what) |
|---|---|
| `model/arch/` | `work8.py` (1; 1 path) |
| `model/check/` | `c1_workload.py` (4; 4 paths), `c2_net.py` (1; 1 path), `c5_text.py` (2; 2 paths), `c6_audit.py` (4; 3 paths, + os) |
| `model/design/` | `g_common.py` (1; words), `g_read.py` (1; 1 path), `g_run.py` (2; words), `p7codes.py` (1; 1 path) |
| `model/design/p7/` | `lin.py` (1; 1 path), `lin2.py` (1; 1 path) |
| `model/err/` | `data8.py` (2; 3 paths), `g_chain.py` (1; words), `g_cpujobs.py` (1; words), `g_cpuseq.py` (1; words), `g_multi.py` (1; words), `g_pack.py` (1; words) |
| `model/merge/` | `compare8.py` (1; 1 path) |
| `model/physics/` | `chain8.py` (1; words), `endcheck8.py` (3; 7 paths), `make_report8.py` (1; words), `p1_compare8.py` (1; 1 path), `p4_lines8.py` (1; 1 path) |
| `model/physics/p7/` | `a85.py` (1; 1 path), `p4_components.py` (1; words), `p4_components2.py` (1; words), `q5_components.py` (1; words) |
| `model/pump/` | `collect_pump3.py` (1; 1 path), `u0_record.py` (1; 1 path), `u2_ladders3.py` (1; words), `u4_energy.py` (1; 1 path), `u4_energy2.py` (1; 1 path), `u4_energy3.py` (1; 1 path) |
| `model/recount_first/blind/` | `rows_in.py` (1; 1 path), `selftest8.py` (1; 1 path) |
| `model/recount_first/` | `check_claims8.py` (1; 1 path), `check_report8.py` (1; 1 path), `compare8.py` (1; 1 path), `extra_checks8.py` (1; 1 path), `manifest.py` (1; 1 path), `rerun8.py` (1; 1 path), `rows_in.py` (1; 1 path), `selftest8.py` (1; 1 path), `tests_again8.py` (3; 3 paths) |
| `model/recount_second/` | `check_tests.py` (1; 1 path), `noise_law_check.py` (2; 1 path, + os), `plain8.py` (1; 1 path), `rerun8.py` (1; 1 path), `rows_in.py` (1; 1 path) |
| `model/recount_second/engine/` | `card8.py` (1; words), `cell4.py` (1; 1 path) |
| `model/second/` | `card8.py` (1; words), `cell4.py` (1; 1 path), `tests8.py` (1; 1 path) |

### 1.3 The plan, reports, notes, job lists and launchers (41 files, 105 lines)

In these files the prefix `<work folder>\part8\` was cut off, so that a path reads from the package's top folder (`model\first\REPORT.md`). Other folders of the work folder read `..\`, the Python programs of the computer `python`. "name": see section 1.5.

| file | lines changed |
|---|---|
| `model/PLAN8.md` | 4 (paths, name) |
| `model/check/FOR_THE_PAPER.md` | 1 (paths) |
| `model/check/REPORT.md` | 1 (name) |
| `model/check/report_text.md` | 1 (name) |
| `model/common/result_schema8.md` | 1 (paths) |
| `model/design/list2.txt` | 20 (paths) |
| `model/design/list3.txt` | 6 (paths) |
| `model/design/list4.txt` | 7 (paths) |
| `model/design/list5.txt` | 8 (paths) |
| `model/design/notes_g.md` | 1 (name) |
| `model/err/REPORT_G.md` | 2 (name) |
| `model/err/card/f8x512.log` | 2 (name) |
| `model/err/card/t4a1.log` | 1 (name) |
| `model/err/card/t4a2.log` | 1 (name) |
| `model/err/card/t4c1.log` | 1 (name) |
| `model/err/card/t4c2.log` | 1 (name) |
| `model/err/card/t6x384.log` | 1 (name) |
| `model/err/card/t8x512.log` | 2 (name) |
| `model/err/notes.md` | 1 (paths) |
| `model/err/notes_g.md` | 2 (paths, name) |
| `model/first/HANDOVER8.md` | 1 (paths) |
| `model/first/notes.md` | 1 (name) |
| `model/merge/COMPARE8.md` | 2 (paths) |
| `model/merge/round1_main.as_launched_0345.js` | 4 (paths, name) |
| `model/merge/round1_main.as_relaunched_0813_second.js` | 4 (paths, name) |
| `model/physics/REPORT.md` | 2 (name) |
| `model/physics/report_tail8.md` | 1 (name) |
| `model/recount_second/FOR_THE_PAPER.md` | 1 (paths) |
| `model/recount_second/REPORT.md` | 1 (paths) |
| `model/recount_second/notes.md` | 1 (paths) |
| `model/recount_second/report_text.md` | 1 (paths) |
| `model/round1_main.js` | 4 (paths, name) |
| `model/round1b_main.js` | 3 (paths, name) |
| `model/round1c_main.js` | 6 (paths, name) |
| `model/second/FOR_THE_PAPER.md` | 1 (paths) |
| `model/second/REPORT.md` | 1 (name) |
| `model/second/notes.md` | 3 (name) |
| `model/second/paper_text8.md` | 1 (paths) |
| `model/second/report_text8.md` | 1 (name) |
| `model/second/scratch/HANDOVER8_as_of_0900.md` | 1 (paths) |
| `model/second/scratch/REPORT_as_of_0900.md` | 1 (name) |

### 1.4 Stored results: path strings and names (884 `.json` and `.jsonl` files, 8 packed networks)

Result files name the Python that ran, sometimes a file that was read, and the graphics card. In these files 893 path strings and 1,571 name strings differ from the study, and nothing else: every file of both sides was parsed and 5,203,187 values were compared, numbers as they are written, digit by digit. In the packed networks only the text `cfg` differs; every array is equal byte for byte.

| folder | files |
|---|---|
| `model/second/rows/` | 768 |
| `model/second/` | 82 |
| `model/err/` | 14 |
| `model/recount_second/` | 12 |
| `model/physics/` | 3 |
| `model/recount_first/` | 2 |
| `model/check/` | 1 |
| `model/common/` | 1 |
| `model/merge/` | 1 |

### 1.5 Names that are taken out

As in Part VII's package, the model name of the graphics card reads "NVIDIA graphics processor" (1,602 places, most of them in the heads of the second code's row files), and the model name of the processor `<processor model>` (two places in notes). In the five launchers the author's short name for the computer read `<this computer>` at the end of stage 1; since stage 2 the whole description reads `[the computer]` (Section 2.3).

### 1.6 Hashes that no longer fit

The two lists `model/merge/model8_frozen_files.sha256` and `model8_frozen_files_2.sha256` hold the SHA-256 of the study's files. For the 1,907 files that are here byte for byte they fit; for the changed files of sections 1.2 to 1.4 and for files that are not in the package they do not. The same holds where a result or a note names the hash of a changed file: the heads of the second code's rows name `cell4.py` (its line that finds Part VI's package is changed; the other engine files fit), and each `*_pack.json` of `model/err/card/net/` names the study's packed network. The heads of the first code's rows and the recount's list of those rows (`model/recount_first/manifest_rows.json`) fit.

### 1.7 What is left out (1,151 files, 1,566.85 MB at the end of stage 1; 1,081 files, 1,565.92 MB since stage 2), by groups

| what | files | size | reason | how it is made again |
|---|---|---|---|---|
| Training states of the small networks (`.pt`: weights, the values behind the ternary weights, the optimiser's state) | 22 | 1,266.37 MB | size; the networks that were used are in the package in packed form (`model/err/net/`, `model/err/card/net/`) | first sitting: `model/err/train8.py` with the settings that the first line of each log in `model/err/out/` prints (ternary network 63 min on three threads of the processor, its twin in full precision 89 min), the five fine-tunes by `d3_train.py train` (12 to 17 min each), then `pack8.py`; second sitting: `g_train.py` with the settings in the first line of `model/err/card/<name>.log` (2.6 to 10.9 min each on the graphics processor), then `g_pack.py`. Both need the texts of section 1.8 |
| Arm rows of the design program's second sitting (`model/design/card/rows/`) | 248 | 242.71 MB | size; the counts, spreads and shares that were read from them are in `model/design/card/g_g*.json` | `model/design/g_run.py`, part by part: the table below |
| The packed twin in full precision of the largest network (`model/err/card/net/f8x512.npz`) | 1 | 39.25 MB | 39.3 MB, over the limit of 20 MB for one file; it serves for one number, its loss (`model/err/card/eval_f8x512.jsonl`) | `g_train.py f8x512` with the settings in `model/err/card/f8x512.log` (8.7 min on the graphics processor), then `g_pack.py` |
| Dry runs: counting chains on made-up outputs, other seeds, a tiny network | 111 | 8.83 MB | no result | not needed |
| Earlier versions of a program, a table or a report that the lane itself replaced | 71 | 2.86 MB | the last version is in the package; the reports name the reason | not needed |
| Copies of programs and results of `model/design/`, made to run them once more with the other Python | 36 | 1.89 MB | copies; the comparison is in `model/design/venv_check.txt` | `model/design/venv_check.py` |
| Five other arrays: losses per window of the fine-tuned networks (`model/check/out/c2_ft_losses.npz`), three wave records of the joined pair (`model/pump/u2_joined_hold_*.npz`), 32-bit rows of a comparison (`model/second/scratch/f4_rows.npz`) | 5 | 1.52 MB | no program of the package needs them for a number of a report | `c2_ft.py` (2 min); the wave records: **in the package since stage 2**, because `model/pump/u2_joined.py` can run now and reads them; `scratch/f4_against_f8.py` (1 min of the graphics processor) |
| Logs and printed outputs | 350 | 1.36 MB | they hold local paths and process numbers; their numbers stand in the stored results (the logs that are in the package: section 1.9) | each program prints its own |
| A trial network of 240 training steps that tested the programs, and everything made with it | 15 | 0.78 MB | it stands for nothing; its training log is in the package because the choice of the optimiser rests on it | `train8.py` with the settings in `model/err/out/try_adamw3.log` (5 min) |
| Copies of programs of two cloud tasks of the author that three lanes (`design`, `physics`, `pump`) ran again under other names, the modules that only they use, and their printed outputs | 67 | 0.65 MB | left out in stage 1 because they were unpublished working material of the author | **in the package since stage 2** (Section 2.1) |
| Files that a report or a note marks as failed, replaced before use or never run | 15 | 0.39 MB | no result | not needed |
| One-time programs that changed a line of a program or of a report | 73 | 0.17 MB | the changed files are in the package | not needed |
| Small programs that print stored files, timing trials, and the orchestrating session's own look at the two result files | 37 | 0.06 MB | no result | not needed |
| Marks of finished jobs, the state of the lock of the graphics processor, empty files | 100 | 2.9 kB | no content | not needed |

The rows of `model/design/card/rows/`; every command is `python model/common/with_gpu.py <tag> python model/design/g_run.py <part>`; time: hold of the graphics processor here.

| rows | files | size | part of `g_run.py` | what | time here |
|---|---|---|---|---|---|
| `g1_*` | 4 | 0.97 MB | `g1` | the first sitting's groups again, 64 bit | 103 s |
| `g2_*`, `g2x64_*` | 48 | 12.27 MB | `g2` | the plan's sets in full size, 32 bit; eight groups of each in 64 bit | 290 s |
| `g3_*` | 52 | 33.69 MB | `g3 0.85`; `g3 0.40` | all errors of the budget at once | 266 s; 265 s |
| `g3b_*` | 12 | 6.31 MB | `g3b 0.85`; `g3b 0.40` | the fixed error of more rows, without noise | with g5 and g7 |
| `g4_*` | 36 | 59.54 MB | `g4 0.85`; `g4 0.40` | the chosen unit | 446 s |
| `g5_*` | 68 | 78.29 MB | `g5 0.85,0.40 1,2 <first batch> <batches>` | the far tail: 24 batches of 128 groups | about 20 min |
| `g6_*` | 20 | 47.93 MB | `g6 0.85`; `g6 0.40` | one slot per activation, long reads | 358 s; 354 s |
| `g6t_*` | 2 | 0.25 MB | `g6t` | arms against length, shift and clock size | 34 s |
| `g7_*` | 6 | 3.46 MB | `g7` | the fine grid | 350 s with `g3b 0.85` |

**A warning for a second run.** `model/design/g_read.py` counts the rows of `card/rows/` and writes its result even when it finds none. Run it only after `g_run.py`: without the rows it replaces a stored `card/g_g*.json` by an empty one.

### 1.8 Programs that need a file that is not in the package

Eleven programs that stage 1 listed here needed the copies of cloud programs or the cloud folders (one of them, `model/design/g_read.py`, only for its part `g8`); they run since stage 2 (Section 2.8). Those that are left are here as a record of what ran. Each was started once from a copy of the package, or its call of the missing file was read in the program. Their stored results are in the package.

| missing | programs | their stored results |
|---|---|---|
| the text of Part III as a file | `model/arch/work8.py`, `model/check/c1_workload.py` | `out/work8.json`, `out/c1_workload.json` |
| the text of the language model's whitepaper (not ours to pass on) | `model/check/c1_workload.py`, `c5_text.py` | `out/c1_workload.json` |
| the texts of the published Parts as files (`model/err/data8.py`) | in `model/err/`: `train8.py`, `d1_*.py`, `d2_seeds.py`, `d3_*.py`, `ref8.py`, `t_engine8.py`, `t_round8.py`, `g_train.py`, `g_eval.py`, `g_d3all.py`, `g_g1.py`, `g_g1b.py`, `g_g1b2.py`, `g_tpack.py`; in `model/check/`: `c2_base.py`, `c2_ft.py`, `c2_mean.py`, `c4_train.py`, `c9_overlap.py` (these five open the texts relative to the current folder: start them in the package's top folder) | the files of `model/err/out/`, `model/err/card/` and `model/check/out/` that `PROVENANCE.md` names |
| training states (`.pt`, section 1.7) | `model/err/pack8.py`, `g_pack.py`, `g_tpack.py`, `d3_train.py train`; `model/check/c4_train.py` | the packed networks; `out/c4_train.jsonl` |
| the rows of `model/design/card/rows/` (section 1.7) | `model/design/g_read.py`, `g_check.py` | `card/g_g*.json`, `card/g_check_*.json` |

Two more programs only looked whether other folders of the study had changed since a lane began (`model/design/end_checks.py`, `model/physics/endcheck8.py`). They find other folders here, or none.

The networks can be run without the texts: `model/check/out/c2_tokens.npz` holds the 16 held-out windows of 256 bytes on which the tests of `model/err/` are scored (but for a few that use the whole held-out text, among them `d3all.jsonl`), and the engines take them as input (`model/err/unitnet8.py`, `model/err/g_engine.py`, `model/check/c2_net.py`; section 1.10 has the numbers). The texts are the published Parts of the series; the names of the files, their numbers of bytes and their SHA-256 are in `model/err/net/positions8.json`. A text that a reader takes out of the papers will not be the same byte for byte, so a network trained on it will differ too.

### 1.9 Logs that are in the package (40 files, 0.10 MB)

A log is here only if a statement of a report rests on it alone, or if a program of the package reads it. Local paths in them are treated as in section 1.3.

| files | reason |
|---|---|
| `arch/out/reader8.out` | the only record of the test of `reader8.py` against 17 published values |
| `arch2/out/reader9.out` | the only record of the test of `reader9.py` against lane physics' table |
| `design/end_checks.log`, `design/venv_check.log`, `design/venv_check.txt` | the only record of the last checks that `REPORT.md` gives; `make_report.py` reads it |
| `design/t1_leap8.log`, `design/t2_adj8.log`, `design/t3_weights.log`, `physics/endcheck8.out`, `physics/t_grid8.out`, `physics/t_kin8.out`, `physics/t_line8.out` | the only record of a test that `REPORT.md` gives |
| `design/cloudcheck/compare.log` | the comparison of the printed numbers with the cloud record, line by line |
| `err/card/f8x512.log`, `err/card/t4a1.log`, `err/card/t4a2.log`, `err/card/t4c1.log`, `err/card/t4c2.log`, `err/card/t6x384.log`, `err/card/t8x512.log` | training curves that `REPORT_G.md` names |
| `err/out/ft_a8_10dB.log`, `err/out/ft_a8_hot.log`, `err/out/ft_chip.log`, `err/out/ft_counts.log`, `err/out/ft_none.log`, `err/out/full.log`, `err/out/ternary.log`, `err/out/try_adamw3.log`, `err/out/try_muon2.log` | training curves; `collect8.py` and `g_g4.py` read them; the choice of the optimiser rests on the two try_ logs alone |
| `physics/cl_k0_check.out`, `physics/p1_compare8.out` | the check of the cloud record's kinetic runs; `REPORT.md` names it, `make_paper8.py` reads the first |
| `pump/u0_engines_run.out`, `pump/u0_record_A_more.out` | the only record of runs that `REPORT.md` counts |
| `pump/u1_r1_rerun.out` | Part IV's case run again; `collect_pump3.py` compares it with Part IV's stored output |
| `recount_first/compare8b.log` | `check_claims8.py` reads it |
| `second/logs/again_processor.log`, `second/logs/again_processor_2.log`, `second/logs/card_again_1.log`, `second/logs/card_again_2.log`, `second/logs/card_again_3.log` | stored rows run again; `tests_list.py` reads them, there is no other record |

### 1.10 Checks of stage 1 (28 December 2026)

- **Copy.** All 4,045 files of `model/` had the hash that the two lists of the frozen study give for them; 26 files are on no list (the lists themselves and the comparison in `merge/`, a state file, training states).
- **Proof of the changes**, with code that does not use the program that made them: 1,907 files byte for byte; in the others every line, every value and every array but the listed ones equal, and every new path expression worked out and compared with the old path. Faults: 0.
- **Runs from a copy of the package**, compared with the stored results ("equal": to the last bit; run times and times of day are not compared):

| what was run | device | compared | largest difference |
|---|---|---|---|
| The blind recount of the first code: `model/recount_first/recount8.py` on the package's 878 row files | processor | 11,228 numbers of `recount8_first.json` and `recount8_wrong_reads.json` | equal |
| its second reader `selftest8.py` | processor | 988 numbers | 6.3e-10 |
| The blind recount of the second code: `model/recount_second/recount8.py` on the package's 768 row files | processor | 14,019 numbers of `recount8_second.json` | equal |
| its second reader `plain8.py` | processor | 1,332 numbers | 2.2e-11 |
| First code: stored arm rows without noise run again (`rows/R-SG-85/tune_nf_g01.json`, 32 rows; `rows/T0-40/b_1.json`, 32 rows) | processor, 64 bit | 2,016 outputs | 6.9e-13 (stored with 12 digits) |
| Second code: stored arm rows without noise run again with `again8.py` (`R-SG-85_tune0_g01`, cells 1 to 8) | processor, 64 bit | 16 rows, 816 values | equal |
| Second code: stored rows of the graphics processor run again (`R-SG-85_test1_g17` with noise, `A8-40_twin1_g03` without) | graphics processor, 32 bit | 64 rows, 3,264 values | equal |
| Second code: the same in the other number format (`R-OO-85_test1_g05`, cell 1, with noise) | graphics processor, 64 bit | 2 rows, 102 values | equal |
| Design program: the weight on the inner gate alone, 0.85 ps, 40 arm rows and their noise to first order (`q_c_inner.py`) | processor, 64 bit | 281 numbers of `q_c_85.json` | equal |
| Design program: its readers on the stored rows (`table8.py`, `q_d_read.py`, `q_d_budget.py`, `q_efg.py`, `q_b_read.py`, `q_levels.py`, `q_a8_read.py`, `q_a.py`, `p7codes.py`, `build_choice.py`) | processor | 10,938 numbers | 1e-15 (relative; 10,828 of the numbers equal) |
| Kinetic program: hot arms 1 % longer and shorter, 0.85 ps (`p2_cell8.py B 0.85`) | processor, 32 bit | 23 numbers of `p2_cell8_B_85.json` | equal |
| Field of the strip, lines, readers, heat (`p3_scale8.py`, `p2_noise_sum8.py`, `p2_rows_sum8.py`, `p3_reader8.py`, `p3_line8.py`, `p4_lines8.py`, `p5_hold8.py`, `p67_8.py`, `p4_text8.py`, `p8_components8.py`, `t_noise_form8.py`, `p3_field8.py`) | processor, 64 bit | 7,710 numbers | equal |
| Machine arithmetic, both sittings (`netlist8.py`, `machine8.py`, `t_machine8.py`, `take_design8.py`, `check_cloud8.py`, `reader9.py`, `chips9.py`, `machine9.py`, `extra9.py`, `t_machine9.py`, `make_error_model2.py`) | processor, 64 bit | 13,247 numbers | equal |
| The independent check's arithmetic (`c1_budget.py`, `c1_more.py`, `c1_netlist.py`, `c8_energy.py`) | processor, 64 bit | 1,437 numbers | equal |
| The comparison of both codes (`merge/compare8.py`) | processor | 5,404 numbers | equal |
| Small ternary network from the packed file, the 16 stored windows of text: clean pass; one slot per activation at 20 dB and wrong counts at 1e-3, 20 draws each (`err/unitnet8.py`) | processor, 32 bit | loss 1.9687; mean KL 1.026e-02 and 1.552e-03; 110,029,677 wrong reads of 110,058,536,960 | equal to `d1_ternary.jsonl` (the loss in `reference8_ternary.json` is 5e-05 lower; the study's own engines differ by up to 2.3e-4) |
| The same network and its twin in full precision in the checker's own program (`check/c2_net.py`) | processor, 32 bit | three losses | equal |
| The two larger networks (stored losses: graphics processor) and `t4c1_best`; the other ten packed networks load and run | processor, 32 bit | losses 1.9352 and 1.9107; 1.9611 | 3e-04 and 4e-05; equal |
| Part IV's pair on Part IV's own case (`pump/p4_r1_pair.py`), and the pump lane's table of energies (`u4_energy3.py`, `u4_table3.py`, `t_energy3.py`, `u0_latch.py`, `t_pumpread.py`, `collect_pump3.py`) | processor, 64 bit | 101 printed lines; 18,675 numbers | equal |
| The arithmetic on a reader by light (`v1_inputs.py`, `v2_photonic.py`, `v3_tap.py`, `v4_carry.py`, `x_extra.py`, `t_photon.py`) | processor, 64 bit | 1,946 numbers | equal |

`pump/collect_pump3.py` writes `result_pump.json` without the report's five tables; `make_report3.py` adds them. The programs that build reports and tables from the stored results ran too: `REPORT.md` of `arch`, `check` and `photon` comes out with no line different but for times and hashes, that of `physics` and `pump` differs in its list of files (files that are not here), and no number of a result file that these runs wrote again differs by more than 1.5e-15 (relative). The runs with a graphics processor used the one that made the rows; another one, or another version of PyTorch, may give rows that differ in the last digits.

- **Search for what must not be in a public folder** (local paths, names of the computer and of its account, addresses, keys, names of private folders, identifiers of sessions and cloud tasks), in all files and inside the `.npz` files: nothing found.

## Stage 2: the cloud tasks' programs, the documents, the recount, the figures (31 December 2026)

### 2.1 The programs and records of the author's cloud tasks

On 28 December 2026 the author decided that the programs of the cloud tasks go into the package, with their stored outputs and the two records that the tasks had sent. So the package took in:

| what | files | where |
|---|---|---|
| the first cloud task (a first model of the cell): programs and outputs | 57 | `cloud/part8-cloud-model/` |
| the second (Part IV's pair as the reader of an arm): programs and outputs | 322 | `cloud/part8-cloud-rtd-pair/` |
| the two records as text | 2 | `cloud/RTD_PAIR_RECORD.md`, `cloud/PHOTONIC_READ_RECORD.md` |
| copies of cloud programs that three lanes ran, the modules of Parts IV and VII that only these use, and their outputs | 67 | `model/design/cloudcheck/`, `model/design/card/cloud/`, `model/physics/`, `model/pump/` (also `p4pkg/`, `p7arm/`, `rec/`) |
| waves of kinetic arms with held strips (`u2_joined_hold_*.npz`), which the joined program reads for a tap or a clock line | 3 | `model/pump/` |

The folder is called `cloud/` as in the study, because five lanes' programs look for these files there (`model/arch/arith8.py`, `model/design/g_read.py`, `model/physics/p1_compare8.py` and `make_copies.py`, `model/pump/u0_record.py`, `model/photon/make_report.py`). `cloud/README.md`, written for the package, says what each task was.

**What was changed in `cloud/`.** 299 of the 381 files are here byte for byte. In the others:

| kind | files | change |
|---|---|---|
| `.json` | 58 | one path of the cloud machine (the folder of Part IV's package) reads `../fable-model-parametron` |
| `.py` | 8 | ten path strings became expressions that start from the program's own folder; the cloud machine's folder of Part VII's kinetic modules is `model/pump/p7arm/` here; `import os` was added in seven of them, on the line of the first import |
| `.sh` | 9 | `cd` goes to the folder above the script; the path of Part IV's package is relative |
| `.log` | 4 | the path in "written ..." is cut to the file's name |
| `README.txt` | 1 | the name of a channel in line 1 is left out, marked in square brackets |
| the two records | 2 | a note at the top (whose claims these are, and which report checked them) and one that the author let the record into the package, both in square brackets |

Of the 70 files of `model/` 16 held an absolute path of the study's computer, replaced as in stage 1: `model/physics/make_copies.py` and `model/pump/p7arm/a85.py` (one path each), `model/design/cloudcheck/list1.txt`, `model/design/card/cloud/g8_list.txt` and `g8_list.txt.log`, and the eleven files of `model/pump/rec/`.

### 2.2 What of the cloud material is not here

Three files `working-notes.md` (in `part8-cloud-model/`, in `part8-cloud-rtd-pair/rtd-pair/` and in `part8-cloud-rtd-pair/sweep/`), one `HANDOVER.md` (in `part8-cloud-model/model/`), and the archives in which the folders came: the notes hold identifiers of the author's cloud tasks. No other file of the two folders was left out. The programs of the third task, on a reader by light, never came to the study's computer.

### 2.3 Sentences of the author on how the session was run

The plan, the scripts that started the subagents and one note quoted sentences of the author that are about the running of the session and not about the design. In the package they are replaced by plain descriptions, in square brackets where they stood in quotation marks. Sentences that the paper quotes stay word for word. No line was added or taken away.

| file | lines of the study's file | what stood there |
|---|---|---|
| `model/PLAN8.md` | 458 to 459 | the product name of a Windows setting |
| `model/PLAN8.md` | 460 to 461 | a message of the author on the graphics card, given in the package's own words |
| `model/PLAN8.md` | 533 to 535, 543 | a message of the author on the order of the work, given in the package's own words |
| `model/PLAN8.md` | 555 | words of the session's question that the author's message names |
| `model/err/notes.md` | 12 | the product name of a Windows setting |
| `model/merge/round1_main.as_launched_0345.js` | 27 | a description of the author's computer |
| `model/merge/round1_main.as_launched_0345.js` | 27 | a message that hands over files |
| `model/merge/round1_main.as_relaunched_0813_second.js` | 27 | a description of the author's computer |
| `model/merge/round1_main.as_relaunched_0813_second.js` | 27 | a message that hands over files |
| `model/merge/round1_main.as_relaunched_0813_second.js` | 49 | a message of the author on the graphics card, given in the package's own words |
| `model/merge/round1_main.as_relaunched_0813_second.js` | 49 | the product name of a Windows setting |
| `model/round1_main.js` | 27 | a description of the author's computer |
| `model/round1_main.js` | 27 | a message that hands over files |
| `model/round1_main.js` | 49 | a message of the author on the graphics card, given in the package's own words |
| `model/round1_main.js` | 49 | the product name of a Windows setting |
| `model/round1b_main.js` | 27 | a message on the program for the figures |
| `model/round1b_main.js` | 27 | a message of the author on the graphics card, given in the package's own words |
| `model/round1b_main.js` | 27 | a description of the author's computer |
| `model/round1b_main.js` | 27 | a message that hands over files |
| `model/round1b_main.js` | 27 | the product name of a Windows setting |
| `model/round1c_main.js` | 28 | a message on the program for the figures |
| `model/round1c_main.js` | 28 | a message of the author on the graphics card, given in the package's own words |
| `model/round1c_main.js` | 28 | a description of the author's computer |
| `model/round1c_main.js` | 28 | a message that hands over files |
| `model/round1c_main.js` | 28 | a message of the author on the order of the work, given in the package's own words |

Proof: with every replaced passage turned back into the old one, each of the seven files is byte for byte the file of stage 1 (31 passages). Remarks of a subagent or of the session itself on usage windows and stops stay as they were.

### 2.4 Notes added

Four lines of the plan and of `model/round1c_main.js` call the cloud records private working material (`model/PLAN8.md`, lines 566 and 574; `model/round1c_main.js`, lines 63 and 77). Behind these words stands a note in square brackets: on 28 December 2026 the author let them into this package.

### 2.5 Files written for the package

| file | what |
|---|---|
| `README.md`, `MODEL.md`, `cloud/README.md`, `figures/README.md` | the reader's guide, the model as the programs have it, the cloud tasks, the figures |
| `PROVENANCE.md` | stage 1's tables; added: the outputs of Section 2.1, `cloud/`, `recount/`, `figures/`, one more slip of the summary |
| `recount/recount.py`, `compare_recount.py`, `paper_values.json`, `recount.json`, `recount.log`, `compare_recount.log` | every count of the two codes in the paper again, from the stored rows; numpy only. It also makes the counts that no blind recount had made, which until then rested on the checkers of the paper's text |
| `recount/rerun_row.py`, `small_network.py` | stored arm rows and the small network from the package alone |
| `recount/trace_run.py`, `trace_read.py`, `part4_pump_current.py` | programs of the second checker of the paper's text, under new names; paths changed, one variant of the reading of Part IV's pump left out; the first line of each says so |
| `recount/compare_json.py`, `unpack.py` | the first from Part VII's package, with a longer list of keys that are not compared; the second from Part VI's. Since the check of the files for the repository two lines of the text at its head, on the `.npz` files, differ from Part VI's (Section 5.1); no line that runs differs |

### 2.6 The figures

`figures/` holds 37 files (1.3 MB) of the three makers' folders, byte for byte: `drawings/src/` (the programs F3, F4, F13 and F14), `plots_a/src/` (F1 and F5 to F8), `plots_b/src/` (F2, F9 to F12 and F15), in the form that they had after the third change of 31 December 2026 (a footnote in F7 and one mark in F14). Not taken: the pictures, which stand with the paper, and the makers' notes, drafts and test renders.

On 31 December 2026 all of them were rendered from the files of this package, on the devices named above, and set beside the pictures of the paper: 15 of 15 are equal in every pixel, 15 of them byte for byte (the programs write no time into a picture). The three data files agree with the stored results of the package: 327 entries of the drawings, 0 differ; 0 and 0 differences in the two others. On another device single pixels at edges may differ.

### 2.7 Proof of the changes

With code that shares nothing with the programs that made them: 3,345 files of `model/` and `cloud/`. 1,961 files of `model/` and 299 of `cloud/` are equal byte for byte; in the others every line, every value (5,213,732 of them), every array and every syntax tree is the study's but for the listed places, and every new path expression was worked out and compared with the old path. Faults: 0.

### 2.8 Runs of stage 2

All from a copy of the package, on the processor, on one thread, compared with the stored results. "numpy 1.26.4": the installation that the study used for these programs.

| what was run | Python | time | result |
|---|---|---|---|
| `model/design/cloudcheck/compare.py`: printed numbers of the first cloud record against the study's runs of its programs | numpy 2.4.6 | 0.1 s | `compare.json`: 40 numbers, all equal to the last bit |
| `cloudcheck/pool_meaning.py`: how many independent rows its noise test has | numpy 2.4.6 | 6.2 s | `pool_meaning.json`: 203 numbers, all equal to the last bit |
| `cloudcheck/table_md.py`: the table of 21 numbers of the record | numpy 2.4.6 | 1.0 s | `cloud_check.json`: 248 numbers, all equal to the last bit; `cloud_check.md`: 23 lines, all equal |
| `model/design/g_read.py g8`: the record's four noise runs against the study's | numpy 2.4.6 | 11 s | `g_g8.json`: 32 numbers, all equal to the last bit |
| `model/physics/t_kin8.py 0.6`: the study's kinetic program against the cloud task's | numpy 1.26.4 | 14 s | `t_kin8.out`: 3 lines, equal but for 1 with a run time |
| `model/physics/p1_compare8.py`: the record's kinetic numbers | numpy 2.4.6 | 0.2 s | `p1_compare8.json`: 34 numbers, all equal to the last bit |
| `model/pump/u0_record.py A`: the second record's stored cases of a pair, with its own programs | numpy 2.4.6 | 1,188 s | 9 cases of a pair and 4 of a latch again: largest difference from the record 1.5e-05; latch_static: 15 of 15 lines equal. The stored `u0_record_A.json` holds the study's own second start, which left two of these cases out (`b1_m5_amps`, `second_p35`) |
| `model/pump/u2_joined.py hold 0.85`: kinetic arms with held strips, through the joined program | numpy 1.26.4 | 123 s | `u2_joined_hold_85.json`: 51 numbers, all equal to the last bit |
| `model/pump/u2_ladders3.py 0.85 2`: a pair that reads a tap of 2 kinetic cells, two decisions | numpy 1.26.4 | 165 s | `u2_joined_ladder_85_K2c.json`: 39 numbers, all equal to the last bit |
| `model/arch/arith8.py`: the unit's arithmetic with read errors, 1,500 drawn dot products per case | numpy 2.4.6 | 168 s | `arith8.json`: 1,046 numbers, equal but for the run times |
| `model/photon/make_report.py`: the report on light | numpy 2.4.6 | 0.1 s | `result_photon.json`: 1,881 numbers, all equal to the last bit; `REPORT.md`: 181 lines, equal but for 3 that hold a time of day |
| `model/physics/cl_k0_check.py`: the cloud task's kinetic arm against Part VII's stored line | numpy 1.26.4 | 48 s | `cl_k0_check.out`: 5 lines, equal but for 2 with a run time |
| `model/physics/cl_k2_row.py`, 0.85 ps: **kinetic input of the machine's second sitting** | numpy 1.26.4 | 1,164 s | `cl_k2_85.json`: 249 numbers, equal but for the run times |
| the same, 0.40 ps | numpy 1.26.4 | 1,086 s | `cl_k2_40.json`: 249 numbers, equal but for the run times |
| `cloudcheck/cl_t0_check.py`: the changed design program against Part VII's numbers | numpy 1.26.4 | 54 s | `t0_check.out`: 7 lines, equal but for 5 with a run time |
| `cloud/part8-cloud-model/scripts/counts.py` | numpy 2.4.6 | 0.1 s | `counts.out`: 40 lines, all equal |
| `cloud/part8-cloud-rtd-pair/rtd-pair/runs-joint/scripts/hs.py 0.85 16`: the joined program from the package's own folder | numpy 1.26.4 | 69 s | `hs_85.txt`: 1 line, equal but for 1 with a run time |
| `runs-joint/scripts/table2.py` | numpy 2.4.6 | 0.1 s | `table2.txt`: the 15 lines that it prints are the first 15 of the stored 17; the last two, for 0.40 ps, are not printed by the program as it came |
| `recount/rerun_row.py first`: 32 stored arm rows of the first code | numpy 2.4.6 | 31 s | 1,632 outputs, largest difference 6.9e-13 (they are stored with 12 digits) |
| `recount/rerun_row.py second`: 16 stored arm rows of the second code | numpy 2.4.6 | 145 s | 816 outputs, difference 0 |
| the same with the other installation | numpy 1.26.4 | 141 s | 816 outputs, difference 0 |
| `model/recount_first/recount8.py .` | numpy 2.4.6 | 3.3 s | `recount8_first.json`: 9,635 numbers, equal but for the run times |
| `model/recount_second/recount8.py again_second.json` | numpy 2.4.6 | 4.9 s | `recount8_second.json`: 14,019 numbers, all equal to the last bit |
| `model/design/q_c_inner.py 0.85 again_c.json 1` | numpy 2.4.6 | 54 s | `q_c_85.json`: 281 numbers, all equal to the last bit |
| `model/arch2/machine9.py out/again9.json` | numpy 2.4.6 | 0.2 s | `machine9.json`: 4,512 numbers, all equal to the last bit |
| `recount/small_network.py` | numpy 2.4.6 | 40 s | loss 1.968651 (stored 1.968605); the two cases with 20 draws of errors: KL divergence and wrong reads as stored |
| `recount/small_network.py checker` | numpy 2.4.6 | 3.3 s | three losses, all as stored in six decimals |
| `recount/small_network.py others` | numpy 2.4.6 | 12 s | all 13 run; the losses of the 3 that have a stored one are within 3.4e-04 of it |
| `recount/trace_run.py first 85` | numpy 2.4.6 | 18 s | largest difference from the stored outputs 5.2e-13 |
| `recount/trace_run.py second 85` | numpy 2.4.6 | 13 s | largest difference from the stored outputs 6.0e-13 |
| `recount/trace_read.py 85` | numpy 2.4.6 | 1.1 s | the second code's own read changes from slot to slot by 1.52e-03 steps, read over exactly one period by 1.04e-06 (Appendix B.1 of the paper; more numbers in `README.md`, command e) |
| `recount/part4_pump_current.py` | numpy 2.4.6 | 8.5 s | 0.0213 to 0.0220 mW from the pump into the pair at 0.94 V (Appendix B.5 of the paper; more numbers in `README.md`, command e) |
| `figures/drawings/src/extract_data.py -check` | numpy 2.4.6 | 0.3 s | `fc8_data.json` against the stored results: 327 entries, 0 differ |
| `figures/plots_a/src/extract_data.py -check` | numpy 2.4.6 | 0.9 s | `fc8_data.json` against the stored results: 0 differences |
| `figures/plots_b/src/extract_data.py -check` | numpy 2.4.6 | 1.3 s | `fc8_data.json` against the stored results: 0 differences |

The pictures of the figures: Section 2.6. The recount: `recount/compare_recount.log`.

- **Search for what must not be in a public folder**, as in stage 1 and wider (the cloud machine's paths, identifiers), in all files and inside the packed ones: nothing found.

## Stage 3: the programs behind two additions to the paper (31 December 2026)

A short step after stage 2, by one more AI subagent (Claude Opus 5.6). It put two programs with their data into `recount/` and changed `recount/compare_json.py`. The documents were brought in line: `README.md` (command f and the places that name it), one paragraph in `MODEL.md`, Section 13, a part of `PROVENANCE.md`, one sentence in `cloud/README.md`. No program, result or picture of `model/`, `cloud/` and `figures/` was touched. Whose programs they are and what they start from: `PROVENANCE.md`, "The arithmetic of two additions to the paper".

### 3.1 What came in

| file | what it was | change |
|---|---|---|
| `recount/ternary_step.py` | `numbers.py` of the check of the ternary step alone (Section 11.7, Table B25, Section 9.4 of the paper) | 16 of its 246 lines, listed below; no line that calculates |
| `recount/ternary_step_sources.json` | its input `source_values.json`: figures of published papers with their places | none |
| `recount/ternary_step.json` | its stored output `numbers.json` | none |
| `recount/diodes_without_bias.py` | `numbers.py` of the check of the diodes without bias (Section 13.4 of the paper) | 11 of its 584 lines, listed below; no line that calculates |
| `recount/diodes_without_bias.json` | its stored output `numbers.json` | none |
| `recount/paper_lines.md` | new: 93 lines of the paper, the sentences and the tables in which the two programs look, word for word; in this stage from the text of 28 December 2026, since stage 4 from that of 31 December, and the text of 1 January 2027 has the same lines (Sections 4.1 and 5.2). In the check they read the whole manuscript, which is not in the package | – |
| `recount/diodes_draft_numbers.txt` | new: 11 lines with numbers of the draft on diodes, which the second program looks up. In the check it read the whole draft | – |
| `recount/compare_json.py` | stage 2's form, which left the key `stored` out of every comparison; the first program keeps its main numbers under it | now left out only where it is a time; the names of programs, the hashes of files and the mark that only the draft can give are left out too |

### 3.2 Every changed line

With the number of the line in the check's program (-) and here (+). Lines that are only added have no counterpart. Where a line held a path of the study's computer, `<work folder>` stands for it.

`recount/ternary_step.py`:

```text
+ 1: # From the two checkers of the addition on the ternary step (31 December 2026), their program numbers.py.  Changed for the package: the paths, the name of the result, and where the lines of the paper come from.  CHANGES_FROM_THE_STUDY.md lists every changed line.
- 2: """numbers.py (role tcheck, 31 December 2026): every number of the new Section 11.7, of Table B25 and of the new paragraphs of Section 9.4, made again.
+ 3: """ternary_step.py: every number of the paper's Section 11.7 and Table B25 (the ternary step alone) and of the paragraphs on other holders of a trim in Section 9.4, made again.
- 5:   relayed : what the text of 31 December says (typed here from ADDITION_AS_RELAYED.md and searched in that file, so that a slip of typing shows)
- 6:   print   : the arithmetic on the entries that the manuscript prints (its tables are parsed here from part8.md, nothing is typed)
- 7:   stored  : the arithmetic on the stored results of the study (read here from the json files, nothing is typed)
- 8: Values of published papers that no file of the study holds are read from work\\source_values.json, which says for each where it was read.
+ 6:   relayed : what the draft of the addition said, a text of a separate cloud task of the author (typed here; the checkers' own run searched each value in the draft; the draft is not in the package)
+ 7:   print   : the arithmetic on the entries that the paper prints (its tables are parsed here from paper_lines.md, nothing is typed)
+ 8:   stored  : the arithmetic on the stored results of the study (read here from the json files, nothing is typed); the paper takes its numbers from these
+ 9: Values of published papers that no file of the study holds are read from ternary_step_sources.json, which says for each where it was read.
- 10: usage: <work folder>\\venv\\Scripts\\python.exe -B -X utf8 numbers.py
- 11: writes numbers.json beside itself and prints a table.  Label of the results: this check's arithmetic on stored results."""
+ 11: usage: python recount/ternary_step.py [<file for the result, default: again_ternary_step.json in the current folder>]          standard library only; under 1 s
+ 12: writes that file and prints a table; the checkers' own result is ternary_step.json.  Label of the results: this check's arithmetic on stored results."""
+ 18: import sys
- 20: P8 = os.path.normpath(os.path.join(HERE, "..", ".."))
- 21: MD = os.path.join(P8, "manuscript", "part8.md")
- 22: REL = os.path.join(HERE, "ADDITION_AS_RELAYED.md")
- 23: SRC = os.path.join(HERE, "work", "source_values.json")
+ 22: P8 = os.path.normpath(os.path.join(HERE, ".."))                                        # the package
+ 23: MD = os.path.join(HERE, "paper_lines.md")
+ 24: NEW = sys.argv[1] if len(sys.argv) > 1 else "again_ternary_step.json"
+ 25: SRC = os.path.join(HERE, "ternary_step_sources.json")
- 31: relayed_text = open(REL, encoding="utf-8").read()
+ 33: relayed_text = None                                                                    # the draft is not in the package
- 117:     if literal:
+ 119:     if literal and relayed_text:
- 236: out = dict(what="numbers of the relayed addition (Section 11.7, Table B25, Section 9.4) made again", made_by="review\\ternary\\numbers.py", time=time.strftime("%Y-%m-%d %H:%M:%S"),
- 237:            sha256={"part8.md": sha(MD), "ADDITION_AS_RELAYED.md": sha(REL), **{os.path.relpath(p, P8): sha(p) for p in FILES.values()}}, unit_amplifiers_and_converters_W=extra, rows=R)
- 238: json.dump(out, open(os.path.join(HERE, "numbers.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
+ 238: out = dict(what="numbers of the relayed addition (Section 11.7, Table B25, Section 9.4) made again", made_by="recount/ternary_step.py", time=time.strftime("%Y-%m-%d %H:%M:%S"),
+ 239:            sha256={"paper_lines.md": sha(MD), **{os.path.relpath(p, P8): sha(p) for p in FILES.values()}}, unit_amplifiers_and_converters_W=extra, rows=R)
+ 240: json.dump(out, open(NEW, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
```

`recount/diodes_without_bias.py`:

```text
+ 1: # From the checker of the passage on diodes without bias (31 December 2026), its program numbers.py.  Changed for the package: the paths, the name of the result, and where the lines of the paper and the numbers of the draft come from.  CHANGES_FROM_THE_STUDY.md lists every changed line.
- 2: """numbers.py (role dcheck, 31 December 2026): the numbers of the passage on diodes without bias, made again from the stored results.
+ 3: """diodes_without_bias.py: the numbers of the passage on diodes without bias (the last two paragraphs of the paper's Section 13.4), made again from the stored results.
- 5: kept beside it in numbers.json); the values of the relayed report are read from REPORT_AS_RELAYED.md; the values of the published sources
- 6: are given in SOURCES below, each with the place where the checker read it (see sources.md).
+ 6: kept beside it in the result), what the paper prints from paper_lines.md; the values of the relayed report, the draft of a separate cloud task of the
+ 7: author that is not in the package, are read from diodes_draft_numbers.txt; the values of the published sources
+ 8: are given in SOURCES below, each with the place where the checker read it.
- 14:   6  parts measured or on sale near 1 THz (point 3 of the instructions)
+ 16:   6  parts measured or on sale near 1 THz
- 22: usage: python -B -X utf8 numbers.py     writes numbers.json beside itself and prints a summary"""
+ 24: usage: python recount/diodes_without_bias.py [<file for the result, default: again_diodes_without_bias.json in the current folder>]     standard library only; about 1 s
+ 25: writes that file and prints a summary; the checker's own result is diodes_without_bias.json"""
- 31: sys.path[:] = [p for p in sys.path if os.path.abspath(p or ".") != os.path.dirname(os.path.abspath(__file__))]   # this file's name hides the standard module 'numbers'
+ 34: NEW = sys.argv[1] if len(sys.argv) > 1 else "again_diodes_without_bias.json"
- 34: P8 = os.path.normpath(os.path.join(HERE, "..", ".."))
+ 37: P8 = os.path.normpath(os.path.join(HERE, ".."))                            # the package
- 39: OUT = dict(made_by="review\\diode\\numbers.py (role dcheck)", time=time.strftime("%Y-%m-%d %H:%M:%S"),
+ 42: OUT = dict(made_by="recount/diodes_without_bias.py", time=time.strftime("%Y-%m-%d %H:%M:%S"),
- 79: MS = text("manuscript", "part8.md")
- 80: REP = text("review", "diode", "REPORT_AS_RELAYED.md")
+ 82: MS = text("recount", "paper_lines.md")
+ 83: REP = text("recount", "diodes_draft_numbers.txt")
- 584: json.dump(OUT, open(os.path.join(HERE, "numbers.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
+ 587: json.dump(OUT, open(NEW, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
```

`recount/compare_json.py` (from stage 2's form):

```text
- 2: # From Part VII's package (fable-model-mirrorarm/recount/compare_json.py), unchanged but for this line and the list SKIP.
+ 2: # From Part VII's package (fable-model-mirrorarm/recount/compare_json.py), changed in this line, the list SKIP, the rule left_out and what is said of them.
- 7: example results.0 (the first entry of the list "results").  Keys that hold times, run times, command lines or lists of files
- 8: are left out.  Prints how many numbers were compared, how many differ and the largest difference; exit code 1 if a number
+ 7: example results.0 (the first entry of the list "results").  Keys that hold times, run times, command lines, names of programs,
+ 8: or lists and hashes of files are left out, and the mark of ternary_step.py that only the draft of that text can give.  Prints how many numbers were compared, how many differ and the largest difference; exit code 1 if a number
- 16: SKIP = {"time", "seconds", "argv", "written", "made", "finished", "files", "files_read", "row_files", "files_used", "at", "run_seconds", "python", "libraries", "stored"}
+ 16: SKIP = {"time", "seconds", "argv", "written", "made", "finished", "files", "files_read", "row_files", "files_used", "at", "run_seconds", "python", "libraries", "made_by", "sha256", "inputs_sha256", "literal_found_in_the_relayed_text"}
+ 17: 
+ 18: 
+ 19: def left_out(k, v):
+ 20:     return k in SKIP or k == "stored" and isinstance(v, str)                   # "stored" is a time in one file and holds numbers in another
- 33:         for k in sorted((set(a) | set(b)) - SKIP):
+ 37:         for k in sorted(k for k in set(a) | set(b) if not left_out(k, a.get(k, b.get(k)))):
```

Left as it was: the places that the programs and their results name are those of the text as it was checked (Section 11.7, Table B25, Section 13.4 and so on), and the numbers in square brackets are those of the paper's list of references. "The notes", "point B2" and, in a comment of the second program, `sources.md` are papers of the checkers that are not here.

### 3.3 What is not here

- The two drafts and the notes that came with them. Of the first nothing is here but the values that the program had typed in (`relayed`); of the second only the lines of `recount/diodes_draft_numbers.txt`.
- The checkers' reports, their notes on the sources, their second calculations and small scripts, and the text of a maker's manual that one of them had read.

### 3.4 Runs

From a copy of the package, with the commands of `README.md` (f), on the processor. Every value of the new result was set beside the stored one, not only the numbers that `compare_json.py` compares.

| what was run | Python | time | numbers | what differs |
|---|---|---|---|---|
| `recount/ternary_step.py` | numpy 2.4.6 | 0.2 s | 383 numbers, every one equal to the last bit | the program's name (1); the time of day (1); names and hashes of the files that were read (4); the mark that a typed value stands in the draft (45) |
| `recount/ternary_step.py` | numpy 1.26.4 | 0.1 s | 383 numbers, every one equal to the last bit | the program's name (1); the time of day (1); names and hashes of the files that were read (4); the mark that a typed value stands in the draft (45) |
| `recount/diodes_without_bias.py` | numpy 2.4.6 | 0.6 s | 2,971 numbers, every one equal to the last bit | the program's name (1); the time of day (1); names and hashes of the files that were read (4) |
| `recount/diodes_without_bias.py` | numpy 1.26.4 | 0.6 s | 2,971 numbers, every one equal to the last bit | the program's name (1); the time of day (1); names and hashes of the files that were read (4) |

The names and hashes that differ: the manuscript and the draft stand in the stored results, `paper_lines.md` and `diodes_draft_numbers.txt` in new ones; and `model/common/plan8_values.json` has another hash (stage 1). No number depends on them. Before the programs were changed, the checkers' own forms were run again too, beside the whole manuscript and the drafts: every number equal to the last bit.

## Stage 4: the package in line with the paper's text of 31 December 2026

A short step, by further AI subagents (Claude Opus 5.6), each going on from the one before, after the changes made to the paper's text on that day. It changed no program and no stored result: only `recount/paper_lines.md` and words in the documents.

### 4.1 The lines of the paper that two programs read (`recount/paper_lines.md`)

It got the lines as they stand in the paper's text of 31 December 2026 (SHA-256 of the manuscript `EF0356BDED74107B...`); before, it had those of 28 December, which the checkers' programs had read. 88 of the 93 lines are the same, word for word. The other five:

| place | what | in the text of 28 December | in the text of 31 December | its numbers |
|---|---|---|---|---|
| Section 13.1, Table 16 | row "mixer, two per tap" | 0.85 THz, 9.25 dB lost, 2,660 K, 1 to 2 mW of oscillator [25] | 0.85 THz, 9.25 dB lost, 2,660 K, 1 to 2 mW of oscillator [25]; at 0.3 THz barrier diodes with 0.006 to 0.2 mW [55, 56] | all still there, others came in |
| Section 13.6, Table 17 | row "pJ per read from the supply" | 8,700 / 26,000 with the only published efficiency of a pump source; 0.71 / 1.3 with one that loses nothing | 8,700 / 26,000 with the best efficiency found for a pump source in continuous operation; 0.71 / 1.3 with one that loses nothing | the same |
| Section 13.6, Table 17 | row "what is not published" | the same, and a device with this value | the same; the loss that goes with this value was not found | the same |
| Appendix B.4, Table B17 | the caption | ... What exists, the cheapest first; a selection from ... | ... What exists, the cheapest first by the lowest number of a row; a selection from ... | the same |
| Appendix B.4, Table B17 | row "graphics card, Ternary Bonsai 2.5 [11]" | 1.55; 0.81 with the multi-token head | 1.55 with the smaller file, 1.77 with the file of Part III's number; 0.81 with the multi-token head | all still there, others came in |

In Table B17 these rows changed places: four chips and designs for ternary weights [48]; Part III's lanes (external); the arms' clock from the supply at 0.2 % (this Part); Taalas HC1 [16].

**No number depends on it.** `ternary_step.py` and `diodes_without_bias.py` were run with four texts in the place of this file: the new lines, the old ones, and each whole manuscript, that of 28 December and that of 31 December. Each time all 383 and 2,971 numbers that they make were the same, and equal to the stored ones to the last bit.

### 4.2 Words in the documents

- **The dates of the author's cloud tasks** (`cloud/README.md`, `PROVENANCE.md`) go by one clock now. "26 and 27 December" had mixed the clock of the cloud machine with that of the study's computer. The study's own files that say so stay as they are: `model/PLAN8.md`, line 17, and the first lines of the copies in `model/design/cloudcheck/`.
- **The two additions** (`README.md`, `PROVENANCE.md`): one more subagent has made 85 of their numbers, or pairs of them, again. The numbers of both as the text of 31 December prints them, 98 values in 60 places, were also set beside the stored results of the two programs: all agree.
- **The earlier Parts** (`README.md`). It said that the package changes no number of Parts I to VII. It says now, as the paper does, that it changes no text of theirs, and that for two of their numbers the study finds another value.
- **Two results in the guide** (`README.md`, commands c and d). The result files of the two blind recounts and of the row of 16 cells hold one number more each than `compare_json.py` prints, because it leaves out a run time or a count of files; the guide says so now. And it says that the long kinetic run comes out equal to the last bit only with the study's own installation of Python, and what is different with the other one (Section 4.3).
- **The rest.** The title, the quotations and the numbers of all sections, tables and figures that the documents name were looked up in the text of 31 December. No section, table or figure of the text of 28 December has another number there; Section 11.7, Appendix B.7 and Table B25 are new. Of the section on the limits, which `README.md` quotes as a whole, three sentences have other words there. Every table cell and sentence of the paper that the recount compares holds the same numbers as before (`recount/compare_recount.log`).

### 4.3 Runs

On the processor, compared with the stored results.

| what was run | Python | time | result |
|---|---|---|---|
| `recount/ternary_step.py`, with the lines of the text of 31 December | numpy 2.4.6 | 0.2 s | 383 numbers, every one equal to the last bit; what else differs from the stored result is what Section 3.4 names |
| `recount/ternary_step.py`, with the lines of the text of 31 December | numpy 1.26.4 | 0.1 s | 383 numbers, every one equal to the last bit; what else differs from the stored result is what Section 3.4 names |
| `recount/diodes_without_bias.py`, with the lines of the text of 31 December | numpy 2.4.6 | 0.6 s | 2,971 numbers, every one equal to the last bit; what else differs from the stored result is what Section 3.4 names |
| `recount/diodes_without_bias.py`, with the lines of the text of 31 December | numpy 1.26.4 | 0.6 s | 2,971 numbers, every one equal to the last bit; what else differs from the stored result is what Section 3.4 names |
| `model/physics/cl_k2_row.py`, 0.85 ps, as in Section 2.8 but with the other installation (run by one of the subagents that prepared the files for the repository) | numpy 2.4.6 | 1,099 s | `cl_k2_85.json`: 135 of 248 numbers not equal to the last bit, largest relative difference 1.1e-04; a read differs by at most 8.1e-06 steps; the last lines printed are the same |
| the package in its stored form (every `.json` as `.json.gz`): checked and unpacked with `unpack.py`, then the commands of `README.md`, (a) to (f), as they are written there, but for the kinetic run of 19 minutes | numpy 2.4.6 | 7 min | 26 commands, none ended with an error; 6 comparisons with `compare_json.py`, in all of them every number equal to the last bit |

The recount and its comparison ran again with that text (`recount/recount.log`, `compare_recount.log`), and so did the searches of Section 2.8: nothing found.

## Stage 5: the package in line with the paper's text of 1 January 2027, and two phrases

The paper's text changed once more on 1 January 2027; its Appendix D.7 gives the account, and Section 5.5 below says what changed in the text later on that day. A further AI subagent (Claude Opus 5.6) brought the words of the documents in line with it, and it put two phrases right that had been seen before and left. No line of a program that runs, no stored result and no picture changed: only the head of `recount/paper_lines.md`, one word in the text at the head of `unpack.py`, and words in the documents.

### 5.1 Two phrases

- **`MODEL.md`,** under "Which files". It said: "The sections 11 to 16 are about programs that were used alone; each says so." The pair program was in part joined with the kinetic one (the paper's Section 11.5). It says now: "The sections 11 to 15 are about single programs, and each says so; Section 16 names the programs of the author's cloud tasks." A further subagent on the same model changed this stage's first form of the sentence once more, after the check of the files for the repository had found, on the same day, that Section 16 does not say so.
- **`unpack.py`,** line 15, in the text at its head. It said: "the .npz files of stored rows, networks, waves and profiles". It says now: "the .npz files of stored rows, networks, waves and texts". All 88 `.npz` files were opened: 54 hold arm rows, 15 packed networks, 4 waves in time, and 15 text as bytes (14 what the small network wrote, one the windows of the published Parts on which it is tested). None holds a profile along an arm. With the words of lines 14 and 15 turned back, the file is Part VI's, byte for byte.

### 5.2 The lines of the paper that two programs read (`recount/paper_lines.md`)

All 93 lines are word for word the same in the text of 1 January 2027 (SHA-256 of the manuscript `8C5B5F3CE328E44C...`) as in that of 31 December. Only the head of the file, which names the text, is new. `ternary_step.py` and `diodes_without_bias.py` were run with six texts in the place of this file: its forms of 28 December, of 31 December and of 1 January 2027, and the whole manuscript of each of these days. Each time all 383 and 2,971 numbers that they make were the same, and equal to the stored ones to the last bit.

### 5.3 Words in the documents

- **Days and names** (`README.md`, `PROVENANCE.md`, this file). The days on which the package was put together have 1 January 2027 beside them. What the documents called the last changes of the paper's text, and its final text, are the changes and the text of 31 December, and they say so now. `README.md` says what came into the paper on 1 January 2027, and that no program belongs to it.
- **The rest.** The title, the quotations and the numbers of all sections, tables and figures that the documents name were looked up in the new text. No section, table, figure or reference has another number; Section 15.4 and reference [63] are new. The section on the limits, which `README.md` quotes as a whole, and every row of every table are word for word the same. The 98 values in 60 places where the text prints numbers of the two additions agree with the stored results again. The recount and its comparison with the paper (1,071 table cells, 120 numbers in 30 sentences, no difference) wrote the same files as on 31 December, byte for byte.

### 5.4 Runs

On the processor, compared with the stored results.

| what was run | Python | time | result |
|---|---|---|---|
| `recount/ternary_step.py`, with the lines of the text of 1 January 2027 | numpy 2.4.6 | 0.2 s | 383 numbers, every one equal to the last bit; what else differs from the stored result is what Section 3.4 names |
| `recount/ternary_step.py`, with the lines of the text of 1 January 2027 | numpy 1.26.4 | 0.2 s | 383 numbers, every one equal to the last bit; what else differs from the stored result is what Section 3.4 names |
| `recount/diodes_without_bias.py`, with the lines of the text of 1 January 2027 | numpy 2.4.6 | 0.7 s | 2,971 numbers, every one equal to the last bit; what else differs from the stored result is what Section 3.4 names |
| `recount/diodes_without_bias.py`, with the lines of the text of 1 January 2027 | numpy 1.26.4 | 0.7 s | 2,971 numbers, every one equal to the last bit; what else differs from the stored result is what Section 3.4 names |
| the package in its stored form (every `.json` as `.json.gz`): checked and unpacked with `unpack.py`, then the commands of `README.md`, (a) to (f), as they are written there, but for the kinetic run of 19 minutes | numpy 2.4.6 | 7 min | 26 commands, none ended with an error; 6 comparisons with `compare_json.py`, in all of them every number equal to the last bit |

The searches of Section 2.8 ran again: nothing found. After the changes that Section 5.5 describes, the recount, its comparison with the paper, the two programs and the searches ran once more, with the same results.

### 5.5 What changed in the text later on that day

Later on 1 January 2027 the text changed in the places of this table and in no other. The sentence on the author's view was worded anew at the author's wish, and the end of the paper's Appendix D.7 tells of it. One sentence of that appendix got other words because the paper was built again: the corrections of which it speaks had been read since, so its old form would have become false.

| place | before | now |
|---|---|---|
| the abstract, the end of its second paragraph | "...; this is the author's view and no result of this Part." | "...; this is the author's view. What this Part has beside it is a part of the ternary unit's performance: the pace of its cells in the model, not of a machine." |
| Section 1.5, behind the author's two quoted sentences | "This is the author's view, and no result of this Part." | "This is the author's view." |
| Appendix D.7, in its last paragraph | "When the paper was built for the last time, nobody had read these last corrections." | "When the paper was built with these corrections, nobody had read them." |
| the same, behind that sentence | – | six sentences more: who has read these corrections since, and the account of the new words on the author's view |
| SHA-256 of the manuscript | `38C73445F18C53B4...` | `8C5B5F3CE328E44C...` |

Two further AI subagents (Claude Opus 5.6), one after the other, brought the package in line with these changes. No line that a program reads changed: none of these passages is among the 93 lines of `recount/paper_lines.md`. With the whole manuscript, as it is now, in the place of that file `ternary_step.py` and `diodes_without_bias.py` gave all 383 and 2,971 numbers again, equal to the stored ones to the last bit, and `recount/paper_values.json`, read from that text, came out the same byte for byte. What Section 5.3 says of the text holds for it too; it was looked up again. So only words changed in the package: the hash in the head of `recount/paper_lines.md` and in Section 5.2, the row of that file in `PROVENANCE.md`, two sentences in `README.md`, and words of this stage. No program, no stored result and no picture changed.
