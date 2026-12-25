# -*- coding: utf-8 -*-
"""Writes c2_ROWS3.md, the continuation of part 1's ROWS3.md: how to read every arm row of part 2 without the driver, and the list of the files with their hashes.  No count in it.  Written 24 December 2026."""
import hashlib
import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__)); ROWS = os.path.join(HERE, "c2_rows"); sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest(); th = lambda n: "{:,}".format(n)
WHAT = dict(tune="tuning rows: 8 groups without noise and the same 8 at noise scale 1, random bits, no loop", loop="loop rows (the stage writes the register)", loop96="loop rows of 97 slots (hold)", twin="every different row of levels of the loop file once, without noise and without the loop", twin96="the same for the rows of 97 slots", Q1="one arm, every slot another x; rows at noise scale 1 and 2, and the same rows without noise", Q2="pairs of arms, grid 11 x 11", Q3="pairs of arms, grid 5 x 5", Q3n="pairs of arms, grid 9 x 9", Q3S="pairs of strip-read arms A85S, grid 5 x 5")
tab = ["| file | set | what | rows | slots | friction (ps) | noise scales | seeds | rows lost | time | SHA-256 |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for f in sorted(os.listdir(ROWS)):
    if f.endswith(".json"):
        d = json.load(open(os.path.join(ROWS, f), encoding="utf-8")); r = d["rows"]; s = [x["seed"] for x in r if x["noise_scale"]]; k = f.split("_")[1]
        tab.append("| `c2_rows\\%s` | %s | %s | %d | %d | %s | %s | %s | %d | %s | %s |" % (f, r[0]["set"], WHAT[k] + (", case " + r[0]["kind"] if k in ("Q2", "Q3", "Q3n", "Q3S") else ""), len(r), d["job"]["slots"], ", ".join(sorted({"%.2f" % x["friction_ps"] for x in r})), ", ".join(sorted({"%g" % x["noise_scale"] for x in r})), "%s to %s" % (th(min(s)), th(max(s))) if s else "none", sum(d["lost"]), d["time"][11:], sha(os.path.join(ROWS, f))))
held = ["| file | what | rows | SHA-256 |", "|---|---|---|---|"]
for f, w in (("c2_held_raw.json", "held levels for the tables, arms A85: 41 levels x 3 widths x 2 friction times"), ("c2_held_raw_strip.json", "the same for arms A85S: 41 levels x 2 widths x 2 friction times"), ("c2_held_x.json", "held rows at lambda = Lambda(x), x = -1, -0.9 ... 1, and at lambda = 1/2 (x is null): the measured zero")):
    if os.path.exists(os.path.join(HERE, f)):
        held.append("| `%s` | %s | %d | %s |" % (f, w, len(json.load(open(os.path.join(HERE, f), encoding="utf-8"))["rows"]), sha(os.path.join(HERE, f))))
T = r"""# Row files of round 3, first code, part 2 (analogue unit 2.4, stored state 2.3): continuation of ROWS3.md

Written on 24 December 2026 (%(now)s JST) for the recount: how to read every arm row of part 2 without the driver. This file holds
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

%(held)s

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

%(tab)s
"""
f = os.path.join(HERE, "c2_ROWS3.md"); open(f, "w", encoding="utf-8", newline="\n").write(T % dict(now=time.strftime("%H:%M:%S"), held="\n".join(held), tab="\n".join(tab))); print("c2_ROWS3.md written: %d row files; sha256 %s" % (len(tab) - 2, sha(f)))
