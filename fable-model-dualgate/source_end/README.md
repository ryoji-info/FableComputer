# The source end with the right number of conditions (Part V, Section 5.9)

Both codes of Part V set two conditions at the source end of every cell at all times: the density, and zero viscous
stress. The equations take two there only while fluid flows in. While it flows out, one is too many. This folder holds the
half-adder runs of Part V on the 2/2/2 stack (those of Tables 3, 4 and B5, except the ones with split loss), run again in
both codes with the right number of conditions and the same noise, a control, and the scripts that made and counted them.
Section 5.9 of the paper, Tables B7 to B10 and the sentences that point to them are taken from here.

- Everything here is a result of the cell model. Nothing was built or measured. Counts are counts, not rates.
- One AI agent session made the runs in `out/` on 20 December 2026 (Claude Opus 5.5) and those in `ends/` on 22 and 23 December
  2026 (Claude Opus 5.6), when it also finished the counts and this text. The runs were not blind.
- Nothing here is from the study, and no file of `ha/`, `va/` or `ref/` was changed for it.

## The result

**In the model the half adder works with the right number of conditions too.** At depth 0.1407 with thermal noise, 320 slots
in each code:

| | as published: both at all times | pressure kept | density kept | control: both at all times, at x = 0 |
|---|---|---|---|---|
| wrong CARRY, first and second code | 0 and 0 | 0 and 0 | 0 and 0 | 0 and 0 |
| wrong SUM at the gate / after one / after two followers, first code | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| the same, second code | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 1 / 1 | 0 / 0 / 0 |
| margin under the ceiling of the fluid speed, first and second code | 9.3 and 9.6 % | 9.2 and 8.0 % | 11.4 and 9.1 % | 9.5 and 8.4 % |
| onset of one pumped cell, first and second code (all found in one way, with a wave of 0.002; the paper's 0.1481 and 0.1392 were found in other ways, see its Appendix A.3) | 0.1480 and 0.1392 | 0.1478 and 0.1450 | 0.1441 and 0.1438 | 0.1479 and 0.1451 |

- No CARRY and no OR was wrong in any run of the two new forms: 34,208 slots, at all depths and noise levels.
- **The new runs change two things, and the control tells them apart.** One is the number of conditions. The other is the place:
  Part V's second code sets the density in a ghost cell whose centre lies half a grid cell outside x = 0, and here both codes
  set all conditions at x = 0 itself. The control (form `both_end`) changes only the second thing. In the first code, which has
  a grid point at x = 0, it differs from the published way only in the stress there: exactly zero, where the published way
  keeps it small. In the second code it also builds the state at x = 0 with the formulas of the new forms. One more run of a
  single cell (form `both_mirror`) keeps that code's own formulas and moves the place alone: its onset is 0.1447.
- Most of the 6 % between the onsets of the two codes comes from that place, not from the number of conditions: with the
  control, as with the pressure kept, about 2 % is left. This rest comes from two smaller errors of the grids (*What is left between the two codes*).
  The new source end of the second code brought in a third one, in time; Table B10 of the paper is without all three.
  In the runs in `out/` the right number alone lowers the onset by less than 0.1 % with the pressure kept, and
  by 2.5 % (first code) and 0.9 % (second code) with the density kept.
- Which of the two forms is nearer to a real contact is open.

All counts and margins are in `tables.md`, those of the runs in `ends/` in `ends.md`.

## The conditions

The equations (`../MODEL.md`, section 3) carry three waves: a fast one in each direction, and a slow one that goes the
way the fluid flows, at about a sixth of its speed. An end of the cell needs one condition for each wave that enters
there (`count_conditions.py`).

| at the source end, x = 0 | waves that enter | Part V's codes set | the runs here set |
|---|---|---|---|
| fluid flows in, u > 0 | 2 | h = H0(t) and Pi = 0 | the same two, at x = 0 in both codes |
| fluid flows out, u < 0 | 1 | h = H0(t) and Pi = 0 | one of them: h = H0(t) (*density kept*), or K h^2/2 - Pi = K H0(t)^2/2 (*pressure kept*) |

H0(t) is the clamp value of `../MODEL.md`, section 4, with pump, inputs, links and noise unchanged. Part V's first code sets it
at a grid point at x = 0, and its second code in a ghost cell whose centre lies half a grid cell outside. The rest of the state
at the source end then follows from the inside of the cell. At the drain end one wave enters and one condition (q = 0) is set,
which is the right number (for its place see *What is left between the two codes*). In a steadily pumped cell fluid flows
out at the source end for 51 to 68 % of the time.

`forms.py` puts this into both codes in memory. In its form `both` the same replaced functions set Part V's own two
conditions; with it the programs give results stored in `../ha` and `../va` again, to 1.8e-13 in eleven comparisons
(`regression.log`). That does not test the new state at x = 0 of the second code, because `both` keeps the state of Part V's own
step there. The new state is tested by the third program, which was written apart from both codes: its onsets are within about
1 % of the second code's in both new forms on the grids in `out/`. The agent that checked this folder also wrote the same formulas a second time; its
growth rates and the stored ones agree to 4e-15 (density kept and control, five depths each; its program is not stored here).

## What is left between the two codes

In the control the onsets of the two codes are still 2 % apart. This rest comes from the grids too: each code has one more
error at an end of the cell. Both errors are in Part V's runs and in all runs in `out/`, and both shrink with the grid spacing.
A third one is not in Part V's runs. It came with the new source end of the second code.

- *First code.* It mirrors the current evenly at x = 0 (`../ha/ha_engine.py`, `_bc_mc`), as if the density there stood still.
  But the density follows the pump, and mass balance asks for dq/dx = -dh/dt.
- *Second code.* It closes the drain in a ghost cell whose centre lies half a grid cell outside x = L (`../va/va_h_core.py`,
  `_gh` and `_visc`), just as it sets the density half a grid cell outside x = 0.
- *Second code, new source end.* `forms.py` finds the state at x = 0 from the grid cells and from H0 at the start of each time
  step, but the fluxes of the step stand for its middle. This is in the second code's runs in `out/` with the control and with
  the two new forms.

`ends.py` takes all three out, from outside as `forms.py` does. `ends/` holds the onsets and the half-adder runs at depth
0.1407 made in this way, and `ends.md` their tables (in-model):

| onset of one pumped cell, first and second code | as in `out/` | without the three errors |
|---|---|---|
| control | 0.1479 and 0.1451 | 0.1463 and 0.1465 |
| pressure kept | 0.1478 and 0.1450 | 0.1463 and 0.1465 |
| density kept | 0.1441 and 0.1438 | 0.1425 and 0.1445 |

- In the control and with the pressure kept the two codes now agree to within 0.2 % on these grids (159 and 240 grid cells),
  and to within 0.6 % on 99 and 360. Nothing of the 6 % is left there.
- With the density kept they are 1.4 % apart, and the onset of this form is less sharply defined. On these grids it depends
  on several things. *How a code finds the viscous stress at x = 0 while fluid flows out:* this form sets no condition on it
  then. The first code takes it from the equation of the stress at its source node, starting from zero when the flow turns
  outward. The second continues the stress of the inside to the end in a straight line, and so does the third program. With
  the second way in all three the onsets are 0.1436, 0.1439 and 0.1435 (first code, 99, 159 and 239 grid cells), 0.1445,
  0.1454 and 0.1468 (second code, 240, 360 and 480) and 0.1435, 0.1436 and 0.1434 (third program, 105, 210 and 420). With
  the first way they are 0.1416, 0.1425 and 0.1429 in the first code and 0.1436, 0.1447 and 0.1454 in the second
  (`ends/stress`, table in `ends.md`). On the grids of Table B10 (99 and 159, 240 and 360) the codes are thus at most 2.2 %
  apart if they find the stress in the same way, and at most 2.7 % in their own ways. On finer grids the two ways come
  together in the first code. In the second both onsets rise from 240 to 480 grid cells; on 480 the one with the first way
  lies up to 0.9 % below the control (0.1466), and the one with its own way about at it. On 480 grid cells rounding errors
  matter in this code: with the wave at the start changed by 1e-14 to 1e-11 of itself the growth rates change by up to
  0.0007 and these two onsets by up to 0.0002. In the control there, and on the coarser grids of all three programs, nothing
  changes (`ends/rounding`, last table in `ends.md`). A program of the same scheme that a subagent wrote for the seventh
  round of checks (not stored here) gives 0.1456 to 0.1457 there with the first way. In the model both ways are the same:
  while fluid flows out, the stress at x = 0 is the one that comes back from the inside. In the first code and in the third
  program they part where the grid is too coarse next to the source end: on grids of the third program that are 4 and 10
  times finer there than its grid with 105 cells, the onsets are 0.1425 and 0.1424 with the stress from the inside and
  0.1420 and 0.1421 with its equation, against 0.1460 and 0.1461 in the control (`cell_fine_end.py`, table in `ends.md`).
- *How sharply the condition changes when the flow turns.* With the change spread over a fluid speed of 0.01 the onsets with
  the density kept are 0.1439, 0.1439 and 0.1435 in the first code (99, 159 and 239 grid cells), 0.1444, 0.1452 and 0.1463
  in the second (240, 360 and 480) and 0.1435, 0.1435 and 0.1434 in the third program (105, 210 and 420). In the first code
  the spread also changes where the stress comes from (`forms.py`): while the condition changes it is that of the inside,
  and the equation of the source node then starts from it and not from zero. Its onsets are therefore those of the second
  way above, to within 0.0004. The sharpness alone moves the onset by at most 0.0008 (second code and third program; the
  changed starts on 480 grid cells are counted in).
- *The size of the wave.* A wave of about 0.06 of the rest density holds itself at depths at which a smaller one fades
  (`sizes.py`, table in `ends.md`). The onsets here are those of the larger wave, which the start of the pump leaves in the
  cell. A very small wave needs a deeper pump: with the change spread, the third program gives 0.1447 and 0.1451 from a wave
  of a millionth, against 0.1435 and 0.1435 (105 and 210 grid cells). In the control and with the pressure kept the size
  does not matter.
- The third error hardly touches the control and the pressure kept: without it the second code's onsets move by 0.0003 at
  most. With the density kept they fall by 0.0006 (240 grid cells) and 0.0007 (360).
- On finer grids the onsets of the control and with the pressure kept rise a little further. With the ends as in `out/`, a
  straight line through the control's onsets on several grids, read at grid spacing zero, gives 0.1475 in the first code,
  0.1468 in the second and 0.1473 in the third program. The model's own onset in the control therefore lies near 0.147, and
  0.1463 and 0.1465 are values of these grids.
- In the half adder at depth 0.1407 with thermal noise no CARRY was wrong, and no SUM of 320 in five of the six cases; in
  the second code with the density kept 0 / 1 / 1 were wrong at the gate / after one / after two followers. The margins are
  7.9 to 10.6 %, with the speed at x = 0 itself counted in both codes. With the density kept the same runs were made with
  the two ways to find the stress exchanged: with thermal noise no CARRY was wrong, and 0 / 1 / 3 SUMs of 320 at the gate /
  after one / after two followers in the first code and 0 / 0 / 0 in the second, with margins of 9.9 % (first code) and 5.9
  % (second code).

## Commands

Everything runs in a working copy of the package (`../README.md`, "How the results are stored"), from its top folder.

**Count again** (numpy only, about half a minute):

    python source_end/check_all.py

It runs `count_conditions.py` and the nine listings below, and compares what each prints with its stored log. `python unpack.py
--check` afterwards shows that the files they write again are the stored ones.

**Run again and compare** (needs PyTorch). New results go to the folder that `SE_RESULTS` names. Without it they would go to
`source_end/out`, and a job whose result is there is skipped.

    $env:SE_RESULTS = "$HOME\se_rerun"
    python source_end/run_first.py both reg                       # about 2 min
    python source_end/run_first.py density ha1_x0.95_f0           # about 27 min
    python source_end/run_second.py both CKTEST_straight          # about 11 min
    python source_end/cell_first.py density onset2 99 750         # about 4 min
    python source_end/cell_third.py onset2 5                      # about 3 min
    python source_end/compare_runs.py $HOME\se_rerun              # the new results against the stored ones

The runs in `ends/` are made again in the same way, but in a folder of their own, because the results have the same names as those
in `out/`. Without `SE_RESULTS` they would go to `source_end/ends`, where `ends.py second`, `links.py` and `front.py` replace the stored result.

    $env:SE_RESULTS = "$HOME\ends_rerun"
    python source_end/ends.py cell_first.py both_end onset2 99 750           # as cell_first.py above
    python source_end/ends.py first S1a ha1_x0.95_f0                         # a half-adder job in the control and in both forms, 40 min to an hour
    $env:SE_DEPTHS = "0.1400:0.1425"
    python source_end/ends.py cell_first.py density onset2 99 750            # one cell at the pump depths in between (ends/fine), about 4 min
    Remove-Item Env:SE_DEPTHS                                                # or the next calls of ends.py take these depths too
    python source_end/compare_runs.py $HOME\ends_rerun 1e-9 ends             # against the results in ends/

On another processor the second code's onsets with the density kept on 480 grid cells may come out a little different: they depend on rounding errors (last
table in `ends.md`).

