# Hand-over to the second subagent of lane B (sets of PLAN3.md, 2.4 and 2.3)

Written by the first subagent of round 3 in `second` (24 December 2026). First read `REPORT.md` (what was run), then
this file. What a row file holds is in `ROWS3.md`. The course of the work and the seeds are in `notes.md`.

**State: final (24 December 2026, 12:27 JST).** All sets of the first part are done: C0, G3, G7 and HS at both friction times work, with no wrong
output and no lost row at noise scales 1 and 2. No process of the first subagent is running.

What the sets tell you before you start:
- The noise of one arm on the read axis is 0.0060 (A85) at noise scale 1 at both friction times, and it adds up as sqrt(n). The spread of
  8 tuning groups (128 slots) has a chance of 6 %.
- The noise moves the mean output of an arm by up to -0.0006 at scale 1 and -0.0023 at scale 2 (`logs\mean_shift.md`). In units of x (Q1 of 2.4,
  M about 0.31 and 0.21) this is a shift of about 0.002 at scale 1 and 0.007 to 0.009 at scale 2 (inferred).
- At noise scale 2 and 0.40 ps single rows come close to an empty cell (lowest density 0.0044 once in 960 rows). A lost row is possible in your
  longer rows; count it as the plan says.
- The noise-free output of a slot depends on the slot number (14.49 carrier periods per slot) by up to 0.0007 (0.0005 on the read axis). The reference rows
  (`rows\ref_01.json`, class `drive4.Reference`) hold it for the slots 0 to 16 only. Rows of 25 or 97 slots need longer reference rows of their own if you want
  spread and F of test rows.

## 1. The modules

| module | what it does | change it? |
|---|---|---|
| `make4.py` | makes `cell4.py`, `cell4_gpu.py`, `lin4.py` from round 2's `cell3.py`, `cell3_gpu.py`, `lin3.py`. It is the whole list of differences | no |
| `cell4.py` | the scheme on the processor, geometry, tables, reads (`mirror`, `row`, `Tables`, `Cell3`, `reads`, `output`, `phasor`, `lost_at`, `extremes`, `place`) | no |
| `cell4_gpu.py` | the same as one kernel for the card (`Kernel3`) | no |
| `lin4.py` | linear answers and linear thermal noise at rest (processor, about 25 s per call) | no |
| `arms4.py` | **one arm row with any width, any level per slot, any clock; batches on the card; row files** | the place to start |
| `ladder.py` | the ladder read: rule of A2, rule of 1.1, decode, spread, lowest right | no |
| `read4.py` | counts of a set from its rows (`Data`, `tune`, `test`, `OUTPUTS`) | add outputs here |
| `drive4.py` | the sets G3, G7, HS: rows, seeds, steps on the card, frozen thresholds, result file, tables | copy its form for new sets |
| `loop4.py` | **arm rows whose level in slot k+1 is set after the read of slot k** (for 2.3) | see section 4 |
| `tests4.py`, `tc1.py` | tests TC2 to TC5, TC1 | no |

## 2. One arm row

    import arms4 as A
    r = A.spec("A85", lam, friction_ps, clock, width=1.0, scale=0, seed=None, **labels)
    rows, info = A.run_rows([r, ...], nslot=17)            # on the card, inside a job started through with_gpu.py
    A.store("rows", "name", rows, info)                    # -> rows\name_01.json (first free number), SHA-256 printed
    A.load(file)["rows"]                                   # y etc. as complex arrays [slot][read end]

- `arm_type`: "A85" or "A85S" (strip read, shortened clock profile).
- `lam`: list of levels, one per slot, any number between 0 (bit 0) and 1 (bit 1). Give as many as `nslot`. The level of
  slot k holds from the edge at the end of slot k-1 (51.0 to 57.0 units of that slot) to the edge at the end of slot k.
  The row starts from rest at the level of slot 0.
- `friction_ps`: 0.85 or 0.40. `clock`: amplitude (A85: 0.185 and 0.255; A85S: 0.260 and 0.375 are the nominal ones; 0
  switches the clock off).
- `width`: W/W0. It sets both changes of 1.2: every random term times sqrt(W0/W) and g_c = 0.5279 W0/W. `gc=` puts
  another contact (used in TC4 only).
- `scale`: noise scale (0, 1, 2); `seed`: an integer when `scale` is not 0, otherwise None. The width is already in the noise, so
  `scale` stays the scale of the set.
- `labels`: whatever is to be stored with the row (set, kind, group, arm, bits, x, ...).
- A row comes back with `y[slot][read end]` (complex; read ends 38.864, 42.864, 46.864; index 1 decides), `y_right`,
  `y_left`, for A85S `y_wall`, `umax`, `density_min` (also per slot), `lost`, `lost_at`.
- For the tables of 2.4 (held output at 41 levels, third slot): `spec(..., lam=[x] * 3)` and `run_rows(rows, nslot=3)`, `y[2, 1]`.
  TC3 did this for five levels (`REPORT.md`).

The weights of the read (w_i = W_i/W0) are NOT in `y`. `read4.Data(groups)` takes them from `W_over_W0` of the rows (or give
`weights=[...]`) and forms Z = sum of w_i y_i. `read4.tune` is for equal arms only (it asserts that all weights are 1).

## 3. Time on the card, and how a job is started

