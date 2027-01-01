# -*- coding: utf-8 -*-
"""q_a8_read.py (lane design, addition to PLAN8 Section 4, 3 (e)): how long the read of "one slot per activation" (PLAN8 2.6) has to be, so that the thermal noise of the arms stays at Part III's pass line of 42.5 dB (external; the error that 8-bit activation blocks add).
F^2 against the number n of carrier periods from q_b.json (1 to 16 periods, noise to first order at the full clock); from 8 to 16 periods it grows evenly, and this line is carried on beyond 16 (extrapolation).  Fixed errors of the arms: per cell from q_d_exact.json, a gain error of
every cell.  Writes q_a8_read.json."""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ld = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
B, P, X = ld("q_b.json"), ld("predictions8.json"), ld("q_d_exact.json")
S = {s["name"]: s["programs"]["design_100"] for s in P["sets"]}
LINE = 42.5
out = dict(what=__doc__, label="in-model, one program; beyond 16 periods extrapolated; pass line external (Part III)", rows=[])
for ps, q in (("0.85", "85"), ("0.40", "40")):
    f2 = {x["periods"]: x["times_one_period"] ** 2 for x in B[ps]["reads"]}
    p7 = {x["periods"]: x["times_one_period"] ** 2 for x in B[ps]["reads_in_part_VII_slot"]}
    d1 = S["A8-" + q]["per_K"][0]["ratio_dB_with_noise"]
    slope = (f2[16] - f2[8]) / 8
    need = 10 ** ((LINE - d1) / 10)
    n = 16 + (need - f2[16]) / slope
    x_rms = math.sqrt((256 ** 2 - 1) / (3 * 255 ** 2))
    sig = math.sqrt(2 / 3) * x_rms                                                         # rms of t x, one cell
    u = [v for v in X[ps]["unequal"] if v["sd"] == 0.01][0]["cases"]
    fix = {k: 20 * math.log10(sig / (u[k]["row16_rms_along"] / 4 * x_rms)) for k in ("no trim", "trim, a shift of its own for each level set", "trim, one shift (mean of the two)")}
    r = dict(friction_ps=float(ps), dB_one_period=d1, dB_three_periods_in_part_VII_slot=d1 + 10 * math.log10(p7[3]), dB_8_periods=d1 + 10 * math.log10(f2[8]), dB_16_periods=d1 + 10 * math.log10(f2[16]), F2_per_period_at_long_reads=slope, periods_for_42_5_dB=n, read_ps=n * 1.0, burst_ps=n + 5.0 + 1.0,
             burst_note="read, 5 ps to settle, 1 ps to close (from the slots of q_b.json)", eight_slots_of_14_49_ps=8 * 14.49, eight_slots_of_6_ps=48.0, dB_from_fixed_errors_of_1_percent_arms=fix)
    out["rows"].append(r)
    print("%s ps: one period %.1f dB, three periods in Part VII's slot %.1f, eight %.1f, sixteen %.1f; 42.5 dB needs %.0f periods, a burst of about %.0f ps, against 116 ps for eight slots (48 ps for eight slots of 6 ps); fixed errors of arms that scatter by 1 %%: no trim %.1f dB, trimmed %.1f dB, one shift %.1f dB" % (
        ps, d1, r["dB_three_periods_in_part_VII_slot"], r["dB_8_periods"], r["dB_16_periods"], n, r["burst_ps"], *fix.values()))
json.dump(out, open(os.path.join(HERE, "q_a8_read.json"), "w"), indent=1)
