# -*- coding: utf-8 -*-
"""How far F of 64 pairs (and of the 8 tuning pairs) varies by chance: pairs drawn again with replacement, 300 times.  Processor."""
import json, os
import numpy as np
import rows2 as R

ch = json.load(open(os.path.join(R.HERE, "choice2.json"), encoding="utf-8"))["sets"]; rng = np.random.default_rng(1)
print("| set | smaller F of the 64 pairs | one standard deviation by drawing pairs again | in % | smaller F of the 8 tuning pairs | one standard deviation | in % |\n|---|---|---|---|---|---|---|")
for c in ch:
    b = [x for x in c["clocks"] if x["clock"] == c["chosen_clock"]][0]; g = "%s_c%.3f" % (c["name"], c["chosen_clock"]); j, ax = b["more"]["j"], b["more"]["axes"]; T, N = R.results("tune", c["name"]), R.results("test", c["name"])
    p0 = R.RC.ports(T[g + "_A_nf"]["Z"], T[g + "_B_nf"]["Z"], j); out = []
    for D, m, n in ((N, "n", 64), (T, "t", 8)):
        P = [R.RC.ports(D["%s_A_%s1_%d" % (g, m, k)]["Z"], D["%s_B_%s1_%d" % (g, m, k)]["Z"], j) for k in range(n)]; f = lambda idx: min(R.RC.count(ax, p0, [P[i] for i in idx])["F"][:2])
        v = np.array([f(rng.integers(0, n, n)) for _ in range(300)]); out += [f(range(n)), v.std(), 100 * v.std() / v.mean()]
    print("| %s | %.2f | %.2f | %.1f | %.2f | %.2f | %.1f |" % (c["name"], *out))
