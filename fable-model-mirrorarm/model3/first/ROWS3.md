# Row files of round 3, first code (stage C, part 1)

Written on 24 December 2026 for the recount: how to read every arm row without the driver. This file holds no result.
The row files are JSON files in `model3\first\rows`. No NaN in them; null stands for "not read".

## 1. A row file

| key | what |
|---|---|
| `job` | what all rows of the file share: `set`, `arm` (A85 or A85S), `law`, `friction_ps`, `read` (wall or strip), `read_ends` [38.864, 42.864, 46.864], `slots` (17), `slot` (58.58 units), `Tset` (150 units: start of slot 0), `cells`, `dx_nm`, geometry, `steps_per_half_period`, `dt`, `hold_steps`, `noise_sigma_nm` |
| `rows` | a list; entry i says what row i is (table below) |
| `y_re`, `y_im` | [row][read end][slot]: the output y of the arm row, complex phasor with y(t) = Im( (y_re + i y_im) exp(i w0 t) ), 12 digits. A85: the wall read of plan 2, 1.5, odd part of the two ends, (right - left)/2. A85S: the strip read of plan 3, 1.4, odd part |
| `wall_re`, `wall_im` | A85S only: the wall read of the same run, same layout (not used for any count) |
| `umax`, `hmin` | [row]: largest fluid speed and lowest density of the row over the whole run |
| `lost`, `lost_at` | [row]: whether the row was lost (no positive density or no finite speed), and when (units from the start of the run). y is null for every read period that ends after that time |
| `seconds_on_the_card`, `time` | run time of the whole job; time when the file was written |

An entry of `rows`:

| key | what |
|---|---|
| `tag` | name of the row, for example `G3-85_c0.185_mode1_n2_g5_p`: set, clock, kind, noise scale 2, group 5, arm p. `_nf`: without noise (tuning). `_twin2`: without noise, with the levels of the group of noise scale 2 |
| `set`, `kind` | kind: `tune`, `random`, `mode1`, `mode2` (program modes 1 and 2) |
| `group`, `arm`, `arm_number` | group from 0; name of the arm (a, b, p; a1 ... a7) and its number from 0 |
| `W_over_W0`, `W` | width of the arm over W0; width in um |
| `friction_ps`, `tau`, `clock` | friction time in ps and in units; amplitude of the clock |
| `noise_scale`, `seed` | 0 = without noise (then `seed` is 0); the generator's seed of this row |
| `twin_of_scale` | null for a row with noise; for a row without noise the noise scale of the group whose levels it carries |
| `bits_of_slot`, `levels` | [slot]: the bit, and the level lambda that was set (here always the bit) |
| `form`, `fast`, `lv0`, `lv1`, `gc`, `lc`, `kappa` | the physical input of the row: form of the clock's voltage, electrodes with their amplitude, levels of the S gates at lambda = 0 and 1, contact, exchange |

## 2. How rows make a set

- A **group** is one row for every arm of the set: the rows with the same `kind`, `clock`, `noise_scale`, `twin_of_scale` and
  `group`. Rows stand group by group and arm by arm.
- Z[slot] = sum over the arms of w_i y_i with w_i = `W_over_W0` (here 1).
- Slot 0 is the warm-up and is not counted. Slots 1 to 16 are counted.
- Level of a slot = number of arms of the group with bit 1 in this slot.
- **Tuning rows** (`tune_<set>.json`): the 8 groups without noise (`noise_scale` 0, `twin_of_scale` 1) give axis, thresholds and
  margins by the rule of amendment A2, at each clock and each read end apart. The 8 groups with noise carry the same levels
  and give the spread (v with noise less v of the same group and slot without noise).
- **Test rows**: `random1`, `random2` (random bits, noise scale 1 and 2, 64 groups); G3 also `mode1_1`, `mode1_2`, `mode2_1`,
  `mode2_2` (program mode 1 or 2, noise scale 1 or 2, 32 groups). Every file also holds the same groups without noise
  (twins), which are only used for spread and F of the test rows. Test rows are read with the axis and thresholds of
  the tuning rows at the nominal clock and the read end 42.864.
- Program modes: arm p is the program. The gate is AND of a and b while p = 0, OR while p = 1, read as "level at least 2". A
  first slot after a change is a counted slot whose p differs from the slot before it; slot 0 has the other value of p than
  slot 1, so slot 1 is one of them.
- What the driver froze and when: `cut_<set>.json` (axis, thresholds, margins at every clock and read end, with the hash of the
  tuning file). The recount should not open it before its own thresholds are made.

Set C0 has no row files of its own. Its rows are round 2's: `tune_A85-G-85.json`, `test_A85-G-85_c0.185.json`,
`tune_A40-G-40.json`, `test_A40-G-40_c0.255.json` in `model2\first\rows`, laid out as
`model2\first\ROWS.md` says (`Z_re`, `Z_im` are the output y; the first three read ends).

## 3. Seeds and bits