34 rows (blocks) run at the same time; 34 rows of 17 slots take 21.8 s (272 rows 174 s, measured in this round); a smaller
packet is hardly faster (16 rows: 15 s). The time goes with the number of 34-row packets and with the number of slots (`A.seconds(nrows, slots)`). Batches
of 272 rows (`A.PER`) are stored one by one. 1,360 rows of 17 slots fill one job of 15 minutes. A85 and A85S cannot share a batch;
`run_rows` sorts them. `jobs4.py` runs several scripts of this folder one after the other inside one hold of the card.

    & "python" -B "model2\common\with_gpu.py" second_<name> "python" -B -X utf8 "model3\second\<script>.py" <arguments>

## 4. A loop that sets the next slot's level from this slot's read (2.3)

What is needed: the kernel must stop between the read end of a slot (42.864) and the start of the edge (51.0), the read
must be worked out from the records, and the level table on the card must be changed for the next slot. The kernel can do
this as it is. `Kernel3.begin(tend)` prepares a run, `Kernel3.advance(blocks)` makes any number of record blocks (32 steps,
0.037 units each) and keeps fields, stress and the states of the random generators, so a run cut into pieces is the
same run. The level table is `kernel.par[0]` (tensor [row][gate][slot + 1], gates in the order of `geo.gates`; the last
column repeats the last slot). It is read at the start of every launch. The wall read also needs the tables `Tables.hw`,
`kw`, `sw` of the new slot on the host.

`loop4.py` does all of this:

    k = loop4.Loop(rows, nslot)             # rows: A.spec(...) of one arm type, lam with a place holder for every later slot
    out = k.run(stage)                      # stage(s, Y): Y[row][0 or 1] = y of slot s at 38.864 and 42.864; returns {row number: lambda in slot s+1}
    k.close()

`out` has the form of `run_rows` (store it with `A.store`), and its `lam` holds the levels that were really set. It leaves out the
largest speed and lowest density per slot and their places (the values of the whole row are there). All rows of a call run in
step, so arms of one group must be in one call.

**Test of the loop (passed, 11:36:06):** 32 rows of 6 slots with noise, both arm types and friction times, levels at the bits and between
them. The levels were handed over slot by slot; outputs, the reads seen inside the loop, speeds and densities are the same to the last
digit as in a plain run of the same rows (largest difference 0). The loop takes as long as the plain run (8 s for 16 rows of 6 slots).
Run it again with `loop4.py` (no arguments) inside a with_gpu.py job, 36 s.

Example for the accumulator (an example, not run): rows in the order a, b, a, b, ...; `T` = the frozen entry of the read end 42.864
(`theta_deg`, `thresholds`, `spread`), `rng` the stage's own generator:

    def stage(s, Y):
        v = ladder.turn(Y[0::2, 1] + Y[1::2, 1], T["theta_deg"]) + s_stage * T["spread"] * rng.standard_normal(len(Y) // 2)
        level = ladder.decode(v, T["thresholds"]); keep(s, v, level)                      # store v, the random number, the level, the level written (ROWS3.md / result_schema3.md, 2)
        return {2 * g: float(level[g] == 1) for g in range(len(level))}                   # SUM into a, for slot s + 1

What to watch:
- `lam` needs one number per slot from the start (`nslot` of them). Slot 0 must be right, because the row starts from rest at it. The
  levels of input arms (b in ACC, a and b in SER) can be given at the start; the stage only returns the rows that it writes.
- One call holds all rows of its groups on the card, with their records: 14 (A85S: 18) numbers of 8 bytes per row and block, 1,586 blocks
  per slot. 272 rows of 25 slots need about 1.2 GB, 32 rows of 97 slots about 0.6 GB. The card has 12 GB for four users: keep a call below
  about 300 rows of 25 slots.
- After a loss of a row its y is NaN; `ladder.decode` then gives level 0. Decide in `stage` what a lost row writes, and count it as lost
  (`lost_at` comes with the rows at the end).
- `T["spread"]` for the stage's random number is the spread of the tuning rows at scale 1, also at noise scale 2 (amendment A6).

What the loop does not do: rows on more than one block (grids finer than about 670 cells); a delay or a bandwidth of the stage.

## 5. Adding rows to a set and reading it

`drive4.py`: `rows_of(...)` makes the arm rows of a set, `step_rows(step, D)` leaves out what is stored already, `go(limit, steps)`
stores after every batch, so a job that is cut off loses at most one batch. `freeze(set)` writes the thresholds
before the first test row and refuses to change them. Take the same order for new sets.

## 6. Seeds that are used

7,000,000,000 + 10,000,000 x S + ..., S = 0 to 5 (sets of this part), and 6,900,000,000 to 6,900,010,100 (tests). S = 6
and above are free. Formula in `notes.md`.

## 7. Not built, not tested

- Nothing of (a) to (e) of the first subagent's brief is missing: ladder read, width, levels, strip read, row files are built and tested (TC1 to
  TC5 in `REPORT.md`).
- `read4.tune` and the rule of A2 are for arms of equal width only (`tune` stops if a weight is not 1). The read Z with weights
  W_i/W0 is built (`read4.Data` takes the weights from the rows; tested in `scratch\weights_check.py`), the thresholds for unequal arms are not:
  the analogue sets have their own rule (2.4).
- Not built: the tables Lambda(x) and their inverse, the gains g_i, the counts of Q1 to Q3, the counts of ACC and SER, the stage's row
  files (v, random number, decoded level, written level per slot).
- An arm A85S of another width runs (card against processor in TC5), but its outputs were not looked at.
- Levels lambda below 0 or above 1 are not forbidden by the code and were never run.
- Nothing of this round was run on the finer grid except the strip read of held bits (TC5). Round 2 ran A85 on twice the cells (its T9): F within
  chance, wave 0.4 % smaller.
