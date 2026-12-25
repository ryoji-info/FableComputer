# Row files of round 3, first code, part 2 (analogue unit 2.4, stored state 2.3): continuation of ROWS3.md

Written on 24 December 2026 (18:59:54 JST) for the recount: how to read every arm row of part 2 without the driver. This file holds
no count. The row files are JSON files in `model3\first\c2_rows`; the held rows of the tables
lie one folder higher. No NaN in them; null stands for "not read". `ROWS3.md` describes the files of part 1 (folder `rows`).

## 1. The held rows of the tables

`c2_held_raw.json` and `c2_held_raw_strip.json`: `rows` is a list; one entry is one arm row of three slots, held at one level, without
noise: `friction_ps`, `clock`, `W_over_W0`, `lam` (the level), `y` = the output of the third slot at the three read ends
(38.864, 42.864, 46.864), each as [re, im]; `umax`, `hmin`. The tables of plan 2.4 (P0, P1, theta, M, u) follow from `y[1]`.
`c2_held_x.json`: the same kind of row at lambda = Lambda(x) of the frozen tables (`x` = -1 ... 1) and at lambda = 1/2 (`x` is null); `y` is
the output at 42.864 only, `arm` is A85 or A85S. The row with `x` = 0 gives the measured zero v0 of the corrected cases, the row with
`x` = null that of the uncorrected ones (there x = 0 means lambda = 1/2). This is how the driver reads the plan's words "its noise-free value
with all inputs at x = 0 (measured)".

| file | what | rows | SHA-256 |
|---|---|---|---|
| `c2_held_raw.json` | held levels for the tables, arms A85: 41 levels x 3 widths x 2 friction times | 246 | fcdd5b4fff6d8d144675421ec6ccd510f013432b6c3509174fcaa89636077043 |
| `c2_held_raw_strip.json` | the same for arms A85S: 41 levels x 2 widths x 2 friction times | 164 | 2ae7ae8c9aaa80d8d5da405b577b1c2deb04c93663e54a42f03d19ebfc1e278c |
| `c2_held_x.json` | held rows at lambda = Lambda(x), x = -1, -0.9 ... 1, and at lambda = 1/2 (x is null): the measured zero | 220 | 9064c6328fee0019d05fb3337c9cc11fc6a2a242defbbbfd7161adedd406f4b5 |

## 2. A row file

| key | what |
|---|---|
| `job` | what all rows of the file share: `arm` (A85 or A85S), `law`, `read` (wall or strip), `read_ends` [38.864, 42.864, 46.864], `slots`, `slot` (58.58 units), `Tset` (150 units: start of slot 0), `cells`, `dx_nm`, geometry, `steps_per_half_period`, `dt`, `hold_steps`, `noise_sigma_nm`; in the analogue files also the hashes of the frozen tables and cases, in the loop files `stage` (axis, thresholds, spread that the stage used) and the hash of the cut file |
| `rows` | a list; entry i says what row i is (table below) |
| `y_re`, `y_im` | [row][read end][slot]: the output y of the arm row, y(t) = Im( (y_re + i y_im) exp(i w0 t) ), 12 digits. A85: wall read of plan 2, 1.5, odd part of the two ends. A85S: strip read of plan 3, 1.4, odd part |
| `wall_re`, `wall_im` | A85S only: the wall read of the same run (not used for any count) |
| `umax`, `hmin` | [row]: largest fluid speed and lowest density over the whole run |
| `lost`, `lost_at` | [row]: whether the row was lost, and when (units from the start of the run). y is null for every read period that ends after that time |
| `groups` | loop files only: what the stage saw and did (section 4) |
| `seconds_on_the_card`, `time` | run time of the job; time when the file was written |

An entry of `rows`: `tag` (name), `set`, `kind`, `group`, `arm`, `arm_number`, `W_over_W0`, `W` (um), `friction_ps`, `tau`, `clock`, `noise_scale` (0 = without noise), `seed`,
`levels` ([slot]: the level lambda that was set), `form`, `fast`, `lv0`, `lv1`, `gc`, `lc`, `kappa` (the physical input). Further keys:

