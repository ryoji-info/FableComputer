# -*- coding: utf-8 -*-
"""An ESTIMATE, not a run: the wave for unequal bits of the held states against the noise that rule B gives at the drain (reference subagent, 23 December 2026).
   noise at one drain, rms per quadrature:  s(R) = 0.00384 k(0) sigma_T(R)/sigma_T(0)          without drift
                                            the same times k_drift(R)/k(R)                       with drift
   the difference of two such cells carries sqrt(2) s per quadrature.  Threshold half way: distance d = (unequal/2)/(sqrt(2) s) in units of that noise.
   chance of a wrong SUM per slot, amplitude read:  equal bits exp(-d^2/2),  unequal bits about Q(d);  with random bits half of each.
It leaves out: the switching edge, the memory of the slot before, the band of the tones, the noise of the driven cell, CARRY, and everything else that the codes' runs contain.
Reads held_ref.json, noise_ref.json; writes signal_noise.json and signal_noise_tables.md."""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
h, n = J("held_ref.json")["states"], J("noise_ref.json")
C = n["contacts_ohm_um"]
rt, k, kd = np.array(n["sigma_T"]["bits"]) / n["sigma_T"]["bits"][0], np.array(n["k_lin"]["half"]["bits"]), np.array(n["k_lin_drift_0p05975"]["bits"])
s = {"N": 0.00384 * k[0] * rt}
s["D"] = s["N"] * kd / k
N0 = 200 if any(x["cells"] == 200 for x in h) else 100
Q = lambda d: 0.5 * math.erfc(d / math.sqrt(2))
out, L = [], ["| R (ohm um) | design | published clock: unequal bits, d | strongest held clock with a speed of at most 0.386 | unequal bits there | largest speed | d | chance of a wrong SUM per slot |", "|---|---|---|---|---|---|---|---|"]
for i, R in enumerate(C):
    for d in "ND":
        x = [a for a in h if a["design"] == d and a["cells"] == N0 and a["form"] == "density" and a["R"] == R and a["unequal"][1] is not None]
        dist = lambda a: a["unequal"][1] / 2 / math.sqrt(2) / s[d][i]
        pub = [a for a in x if a["clock"] == (0.14 if d == "N" else 0.06)][0]
        ok = [a for a in x if a["speed"] <= 0.386]
        row = dict(R=R, design=d, noise_one_drain=s[d][i], published=dict(clock=pub["clock"], unequal=pub["unequal"][1], d=dist(pub), speed=pub["speed"]))
        if ok:
            b = max(ok, key=lambda a: a["unequal"][1])
            e = 0.5 * (math.exp(-dist(b) ** 2 / 2) + Q(dist(b)))
            row["best"] = dict(clock=b["clock"], unequal=b["unequal"][1], d=dist(b), speed=b["speed"], wrong=e, last_of_list=b["clock"] == max(a["clock"] for a in h if a["design"] == d))
            L.append("| %g | %s | %.4f, %.1f | %.3f%s | %.4f | %.3f | %.1f | %s |" % (R, d, pub["unequal"][1], dist(pub), b["clock"], " (end of the list)" if row["best"]["last_of_list"] else "", b["unequal"][1], b["speed"], dist(b), "%.0e" % e if e > 1e-12 else "below 1e-12"))
        else:
            L.append("| %g | %s | %.4f, %.1f | none | - | - | - | - |" % (R, d, pub["unequal"][1], dist(pub)))
        out.append(row)
json.dump(dict(note="Estimate, not a run; see signal_noise.py", grid_cells=N0, rows=out), open(os.path.join(HERE, "signal_noise.json"), "w"), indent=1)
open(os.path.join(HERE, "signal_noise_tables.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
