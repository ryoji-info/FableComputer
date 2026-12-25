# -*- coding: utf-8 -*-
"""Stage B, part B3: rate of a wave that is not in step with the pump, from the stored phasors of the second program (b_indep.json, run B's cell under law G).  Written 24 December 2026.  Processor.   writes b_indep_fit.json
Z(k) = a exp((r + i th) k) + b exp((r - i th) k), least squares over the carrier periods 8 to 39, every period weighted with exp(0.668 t)."""
import json
import os

import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__)); T = 0.24735 / 0.247350; out = []
for r in json.load(open(os.path.join(HERE, "b_indep.json"), encoding="utf-8"))["rows"]:
    if (r["cell"], r["law"]) != ("run_B", "G"):
        continue
    for s, a in zip(r["scales"], r["rate"]["Z"]):
        z = np.array(a[0]) + 1j * np.array(a[1]); k = np.arange(8, 40); y, g, best = z[8:40], np.exp(0.668 * k * T), None

        def rest(p):
            A = np.stack([np.exp((p[0] + 1j * p[1]) * (k - 8)), np.exp((p[0] - 1j * p[1]) * (k - 8))], 1); c = np.linalg.lstsq(A * g[:, None], y * g, rcond=None)[0]; e = (A @ c - y) * g; return np.concatenate([e.real, e.imag])
        for th in np.linspace(0.05, 3.1, 40):
            q = least_squares(rest, [-0.668, th]); best = q if best is None or q.cost < best.cost else best
        out.append(dict(cell="run_B", law="G", scale=s, cells=r["cells"], filter=r["filter"], rate_per_ps=float(best.x[0] / T), angle_per_period=float(best.x[1]), rest_share=float(2 * best.cost / (np.abs(y * g) ** 2).sum()))); print(out[-1])
json.dump(dict(what="second program, waves not in step with the pump", rows=out), open(os.path.join(HERE, "b_indep_fit.json"), "w", encoding="utf-8"))