| key | files | what |
|---|---|---|
| `x_of_slot` | Q1, Q2, Q3, Q3n, Q3S | [slot]: the analogue input x of this arm (before gain, sign and table) |
| `counted` | the same | [slot]: 1 = this slot is a read that is counted; 0 = warm-up (slot 0) or a slot that only fills up the last group |
| `read_number` | Q2, Q3, Q3n, Q3S | [slot]: running number of the read within its noise scale, null where not counted. Repetition = read_number divided by the number of points of the grid (25, 81 or 121), rounded down; the first 8 reads of a point are the repetitions 0 to 7 |
| `w`, `sign_B`, `variant`, `grid` | the same | weight w, sign of B's weight, corrected or uncorrected, grid |
| `twin_of_scale` | Q1 | null for a row with noise; for a row without noise the noise scale of the row whose inputs it carries |
| `s_stage`, `level_set_by` | loop files | s_stage of the group; "stage" for the register (its level is written slot by slot), "input" for the other arms |

## 3. How rows make a set: the analogue unit

- Q1: every row is one arm. Reads: every slot with `counted` = 1.
- Pairs: the rows A and B with the same `noise_scale` and `group`. Z[slot] = w_A y_A + w_B y_B with w = `W_over_W0`. Reads: every slot with `counted` = 1 (the same in both arms).
- y of the unit = sqrt(w) x_A + `sign_B` sqrt(1-w) x_B.
- Levels: corrected lambda_A = Lambda_A(g_A x_A), lambda_B = Lambda_B(g_B `sign_B` x_B); uncorrected lambda = (x + 1)/2, and (1 - x_B)/2 for a negative weight. Lambda is the monotone cubic (PCHIP) through the 41 points (u_k, lambda_k).
- Between two neighbouring slots of a row (slot 0 included) every arm changes its input.

## 4. How rows make a set: the stored state

