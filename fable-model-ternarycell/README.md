# fable-model-ternarycell: the model of The Fable Computer, Part VIII

The model package of "The Fable Computer, Part VIII: A Ternary Computing Unit of Mirrored Graphene-Plasmon Arms for a Language Model with Weights of −1, 0 and +1".

**Status.** Everything here is a model. No cell, no row and no reader of this kind has been built or measured, and the language model that the request names was not run; its weights were not
downloaded. The package is not one of the released model chains of Parts I to III, and it changes no text of Parts I to VII; but for one estimate of Part VII and one small power in Part IV the study finds another value (the paper's Section 15.2). It holds the study of 27 December 2026 as it was run: Part VII's two
codes, extended to a ternary cell and a row of cells, with every arm row that they stored; a design program, kinetic programs, field calculations, the arithmetic of a machine around the unit and
its independent check, Part IV's circuit of a pumped pair of diodes extended to the unit, small ternary networks, the plan, all reports, and the programs of the paper's figures. It also holds the
programs and outputs of the author's cloud tasks from which the study started or which it checked (`cloud/`). The two codes give the counts of the paper; everything else is one program or one set of
programs each, and the paper says which.

All programs were written and run by AI: by subagents (Claude Opus 5.6) and by the one session that led the study, the orchestrating session (Claude Fable 5.2). Further subagents put the package together on
28 and 31 December 2026 and on 1 January 2027, on 31 December under a second orchestrating session on the same model and on 1 January under a third. No human expert has checked any of it.

- `MODEL.md`: what the programs compute, with file and function for every statement.
- `PROVENANCE.md`: program, device, rows, run time and time of day of every stored result; its last section lists known slips of the orchestrating session's summary.
- `CHANGES_FROM_THE_STUDY.md`: what is different here from the study's folder, what was left out, and how it is made again.
- `cloud/README.md`: what the author's cloud tasks were, and which of their claims the study found again.

**The author's cloud tasks** (`cloud/`). The author ran three Claude tasks in the cloud that belong to this Part: (1) a first model of the cell and of rows of cells, with one program for the rows, Part VII's kinetic program for the hot cell, and an ideal reader; (2) a task on Part IV's pumped pair
of diodes as the reader of an arm; (3) a task on a read by light, of which only the record came to the study's computer. The figures in them are the cloud tasks' own claims. Subagents of this study checked them, and `cloud/README.md` names the report for each. The numbers of the paper are the study's own.
After the study, on 30 and 31 December 2026, two additions to the paper were drafted in cloud tasks of the author. Their drafts are not here; the programs that made their numbers again from the stored results are (command f).

**What came into the paper last.** Section 15.4 and the passages on speed in the abstract and in Section 1.5 came in on 1 January 2027 (the paper's Appendix D.7). No program belongs to them, because every number of the study in them stands in another section too. Later on that day the text changed in these places and in no other: the sentence on the author's view in the abstract and in Section 1.5, worded anew at the author's wish; the end of Appendix D.7, which tells of it; and one sentence of that appendix that a new build of the paper would have made false. No line that a program of this package reads changed (`CHANGES_FROM_THE_STUDY.md`, Section 5.5).

## What is needed

| for | Python with | beside this package |
|---|---|---|
| the recount of every count of the two codes | numpy | nothing |
| the two blind recounts | numpy, scipy | nothing |
| a stored arm row of the first code run again | numpy, scipy | Part VII's package in plain form, as a folder named `part7` |
| a stored arm row of the second code run again on the processor | numpy, scipy, PyTorch | Part VI's package `fable-model-driftgate` |
| the design program, the kinetic programs, the small networks | PyTorch (the processor is enough) | nothing |
| the machine arithmetic, the pumped pair, light | numpy (scipy for a few) | nothing; one test wants Part IV's package, one program Part III's |
| the arithmetic of the two additions | its standard library | nothing |
| the pictures | Blender 5.3 and the font Arial | nothing |

Tested on 31 December 2026 with Python 3.11.6, numpy 2.4.6, scipy 1.17.1 and PyTorch 2.6.0+cu124 on Windows 11; the study used numpy 1.26.4 with PyTorch 2.6.0+cpu for part of its runs on the processor. Some programs write file names with the
Windows separator; run them on Windows, or replace it.

**Which jobs ran on a graphics card.** The first code ran on the processor only. The second code made most of its rows with noise on an NVIDIA graphics card with 12 GB, nearly all in numbers of 32 bits. On the card ran also the design program's second sitting, whole rows of the
kinetic program, and the training and most tests of the two larger networks. No command below needs a card. The processor gives the same numbers up to rounding: rows of the second code run on both differ by at most 4 x 10^-6 steps (the paper's Appendix A.3), and the
two larger networks give their stored losses within 3.5 x 10^-4. A row with noise comes out digit for digit only on the engine that made it.

## How the results are stored

In the repository every `.json` file of this package (settings, results, stored rows, tables) is stored gzip-compressed as `.json.gz`: the whole package takes about 84 MB in place of 188 MB. The programs read plain `.json` files, so they are run in a working copy:

    python unpack.py ../../part8-work/fable-model-ternarycell                        # this package; the target is a new folder outside the repository
    python ../fable-model-mirrorarm/unpack.py ../../part8-work/part7                 # Part VII's package under the name part7: for the first code
    python ../fable-model-driftgate/unpack.py ../../part8-work/fable-model-driftgate # Part VI's package: for the second code on the processor

`unpack.py` (standard library only) copies the package, unpacks every `.json.gz` and checks each unpacked file against `STORED.sha256`. `python unpack.py --check` checks the package as it is stored and writes nothing. The recount of command (a) reads both forms and can be started in the package itself.

**Work in the copy, never in the package itself.** Most programs write their results over the stored ones. One does worse: `model/design/g_read.py` counts the rows of `model/design/card/rows/`, which are not in the package, and writes an empty result over a stored one when it finds none.

## Commands

Run from the top folder of a working copy. All were run in this way on 31 December 2026, on the processor, on one or two threads; the results stand with them.

(a) **The counts of the paper from the stored rows of both codes**, in the paper's words, and their comparison (numpy only; 7 s and under 1 s):

    python recount/recount.py
    python recount/compare_recount.py

Result: 900 whole and 1,256 decimal numbers beside the codes' own result files and 900 and 1,152 beside the two blind recounts, 0 and 0 differences; beside the paper as printed 12 tables with 1,071 cells and 30 sentences, 0 differences in all. One part alone: `python recount/recount.py rows` (the others: `cell`, `swapped`, `twobit`, `activation`, `unequal`, `trim`, `added`, `predictions`). The part `added` makes the counts that the paper calls counted for its check: rows of unequal arms joined to 64 cells, equal arms joined to 128, two bits per slot joined to 32, the noise of a slot without a burst, how the two codes' noise differs, and how close to an empty sheet an arm comes. The printed output is stored in `recount/recount.log` and `recount/compare_recount.log`.

(b) **Stored arm rows run again** and set beside the stored outputs (first code: 31 s; second code: 2 min):

    python recount/rerun_row.py first
    python recount/rerun_row.py second

Result: 32 rows of the first code, 1632 outputs, largest difference 6.9e-13 (they are stored with 12 digits); 16 rows of the second code, 816 outputs, largest difference 0 with numpy 2.4.6 and 0 with numpy 1.26.4, which had made them. Outputs have sizes up to about 0.6. Another file of rows can be named; the program's head says how.

(c) **The blind recounts again** (numpy and scipy; about 10 s each):

    python model/recount_first/recount8.py .
    python recount/compare_json.py model/recount_first/recount8_first.json recount8_first.json
    python model/recount_second/recount8.py again_second.json
    python recount/compare_json.py model/recount_second/recount8_second.json model/recount_second/again_second.json

Result: first code 9,635 numbers, but for the run time every one equal to the last bit; second code 14,019 numbers, every one equal to the last bit. The commands print 9,634 and 14,018, one number less for each file, because `compare_json.py` leaves out the run time in the first and the count of row files in the second. `model/recount_first/selftest8.py` and `model/recount_second/plain8.py` are second readers with plain loops.

(d) **The single programs, each on a small case.** Each writes its result where the call says or over the stored one; `compare_json.py` sets two files beside each other.

    cd model/design
    python q_c_inner.py 0.85 again_c.json 1                                   # the design program: the weight on the inner gate alone, noise to first order (54 s)
    python ../../recount/compare_json.py q_c_85.json again_c.json
    cd ../physics
    python cl_k0_check.py p7                                                  # the kinetic program of the cloud task beside Part VII's: the hot arm in one slot (48 s)
    python cl_k2_row.py p7 0.85 again_k2.json 1                               # one of the two kinetic inputs of the machine's second sitting (19 min)
    python ../../recount/compare_json.py cl_k2_85.json again_k2.json
    cd ../arch2
    python machine9.py out/again9.json                                        # the machine arithmetic: energy per token by part (under 1 s)
    python ../../recount/compare_json.py out/machine9.json out/again9.json
    cd ../..
    python recount/small_network.py                                           # the small ternary network, clean and with errors (40 s)

Result: design program 281 numbers, every one equal to the last bit; the cloud task's kinetic arm gives Part VII's stored line in every printed digit; its row of 16 gives 249 numbers, every one but the run time equal to the last bit with the installation of Python that the study had used for it (more below); machine arithmetic 4,512 numbers, every one equal to the last bit; small network without errors loss 1.968651 (stored 1.968605), with dense noise of 20 dB a KL divergence of 1.0263e-02 per byte (stored 1.0263e-02), with one wrong count in 1,000 reads 1.5521e-03 (stored 1.5521e-03) and 110,029,677 wrong reads of 110,058,536,960 (stored 110,029,677). `python recount/small_network.py checker` runs the same network in the independent check's own program, `others` the other packed ones.

**The row of 16 comes out equal to the last bit only with the study's own installation** (numpy 1.26.4 with PyTorch 2.6.0+cpu). With numpy 2.4.6 and PyTorch 2.6.0+cu124, with which every other command here was run, the last lines that the program prints are the same, but 135 of the 248 numbers that `compare_json.py` compares (it leaves out the run time) differ in their last digits: by at most 1.1 x 10^-4 of their size, and a read by at most 8.1 x 10^-6 steps. `compare_json.py` then ends with the exit code 1.

(e) **Two causes that the paper names**: why the second code's read of a held arm changes from slot to slot (Section 6.7 and Appendix B.1), and what Part IV's pair takes from its pump (Appendix B.5):

    python recount/trace_run.py first 85
    python recount/trace_run.py second 85
    python recount/trace_read.py 85
    python recount/part4_pump_current.py

Result (18 s, 13 s, 1 s and 8 s): at the high set the second code's own read of a held arm changes from slot to slot by 1.52 x 10^-3 steps and the first code's by 1.87 x 10^-6; read over exactly one period the second code's wave is steady to 1.04 x 10^-6 steps. Its third harmonic has 11 % of the size of the first at the high set and 4 % at the low one. Part IV's pair at 0.94 V: read over Part IV's 23.67 periods of the pump -0.0060 mW, read over whole periods +0.0213 to +0.0220 mW from the pump into the pair; at 0.88 V +0.0542 against +0.0815 to +0.0822 mW.

(f) **The arithmetic of two additions to the paper** (each under 1 s): the ternary step alone (Section 11.7, Table B25, and the arithmetic in the paragraphs on other holders of a trim in Section 9.4); and diodes without bias as readers of a tap (the last two paragraphs of Section 13.4):

    python recount/ternary_step.py
    python recount/compare_json.py recount/ternary_step.json again_ternary_step.json
    python recount/diodes_without_bias.py
    python recount/compare_json.py recount/diodes_without_bias.json again_diodes_without_bias.json

Result: the first program 383 numbers, every one equal to the last bit, the second 2,971 numbers, every one equal to the last bit, with both Python installations. The first prints for every number up to three values: what the draft of the section said, what the printed entries of the paper give, and what the stored results give; the paper takes its numbers from the last. The second begins with the paper's own energies, which come out again (7.1 / 14.4 J per token with a trim, 9.4 / 25.1 J without), and passes 7 of 7 tests of its own. The drafts are not in the package: so 45 marks of the first program, whether a typed value stands in the draft, stay empty here, and the second reads the draft's numbers from `recount/diodes_draft_numbers.txt`. What both read from the paper is in `recount/paper_lines.md`. The published values that go in stand in `recount/ternary_step_sources.json` and in the dictionary `SOURCES` of the second program, each with the place where it was read (numbers in square brackets are those of the paper's list of references). One part that the second program marks as "NOT in the passage", the detector of 2023 at 1.2 THz, came into the paper after the program had run (reference [62]).

(g) **The data and the pictures of the figures:** `figures/README.md`. More programs were started when the package was put together: `CHANGES_FROM_THE_STUDY.md`, Sections 1.10, 2.8, 3.4, 4.3 and 5.4.

## What can be checked from this package

| statement of the paper | from this package |
|---|---|
| every count, F, spread, error, step and trim of the two codes in Tables 7, 8, 9 and B1 to B9, and the counts of which the paper says "counted for the check of this text" | yes, command (a) |
| a row is what its label says | samples, command (b); any row of the first code in the same way; rows of the second code made on a card need one (`model/second/again8.py`) |
| the design program's predictions, and how the codes' counts lie to them (Appendix D.3) | the stored predictions and the comparison, command (a). That they are older than the counts cannot be seen from a repository: `PROVENANCE.md` gives the times that the study's files had |
| the design program's rows with all errors at once, long reads and the far tail (Tables 10, B10 to B12) | the stored counts and spreads. The arm rows are not here (243 MB); the programs make them again in about an hour of a graphics card like the study's |
| the hot cell, the strip as a line, the reader (Section 13) | programs, inputs and results; samples were run again |
| the energies per token (Tables 14, 15 and B16 to B22) | yes: arithmetic that runs in seconds. Its two kinetic inputs can now be made again too, with the cloud task's program (command d, which also says with which installation of Python they come out to the last bit) |
| the ternary step alone (Section 11.7, Table B25), the arithmetic on other holders of a trim (Section 9.4), diodes without bias (Section 13.4, its last two paragraphs) | yes, command (f): arithmetic on the stored results. The published values that go in are typed, each with the place where it was read |
| the runs of a pumped pair joined with kinetic arms (Section 11.5, Table B21) | yes: `model/pump/u2_joined.py` with the cloud task's joined program, extended |
| the small ternary networks (Section 10) | the networks and the tests on the stored windows of text; not the training, digit for digit, because a text taken out of the papers will not be the same byte for byte |
| the language model of the request | no: neither its weights nor its whitepaper is here |
| the values from published papers | no: the lists `sources.md` name them and say how much of each was read; for the two additions `recount/ternary_step_sources.json` and the dictionary `SOURCES` in `recount/diodes_without_bias.py` name them |
| what a subagent opened, and that it did not look into a closed folder | no: this rests on the subagents' reports |

## Folders and files

`model/` is the study of 27 December 2026, one folder for each task ("lane" in the files), with the layout that it had. On top of it: `PLAN8.md` (the plan, written before any run, with its amendments), `RESULT_ROUND1.md` (the orchestrating session's summary for the author, not a source), and the
three scripts that started the subagents (`round1_main.js`, `round1b_main.js`, `round1c_main.js`).

| folder | name in the paper | what is in it |
|---|---|---|
| `model/first/` | the first code | `cell8.py`, `sim8.py`, `fast8.py` (the model and its step), `arms8.py`, `sets8.py`, `t0_8.py`, `u8.py` (the sets), `reader8.py` (the read), `rows/` (all arm rows), `result8_first.json` |
| `model/second/` | the second code | `cell4.py`, `cell8.py` (processor), `cell8_gpu.py`, `cell8_f4.py` (graphics card, 64 and 32 bit), `arms8.py`, `drive8.py`, `sets8b.py`, `t0.py`, `u8.py`, `reader8.py`, `rows/`, `raw/` (rows without a count), `result8_second.json` |
| `model/recount_first/`, `model/recount_second/` | the blind recounts | `recount8.py`, its result, and the rows that were run again |
| `model/merge/` | the orchestrating session's comparison of the two codes | `compare8.py`, `COMPARE8.md`; lists of hashes of the study; the launch script as it was started twice |
| `model/design/` | the design program | `leap8.py`, `adj8.py`, `predict8.py` with `predictions8.json`; `q_*.py` (single questions); `cloudcheck/` (check of the first cloud record); second sitting: `g_*.py`, `card/`, `REPORT_G.md` |
| `model/physics/` | the physics check: the kinetic program, the field calculation, arithmetic on published devices | `kin8.py`, `p2_*.py` (hot cell), `p3_*.py` (strip and reader), `p4_*` to `p8_*` (lines, holders, tiers, table of parts), `p7/` (Part VII's kinetic programs) |
| `model/arch/`, `model/arch2/` | the machine arithmetic, first and second sitting (the second holds) | `unit8.py` (the unit bit by bit), `machine8.py`; `reader9.py`, `machine9.py`, `chips9.py` |
| `model/err/` | the small ternary networks | `net8.py`, `train8.py`, `unitnet8.py`, `net/`; second sitting: `g_*.py`, `card/`, `REPORT_G.md` |
| `model/check/` | the independent check | `c1_*.py` (machine), `c2_*.py` (network), `findings.json` |
| `model/pump/` | the pair program: Part IV's pumped pair in the unit | `pairfast.py`, `pumplib.py`, `u0_*` to `u4_*`, `joint8.py`, `p4pkg/`, `p7arm/` (modules of Parts IV and VII) |
| `model/photon/` | the check of a reader by light | `photlib.py`, `v1_*` to `v4_*` |
| `model/common/` | | the plan's numbers as a file, the layout of result files, `with_gpu.py` (one job at a time on the graphics card) |
| `cloud/` | the cloud records | the programs and outputs of two cloud tasks of the author and the records of two (`cloud/README.md`). The folder keeps the name that it had in the study, because programs of five of these tasks look for it there |
| `recount/` | made for the package | `recount.py`, `compare_recount.py`, `paper_values.json` (the paper's tables as printed), `rerun_row.py`, `small_network.py`, `trace_run.py`, `trace_read.py`, `part4_pump_current.py`, `compare_json.py`, stored outputs; for the two additions `ternary_step.py` with `ternary_step_sources.json`, `diodes_without_bias.py` with `diodes_draft_numbers.txt`, the stored result of each under its own name, and `paper_lines.md` (the lines of the paper that both read) |
| `figures/` | | programs and data of the fifteen figures (`figures/README.md`) |

In a task's folder `REPORT.md` is its report with its own lists of failed tests and rule breaks, `notes.md` the working notes, `FOR_THE_PAPER.md` what it asked the paper to say, `ROWS8.md` the layout of stored rows, `HANDOVER8.md` a letter to the next subagent, `sources.md` the literature that it used.

## Names used in the files

| name in the files | name in the paper |
|---|---|
| `P`, `N` | arm P, arm N |
| `H`, `L`; `Si`, `SoL`, `SoR`; `TL`, `TR` | the high set, the low set; the inner S gate, the two outer ones; the halves of the top gate |
| `A85S` | the arm (Part VII's strip-read arm) |
| `trit`, `t`; `zero-high`, `zero-low` | the weight; the two forms of the weight 0 |
| `g`; `q` | the clock factor; the value for which the input stands |
| `K`; `n`; `c`; `v`, `w` | cells on one read; cells whose weight is not zero; the count; the read along and across the axis |
| `plain`, `parity` | the nearest count, the parity rule |
| `eps` | error of an arm's length as a fraction |
| `85`, `40`; "first ; second", "0.85 / 0.40" | friction time 0.85 ps, 0.40 ps; the two codes; the two friction times |
| scale 1, 2 (`test_n1`, `test_n2`; `test1`, `test2`) | thermal noise, twice the noise |
| `tune_nf`, `tune_n1`; `tune0`, `tune1`; `twin_nf`, `twin1` | tuning rows without and with noise; the counted rows once more without noise |
| resident, swapped | held weights, swapped weights |
| base size, full size | the plan's first and final numbers of rows; the paper gives the full size |
| **sets of the two codes** (with `-85` or `-40` for the friction time) | |
| `T0` | single arms and cells without noise (Table 7) |
| `R-SG`; `R-OO` | held weights with the sign input; with bursts on or off |
| `S-SG` | swapped weights |
| `B2-SG`; `B2-OO` | two bits per slot with signed sizes; with sizes from zero |
| `A8` | one slot per activation |
| `U` | unequal arms |
| **versions of the unit** (`arch`, `arch2`, `err`, `check`) | |
| `D1`, `D4`, `D16` | the digital version with one, four and sixteen cells per read |
| `A2`; `A8` | two bits per slot; one slot per activation |
| `q80`; `odd` | the usual 8-bit block; the form without a zero that the sign input needs |
| the line | Part III's pass line, 42.5 dB |
| reader A | the reader of published parts |
| `relayed`, "the report"; `from_print`; `stored` (in the two results of command f) | what the draft of an addition said; what the printed entries of the paper give; what the stored results give |
| **numbers of questions** | |
| `Q-A` to `Q-F` | the questions of the plan, Section 0 |
| `P1` to `P8` (`physics`); `M1` to `M8` (`arch2`); `U0` to `U5` (`pump`); `V1` to `V4` (`photon`) | the parts of these tasks |
| `G1` to `G8` (`design`, `err`) | the parts of their second sittings on the graphics card |
| `D1`, `D2`, `D3` (`err`) | damage, random seeds, error correction (Sections 10.2 to 10.4) |
| tight, middle, loose | the three classes of errors of Table 10 |
| "the brief", "rule 10", `RULES8.md` | the task text of the subagents and its working rules; not in the package. Rule 10 kept the cloud records and the whitepaper from being published; for the cloud tasks' programs and records the author lifted it on 28 December 2026 |

## Who checked what

Every check was made by an AI; no human has repeated any of them. What each found stands in the reports and in the paper's Appendix D.

- **The two codes** repeated stored rows of Part VII before anything new was run, and passed every test that the plan had set. The subagents of one code did not open the folders of the other, by their reports.
- **Every count of the plan's sets was made again** by another subagent for each code, with a reader written from the plan alone, whose result was stored before the code's own files were opened. No count differed. The recounts also ran 2,973 and 775 stored rows again.
- **Predictions** of all sets were stored by the design program before either code had counted a row.
- **The orchestrating session** wrote the plan and compared the two codes (`model/merge/`).
- **The machine arithmetic and the error test** (their first sittings) were rebuilt in part by an independent check with programs of its own; its 36 findings are in `model/check/findings.json`.
- **The design program, the kinetic program, the field calculation and the pair program** each gave their numbers as a single program (the pair program was in part joined with the kinetic one; the paper's Section 11.5). The second sittings and the last two tasks were checked by no other subagent during the study; checkers of the paper's text did the sums of the energies again.
- **The two additions** to the paper (command f) were drafted outside the study. Subagents made their numbers again from the stored results, each with one of the two programs, and read the sources on the web: 12 of 44 numbers of the first draft and 4 of 8 results of the second came out otherwise and were changed. One more subagent, which checked the changes made to the paper's text on 31 December, made 85 of these numbers or pairs of numbers again with a program of its own that is not here; none was different (the paper's Appendix D.7).
- **The package:** every file was compared with the study's by its hash, every changed file line by line or number by number (`CHANGES_FROM_THE_STUDY.md`). `recount/recount.py` was written for the package by the subagent that wrote this file; it is not blind.

## Limits

Quoted from the paper, Section 14 ("What the model leaves out"). The sections, tables and references named there are the paper's.

> The limits stand in the sections where they matter. This is the list of those that belong to this Part. Two hold for everything. **Nothing is built:** no cell, no row and no reader of this kind has been made or measured. **No expert has checked it:** every plan, program, check and recount was made by AI, by the sessions and subagents that Appendix D names.
>
> The limits of the arm itself, which Part VII lists, hold here too: a contact of 150 Ω·µm that has not been measured near 1 THz, friction times that experiments put at 0.2 to 0.7 ps, S gates without resistance, a clock without jitter, and arms that share a clock line. By Part VII's arithmetic a common line takes 53 / 16 % of the margin of seven arms if the thresholds are not set anew; here 32 arms share each line (external; Part VII, Sections 5.1 and 12).
>
> **In the two codes:**
>
> - **One dimension.** Each arm is a fluid along a line. The electrons stay at 353 K, and the lengths are those as modelled, not the shorter ones of an arm as to be built. The edges of the gates are soft steps of 10 nm, and that width is a choice on which the wave depends (external; Part VII, Section 3.2).
> - **Arms that do not see each other.** The codes run every arm alone and add afterwards. In a real row neighbouring arms share strips and clock lines and lie 200 nm apart.
> - **A row that is a point.** The strips add exactly (Section 13.3).
> - **An exact reader.** Read axis, step and thresholds are exact numbers. The reader adds no noise.
> - **Ideal voltages.** The gate levels and the clock factor are what the plan says they are. Of all errors of manufacture the codes ran only the length of the arms: in rows at 1 % and without a trim, and with a trim only in single cells without noise.
> - **The weight on all three gates.** Rows with noise and the weight on the inner gate alone were run by the design program only.
> - **Counts of a few thousand.** No rate below about 10<sup>−3</sup> to 10<sup>−4</sup> was counted. The rates that a language model needs are estimates.
>
> **In the single programs:**
>
> - **The hot cell** is one kinetic program, with an assumed time of 2.5 ps in which the electrons cool and with the friction and the contact of cold electrons. No kinetic run changed a weight, had unequal arms in a row with noise, or joined the strip as a line with the arms; so the numbers for swapped weights rest on the noise of held ones.
> - **The classes of errors** in Table 10 are examples and not measured values. The errors were drawn independently of each other and from normal distributions. The trims were computed from the known length of each arm. A real trim is a measurement with an error of its own.
> - **The strip that is cut into four pieces.** Nobody calculated what the ends of two pieces see of each other.
> - **The pumped pair** is one circuit model with assumed values of the diode and with an ideal step-down, pump feed, reference waves and clocked supply. An assumed quality of the feed moves every energy with the efficiency of 0.8 × 10<sup>−6</sup> by −23 to +36 %. Pairs were run one at a time and without the differences from pair to pair with which Part IV estimates that a machine of 10,000 pairs is right in 0.6 and 2.5 % of builds at its two noise levels (external; Part IV, Section 1.5). A machine with held weights would need 16 to 26 billion pairs, on 8 to 13 times the area of its cells or more by the footprint that Part IV assumes (design arithmetic, one program). Shot noise above its full value, which was measured on such diodes at 77 K, was not run.
>
> **In the machine:**
>
> - **The language model was not run.** Its activations, the share of its zeros and its tolerance of errors are assumed or taken from a small network. The number form that the sign input needs has no zero. In the two larger test networks this form alone did 7.2 and 6.3 times the damage of the usual one, and what it would do to the language model is not known.
> - **The energies are sums over parts.** They leave out the switches, the losses between source and gates, the distribution of the clock, the drift of the readers, and the movement of data in the host. All of these would make the design look worse.
> - **The published parts are not one part.** The mixer works at 0.85 THz in a waveguide, the source at 0.86 THz with 0.23 mW, the amplifier's noise is assumed. Nobody has put them together on a chip, and not on the 5.6 µm² that a tap has. The load of a reader on a strip is taken as 0.5 fF, an estimate of Part VII; with 2 fF a read would take 2.4 / 2.5 times as long.
> - **Errors that many cells share,** from a clock line or a reader that is off, are taken as independent from cell to cell in the machine's sums and in the small networks.
> - **One program.** The sums of the second sitting were checked by no second program until the fact check of this text (Appendix D.7).
> - **Yield.** Held weights ask for 51.2 billion working arms. The price of dead cells was looked at in the small network only.
> - **Cost, manufacture, packaging and repair** were not looked at.
>
> **The question behind all of them** is Part VII's: is the wave needed? The study did not work out the simplest rival: the same weights in the same latches, with ordinary logic beside them and no wave. The numbers of Sections 7.5 and 11.3 say that this rival would win on energy (inferred).

## What is not in the package

- **The design program's arm rows from the graphics card** (243 MB), **training states of the small networks** (1.27 GB), and one packed network in full precision (39 MB) that served for a comparison.
- **The whitepaper of the language model**, its text, and any weight of that model.
- **Notes and hand-over files of the author's cloud tasks**, because they hold identifiers of these tasks; the record of a third cloud task is here, its programs never came to the study's computer.
- **The drafts of the two additions** and the checkers' reports on them. Of the draft on diodes eleven lines with numbers are here (`recount/diodes_draft_numbers.txt`), because the check reads them.
- **The texts on which the small networks were trained:** they are the published Parts of this series.
- **The task texts of the subagents and the reviews of the paper's text.** Dry runs, earlier versions that a lane replaced, most run logs.
- **Sentences of the author on how the session was run.** In the plan, the launch scripts and one note they are replaced by plain descriptions in square brackets.

`CHANGES_FROM_THE_STUDY.md`, Sections 1.7, 2.1, 2.2 and 3.3, names every group with its size and the program that makes it again.

## Licence

Code: Apache-2.0. Documentation and figures: CC BY 4.0. See `LICENSING.md` at the top of the repository.
