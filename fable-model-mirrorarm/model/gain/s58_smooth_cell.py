# -*- coding: utf-8 -*-
"""Second sitting: results that come from cell.py only, again with a quarter of its artificial smoothing (cell.SMOOTH 0.05 instead of 0.2, set in memory):
(a) D3(a), one wave: the best working points and the plan's cells;   (b) the pumped mirrored cell in one slot (cand.py, s33): density kept and whole head kept;   (c) the plan's closed cell in one slot (s26);   (d) onset of the held cell.
usage: s58_smooth_cell.py <m> <a|b|c|d ...>"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cell
import d3a_wave
import mid
from onset import *
from s12_headcheck import HeadPair

torch.set_num_threads(2)
mid.Pair = HeadPair
m, what, tic, out = int(sys.argv[1]), sys.argv[2], time.time(), []
for sm in (0.2, 0.05):
    cell.SMOOTH = sm
    if "a" in what:
        C = [(st, ln, f, A) for st, ln, f, A in (((5, 5, 5), MAIN, 0.64, 0.25), ((5, 5, 5), MAIN, 0.80, 0.10), ((5, 5, 5), MAIN, 1.0, 0.05), ((5, 5, 5), MAIN, 1.0, 0.15), ((2, 2, 2), PART5, 0.60, 0.35), ((2, 2, 2), PART5, 0.80, 0.10), ((2, 2, 2), PART5, 1.0, 0.05), ((2, 2, 2), PART5, 1.0, 0.15))]
        rows = [dict(stack=st, len=tuple(f * v for v in ln), form="V", dr=[("TR", 1, a, 0.0, "cw"), ("TL", 1, -a, 0.0, "cw")]) for st, ln, f, A in C for a in (0.0, A)]
        o = d3a_wave.response(rows, m)
        for i, (st, ln, f, A) in enumerate(C):
            p, r = o[2 * i], o[2 * i + 1]
            out.append(dict(part="a", sm=sm, stack=st, f=f, A=A, gain_best=r["best"] / p["best"], gain_worst=r["worst"] / p["best"], speed=r["urun"], dead=r["dead"], settled=r["settled"]))
            print("sm %.2f a %s lengths x %.2f clock %.2f: gain best phase %.3f, worst %.3f, speed %.3f, settled within %.1e%s" % (sm, "/".join(map(str, st)), f, A, r["best"] / p["best"], r["worst"] / p["best"], r["urun"], r["settled"], " DEAD" if r["dead"] else ""), flush=True)
    if "d" in what:
        rows = [dict(stack=st, len=ln, form="P", Rm=R, src="both", head=h, dr=[("S1", 2, p, 0.0, "cw"), ("S2", 2, -p, 0.0, "cw")]) for st, ln, R, h, p in (((2, 2, 2), PART5, 0.0, (0, 0), 0.14), ((2, 2, 2), PART5, 0.0, (0, 0), 0.15), ((5, 5, 5), MAIN, 20.0, (0, 0), 0.11), ((5, 5, 5), MAIN, 20.0, (0, 0), 0.18), ((5, 5, 5), MAIN, 20.0, (1, 1), 0.20), ((5, 5, 5), MAIN, 20.0, (1, 1), 0.24))]
        for w, r in zip(rows, mid.grow_pair(rows, m)):
            out.append(dict(part="d", sm=sm, stack=w["stack"], R=w["Rm"], head=w["head"], p=w["dr"][0][2], rate=r["rate"], speed=r["urun"], dead=r["dead"]))
            print("sm %.2f d %s R %2.0f head %s p %.2f: rate %s, speed %.2f" % (sm, "/".join(map(str, w["stack"])), w["Rm"], w["head"], w["dr"][0][2], "fails" if r["dead"] else "%+.3f" % r["rate"], r["urun"]), flush=True)
    print("%.0f s" % (time.time() - tic), flush=True)
    json.dump(out, open(os.path.join(HERE, "s58_smooth_cell_m%d_%s.json" % (m, what)), "w"), indent=0)
