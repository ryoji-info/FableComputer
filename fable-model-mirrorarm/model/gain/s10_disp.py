# -*- coding: utf-8 -*-
"""Second sitting, D2: closed mirrored cells whose third resonance is moved off three times the first by LEVELS (rest density high under one S gate, low under the other).  For every set of levels, gap length and share of the inner S
stretch the lengths are scaled so that the odd resonance sits at s THz (transfer matrices, design.py); pump at 2 THz on Si (+p) and So (-p), form V, 0.85 ps, no contact.  Judge: half.py on two grids (the worse counts).
usage: s10_disp.py <stack 555|222|..> <out tag>"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design
from half import *
from search3 import judge, score, second

HERE = os.path.dirname(os.path.abspath(__file__))
ST = {"555": (5, 5, 5), "222": (2, 2, 2), "10220": (10, 2, 20), "3310": (3, 3, 10)}


def cell(st, hs, l2, share, s):
    """lengths of the cell with odd resonance at s THz; hs = rest density over Si, gap, So"""
    lev = (hs[0] - 1, hs[1] - 1, hs[2] - 1)
    c, Z = design.cz(st, lev)
    S = np.linspace(80, 700, 260)                                      # l1 + l3
    ln = np.stack([share * S, 0 * S + l2, (1 - share) * S])
    o, e = design.modes(c, Z, ln)
    k = np.nonzero((o[0][:-1] >= s) & (o[0][1:] < s))[0]
    if len(k) == 0:
        return None
    k = k[0]
    x = (o[0][k] - s) / (o[0][k] - o[0][k + 1])
    L = ln[:, k] * (1 - x) + ln[:, k + 1] * x
    o, e = design.modes(c, Z, L)
    return tuple(float(v) for v in L), [float(v) for v in (o[0][0], e[0][0], o[1][0], e[1][0])]


if __name__ == "__main__":
    st = ST[sys.argv[1]]
    t = time.time()
    rows, info = [], []
    for hs in ((1, 1, 1), (2.0, 1.0, 0.5), (2.0, 0.6, 0.5), (1.6, 1.0, 0.6), (2.2, 1.5, 0.5), (0.5, 1.0, 2.0), (0.5, 0.6, 2.0), (0.6, 1.0, 1.6), (2.0, 0.5, 2.0), (0.5, 2.0, 0.5)):
        for l2 in (40.0, 90.0):
            for sh in (0.3, 0.5, 0.7):
                for s in (0.95, 1.02, 1.09):
                    c = cell(st, hs, l2, sh, s)
                    if c is None:
                        continue
                    for p in (0.05, 0.10, 0.17, 0.25):
                        rows.append(dict(stack=st, len=c[0], form="V", lev={"T": hs[1] - 1, "Si": hs[0] - hs[1], "So": hs[2] - hs[1]}, dr=pump(p)))
                        info.append(dict(hs=hs, l2=l2, share=sh, s=s, p=p, f=c[1]))
    o = second(rows, judge(rows, 2, 1.0), 2, 1.0, LIM)
    sc = np.array([score(r, LIM) for r in o])
    print("%d rows, %.0f s" % (len(rows), time.time() - t))
    for hs in sorted({i["hs"] for i in info}):
        k = max((j for j in range(len(rows)) if info[j]["hs"] == hs), key=lambda j: sc[j])
        i, r = info[k], o[k]
        print("rest density Si/gap/So %s: best score %+.3f rate %+.3f (coarse %+.3f fine %+.3f) spread %.3f speed %.3f hmin %.2f | gap %.0f share %.1f f1 %.2f f2 %.2f f3 %.2f f4 %.2f p %.2f lengths %s" % (
            hs, sc[k], r["rate"], r.get("rate_coarse", np.nan), r.get("rate_fine", np.nan), r["spread"], r["urun"], r["hminrun"], i["l2"], i["share"], *i["f"], i["p"], "/".join("%.0f" % v for v in rows[k]["len"])))
    json.dump([dict(info=i, row=w, result=r, score=float(s)) for i, w, r, s in zip(info, rows, o, sc)], open(os.path.join(HERE, "s10_disp_%s.json" % sys.argv[2]), "w"), indent=0)
