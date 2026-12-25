# Common layouts, Part VII model work, round 1

Written by the orchestrating session on 23 December 2026. Lanes A and B and their recounts write these files so that a
program can lay the two codes side by side. Numbers as JSON numbers, never as text. A value that does not exist is
`null`, never a made-up number. Names of sets, contacts, forms and electrodes are those of `plan_values.json`.

## 1. `held_<code>.json` (code = first, second): held states without noise

    {"code": "first", "rows": [ {
       "geometry": "mirror" or "quarter", "design": "M0" or null, "contact": "none" | "c50" | "c220" (mirror) or null,
       "R_ohm_um": 150 (quarter) or null, "form": "P" or "V", "clock": 0.14, "bit": 0 or 1, "cells": 198,
       "Z": [[re, im] x 5 read ends],            the arm's output phasor (mirror: odd part of the two ends)
       "Z_ends": {"left": [[re, im] x 5], "right": [[re, im] x 5]},      mirror only
       "second_harmonic": {"centre": 0.05, "left_end": 0.13, "right_end": 0.13},   size of the 2-THz part of the density
                                                                                     over the read period ending 42.864
       "umax": 0.21, "failed": false} ] }

## 2. `result_<code>.json` (drivers) and `recount_<code>.json` (recounts): sets with noise

    {"code": "first", "made_by": "driver" or "recount", "sets": [ {
       "name": "M220", "geometry": "mirror", "design": "M0", "contact": "c220", "R_ohm_um": null, "form": "V",
       "noise": "thermal, section 4 of the plan", "W_um": 0.686,
       "clocks": [ {"clock": 0.14, "read_end": 42.864,
                    "size0": 0.40, "size1": 0.42, "angle_deg": 22.7, "wave_unequal": 0.162,
                    "margin": {"SUM": 0.081, "CARRY": 0.081, "OR": 0.081},
                    "F": {"SUM": 8.1, "CARRY": 8.0, "OR": 8.0},
                    "wrong_tuning": {"SUM": 0, "CARRY": 0, "OR": 0}, "slots_tuning": 128,
                    "wrong_noise_free": {"SUM": 0, "CARRY": 0, "OR": 0},
                    "speed_thermal": 0.30, "speed_noise_free": 0.29,
                    "rows_failed": 0, "admissible": true, "why_not": ""} ],
       "chosen_clock": 0.14, "chosen_note": "" | "at the end of the list" | "none admissible, best one anyway",
       "test": [ {"noise_scale": 1, "W_um": 0.686, "pairs": 64, "slots": 1024,
                  "wrong": {"SUM": 0, "CARRY": 0, "OR": 0},
                  "lowest_right": {"SUM": 0.6, "CARRY": 0.5, "OR": 0.4},
                  "F": {"SUM": 8.0, "CARRY": 7.9, "OR": 7.9}, "speed": 0.31, "rows_failed": 0} ],
       "works": true } ] }

- "noise_scale" is 1 and 2 for the test rows and 0.5 for step 4b. The noise amplitudes are multiplied by it; "W_um" is
  the width that this stands for (0.686 / noise_scale^2).
- Margins, F, lowest right levels, the read end and what counts as wrong: Part VI's Appendix C, rules 1 to 9, with the
  arm's output as section 2 of the plan defines it. If a quantity is taken in another way, the report says so and why.
- Every row file with its phasors stays in the lane's folder, and `ROWS.md` says where each set's rows are and how a row
  is laid out, so that the recount can read them without the driver.

## 3. Reports

Every lane ends with `REPORT.md` in its folder: what was built, every test with its number, the tables, what was not
done, and its rule breaks. Plain words and short sentences. A number that is not from a run is called an estimate or an
inference.
