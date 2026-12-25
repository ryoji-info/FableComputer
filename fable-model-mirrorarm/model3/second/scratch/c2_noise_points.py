# -*- coding: utf-8 -*-
"""How the noise of the read depends on the levels: per value of x_A and x_B the standard deviation of the error of the read (units of v_unit), the largest errors one by one, kurtosis.  Reads stored rows only."""
import os; import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
import c2_analogue as Q, c2_count as K

D = Q.stored(); C = Q.cases()
for name, ci, v, sc in [(n, c, v, s) for n in ("Q3-85", "Q3-40", "Q2-85", "Q2-40", "Q3S-85", "Q3S-40") for c in range(len(Q.CASE[Q.kind_of(n)])) for v in Q.VARIANTS[Q.kind_of(n)] for s in (1, 2)]:
    d = K.analogue_rows(D, name, ci, v, sc)
    if d is None:
        continue
    w, sB = Q.CASE[Q.kind_of(name)][ci]; c = C[Q.arm_of(name), Q.friction_of(name), w, sB, v]; s, y = K.read_pair(d, c); k = d["counted"] & d["ok"]; e = s - y
    if v == "uncorrected":
        # remove the systematic part of every point
        for p in {(a, b) for a, b in zip(d["x"][:, 0][k], d["x"][:, 1][k])}:
            m = k & (d["x"][:, 0] == p[0]) & (d["x"][:, 1] == p[1]); e[m] -= e[m].mean()
    X = sorted(set(d["x"][:, 0][k])); sd = lambda m: float(e[m].std()); z = (e[k] - e[k].mean()) / e[k].std()
    print("%s w %.1f %+d %s scale %d: sd %.5f, excess kurtosis %.2f, skewness %.2f" % (name, w, sB, v, sc, e[k].std(), (z ** 4).mean() - 3, (z ** 3).mean()))
    print("    sd against x_A: ", "  ".join("%+.2f: %.4f" % (x, sd(k & (d["x"][:, 0] == x))) for x in X)); print("    sd against x_B: ", "  ".join("%+.2f: %.4f" % (x, sd(k & (d["x"][:, 1] == x))) for x in X))
    o = np.argwhere(k & (np.abs(e) > 4 * e[k].std()))
    for g, j in o[:6]:
        r = d["rows"][g]; print("    error %+.4f (%.1f sd) at group %d slot %d, point (%+g, %+g), point before (%+g, %+g); u of the arms %s; density_min of the rows in this slot %s" % (e[g, j], e[g, j] / e[k].std(), g, j, d["x"][g, 0, j], d["x"][g, 1, j], d["x"][g, 0, j - 1], d["x"][g, 1, j - 1], [round(float(Q.TB.Tables()[r[i]["arm_type"], r[i]["W_over_W0"], r[i]["friction_ps"]].u(r[i]["y"][j, 1]) - r[i]["x"][j] * (1 if i == 0 else sB) * c["g"][i]), 4) for i in (0, 1)], [r[i]["density_min_slots"][j] for i in (0, 1)]))
