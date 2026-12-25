# -*- coding: utf-8 -*-
"""Second sitting: can a chain of cells that are each below their onset amplify as a whole?  Ring of N equal closed cells, each end wired to the outer S gate of the next cell (chain.py), steady 2-THz pump in every cell, pump phase theta later from cell to cell (N theta = multiple of 360 degrees): stands for an endless chain.
No input.  Small odd waves of different size in all cells at the start; rate = mean log decay per ps of the size of the whole odd wave (all cells together) over the last 8 of 28 periods.
By hand (rotating-wave estimate): wires that take and give no power cannot make the sum of the wave energies grow if every cell alone decays; the best rate of the chain is the best rate of one cell.
usage: s86_ring.py <file> <kind> <N> <zeta,...> <f,...> <theta,...> <scale,...> [tau=0.85] [Rc=57.2] [out=name]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chain import *

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
fn, kind, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
ZE, FF, TH, SC = ([float(v) for v in a.split(",")] for a in sys.argv[4:8])
opt = dict(a.split("=") for a in sys.argv[8:] if "=" in a)
b = [r for r in json.load(open(os.path.join(HERE, fn)))["best"] if r["island"] == kind][0]
b = b["cand"] if "cand" in b else dict(b["row"], pump=b["row"]["dr"])
gate, amp = b["pump"][0][0], b["pump"][0][2]
tau, Rc = TAU * float(opt.get("tau", 0.85)) / 0.85, float(opt.get("Rc", 57.2))
rng = np.random.default_rng(3)
C, R = [], []
for ze in ZE:
    for f in FF:
        for th in TH:
            for sc in SC:
                base = len(R)
                for i in range(N):
                    R.append(dict(stack=tuple(b["stack"]), len=(b["len"][0] * f, b["len"][1] * f, b["len"][2]), lev={"T": b["lev"]["T"]}, form="V", tau=tau, Rc=Rc, zeta=ze, to=base + (i + 1) % N, seed=1e-4 * rng.normal(), dr=[(gate, 2, amp * sc, th * i, "cw")]))
                C.append((ze, f, th, sc))
c = ChainRun("mirror", R, (20, 13, 7), envs={"cw": cw(4.0)})
g = c.g
dx = torch.tensor(g.dx)
logs = []


def hook(per, Z, umax):
    ho, qo = 0.5 * (c.h - c.h.flip(0)), 0.5 * (c.q + c.q.flip(0))
    e = (dx * (c.mK * ho ** 2 + (0.5 * (qo[1:] + qo[:-1])) ** 2)).sum(0) + c.X * (0.5 * c.mKl[1] * (ho[-1] - 0 * ho[-1])) ** 2
    logs.append(0.5 * np.log(e.numpy().reshape(-1, N).sum(1)))
    return False


t0 = time.time()
r = c.go(28, stop=hook)
G = np.array(logs)
um = r["umax"].max(0).reshape(-1, N).max(1)
dead = (~np.isnan(r["dead"])).reshape(-1, N).any(1)
out = []
for i, (ze, f, th, sc) in enumerate(C):
    rate = float((G[-1, i] - G[-9, i]) / 8)
    out.append(dict(zeta=ze, f=f, theta=th, scale=sc, rate=rate if not dead[i] else None, speed=float(um[i]), dead=bool(dead[i])))
for ze in ZE:
    for sc in SC:
        for f in FF:
            print("zeta %.2f, voltage x %.2f, inner lengths x %.2f: " % (ze, sc, f) + "  ".join("theta %d: %s" % (o["theta"], "fails" if o["dead"] else "%.3f (%.2f)" % (o["rate"], o["speed"])) for o in out if o["zeta"] == ze and o["scale"] == sc and o["f"] == f), flush=True)
ok = [o for o in out if not o["dead"]]
for lim in (0.36, 0.386, 0.429, 9.0):
    q = [o for o in ok if o["speed"] <= lim]
    if q:
        k = max(q, key=lambda o: o["rate"])
        print("best rate with speed up to %.3f: %.3f (speed %.2f) at %s" % (lim, k["rate"], k["speed"], {a: k[a] for a in ("zeta", "f", "theta", "scale")}))
json.dump(dict(file=fn, kind=kind, N=N, tau_ps=float(opt.get("tau", 0.85)), Rc=Rc, rows=out), open(os.path.join(HERE, "s86_%s.json" % opt.get("out", "ring")), "w"), indent=0)
print("%.0f s" % (time.time() - t0))
