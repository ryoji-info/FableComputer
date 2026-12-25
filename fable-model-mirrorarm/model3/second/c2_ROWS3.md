# Where the arm rows of round 3 are, second code: continuation of `ROWS3.md` for part 2 (PLAN3.md, 2.4 and 2.3)

Written so that every count can be made again from these files alone, without any program of this folder. The layout of a row file is that of
`ROWS3.md`, section 2 (one row = one ARM; `y[slot][read end]` = [real, imaginary part]; read ends 38.864, 42.864, 46.864; **index 1 = 42.864 decides**;
slot length 58.581193853837874 program units; a slot counts only if slot number x slot length + read end lies before `lost_at` of every arm of its
group). Only what is new is said here. All files of part 2 have names that start with `c2_`.

## 1. The files

| files | what |
|---|---|
| `rows\c2_table_A85_NN.json`, `rows\c2_table_A85S_NN.json` | held rows for the tables Lambda(x): 41 levels lambda = 0, 0.025 ... 1, 3 slots, no noise. The table takes `y[2][1]` (third slot). A85: widths 1.0, 1.2088, 0.7912; A85S: 1.2088, 0.7912; both friction times |
| `rows\c2_zero_NN.json` | held rows with all inputs at x = 0, 17 slots, no noise; `variant` "corrected" (lambda = Lambda_i(0)) or "uncorrected" (lambda = 1/2). v0 takes `y[2][1]` |
| `rows\c2_Q1-85_NN.json`, `rows\c2_Q1-40_NN.json` | Q1: one standard arm; noise scales 1 (groups 0 to 127) and 2 (0 to 63); also 8 rows without noise (an addition: the x of the rows 0 to 7 of scale 1) |
| `rows\c2_Q2-85_NN.json`, `rows\c2_Q2-40_NN.json` | Q2: grid of 11 x 11 points |
| `rows\c2_Q3-85_NN.json`, `rows\c2_Q3-40_NN.json` | Q3: grid of 5 x 5 points |
| `rows\c2_Q3G-85_NN.json`, `rows\c2_Q3G-40_NN.json` | Q3, grid of 9 x 9 points, w = 0.7, corrected |
| `rows\c2_Q3S-85_NN.json`, `rows\c2_Q3S-40_NN.json` | Q3 on arms A85S (strip read; `y` is the strip read), w = 0.7, corrected |
| `rows\c2_tune_<set>_NN.json` | tuning rows of ACC-85, ACC-40, SER-85, SER-40: 8 groups without noise and the same 8 with noise at scale 1, 17 slots, no loop (as `rows\tune_<set>` of part 1) |
| `rows\c2_ACC-85_NN.json` ... `rows\c2_SER-40_NN.json` | loop rows of the counts; the file of the hold of 96 slots also holds 2 groups without noise (`noise_scale` 0) |
| `rows\c2_loop_<set>_NN.json`, `rows\c2_plain_<set>_NN.json` | test of the loop without noise: loop rows (`kind` "toggle", "hold", "words"), and the same rows without the loop with the ideal bits given beforehand (`kind` "plain_...") |
| `rows\c2_replay_<set>_NN.json` | test: loop rows with noise run again as plain rows with the levels that the stage wrote (`kind` "replay_...") |
| `rows\c2_choice_<set>.json` | no rows: axis, thresholds, margins, spread, F of ACC and SER, written before the first loop row. They hold results: a blind recount opens them only after its own count |
| `c2_tables.json`, `c2_tables_A85S.json` | the frozen tables Lambda(x) (they are input of the rows, not a result of them) |
| `c2_cases.json` | theta, G, v_unit, g, v0, T and thresholds of every case, fixed before any row of a grid was run. A recount can derive all of them from the tables and from `c2_zero` |

## 2. Keys of an arm row of the analogue sets

