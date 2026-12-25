# The ends of the cell: the runs of 23 December 2026 (Part VI, Sections 6.11 and 8)

Stored results of runs that were made three days after the rest of this package, and a script that reads them. The test of the source
end in the folder above (`../README.md`) changes two things at once in the second code: the number of conditions at the source end and the
place where the density is set. The runs here put every error at the ends of the cell right alone and together. The paper takes from
them Tables B11 and B12, the last three rows of Table B10, and the numbers of 23 December 2026 in Sections 6.11 and 8.

- Everything here is a result of the cell model. Nothing was built or measured. Counts are counts, not rates.
- The runs were directed by an orchestrating session on Claude Fable 5.2 and written, run and read by subagents on Claude Opus 5.6
  (paper, Appendix D, "A correction, 23 December 2026"). `read.py` and this file were written on 24 December 2026 by one more subagent
  (Claude Opus 5.6). No human has checked them. Nothing here belongs to the 884 files of the study.
- **The programs that made these runs are not in this package, so a reader can print and recount every number here from the stored
  rows, but cannot run these jobs again with the files of this package alone.** What can be run again is said below.

## Reading the results

    python control/ends/read.py            every number as the paper rounds it (about a second)
    python control/ends/read.py digits     the same with two more digits

`read.py` needs only Python's standard library and opens only the files of this folder. It prints the last three rows of Table B10,
Table B11 and the table of shares under it, Table B12, and then 58 sentences of the paper by their first words, each with the numbers
that these runs give for it. What it printed is in `read.log`. On 24 December 2026 its output was compared with the text of the paper:
168 cells of the four tables and 217 numbers in the sentences, no difference.

## What the settings mean

Each error at the ends of the cell can be put right by itself (paper, Appendix A.1 and the caption of Table B11). The files name the
settings like this; the value in **bold** is the published one.

| key | in the files | values |
|---|---|---|
| `number` | `raw_first_*`, `raw_second_*` | how many conditions hold at x = 0 while fluid flows out. **`two`**: the density h0 and a viscous stress Pi of zero, as at all other times. `one`: only the density (*density kept*). `pressure`: only K h^2/2 - Pi = K h0^2/2 (*pressure kept*). A number s (`raw_second_x0_240.json`, 14 rows): K h^2/2 - s Pi = K h0^2/2, so that 0 is `one` and 1 is `pressure`; the paper uses none of these rows |
| `zero` | `raw_first_*` | the first code's stress at x = 0. **`false`**: kept small by its mirror. `true`: exactly zero whenever it is set |
| `mirror` | `raw_first_*` | the first code's current beyond x = 0. **`even`**: q(-dx) = q(dx). `mass`: q(-dx) = q(dx) + 2 dx dh/dt, as the mass balance asks. `wave`: no mirror; differences from the inside, and the waves that enter are added |
| `place` | `raw_second_*` | where the second code sets the density. **`outside`**: in the ghost cell, whose centre lies half a grid cell outside x = 0. `x0`: at x = 0 itself. `mirror`: the ghost cell holds 2 h0 - h(first cell), so that the mean at x = 0 is h0 (a second way to move the place alone) |
| `drain` | `raw_second_*`, `t2_*` | where the second code sets q = J. **`outside`** (`t2_*`: **`published`**): in the ghost cell half a grid cell beyond x = L. `end`: at x = L itself |
| `time`, `face` | `raw_second_x0_*`, `t2_*` | only with the density at x = 0: the state there is taken at the `start` of a time step or at its middle (`mid`). The published step has no such state |
| `ghostq` | `raw_second_ghost*` | the current of the ghost cell. **`speed`**: its density times the fluid speed of the first cell. `waves`: while fluid flows out, from the inside plus the wave that enters (a second way to set the number alone) |
| `form` | `t2_*`, `raw_third_400.json` | `density` and `pressure` as `one` and `pressure` above; `both_end` and `both`: two conditions at all times, at x = 0 itself |
| `ends` | `raw_table2_*`, `raw_fig4_*`, `section8_*` | **`published`**; `density` and `pressure`: every end put right, with the density or the pressure kept. In `t2_*` this key only repeats `form`, `drain` and `face` |

"Every end put right" (the rows "all" of Table B11) is `number` `one` or `pressure`, `zero` `true`, `mirror` `mass` in the first code,
and `place` `x0`, the same `number`, `drain` `end`, `time` `mid` in the second. The rows of the half adder have it with the density
kept; there the first code uses the way `wave` in place of `mass`. Held states of these two ways differ by at most 0.2 %.

