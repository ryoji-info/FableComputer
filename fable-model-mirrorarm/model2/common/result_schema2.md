# Common layouts, Part VII model work, round 2

Written by the orchestrating session on 24 December 2026. Lanes A and B and their recounts write these files so that a
program can lay the two codes side by side. Numbers as JSON numbers, never as text. A value that does not exist is
`null`, never a made-up number and never NaN. Names of sets, arms, laws and electrodes are those of `plan2_values.json`.
Outputs, margins, F and what counts as wrong: Part VI's Appendix C, rules 1 to 9, with the read of `PLAN2.md`, 1.5.

## 1. `held_<code>.json` (code = first, second): held states and noise-free pairs

    {"code": "first", "rows": [ {
       "what": "T4" | "bridge" | "B1" | ...,  "arm": "M220" | "MC2" | "A85" | "A40" | "quarter" | ..., "law": "M" | "G",
       "friction_ps": 0.85, "kappa": 0.45, "k_edge_nm": 10, "clock": 0.14, "bit": 0 or 1, "cells": 198,
       "Z": [[re, im] x 5 read ends],                      the arm's output phasor y (mirror: odd part of the two ends)
       "second_harmonic_even_at_the_ends": 0.05,           size of the even 2-THz part of y, read period ending 42.864
       "umax": 0.21, "density_min": 0.61, "lost": false} ] }

## 2. `result_<code>.json` (drivers) and `recount_<code>.json` (recounts): the sets of stage A (and B1)

    {"code": "first", "made_by": "driver" or "recount", "sets": [ {
       "name": "A85-G-85", "arm": "A85", "law": "G", "friction_ps": 0.85, "kappa": 0.45, "noise_sigma_nm": 15, "W_um": 0.686,
       "clocks": [ {"clock": 0.14, "read_end": 42.864,
                    "size0": 0.40, "size1": 0.42, "angle_deg": 22.7, "wave_unequal": 0.162,
                    "margin": {"SUM": 0.081, "CARRY": 0.081, "OR": 0.081},
                    "F": {"SUM": 8.1, "CARRY": 8.0, "OR": 8.0},
                    "wrong_tuning": {"SUM": 0, "CARRY": 0, "OR": 0}, "slots_tuning": 128, "rows_lost_tuning": 0,
                    "wrong_noise_free": {"SUM": 0, "CARRY": 0, "OR": 0},
                    "speed_noise_free": 0.29, "density_min_noise_free": 0.52,
                    "speed_with_noise": 0.33, "density_min_with_noise": 0.41,
                    "admissible": true, "why_not": ""} ],
       "chosen_clock": 0.14, "nominal_clock": 0.14,
       "tests": [ {"clock": 0.14, "why": "nominal" | "own choice" | "nominal and own choice",
                   "noise_scale": 1, "W_um": 0.686, "pairs": 64, "slots_planned": 1024, "slots_read": 1024,
                   "rows_lost": 0, "slots_lost": 0,
                   "wrong": {"SUM": 0, "CARRY": 0, "OR": 0},
                   "lowest_right": {"SUM": 0.6, "CARRY": 0.5, "OR": 0.4},
                   "F": {"SUM": 8.0, "CARRY": 7.9, "OR": 7.9},
                   "speed_with_noise": 0.34, "density_min_with_noise": 0.40,
                   "variant": "" | "noise of round 1" | "kappa 1" | "twice the cells"} ],
       "works": true } ] }

- "wrong" counts only slots that were read before a row was lost; "rows_lost" and "slots_lost" stand beside it.
- "works" as `PLAN2.md`, 1.6: decided at the nominal clock at noise scale 1.
- Every row file with its phasors stays in the lane's folder, and `ROWS.md` says where each set's rows are and how a row
  is laid out, so that the recount can read them without the driver.

## 3. `stageB_<code>.json`

    {"code": "first",
     "B1": [ a set as in part 2, with "name": "P6N-M" | "P6N-G" | "P6D-M" | "P6D-G", "drift_J": 0.05975, ...;
             and "held_150_ohm_um": {"N": {"wave_unequal": .., "sizes": [.., ..]}, "D": {...}} for law G ],
     "B2": [ {"law": "M", "friction_ps": 0.85, "R_ohm_um": 0, "rows": [ {"p": 0.13, "rate_per_ps": -0.09, "umax": 0.11, "lost": false} ],
              "onset_p": 0.1463 or null, "umax_at_onset": 0.124 or null, "note": ""} ],
     "B3": [ {"cell": "run_B" | "cell_W" | "law_G_cell", "law": "M",
              "rates": [ {"scale": 1.0, "rate_per_ps": -0.07, "umax": 0.36} ],
              "one_slot": [ {"scale": 1.0, "gain_largest": 5.3, "gain_smallest": 0.6, "umax": 0.36,
                             "response": [[re, im], [re, im]]} ] } ] }

"response" holds the output phasors for the input phases 0 and 90 degrees, per unit input.

## 4. Reports

Every lane ends with `REPORT.md` in its folder: one table of all results first, then what was built, every test with its
numbers, the tables, "Not done", "Rule breaks". Plain words and short sentences. A number that is not from a run is
called an estimate or an inference.