| key | what |
|---|---|
| `set` | "Q1-85", "Q2-85", "Q3-85", "Q3G-85", "Q3S-85" and the same with "-40"; `kind` is "analogue" |
| `case_index`, `w`, `sign_B`, `variant` | number of the case; weight w; sign of the weight of B; "corrected" or "uncorrected" (Q1 has no `w` and `sign_B`) |
| `noise_scale`, `group`, `arm`, `arm_index` | group = one row of arm A (index 0) and one of arm B (index 1); Q1 has the arm A only |
| `W_over_W0` | width of the arm = its weight in the read |
| `x` | the arm's OWN input per slot (x_A or x_B; for `sign_B` = -1 it is x_B itself, and the level stands for -x_B) |
| `lam` | the level that was set: corrected Lambda_i(g_i s_i x), uncorrected (s_i x + 1)/2, s_i = 1 for A and `sign_B` for B |
| `counted` | which slots count (17 values). Slot 0 never counts; free slots at the end of the last row of a case do not count |
| `read_no` | number of the read of this point, from 0 (= number of the pass; -1 in slot 0). "The first 8 reads per point" are those with `read_no` below 8 |

How a slot is read: Z = W_A y_A + W_B y_B (index 1), v = Re(Z exp(-i theta)) - v0; symbol 0, 1, 2 for v below -T v_unit, between, above +T v_unit.
y = sqrt(w) x_A + `sign_B` sqrt(1-w) x_B.

An arm row is named by (`set`, `case_index`, `variant`, `noise_scale`, `group`, `arm`); every name occurs once.

| set | arm rows without noise | at scale 1 | at scale 2 |
|---|---|---|---|
| Q3-85, Q3-40: each of the 4 cases (w = 0.7, 0.5; corrected, uncorrected) | 2 groups x 2 arms = 4 (25 reads) | 63 x 2 = 126 (1,000 reads) | 13 x 2 = 26 (200 reads) |
| Q3S-85, Q3S-40: one case | 4 | 126 | 26 |
| Q3G-85, Q3G-40: one case | 6 x 2 = 12 (81 reads) | 21 x 2 = 42 (324 reads) | - |
| Q2-85, Q2-40: each of the 6 cases | 8 x 2 = 16 (121 reads) | 61 x 2 = 122 (968 reads) | 122 (968 reads) |
| Q1-85, Q1-40 | 8 (128 reads; addition) | 128 (2,048 reads) | 64 (1,024 reads) |

## 3. Keys of an arm row of the sets with stored state

