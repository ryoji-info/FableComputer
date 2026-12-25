# fable-model-mirrorarm: the model of The Fable Computer, Part VII

The model package of "The Fable Computer, Part VII: A Half Adder of Mirrored Graphene-Plasmon Cells with Metal Contacts, Without Drift
Current and Without Pump".

**Status.** Everything here is a model. No arm, gate, contact or read of this kind has been built or measured. The package is not one of
the released model chains of Parts I to III, and it changes no number of Parts I to VI. It holds the study of 23 and 24 December 2026 as
it was run: a contact test and three rounds of model work, with Part VI's two codes extended step by step, a design program, a third
program, a gain study and its checker, kinetic programs, their plans, reports, results and stored rows, the recounts of the counts, and
the programs of the paper's figures. One run in it does not belong to that study and was not planned: that of 25 December in
`model2/edge_check/` (the paper's Appendix A.3). A one-dimensional electron-fluid model of one arm, run by the two codes, gives the counts of the
paper; everything else is one program or one set of programs each, and the paper says which.

All programs were written and run by AI: by subagents (Claude Opus 5.6) and by the one session that led them, the orchestrating session
(Claude Fable 5.2). Four more subagents put the package together on 24 and 25 December 2026, and one more made small corrections after a
check of the files that enter the repository with the paper. No human expert has checked any of it.

- `MODEL.md`: the equations, values and rules as the two codes have them, with file and function.
- `PROVENANCE.md`: program, device, rows, run time and time of day of every stored result; its last section lists known slips of the
  orchestrating session's summaries.
- `CHANGES_FROM_THE_STUDY.md`: what is different here from the study's folder, what was left out, and how it is made again.

## What is needed

Python 3.11 with numpy; scipy for the first code and for some of the smaller programs; PyTorch (double precision) for the second code and
the design, gain and kinetic programs. Tested on 25 December 2026 with Python 3.11.6, numpy 2.4.6, scipy 1.17.1 and PyTorch 2.6.0+cu124
on Windows 11. The recount needs only numpy. Some thirty of the study's other programs write file names with the Windows separator `\` (for example
`contact/merge/merge.py`): run them on Windows, or replace the separator.

The rows with noise ran on one NVIDIA graphics processor with 12 GB: the first code through a kernel that it compiles itself with the
compiler that comes with PyTorch (`card*.py`, for Windows), the second through PyTorch and a kernel of its own (`*_gpu.py`). Every command
below runs on the processor. The programs for the processor and for the graphics processor give the same outputs: the tests of both codes
find differences of about 10^-14 with noise, and stored rows run again on the processor agree to the 12 digits that are stored.

The two codes of rounds 1 to 3 take constants and small functions from Part VI's package `fable-model-driftgate`, which stands beside this
one in the repository; another place is given in the environment variable `DRIFTGATE`. For the commands below its programs are enough, so
its packed form will do. A few programs of the contact test and of round 1 also want Part V's package `fable-model-dualgate` (`DUALGATE`).

## How the results are stored

In the repository every `.json` file of this package (settings, results, stored rows, tables) is stored gzip-compressed as `.json.gz`:
about 91 MB in place of about 293 MB. Parts IV to VI store their runs in the same way. The programs read plain `.json` files, so they are
run in a working copy:

    python unpack.py ../../mirrorarm-work     # a new or empty folder outside the repository

`unpack.py` (standard library only) copies the package, unpacks every `.json.gz` and checks each unpacked file against `STORED.sha256`.
`python unpack.py --check` checks the package as it is stored and writes nothing. All other files are stored as they are.

**Work in the copy, never in the package itself.** Most programs write their results into their own folder, over the stored ones. Six
programs do worse: without the wave files, which are not in the package, they do not stop but write a stored result anew with less in it or with
nothing. They are `b_result.py`, `rate3.py read`, `tests3.py read t5` and `b_diff.py` in `model2/second/`, `own_read.py` in
`model2/recount_second/`, and `tests4.py read` in `model3/second/`. In a working copy nothing is lost: a new one is made in seconds.

## Commands

Run from the top folder of a working copy, with `DRIFTGATE` set to Part VI's package if it does not lie beside the copy. `<package>` is the
package as it is stored. All were run in this way on 25 December 2026, on the processor, with at most two threads; the results stand with them.

