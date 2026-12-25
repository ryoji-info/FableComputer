# Row files of lane B (Part VI's second code)

Folder `rows\`. One file per job on the graphics card: `<kind>_<number>.json`, with the job's input beside it (`<kind>_<number>.job.json`) and its log (`<kind>_<number>.log`). Kinds: `tune` (tuning rows), `test` (test rows), `less` (step 4b), `held` (held states of stage 2). A file can hold rows of several sets; every row says itself which set it belongs to, so a reader takes all files of a kind and sorts the rows by their keys.

## What is not in `rows\`

`rows\` holds valid rows only, every row once. The first run of the set MC1 was wrong (the time step used a stiffness K that was 50 % too large at the rest density 2.0). Its two files, which also hold rows of MC2, lie unchanged in `rows_wrong_K\`; do not read that folder. The rows of MC2 in them are right and stand, unchanged, in `rows\tune_02_MC2.json` and `rows\test_04_MC2.json`. MC1 was run again with new seeds: `rows\tune_03.json` and `rows\test_07.json`.

## One file

    {"job", "code": "second", "module", "finished", "read_ends": [38.864, 42.864, 46.864, 50.864, 54.864], "slot": 58.58, "slots": 17,
     "runs": [{"geometry", "lengths_nm", "cells", "rows", "m", "m_needed", "dt", "nsteps", "seconds"}],
     "rows": [ {row}, ... ]}

`tune_03.json` and `test_07.json` also give in `runs` the range of the rest densities and the largest relative error of K in the time step over it.

## One row = one arm

| key | meaning |
|---|---|
| `set` | QB0, QB150, QV150, M50, M220 (sets of `plan_values.json`); QB0p, QB150p, QV150p: the bridge sets with the pressure kept at the source end while fluid flows out (extra); MC1, MC2: lane C's designs |
| `what`, `scale` | `tune` with scale 0 = noise-free pair, `tune` with scale 1 = the 8 tuning pairs; `test` with scale 1 or 2 = test rows; `less` with scale 0.5 = step 4b. The noise amplitudes are the thermal ones times `scale` |
| `W_um` | cell width that the noise stands for, 0.686/scale²; null without noise |
| `clock` | the clock's amplitude A of the plan |
| `pair`, `arm` | number of the pair from 0; arm A or B. The two arms of a pair belong together |
| `seed` | first number of the generator; null without noise. 700,000,000 + 10,000,000 S + 1,000,000 kind + 10,000 (place of the clock in the set's list, from 0) + 10 pair + arm (A 0, B 1); S: QB0 0, QB150 1, QV150 2, M50 3, M220 4, MC2 6, QB0p 7, QB150p 8, QV150p 9, MC1 10 (5 belongs to the wrong rows of MC1); kind: 0 tuning, 1 test scale 1, 2 test scale 2, 3 step 4b |
| `Z` | `Z[slot 0..16][read end 0..4] = [re, im]`: **the output phasor of the arm, the one to read.** Read of part A of the plan as written: the phasor at 1 THz, over the carrier period that ends at the read end, of V/m = K (h - h_ref) - P/h_s at the closed end, divided by K + nu^ s |
| `Z_ends` | mirrored arm only: `{"left": ..., "right": ...}`, the same read at x = -L and at x = +L. **The output of a mirrored arm is Z = (right - left)/2** |
| `Z_part6` | the same layout: Part VI's y = h - h_ref in the last grid cell (odd part for a mirrored arm). With noise it contains the density that the random stress of the last cells makes there |
| `Z_plan_y` | the read of part A without the clock's own swing at the wall and with the divisor K + nu^ s/h_s, which is exact for any rest density h_s at the wall; at h_s = 1 the divisor is the plan's. Without noise this is Part VI's y up to the square of the wave |
| `Z_wave` | the first sitting's read: stress over the density of the moment, without the clock's term |
| `Z_cell` | density of the last cell as mean over the samples after 8, 16, 24, 32 steps |
| `umax`, `umax_slots` | largest abs(q/h) of all grid points and time steps of the whole row, and per slot |
| `umax_40fs`, `umax_40fs_slots` | largest speed of the flow averaged over 40 fs at each grid point (note below), and per slot |
| `density_min` | smallest density of the row; null for a failed row |
| `failed`, `failed_at` | true if a density reached zero or a number is not finite; time of that (units of 0.24735 ps). Phasors that do not exist are [null, null] |

Phases: a phasor Z means y(t) = Im[Z exp(i w0 t)], the time counted from the start of the row, slot k begins at 58.58 k. The clock is A E(t) sin(w0 t).

Note on `umax_40fs`: the average runs over 35 sums of 4 time steps each, 39.98 fs, and moves on by 4 steps at a time (1.14 fs).

## Bits

Slot 0 is the warm-up and is not counted. Arm A: 0 0 0 0 1 0 1 0 0 1 0 1 1 1 1 1 0. Arm B: 0 0 1 0 0 0 1 1 1 0 1 1 0 0 1 1 0 (Part VI, Appendix C). In the plan's sets the bit is the level -0.20 (bit 0) or +0.40 (bit 1): on the source-side S gate in the quarter cell, on the inner S gate Si in the mirrored arm.

Lane C's designs switch all three S gates with the bit (bit 0, bit 1): MC1 Si -0.50, +1.00 and SoL = SoR +1.00, +0.10; MC2 Si -0.30, +0.50 and SoL = SoR +0.50, +0.05. Arm of both: inner S stretch 255 nm, gap 50 nm, outer S stretch 110 nm on each side of x = 0; side contact 250 nm long over the middle, g_c 0.8248 (named "c250" in the files); clock on TL and TR in antiphase, form V.

## Which rows belong to a set

Tuning: for every clock of the set the noise-free pair (`tune`, scale 0) and pairs 0 to 7 (`tune`, scale 1). Test: pairs 0 to 63 at scale 1 and 0 to 63 at scale 2 at the chosen clock only. Step 4b: pairs 0 to 63 at scale 0.5 at the chosen clock, only for sets whose test rows at scale 1 show a wrong output or a failed row. The noise-free pair of the chosen clock is the reference of the spread in the test rows.

`rows\choice_<set>.json`: clock, read end, axes, thresholds and margins, frozen from the tuning rows before any test row of the set was run.

## Held states

`rows\held_01.json`: three slots with one bit level, `bit` in place of `arm`; `Z[read end]` is the third slot only. The same rows in the common layout: `held_second.json`.