On 20 and 22 December 2026, 30 of the 148 results in `out/` were computed again in this way, from fresh copies of the package and
on the same computer: 13 of the first code, 12 of the second and 5 of the third program. Of these, 27 came out equal bit for bit. The
other three are half-adder jobs of the first code. They had been stored from the graphics processor, were now computed on the
processor, and agree to 4e-14.

## Files

| the runs | |
|---|---|
| `forms.py` | the two forms and the control, for both codes |
| `count_conditions.py` | how many waves enter at each end, over 180,480 states |
| `run_first.py`, `run_second.py` | run a stored half-adder job of either code with a chosen form |
| `run_first_many.py`, `run_second_many.py` | the same for several jobs in one batch. The rows of a batch do not act on each other, and each keeps its own noise |
| `cell_first.py`, `cell_second.py` | one pumped cell in either code: onset, state under a steady pump, the two states written by an input bit, best input phase |
| `cell_third.py` | the same cell in a third program, written from `../MODEL.md` and Part I's Eq. (1); it imports nothing from the two codes (numpy only) |
| `cell_fine_end.py` | the third program on a grid that is finer next to the source end, with both ways to find the stress there when the density is kept (numpy only) |
| `ends.py` | runs `cell_first.py`, `cell_second.py` and half-adder jobs without the three errors named above. It can also leave the third one in, run the second code as in `out/` and record the speed at x = 0, exchange the ways in which the two codes find the stress there, run one cell at other pump depths, or change its start by as little as a rounding error |
| `ends_test.py` | a test of `ends.py`, step by step against `forms.py` (PyTorch, about three minutes; on 22 December 2026 every difference was 0) |
| `links.py` | the start of a half-adder run with the links stronger, so that with the density kept every gate gets inputs as strong as in the control |
| `sizes.py` | the growth of waves of ten sizes in the third program, with the sharp and the spread switch and with other time steps |
| `front.py` | the speed at x = 0 in the second code while a steep front leaves the cell there, on finer and finer grids, with the state there from the start or at the middle of each time step |