(a) **The counts of the paper from the stored rows of both codes**, and their comparison with the codes' own results and with the paper as
printed (numpy only, 13 s and 1 s):

    python recount/recount.py
    python recount/compare_recount.py

`recount.py` prints the contact test, round 1, the arms of round 2, Part VI's cell again, the gates on one read, the stored state and the
analogue unit in the paper's words; one part alone: `python recount/recount.py gates` (the others: `contact`, `round1`, `arms`, `old`,
`state`, `analogue`). Result: 3,231 whole and 4,847 decimal numbers beside both codes' result files, 0 differences; 1,734 numbers beside
the paper (18 tables and 15 sentences), 0 differences. The printed output is stored in `recount/recount.log` and `compare_recount.log`.

(b) **Stored rows of the final arm run again** and set beside the stored outputs (first code: numpy and scipy, 51 s; second code: PyTorch,
13 min; a number at the end runs only the first slots, for example 3 slots of the second code in 140 s):

    python recount/rerun_row.py first
    python recount/rerun_row.py second
    python recount/rerun_row.py second strip 0.40 3

The first two run the two arms of the half adder without noise at 0.85 ps, 17 slots each; the third the strip-read arms at 0.40 ps. Result:
largest difference of 102 outputs 6.3e-13 in the first code and 6.1e-13 in the second, with outputs up to 0.68; the waves for unequal
bits are 0.617 and 0.612. The third gives 5.7e-13 (3 slots of the second code); the first code gives 6.1e-13 for the same arms (5 slots).

(c) **The sets of round 3 counted again by the readers of the two recounts** (numpy and scipy, seconds):

    python model3/recount_first/recount3.py again.json
    python recount/compare_json.py model3/recount_first/recount3_first.json model3/recount_first/again.json
    python model3/recount_second/recount3_ladder.py
    python recount/compare_json.py <package>/model3/recount_second/part_ladder.json.gz model3/recount_second/part_ladder.json
    python model3/recount_second/recount3_analogue.py
    python recount/compare_json.py <package>/model3/recount_second/part_analogue.json.gz model3/recount_second/part_analogue.json

Result: 9,079, 4,010 and 5,459 numbers, every one equal to the last bit.

(d) **The design program and a kinetic program on a small case** (PyTorch, 88 s and 41 s): the strip-read arm at the clock 0.236 without noise,
and the final arm with lengths times 0.76, whose electrons take up the heat of the clock:

    python model3/design/d1_confirm.py again_arm 100 0.85:0.236
    python recount/compare_json.py model3/design/d1_coarse.json:results.0 again_arm.json:results.0
    python model3/physics/r1.py again_kinetic arm=A85 tau=0.85 tc=2.5 lam=0,1
    python recount/compare_json.py model3/physics/rep_a85_076_85_p1.json model3/physics/again_kinetic.json

Result: 53 numbers, largest difference 1.1e-16; 1,246 numbers, all equal to the last bit.

(e) **The data and the pictures of the figures:** `figures/README.md`.

More programs were started again when the package was put together (rows of rounds 1 and 2, all blind recounts, the gain programs):
`CHANGES_FROM_THE_STUDY.md`, sections 1.6 and 2.9.

## What can be checked from this package

