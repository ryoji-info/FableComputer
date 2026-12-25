# -*- coding: utf-8 -*-
"""Second sitting: growth just above every onset and the time it takes, from the stored scans (no new run).
Rates at 5, 10 and 20 % above the onset by straight lines between the scanned points; e-folding time 1/rate; growth of the wave in the window of the plan (11.59 ps).  Also the extreme values of s26 inside the ceiling.   usage: s32_buildup.py"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WIN, SLOT, CEIL, LIM = 11.59, 14.49, 0.429, 0.386
J = lambda f: json.load(open(os.path.join(HERE, f)))
out = []


def one(name, onset, scan, src):
    ok = [r for r in scan if not r["dead"] and r["rate"] is not None and math.isfinite(r["rate"])]
    P, G, U = [r["p"] for r in ok], [r["rate"] for r in ok], [r["urun"] for r in ok]
    d = dict(name=name, file=src, onset=onset)
    for f in (1.05, 1.10, 1.20):
        x = onset * f
        d["x%.2f" % f] = dict(p=x, rate=float(np.interp(x, P, G)), speed=float(np.interp(x, P, U))) if x <= P[-1] else None
    q = [r for r in ok if r["urun"] <= LIM]
    b = max(q, key=lambda r: r["rate"])
    d["best_inside_design_limit"] = dict(p=b["p"], rate=b["rate"], speed=b["urun"])
    out.append(d)
    f = lambda e: "      -      " if e is None else "%+.3f (%.2f) %5.1f ps x%5.1f" % (e["rate"], e["speed"], 1 / e["rate"] if e["rate"] > 0 else float("inf"), math.exp(e["rate"] * WIN))
    print("%-34s onset %.4f | +5 %%: %s | +10 %%: %s | +20 %%: %s | best inside design limit p %.2f: %s" % (name, onset, f(d["x1.05"]), f(d["x1.10"]), f(d["x1.20"]), b["p"], f(d["best_inside_design_limit"])))


print("rate per ps (speed), time for a factor e, growth in the window of 11.59 ps")
for r in J("s5_holdscan_m3.json"):
    if r["onset"]:
        one("%s %.2f ps %s" % ("/".join("%g" % v for v in r["stack"]), r["tau_ps"], r["contact"]), r["onset"], r["scan"], "s5_holdscan_m3.json")
for r in J("s22_half_m4.json"):
    if r["onset"]:
        one(r["name"], r["onset"], r["scan"], "s22_half_m4.json")
json.dump(out, open(os.path.join(HERE, "s32_buildup.json"), "w"), indent=0)
print()
s = J("s26_plan_slot_m3.json")
print("s26: largest sum/difference of opposite inputs %.1e" % max(r["opposite_001"] for r in s))
for st in ("5/5/5", "2/2/2"):
    for tau in (0.85, 0.40):
        for c in ("none", "c50", "c220"):
            q = [r for r in s if r["stack"] == st and abs(r["tau_ps"] - tau) < 1e-9 and r["contact"] == c]
            if q:
                g0 = next(r["best_001"] for r in q if r["p"] == 0)
                i = [r for r in q if r["speed"] <= CEIL and not r["dead"]]
                b, w = max(i, key=lambda r: r["best_001"]), min(i, key=lambda r: r["worst_001"])
                print("%s %.2f %-5s no pump %.2f | best %.2f = x %.2f at p %.2f (speed %.2f) | worst %.2f = 1/%.2f at p %.2f (speed %.2f) | p with speeds %s" % (st, tau, c, g0, b["best_001"], b["best_001"] / g0, b["p"], b["speed"], w["worst_001"], g0 / w["worst_001"], w["p"], w["speed"], " ".join("%.2f:%.2f" % (r["p"], r["speed"]) for r in q)))
