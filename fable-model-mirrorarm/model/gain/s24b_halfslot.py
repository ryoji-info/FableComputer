# -*- coding: utf-8 -*-
"""Second sitting: s24_halfslot.py again with weaker clocks and with the largest speed of every input size apart, and with the head kept at the middle beside the density.
Mirrored cell, middle through 15 ohm um, even 1-THz clock on the S gates (Si +p, both So -p, form P) inside the plan's window, weak odd 0.5-THz input on the outer S gates (+v right, -v left).  From rest.  Output as in s24_halfslot.py.
usage: s24b_halfslot.py <m>"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cand import *
from s24_halfslot import phasor_half

if __name__ == "__main__":
    m = int(sys.argv[1])
    sc = lambda L, f: tuple(f * v for v in L)
    cells = []
    for nm, st, ln, PP in (("2/2/2 x 1.9", (2, 2, 2), sc(PART5, 1.9), (0.0, 0.10, 0.14, 0.18, 0.20, 0.22)), ("5/5/5 x 2.0", (5, 5, 5), sc(MAIN, 2.0), (0.0, 0.08, 0.12, 0.15, 0.17, 0.19))):
        for hd in ((0.0, 0.0), (1.0, 0.0)):
            for p in PP:
                cells.append(("%s, %s, clock %.2f" % (nm, "head" if hd[0] else "density", p), p, dict(stack=st, len=ln, form="P", src="both", Rm=15.0, head=hd, dr=[("S1", 1, p, 0.0, "win"), ("S2", 1, -p, 0.0, "win")])))
    PH, V = [22.5 * i for i in range(8)], (0.01, -0.01, 0.02, 0.03)
    rows = [dict(c, drL=c["dr"] + [("S2", 0.5, -v, ph, "win")], dr=c["dr"] + [("S2", 0.5, v, ph, "win")]) for _, _, c in cells for v in V for ph in PH]
    B, t = len(rows), time.time()
    c = PairLR(rows, m, envs={"win": lambda t: window(t, 1)})
    r = c.go(11, keep=True)
    y = 0.5 * (r["raw"]["R"][:, :B] - r["raw"]["R"][:, B:])
    Z = np.array([phasor_half(r["ts"], y, e) for e in READS]).reshape(2, len(cells), 4, 8)
    f = lambda a: a.reshape(len(cells), 4, 8)
    u, h = f(np.maximum(r["umax"][:, :B], r["umax"][:, B:]).max(0)), f(np.minimum(r["hmin"][:, :B], r["hmin"][:, B:]).min(0))
    dead = f(~(np.isnan(r["dead"][:B]) & np.isnan(r["dead"][B:])))
    out = []
    for i, (nm, p, w) in enumerate(cells):
        g = {v: np.abs(Z[0, i, j]) / abs(v) for j, v in enumerate(V)}
        late = np.abs(Z[1, i, 0]) / 0.01
        a1 = (np.abs(Z[0, i, 0] + Z[0, i, 1]) / np.abs(Z[0, i, 0] - Z[0, i, 1])).max()
        out.append(dict(cell=nm, clock=p, stack=w["stack"], len=w["len"], head=w["head"], Rm=15.0, gain={str(v): [float(x) for x in g[v]] for v in V}, late_001=[float(x) for x in late], asym_001=float(a1), speed={str(v): float(u[i, j].max()) for j, v in enumerate(V)}, hmin=float(h[i].min()), dead=int(dead[i].sum())))
        print("%-34s |Z|/v at v 0.01: best %.2f worst %.2f (speed %.3f), later read end best %.2f; at 0.02: best %.2f (speed %.3f); at 0.03: best %.2f worst %.2f, largest |Z| %.3f (speed %.3f); sum/difference of opposite inputs %.4f; hmin %.2f%s" % (
            nm, g[0.01].max(), g[0.01].min(), u[i, 0].max(), late.max(), g[0.02].max(), u[i, 2].max(), g[0.03].max(), g[0.03].min(), np.abs(Z[0, i, 3]).max(), u[i, 3].max(), a1, h[i].min(), " DEAD %d of 32" % dead[i].sum() if dead[i].any() else ""), flush=True)
    json.dump(out, open(os.path.join(HERE, "s24b_halfslot_m%d.json" % m), "w"), indent=0)
    print("%.0f s" % (time.time() - t))
