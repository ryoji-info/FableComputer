# -*- coding: utf-8 -*-
"""Second sitting: the runs of one slot again with a quarter of the artificial smoothing of cell.py (0.05 in place of 0.2, set in memory).
(1) held middle, both halves in full (as cand.py, s33, s24b): density or whole head kept, 2-THz pump (R 20) and 1-THz clock (R 15);   (2) the plan's closed cell with the 2-THz pump (as s26).
Output per weak input 0.01, best and worst phase of 8 (part 1) or from the 2 x 2 response (part 2).   usage: s60_slot_smooth.py <m>"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cand import *
import cell
from s24_halfslot import phasor_half

m, t0, out = int(sys.argv[1]), time.time(), []
PH, V = [45.0 * i for i in range(4)], (0.01, -0.01)
sc = lambda L, f: tuple(f * v for v in L)
D, H = (0.0, 0.0), (1.0, 1.0)
for sm in (0.2, 0.05):
    cell.SMOOTH = sm
    for k, f, R, cells in ((2, 1, 20.0, [((2, 2, 2), PART5, 0.14, D), ((2, 2, 2), PART5, 0.16, D), ((2, 2, 2), PART5, 0.14, H), ((2, 2, 2), PART5, 0.22, H), ((5, 5, 5), MAIN, 0.11, D), ((5, 5, 5), MAIN, 0.13, D), ((5, 5, 5), MAIN, 0.11, H), ((5, 5, 5), MAIN, 0.19, H)]),
                           (1, 0.5, 15.0, [((2, 2, 2), sc(PART5, 1.9), 0.20, D), ((2, 2, 2), sc(PART5, 1.9), 0.22, D), ((2, 2, 2), sc(PART5, 1.9), 0.22, H), ((5, 5, 5), sc(MAIN, 2.0), 0.15, D), ((5, 5, 5), sc(MAIN, 2.0), 0.19, D), ((5, 5, 5), sc(MAIN, 2.0), 0.19, H)])):
        rows = []
        for st, ln, p, hd in cells:
            pm = [("S1", k, p, 0.0, "win"), ("S2", k, -p, 0.0, "win")]
            rows += [dict(stack=st, len=ln, form="P", src="both", Rm=R, head=hd, dr=pm + [("S2", f, v, ph, "win")], drL=pm + [("S2", f, -v, ph, "win")]) for v in V for ph in PH]
        B = len(rows)
        r = PairLR(rows, m, envs={"win": lambda t: window(t, 1)}).go(11, keep=True)
        y = 0.5 * (r["raw"]["R"][:, :B] - r["raw"]["R"][:, B:])
        Z = (phasor if k == 2 else phasor_half)(r["ts"], y, READS[0]).reshape(len(cells), 2, 4)
        u = np.maximum(r["umax"][:, :B], r["umax"][:, B:]).max(0).reshape(len(cells), 2, 4)
        dead = (~(np.isnan(r["dead"][:B]) & np.isnan(r["dead"][B:]))).reshape(len(cells), 2, 4)
        for i, (st, ln, p, hd) in enumerate(cells):
            z = 0.5 * (Z[i, 0] - Z[i, 1]) / 0.01
            s = np.linalg.svd(np.array([[z[0].real, z[2].real], [z[0].imag, z[2].imag]]), compute_uv=False)
            out.append(dict(part=1, sm=sm, pump_THz=k, bits_THz=f, stack=st, len=ln, R=R, head=hd, p=p, best=float(s[0]), worst=float(s[1]), speed=float(u[i].max()), dead=int(dead[i].sum())))
            print("sm %.2f pump %d THz %s R %.0f %s kept, p %.2f: output per input best %.2f worst %.2f, speed %.3f%s" % (sm, k, "/".join(map(str, st)), R, "head" if hd[0] else "density", p, s[0], s[1], u[i].max(), " DEAD %d of 8" % dead[i].sum() if dead[i].any() else ""), flush=True)
    cond = [(st, ln, p) for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)) for p in (0.0, 0.05, 0.10, 0.20)]
    rows = [dict(stack=st, len=ln, form="V", dr=[("Si", 2, p, 0.0, "win"), ("SoR", 2, -p, 0.0, "win"), ("SoL", 2, -p, 0.0, "win"), ("SoR", 1, 0.01, ph, "win"), ("SoL", 1, -0.01, ph, "win")]) for st, ln, p in cond for ph in (0.0, 90.0)]
    r = Run("mirror", rows, m, envs={"win": lambda t: window(t, 1)}, dt_factor=1.0).go(10, keep=True)
    Z, U = phasor(r["ts"], 0.5 * (r["raw"]["R"] - r["raw"]["L"]), READS[0]).reshape(-1, 2) / 0.01, r["umax"].max(0).reshape(-1, 2)
    for i, (st, ln, p) in enumerate(cond):
        s = np.linalg.svd(np.array([[Z[i, 0].real, Z[i, 1].real], [Z[i, 0].imag, Z[i, 1].imag]]), compute_uv=False)
        out.append(dict(part=2, sm=sm, stack=st, p=p, best=float(s[0]), worst=float(s[1]), speed=float(U[i].max())))
        print("sm %.2f closed cell %s 2 THz p %.2f: best %.3f worst %.3f, speed %.3f" % (sm, "/".join(map(str, st)), p, s[0], s[1], U[i].max()), flush=True)
    json.dump(out, open(os.path.join(HERE, "s60_slot_smooth_m%d.json" % m), "w"), indent=0)
    print("%.0f s" % (time.time() - t0), flush=True)
