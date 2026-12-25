# -*- coding: utf-8 -*-
"""Second sitting, D3(c): the cell whose pump is the 1-THz clock, in one slot of the plan.  Mirrored cell, middle kept at the density through 15 ohm um; clock (even) and a weak odd input at 0.5 THz on the outer S gates (+v right, -v left) inside the
plan's window, from rest.  Output: 0.5-THz phasor (over 2 ps) of the odd part of the two ends, ending at the plan's read ends.  Same quantities as cand.py.
Cells: 2/2/2 with Part V's lengths x 1.9 and the clock on the S gates (+p inner, -p outer, form P); 5/5/5 main lengths x 2.0; the best 2/2/2 and 5/5/5 cells of search3 p1_085 (levels, form V).
usage: s24_halfslot.py <m>"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cand import *
from s6_best import load
from s20_verify import EL


def phasor_half(ts, y, tend):
    T, w = 2 / F0, math.pi * F0
    k = (ts >= tend - T) & (ts < tend)
    return 2j * (y[k] * np.exp(-1j * w * ts[k])[:, None]).mean(0)


if __name__ == "__main__":
    m = int(sys.argv[1])
    sc = lambda L, f: tuple(f * v for v in L)
    cells = []
    for p in (0.0, 0.22, 0.26, 0.30):
        cells.append(("2/2/2 x 1.9, clock %.2f" % p, dict(stack=(2, 2, 2), len=sc(PART5, 1.9), form="P", src="both", Rm=15.0, dr=[("S1", 1, p, 0.0, "win"), ("S2", 1, -p, 0.0, "win")])))
    for p in (0.0, 0.19, 0.22):
        cells.append(("5/5/5 x 2.0, clock %.2f" % p, dict(stack=(5, 5, 5), len=sc(MAIN, 2.0), form="P", src="both", Rm=15.0, dr=[("S1", 1, p, 0.0, "win"), ("S2", 1, -p, 0.0, "win")])))
    for _, k, w, r in load("search3_p1_085.json"):
        if k in ("222:hR15:lev", "555:hR15:lev"):
            for s in (0.0, 0.8, 0.9, 1.0):
                cells.append(("search %s, voltages x %.1f" % (k, s), dict(stack=w["stack"], len=w["len"], form="V", src="both", Rm=w["hold"], lev={EL[e]: v for e, v in w["lev"].items()}, dr=[(EL[e], h, a * s, ph, "win") for e, h, a, ph, _ in w["dr"]])))
    PH, V = [22.5 * i for i in range(8)], (0.01, -0.01, 0.03, -0.03)
    rows = []
    for _, c in cells:
        for v in V:
            for ph in PH:
                rows.append(dict(c, drL=c["dr"] + [("S2", 0.5, -v, ph, "win")], dr=c["dr"] + [("S2", 0.5, v, ph, "win")]))
    B, t = len(rows), time.time()
    c = PairLR(rows, m, envs={"win": lambda t: window(t, 1)})
    r = c.go(11, keep=True)
    y = 0.5 * (r["raw"]["R"][:, :B] - r["raw"]["R"][:, B:])
    Z = np.array([phasor_half(r["ts"], y, e) for e in READS]).reshape(2, len(cells), 4, 8)
    f = lambda a: a.reshape(len(cells), 4, 8)
    u, h = f(np.maximum(r["umax"][:, :B], r["umax"][:, B:]).max(0)), f(np.minimum(r["hmin"][:, :B], r["hmin"][:, B:]).min(0))
    dead = f(~(np.isnan(r["dead"][:B]) & np.isnan(r["dead"][B:])))
    out = []
    for i, (nm, w) in enumerate(cells):
        g1, g3, l1 = np.abs(Z[0, i, 0]) / 0.01, np.abs(Z[0, i, 2]) / 0.03, np.abs(Z[1, i, 0]) / 0.01
        a1 = (np.abs(Z[0, i, 0] + Z[0, i, 1]) / np.abs(Z[0, i, 0] - Z[0, i, 1])).max()
        a3 = (np.abs(Z[0, i, 2] + Z[0, i, 3]) / np.abs(Z[0, i, 2] - Z[0, i, 3])).max()
        out.append(dict(cell=nm, row={k: v for k, v in w.items()}, gain_001=[float(v) for v in g1], gain_003=[float(v) for v in g3], late_001=[float(v) for v in l1], asym_001=float(a1), asym_003=float(a3), u=float(u[i].max()), hmin=float(h[i].min()), dead=int(dead[i].sum())))
        print("%-40s |Z|/v at v 0.01: best %.2f worst %.2f, later read end best %.2f; at 0.03: best %.2f worst %.2f, largest |Z| %.3f; sum/difference of opposite inputs %.4f %.4f; speed %.3f hmin %.2f%s" % (
            nm, g1.max(), g1.min(), l1.max(), g3.max(), g3.min(), np.abs(Z[0, i, 2]).max(), a1, a3, u[i].max(), h[i].min(), " DEAD %d of 32" % dead[i].sum() if dead[i].any() else ""), flush=True)
    json.dump(out, open(os.path.join(HERE, "s24_halfslot_m%d.json" % m), "w"), indent=0)
    print("%.0f s" % (time.time() - t))