| statement of the paper | from this package |
|---|---|
| every count, F, margin, wave, speed and density of the two codes in Tables 1, 2 (its rows for Part VI's cell with the ideal source end), 6, 8, 9, 11 and 14 and in Tables B1 to B5, B8 to B11 and B13 | yes, command (a) |
| the wave of Part VI's cell with 150 ohm um in the path under both drift laws (Table 2) | the stored held states of both codes: `b_held.json` in `model2/first/` and in `model2/second/` |
| a row without noise is what its label says | samples: command (b); any other one in the same way, with the modules of its round |
| a row with noise is what its label says | samples: `figures/plots_a/src/record_traces_F6.py` runs two stored rows with noise again on the processor (first code, 95 s, `figures/README.md`). Whole sets need the graphics processor, in the times of `PROVENANCE.md`; the seeds stand in the rows |
| onsets, growth rates and gains of the pumped cells (Tables 2, B6, B7, 12) | the stored results and their recount; the waves behind the rates are not in the package (`CHANGES_FROM_THE_STUDY.md`, 1.4 and 2.5) |
| results of one program (design, gain, chain, kinetic and field calculations) | the programs, their inputs and results; samples were run again |
| the final arm with gate edges 5 nm wide in place of 10 (Appendix A.3) | yes, with the same single program, in 3 minutes on the processor: `model2/edge_check/README.md` |
| the predictions are older than the counts they are set beside | no: file times are not kept in a repository. `PROVENANCE.md` gives the times that the study's files had, and says which predictions are not older |
| no subagent opened a folder that was closed to it | no: this rests on the subagents' reports |
| the numbers of the author's earlier study in Table 14 and Figure 11 (d) | no: that work is not published |

## Folders and files

| folder | step of the study (the paper's words) | files that belong to the step as a whole |
|---|---|---|
| `contact/` | the contact test (Section 2.1): Part VI's half adder with a metal contact in the path of the wave | `PLAN.md`; `RESULT_PART1.md`, `RESULT.md` (summaries) |
| `model/` | round 1: the mirrored cell with thermal noise; gain with a 1-THz clock | `PLAN.md`; `RESULT_ROUND1.md` |
| `model2/` | round 2: graphene's own drift law, the final arm, Parts V and VI again, pumped cells, the electrical stage | `PLAN2.md`; `RESULT_ROUND2.md` |
| `model3/` | round 3: several arms on one read, the strip read, stored state, Part II's analogue unit | `PLAN3.md`; `RESULT_ROUND3.md` |
| `recount/` | made for the package: `recount.py`, `compare_recount.py`, `paper_values.json` (18 tables of the paper as printed), `rerun_row.py`, `compare_json.py`, stored outputs | |
| `figures/` | the programs and data of the thirteen figures (`figures/README.md`) | |

The summaries (`RESULT*.md`) are what the author was shown after each step. They are kept as they were, and they are not sources:
`PROVENANCE.md`, section 6, lists their known slips.

Inside the four steps the folders are named after who worked there:

| folder | name in the paper |
|---|---|
| `first/`; `contact/first2/` | the first code: Part VI's first code, extended; `first2`: its rows with noise in the contact test |
| `second/`; `contact/second2/` | the second code: Part VI's second code, extended; `second2`: its rows with noise in the contact test |
| `contact/ref/`, `contact/ref2/` | the third program; in `ref2` also the predictions of the counts |
| `model/mirror/`; `model2/design/`, `model3/design/` | the design program; its predictions are in `predictions*.json` |
| `model2/edge_check/` | not a step of the study: the design program, run once by a checker of the paper's text for other widths of the gate edges; it has a README of its own |
| `gain/` | the gain study |
| `gaincheck/` | its checker |
| `physics/` | the kinetic program, the field calculation and the arithmetic on published devices (the paper's kinetic checks and Section 11); `sources.md`: the literature it used |
| `contact/gap/` | the gap between Part VI's two codes at the source end, for the correction of Part VI |
| `contact/review/` | the review of the programs that ran the contact test's rows |
| `recount_first/`, `recount_second/` | the recounts of the first and of the second code |
| `merge/` | the orchestrating session's comparison of the two codes, their recounts and the predictions |
| `common/` | the numbers of the plan as a file, the layout of result files, and `with_gpu.py`, which let one job at a time use the graphics processor |

In such a folder `REPORT.md` is the report, `notes.md` the working notes, `ROWS*.md` the layout of the stored rows, `HANDOVER*.md` a
letter to the next subagent. `rows/`, `b_rows/`, `c2_rows/` hold stored rows, `tune_*` those that choose a clock, axis or threshold,
`test_*`, `random*` and `mode*` those that are counted, `half_*`, `quarter_*` and `less_*` those at half and a quarter of the noise.
`choice_*.json` and `cut_*.json` are what was frozen before the counted rows ran. A name with the prefix `b_`, and `REPORT_B.md`, belongs
to the second part of round 2 (Parts V and VI again, closed pumped cells); the prefix `c2_`, and `REPORT_C2.md`, to the second part of
round 3 (stored state, analogue unit). Sub-folders: `rows2/` in round 1 holds the first code's rows after the plan was changed on 23
December; `raw/`, `raw2/` the second code's runs without a count (held states, weak clocks, tests) as they came; `tiny/`, `rows_tiny/` a
small test of the programs that ran the contact test's rows; `logs/`, `b_logs/` printed output that a report names; `scratch/`,
`b_scratch/`, `*_checks/` small programs behind a statement of a report; `versions/` a module in the form in which it ran the stored rows;
`contact/ref2/phys/` copies of the kinetic programs of `contact/physics/`.

## Names used in the files

| name in the files | name in the paper |
|---|---|
| lane A, lane B, lane C, lane D | the subagents of the first code, the second code, the design program, the gain study |
| `Si`; `SoL`, `SoR` (together `So`); `TL`, `TR` | inner S gate; left and right outer S gate; left and right half of the top gate |
| `Ss`, `Sd`; `S1`, `S2` | the two S gates of a quarter-wave cell, at the source and at the drain (second code; first code) |
| law `M`, law `G` | the model's drift law; graphene's own drift law |
| `85`, `40` | friction time 0.85 ps, 0.40 ps |
| form `V`, form `P` | the clock as one voltage on a gate; Part VI's clock, the same swing of the density at every point |
| `kappa`, `kap1` | the exchange factor at the side contact (0.45); a run with the full exchange, 1 |
| scale 1, 2, 0.5 (`x1`, `_n1`, `_1`) | thermal noise, twice and half the noise |
| `nf`; `twin` | without noise; the same levels again without noise |
| `c0.185` | the clock 0.185 |
| `Z`, `y` | the output of an arm, a complex number |
| `lam`, `lambda` | the level of all S gates between bit 0 and bit 1 |
| **contact test** | |
| `N`, `D` | Part VI's half adder without its drift current; its published design with drift |
| 0, 10 ... 200 | the contact in the path of the wave in ohm um; 0 is the ideal source end |
| rule `B`, rule `A` | the source noise raised with the contact so that the far end stays thermal; Part VI's size unchanged |
| **round 1** | |
| `QB0`, `QB150`, `QV150` | Part VI's cell with thermal noise: ideal source end; 150 ohm um in the path; the same with the clock as one gate voltage. With a `p` at the end: the source end keeps the pressure in place of the density |
| `M50`, `M220` | mirrored, Part VI's lengths, side contacts 50 nm and 220 nm long |
| `MC2`, `MC1` | the first new arm; the same with stronger levels |
| **round 2** | |
| `M220-M-85`, `MC2-G-40` and so on | arm, drift law, friction time |
| `A85`, `A85-G-85`; `A40`, `A40-G-40` | the final arm at 0.85 ps; the same arm at 0.40 ps |
| `P6N-M`, `P6N-G`, `P6D-M`, `P6D-G` (`B1`) | Part VI's cell with its ideal source end, without and with drift, under the two laws (Table 2) |
| `B2` | Part V's pumped cell (Table B6) |
| `B3`: `run_B`, `cell_W`, `law_G_cell` (`law_G_closed`), `law_G_cell_loaded` (`law_G_loaded`) | the closed pumped cells of Tables 12 and B7: S gates 6 nm away; S gates 2.2 nm away; made for graphene's own law; another cell, made for its load, next gate attached |
| `E85`; `D5`, `F84`, `B80` | the gain study's best closed cell; three cells of the checker (Section 9.4) |
| `e1`, `e2` | wired chains; the chain of eight arms with electrical stages (Table 13) |
| `T1` ... `T9`, `t1` ... `t9` | the tests that the plan asked of both codes |
| **round 3** | |
| `C0-85`, `C0-40` | two wall-read arms on one read: the stored rows of round 2 |
| `HS-85`, `HS-40`; `A85S` | two strip-read arms; the strip-read arm |
| `G3`, `G7` | three and seven arms on one read |
| `ACC`, `SER` | the accumulator; the serial adder |
| `Q1`, `Q2`, `Q3` | one arm as a comparator; sign of the weighted sum; the 2-bit ladder on 25 pairs of inputs |
| `Q3n` (first code), `Q3G` (second code); `Q3S` | the ladder on 81 pairs; on strip-read arms |
| `s_stage` 0, 1 | the ideal stage without noise; with noise as large as that of the read at thermal noise |
| `corrected`, `uncorrected` | the input turned into a level by the arm's table; the level in proportion to the input |
| `TC1` ... `TC5`, `tc1` ... | the tests of round 3 |

## Who checked what

Every check was made by an AI; no human has repeated any of them. What each found stands in the reports and in the paper's Appendix D.

- **The two codes** were tested by the subagents that extended them: old results repeated before anything new was run, fast against slow
  programs, conservation of charge, a linear solution, noise at rest against its theoretical size, other grids and time steps, and the
  graphics processor against the processor. In every step the subagents of one code did not open the folders of the other, by their reports.
- **Every counted set was counted again** by another subagent with a reader of its own, written from the plan, for each code and step (eight
  recounts). No count differed, but for how the slots of lost rows are counted at twice the noise in round 1. Three of the eight had seen
  more than a list of rows before their own count; the paper's Appendix D.4 says what.
- **Predictions** were stored by the third program and by the design program. Those of round 3 are older than every run of the two codes;
  for the earlier steps test rows were already stored, and only the subagents' word says that they had not looked (Appendix D.3).
- **The gain study** was checked by a subagent with programs of its own, which corrected some of its statements.
- **The orchestrating session** wrote the plans and compared both codes, both recounts and the predictions after each step (`merge/`).
- **The design program, the kinetic programs and the field calculation** were not repeated by a second program.
- **The package**: every file was compared with the study's by its hash, every changed or shortened file number by number
  (`CHANGES_FROM_THE_STUDY.md`). `recount/recount.py` was written by the subagent that wrote this file. It is built on the eight readers and
  is not blind.

## Limits

Quoted from the paper, Section 12 ("What the model leaves out"). Numbers in square brackets are the paper's references, and the sections
and tables named are the paper's.

> This section gathers what the counts of this Part do not contain. The order is by weight, in the judgement of this Part (inferred).

> - **Nothing is built.** No arm, no gate and no read of this kind has been made or measured. The study found no measurement of a gated graphene resonator with metal at its ends and a quality factor above 1 near 1 THz at room temperature (published work; a search, not a review).
> - **Is the wave needed?** The strips also see a slow step that carries the bits, and the transistors of a stage could make the half adder by themselves in 3 to 10 ps (Section 4.5). Whether the wave is better than either was not studied. The second estimate speaks against the arm as a part of a digital machine.
> - **The reader.** In the two codes the sum of the arms, the thresholds and the reference phase are exact, the comparator has no noise, and no clock acts on the strips, although a real strip picks up part of its voltage. The gates of three and seven arms, the stored state and most of the analogue unit were run with wall-read arms only, whose read no device can make (Section 3.4). With a published mixer and an assumed amplifier only three levels are within reach, and at the measured friction time even these with errors (Section 11.3).
> - **The stage.** Every result that goes to a next arm passes an ideal stage without delay. No circuit was designed or simulated. With published parts the stage needs 9 to 26 ps where the slot leaves it 2.0, and it takes over 20,000 times the power of an arm (Section 9.5).
> - **The friction time.** 0.85 ps is not what plasmons show in experiments; 0.40 ps is in the middle of the measured range, and the range goes down to 0.2 ps. No row with noise was run below 0.40 ps.
> - **Heat.** The clock heats the electrons to 570 to 730 K. The two codes keep them at 353 K, in the friction, in the pressure and in the noise. The kinetic program puts the cost at 6 to 21 % of the wave for a cooling time of 2.5 ps and at 5 to 29 % for 1 to 5 ps, but the cooling time between metal gates is not known. It has no noise, and it keeps the friction time and the contact of cold electrons, although hot electrons meet more optical phonons and should feel more friction. That was not computed; the two friction times of this Part probably enclose it (inferred). Electrons at 600 K make about 1.3 times the thermal noise (this paper's arithmetic, the square root of the ratio of temperatures); the counts at twice the noise cover this, and Section 11.3 raises the noise of hot arms in this way (inferred).
> - **Lengths.** Both codes ran the lengths as modelled. The factor 0.76 comes from one kinetic program, which takes 10<sup>6</sup> m/s for the speed of the electrons and leaves out what their interaction adds. Measured plasmons respond more strongly than this picture says, most at low density [40] (published work, abstract); 10 % more would ask for about 5 % more length (inferred). An arm with other lengths would have to be tuned by its gates, and this was not run. Nor was a gate whose arms are not equal: in every count of the two codes they are, and the chain of Section 9.5 with errors of 2 % has one arm on each read. In Part VI's half adder an arm that was 1 % too long cost 14 to 21 % of the margin of SUM (external; Part VI, Section 7.1); how much it costs here is open.
> - **One dimension.** The model knows no width. A linear calculation in two dimensions finds the ringing across the width near 2 THz harmless at the final lengths (one program). The way of the contact's current from the edges into the sheet is taken only as a mean.
> - **Neighbours.** Arms of a gate do not act on each other in the two codes. Through a common clock line they do. With thresholds taken from the single arms, as in the two codes, and a source of 10 Ω per gate half it costs two arms 7 % of the margin at 0.85 ps and 3 % at 0.40 ps, three arms 14 and 6 %, and seven arms 53 and 16 %. With axis and thresholds set on the whole gate up to three arms lose at most 9 %, on any line that was worked out and with no other gate on it (kinetic check and arithmetic). Through a free strip arms act on each other as well (field calculation). The 200 nm between two arms and all leads are a drawing.
> - **The contact.** 150 Ω·µm is a value of good contacts as made, at higher densities than the cell's. With 300 Ω·µm the arm falls outside the study's limits of speed and density (the design program). The factor κ for the exchange is 0.45 here; the kinetic program finds 0.45 to 0.54. Contact resistances are measured with steady currents, and the study found no measurement of one near 1 THz (published work; a search). Its kinetic calculation finds a plain resistance there too, within 1 to 3 %, for a contact across the end of a sheet (kinetic check). The metal would also shift the density of the graphene beside it (published work [41], abstract; not in the model).
> - **The clock.** It is one exact voltage on each gate half, in bursts, without jitter. A source that gives such bursts at 1 THz was not found in the literature.
> - **The density.** The upper level of the bits, twice the rest density, is a limit of the design and not of nature. At twice the noise the density of single grid cells came close to zero in a few rows, where the fluid model does not hold. The resistance of the S gates is not in the model (Section 3.1). Leakage through 5 nm of hBN and a spread of the rest density along a gate or from gate to gate were not looked at.
> - **Counts.** What a zero in 1,024 slots can say is told under "Labels". Error rates from F are Gaussian extrapolations. The slots of a row share one clock and one set of thresholds.
> - **The checks.** Every plan, program, check and recount was made by AI, by one orchestrating session and its subagents. The two codes share their equations. The kinetic program, the field calculation and the design program were each used alone, and no second program repeated them. No human expert has looked at any of it.

## What is not in the package

- **Wave files and records in time** (`.npz`, about 5.5 GB). The rates and phases that the reports take from them are stored.
- **Arrays of the stored rows that no reader needs**, such as the two ends of an arm apart from its output. The rows of the final arm and of
  round 3 have every output at every stored read end; the files say at their top what was left out. Read reduced rows with the programs
  of the recounts or with `recount/recount.py`.
- **Rows of round 1's checks on other grids and at other clocks** (first code), every design that a search tried, dry runs, drafts, start
  scripts, most run logs.
- **The task texts of the subagents.** The reports call them "the brief" and name their working rules by number ("rule 7"). The model, the sets and the read rules
  stand in the plans (`PLAN*.md`), which are here.
- **More of the author's earlier study** than the numbers that the paper prints (Table 14 and Figure 11 (d)). Three files of `model3/design/`
  have places marked "left out" for this reason, and one sentence of `model3/PLAN3.md` is worded anew.

`CHANGES_FROM_THE_STUDY.md`, sections 1.4 and 2.5, names every group with its size, the program and the command that make it again, the device and
the time it took.

## Licence

Code: Apache-2.0. Documentation and figures: CC BY 4.0. See `LICENSING.md` at the top of the repository.