| key | meaning |
|---|---|
| `state`, `case` | the held bit state: N or "no drift" is the control without drift at the clock named, D or "final design" the final design; bit 0 is the level -0.20 on the source-side S gate, bit 1 is +0.40. `bias` (in units of the threshold), `clock` and `level` say the same in numbers |
| `Z` | the drain phasor [real, imaginary] for every slot and read end, `Z[slot][read end]`, three slots, read ends as in `read_ends` (the paper reads the third slot at 38.864); in `raw_third_400.json` only that one |
| `umax`, `umax_all` | the largest fluid speed of the run, in the model's unit (ceiling 0.429). First code: over its grid points, one of which stands at x = 0. Second code: over the centres of its grid cells. In `t2_*` the two keys hold the same number |
| `umax_x0` | second code: the largest speed at x = 0 itself; `null` where the density stands outside, because that step has no state at x = 0 |
| `umax_x_nm`, `umax_t_in_slot` | place and time of `umax` |
| `outflow` | third program: the share of the burst in which fluid flows out at x = 0 |
| `dead`, `bad`, `failed`, `finite` | whether a run broke down. None did, except the two of `section8_second.json` with the amplitude 0.20 at 0.7 of the threshold and every end put right; their values are stored as `NaN`, which Python reads and strict JSON does not know |
| `kind`, `amp`, `drain`, `cell_mean` (`section8_*`) | a clock through the top gate of the cell itself (`own cell`) or a wave fed to the source end of a following cell (`next cell`); its amplitude; the steady shift of the density at the drain end and in the mean over the cell, averaged over the last eight (first code) or four (second code) carrier periods of the run |
| `cells`, `npp`, `m`, `dt`, `nsteps` | grid cells; time steps per half carrier period (`npp` first code, `m` second code; in `raw_third_400.json` `npp` counts those of a whole period); time step; steps of the run |

## The held states and the cases of Section 8

These 19 files are copies of the stored results, byte for byte. "Made by" names the program by what it does; except for the third program
none of them is in this package. Names that begin with `gain/` or `phase/` are files of this package, seen from its top folder.

| file | made by | device; grid | rows | what they are, and what the paper takes from them |
|---|---|---|---|---|
| `raw_first_99.json` | held states of the first code: the code of `gain/code/ha/` with the parts of the source end replaced in memory by ones with a switch for every error | processor; 99 cells | 84 | 6 held states, each with 14 settings of the source end: Tables B11 and B12 |
| `raw_first_199.json` | the same | processor; 199 | 84 | the same states and settings: last row of Table B11, Section 6.11 |
| `raw_second_ghost_240.json` | held states of the second code with the density outside x = 0: the published step of `phase/code/`, with the switches put into it in memory | processor; 240 | 54 | 6 states, 9 settings: Table B11, Table B12 (first column) and the text under Table B11 |
| `raw_second_ghost_480.json` | the same | processor; 480 | 36 | 6 states, 6 settings: last row of Table B11, Section 6.11 |
| `raw_second_ghostp_240.json` | the same, with the pressure kept while fluid flows out | processor; 240 | 12 | 6 states, 2 settings: Table B11, "number alone" |
| `raw_second_ghostp_480.json` | the same | processor; 480 | 12 | the same on the finer grid; the paper takes no number from it |
| `raw_second_x0_240.json` | held states of the second code with the density at x = 0 itself: the state there is found from the waves that enter, as in `../source_forms.py` | processor; 240 | 58 | 6 states, 16 settings, not all with each: Tables B11 and B12 |
| `raw_second_x0_480.json` | the same | processor; 480 | 27 | last row of Table B11, Section 6.11 |
| `t2_240.json` | the same step, run earlier on the same day by another subagent | graphics processor; 240 | 32 | 4 states (the control at 0.140, the final design), 8 settings: Tables B11 and B12 |
| `t2_480.json` | the same | graphics processor; 480 | 24 | the same states, 6 settings: last row of Table B11, Section 6.11 |
| `raw_third_400.json` | the third program, `../source_third.py`, with the control at 0.120 added to its list of states | processor; 400 | 18 | 6 states, 3 forms: last column of Table B12. 12 of the rows are also in `../source_third.json` |
| `raw_table2_first_99.json` | the held-state program of the first code with other states | processor; 99 | 63 | 21 states (the ten grid points of Table 2; the control at 0.060, 0.080 and 0.100), with the published ends and with every end put right in both forms: Section 6.11, "all 32 held states" and "the ten grid points" |
| `raw_table2_second_240.json` | the held-state programs of the second code with these states | processor; 240 | 63 | the same |
| `raw_fig4_first_99.json` | as `raw_table2_first_99.json` | processor; 99 | 21 | 7 more states (other levels of Figure 4, the alternative design): Section 6.11, "all 32 held states" |
| `raw_fig4_second_240.json` | as `raw_table2_second_240.json` | processor; 240 | 21 | the same |
| `section8_first.json` | the case of `gain/code/ha/g2_cw.py` (a clock through the top gate of the cell itself) with the ends of `raw_first_99.json` | processor; 99 | 6 | two clocks, three ways: Section 8, caption of Figure 12 |
| `section8_second.json` | the cases of `phase/code/r2_q9.py` (the cell itself) and `phase/code/r3_b1.py` (a following cell) with the ends of the second code | processor; 240 | 24 | two clocks; amplitudes 0.10 and 0.20 at four biases: Section 8, caption of Figure 12 |
| `section8_more.json` | the same, a following cell | processor; 240 | 11 | amplitudes 0.14 to 0.19 and 0.21: the largest usable shift of Section 8 |
| `section8_small.json` | the same, a following cell | processor; 240 | 16 | the smaller amplitudes of Figure 12, 0.02 and 0.05; the paper takes no number from it |

