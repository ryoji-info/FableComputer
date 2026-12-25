# Common layouts for the second part of the contact test

Written by the orchestrating session on 23 December 2026, 12:40 JST. Both drivers and both recounts write these files,
so that the results of the two codes can be laid side by side by a program. Numbers as JSON numbers, not as text.
A value that does not exist is `null`, never a made-up number.

## 1. `held2_<code>.json` (code = first, second, ref): the added held states

    {"code": "first", "cells": 99, "read_ends": [38.864, 42.864, 46.864, 50.864, 54.864],
     "rows": [ {"design": "N" or "D", "R": 65, "law": 0 or 0.26 or 0.5, "R_bit": 72.67, "clock": 0.14,
                "bit": 0 or 1, "cells": 99, "J": 0.0, "Z": [[re, im] x 5 read ends], "umax": 0.21,
                "failed": false} ] }

- "R" is the contact at the rest density 1; "R_bit" the value this row really used, R x (0.80 or 1.40)^(-law).
- "umax": largest fluid speed in the grid cells over the read slot, as Part VI takes it.
- The reference may give sizes and phases in the layout of `ref/held_ref.json` instead, with "law" added.

## 2. `small2_<code>.json`: small signal with more drift

    {"code": "first", "clock": 0.002, "rows": [ {"R": 57.2, "level": 0.0, "J": 0.123, "size_per_clock": 2.1,
       "phase_deg": -120.0, "steady": true, "gain_dB_against_J0": 3.4} ] }

## 3. `result_<code>.json` (drivers) and `recount_<code>.json` (recounts): the sets with noise

    {"code": "first", "made_by": "driver" or "recount", "sets": [ {
       "design": "N", "R": 57.2, "law": 0, "R_bit0": 57.2, "R_bit1": 57.2, "noise_rule": "B", "A_n": 0.009305,
       "clocks": [ {"clock": 0.14, "read_end": 42.864,
                    "size0": 0.2577, "size1": 0.2317, "angle_deg": 6.4, "wave_unequal": 0.0377,
                    "margin": {"SUM": 0.0189, "CARRY": 0.0189, "OR": 0.0189},
                    "F": {"SUM": 4.16, "CARRY": 4.19, "OR": 4.19},
                    "wrong_tuning": {"SUM": 0, "CARRY": 0, "OR": 0}, "slots_tuning": 128,
                    "wrong_noise_free": {"SUM": 0, "CARRY": 0, "OR": 0},
                    "speed_thermal": 0.1529, "speed_noise_free": 0.1455, "slowest_wave": 0.582,
                    "rows_failed": 0, "admissible": true, "why_not": ""} ],
       "chosen_clock": 0.14, "chosen_note": "" or "at the end of the list" or "none admissible, best one anyway",
       "test": [ {"noise_scale": 1, "A_n": 0.009305, "pairs": 64, "slots": 1024,
                  "wrong": {"SUM": 0, "CARRY": 0, "OR": 0},
                  "lowest_right": {"SUM": 0.6, "CARRY": 0.5, "OR": 0.4},
                  "F": {"SUM": 4.8, "CARRY": 4.3, "OR": 4.3}, "speed": 0.155, "rows_failed": 0} ],
       "works": true } ] }

- "noise_scale" is 1 and 2 (and 3, 4 without a contact) for step 4, and 0.5 and 0.25 for step 4b.
- "works": no wrong output without noise at the chosen clock, and none of SUM, CARRY, OR wrong in the test rows with
  noise_scale 1. `null` if the test rows were not run.
- "margin", "F", "lowest_right", the read end and what counts as wrong are those of Part VI's Appendix C, rules 1 to 9.
  If a quantity is taken in another way, the report says so and why.
- Sets with rule A have tuning rows only: "test": [] and "works": null.
- Every row file with its phasors stays in the folder, so that the recount can read it.

## 4. `review/FINDINGS.md`: how the review speaks to the drivers

One finding per heading. First line of each: `CODE: first | second | both`, `SEVERITY: blocks the rows | changes numbers
by more than 1 % | small`, `FILE: name:line`. Then what is wrong, the input that shows it, and how it was checked.
The last line of the file is `REVIEW COMPLETE` once the review is done; until then the file may grow.
A driver reads this file before it starts its test rows (step 4) and before it writes its final tables.
