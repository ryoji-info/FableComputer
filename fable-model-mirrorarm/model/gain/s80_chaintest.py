# -*- coding: utf-8 -*-
"""Second sitting: tests of chain.py.
(1) load -> 0 gives cell.py's numbers (one slot of the simple T cell);   (2) grid: loaded cell in one slot on 42, 63, 84, 105 cells per half, with and without pump;
(3) two and three wired cells without friction, viscosity, smoothing: does the energy stay (coupling works both ways)?"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chain import *

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
w = {b["island"]: b["row"] for b in json.load(open(os.path.join(HERE, "s70_u36_085.json")))["best"]}["28/6/50:T"]
st, ln, lev, a = tuple(w["stack"]), tuple(w["len"]), w["lev"], w["dr"][0][2]
win = {"win": lambda t: window(t, 1), "cw": cw(4.0)}
sf = shift_factor(st)


def rows(ln, pump, **k):
    return [dict(stack=st, len=ln, lev=lev, form="V", dr=[("T", 2, a * pump, 0.0, "win"), ("SoR", 1, 0.01, p, "win"), ("SoL", 1, -0.01, p, "win")], **k) for p in (0.0, 90.0)]


t0 = time.time()
L3 = [(ln, 0.0), (ln, 1e-9), (ln, 1.0), (tuple(x * 0.9 for x in ln[:2]) + (ln[2],), 1.0), (tuple(x * 0.85 for x in ln[:2]) + (ln[2],), 1.0)]
for m in (2, 3, 4, 5):
    R = [r for l, x in L3 for p in (0.0, 1.0) for r in rows(l, p, load=x)]
    c = ChainRun("mirror", R, m, envs=win)
    r = c.go(12)
    t, y = c.odd()
    Z = phasor_at(t, y, 38.864)
    s = []
    for i in range(0, len(R), 2):
        g = svd2(Z[i], Z[i + 1], 0.01)[1] * sf
        s.append("%.2f;%.2f (%.2f)" % (g[0], g[1], r["umax"][:, i:i + 2].max()))
    print("%d cells per half: voltage gain best;worst phase (speed), without | with pump:  no load %s | %s   load 1e-9 %s | %s   load 1 %s | %s   lengths x 0.90 %s | %s   x 0.85 %s | %s   %.0f s" % ((21 * m,) + tuple(s) + (time.time() - t0,)), flush=True)

cell.SMOOTH = 0.0
base = dict(stack=st, len=ln, lev=lev, form="V", tau=1e9, nu0=1e-9)
R = [dict(base, seed=0.01)] + [dict(base, seed=0.01, to=2), dict(base)] + [dict(base, seed=0.01, to=4), dict(base, to=5), dict(base)] + [dict(base, seed=0.01, load=1.0)]
E_ = []


class Rec(ChainRun):
    def rates(self, h, q, P, t, out):
        super().rates(h, q, P, t, out)
        if h is self.h:
            g = self.g
            H = np.zeros((g.n + 1, self.B))
            hh = h.numpy()
            H[1:-1] = hh[:-1] * g.wl + hh[1:] * g.wr
            dxf = np.concatenate([g.dx[:1] / 2, g.dxf, g.dx[-1:] / 2])
            kin = (0.5 * (q.numpy()[1:-1] ** 2 / H[1:-1] * g.mf[1:-1]) * dxf[1:-1]).sum(0)
            pot = 0.5 * (g.mK * (hh - g.hs) ** 2 * g.dx).sum(0)
            U = np.stack([u.numpy() for u in self.U[-1]])
            E_.append(np.stack([kin + pot + 0.5 * self.X.numpy() * (U ** 2).sum(0)]))


c = Rec("mirror", R, 3, envs=win)
c.go(20)
e = np.concatenate(E_)
tot = np.stack([e[:, 0], e[:, 1] + e[:, 2], e[:, 3] + e[:, 4] + e[:, 5], e[:, 6]], 1)
print("energy without losses after 5, 10, 15, 20 ps against the start (one cell alone; two wired cells; three; one with a load): " + " | ".join(" ".join("%.4f" % (tot[int(len(tot) * k / 4) - 1, i] / tot[0, i]) for k in (1, 2, 3, 4)) for i in range(4)))
print("share of the energy in the first of the two wired cells: " + " ".join("%.2f" % (e[int(len(e) * k / 20) - 1, 1] / tot[int(len(e) * k / 20) - 1, 1]) for k in range(1, 21)))
print("%.0f s" % (time.time() - t0))
