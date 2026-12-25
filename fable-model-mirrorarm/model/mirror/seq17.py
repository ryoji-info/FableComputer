# -*- coding: utf-8 -*-
"""C2, second sitting: noise-free pairs of rows (17 slots, switching bits) with the program mir2.py and the read of the plan's part A beside Part VI's y (lane C).
usage: seq17.py <in.json: list of {"name","design"}> <out.json> <cells per half> [every]"""
import json, os, sys, time
import numpy as np
import torch
torch.set_num_threads(int(os.environ.get("LANE_THREADS", "1")))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from des import *            # noqa
import mir2, rules

L = json.load(open(sys.argv[1]))
N = int(sys.argv[3])
EV = int(sys.argv[4]) if len(sys.argv) > 4 else 2
NH = NU0 * 1j * W0 / (1 + 1j * W0 * TEE)
bits = np.array(SEQ)                                                        # [17, 2]


def wall(level):
    """factors that turn V/(m K) into a density at an end with the level given: the plan's m (K + nu^ s) and the exact m K + nu^ s / m"""
    hs = 1 + level
    K = float(K_of(hs, G_S))
    return 1 / (1 + NH / K), 1 / (1 + NH / (K * hs))


rows = [rules.rows_of(row_of(x["design"]), arm) for x in L for arm in (0, 1)]
t0 = time.time()
o = mir2.run(rows, N=N, nslot=17, every=EV)
out = []
for i, x in enumerate(L):
    d = x["design"]
    f = [wall(v) for v in d["So"]]
    Zs = {}
    for kind in ("y", "plan", "exact"):
        z = [o["Z" if kind == "y" else "Zt"][2 * i + arm].copy() for arm in (0, 1)]
        if kind != "y":
            for arm in (0, 1):
                for s in range(17):
                    z[arm][s] = z[arm][s] * f[bits[s, arm]][0 if kind == "plan" else 1]
        Zs[kind] = z
    rec = dict(name=x["name"], design=d, umax=float(max(o["umax"][2 * i:2 * i + 2])), uslot=o["uslot"][2 * i:2 * i + 2].tolist(), umax_x_nm=o["umax_x_nm"][2 * i:2 * i + 2].tolist(), hmin=float(min(o["hmin"][2 * i:2 * i + 2])),
               dead=[None if np.isnan(v) else float(v) for v in o["dead"][2 * i:2 * i + 2]], reads={})
    for kind, (ZA, ZB) in Zs.items():
        q = rules.quiet(ZA, ZB)
        z = [np.concatenate([ZA[1:, j], ZB[1:, j]]) for j in range(5)]
        b = np.concatenate([rules.AB[:, 0], rules.AB[:, 1]])
        m = [(v[b == 0].mean(), v[b == 1].mean()) for v in z]
        rec["reads"][kind] = dict(margins=q, Z0=[[a.real, a.imag] for a, _ in m], Z1=[[c.real, c.imag] for _, c in m], D=[float(abs(c - a)) for a, c in m],
                                  memory=[float(max(np.abs(v[b == 0] - a).max(), np.abs(v[b == 1] - c).max()) / abs(c - a)) for v, (a, c) in zip(z, m)],
                                  ZA=[[[v.real, v.imag] for v in s] for s in ZA], ZB=[[[v.real, v.imag] for v in s] for s in ZB])
    out.append(rec)
    a, c = rec["reads"]["y"], rec["reads"]["plan"]
    e = rec["reads"]["exact"]
    j = 1
    print("%-14s A %.3f: D %.4f (read of the plan %.4f, exact %.4f) sizes %.3f %.3f memory %.4f | margins SUM %.4f CARRY %.4f OR %.4f (plan's read %.4f %.4f %.4f) | umax %.4f at %s hmin %.2f dead %s | largest difference plan's read - y %.4f, exact - y %.4f" % (
        x["name"], d["A"], a["D"][j], c["D"][j], e["D"][j], abs(complex(*a["Z0"][j])), abs(complex(*a["Z1"][j])), a["memory"][j], *(a["margins"][j][k] for k in ("SUM", "CARRY", "OR")), *(c["margins"][j][k] for k in ("SUM", "CARRY", "OR")),
        rec["umax"], np.round(rec["umax_x_nm"], 1), rec["hmin"], rec["dead"], max(np.abs(Zs["plan"][q][1:, j] - Zs["y"][q][1:, j]).max() for q in (0, 1)), max(np.abs(Zs["exact"][q][1:, j] - Zs["y"][q][1:, j]).max() for q in (0, 1))), flush=True)
print("%d cells per half, %d steps per period, %.0f s" % (N, o["npp"], time.time() - t0))
json.dump(dict(cells=N, npp=o["npp"], every=EV, seconds=time.time() - t0, made=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(sys.argv[2], "w"), indent=1)
