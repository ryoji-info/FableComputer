# Where the arm rows of round 3 are, second code, and how a row file is laid out

Written so that every count can be made again from these files alone, without any program of this folder. Sets of this
part: C0 (round 2's rows), G3-85, G3-40, G7-85, G7-40, HS-85, HS-40. What a set is and how it is read: `..\PLAN3.md`,
sections 1.1, 2.0 to 2.2, with its amendments A1 to A3.

## 1. The files

All files of the sets are in `rows\`. A file holds arm rows of ONE set and one kind (tuning or test); a kind may be
spread over several files with running numbers.

| files | what |
|---|---|
| `rows\tune_<set>_NN.json` | tuning rows of the set: 8 groups without noise (`noise_scale` 0) and the same 8 groups with noise (`noise_scale` 1); for HS-85 and HS-40 at the three tuning clocks |
| `rows\test_<set>_NN.json` | test rows of the set at the nominal clock, noise scales 1 and 2 |
| `rows\ref_NN.json` | 32 reference rows without noise (set "ref"). NOT part of any set and used in no count; only the spread and the F of the TEST rows use them (section 5) |
| `rows\choice_<set>.json` | no rows: axis, thresholds, margins, spread and F, written before the first test row of the set was run. They hold results: a blind recount opens them only after its own count |
| `raw\*` | rows of the tests TC2 to TC5; not part of any set |

C0 has no file here. Its rows are round 2's: `..\..\model2\second\rows\`, laid out as `..\..\model2\second\ROWS.md`
says (set A85-G-85 at the clock 0.185 and set A40-G-40 at the clock 0.255, tuning and test rows).

## 2. Layout of a row file

A JSON object. Head: `code`, `made_by`, `module`, `finished` (time), `read_ends` = [38.864, 42.864, 46.864], `slot`
(length of a slot in program units), `runs` (facts of the batches on the card: cells, time step, steps, seconds), and

    rows = [ {row}, {row}, ... ]

One row = one ARM over 17 slots (0 ... 16; slot 0 is not counted, 16 are). Keys of a row:

| key | what |
|---|---|
| `set`, `kind` | "G3-85" ...; "tune", "random", "program_mode_1", "program_mode_2" (or "reference") |
| `group` | number of the group. A group is one row for every arm of the set; the rows of a group are added in the read |
| `arm`, `arm_index` | name of the arm (G3: a, b, p; G7: a ... g; HS: a, b) and its number from 0 |
| `arm_type` | "A85", or "A85S" (strip read, shortened clock profile) |
| `W_over_W0`, `g_c` | width of the arm over W0 = 0.686 um; conductance of its contact. 1 and 0.5279 in all sets of this part |
| `friction_ps`, `clock` | friction time; clock amplitude |
| `noise_scale` | 0 (no noise), 1 or 2 |
| `seed` | seed of the noise of this arm row; null without noise |
| `bits` | the arm's bit in every slot |
| `bit_seed` | seed from which the bits were drawn (`notes.md`). A noise-free tuning row and the noisy tuning row of the same group, arm and clock have the same bits |
| `lam` | the level lambda in every slot (0 = bit 0, 1 = bit 1; equal to `bits` in all sets of this part) |
| `y` | **the output**: `y[slot][read end]` = [real part, imaginary part], read ends in the order of `read_ends`; index 1 is 42.864, the read end that decides. For A85S it is the strip read |
| `y_right`, `y_left` | the two ends apart; `y` = (`y_right` - `y_left`) / 2 |
| `y_wall` | only A85S: the odd part of the wall read of plan 2, section 1.5, for comparison; not used in any count |
| `umax`, `density_min` | largest fluid speed and lowest density of the row, over all cells and steps |
| `umax_slots`, `density_min_slots` | the same per slot |
| `umax_at`, `density_min_at` | only A85S: place (nm from the middle of the arm), time, slot and level at that moment |
| `lost`, `lost_at` | whether the row was lost, and when (program units from the start of slot 0); null if not lost |

`y` of a slot that was not read before a loss is [null, null] or must not be used: a slot counts only if its read end,
slot number x 58.581193853837874 + read end, lies before `lost_at` of every arm of the group.

## 3. A row is named by

(`set`, `kind`, `noise_scale`, `clock`, `group`, `arm`). Every name occurs once. Numbers of arm rows:

| set | arms | tuning rows | test rows |
|---|---|---|---|
| G3-85, G3-40 | a, b, p | 8 groups x 3 arms x 2 (without, with noise) = 48 | per noise scale: random 64, program mode 1 32, program mode 2 32 groups; x 3 arms x 2 scales = 768 |
| G7-85, G7-40 | a ... g | 8 x 7 x 2 = 112 | 64 x 7 x 2 = 896 |
| HS-85, HS-40 | a, b | 8 x 2 x 2 x 3 clocks = 96 | 64 x 2 x 2 = 256 |

## 4. How a set is read (short; the plan decides)

    Z[k] = sum over the arms of the group of y[k][1]            (all weights W/W0 are 1)
    v[k] = Re( Z[k] exp(-i theta) )
    decoded level = number of thresholds c_j below v[k];  true level = number of arms at bit 1 in slot k

`theta` (scan in steps of 0.5 degrees from 0) and c_j from the noise-free tuning rows at the clock, by the rule of A2.
Spread: root mean square of v (noisy tuning row) - v (noise-free tuning row of the same group) over the 128 counted
slots; F_j = m_j / spread.

## 5. The reference rows (`rows\ref_*.json`)

An addition of this code. For the arm type, friction time and nominal clock of each set 8 noise-free rows of one arm
with the bits D[(k + s) mod 8], D = 0 0 0 1 0 1 1 1, s = `group` = 0 ... 7. In every slot k all 8 combinations of the
bit and of the two bits before it occur once, so they give the noise-free output of an arm for every slot number and
every history of three bits. The spread of TEST rows is the root mean square of v - (sum of these outputs, projected).
The count of wrong outputs does not use them.
