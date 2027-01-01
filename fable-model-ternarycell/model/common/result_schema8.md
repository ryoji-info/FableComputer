# Result files of Part VIII, round 1

No NaN or Infinity in a JSON file (use null). Every file names its code or lane and who made it. Complex numbers are
written as [real, imaginary]. Where nothing is said here, keep to the layout of Part VII's round 3
(`..\part7\model3\common\result_schema3.md`).

## 1. `result8_<code>.json` (driver; code = first or second) and `recount8_<code>.json` (recount)

    {"code": "first", "made_by": "driver", "time": "...", "python": "...", "libraries": {...}, "device": "processor" | "card",
     "tests": [{"name": "...", "passed": true, "detail": "..."}],
     "T0": { ... }, "sets": [ SET, ... ], "U": { ... }, "tables": { ... }}

"T0":

    {"friction_ps": 0.85, "clock": 0.26, "step": .., "theta_deg": ..,
     "a": {"PH": [re, im], "PL": [..], "NH": [..], "NL": [..]},
     "zeros": {"H": [along, across], "L": [along, across]},
     "mirror": {"H": .., "L": ..},
     "histories": {"on_off": {"largest_along": .., "largest_across": ..}, "sign": {...}},
     "weight_change": {"g_plus": {"largest_along": .., "largest_across": ..}, "g_minus": {...}},
     "clock_sizes": {"g": [21 values], "u": [..], "w": [..], "changing_largest_difference": ..},
     "inner_only": [{"outer_level": 0.2, "step_fraction": .., "angle_deg": .., "zeros": {...}}, ...],
     "speed": .., "density_min": ..}            (one entry per friction time)

SET (R, S, B2 sets):

    {"name": "R-SG-85", "friction_ps": 0.85, "clock": 0.26, "weights": "resident", "input": "sign",
     "size": "base" | "full", "theta_deg": .., "step": .., "zeros": {...}, "largest_y_at_g_0": ..,
     "seconds_per_arm_row": .., "arm_rows": .., "rows_lost": 0,
     "speed_noise_free": .., "density_min_noise_free": ..,
     "per_K": [{"K": 16, "tuning_reads": .., "spread": .., "F_plain": .., "F_parity": ..,
                "tests": [{"noise_scale": 1, "groups": 16, "reads": 256,
                           "wrong_plain": 0, "wrong_parity": 0,
                           "mean_v_minus_c": .., "rms_v_minus_c": .., "largest_abs_v_minus_c": ..,
                           "lowest_right_plain": .., "lowest_right_parity": ..,
                           "speed_with_noise": .., "density_min_with_noise": ..}, ...],
                "noise_free": {"reads": .., "wrong_plain": 0, "wrong_parity": 0, "largest_abs_v_minus_c": ..},
                "works": true}, ...]}

- B2 sets: counts and spreads are in thirds of a step ("unit": "third of a step"); add "g_1", "g_2", the table's
  hash and time, and "without_table": {"largest_error_thirds": .., "wrong_noise_free": ..}.
- A8 sets: per K: {"K": 16, "reads": .., "rms_e_noise_free": .., "rms_e_with_noise": .., "ratio_dB_noise_free": ..,
  "ratio_dB_with_noise": ..}.

"U":

    {"table": [{"friction_ps": .., "kind": "P", "level_set": "H", "eps": 0.01, "g": 1, "y": [re, im],
                "speed": .., "density_min": .., "lost": false}, ...],
     "cells": [{"friction_ps": .., "eps_P": .., "eps_N": .., "trit": "+1" | "-1" | "0 zero-high" | "0 zero-low",
                "g": 1, "v": .., "w": ..}, ...],
     "trim": [{"friction_ps": .., "eps_P": .., "zero": "zero-high", "d": .. or null, "w_left": ..,
               "speed": .., "density_min": .., "v_plus_cell": .., "v_minus_cell": ..}, ...],
     "counted": [ SET-like entries named "U-85", "U-40", with "tests" for noise scale 1 and "noise_free" from the table ]}

## 2. Row files and `ROWS8.md`

Every arm row: set, group, cell, kind (P or N), eps, the level set or trit of every slot, g of every slot, the input
value it stands for, seed, noise scale, y of every slot at the three read ends (real and imaginary part), largest
speed, lowest density, lost or not, and which Python, engine and device ran it. `ROWS8.md` says where the rows are and
how a file is laid out, so that the recount can read them without the driver.

## 3. `predictions8.json` (design)

For every set of PLAN8's Section 2: step, theta, zeros, F_plain and F_parity for each K, and the expected number of
wrong reads in the base and in the full size at each noise scale; the table of clock sizes with g_1 and g_2; the
table and the trims of 2.3; the A8 ratios. With its time; its SHA-256 goes into the report.

## 4. Other lanes

`design\design_choice8.json`, `physics\outer_components8.json`, `arch\error_model.json`, `arch\result_arch.json`,
`err\result_err.json`, `check\findings.json`: every number of the lane's tables under a clear key, with its unit and
its label. Each lane also writes `FOR_THE_PAPER.md`: at most 700 words that could stand in the paper, a table or
two, and a list of every claim with its label and its source file and key.