- `c2_tune_<set>.json`: groups as in part 1 (rows with the same `noise_scale` and `group`; arms a, b for ACC, a, b, c for SER). The 8 groups without noise give axis, thresholds and margins by the rule of amendment A2 at the read end 42.864; the 8 with noise carry the same levels and give the spread.
- `c2_loop_<set>.json`, `c2_loop96_ACC-*.json`: entry i of `groups` belongs to the rows n i ... n i + n - 1 (n = 2 or 3 arms, in the order a, b(, c)). Row key `group` is i. Keys of an entry: `kind` (toggle, hold, hold_96, words), `noise_scale`, `s_stage`, `number` (group number within its kind), `start` (ACC: a in slot 0), `words` (SER: [word][operand a, b][bit, lowest first]), and per slot: `v` (v that the stage saw, without the stage's number), `stage_number` (what was added: s_stage x spread x `stage_unit_normal`), `decoded_level`, `written_for_next_slot` (null in the last slot).
- ACC: a = register, b = input; rows of 25 slots (toggle: b = Part V's 24 bits in the slots 1 to 24; hold: b = 0) or 97 slots. The stage writes a = 1 if the level is 1, else 0. Slot 0 is not counted; the stage acts from the read of slot 0 on.
- SER: a, b = words in the slots 1 to 8 and 9 to 16; c = register. The stage writes c = 1 if the level is at least 2, else 0; c = 0 in the slots 1 and 9 whatever it decided in the slots 0 and 8. Slot 0: all levels 0, not counted.
- `levels` of the register rows are the levels that were really set.
- Groups with `noise_scale` 0 are loop rows without noise (2 toggle, 2 hold; 8 rows of words).
- `c2_twin*_<set>.json`: arm rows without noise that carry the same levels; look a row up by its `levels`. Used only for spread, F and the mean shift of the loop rows.

## 5. Seeds

Row with noise: 8,000,000,000 + 100,000,000 part + 50,000,000 (if 0.40 ps) + 1,000,000 case + 200,000 scale + 10 group + arm. Part: Q1 1, Q2 2, Q3 3, Q3n 4, Q3S 5, ACC 6, SER 7. Case:
Q2 w0.7p_cor 0, w0.7p_unc 1, w0.7m_cor 2, w0.7m_unc 3, w0.5p_cor 4, w0.5p_unc 5; Q3 w0.7_cor 0, w0.7_unc 1, w0.5_cor 2, w0.5_unc 3; loops: tuning 0, toggle or words with s_stage 0 1, with s_stage 1 2,
hold with s_stage 0 3, with s_stage 1 4, hold of 96 slots 5. Order of the points, bits, words and the stage's numbers: numpy.random.default_rng(the same formula + 1,000,000,000, arm = 0). The files hold
the seeds, inputs, bits and the stage's numbers, so no formula is needed for a count.

## 6. What the recount should not open before its own numbers exist

`c2_cases.json`, `c2_cut_*.json`, `c2_tables*.json` (they can be made from section 1), `c2_analogue.json`, `c2_loops.json`, `c2_reader.json`, `c2_extra.json`, `c2_result3_first.json`, `REPORT_C2.md`.

## 7. The files

| file | set | what | rows | slots | friction (ps) | noise scales | seeds | rows lost | time | SHA-256 |
|---|---|---|---|---|---|---|---|---|---|---|
| `c2_rows\c2_Q1_40.json` | Q1 | one arm, every slot another x; rows at noise scale 1 and 2, and the same rows without noise | 384 | 17 | 0.40 | 0, 1, 2 | 8,150,200,000 to 8,150,400,630 | 0 | 18:51:36 | 4a5ec7f9d3fe2192fd46f58f3dcb92bfcbc4f72428dadb187d289582dc22a2d3 |
| `c2_rows\c2_Q1_85.json` | Q1 | one arm, every slot another x; rows at noise scale 1 and 2, and the same rows without noise | 384 | 17 | 0.85 | 0, 1, 2 | 8,100,200,000 to 8,100,400,630 | 0 | 18:50:49 | e92eb2607f5072ce8b9f4d459cbb6ced714e39de07f97aa464ce69b334b694e2 |
| `c2_rows\c2_Q2_40_w0.5p_cor.json` | Q2 | pairs of arms, grid 11 x 11, case w0.5p_cor | 260 | 17 | 0.40 | 0, 1, 2 | 8,254,200,000 to 8,254,400,601 | 0 | 18:29:24 | efdeb3c088d502df483a689d3b83c6fb56e013ba59bf26bb06700e9fcbee5f95 |
| `c2_rows\c2_Q2_40_w0.5p_unc.json` | Q2 | pairs of arms, grid 11 x 11, case w0.5p_unc | 260 | 17 | 0.40 | 0, 1, 2 | 8,255,200,000 to 8,255,400,601 | 0 | 18:29:56 | 11357063a914c068f9356f4cf619ee06018c584071e42b7dfe3a8fc7eb4bf99d |
| `c2_rows\c2_Q2_40_w0.7m_cor.json` | Q2 | pairs of arms, grid 11 x 11, case w0.7m_cor | 260 | 17 | 0.40 | 0, 1, 2 | 8,252,200,000 to 8,252,400,601 | 0 | 18:28:20 | c8f6eba4d5c7363bac98126e314c1b715fa4898f1241d1a12580335032b084a2 |
| `c2_rows\c2_Q2_40_w0.7m_unc.json` | Q2 | pairs of arms, grid 11 x 11, case w0.7m_unc | 260 | 17 | 0.40 | 0, 1, 2 | 8,253,200,000 to 8,253,400,601 | 0 | 18:28:51 | d36737ed84b231695c22a0e629a48b9269f3bd6a821787ef20df83408d6dcb7c |
| `c2_rows\c2_Q2_40_w0.7p_cor.json` | Q2 | pairs of arms, grid 11 x 11, case w0.7p_cor | 260 | 17 | 0.40 | 0, 1, 2 | 8,250,200,000 to 8,250,400,601 | 0 | 18:27:17 | 155972caa2bcdb47357b789b8cd61620911334a2032bd127d18ea25f7a06c034 |
| `c2_rows\c2_Q2_40_w0.7p_unc.json` | Q2 | pairs of arms, grid 11 x 11, case w0.7p_unc | 260 | 17 | 0.40 | 0, 1, 2 | 8,251,200,000 to 8,251,400,601 | 0 | 18:27:49 | b25b623606fbd392e23a088e75337226112e872e7ead6f2d8ee395f132a60baa |
| `c2_rows\c2_Q2_85_w0.5p_cor.json` | Q2 | pairs of arms, grid 11 x 11, case w0.5p_cor | 260 | 17 | 0.85 | 0, 1, 2 | 8,204,200,000 to 8,204,400,601 | 0 | 18:26:15 | eccd687b436c673951758598a2f428e46b72149568911b2ce689f357803153bb |
| `c2_rows\c2_Q2_85_w0.5p_unc.json` | Q2 | pairs of arms, grid 11 x 11, case w0.5p_unc | 260 | 17 | 0.85 | 0, 1, 2 | 8,205,200,000 to 8,205,400,601 | 0 | 18:26:46 | 55c2dbe5fd074042fa6a1c7cf149338382e7454147b410ba1090a6638d6a75c7 |
| `c2_rows\c2_Q2_85_w0.7m_cor.json` | Q2 | pairs of arms, grid 11 x 11, case w0.7m_cor | 260 | 17 | 0.85 | 0, 1, 2 | 8,202,200,000 to 8,202,400,601 | 0 | 18:25:13 | 5ab7529c43935b89e6eb252e7edf09e7fb924f7d18cdcb321d316df9abee98ac |
| `c2_rows\c2_Q2_85_w0.7m_unc.json` | Q2 | pairs of arms, grid 11 x 11, case w0.7m_unc | 260 | 17 | 0.85 | 0, 1, 2 | 8,203,200,000 to 8,203,400,601 | 0 | 18:25:44 | afee0f45f91b6372849f1962554272d8c3b4cfe3c1bc85b2a4a6bb56c422aa70 |
| `c2_rows\c2_Q2_85_w0.7p_cor.json` | Q2 | pairs of arms, grid 11 x 11, case w0.7p_cor | 260 | 17 | 0.85 | 0, 1, 2 | 8,200,200,000 to 8,200,400,601 | 0 | 18:24:10 | 57866a2683a1c9645023c5a1647dbac5679eedbcf91a30221b76bc306cd80f7a |
| `c2_rows\c2_Q2_85_w0.7p_unc.json` | Q2 | pairs of arms, grid 11 x 11, case w0.7p_unc | 260 | 17 | 0.85 | 0, 1, 2 | 8,201,200,000 to 8,201,400,601 | 0 | 18:24:41 | ab23dad9aa4a87ed7974c5be67fc1b4af8a142e037825021f81e608b6e663f19 |
| `c2_rows\c2_Q3S_40_w0.7_cor.json` | Q3S | pairs of strip-read arms A85S, grid 5 x 5, case w0.7_cor | 156 | 17 | 0.40 | 0, 1, 2 | 8,550,200,000 to 8,550,400,121 | 0 | 18:52:52 | f3367f91c8c5eb9a4f5eee77884fd25c975f944644def342f0f26aff2e380652 |
| `c2_rows\c2_Q3S_85_w0.7_cor.json` | Q3S | pairs of strip-read arms A85S, grid 5 x 5, case w0.7_cor | 156 | 17 | 0.85 | 0, 1, 2 | 8,500,200,000 to 8,500,400,121 | 0 | 18:52:29 | 61e018e142e7fb3e0b4320ea585ad208f3754512a87fe8aaf058a4fc6a52cb19 |
| `c2_rows\c2_Q3_40_w0.5_cor.json` | Q3 | pairs of arms, grid 5 x 5, case w0.5_cor | 156 | 17 | 0.40 | 0, 1, 2 | 8,352,200,000 to 8,352,400,121 | 0 | 18:23:14 | aa7eedb53a969583dc7ecfc43bbf29bb3ba4e19e85990306cfc51bd868fb3ddb |
| `c2_rows\c2_Q3_40_w0.5_unc.json` | Q3 | pairs of arms, grid 5 x 5, case w0.5_unc | 156 | 17 | 0.40 | 0, 1, 2 | 8,353,200,000 to 8,353,400,121 | 0 | 18:23:34 | a92118ed3d6c267565dd611360c9bb8687ea2353f583190a727ceef9784bdbfd |
| `c2_rows\c2_Q3_40_w0.7_cor.json` | Q3 | pairs of arms, grid 5 x 5, case w0.7_cor | 156 | 17 | 0.40 | 0, 1, 2 | 8,350,200,000 to 8,350,400,121 | 0 | 18:22:33 | bcff2d5e3f9e0a4205938a0a322137841bd4b2fc4859fc82a43707c10ca449cd |
| `c2_rows\c2_Q3_40_w0.7_unc.json` | Q3 | pairs of arms, grid 5 x 5, case w0.7_unc | 156 | 17 | 0.40 | 0, 1, 2 | 8,351,200,000 to 8,351,400,121 | 0 | 18:22:54 | b37e3ea90c60fefc7a7bc21858b73258a1d5aab14885ac56fe12fd3933ed02fd |
| `c2_rows\c2_Q3_85_w0.5_cor.json` | Q3 | pairs of arms, grid 5 x 5, case w0.5_cor | 156 | 17 | 0.85 | 0, 1, 2 | 8,302,200,000 to 8,302,400,121 | 0 | 18:02:17 | f558105d7130b2bb9c60ef89ccd199a7725f4f56a0060b9ab2c4d396ad5c4c4a |
| `c2_rows\c2_Q3_85_w0.5_unc.json` | Q3 | pairs of arms, grid 5 x 5, case w0.5_unc | 156 | 17 | 0.85 | 0, 1, 2 | 8,303,200,000 to 8,303,400,121 | 0 | 18:02:37 | 58249c364cd69efd9e1e94bef354cfcc17b37c955e1b44633e3ec3e150c02ba9 |
| `c2_rows\c2_Q3_85_w0.7_cor.json` | Q3 | pairs of arms, grid 5 x 5, case w0.7_cor | 156 | 17 | 0.85 | 0, 1, 2 | 8,300,200,000 to 8,300,400,121 | 0 | 18:01:37 | aa7ef00f418798e18c07eca96e2fcc456a3b036c1028a9f772b918419b85eb1c |
| `c2_rows\c2_Q3_85_w0.7_unc.json` | Q3 | pairs of arms, grid 5 x 5, case w0.7_unc | 156 | 17 | 0.85 | 0, 1, 2 | 8,301,200,000 to 8,301,400,121 | 0 | 18:01:57 | 1184867e4b42e5ee94fab34d71937a5dca971e1dd89295da257f5cca71e37076 |
| `c2_rows\c2_Q3n_40_w0.7_cor.json` | Q3n | pairs of arms, grid 9 x 9, case w0.7_cor | 54 | 17 | 0.40 | 0, 1 | 8,450,200,000 to 8,450,200,201 | 0 | 18:52:01 | e9f14d79c3842c30195e98c2c3527bdc75049604b9fd817f8386dd75c4a9a09e |
| `c2_rows\c2_Q3n_85_w0.7_cor.json` | Q3n | pairs of arms, grid 9 x 9, case w0.7_cor | 54 | 17 | 0.85 | 0, 1 | 8,400,200,000 to 8,400,200,201 | 0 | 18:51:52 | 20154eac830f2a0e0d81588f583971f7edf0c3145b6651b44258cd99e3ea63d3 |
| `c2_rows\c2_loop96_ACC-40.json` | ACC-40 | loop rows of 97 slots (hold) | 16 | 97 | 0.40 | 1, 2 | 8,655,200,000 to 8,655,400,031 | 0 | 18:31:51 | 4f3f882f5e2c3f83d7519ad86f7b99fbfb136125ebd59f7c39d3dce74d00dda6 |
| `c2_rows\c2_loop96_ACC-85.json` | ACC-85 | loop rows of 97 slots (hold) | 16 | 97 | 0.85 | 1, 2 | 8,605,200,000 to 8,605,400,031 | 0 | 18:04:29 | b73f167e12d6845211bd12915cfe7aa0d647c6b55d58a84c71d4685f05763a22 |
| `c2_rows\c2_loop_ACC-40.json` | ACC-40 | loop rows (the stage writes the register) | 392 | 25 | 0.40 | 0, 1, 2 | 8,651,200,000 to 8,654,400,151 | 0 | 18:31:27 | 08e477aa1c637c5ec8e8f1272184931bc6504ba7b2917497239eba196aa622d5 |
| `c2_rows\c2_loop_ACC-85.json` | ACC-85 | loop rows (the stage writes the register) | 392 | 25 | 0.85 | 0, 1, 2 | 8,601,200,000 to 8,604,400,151 | 0 | 18:04:05 | 31ff31e153114fd32dbe0db322afe5e5bfaffd6fd1582beb334d3c7b0d7f21c7 |
| `c2_rows\c2_loop_SER-40.json` | SER-40 | loop rows (the stage writes the register) | 792 | 17 | 0.40 | 0, 1, 2 | 8,751,200,000 to 8,752,400,632 | 0 | 18:48:38 | 033059ceff51b048e7418d0274eb8807953f6b5d0ed68c10c91d9cac10076718 |
| `c2_rows\c2_loop_SER-85.json` | SER-85 | loop rows (the stage writes the register) | 792 | 17 | 0.85 | 0, 1, 2 | 8,701,200,000 to 8,702,400,632 | 0 | 18:06:48 | dd1190c89e3de99152495b18efe891922f1ff2bfefc34387a79714cb7902732b |
| `c2_rows\c2_tune_ACC-40.json` | ACC-40 | tuning rows: 8 groups without noise and the same 8 at noise scale 1, random bits, no loop | 32 | 17 | 0.40 | 0, 1 | 8,650,200,000 to 8,650,200,071 | 0 | 18:30:07 | b4252d5450ef4fcc287082943a996efcf8786631fbc4801ff6d10c0f71e54142 |
| `c2_rows\c2_tune_ACC-85.json` | ACC-85 | tuning rows: 8 groups without noise and the same 8 at noise scale 1, random bits, no loop | 32 | 17 | 0.85 | 0, 1 | 8,600,200,000 to 8,600,200,071 | 0 | 18:02:47 | 9fa88ee9314a22aedc4b7076e72fbaaf954f7dd0f5db4804d17763fedc0d723d |
| `c2_rows\c2_tune_SER-40.json` | SER-40 | tuning rows: 8 groups without noise and the same 8 at noise scale 1, random bits, no loop | 48 | 17 | 0.40 | 0, 1 | 8,750,200,000 to 8,750,200,072 | 0 | 18:46:57 | 0c3d483db84f819ab172899b54978d61206780afac59621cb618a98fb887bb23 |
| `c2_rows\c2_tune_SER-85.json` | SER-85 | tuning rows: 8 groups without noise and the same 8 at noise scale 1, random bits, no loop | 48 | 17 | 0.85 | 0, 1 | 8,700,200,000 to 8,700,200,072 | 0 | 18:05:08 | 072ff6ded6e175f18d0ff779d3dc601c0179adbe2b739321ca8d04a724ec9127 |
| `c2_rows\c2_twin96_ACC-40.json` | ACC-40 | the same for the rows of 97 slots | 2 | 97 | 0.40 | 0 | none | 0 | 18:32:18 | 1555b6b9acc1a9d58436a4d2c94c3921d008202bdef077f4b8c95a892b2f5a38 |
| `c2_rows\c2_twin96_ACC-85.json` | ACC-85 | the same for the rows of 97 slots | 2 | 97 | 0.85 | 0 | none | 0 | 18:04:55 | 9dee2feeba158a2fbfd105ecb9a62b2a5d03d0a3afe79bbbc63a9c7c47699a5a |
| `c2_rows\c2_twin_ACC-40.json` | ACC-40 | every different row of levels of the loop file once, without noise and without the loop | 5 | 25 | 0.40 | 0 | none | 0 | 18:31:58 | 3811756809e23006991200ae4ff5f24b486df1fd8ca0ee36657ed74d9de1158c |
| `c2_rows\c2_twin_ACC-85.json` | ACC-85 | every different row of levels of the loop file once, without noise and without the loop | 5 | 25 | 0.85 | 0 | none | 0 | 18:04:35 | be6a5bf22ff49f8d4d5238e287f901804ce70c9bff26b5d95f8be255e34631ab |
| `c2_rows\c2_twin_SER-40.json` | SER-40 | every different row of levels of the loop file once, without noise and without the loop | 749 | 17 | 0.40 | 0 | none | 0 | 18:49:57 | e52b2a9856098bdb93530caabab71fe83225e75f75a7c30867cb307669904057 |
| `c2_rows\c2_twin_SER-85.json` | SER-85 | every different row of levels of the loop file once, without noise and without the loop | 758 | 17 | 0.85 | 0 | none | 0 | 18:08:06 | fee3def1e7c5727160ba8834dc6eab859039751d562a0e04fc4d61b28ecb3762 |
