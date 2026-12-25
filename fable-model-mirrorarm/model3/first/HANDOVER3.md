# Hand-over to the second subagent (analogue unit 2.4, stored state 2.3), first code

Written by the subagent of stage C, part 1, on 24 December 2026. All sets of this part have run and were counted. Their numbers
are in `REPORT.md` and `result3_first.json`. Read `notes.md` too (readings, seeds).

Run everything with `"python" -B -X utf8 <file>` and `OMP_NUM_THREADS` = 2.
The modules find each other because they lie in one folder: put your new scripts beside them.

## 1. One arm row

`arms4.py` makes a row, `cell4.Job` puts rows together, `card4.run` (graphics processor) or `sim4.run` (processor) runs them.
`example4.py` is the smallest complete case (two arms of different width, levels between the bits, with and without noise).

    from arms4 import ARM, FR, READS
    import cell4 as M, card4
    arm = ARM["A85"]                       # or ARM["A85S"]: strip read
    row = arm.row(clock, lam=[...], fr="0.85", width=1.2088, noise=1.0, seed=...)
    job = M.Job(arm.cell(), [row, ...], "G", nslots=17)
    r = card4.run(job, two=False)          # sim4.run(job) on the processor: same dictionary
    y = r[arm.out][:, :3]                  # [row][read end 38.864, 42.864, 46.864][slot], complex

| argument | meaning |
|---|---|
| `clock` | amplitude of the clock; nominal `FR[fr]["clock"]` (A85) or `STRIP[fr]["nominal"]` (A85S) |
| `lam` | list with one level lambda per slot, each from 0 to 1 (checked). Its length must be `nslots` |
| `fr` | "0.85" or "0.40"; belongs to the row, so both friction times can share a job |
| `width` | W / W0. Sets the noise (factor sqrt(W0/W)) and g_c = 0.5279 / width. It does NOT multiply y: the weight w_i belongs to the read |
| `noise`, `seed` | noise scale (0 = none) and the generator's seed of this row |

What rows of one job must share: the arm (A85 or A85S), the law, the number of slots, the grid. Everything else belongs to
the row. `r` also has `umax`, `hmin` (largest speed, lowest density per row), `dead`, `dead_t` (row lost, and when; time from
the start of the run, slot 0 begins at 150), `seconds`, and for A85S the wall read of the same run in `Z`.

**Held levels** (the tables of 2.4: third slot, no noise): `tests4.held(arm, rows)`, where every row has one number as `lam`;
the output is `held(...)["Z"][:, 1, 2]` (`"S"` for A85S). TC3 used it. 41 levels x 3 widths x 2 friction times are 246 rows
of 3 slots.

## 2. Rows of a set, and the read

`ladder4.py` (numpy only) reads:

    Z = ladder4.total(Y, w)                # Y[group, arm, slot], w[arm] = W_i/W0; w=None: equal arms
    cut = ladder4.rule_A2(y, bit, n)       # axis, thresholds, margins of n equal arms from the noise-free single arms
    t = ladder4.tally(cut, Z, true, ok, Z0) # wrong levels and outputs, spread, F, lowest right; t["v"], t["got"] per slot