Five rows of `raw_second_x0_*` repeat rows of `t2_*` as a check; they agree to 1e-15 in the phasors and the speeds.

## The rows of the half adder

| file | code; device | rows | what they are |
|---|---|---|---|
| `first/tune_0.json` | first code; graphics processor | 54 | tuning rows: for the final design, the control at 0.120 and the control at 0.140 one noise-free pair and 8 pairs with thermal noise |
| `first/test_0.json` | the same | 666 | test rows of the control at 0.120 (384) and of the final design (282) |
| `first/test_1.json` | the same | 102 | test rows of the final design, the rest |
| `second/tune_01.json` | second code; graphics processor | 54 | the same tuning rows |
| `second/test_01.json` | the same | 554 | test rows of the control at 0.120 (384) and of the final design (170) |
| `second/test_02.json` | the same | 214 | test rows of the final design, the rest |

A row is one arm over 17 slots; slot 0 is not counted. Each code has 64 pairs of test rows at thermal and at twice thermal noise and 32
at three and at four times, for the final design (D) and for the control at 0.120 (N). Every end of the cell is put right and the
density is kept. The first code ran them with its own row program (`gain/code/ha/g3_row.py`, 99 grid cells) and the new source end
(`wave`), put into it in memory. The second code ran them on 240 grid cells with the step of `raw_second_x0_240.json`, written with
fewer operations for the long runs; on held states the two agree to 2e-10 in the waves. `read.py` reads the rows by the rules of
the paper's Appendix C.

- *Layout, first code:* as `../source_rows/first.json`. `Zre[row][read end][slot]` and `Zim` are the drain phasors, `umax` the largest
  speeds; the rows are described in `job.rows`: `design` (D or N), `kind`, `arm`, `scale` (the noise in units of the thermal noise),
  `pair`, `noiseA`, `seed`. `src` names the row of this package whose noise seed a row repeats: all tuning rows, 80 of the 256 test rows
  at thermal noise, 40 of the 256 at twice, and all at three and four times. The other rows have new seeds.
- *Layout, second code:* `rows[i].Z[slot][read end]` = [real, imaginary]; `design`, `what` (tune or test), `arm`, `scale`, `pair`, `noise`,
  `seed`, `umax`, `failed`. All rows with noise have seeds of rows of this package.

**How these files were reduced.** Four of the six are parts of larger jobs; `first/test_0.json` and `second/test_01.json` hold all rows of
theirs. Kept are the rows of the two designs of this Part; the other rows belong to work outside this Part and are not here. Left out
of every row are the keys that only told these rows from the others, and the piece of the first code's tags that said the same. Left
out at the top of the files are the run times (`../../PROVENANCE.md`, section 5, gives those of the two complete jobs) and, in the
second code, the names of the job file and of the engine file. Everything else is as it was stored, digit by digit.

## What can be run again from this package

Both commands write their stored results anew, so run them in a copy.

- *Held states with the published ends, and with the right number and the density at x = 0* (the rows "none" and "number and place" of
  Table B11): `python control/source_closure.py first` and `second` (PyTorch, processor, about 18 and 34 min). Their stored results
  hold 20 states of the first code and 16 of the second that are here too; they agree to 4e-15 in the phasors and 1e-13 in the speeds.
- *The third program:* `python control/source_third.py 400` gives 12 of the 18 rows of `raw_third_400.json` (numpy only, about 16 min).
- *Every other setting* needs new ends of the cell in the two codes. The table of settings above and Appendix A.1 of the paper say what
  they must do, and the rows here are what such a program can be tested against.

## What this folder alone does not give

These numbers of the paper use the runs here together with other stored results of the package.

| in the paper | what else it needs |
|---|---|
| Section 8: the second code's published values were 5 to 7 % too low, of which 0.5 to 0.8 % come from another averaging window; caption of Figure 12: its points move up by 5 to 7 % | the stored values, `drain_minus_hs` in `phase/r2/runs/q9.json`: 0.01556 and 0.03352, a mean over 16 time steps more than eight carrier periods. The same ends run again are here, with a mean over exactly four periods: 0.01567 and 0.03368 |
| Section 8: every amplitude of 0.40 passes the ceiling in the published runs; the largest usable shift of the published runs, among all cases | `phase/r3/runs/b1.json`. Two of its cases were run again and are here |
| Section 6.11: no grid point of Table 2 comes over the rule's limit (inferred) | the fluid speeds of Table 2, times the change of the held states here |
| Abstract, Table 6, Section 9: 11 to 14 % below the velocity ceiling with the right number of conditions | the 13 and 14 % are those of the rows of 20 December 2026, `../source_rows/read.json`; 11 and 12 % come from here |
| Section 6.11 and Table B9, where they speak of the test of 20 December 2026 | `../source_closure_*.json`, `../source_third.json`, `../source_rows/` |
