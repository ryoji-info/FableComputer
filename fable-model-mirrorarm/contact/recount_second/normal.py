# -*- coding: utf-8 -*-
"""Extra check, not asked for: is the noise in the projections normal far out?  All test rows (steps 4 and 4b), every counted slot, z = (noisy v - noise-free v) / spread of its batch."""
import json, math, os
import numpy as np
import reader as R, recount as Q
HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, "recount_second.json"), encoding="utf-8")); T = json.load(open(os.path.join(HERE, "recount_second_details.json"), encoding="utf-8")); rows, _ = Q.read_files()
z = {o: [] for o in R.OUTPUTS}
for m, t in zip(M["sets"], T["sets"]):
    n = t["names_in_the_rows"][0]; c = m["chosen_clock"]; j = R.READ_ENDS.index(t["frozen_read_end"]); nf = {r["arm"]: r["Z"][:, j] for r in rows if r["set"] == n and r["clock"] == c and r["scale"] == 0}
    ax = R.axes(nf["A"], nf["B"]); v0 = R.project(ax, nf["A"], nf["B"])
    for x, y in zip(m["test"], t["test"]):
        P = Q.pairs_in([r for r in rows if r["set"] == n and r["what"] != "tune" and r["scale"] == x["noise_scale"]])
        for a, b in P.values():
            v = R.project(ax, a["Z"][:, j], b["Z"][:, j])
            for o in R.OUTPUTS:
                z[o].append((v[o] - v0[o]) / y["spread"][o])
z = {o: np.concatenate(z[o]) for o in z}
for o in ("SUM", "CARRY"):
    a = np.abs(z[o]); print("%s: %d values, mean %.4f, root mean square %.4f, kurtosis %.3f (normal: 3), largest %.2f" % (o, len(a), z[o].mean(), math.sqrt((z[o] ** 2).mean()), (z[o] ** 4).mean() / (z[o] ** 2).mean() ** 2, a.max()))
    print("   beyond   counted   expected for a normal distribution"); [print("   %.1f      %6d    %.1f" % (k, (a > k).sum(), len(a) * math.erfc(k / math.sqrt(2)))) for k in (1.0, 2.0, 2.5, 3.0, 3.5, 4.0)]