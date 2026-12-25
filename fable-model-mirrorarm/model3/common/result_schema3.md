# Result files of round 3 (stage C)

Layout as in round 2 (`..\..\model2\common\result_schema2.md`) where nothing else is said. No NaN or Infinity in a
JSON file (use null). Every file names its code ("first" or "second") and who made it ("driver" or "recount").

## 1. `result3_<code>.json` (driver) and `recount3_<code>.json` (recount)

    {"code": "...", "made_by": "driver", "time": "...", "sets": [ SET, ... ], "analogue": { ... }}

SET, for C0 and the sets of 2.1 to 2.3:

    {"name": "G3-85", "arm": "A85", "friction_ps": 0.85, "clock": 0.185, "law": "G", "kappa": 0.45,
     "arms": [{"name": "a", "W_over_W0": 1.0}, ...],
     "read_end": 42.864, "theta_deg": .., "thresholds": [c_1, ...], "margins": [m_1, ...],
     "levels_noise_free": [{"level": 0, "v_min": .., "v_max": .., "slots": ..}, ...],
     "spread": .., "F": [F_1, ...], "F_min": ..,
     "speed_noise_free": .., "density_min_noise_free": ..,
     "tests": [ TEST, ... ], "works": true}

TEST:

    {"kind": "random" | "program_mode_1" | "program_mode_2" | "toggle" | "hold" | "hold_96" | "words",
     "noise_scale": 1, "s_stage": null or 0 or 1, "groups": 64, "slots_planned": 1024, "slots_read": 1024,
     "rows_lost": 0, "slots_lost": 0,
     "wrong_level": 0, "wrong": {"MAJ": 0, "SUM": 0, "CARRY": 0, ...}, "lowest_right": ..,
     "F": [..], "spread": .., "speed_with_noise": .., "density_min_with_noise": ..}

- G3, program modes: also "wrong_AND", "wrong_OR", "first_slots_after_a_change": {"slots": .., "wrong": ..}.
- G7: "wrong": {"bit0": .., "bit1": .., "bit2": ..}.
- ACC: also "updates": .., "wrong_updates": .., "reads_against_ideal_sequence": {"reads": .., "wrong": ..},
  "rows_with_an_error": ..
- SER: also "sum_bits": .., "wrong_sum_bits": .., "carries_written": .., "wrong_carries": .., "words": ..,
  "wrong_words": ..
- HS (strip read): one entry in "clocks" per clock as in round 2's schema, "nominal_clock", and the tests at it.
- C0: for each of the two stored sets, the ladder read's numbers and, beside them, those of Part VI's read
  ("part_VI_read": {"F": {"SUM": .., "CARRY": .., "OR": ..}, "wrong": {...}}).

"analogue":

    {"tables": [{"arm": "W1.0000", "W_over_W0": 1.0, "friction_ps": 0.85, "P0": [re, im], "P1": [re, im],
                 "theta_deg": .., "M": .., "lambda": [41 values], "u": [41 values], "sha256": "...", "frozen_at": "..."}, ...],
     "Q1": [{"friction_ps": .., "noise_scale": .., "reads": .., "per_x": [{"x": .., "reads": .., "mean_u": .., "std_u": ..}, ...],
             "thresholds": [{"r": .., "x_star": .., "width": ..}, ...]}, ...],
     "Q2": [{"friction_ps": .., "w": .., "sign_B": .., "variant": "corrected", "noise_scale": 0 | 1 | 2,
             "points_counted": .., "reads": .., "right": .., "v_unit": .., "g": [g_A, g_B],
             "largest_abs_y_of_a_miss": ..}, ...],
     "Q3": [{"friction_ps": .., "w": .., "grid": "5x5" | "9x9", "variant": "corrected", "arm": "A85" | "A85S",
             "noise_scale": 0 | 1 | 2, "reads": .., "wrong": .., "first_8_per_point": {"reads": 200, "wrong": ..},
             "misses": [{"x_A": .., "x_B": .., "y": .., "times": ..}, ...], "v_unit": .., "g": [..]}, ...]}

## 2. Row files and `ROWS3.md`

Every arm row is stored with: the set and the kind of row it belongs to, the arm's name and width, friction time,
clock, noise scale, seed, the level lambda of every slot (and the bit or the input x it stands for), the output y
of every slot at each of the three read ends (real and imaginary part; for A85S the strip read), the largest fluid
speed and the lowest density of the row, and whether it was lost. For the sets of 2.3 also, per slot: v, the stage's
random number, the decoded level and the level written for the next slot.
`ROWS3.md` says where the rows are and how a file is laid out, so that the recount can read them without the driver.

## 3. `predictions3.json` (design)

For every set of section 2: expected margins, F_min, and wrong outputs in the planned number of slots at noise scale 1
and 2; for 2.3 the expected wrong updates; for Q1 to Q3 the expected counts. With its time; its hash goes into the report.

## 4. Additions for the plan's amendments (24 December 2026, 11:00 JST)

- A1: "read_end" is 42.864 in every SET. Add "other_read_ends": [{"read_end": 38.864, "margins": [..], "spread": ..,
  "F_min": ..}, {"read_end": 46.864, ...}] (reported, not used).
- A2: "thresholds" and "margins" are those of the single-arm rule. Add "theta_deg" of that rule, "single_arm":
  {"a0_min": .., "a0_max": .., "a1_min": .., "a1_max": ..}, "level_bounds": [{"level": 0, "L": .., "U": ..}, ...],
  "occurred_levels_inside_bounds": true, and "rule_1_1": {"theta_deg": .., "thresholds": [..], "margins": [..]} or
  null where a level did not occur in the noise-free tuning groups.
- A3: HS sets: "clocks" holds the three tuning clocks, "nominal_clock" is 0.260 or 0.375.
- A4: Q1 entries get "width_std_u_minus_x": .., "shift_mean_u_minus_x": .., and in "per_x" also "mean_u_minus_x" and
  "std_u_minus_x"; in "thresholds" the fitted "x_star" and "width" are null where no fit is made, with
  "inputs_on_the_slope": ...
- A5: Q2 entries get "near_zero": {"points": .., "reads": .., "right": ..} (|y| below 0.02) and "others":
  {"points": .., "reads": .., "right": ..}.
- A6: ACC tests of the long hold have "kind": "hold_96"; SER tests give "carries_written" (7 per word),
  "carries_decided" (8 per word) and "wrong_carries" (of the 8).