`rule_A2` is for the sets of equal arms (2.0 to 2.3). The analogue sets have their own axis, zero and thresholds (2.4, "Read
of a set"); for them use `total` and `rot(theta)` and write the rest anew. `tally` takes any thresholds: it needs a
dictionary with `theta`, `c`, `m`, and `outputs={}` if the outputs are not those of 2, 3 or 7 equal arms.

`rows4.py` holds the sets of this part: `plan(what, set)` makes the rows of a job, `store(f, set, job, r)` writes a row
file, `groups(f, kind, clock, noise, twin)` reads groups back from a file, `freeze` writes the cut file, `full` counts.
`groups` accepts only arms of width W0 and levels 0 and 1. For the loops you can use it as it is (tuning rows of ACC and SER:
two or three equal arms). The frozen thresholds of two arms are in `c0_first.json` (from round 2's 8 noise-free slots per
level or fewer) and those of three arms in `cut_G3-85.json` and `cut_G3-40.json`; the plan asks for tuning rows "as in 2.2,
without the loop" for each set, so make your own cut files for ACC and SER with new seeds.

`rows4.result()` writes `result3_first.json` with `"analogue": {}`. Fill that part from your own files, and keep the sets.

## 3. The loop (2.3): the next slot's level from this slot's read

The kernel runs in chunks of 800 steps (4.043 units). After every chunk `card4.run(job, after=f)` and `sim4.run(job, after=f)`
call f(steps done, reader). Between the read end (42.864) and the start of the levels' edge (51.0) lie 8.136 units, so in
every slot two or three chunks end there. `loop4.py` reads and decides at the first of them:

    r = loop4.run_loop(card4.run, job, decide)      # decide(k, y) -> None or lam[row] for slot k + 1 (NaN: leave this row)

`decide` gets the slot k and the outputs y[row] at 42.864. They are the same numbers as r["Z"][:, 1, k] after the run (for A85S
r["S"][:, 1, k]), tested to the last digit on the card and on the processor. It must return its levels as lambda from 0 to 1.
They are written into `job.LV` and into `job.rows[row]["lam"]` before the edge begins. r["read"][k] keeps what `decide` saw.
Every row needs `lam` from the start (any value for the slots that the stage will write).

**Lost rows.** In a test (`lost_row4.py`, processor) a row lost on purpose gave NaN to `decide` from its loss on, the loop ran
through, and the other row was as when run alone (within 5e-16). The step programs do not force the NaN. The sure sign is
r["dead_t"] after the run: every slot whose read end lies after it was not read (`rows4.store` writes null there). A NaN decodes
as level 0, so count such slots as lost and not as decided.

So a stage is a function: form v of every group from y (the weights and the frozen axis), add s_stage x spread x a Gaussian
number of your own generator, decode with the frozen thresholds, put the bit into the row of the named arm. For SER: write
0 for slots 1 and 9 whatever was decided. Rows of 25 or 97 slots: give `nslots`; nothing else changes.

## 4. Times on the card

Measured on this card, 214 cells, 17 slots (REPORT.md, section 5): 24 rows 3.9 s, 48 rows 7.4 s, 112 rows 14.5 s, 192 rows
21.7 s, 384 rows 43.2 s, 896 rows 97 to 99 s. So about 0.11 s per row for more than 100 rows. Rows of A85S: 96 rows 12.2 s, 256
rows 32 s (0.12 s per row). To this come 2 to 5 s per job for the start and the row file. The card test of `loop4.py` (four runs
of 3 rows and 5 slots, two of them with the loop) took 15 s with the start of the program; what a loop adds per slot I did
not measure apart.
The time goes with the number of steps, (150 + 58.58 x slots + 1) / 0.0050536. From that (not measured): rows of 25 slots
take 1.41 times as long, rows of 97 slots 5.1 times. The processor needs 60 to 70 s for 4 rows of 17 slots with two threads.
`batch4.py` runs several scripts in one hold of the card, separated by --, and starts none after 12 minutes:

    with_gpu.py first_<name> python -B -X utf8 batch4.py yours.py run A -- yours.py run B

## 5. Numbers from this part that you can use

- **Held outputs of the standard arm at 42.864** (`tc3.json`; 214 cells): u at lambda = 0.25, 0.5, 0.75 is -0.688, -0.119, 0.532
  (0.85 ps) and -0.531, 0.042, 0.591 (0.40 ps); M = 0.3088 and 0.2113. Your tables must go through these points. The output runs
  up to 0.64 M and 0.51 M beside the line from P0 to P1, so only the part along the line is a function u that rises.
- **Levels that change in every slot** (`changing4.json`): at 42.864 at most 0.0035 M off the held output, rms 0.0016 M. At
  46.864 up to 0.26 M, because that read period lies on the falling edge of the window: do not use tables of held levels there.
- **Noise of one arm along the axis** (`arms_noise4.json`): 0.0060 at scale 1, that is 0.019 M (0.85 ps) and 0.028 M (0.40 ps). It
  goes with sqrt(W0/W) within 0.3 % for the two other widths (`tc4.json`).
- **Mean shift by the noise**: v of one arm lies about 0.0002 to 0.0003 lower at scale 1 and 0.001 lower at scale 2 than
  without noise. It adds up over the arms in proportion to their number.
- **The spread of 8 tuning groups has a chance of 6 %** (128 slots). It sets the stage's random number in 2.3. In G7-85 it came
  out 17 % above the spread of 1,024 test slots.

## 6. What is not built or not tested

- The stage itself (decision, its random number, the counts of 2.3) and everything of 2.4 (tables, gains, thresholds, grids).
- `loop4.run_loop` was tested with levels known beforehand, not with a real decision.
- `total` with widths was only used in `example4.py`; no set of this part has arms of different width.
- The widths of w = 0.7 are typed as 1.2088 and 0.7912 in the plan; its rule gives 1.208712 and 0.791288. I used the typed ones.

## 7. Seeds that are taken

Generator seeds of rows: 5,100,000,000 to 5,611,106,301 (sets), 5,904,000,000 to 5,905,000,002 (TC4, TC5), 5,930,000,000 to
5,930,000,002 (loop test), 5,980,000,000 to 5,980,000,101 (example). numpy's generator for bits: 6,100,000,000 to
6,610,100,063 and 5,990,000,001. Round 2 used 3,000,000,000 to 3,900,000,999. Numbers from 8,000,000,000 on are free.