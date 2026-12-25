# -*- coding: utf-8 -*-
"""Second sitting: grid study of the endless wired chain (chain2.py, ring of two with one crossed link = 90 degrees from cell to cell).  Simple T cell, inner lengths x 0.95, zeta 0.45.
Prints rate per ps, its spread over the last 8 periods, the highest speed in the last period and its place (nm from the middle; the end wall is at the half length), for 40, 63, 84, 126 and 168 cells per half.
usage: s97_gridstudy.py [cells, ...]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chain2 import *

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
M = {40: (20, 13, 7), 63: (32, 20, 11), 84: (42, 27, 15), 126: (64, 40, 22), 168: (84, 54, 30)}
w = [r for r in json.load(open(os.path.join(HERE, "s70_u36_085.json")))["best"] if r["island"] == "28/6/50:T"][0]["row"]
gate, amp = w["dr"][0][0], w["dr"][0][2]
C = [(0.85, 0.75), (0.85, 0.9), (1.0, 0.75), (1.2, 0.75)]
t0, out = time.time(), []
for n in [int(a) for a in sys.argv[1:]] or list(M):
    R = []
    for tau, sc in C:
        rr = ring_rows(dict(stack=tuple(w["stack"]), len=(w["len"][0] * 0.95, w["len"][1] * 0.95, w["len"][2]), lev={"T": w["lev"]["T"]}, zeta=0.45, Rc=57.2, tau=TAU * tau / 0.85, pump=[(gate, amp * sc, 0.0)]), 2, True, [1.0, 0.3])
        base = len(R)
        for i, r in enumerate(rr):
            r["to"] = base + (i + 1) % 2
        R += rr
    k = Chain2("mirror", R, M[n], envs={"cw": cw(4.0)})
    dx, logs = torch.tensor(k.g.dx), []

    def hook(per, Z, umax):
        ho, qo = 0.5 * (k.h - k.h.flip(0)), 0.5 * (k.q + k.q.flip(0))
        logs.append(0.5 * np.log((dx * (k.mK * ho ** 2 + (0.5 * (qo[1:] + qo[:-1])) ** 2)).sum(0).numpy().reshape(-1, 2).sum(1)))
        return False

    r = k.go(24, stop=hook)
    G = np.array(logs)
    for i, (tau, sc) in enumerate(C):
        d = np.diff(G[-9:, i])
        u = r["umax"][-1, 2 * i:2 * i + 2]
        j = 2 * i + int(np.argmax(u))
        out.append(dict(cells=n, tau_ps=tau, scale=sc, rate=float(d.mean()), spread=float(np.ptp(d)), speed_last=float(u.max()), speed_all=float(r["umax"][:, 2 * i:2 * i + 2].max()), place_nm=float(r["uat"][-1, j])))
    print("%d cells: %s; half length %.0f nm | %.0f s" % (n, "  ".join("%.2f ps x %.2f: %.3f +- %.3f, speed %.3f at %.0f nm (highest of all periods %.3f)" % (o["tau_ps"], o["scale"], o["rate"], o["spread"] / 2, o["speed_last"], o["place_nm"], o["speed_all"]) for o in out[-len(C):]), k.g.L[0] * LU, time.time() - t0), flush=True)
    json.dump(out, open(os.path.join(HERE, "s97_gridstudy.json"), "w"), indent=0)