| key | what |
|---|---|
| `set`, `kind` | "ACC-85" ...; "tune", "toggle", "hold", "hold_96" (ACC), "words" (SER); tests: "plain_...", "replay_..." |
| `noise_scale`, `s_stage`, `group`, `arm` | s_stage 0 or 1 (null in tuning rows); arms a, b (ACC), a, b, c (SER) |
| `lam`, `bits` | the levels that the arm really had in every slot (for the arm that the stage writes: slot 0 as given, then the levels written) |
| `ideal_bits` | the ideal course of this arm: a[k+1] = a[k] XOR b[k] from the start value; the carries of the exact addition |
| `start_a` | ACC: start value of a (1 in even groups, 0 in odd ones) |
| `stage_v` | v of the set in every slot: Re( (sum of the arms' y[k][1]) exp(-i theta) ). The same list stands in every arm row of the group, as do the next three |
| `stage_random` | the number that the stage added to v (0 for s_stage = 0) |
| `stage_level` | the level that the stage decided: number of thresholds below `stage_v` + `stage_random` |
| `stage_written` | the level written for slot k+1 into a (ACC: 1 if the level is 1) or into c (SER: 1 if the level is at least 2; 0 after the slots 0 and 8); null in the last slot |
| `stage_seed` | the stage's numbers are numpy's default_rng([stage_seed, 5]).standard_normal(number of slots) x s_stage x spread; null for s_stage = 0 |

ACC rows have 25 slots (0 not counted, 1 to 24 counted), the hold of 96 slots 97 slots (1 to 96 counted). SER rows have 17 slots: slot 0 a = b = c = 0,
word 1 in the slots 1 to 8, word 2 in 9 to 16, lowest bit first.

| set | tuning | loop rows per noise scale and s_stage | hold of 96 slots | tests |
|---|---|---|---|---|
| ACC-85, ACC-40 | 8 groups x 2 arms x 2 = 32 | 32 toggle groups + 16 hold groups, x 2 arms = 96 | 4 groups x 2 arms per noise scale (s_stage 1), and 2 groups without noise | loop and plain: 4 groups x 2 arms each |
| SER-85, SER-40 | 8 x 3 x 2 = 48 | 64 groups x 3 arms = 192 | - | loop and plain: 4 groups x 3 arms each |

An arm row is named by (`set`, `kind`, `noise_scale`, `s_stage`, `group`, `arm`).

## 4. The files as they stand at the end

Added by the subagent that took the folder over at 17:46 (24 December 2026); sections 1 to 3 are as the earlier subagent of part 2 wrote them. All rows of the
plan are stored, no row was lost, no file was written twice. The list was made by `scratch\c2_rows_list.py`. The rows of the kinds `toggle`, `hold`, `hold_96` and `words` with `noise_scale` 0
(files `c2_loop_*` and the files with the hold of 96 slots) are tests without noise and are not part of the counts with noise. The rows of Q1 with `noise_scale` 0 are an addition.

The widths 1.2088 and 0.7912 are the plan's rounded numbers (its rule gives 1.20871 and 0.79129); the weights of the read are the widths that stand in `W_over_W0`.

| file | arm rows | slots | what (kind or case, noise scale, s_stage: arm rows) | finished | SHA-256 |
|---|---|---|---|---|---|
| `rows\c2_ACC-40_01.json` | 96 | 25 | toggle, scale 1, s_stage 0: 64; hold, scale 1, s_stage 0: 32 | 19:12:32 | `3581e8f19fd2bd4e122900609914ffe5bd9ebe29c2d113e7902f5e0140ce449d` |
| `rows\c2_ACC-40_02.json` | 96 | 25 | toggle, scale 1, s_stage 1: 64; hold, scale 1, s_stage 1: 32 | 19:14:10 | `7770cded4796573d9be196f6181f92ae053435371217459f2cfe30747e64225f` |
| `rows\c2_ACC-40_03.json` | 96 | 25 | toggle, scale 2, s_stage 0: 64; hold, scale 2, s_stage 0: 32 | 19:15:49 | `c9b8e481090f1e0cc8000d80556b003809ed9e60a47eb944d8c522827541b82e` |
| `rows\c2_ACC-40_04.json` | 96 | 25 | toggle, scale 2, s_stage 1: 64; hold, scale 2, s_stage 1: 32 | 19:17:27 | `bc02639a2a17de9d83181d5821cb5942a1ffac7e72e65de60af67a1491d5f889` |
| `rows\c2_ACC-40_05.json` | 20 | 97 | hold_96, scale 0, s_stage 0: 4; hold_96, scale 1, s_stage 1: 8; hold_96, scale 2, s_stage 1: 8 | 19:19:36 | `f48fc4cfbc15af2f79d2ac33168d3e77c85aea9009c082b0ae6e2c0cfef59a39` |
| `rows\c2_ACC-85_01.json` | 96 | 25 | toggle, scale 1, s_stage 0: 64; hold, scale 1, s_stage 0: 32 | 12:49:47 | `3d1f79e0f55cfe08bd5c389d8744e43ac413568ef8288f012439be6b14b0118f` |
| `rows\c2_ACC-85_02.json` | 96 | 25 | toggle, scale 1, s_stage 1: 64; hold, scale 1, s_stage 1: 32 | 12:51:25 | `cc14612475d6aac2571211daa6223ed0a762a1ccca9239a3651004aaf97a8a60` |
| `rows\c2_ACC-85_03.json` | 96 | 25 | toggle, scale 2, s_stage 0: 64; hold, scale 2, s_stage 0: 32 | 17:50:23 | `f252d5ab22769b2654ae595800749fe6a3a952149ba169feb626d5d631add52c` |
| `rows\c2_ACC-85_04.json` | 96 | 25 | toggle, scale 2, s_stage 1: 64; hold, scale 2, s_stage 1: 32 | 17:52:02 | `0871f10381f44fec911a9d0ec927742bab0abf7538c16747aaf218100128c180` |
| `rows\c2_ACC-85_05.json` | 20 | 97 | hold_96, scale 0, s_stage 0: 4; hold_96, scale 1, s_stage 1: 8; hold_96, scale 2, s_stage 1: 8 | 17:54:12 | `d226f0d88036f4c0c43f6dbbf7213d52f9042986401f969856ccec728dd0a047` |
| `rows\c2_Q1-40_01.json` | 200 | 17 | one arm, scale 0: 8; one arm, scale 1: 128; one arm, scale 2: 64 | 19:33:30 | `b564196f0ca2ab53795ee09e3c942c0d5d01ac07c42592794c35a5e973257152` |
| `rows\c2_Q1-85_01.json` | 200 | 17 | one arm, scale 0: 8; one arm, scale 1: 128; one arm, scale 2: 64 | 19:31:18 | `64ae5c597b6b63ac4f337be2f4596f6a1fa7ae89d1a6bd931ff8eb90e8d4c7b4` |
| `rows\c2_Q2-40_01.json` | 272 | 17 | w = 0.7, sign_B +1, corrected, scale 0: 16; w = 0.7, sign_B +1, corrected, scale 1: 122; w = 0.7, sign_B +1, corrected, scale 2: 122; w = 0.7, sign_B -1, corrected, scale 0: 12 | 18:55:59 | `65823c522cd93adf8652a2dc92525ab5087072beb722d5ec47e3b7805f4971d8` |
| `rows\c2_Q2-40_02.json` | 272 | 17 | w = 0.7, sign_B -1, corrected, scale 0: 4; w = 0.7, sign_B -1, corrected, scale 1: 122; w = 0.7, sign_B -1, corrected, scale 2: 122; w = 0.5, sign_B +1, corrected, scale 0: 16; w = 0.5, sign_B +1, corrected, scale 1: 8 | 18:58:58 | `91998505d396c6f3a5c06f84f8d9b4773f02bbca307596856147cb19b4b2a1eb` |
| `rows\c2_Q2-40_03.json` | 272 | 17 | w = 0.5, sign_B +1, corrected, scale 1: 114; w = 0.5, sign_B +1, corrected, scale 2: 122; w = 0.7, sign_B +1, uncorrected, scale 0: 16; w = 0.7, sign_B +1, uncorrected, scale 1: 20 | 19:01:57 | `300e9d3f22e62e009ff79f461b6985dd526e175ff4916c391e069e664e89c1a0` |
| `rows\c2_Q2-40_04.json` | 272 | 17 | w = 0.7, sign_B +1, uncorrected, scale 1: 102; w = 0.7, sign_B +1, uncorrected, scale 2: 122; w = 0.7, sign_B -1, uncorrected, scale 0: 16; w = 0.7, sign_B -1, uncorrected, scale 1: 32 | 19:04:56 | `b3f94313b56a88bf13ab21583b3b9e6c490874f17f76e5767ef3d5afccdaa4b9` |
| `rows\c2_Q2-40_05.json` | 272 | 17 | w = 0.7, sign_B -1, uncorrected, scale 1: 90; w = 0.7, sign_B -1, uncorrected, scale 2: 122; w = 0.5, sign_B +1, uncorrected, scale 0: 16; w = 0.5, sign_B +1, uncorrected, scale 1: 44 | 19:08:36 | `6cdac3a9fa9713dd3b936d29d17390874a505848cc72d48d6e48ab91cca2c82d` |
| `rows\c2_Q2-40_06.json` | 200 | 17 | w = 0.5, sign_B +1, uncorrected, scale 1: 78; w = 0.5, sign_B +1, uncorrected, scale 2: 122 | 19:10:51 | `35c1999fc30c0e1b658480e36719bdf093f534aecb32c046fd88dbf83a553a62` |
| `rows\c2_Q2-85_01.json` | 272 | 17 | w = 0.7, sign_B +1, corrected, scale 0: 16; w = 0.7, sign_B +1, corrected, scale 1: 122; w = 0.7, sign_B +1, corrected, scale 2: 122; w = 0.7, sign_B -1, corrected, scale 0: 12 | 18:22:03 | `20babb32010e3dfcb27d1f140b14070ee7d927bbf08d648f01dae0d55a532d65` |
| `rows\c2_Q2-85_02.json` | 272 | 17 | w = 0.7, sign_B -1, corrected, scale 0: 4; w = 0.7, sign_B -1, corrected, scale 1: 122; w = 0.7, sign_B -1, corrected, scale 2: 122; w = 0.5, sign_B +1, corrected, scale 0: 16; w = 0.5, sign_B +1, corrected, scale 1: 8 | 18:35:25 | `7499c590f7401d47635181bde7600a8e5c5a5b8e21da98f66a6aed9a6b39e83c` |
| `rows\c2_Q2-85_03.json` | 272 | 17 | w = 0.5, sign_B +1, corrected, scale 1: 114; w = 0.5, sign_B +1, corrected, scale 2: 122; w = 0.7, sign_B +1, uncorrected, scale 0: 16; w = 0.7, sign_B +1, uncorrected, scale 1: 20 | 18:38:24 | `5b2501867af30721799a700ad6a7afd13b94e468067a18a3ceb2013e3b894476` |
| `rows\c2_Q2-85_04.json` | 272 | 17 | w = 0.7, sign_B +1, uncorrected, scale 1: 102; w = 0.7, sign_B +1, uncorrected, scale 2: 122; w = 0.7, sign_B -1, uncorrected, scale 0: 16; w = 0.7, sign_B -1, uncorrected, scale 1: 32 | 18:41:22 | `b53b302143f004019872e41f7139155a77839d917a013958c749df545baea3bb` |
| `rows\c2_Q2-85_05.json` | 272 | 17 | w = 0.7, sign_B -1, uncorrected, scale 1: 90; w = 0.7, sign_B -1, uncorrected, scale 2: 122; w = 0.5, sign_B +1, uncorrected, scale 0: 16; w = 0.5, sign_B +1, uncorrected, scale 1: 44 | 18:44:21 | `c561d9fc3c8bf045bf08997f33aec5b17471d460b1dfcff389221b3cacefc105` |
| `rows\c2_Q2-85_06.json` | 200 | 17 | w = 0.5, sign_B +1, uncorrected, scale 1: 78; w = 0.5, sign_B +1, uncorrected, scale 2: 122 | 18:46:36 | `279bdf3810ff580921774a8279185e2a4132637bcef8bd67600cfa13b799537f` |
| `rows\c2_Q3-40_01.json` | 272 | 17 | w = 0.7, sign_B +1, corrected, scale 0: 4; w = 0.7, sign_B +1, corrected, scale 1: 126; w = 0.7, sign_B +1, corrected, scale 2: 26; w = 0.5, sign_B +1, corrected, scale 0: 4; w = 0.5, sign_B +1, corrected, scale 1: 112 | 18:14:58 | `2a551b27408831f469b58d60fc8a48579c703da3506fd67336e7d8eb62d8e44c` |
| `rows\c2_Q3-40_02.json` | 272 | 17 | w = 0.5, sign_B +1, corrected, scale 1: 14; w = 0.5, sign_B +1, corrected, scale 2: 26; w = 0.7, sign_B +1, uncorrected, scale 0: 4; w = 0.7, sign_B +1, uncorrected, scale 1: 126; w = 0.7, sign_B +1, uncorrected, scale 2: 26; w = 0.5, sign_B +1, uncorrected, scale 0: 4; w = 0.5, sign_B +1, uncorrected, scale 1: 72 | 18:17:57 | `839956d255ba903ec8ddfd7ff4252197d44873b9d3b01d8b7640fb7b9c26de3e` |
| `rows\c2_Q3-40_03.json` | 80 | 17 | w = 0.5, sign_B +1, uncorrected, scale 1: 54; w = 0.5, sign_B +1, uncorrected, scale 2: 26 | 18:19:05 | `c1d55cf3195980510225da5293e13c6a3d2ca5cdae9e2e30de0b74c0a016756e` |
| `rows\c2_Q3-85_01.json` | 272 | 17 | w = 0.7, sign_B +1, corrected, scale 0: 4; w = 0.7, sign_B +1, corrected, scale 1: 126; w = 0.7, sign_B +1, corrected, scale 2: 26; w = 0.5, sign_B +1, corrected, scale 0: 4; w = 0.5, sign_B +1, corrected, scale 1: 112 | 12:41:11 | `f347a2a405e98a1cfa794f79907bb9693acdd0220bd75b1ee87fe41519e0571c` |
| `rows\c2_Q3-85_02.json` | 272 | 17 | w = 0.5, sign_B +1, corrected, scale 1: 14; w = 0.5, sign_B +1, corrected, scale 2: 26; w = 0.7, sign_B +1, uncorrected, scale 0: 4; w = 0.7, sign_B +1, uncorrected, scale 1: 126; w = 0.7, sign_B +1, uncorrected, scale 2: 26; w = 0.5, sign_B +1, uncorrected, scale 0: 4; w = 0.5, sign_B +1, uncorrected, scale 1: 72 | 12:44:08 | `eb0014cc0a7d96f6376b53bb2f4dd2c5e68c39f4a3e49cb2a116b6bc677596a1` |
| `rows\c2_Q3-85_03.json` | 80 | 17 | w = 0.5, sign_B +1, uncorrected, scale 1: 54; w = 0.5, sign_B +1, uncorrected, scale 2: 26 | 12:45:15 | `23ae80f5ea72735c9ea868b94b476b781690044dd4600285e683bffcc1e251c4` |
| `rows\c2_Q3G-40_01.json` | 54 | 17 | w = 0.7, sign_B +1, corrected, scale 0: 12; w = 0.7, sign_B +1, corrected, scale 1: 42 | 19:35:32 | `7d20382f6088388cc5de6f5a4619a6ffb1110bfd2188576891551e4487fc8bf4` |
| `rows\c2_Q3G-85_01.json` | 54 | 17 | w = 0.7, sign_B +1, corrected, scale 0: 12; w = 0.7, sign_B +1, corrected, scale 1: 42 | 19:34:15 | `629631bfcd6304d16f296bd39e9013752bb7515db3597e62837b529c7f1ada65` |
| `rows\c2_Q3S-40_01.json` | 156 | 17 | w = 0.7, sign_B +1, corrected, scale 0: 4; w = 0.7, sign_B +1, corrected, scale 1: 126; w = 0.7, sign_B +1, corrected, scale 2: 26 | 19:39:16 | `ad5452bafa3b950dc5b54b1b4268af90ad47c0e19ddedd9c9156910e9d95f7fa` |
| `rows\c2_Q3S-85_01.json` | 156 | 17 | w = 0.7, sign_B +1, corrected, scale 0: 4; w = 0.7, sign_B +1, corrected, scale 1: 126; w = 0.7, sign_B +1, corrected, scale 2: 26 | 19:37:24 | `e5b1ce2971e5ffc4f5bff8547dcdc1cbdc6afeaac114de8f5f9fca160016446b` |
| `rows\c2_SER-40_01.json` | 192 | 17 | words, scale 1, s_stage 0: 192 | 19:22:25 | `a10b510847a69746479a18279df1f6608052a10fd6141a287ecfa1dba7ec533d` |
| `rows\c2_SER-40_02.json` | 192 | 17 | words, scale 1, s_stage 1: 192 | 19:24:38 | `86165b1c4aa865369e2da02b046be22ad9b4ee0578a251049c80fc5927827bfd` |
| `rows\c2_SER-40_03.json` | 192 | 17 | words, scale 2, s_stage 0: 192 | 19:26:51 | `40fc088ccb31349a5858c786feee9c144a93bc9333c9fbde388e12177259d5f4` |
| `rows\c2_SER-40_04.json` | 192 | 17 | words, scale 2, s_stage 1: 192 | 19:29:03 | `b71c189488082e7adb7dd4ceda52f78098a8e7cbe90863192aca3d9c527f3cf9` |
| `rows\c2_SER-85_01.json` | 192 | 17 | words, scale 1, s_stage 0: 192 | 17:56:25 | `1832513cb0d94dc114436e4d157b80f83f32f3706f51b570a5b02c1d7ae3a8ad` |
| `rows\c2_SER-85_02.json` | 192 | 17 | words, scale 1, s_stage 1: 192 | 17:58:38 | `cc56eeae583cae0fc17898451e363cd85b8b042d8dd11bc34497428dbb9b1cb8` |
| `rows\c2_SER-85_03.json` | 192 | 17 | words, scale 2, s_stage 0: 192 | 18:00:51 | `e4ed508f959ee1aa0e311e90f8386eb26ec177cfe629d6ebc6eb999517646ba1` |
| `rows\c2_SER-85_04.json` | 192 | 17 | words, scale 2, s_stage 1: 192 | 18:11:58 | `400eab74eba0fbada89d5363cd9fc231733b3624dbb9527484028e3886dd5ada` |
| `rows\c2_choice_ACC-40.json` | - | - | frozen thresholds (section 1; they hold results) | - | `482314ff76392728b29730f9c8b16c47fbfac49547c9a488202bab8d04d44783` |
| `rows\c2_choice_ACC-85.json` | - | - | frozen thresholds (section 1; they hold results) | - | `cbcd466106499e9d1a6d18123b3ee4d101d19651b2c9718a6bb7241c5e06c000` |
| `rows\c2_choice_SER-40.json` | - | - | frozen thresholds (section 1; they hold results) | - | `e0c24af2e2c49d516f3fc1fe3a86fae7f7c88ab3fd7ef6b60b0d24dc1137e602` |
| `rows\c2_choice_SER-85.json` | - | - | frozen thresholds (section 1; they hold results) | - | `cbae362f29e74b72854934a1630aca947f80ad978c22841c867dbd6df7deecb8` |
| `rows\c2_loop_ACC-40_01.json` | 8 | 25 | toggle, scale 0, s_stage 0: 4; hold, scale 0, s_stage 0: 4 | 12:47:38 | `9a28bf124acdf49eb9a07bcf372802890e365aafa3c51d4ec89698c57c15de92` |
| `rows\c2_loop_ACC-85_01.json` | 8 | 25 | toggle, scale 0, s_stage 0: 4; hold, scale 0, s_stage 0: 4 | 12:47:38 | `1647eba18c68196b9dbff439826bf51fc1ea25204f7180c3339caebc93b7f7ad` |
| `rows\c2_loop_SER-40_01.json` | 12 | 17 | words, scale 0, s_stage 0: 12 | 12:48:09 | `cd091ea672916f34ba735c72667988580fae66de976789487308dcf0a9b73285` |
| `rows\c2_loop_SER-85_01.json` | 12 | 17 | words, scale 0, s_stage 0: 12 | 12:48:09 | `29c90279a390accc3a497529eb7bf0d0a112a55eb4747c985d91ad6e740b7305` |
| `rows\c2_plain_ACC-40_01.json` | 8 | 25 | plain_toggle, scale 0, s_stage 0: 4; plain_hold, scale 0, s_stage 0: 4 | 12:47:38 | `5de411e2e7f406e216f7f79cffbac0331afb8893a94e11fee97f4dc1e9f8694d` |
| `rows\c2_plain_ACC-85_01.json` | 8 | 25 | plain_toggle, scale 0, s_stage 0: 4; plain_hold, scale 0, s_stage 0: 4 | 12:47:38 | `d2e73181423e86ca97716f95861bdcf28945b7c01073210f638e853e7d490044` |
| `rows\c2_plain_SER-40_01.json` | 12 | 17 | plain_words, scale 0, s_stage 0: 12 | 12:48:09 | `9f16e1674a91b02e5e894439b666ecb7c33aed0418f2e2ccb6d0018b08332424` |
| `rows\c2_plain_SER-85_01.json` | 12 | 17 | plain_words, scale 0, s_stage 0: 12 | 12:48:09 | `0fa567982af4a1c8757dfebd49cef48b1cd0e6110a259b1c8c6f856cdc61f33e` |
| `rows\c2_replay_ACC-40_01.json` | 16 | 25 | replay_toggle, scale 1, s_stage 1: 16 | 19:39:50 | `508e2f7c3cb57672152a565fbe48564b3e57bde524e53662b1b1cf722ae3e0c4` |
| `rows\c2_replay_ACC-85_01.json` | 16 | 25 | replay_toggle, scale 1, s_stage 1: 16 | 19:39:50 | `9d4a884289c176af2997186e112d36c3be35e8b79ca08cb3048164803c9d9d54` |
| `rows\c2_replay_SER-40_01.json` | 15 | 17 | replay_words, scale 1, s_stage 1: 15 | 19:40:13 | `b32cba809456714daef0d1cd18ab57ddd5e4b019b302d5746668201b11aa023f` |
| `rows\c2_replay_SER-85_01.json` | 15 | 17 | replay_words, scale 1, s_stage 1: 15 | 19:40:13 | `8cf146c5c588999589359c9fd475acb91a32a6102f20d09a650d0aa599a45f49` |
| `rows\c2_table_A85S_01.json` | 164 | 3 | A85S, 0.85 ps: 82; A85S, 0.40 ps: 82 | 12:34:08 | `971742deb582afbcd1c94fe74afe8f89d53edc2a9abca493237e57b47e4814c2` |
| `rows\c2_table_A85_01.json` | 246 | 3 | A85, 0.85 ps: 123; A85, 0.40 ps: 123 | 12:33:54 | `fb4d007bffdb5796b057da1db90ebe58e6a2224df4b73f2b155efd1d780d4e9a` |
| `rows\c2_tune_ACC-40_01.json` | 32 | 17 | tune, scale 0: 16; tune, scale 1: 16 | 12:46:52 | `397dc9e6580161929f50410cbc74ba2b4e98e4e2710312d9ed49bb629fcba9d6` |
| `rows\c2_tune_ACC-85_01.json` | 32 | 17 | tune, scale 0: 16; tune, scale 1: 16 | 12:46:52 | `d82155ca0924bf1f27b8cfaa636d8e4972040f65bdef9113137086d1def314af` |
| `rows\c2_tune_SER-40_01.json` | 48 | 17 | tune, scale 0: 24; tune, scale 1: 24 | 12:46:52 | `f22d0baffe7f2c669efc0c4e74b498e827be04d7c43cdea6ed9e8f485ddd5bd1` |
| `rows\c2_tune_SER-85_01.json` | 48 | 17 | tune, scale 0: 24; tune, scale 1: 24 | 12:46:52 | `efaeb9682bd8f49a49e3fe872599a7744bc4d8afab2f7a94b45d3202b33548dd` |
| `rows\c2_zero_01.json` | 16 | 17 | A85, 0.85 ps: 6; A85, 0.40 ps: 6; A85S, 0.85 ps: 2; A85S, 0.40 ps: 2 | 12:38:14 | `0fdb7f304cb14de441d9b7067f65d1266a8186ea2065af77ca29b24b5e0b2146` |

8260 arm rows in all (list made 24 December 2026, 19:42:01 JST).
