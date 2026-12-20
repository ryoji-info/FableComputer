# The control without the drift current, and the test of the source end (Part VI, Sections 7.9 and 6.11)

Runs made in both codes after the three rounds of the study: the final design with the drift current switched off, the small
calculations read beside it, and the search for the cause of the differences between the two codes, which ended at the source end
of the model. Everything here was written, run and read by the orchestrating session (Claude Opus 5.5) on
20 December 2026. Nothing of it belongs to the 884 files of the study.

`PLAN.md` was written before any run: the question, the settings, the clocks, the seeds, the rule that chooses the clock, and what
would be said in either case. Corrections to its wording stand at its end, with their date.

## The runs

| file | what it is |
|---|---|
| `run_control.py` | makes the jobs, runs both codes, lets each code choose its clock by the paper's rules (Appendix C, rules 1 to 9) and reads the test rows. `python run_control.py read` reads the stored results again and needs only numpy |
| `second_rows.py` | calls the second code's engine (`phase/code/r3core.py`, unchanged) for these rows; the first code runs its own `gain/code/ha/g3_row.py`, unchanged |
| `first/`, `second/` | the jobs (`*.job.json`) and the stored results (`tune.json`, `test.json`) of the two codes |
| `choice.json` | the tuning tables, the chosen clocks and the counts, as read by `run_control.py` |
| `run_control.log` | what that script printed |

In the jobs and tags C1 to C5 are the five clocks 0.060, 0.080, 0.100, 0.120 and 0.140, REG is the noise-free pair of the final
design that must repeat the stored rows of round 3, and T are the test rows. (They have nothing to do with the candidates C1 to C6
of the first code's round 2.)

## Read beside them

| file | question | needs |
|---|---|---|
| `linmap.py` | how do the answers of the bit levels and the noise change, in the linear model of the second code, from 0.5 of the threshold down to no drift? Run before the plan was written | PyTorch, about 7 min |
| `lintol.py` | which errors of one arm leave 10 % of the SUM level on the difference port, with and without drift (linear)? | PyTorch, under 1 min |
| `read_phase.py` | how exact must the phase reference be without drift? | numpy |
| `held_heat.py` | the friction heat of the whole flow in a burst, with and without drift (first code) | PyTorch |
| `speed_place.py` | where in the cell is the fluid fastest, and does a finer grid change that? | PyTorch, 11 and 14 min |
| `speed_profile.py` | the largest fluid speed place by place along the cell, in both codes | PyTorch |
| `source_end.py` | do the two codes agree when the viscous stress is switched off? | PyTorch, about 10 min |

Each has its log and, where it stores numbers, a `.json` file beside it. The scripts look for the two codes in the folder above
this one, or in the folder that the variable `DRIFTGATE` names. They ran on a processor; `run_control.py` ran both codes on a
graphics processor.

## The source end

Both codes impose the density and a viscous stress of zero at the source end at all times. The equations allow both only while
fluid flows in there; while it flows out, one condition is too many (paper, Section 6.11 and Appendix A.1). These files run both
codes with the right number of conditions at every moment.

| file | what it is |
|---|---|
| `source_waves.py` | counts the waves that enter the cell at its source end, over the range of states of the runs (numpy, under a second) |
| `source_forms.py` | the two forms with the right number of conditions, for both codes: while fluid flows out the contact keeps the density (`density`) or the pressure that belongs to it (`pressure`). The files of both codes are unchanged; this module replaces parts of them in memory |
| `source_closure.py` | held bit states without noise in all three forms, with finer grids (PyTorch, processor; about 18 min for the first code and 34 min for the second). Results in `source_closure_first.json` and `source_closure_second.json`; `python source_closure.py read` prints them as a table (numpy only; stored as `source_closure_read.log`) |
| `source_third.py` | the same held states once more in a third program, written from the paper alone (Appendix A and Part I's Eq. (1)): it imports nothing from the two codes and uses another kind of scheme (staggered grid, centred differences, fourth-order Runge-Kutta). numpy only; `python source_third.py 100` takes about a minute. Stored are 100, 200 and 400 cells (`source_third.json`, `source_third.log`). Its one free number, the strength of the smoothing (`SMOOTH`, 0.2), changes the waves of the two forms with the right number of conditions by at most 0.2 % and the largest fluid speeds by 2.3 % between 0.1 and 0.4 on 100 cells (`source_third_smooth.log`) |
| `source_rows.py` | the half adder itself in both forms: the tuning and test rows of the final design and of the control, each with the noise seed of the stored row it repeats, and with the form `density` the control at the next weaker clock as well (PyTorch, graphics processor; `source_rows/*.log` give the times). `python source_rows.py read` reads them with the rules of the paper's Appendix C beside the stored rows, and writes `source_rows/read.json` (numpy only; what it printed is in `source_rows/read.log`) |
| `source_rows/` | its jobs (`*.job.json`), results and logs: `first` and `second` hold the form `density`, `*_next` the control at the weaker clock in that form, `*_pressure` the form `pressure`. In the tags and groups D is the final design, C the control at the clock 0.140 and N the control at 0.120 |

Two earlier forms of this test were dropped, and their results are not in this package. One took the condition on the stress away at all
times; that is one condition too few while fluid flows in, and its result in the first code changed with the grid. The other used
the first code's way, a ghost value for the fluid speed, in the second code; there it is not stable (one of four rows blew up).
