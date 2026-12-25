# -*- coding: utf-8 -*-
"""Attempts to break my own finding: the closed cell of a search, one change at a time.  usage: c2_breakU.py <search json> <scale> [n1 n2 n3 p]"""
import json
import os
import sys
import time
import warnings

from tdg import *

warnings.filterwarnings("ignore")
src, sc = sys.argv[1], float(sys.argv[2])
ne = tuple(int(v) for v in sys.argv[3:6]) if len(sys.argv) > 5 else (5, 4, 3)
p = int(sys.argv[6]) if len(sys.argv) > 6 else 4
R = json.load(open(src))["best"]["row"]
R = dict(R, dr=[(d[0], d[1], d[2] * sc, d[3], "cw") for d in R["dr"]])


def P_form(row):
    gS, gG, tS, tG = stack(row["stack"])
    lv = row["lev"]
    out = []
    for e, h, a, ph, w in row["dr"]:
        n = 1 + lv.get("T", 0) + (lv.get(e, 0) if e in ("Si", "So") else lv.get("So", 0))
        out.append((e, h, a * float(stiff(1.0, gS)) / (math.sqrt(n) * float(stiff(n, gS))), ph, w))
    return dict(row, form="P", dr=out)


sh = lambda **k: dict(R, **k)
L, st = R["len"], R["stack"]
cells = [("base", R), ("all lengths x 0.98", sh(len=[0.98 * v for v in L])), ("all lengths x 1.02", sh(len=[1.02 * v for v in L]))]
cells += [("length %d x %.2f" % (i + 1, f), sh(len=[v * (f if j == i else 1) for j, v in enumerate(L)])) for i in range(3) for f in (0.98, 1.02)]
cells += [("step of K over %d nm" % q, sh(kw=q)) for q in (5, 15, 20, 30, 40)] + [("sharp step", sh(kw=0))]
cells += [("friction %.2f ps" % q, sh(tau=TAU * q / 0.85)) for q in (0.40, 0.50, 0.60, 0.70, 1.0)] + [("viscosity x %.1f" % q, sh(nu0=NU0 * q)) for q in (0.5, 2.0)]
cells += [("form P", P_form(R)), ("levels 0 (uniform rest density)", sh(lev={"T": R["lev"]["T"]}))]
cells += [("no voltage on T", sh(dr=[d for d in R["dr"] if d[0] != "T"])), ("only So", sh(dr=[d for d in R["dr"] if d[0] == "So"])), ("only So x 1.2", sh(dr=[(d[0], d[1], 1.2 * d[2], d[3], d[4]) for d in R["dr"] if d[0] == "So"]))]
cells += [("S gates x %.2f" % q, sh(stack=[st[0], st[1] * q, st[2]])) for q in (0.9, 1.1)] + [("top gate x %.2f" % q, sh(stack=[st[0] * q, st[1], st[2]])) for q in (0.9, 1.1)]
cells += [("density level %+.2f" % q, sh(lev=dict(R["lev"], T=R["lev"]["T"] + q))) for q in (-0.03, 0.03)]
t = time.time()
res = {}
print("%s, voltages x %.2f; elements %s degree %d" % (src, sc, ne, p), flush=True)
for i in range(0, len(cells), 16):
    r, d = floquet([c for _, c in cells[i:i + 16]], nset=16, nkry=6, ne=ne, p=p, grade=float(os.environ.get('GC_GRADE', 0.6)))
    for (n, _), v in zip(cells[i:i + 16], r):
        print("  %-34s rate %8.4f turn %4.0f speed %.3f lowest density %.2f drift %.0e%s" % (n, v["rate"], v["turn"], v["speed"], v["hmin"], v["drift"], " DEAD" if v["dead"] else ""), flush=True)
        res[n] = v
    json.dump(dict(row=R, scale=sc, ne=ne, p=p, rows=res), open("breakU_%s_x%.2f.json" % (os.path.basename(src)[:-5], sc), "w"), indent=1)
print("%.0f s" % (time.time() - t))
