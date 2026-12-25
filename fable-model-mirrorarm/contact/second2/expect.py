# -*- coding: utf-8 -*-
"""Are the counts of wrong outputs what the measured spread lets one expect?  For every test of result_second.json: the noise-free value of every counted slot at the frozen axes, its distance to the threshold, and the
spread measured in the test give the expected number of wrong SUM, CARRY and OR, if the noise at the output has a normal distribution with that spread in every slot.  A check of the reading and of the counts, not a result
of its own: 16 slots x number of pairs are not independent draws of a new half adder, and the spread is not exactly the same in every slot.
usage: python expect.py"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import drive2 as D2

R = D2.R; rec = D2.load(HERE, "result_second.json"); fz = D2.frozen(); NF = {}
for f in D2.files():
    if f.startswith("tune"):
        for r in D2.load(D2.OUT, f)["rows"]:
            if r["scale"] == 0:
                z = np.array(r["Z"], float); NF[r["set"], r["clock"], r["arm"]] = (z[..., 0] + 1j * z[..., 1]).T
P = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
g = lambda x: "%.1f" % x if x >= 10 else "%.2f" % x
print("| set | noise | counted wrong SUM / CARRY / OR | expected from the spread | counted together | expected together | slots |\n|---|---|---|---|---|---|---|"); chi = []
for s in rec["sets"]:
    for y in s["test"]:
        c = fz[s["set"]]; ax = c["axes"]; v = R.proj(ax, *R.ports(NF[s["set"], c["clock"], "A"], NF[s["set"], c["clock"], "B"], c["j"])); e = []
        for i, (o, cc, hi) in enumerate((("SUM", ax["c_S"], R.MNE), ("CARRY", ax["c_C"], R.M11), ("OR", ax["c_O"], R.MANY))):
            sg = y["spread"][o]; p = []
            for x, h in zip(v[i], hi):
                above = (1 - P((cc - x) / sg) + P((-cc - x) / sg)) if o == "SUM" else 1 - P((cc - x) / sg)                 # chance that the decision says 1
                p.append(1 - above if h else above)
            e.append(y["pairs"] * sum(p))
        w = [y["wrong"][o] for o in D2.OUTPUTS]; chi += [(a, b) for a, b in zip(w, e)]
        print("| `%s` | %g x | %d / %d / %d | %s | %d | %s | %d |" % (s["set"], y["noise_scale"], *w, " / ".join(map(g, e)), sum(w), g(sum(e)), y["slots"]))
n, m = sum(a for a, _ in chi), sum(b for _, b in chi); big = [(a - b) / math.sqrt(b) for a, b in chi if b >= 5]
print("\nall tests together: %d wrong outputs counted, %.1f expected; in the %d counts with 5 or more expected the difference in units of the square root of the expected number is between %.1f and %.1f, root mean square %.2f" % (n, m, len(big), min(big), max(big), math.sqrt(np.mean(np.square(big)))) if big else "all tests together: %d counted, %.1f expected" % (n, m))
