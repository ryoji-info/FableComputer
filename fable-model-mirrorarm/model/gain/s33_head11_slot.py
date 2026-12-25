# -*- coding: utf-8 -*-
"""Second sitting: one slot of the two ideal candidates with the WHOLE head kept at the middle, both ways: (1, 1).  cand.py ... head and s24b_halfslot.py used (1, 0): head for entering, density for leaving fluid.
Part 1: 2-THz pump, bits at 1 THz (as cand.py, R 20).  Part 2: 1-THz clock, bits at 0.5 THz (as s24b_halfslot.py, R 15).  Density kept beside it as a check against the stored rows.   usage: s33_head11_slot.py <m>"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cand import *
from s24_halfslot import phasor_half

if __name__ == "__main__":
    m, t = int(sys.argv[1]), time.time()
    PH, V, out = [22.5 * i for i in range(8)], (0.01, -0.01), []
    sc = lambda L, f: tuple(f * v for v in L)
    for kind in ("2-THz pump, bits 1 THz", "1-THz clock, bits 0.5 THz"):
        k, f, R = (2, 1, 20.0) if kind[0] == "2" else (1, 0.5, 15.0)
        if k == 2:
            cells = [((2, 2, 2), PART5, p, hd) for hd, PP in (((1.0, 1.0), (0.0, 0.05, 0.10, 0.14, 0.18, 0.22)), ((0.0, 0.0), (0.0, 0.14))) for p in PP] + [((5, 5, 5), MAIN, p, hd) for hd, PP in (((1.0, 1.0), (0.0, 0.05, 0.08, 0.11, 0.15, 0.19)), ((0.0, 0.0), (0.0, 0.11))) for p in PP]
        else:
            cells = [((2, 2, 2), sc(PART5, 1.9), p, hd) for hd, PP in (((1.0, 1.0), (0.0, 0.08, 0.14, 0.18, 0.22, 0.26)), ((0.0, 0.0), (0.0, 0.22))) for p in PP] + [((5, 5, 5), sc(MAIN, 2.0), p, hd) for hd, PP in (((1.0, 1.0), (0.0, 0.06, 0.12, 0.15, 0.19, 0.22)), ((0.0, 0.0), (0.0, 0.19))) for p in PP]
        rows = []
        for st, ln, p, hd in cells:
            pm = [("S1", k, p, 0.0, "win"), ("S2", k, -p, 0.0, "win")]
            for v in V:
                for ph in PH:
                    rows.append(dict(stack=st, len=ln, form="P", src="both", Rm=R, head=hd, dr=pm + [("S2", f, v, ph, "win")], drL=pm + [("S2", f, -v, ph, "win")]))
        B = len(rows)
        c = PairLR(rows, m, envs={"win": lambda t: window(t, 1)})
        r = c.go(11, keep=True)
        y = 0.5 * (r["raw"]["R"][:, :B] - r["raw"]["R"][:, B:])
        Z = (phasor if k == 2 else phasor_half)(r["ts"], y, READS[0]).reshape(len(cells), 2, 8)
        u = np.maximum(r["umax"][:, :B], r["umax"][:, B:]).max(0).reshape(len(cells), 2, 8)
        dead = (~(np.isnan(r["dead"][:B]) & np.isnan(r["dead"][B:]))).reshape(len(cells), 2, 8)
        for i, (st, ln, p, hd) in enumerate(cells):
            g = np.abs(Z[i, 0]) / 0.01
            a = (np.abs(Z[i, 0] + Z[i, 1]) / np.abs(Z[i, 0] - Z[i, 1])).max()
            out.append(dict(kind=kind, stack=st, len=ln, R=R, head=hd, p=p, gain_001=[float(x) for x in g], best=float(g.max()), worst=float(g.min()), opposite=float(a), speed=float(u[i].max()), dead=int(dead[i].sum())))
            print("%s %s R %.0f head %s p %.2f: output per input best %.2f worst %.2f, speed %.3f, sum/difference %.1e%s" % (kind, "/".join(map(str, st)), R, hd, p, g.max(), g.min(), u[i].max(), a, " DEAD %d of 16" % dead[i].sum() if dead[i].any() else ""), flush=True)
    json.dump(out, open(os.path.join(HERE, "s33_head11_slot_m%d.json" % m), "w"), indent=0)
    print("%.0f s" % (time.time() - t))
