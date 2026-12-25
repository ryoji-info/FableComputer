# -*- coding: utf-8 -*-
"""Second sitting: which wave of the endless wired chain decays least?  Rings of N equal cells (all pumps in step), simple T cell, inner lengths x 0.95, zeta 0.45, 0.85 ps.
(1) ring of 4 whose cells start with the same small odd wave must repeat the ring of 1;  (2) start with a phase step of 180 degrees (+ - + -) must repeat the ring of 2 that starts with + -;  (3) random starts on rings of 1, 2, 3, 4, 6, 8: the best wave that each ring allows.
Printed: rate per ps (last 8 of 28 periods) and, from the wires at the last period, the 1-THz phase step from cell to cell and the sizes of the cells' waves."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chain import *

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
w = [r for r in json.load(open(os.path.join(HERE, "s70_u36_085.json")))["best"] if r["island"] == "28/6/50:T"][0]["row"]
gate, amp = w["dr"][0][0], w["dr"][0][2]
rng = np.random.default_rng(5)
RINGS = [("ring of 1", [1.0]), ("ring of 4, equal starts", [1.0] * 4), ("ring of 2, + -", [1.0, -1.0]), ("ring of 4, + - + -", [1.0, -1.0, 1.0, -1.0])] + [("ring of %d, random starts" % n, list(rng.normal(size=n))) for n in (2, 3, 4, 6, 8)]
t0, out = time.time(), []
for sc in (0.9, 1.0):
    R, S = [], []
    for name, sd in RINGS:
        base = len(R)
        S.append((name, base, len(sd)))
        for i, a in enumerate(sd):
            R.append(dict(stack=tuple(w["stack"]), len=(w["len"][0] * 0.95, w["len"][1] * 0.95, w["len"][2]), lev={"T": w["lev"]["T"]}, form="V", tau=TAU, Rc=57.2, zeta=0.45, to=base + (i + 1) % len(sd), seed=1e-4 * a, dr=[(gate, 2, amp * sc, 0.0, "cw")]))
    c = ChainRun("mirror", R, (20, 13, 7), envs={"cw": cw(4.0)})
    dx = torch.tensor(c.g.dx)
    logs = []

    def hook(per, Z, umax):
        ho, qo = 0.5 * (c.h - c.h.flip(0)), 0.5 * (c.q + c.q.flip(0))
        logs.append((dx * (c.mK * ho ** 2 + (0.5 * (qo[1:] + qo[:-1])) ** 2)).sum(0).numpy().copy())
        return False

    r = c.go(28, stop=hook)
    G = np.array(logs)
    t, U = c.odd()
    Z = phasor_at(t, U, t[-1])
    for name, b, n in S:
        g = 0.5 * np.log(G[:, b:b + n].sum(1))
        z = Z[b:b + n]
        step_deg = np.degrees(np.angle(np.roll(z, -1) / z)) if n > 1 else np.zeros(1)
        out.append(dict(scale=sc, ring=name, rate=float((g[-1] - g[-9]) / 8), speed=float(r["umax"][:, b:b + n].max()), steps=[float(v) for v in step_deg], sizes=[float(v) for v in np.abs(z) / np.abs(z).max()]))
        print("voltage x %.1f, %s: %.3f per ps (speed %.2f); phase steps %s; sizes %s" % (sc, name, out[-1]["rate"], out[-1]["speed"], "/".join("%.0f" % v for v in step_deg), "/".join("%.2f" % v for v in out[-1]["sizes"])), flush=True)
json.dump(out, open(os.path.join(HERE, "s91_modes.json"), "w"), indent=0)
print("%.0f s" % (time.time() - t0))
