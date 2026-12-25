# -*- coding: utf-8 -*-
"""R6, beyond the brief: the same estimate if the clock were ONE VOLTAGE on the top gate instead of one swing of the density (reference subagent, second part, 23 December 2026).  Light, no run.
Wave: that of predictions.json times the ratio 'one voltage over Part VI's clock' of the held states of held_swing.py (same contact, same bits; between two clocks interpolated).
Noise: the same as in predictions.json, with the factor of R5 (inferred: the noise with the clock on was not run for this form of the clock).  Only wrong SUMs, at the clock that is expected for Part VI's form.
Writes predictions_voltage.json and .md."""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda n: json.load(open(os.path.join(HERE, n), encoding="utf-8"))
p = J("predictions.json")
sw = {}
for d in "ND":
    for r in J("held_swing_%s.json" % d)["rows"]:
        sw[d, r["R"], r["law"], r["clock"], r["swing"]] = r["unequal"]
Q = lambda d: 0.5 * math.erfc(d / math.sqrt(2))


def wrong(D, s0, s1):
    r2 = math.sqrt(2)
    return 0.25 * (2 * Q(D / 2 / (r2 * s0)) + 2 * Q(D / 2 / (r2 * s1)) + 2 * Q(D / 2 / math.hypot(s0, s1)))


f2 = lambda v: "%.0f" % v if v >= 10 else "%.1f" % v if v >= 0.95 else "%.2f" % v if v >= 0.01 else "0.00"
out, L = [], ["| set, clock | wave for unequal bits: one voltage over Part VI's clock | d: Part VI's clock / one voltage | wrong SUM expected in 1,024 slots at noise 1, with the factor: Part VI's clock / one voltage |", "|---|---|---|---|"]
for r in p["sets"]:
    if r["R"] in (0, 20) or r["rule"] != "B":
        continue
    A = r["expected_choice"]
    c = [x for x in r["clocks"] if x["clock"] == A][0]
    cl = sorted({k[3] for k in sw if k[0] == r["design"]})
    q = float(np.interp(A, cl, [sw[r["design"], r["R"], r["law"], a, "voltage"] / sw[r["design"], r["R"], r["law"], a, "uniform"] for a in cl]))
    s = c["with"]["noise_one_cell"]
    a, b = 1024 * wrong(c["unequal"], *s), 1024 * wrong(q * c["unequal"], *s)
    assert abs(a - r["expected_wrong_SUM_of_1024"]["noise1"]["with"]) < 1e-9 * max(a, 1e-9) + 1e-12
    out.append(dict(design=r["design"], R=r["R"], law=r["law"], clock=A, ratio=q, d=[c["with"]["d"], q * c["with"]["d"]], wrong_SUM_in_1024=[a, b]))
    L.append("| %s, %g%s, %.3f | %.2f | %.2f / %.2f | %s / %s |" % (r["design"], r["R"], "" if r["law"] == 0 else ", a = %g" % r["law"], A, q, c["with"]["d"], q * c["with"]["d"], f2(a), f2(b)))
json.dump(dict(note="meaning: predictions_voltage.py", rows=out), open(os.path.join(HERE, "predictions_voltage.json"), "w"), indent=1)
open(os.path.join(HERE, "predictions_voltage.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
