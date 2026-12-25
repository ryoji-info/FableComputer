# -*- coding: utf-8 -*-
"""Extra check, not asked for: the counted wrong outputs against the number that the measured spread predicts if the noise in the projection follows a normal distribution.
Slot by slot: noise-free level of the slot, threshold, spread of the batch.  Inferred, not run.  A misread batch would show as a count far from its expectation."""
import json, math, os
import numpy as np
import reader as R, recount as Q
HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, "recount_second.json"), encoding="utf-8")); T = json.load(open(os.path.join(HERE, "recount_second_details.json"), encoding="utf-8")); rows, _ = Q.read_files()
P = lambda x: 0.5 * math.erfc(-x / math.sqrt(2)); out = []; z = []
print("| set | noise | wrong S / C / O, counted | expected from the spread | expected in all | chance of none at all |\n|---|---|---|---|---|---|")
for m, t in zip(M["sets"], T["sets"]):
    n = t["names_in_the_rows"][0]; c = m["chosen_clock"]; j = R.READ_ENDS.index(t["frozen_read_end"]); nf = {r["arm"]: r["Z"][:, j] for r in rows if r["set"] == n and r["clock"] == c and r["scale"] == 0}
    ax = R.axes(nf["A"], nf["B"]); v0 = R.project(ax, nf["A"], nf["B"])
    for x, y in zip(m["test"], t["test"]):
        e = {}
        for o in R.OUTPUTS:
            s, th = y["spread"][o], ax[o]["c"]; q = 0.0
            for v, tr in zip(v0[o], R.TRUTH[o]):
                over = (1 - P((th - v) / s)) + (P((-th - v) / s) if o == "SUM" else 0.0)      # chance that the output reads 1
                q += (1 - over) if tr else over
            e[o] = q * x["pairs"]
        tot = sum(e.values()); out.append(dict(set=n, noise_scale=x["noise_scale"], counted=x["wrong"], expected=e))
        for o in R.OUTPUTS:
            if e[o] > 3:
                z.append(((x["wrong"][o] - e[o]) / math.sqrt(e[o]), n, x["noise_scale"], o))
        print("| %s | %g x | %s | %s | %.2f | %s |" % (n, x["noise_scale"], " / ".join(str(x["wrong"][o]) for o in R.OUTPUTS), " / ".join("%.2f" % e[o] for o in R.OUTPUTS), tot, "%.0f %%" % (100 * math.exp(-tot)) if tot < 5 else "-"))
a = np.array([q[0] for q in z]); print("\n%d counts with an expectation above 3: (counted - expected) / root of expected: mean %.2f, root mean square %.2f, largest %s" % (len(a), a.mean(), math.sqrt((a ** 2).mean()), max(z, key=lambda q: abs(q[0]))))
json.dump(out, open(os.path.join(HERE, "expected.json"), "w"), indent=1)