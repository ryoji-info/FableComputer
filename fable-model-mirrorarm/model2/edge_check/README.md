# Other widths of the gate edges: a run that was not planned

This folder is not part of the study of 23 and 24 December 2026. On 25 December 2026, from 02:05 to 02:10, an AI subagent (Claude Opus 5.6)
that checked the facts of the paper's first draft (fact checker C in the paper's Appendix D.7) ran the design program of round 2,
`../design/`, for the final arm with steps of other widths than the study's 10 nm. Its role did not allow it to run a model. It stopped when
it saw that, and it reported the run as a break of its rules. The paper names the result, and what kind of run it was, in its Appendix A.3
("The width of the edges").

No plan asked for the run and no prediction was stored before it. It is one program, and no second program has repeated it. The subagent that
put this folder into the package ran both scripts once more from here on 25 December 2026, with the same program and on the processor: all
200 printed numbers came out the same.

## What was run

The final arm as in `../design/design_choice2.json` (240 / 60 / 85 nm per half, side contacts of 150 ohm um over 160 nm, both sets of
levels), graphene's own drift law, no noise. One number is changed, in memory: `WE`, the width of every soft step, 10 nm from 10 to 90 % in
the study. It sets the edges of the S gates' levels, of the stiffness and of the side contacts, and the change of the clock's sign at the
middle. Lengths, levels and clocks stay as they were chosen for 10 nm.

| file | what it is |
|---|---|
| `edge_check.py`, `edge_check.out` | a weak clock: the linear equations of `../design/lin2.py`, seven widths from 20 to 2 nm, 400, 800 and 1,600 cells per half arm |
| `edge_check2.py` | the nominal clocks, 0.185 (0.85 ps) and 0.255 (0.40 ps): `../design/core2.py` in time, two slots, both changes of the bit |
| `edge_check2_200.out` | its output on 200 cells per half arm for 10, 5 and 20 nm |
| `edge_check2_400.out` | its output on 400 cells per half arm for 5 and 10 nm |

    python edge_check.py                    # 4 s
    python edge_check2.py 200 10 5 20       # 1 min
    python edge_check2.py 400 5 10          # 2 min

Python with numpy and PyTorch. The scripts print and store nothing. They are here as they ran, except for one line each: the path of the
design program. The `.out` files are the checker's, byte for byte; in the two of `edge_check2.py` a line after each width gives the run time and
the time of day.

## What came out

The wave for unequal bits, beside that with steps of 10 nm on the same grid:

| clock | cells per half arm | steps of 5 nm, 0.85 ps | steps of 5 nm, 0.40 ps | steps of 20 nm, 0.85 ps | steps of 20 nm, 0.40 ps |
|---|---|---|---|---|---|
| nominal | 200 | 0.910 | 0.917 | 1.073 | 1.073 |
| nominal | 400 | 0.890 | 0.902 | not run | not run |
| weak | 1,600 | 0.795 | 0.850 | 1.154 | 1.103 |

The paper gives 0.9 for steps of 5 nm at the nominal clocks, and 0.80 (0.85 ps) and 0.85 (0.40 ps) at a weak clock.

- With steps of 10 nm the scripts give the study's own values (`../design/chk400.json`): 0.6088 and 0.4165 on 400 cells, 4.031 and 1.829 per
  unit of a weak clock.
- With steps of 20 nm the fluid is faster than the study's limit of 0.36: 0.376 and 0.367.
- At the nominal clocks the two values for 5 nm are still about 2 % lower on 400 cells than on 200. A finer grid was not run.
- Why the wave depends on the steps, and why the loss is held to be a property of the fluid model over lengths this short, stands in the
  paper's Appendix A.3.