Seed of a row with noise: 5,000,000,000 + 100,000,000 set + 10,000,000 kind + 1,000,000 clock + 100,000 scale + 100 group + arm, with
set G3-85 1, G3-40 2, G7-85 3, G7-40 4, HS-85 5, HS-40 6; kind tuning 0, random 1, mode 1 2, mode 2 3; clock = place in the set's list
of tuning clocks (0 where there is one); scale 0 for noise scale 1, 1 for 2. Bits: `notes.md`, "Seeds". The files hold
both the seeds and the bits, so neither is needed for a count.

## 4. The files

| file | set | what | rows | clocks | noise scales | seeds | rows lost | SHA-256 |
|---|---|---|---|---|---|---|---|---|
| `rows\mode1_1_G3-40.json` | G3-40 | program mode 1, 32 groups at scale 1, and without noise | 192 | 0.255 | 0, 1 | 5,220,000,000 to 5,220,003,102 | 0 | f03481bb669a189ad3f06f58cd2ad557dfdb2cd9e9dcd1efdf86aa002c20fdb8 |
| `rows\mode1_1_G3-85.json` | G3-85 | program mode 1, 32 groups at scale 1, and without noise | 192 | 0.185 | 0, 1 | 5,120,000,000 to 5,120,003,102 | 0 | 13c3f7d4deadf59bd97904edaa4077cc95fed67df2dd9465807ef1e1adcfcbfa |
| `rows\mode1_2_G3-40.json` | G3-40 | program mode 1, 32 groups at scale 2, and without noise | 192 | 0.255 | 0, 2 | 5,220,100,000 to 5,220,103,102 | 0 | d99b1aeea6f91e2ac3c1b14b1df75dfce83245c8736f9c1872a28b3664e9a223 |
| `rows\mode1_2_G3-85.json` | G3-85 | program mode 1, 32 groups at scale 2, and without noise | 192 | 0.185 | 0, 2 | 5,120,100,000 to 5,120,103,102 | 0 | c4482dc8d75cea4dc5b975e6ec3d7aa7bfbbda4427ac4da1fd8885383c7cde0e |
| `rows\mode2_1_G3-40.json` | G3-40 | program mode 2, 32 groups at scale 1, and without noise | 192 | 0.255 | 0, 1 | 5,230,000,000 to 5,230,003,102 | 0 | b0b5869b105420df44956250a97e499e9bb030c464f08e85d75d6de595ae2b59 |
| `rows\mode2_1_G3-85.json` | G3-85 | program mode 2, 32 groups at scale 1, and without noise | 192 | 0.185 | 0, 1 | 5,130,000,000 to 5,130,003,102 | 0 | eff1fd4dfc9e19045b9e1c49a4d1436880801a58cdcc2711d17de69f8a253b01 |
| `rows\mode2_2_G3-40.json` | G3-40 | program mode 2, 32 groups at scale 2, and without noise | 192 | 0.255 | 0, 2 | 5,230,100,000 to 5,230,103,102 | 0 | a1fc2535cd836bd6a1a47a7be085d292ecb5a446fa3a30f4f692a03c5b5e4fbb |
| `rows\mode2_2_G3-85.json` | G3-85 | program mode 2, 32 groups at scale 2, and without noise | 192 | 0.185 | 0, 2 | 5,130,100,000 to 5,130,103,102 | 0 | ae92e4c22230dc411adb23179723b29fe50c9bd3c3dde090312332741c1e73c8 |
| `rows\random1_G3-40.json` | G3-40 | 64 groups at noise scale 1; the same groups without noise (twin_of_scale 1) | 384 | 0.255 | 0, 1 | 5,210,000,000 to 5,210,006,302 | 0 | a6df98c3fe4857724b575d2e8e7a19b4a524e3d4cf13ea402b35202a89f5a5ad |
| `rows\random1_G3-85.json` | G3-85 | 64 groups at noise scale 1; the same groups without noise (twin_of_scale 1) | 384 | 0.185 | 0, 1 | 5,110,000,000 to 5,110,006,302 | 0 | 1b01f3beb49ca614b612d963219216a232e4c810033be1775a57635db43f3214 |
| `rows\random1_G7-40.json` | G7-40 | 64 groups at noise scale 1; the same groups without noise (twin_of_scale 1) | 896 | 0.255 | 0, 1 | 5,410,000,000 to 5,410,006,306 | 0 | 197f857aec4dc82cecb25094131fa4dc3ce89bcc798bd266d6ecfdd7ae401fe0 |
| `rows\random1_G7-85.json` | G7-85 | 64 groups at noise scale 1; the same groups without noise (twin_of_scale 1) | 896 | 0.185 | 0, 1 | 5,310,000,000 to 5,310,006,306 | 0 | b090550ca84661003f100cbad3d974fed854afffa4f6b26bb0a7a190feedc070 |
| `rows\random1_HS-40.json` | HS-40 | 64 groups at noise scale 1; the same groups without noise (twin_of_scale 1) | 256 | 0.375 | 0, 1 | 5,611,000,000 to 5,611,006,301 | 0 | 18fc1d7b35533c224f314659f3672bdcd5c03636c675e049398d88b696e1b9f7 |
| `rows\random1_HS-85.json` | HS-85 | 64 groups at noise scale 1; the same groups without noise (twin_of_scale 1) | 256 | 0.260 | 0, 1 | 5,511,000,000 to 5,511,006,301 | 0 | badf6568707976ebc9564be6680640a20c836eb30c5f3563f999817f24fd0abb |
| `rows\random2_G3-40.json` | G3-40 | 64 groups at noise scale 2; the same groups without noise (twin_of_scale 2) | 384 | 0.255 | 0, 2 | 5,210,100,000 to 5,210,106,302 | 0 | 867a0546002ec3383dcfffa66c64eb41310ed7380182aa2b297da9784d84addf |
| `rows\random2_G3-85.json` | G3-85 | 64 groups at noise scale 2; the same groups without noise (twin_of_scale 2) | 384 | 0.185 | 0, 2 | 5,110,100,000 to 5,110,106,302 | 0 | fe23b047a29c9efb83faedf611a07bd584b2f2b2b4634e6dc34094d8f363cc10 |
| `rows\random2_G7-40.json` | G7-40 | 64 groups at noise scale 2; the same groups without noise (twin_of_scale 2) | 896 | 0.255 | 0, 2 | 5,410,100,000 to 5,410,106,306 | 0 | fdef56e79fdd63484afef20abbf2ef0aad9765b05e91a0624bad8d5cee40811b |
| `rows\random2_G7-85.json` | G7-85 | 64 groups at noise scale 2; the same groups without noise (twin_of_scale 2) | 896 | 0.185 | 0, 2 | 5,310,100,000 to 5,310,106,306 | 0 | d22c8d9401e5a5b63c54a865cefdb3dc769bbfec6e48b69f4673252c65b0cf17 |
| `rows\random2_HS-40.json` | HS-40 | 64 groups at noise scale 2; the same groups without noise (twin_of_scale 2) | 256 | 0.375 | 0, 2 | 5,611,100,000 to 5,611,106,301 | 0 | 5077bcec73f55f699775f499c136ab60310e9823dd32c8752954ebc0030b7368 |
| `rows\random2_HS-85.json` | HS-85 | 64 groups at noise scale 2; the same groups without noise (twin_of_scale 2) | 256 | 0.260 | 0, 2 | 5,511,100,000 to 5,511,106,301 | 0 | 72b6691dd1184e650ae9755cc34d6511c88024ade42f7ebc0c663a3158e9a14a |
| `rows\tune_G3-40.json` | G3-40 | 8 groups without noise (twin_of_scale 1) and the same 8 groups with noise at scale 1, at every tuning clock | 48 | 0.255 | 0, 1 | 5,200,000,000 to 5,200,000,702 | 0 | b6bad83d0954f8c4ac5a869f5ebe6a98b2ad82bbd53a1c61a015ff9f48331800 |
| `rows\tune_G3-85.json` | G3-85 | 8 groups without noise (twin_of_scale 1) and the same 8 groups with noise at scale 1, at every tuning clock | 48 | 0.185 | 0, 1 | 5,100,000,000 to 5,100,000,702 | 0 | 31bab6f1c7177d743ebf23c19bb46cd7603b247cd2a5f5af377fac58ef8280f9 |
| `rows\tune_G7-40.json` | G7-40 | 8 groups without noise (twin_of_scale 1) and the same 8 groups with noise at scale 1, at every tuning clock | 112 | 0.255 | 0, 1 | 5,400,000,000 to 5,400,000,706 | 0 | 120d70a2a653d8a41a10ac30f8443c442f422b3a9876da0c75db158ccfe8aca6 |
| `rows\tune_G7-85.json` | G7-85 | 8 groups without noise (twin_of_scale 1) and the same 8 groups with noise at scale 1, at every tuning clock | 112 | 0.185 | 0, 1 | 5,300,000,000 to 5,300,000,706 | 0 | ac0136bc0ac171174c42818fd3cf7f8303725ab63d887b87fd6a4a1423a3b299 |
| `rows\tune_HS-40.json` | HS-40 | 8 groups without noise (twin_of_scale 1) and the same 8 groups with noise at scale 1, at every tuning clock | 96 | 0.338, 0.375, 0.380 | 0, 1 | 5,600,000,000 to 5,602,000,701 | 0 | 37209cc3f59644a0fd98b229a11a81be69a819e3d6f0c0de5682b9ede97fab68 |
| `rows\tune_HS-85.json` | HS-85 | 8 groups without noise (twin_of_scale 1) and the same 8 groups with noise at scale 1, at every tuning clock | 96 | 0.236, 0.260, 0.267 | 0, 1 | 5,500,000,000 to 5,502,000,701 | 0 | 306fe4682a83352a11dd09ba207215fb414ae9350035d83fcc75dec662d684b4 |