| the listings | each has its log |
|---|---|
| `regression.py` | the programs with both conditions at all times against Part V's stored results |
| `recount.py` | counts every half-adder result from the read rules alone, without Part V's readers: `recount.json` |
| `count_part5.py` | counts the new results with Part V's own readers (`../ha/ha_tab.py`, `../va/va_tab.py`) and compares the two counts: `count_part5.json` |
| `ends_count.py` | counts the results in `ends/` in the same two ways; Table B10, the onsets on all grids, the speed at x = 0: `ends.md`, `ends_count.json` |
| `sum_levels.py`, `sum_levels_check.py` | the levels of the SUM, counted in two ways: `sum_levels.json` |
| `errors_by_input.py` | where the wrong SUMs fall, counted in two ways (as in the paper's Section 5.6): `errors_by_input.json` |
| `paper_tables.py` | Tables B7 to B9, the onsets and the states of one cell: `tables.md` |
| `paper_numbers.py` | the numbers of Section 5.9 and of the sentences that point to it, in the paper's words |
| `check_all.py`, `compare_runs.py` | see *Commands* |

| the results, in `out/` | |
|---|---|
| `first/density`, `first/pressure`, `second/density`, `second/pressure` | the two forms in the two codes: 24 half-adder jobs per form in the first code, 10 in the second (`ha1*`, `r11_*`, `va_circ_*`: names as in `../ha` and `../va`), and single cells (`cell_*`) |
| `first/both_end`, `second/both_end` | the control: both conditions at all times, set at x = 0. 5 half-adder jobs in the first code, 10 in the second, and single cells |
| `second/both_mirror` | one more test of the place, one cell only: Part V's own step with the ghost cell at 2 H0 - h instead of H0, h being the density of the first cell |
| `first/both`, `second/both`, `second/both_gpu`, `second/both_final` | Part V's own conditions, for the comparison. `both_gpu` ran on a graphics processor; `both_final` was run once more later on 20 December, before the control was added to `forms.py`; with `forms.py` as it stands here the same job gave the stored result again on 22 December |
| `first/density_w0.01`, `first/pressure_w0.01`, `second/density_w0.01` | single cells in which the source end fades from one case to the other over a fluid speed of 0.01 |
| `first/density_memory`, `first/pressure_memory` | single cells in which the stress at the source end decays by itself when the flow turns inward (see *Problems*) |
| `third` | the third program |

| the results, in `ends/` | |
|---|---|
| `first/both_end`, `first/density`, `first/pressure`, the same in `second/` | without the three errors: onsets of one cell and half-adder runs at depth 0.1407, in `second/density` at 0.1555 too (names as in `out/`) |
| `first/density_w0.01`, `second/density_w0.01` | onsets of one cell, with the switch at the source end spread over a fluid speed of 0.01 as well |
| `stress/first/density`, `stress/second/density` | with the density kept, onsets of one cell and half-adder runs at depth 0.1407; each code finds the stress at x = 0 during outflow in the way of the other |
| `start/second`, `start/stress/second` | the second code's runs with the third error still in. They serve only to show what this error does (`ends.md`) |
| `second/.../speed_*` | half-adder results of `out/second` computed again with their ends as they were: only the largest speeds, in the grid cells and at x = 0, and the largest difference from the stored result |
| `links_*`, `front_*`, `sizes_*` | the results of `links.py`, `front.py` (the source end of one gate, time step by time step) and `sizes.py` |
| `grids` | onsets of one cell on more grids, ends as in `out/`. Made with the `cell_*` scripts and an `SE_RESULTS` that ends in `grids` (give `compare_runs.py` the folder above it, not `grids` itself); 450 and 1,800 time steps per pump period on MC59 and MC239 |
| `fine_end` | onsets of one cell from `cell_fine_end.py`. A name gives the grid of `cell_third.py` that it starts from, how many times shorter the first cells are, and what is set at the source end: `both` (the control), `pressure`, or the density with the stress from the `inside` or from its `equation` |
| `fine` | onsets of one cell at the pump depths in between, 0.0005 apart, for every onset from a wave of 0.002 in `out/` and `ends/` (`ends.py`, `SE_DEPTHS`): below `as_out/` with the ends as in `out/`, otherwise as in the folder of the same name. With the switch spread over 0.01, finer grids too |
| `rounding` | onsets of one cell with the wave at the start changed by a very small part of itself, which names the folder, at a few pump depths around the onset (`ends.py`, `SE_SEED`): what rounding errors do |

Grid names, job names and depths are those of `../README.md`, "Names". Not there: MC59 and MC239, the first code on
59 and 239 grid cells, RM160 and RM480, the second code on 160 and 480, and N105, N210 and N420, the third program on 105, 210
and 420. In the scripts and logs "as stored" means Part V's stored results.
`../PROVENANCE.md`, sections 4 and 5, gives device, size and run time.

## What else the results show (in-model)

- *Where the wrong SUMs fall.* As in Section 5.6 of the paper, in slots with equal inputs: 532 of 536 in the five large
  batches with the density kept, and 409 of 412 with the pressure kept (437 of 440 as published). The others are at 0.1259
  with twice thermal noise.
- *Why the two codes lost SUMs at different rates.* The paper names a likely cause: at the same depth the second code sits
  closer to its own onset. With the density kept, where the two onsets fall together, the SUM after two followers is equally
  clear in both codes: in slots with equal inputs its mean is 6.5 and 6.6 times its spread. As published it is 6.5 and 13.0,
  and with the pressure kept 6.9 and 10.3 (0.1407, thermal noise; `sum_levels.log`).
- *Smaller waves with the density kept.* In the half adder at 0.1407 the full level of a cell is
  11 % (first code) and 7 % (second code) lower in this form than in the control (cell a, no noise). The links were not
  tuned again, so every gate gets weaker inputs, and a part of this form's larger margin comes from that (`links.py`; numbers in `ends.md`).
- *Two states.* In both forms the cell has two states of the same size, half a period apart, and the sign of an input bit
  chooses between them (first code, both forms; second code, pressure kept).
- *One cell under a steady pump.* At 0.1560 the second code's wave (240 grid cells) is 17 % larger than the first's
  (159) as published (the first's, 0.206, stands in `../ha/cal/v3_MC159_1200_s2_2_2_visc_odd.json`), 8 % larger in the
  control and with the pressure kept, and equal to within 1 % with the density kept.

## Problems on the way

- *A wrong explanation, corrected.* The first version of the note put most of the 6 % between the two codes down to the
  condition that is too many. The agent that checked it saw that the new runs also move the place where the second code sets
  the density, and showed with runs of its own that the place was the cause. The control was run for this reason, and the texts
  were corrected before they were published.
- *Pump depths too far apart.* All onsets were first read from runs at pump depths 0.0025 apart, by a straight line between two of
  them. With the density kept the growth rate bends in between, and the line put the onset up to 0.0012 too high. An agent that checked the
  argument saw this with runs of the third program at finer depths. The depths in between were then run for every onset (`ends/fine`),
  and all onsets are read from both together. In the other forms this moved them by at most 0.0004 (`ends.md`, *The pump depths*).
- *Very small waves with the density kept.* The stress at the source end jumps to zero when the flow turns inward, and a wave acts on
  the cell also by moving that moment. The programs change the conditions only at their time steps, so with the sharp switch they do not
  follow a small wave rightly. `sizes.py` shows it with the third program: at depth 0.1440 the growth of waves below 0.005 comes out anywhere between
  about −0.003 and +0.005 per time unit, depending on their size and on the time step; with the switch spread over a fluid speed of
  0.01 it is about −0.001 for all of them. The first code keeps a jump with the spread switch too, from the stress of the
  source node's equation to the one continued from the inside. So for very small waves only the third
  program's runs with the spread switch are used in this form: 0.1447 and 0.1451 on 105 and 210 grid cells. Not used are the
  runs from a millionth in `out/first/density`, `out/first/density_w0.01` and `ends/first/density_w0.01`, and those with the sharp switch in
  `out/third/cell_onset_N105` and `cell_onset_N210`. Their key `onset` (`onset_density` in the third program) lies between 0.1298 and 0.1429,
  far too low. The onsets quoted in the paper were found from a start of 0.002, in the same way in both codes. One growth rate with the
  pressure kept (99 grid cells, depth 0.130, from a millionth) was disturbed too.
  With a wave of 0.002 the key `onset` misleads too, in five results of the second code with the density kept:
  `ends/second/density/cell_onset2_RM360.json` says 0.1259, the paper 0.1454; `ends/second/density/cell_onset2_RM480.json`
  says 0.1264, the paper 0.1468; `ends/start/stress/second/density/cell_onset2_RM360.json` says 0.1298, `ends.md` 0.1454;
  `ends/stress/second/density/cell_onset2_RM360.json` says 0.1254, the paper 0.1447;
  `ends/stress/second/density/cell_onset2_RM480.json` says 0.1254, the paper 0.1454. At some lower depths the wave has faded
  away there and its rest no longer shrinks; the onsets read as in the paper are the zeros above them.
- *Part VI's wrapper gives another answer here.* Part VI tested the same two forms in these codes with a drift current added
  (`../../fable-model-driftgate/control/`). In the first code its wrapper lets the stress at the source end decay by itself
  when the flow turns inward, instead of setting it to zero. In Part V's cell that makes the waves 16 % (density kept) and
  22 % (pressure kept) smaller at 0.1560 on 99 grid cells, and takes them away from the second code and the third
  program. It is not used for any number of the paper.
- *Too high a speed for a few time steps, and an error in time.* Where a steep front leaves through the source end with
  the density kept, the speed at x = 0 itself goes above that in all grid cells for a few time steps. In the second code
  it reaches 0.418 at depth 0.1407 with thermal noise and 0.466, above the ceiling, at 0.1555. Most of this came
  from the state at x = 0 being that of the start of the time step (the third error above). The agent that checked the programs found this with a program of its own, and the second code's runs in
  `ends/` were made again. There the speed at x = 0 reaches 0.395 and 0.439 in the same two cases, the second still above the
  ceiling, and 0.404 at 0.1407 with the ways to find the stress exchanged (`ends/stress`). What is left is read as an overshoot of the front on the grid: it lasts five time steps on 240, 360 and 480
  grid cells alike (`ends.md`). The second code takes the largest speed of a run over its grid cells, the first of which
  lies half a grid cell inside, so its margins do not contain the peak; with it the margin in `out/` with thermal noise
  would be 2.6 % at 0.1407 instead of 9.1 %. The first code has a grid point at x = 0 and counts the speed there.
- *The third program* was used for onsets and wave sizes only. It overshoots by about 10 % in speed at such a front.
- Some runs were stopped and resumed, and most half-adder jobs were run together in batches. Three jobs were run both ways;
  batch and single run differ by at most 2.1e-14. One of the three pairs is stored: `python ha/ha_check.py
  source_end/out/first/both/batch/check_ha1.json source_end/out/first/both/ha1_x0.95_f0.json`.

## What was not done

- No other circuit of Part V was run again: not the single gates, the chain, the program bit, the register, the accumulator,
  the single layer, the half adder with split loss, or another stack. Their stored results have both conditions at all times.
- The control was run for the small jobs only, not for the large batches, the depth scan and the half adder on the first code's
  finer grid.
- Without the three errors only onsets were run and, on each code's standard grid, the half adder at depth 0.1407 and, in the
  second code with the density kept, at 0.1555. At 0.1407 the large batches are missing, and in the second code the runs with
  twice thermal noise. All other runs of this package have the two smaller errors at the ends. The codes of Part VI
  have these two as well (`../../fable-model-driftgate/`, the same lines), and its `control/source_forms.py` finds the state at
  x = 0 of the second code from the start of each time step, as `forms.py` does. What they change there was not examined. Nor
  was the speed at x = 0 in Part VI's second code.
- The two ways to find the stress at x = 0 with the density kept were exchanged for the onset of one cell and for the half adder at depth 0.1407
  only.
- Why the second code's onsets with the density kept keep rising from 240 to 480 grid cells, in both ways to find the stress, was not found out.
  The third program does not show this on grids that are as fine next to the source end (`cell_fine_end.py`). Nor was it found out why
  rounding errors grow there on 480 grid cells.
- Nothing was tuned again. Input phase, link strength and pump depths are those of Part V. The best input phase of the first
  code's cell moves by +0.6° with the density kept and by -1.4° with the pressure kept.
- Part V has no large batch in the second code, so there was none to repeat. 320 slots are too few to tell the two forms
  apart.
- No model of the contact itself was made. Only that could say which form is right.

## What is not in this folder

The results of whole batches (their rows stand here job by job), the timing tests, three looks at the speed along one
cell, three more runs of the first code from a millionth with the density kept, which cannot be used (*Problems*), the logs of the single runs (they name local folders), the copies of Part V's configurations that the second
code's runs wrote, the tables that Part V's reader writes (`count_part5.py` makes them again), and the first version of the eleven results that were made
again after the sixth round of checks (below). Against the files as they ran, the scripts differ in their folders, in the variable `SE_RESULTS`, in some words of their descriptions, in the name that
`ends.py` gives a batch, in that the scripts for batches now refuse the name of a batch that is there already with other jobs, in that
`ends.py` refuses settings that do not go together and a stopped batch of the second code, in that `ends_test.py`, `front.py` and `links.py` drop
variables left over from another command, and in that
all now stop with their description when an argument is missing or when they do not know what
to run (an unknown form or configuration still ends in an error message of Python). In eight results of the second code the local folder was taken out of the path of the result (key `out`). No number was changed.

`forms.py` grew on the day of the runs: the option `width` came after the first of them, the control forms `both_end` and
`both_mirror` after all runs of the two new forms. The formulas of the two new forms stayed as they were: a short test gave
equal results to the last bit with the file before and after the control came in, in both codes. `ends.py` and `front.py` grew
while they were in use, too. The state at the middle of the time step came after the half-adder runs in `start/` and after five of
`front.py`. So the key `ends` says "right" in these half-adder results as well, although the third error is still in there, and those five
results of `front.py` lack the key `state`.

## Who made and who checked this

One Claude session wrote the scripts, made the runs in `out/` on 20 December 2026 (on Claude Opus 5.5) and those in `ends/` on
22 and 23 December (on Claude Opus 5.6), and wrote the texts. Subagents checked them in eight rounds:

- One on Claude Opus 5.5 checked the first version. With its own scripts it counted the half-adder results again, without a
  difference, and it found the wrong explanation named above under "Problems on the way".
- One on Claude Opus 5.6 read the corrected texts and counted Table B9 of the paper again, without a difference. It found
  one more sentence of the paper that named the old cause, and three places in this README that were out of date or
  incomplete.
- Four on Claude Opus 5.6 worked side by side on the numbers, the model, the commands of this package and the pages of both
  papers. The one on the model used a source end and a program for one gate that it had written itself (not stored here). It
  found the two errors described under "What is left between the two codes" and the short peak of the speed at x = 0; the
  runs in `ends/` were made because of this. The one on the package was stopped by a usage limit after it had written down
  its findings.
- Five on Claude Opus 5.6 made up the fourth round. The first checked `ends.py`, `front.py`, `links.py` and the reasoning
  behind the runs in `ends/` with programs of its own (not stored here). It found the programs right, a wrong onset in the
  draft, and the third error described under "What is left between the two codes"; the second code's runs in `ends/` were
  made again because of this. Four onsets that it had predicted for them agree to within 0.1 % with those first read from
  these runs, at pump depths 0.0025 apart. The other four then checked the finished version: the numbers, the commands of
  this package, the pages of both papers, and the argument. One counted Tables B7 to B10 again with its own scripts, without
  a difference. They found no error in a result, but two mistakes in scripts: `ends.py` took the rows of an old batch for a
  new form when a name was used again (no stored result is touched by this), and `compare_runs.py` would have called results
  of `ends/` different because of changed words. The one on the argument saw with a program of its own that with the density
  kept the second code's onset does not settle on finer grids; the three runs of `ends/` on 480 grid cells were made because
  of this.
- Four on Claude Opus 5.6 made up the fifth round and read what had changed since the fourth. One counted the tables and
  every stored onset again, without a difference. One found that the scripts for batches would have stored the rows of an
  old batch under the name of a new job (no stored result is touched by this). One saw, with runs of `cell_third.py` at
  finer pump depths, that the depths had been too far apart for the onsets with the density kept; the runs in `ends/fine`
  were made because of this.
- Four on Claude Opus 5.6 made up the sixth round and read what had changed since the fifth. One counted every onset, Tables
  B9 and B10 and the lists of checksums again, without a difference. One wrote the scheme of the second code and the third
  program again (not stored here); they gave the stored onsets and growth rates once more. It saw that, with the ways to
  find the stress exchanged, the second code took the slope of the fluid speed between its first two grid cells and not at
  the source end; the runs in `ends/stress/second` and `ends/start/stress/second`, and those at the depths in between
  (`ends/fine`), were made again because of this. One found that `run_second_many.py` could go on from a stopped batch of
  other configurations (no stored result is touched by this). One read the pages, the texts and the record.
- Three on Claude Opus 5.6 made up the seventh round and read what had changed since the sixth. One counted the onsets again
  and found, with its own program of the second code's scheme (not stored here), that rounding errors move the onsets with
  the density kept on 480 grid cells; the runs in `ends/rounding` were made because of this. One ran the scripts with right
  and wrong settings and computed three stored results again, without a difference. One read the changed texts without
  having seen the work before. All three found the same wrong count in this README.
- Two on Claude Opus 5.6 made up the eighth round and read only what had changed after the seventh. One counted the runs in
  `ends/rounding` again and tried the new setting of `ends.py` with right and wrong values. One read the changed texts and
  compared the account of the seventh round with its findings. They found no wrong number in the paper, but a row in
  `PROVENANCE.md` for a result that does not exist, an old number of files, and two places that sent the reader to the wrong
  section of `ends.md`.

What held was corrected; the last corrections were read by the session alone. No human has repeated any of this.
