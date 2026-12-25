# -*- coding: utf-8 -*-
"""Second sitting: the one-slot output of the closed cells once more with the SECOND program (half.py: even state nonlinear, odd wave exactly linearised).  Changed in memory only: the pump runs inside the plan's window, the odd wave starts at zero,
is driven by the odd input voltage on the outer S gates (form V, inside the window) and is not scaled back.  Output as in s66_slot_closed.py: odd wave at the end wall minus what the gates ask for, phasor over the period that ends at 38.864, best and worst input phase.
usage: s88_slot_half.py <file> <kind> [...]"""
import json
import math
import os
import sys
import time
import types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exchange
from cell import window

src = exchange.src
for a, b in (("        E = 1.0 if t >= self.ramp else 0.5 * (1 - math.cos(math.pi * t / self.ramp))\n", "        E = window(t, 1)\n"),
             ("        ph, ph1 = mK * h, mK * h1\n", "        ph, ph1 = mK * h, mK * h1\n        ph1 -= self.in1 * (window(t, 1) * (math.sin(self.w0 * t) * self.cs + math.cos(self.w0 * t) * self.sn))\n"),
             ("        for k in (3, 4, 5):\n            y[k] /= nn\n", ""),
             ("            bud = {} if budget else None\n", "            bud = {} if budget else None\n            self.raw.append((t, 1.5 * y[3][-1] - 0.5 * y[3][-2] - self.dem * window(t, 1) * (math.sin(w0 * t) * self.cs + math.cos(w0 * t) * self.sn)))\n")):
    assert src.count(a) == 1, (src.count(a), a)
    src = src.replace(a, b)
H = types.ModuleType("half_slot")
H.__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "half.py")
H.window = window
exec(compile(src, "half.py driven in one slot", "exec"), H.__dict__)
np = H.np
HERE = os.path.dirname(os.path.abspath(__file__))
t0, out = time.time(), []
for kind in sys.argv[2:]:
    w = [b["row"] for b in json.load(open(os.path.join(HERE, sys.argv[1])))["best"] if b["island"] == kind][0]
    for n, sm in ((63, 0.2), (105, 0.05)):
        rows, sc = [], (0.0, 0.9, 1.0)
        for s in sc:
            for ph in (0.0, 90.0):
                rows.append(dict(stack=tuple(w["stack"]), len=tuple(w["len"]), lev=w["lev"], form="V", tau=w["tau"], dr=[(e, k, a * s, p, "cw") for e, k, a, p, _ in w["dr"]]))
        c = H.Half(rows, n=n, sm=sm)
        c.cs, c.sn = np.array([1.0, 0.0] * len(sc)), np.array([0.0, 1.0] * len(sc))
        c.in1 = np.stack([c.We("So", c.xc, b) for b in range(c.B)], 1) * c.KS                         # potential per unit input (right half; the left half has the other sign)
        mKe = np.sqrt(c.hs[-1]) * H.K_of(c.hs[-1], np.array([H.stack_g(r["stack"])[0] for r in rows]))
        c.dem = c.KS / mKe
        for k in (3, 4, 5):
            c.y[k][:] = 0.0
        c.raw = []
        with np.errstate(all="ignore"):
            U = np.array([c.period(rec=True)[1] for _ in range(10)])
        t, y = np.array([r[0] for r in c.raw]), np.array([r[1] for r in c.raw])
        q = (t > 38.864 - 1 / c.f0 + 1e-9) & (t <= 38.864 + 1e-9)
        Z = 2j * (y[q] * np.exp(-1j * c.w0 * t[q])[:, None]).mean(0)
        for i, s in enumerate(sc):
            a, b = Z[2 * i], Z[2 * i + 1]
            g = np.linalg.svd(np.array([[a.real, b.real], [a.imag, b.imag]]), compute_uv=False)
            out.append(dict(kind=kind, cells=n, sm=sm, scale=s, best=float(g[0]), worst=float(g[1]), speed=float(U[:, 2 * i].max())))
            print("%s, half.py, %d cells, smoothing %.2f, voltage x %.1f: output per input best %.2f worst %.2f (speed of the pumped state %.2f)" % (kind, n, sm, s, g[0], g[1], out[-1]["speed"]), flush=True)
json.dump(out, open(os.path.join(HERE, "s88_%s" % sys.argv[1]), "w"), indent=0)
print("%.0f s" % (time.time() - t0))
