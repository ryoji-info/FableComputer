# -*- coding: utf-8 -*-
"""test of e1c_wired.py: energy of a ring of two wired cells (one crossed link) without losses and without a pump, on equal cells and on the three-stretch grid, both laws"""
from e1c_wired import *

mine = dict(stack=(28.0, 6.0, 50.0), len=(337.0, 184.3, 61.8), lev={"T": 0.2707}, tau=TAU, Rc=57.2, zeta=0.475, pump=[("T", 2, 0.1347, 0.0)])
DT, AMP = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0, float(sys.argv[2]) if len(sys.argv) > 2 else 1.0        # time step factor; factor on the size of the wave
for law in (("G",) if DT < 1 else ("G", "M")):
    for m in (("u40",) if DT < 1 else ("u40", (20, 13, 7))):
        rows = [dict(r, tau=1e12, nu0=1e-9, Rc=0.0, dr=[], seed=s) for r, s in zip(ring_rows(mine, 2, True), (0.02 * AMP, -0.013 * AMP))]
        rows = [dict(r, to=(i + 1) % 2) for i, r in enumerate(rows)]
        old, G.SMOOTH = G.SMOOTH, 0.0
        k = Wired("mirror", rows, m, law=law, dt_factor=DT)
        G.SMOOTH = old
        e, part = [energy(k)], []
        dx = torch.tensor(k.g.dx)
        for _ in range(5):
            k.go(2)
            e.append(energy(k))
            o = (dx * k.mK * (k.h - k.hs00) ** 2).sum(0).numpy()
            part.append(o[0] / o.sum())
        print("size x %g, %d steps per period, " % (AMP, k.npp) + "law %s, grid %s: energy after 0, 2, ... 10 periods over the start: %s | share of cell 1 in the density part: %s" % (law, m, " ".join("%.5f" % (v / e[0]) for v in e), " ".join("%.2f" % v for v in part)), flush=True)
