# -*- coding: utf-8 -*-
"""Step 3, second part: the fields that only the driver stores (axes, thresholds, spreads, lowest right levels of the tuning rows, places of the wrong decisions, speed at x = 0,
smallest density), the frozen choice in rows/choice.json, and the reason for the three kinds of difference that compare.py found."""
import collections
import hashlib
import json
import os

import numpy as np

import reader as R
import recount as Q

HERE = os.path.dirname(os.path.abspath(__file__)); S2 = os.path.join(os.path.dirname(HERE), "second2")
D = json.load(open(os.path.join(S2, "result_second.json"), encoding="utf-8")); M = json.load(open(os.path.join(HERE, "recount_second.json"), encoding="utf-8")); T = json.load(open(os.path.join(HERE, "recount_second_details.json"), encoding="utf-8"))
CH = json.load(open(os.path.join(S2, "rows", "choice.json"), encoding="utf-8")); print("choice.json written", CH["written"])
rows, seen = Q.read_files()
big = collections.defaultdict(lambda: [0, 0.0, ""])


def near(field, a, b, where, turn=False):
    d = abs(a - b)
    if turn:
        d = abs((a - b + 180) % 360 - 180)                              # an angle counts modulo 360 degrees
    x = big[field]; x[0] += 1
    if d >= x[1]:
        big[field] = [x[0], d, "%s: mine %.10g, driver %.10g" % (where, a, b)]


bad = 0; AX = {"SUM": "S", "CARRY": "C", "OR": "O"}; nw = nt = 0
for m, t, d in zip(M["sets"], T["sets"], D["sets"]):
    n = d["set"]; assert (m["design"], m["R"], m["law"], m["noise_rule"]) == (d["design"], d["R"], d["law"], d["noise_rule"]) and t["names_in_the_rows"] == [n], n
    mine = [r for r in rows if r["set"] == n]
    for cm, ct, cd in zip(m["clocks"], t["clocks"], d["clocks"]):
        w = "%s clock %.3f" % (n, cm["clock"]); e = ct["ends"][ct["read_end_index"]]
        for o in R.OUTPUTS:
            near("tuning: axis (deg)", e["axis_deg"][o], cd["axes"]["th_" + AX[o]], w + " " + o, True); near("tuning: threshold", e["threshold"][o], cd["axes"]["c_" + AX[o]], w + " " + o)
            near("tuning: spread", ct["spread"][o], cd["spread"][o], w + " " + o); near("tuning: lowest right level", ct["lowest_right"][o], cd["lowest_right"][o], w + " " + o)
        near("tuning: speed at x = 0", ct["speed_x0_thermal"], cd["speed_thermal_x0"], w)
        # the driver's way to take sizes, angle and wave for unequal bits: mean phasor of arm B over the counted slots with bit 0 and with bit 1
        B0 = [r for r in mine if r["what"] == "tune" and r["scale"] == 0 and r["arm"] == "B" and r["clock"] == cm["clock"]]; assert len(B0) == 1
        z = B0[0]["Z"][1:, ct["read_end_index"]]; b = np.array([p[1] for p in R.INPUTS]); b0, b1 = z[b == 0].mean(), z[b == 1].mean()
        for f, v in (("size0", abs(b0)), ("size1", abs(b1)), ("angle_deg", np.degrees(np.angle(b1 / b0))), ("wave_unequal", abs(b1 - b0))):
            near("the driver's way (arm B only), computed by me: " + f, float(v), cd[f], w)
            near("the two ways against each other: " + f, cm[f], cd[f], w)
        near("the two ways, wave for unequal bits, relative", cm["wave_unequal"] / cd["wave_unequal"], 1.0, w)
        near("mean phasor of both arms against the driver, wave", ct["waves"]["wave_of_mean"], cd["wave_unequal"], w)
    for tm, tt, td in zip(m["test"], t["test"], d["test"]):
        w = "%s noise %g x" % (n, tm["noise_scale"])
        for o in R.OUTPUTS:
            near("test: spread", tt["spread"][o], td["spread"][o], w + " " + o)
        near("test: speed at x = 0", tt["speed_x0"], td["speed_x0"], w); near("test: smallest density", tt["density_min"], td["density_min"], w)
        a = sorted((q["pair"], q["slot"], tuple(q["inputs"]), q["output"], round(-q["beyond"], 3)) for q in tt["wrong_places"]); b_ = sorted((q["pair"], q["slot"], tuple(q["input"]), q["output"], q["level"]) for q in td["wrong_slots"])
        nw += len(a); nt += 1; same = [x[:4] for x in a] == [x[:4] for x in b_] and all(abs(x[4] - y[4]) < 1.1e-3 for x, y in zip(a, b_)); bad += not same
        if not same:
            print("places of the wrong decisions DIFFER:", w, len(a), len(b_))
    c = CH["sets"][n]; e = [x for x in t["clocks"] if x["clock"] == m["chosen_clock"]][0]; e = e["ends"][e["read_end_index"]]
    if (c["clock"], c["read_end"], R.READ_ENDS[c["j"]]) != (m["chosen_clock"], t["frozen_read_end"], t["frozen_read_end"]):
        bad += 1; print("choice.json DIFFERS:", n, c["clock"], c["read_end"], m["chosen_clock"], t["frozen_read_end"])
    for o in R.OUTPUTS:
        near("choice.json: axis (deg)", e["axis_deg"][o], c["axes"]["th_" + AX[o]], n + " " + o, True); near("choice.json: threshold", e["threshold"][o], c["axes"]["c_" + AX[o]], n + " " + o); near("choice.json: margin", e["margin"][o], c["axes"]["m_" + AX[o]], n + " " + o)
print("sets in choice.json: %d; clock and read end of all sets equal to mine: %s" % (len(CH["sets"]), "yes" if not bad else "see above"))
print("places of the wrong decisions in %d batches of test rows: %d wrong decisions, places and levels %s" % (nt, nw, "all equal" if not bad else "see above"))
print("\nfield: how many values, largest difference, where")
for f, (k, x, w) in big.items():
    print("  %-76s %4d  %.3e  %s" % (f, k, x, w))
print("\nbad:", bad)
