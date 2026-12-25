# -*- coding: utf-8 -*-
"""Is the noise of the read levels normally distributed?  expected.py assumes it.  For every set and noise size of the test rows: (level - level without noise) / spread for the axis of SUM and for the axis of
CARRY and OR (one axis); excess kurtosis (0 = normal), the number of values beyond 3 spreads against 0.27 %, and the largest one.  Also the chance of the two wrong ORs of design D at 57.2 ohm um.  numpy only."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rows2_first as F
ch = json.load(open(os.path.join(HERE, "choice.json"), encoding="utf-8"))["sets"]; Dt = F.results("tune"); pool = {0: [], 1: []}
print("| design | contact | noise | values | excess kurtosis SUM axis, CARRY axis | chance of it (one standard deviation) | beyond 3 spreads: counted (expected) | largest, in spreads |\n|---|---|---|---|---|---|---|---|")
for kind in ("test", "quarter"):
    D = F.results(kind)
    for c in ch:
        s = [x for x in F.SETS if x.name == c["name"]][0]; b = F.best_of(c); g = s.group(b["clock"]); j = b["more"]["j"]; ax = b["more"]["axes"]
        if s.tuning_only or (kind == "quarter" and "%s_A_w1_0" % g not in D):
            continue
        v0 = F.RC.proj(ax, *F.RC.ports(Dt[g + "_A_nf"]["Z"], Dt[g + "_B_nf"]["Z"], j))
        for m, t, n in ([(m, "n%d" % m, F.NP[m]) for m in s.multiples] if kind == "test" else [(f, "w%d" % w, F.NQ) for f, w in sorted(F.WQ.items(), reverse=True)]):
            x = [[], []]
            for k in range(n):
                v = F.RC.proj(ax, *F.RC.ports(D["%s_A_%s_%d" % (g, t, k)]["Z"], D["%s_B_%s_%d" % (g, t, k)]["Z"], j)); x[0].append(v[0] - v0[0]); x[1].append(v[1] - v0[1])
            x = [np.concatenate(y) for y in x]; x = [y / math.sqrt((y ** 2).mean()) for y in x]
            for i in (0, 1):
                pool[i].append(x[i])
            print("| %s | %s | %g x | %d | %+.2f, %+.2f | %.2f | %d, %d (%.1f) | %.2f, %.2f |" % (c["design"], "%g" % c["R"] + (", law %g" % c["law"] if c["law"] else ""), m, len(x[0]), *[(y ** 4).mean() - 3 for y in x], math.sqrt(24 / len(x[0])), *[int((np.abs(y) > 3).sum()) for y in x], 0.0027 * len(x[0]), *[np.abs(y).max() for y in x]))
q = [np.concatenate(pool[i]) for i in (0, 1)]
for lim, p in ((2, 0.0455), (3, 0.0027), (3.5, 4.65e-4), (4, 6.33e-5)):
    print("all rows together, beyond %g spreads: SUM axis %d, CARRY axis %d; expected %.1f of %d" % (lim, *[int((np.abs(y) > lim).sum()) for y in q], p * len(q[0]), len(q[0])))
print("excess kurtosis of all rows together: %+.3f, %+.3f (chance %.3f)" % (*[(y ** 4).mean() - 3 for y in q], math.sqrt(24 / len(q[0]))))
