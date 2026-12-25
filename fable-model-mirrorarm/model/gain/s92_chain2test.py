# -*- coding: utf-8 -*-
"""Second sitting: tests of chain2.py (input gate of fixed length, crossed link) with the simple T cell, inner lengths x 0.95, zeta 0.45, all pumps in step, 57.2 ohm um.
(1) energy: ring of two with one crossed link, no losses, no pump, 20 ps;  (2) ring of two with one crossed link against the ring of four, start + 0 - 0;  (3) grids of 40, 63 and 84 cells per half, two smoothings."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chain2 import *

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
w = [r for r in json.load(open(os.path.join(HERE, "s70_u36_085.json")))["best"] if r["island"] == "28/6/50:T"][0]["row"]
gate, amp = w["dr"][0][0], w["dr"][0][2]
t0, out = time.time(), {}
base = dict(stack=tuple(w["stack"]), len=(w["len"][0] * 0.95, w["len"][1] * 0.95, w["len"][2]), lev={"T": w["lev"]["T"]}, zeta=0.45, Rc=57.2)

rr = ring_rows(dict(base, tau=1e9, Rc=0.0, pump=[(gate, 0.0, 0.0)]), 2, True, [1.0, 0.3])
for i, r in enumerate(rr):
    r.update(to=(i + 1) % 2, nu0=0.0, seed=1e-3 * r["seed"] / 1e-4)
cell.SMOOTH = 0.0
k = Chain2("mirror", rr, (20, 13, 7), envs={"cw": cw(4.0)}, dt_factor=0.5)
cell.SMOOTH = 0.2
dx, En = torch.tensor(k.g.dx), []


def energy(per, Z, umax):
    qm = 0.5 * (k.q[1:] + k.q[:-1])
    phi = k.mK * (k.h - k.hs0)
    U = k.wires(k.h, 0.0)                                                                                 # wires: own plate capacitance towards the top gate's side; the coupling energy sits in the sheet's phi against the shifted reference
    s = torch.zeros_like(k.h)
    s[:, k.dst] = k.cR * U[1][k.src] + k.cL * U[0][k.src]
    En.append(float((dx * (0.5 * k.mK * (k.h - k.hs0 + s) ** 2 + 0.5 * qm ** 2)).sum() + (0.5 * k.X * U ** 2).sum() - (dx * 0.5 * k.mK * s ** 2).sum() * 0.0))
    En[-1] = (En[-1], float((dx * (0.5 * k.mK * (k.h - k.hs0) ** 2 + 0.5 * qm ** 2)).sum() + (0.5 * k.X * U ** 2).sum()))
    return False


k.go(20, stop=energy)
En = np.array(En)
out["energy"] = En.tolist()
print("energy without losses, periods 1, 10, 20: %s of the first (sheet with its own potential + plate capacitance of the wires)" % "/".join("%.4f" % (En[i, 1] / En[0, 1]) for i in (0, 9, 19)), flush=True)

C = [("0.85 ps x 0.9", dict(base, tau=TAU, pump=[(gate, 0.9 * amp, 0.0)])), ("0.85 ps x 1.0", dict(base, tau=TAU, pump=[(gate, amp, 0.0)])), ("1.0 ps x 0.75", dict(base, tau=TAU / 0.85, pump=[(gate, 0.75 * amp, 0.0)]))]
for name, kw in (("ring of 2, one crossed link, 40 cells", {}), ("ring of 4, start + 0 - 0, 40 cells", dict(N=4, twist=False, seeds=[1.0, 0.0, -1.0, 0.0])), ("ring of 2 crossed, 63 cells", dict(m=(32, 20, 11))), ("ring of 2 crossed, 63 cells, a quarter of the smoothing", dict(m=(32, 20, 11), sm=0.05)), ("ring of 2 crossed, 84 cells", dict(m=(42, 27, 15), nper=20))):
    r = ring_rates([c for _, c in C], **kw)
    out[name] = r
    print("%s: %s; input gate %.1f nm | %.0f s" % (name, "  ".join("%s: %.3f (%.3f)" % (c[0], o["rate"], o["speed"]) for c, o in zip(C, r)), r[0]["covered"], time.time() - t0), flush=True)
    json.dump(out, open(os.path.join(HERE, "s92_chain2test.json"), "w"), indent=1)
