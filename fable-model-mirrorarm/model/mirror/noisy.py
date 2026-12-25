# -*- coding: utf-8 -*-
"""Rows of 17 slots with thermal noise in this lane's own program, read by the rules of Appendix C (lane C).  Used for the predictions and to test a design; not a run of lanes A or B.
usage: noisy.py <in.json> <out.json> <cells per half> <pairs per noise scale> <seed> <scales, comma list> [tune]
in.json: list of {"name": .., "geom": "mirror"|"quarter", "design": .. (mirror) or "row": .. (quarter, levels as pairs)}
Read: terminal potential over m K, times 1/(1 + nu^ s/(m^2 K)) at the carrier = density at the wall that belongs to the wave; noise-free pair read the same way.  Quarter cell: pressure form of the source end."""
import json
import os
import sys
import time

import numpy as np
import torch

torch.set_num_threads(int(os.environ.get("LANE_THREADS", "1")))
from des import *            # noqa
import rules

L = json.load(open(sys.argv[1]))
N, NP, seed = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
scales = [float(v) for v in sys.argv[6].split(",")]
WID = 0.686
CF = 1 / (1 + NU0 * 1j * W0 / (1 + 1j * W0 * TEE) / MK1)
res, t0 = [], time.time()
for x in L:
    geom = x.get("geom", "mirror")
    base = row_of(x["design"]) if geom == "mirror" else dict(x["row"])
    rows, th = [], []
    for sc in [0.0] + sum([[s] * NP for s in scales], []):
        for arm in (0, 1):
            rows.append(rules.rows_of(base, arm))
            th.append(THETA1 / WID * sc * sc)
    o = run(rows, N=N, geom=geom, nslot=17, theta=np.array(th), seed=seed, pressure_end=geom == "quarter")
    # factor for the outer level: the correction uses m K at the wall of a density of 1; for shifted outer gates it is taken per bit
    Z = o["Zt"] * CF
    ZA, ZB = Z[0::2], Z[1::2]
    um = np.maximum(o["umax"][0::2], o["umax"][1::2])
    rec = dict(name=x["name"], geom=geom, design=x.get("design"), row=x.get("row"), cells=N, pairs=NP, seed=seed, scales=scales, umax_quiet=float(um[0]), dead=int(np.isfinite(o["dead"]).sum()), per_read=[])
    for j in range(5):
        ax = rules.axes(ZA[0, 1:, j], ZB[0, 1:, j])
        e = dict(read=READS[j], margin={k: float(ax[k]["m"]) for k in ax})
        for i, sc in enumerate(scales):
            s = slice(1 + i * NP, 1 + (i + 1) * NP)
            e["scale %g" % sc] = dict(rules.decide(ax, ZA[s, 1:, j], ZB[s, 1:, j]), umax=float(um[s].max()))
        rec["per_read"].append(e)
    best = max(range(5), key=lambda j: min(rec["per_read"][j]["scale %g" % scales[0]][k]["F"] for k in ("SUM", "CARRY")) if min(rec["per_read"][j]["margin"].values()) > 0 else -1)
    rec["best_read"] = best
    # wave for unequal bits and noise of one arm along the SUM axis and across it
    z = np.concatenate([ZA[0, 1:, best], ZB[0, 1:, best]])
    bit = np.concatenate([rules.AB[:, 0], rules.AB[:, 1]])
    rec["wave_unequal"] = float(abs(z[bit == 1].mean() - z[bit == 0].mean()))
    for i, sc in enumerate(scales):
        s = slice(1 + i * NP, 1 + (i + 1) * NP)
        d = np.concatenate([ZA[s, 1:, best] - ZA[0, 1:, best], ZB[s, 1:, best] - ZB[0, 1:, best]], 1)
        a = np.angle(z[bit == 1].mean() - z[bit == 0].mean())
        for b in (0, 1):
            p = d[:, bit == b] * np.exp(-1j * a)
            rec.setdefault("noise_one_arm", {})["scale %g bit %d" % (sc, b)] = dict(along=float(np.sqrt((p.real ** 2).mean())), across=float(np.sqrt((p.imag ** 2).mean())))
    res.append(rec)
    b = rec["per_read"][best]
    for sc in scales:
        q = b["scale %g" % sc]
        print("%-26s read %.3f D %.4f margin %.4f | noise %g: wrong %d %d %d of %d, F %.2f %.2f %.2f, lowest %.2f %.2f %.2f, speed quiet %.3f noisy %.3f | one arm along/across bit 0 %.5f %.5f bit 1 %.5f %.5f | lost rows %d  %.0f s" % (
            x["name"], READS[best], rec["wave_unequal"], b["margin"]["SUM"], sc, q["SUM"]["wrong"], q["CARRY"]["wrong"], q["OR"]["wrong"], 16 * NP, q["SUM"]["F"], q["CARRY"]["F"], q["OR"]["F"],
            q["SUM"]["lowest"], q["CARRY"]["lowest"], q["OR"]["lowest"], rec["umax_quiet"], q["umax"], *(rec["noise_one_arm"]["scale %g bit %d" % (sc, bb)][k] for bb in (0, 1) for k in ("along", "across")), rec["dead"], time.time() - t0), flush=True)
    json.dump(res, open(sys.argv[2], "w"), indent=1)
