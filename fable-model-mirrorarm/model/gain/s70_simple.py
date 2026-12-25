# -*- coding: utf-8 -*-
"""Second sitting: SIMPLE closed mirrored cells that amplify.  One 2-THz voltage only (or the same voltage on both kinds of S gate), one rest density everywhere, round numbers for the stack.
Free: three lengths, the uniform rest density (0.6 to 2.0), the size of the voltage.  Judge: half.py on 42 and on 61 cells, the second time with a quarter of the artificial smoothing, the worse of the two counts; speed limit 0.386 (or ulim=).
Kinds:  <top gate>/<S gate>/<depth in the gap>:<Si|So|T|SS>     (SS: Si and So with the same voltage in phase; SA: Si +, So - )     usage: s70_simple.py <tag> <friction ps> <generations> <seed> <population> <kind> [...] [ulim=0.386] [f=1.0]"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exchange import half
from half import F0, LIM, TAU, rates
from search2 import Cma
from search3 import fold, score

HERE = os.path.dirname(os.path.abspath(__file__))
np.seterr(all="ignore")
tag, tps, GEN, seed, lam = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
opt = dict(a.split("=") for a in sys.argv[6:] if "=" in a)
KIND = [a for a in sys.argv[6:] if "=" not in a]
ulim, fb = float(opt.get("ulim", LIM)), float(opt.get("f", 1.0))
rng = np.random.default_rng(seed)


def decode(kind, x):
    st, g = kind.split(":")
    ln = np.exp(np.log(30.0) + np.log(420.0 / 30.0) * fold(x[:3])) / fb
    lv = float(np.exp(np.log(0.6) + np.log(2.0 / 0.6) * fold(x[3])))
    a = float(fold(x[4]))
    dr = {"SS": [("Si", 2, a, 0.0, "cw"), ("So", 2, a, 0.0, "cw")], "SA": [("Si", 2, a, 0.0, "cw"), ("So", 2, -a, 0.0, "cw")]}.get(g, [(g, 2, a, 0.0, "cw")])
    return dict(stack=tuple(float(v) for v in st.split("/")), len=tuple(float(v) for v in ln), lev={"T": lv - 1, "Si": 0.0, "So": 0.0}, form="V", tau=TAU * tps / 0.85, dr=dr)


def judge(rows, n, sm):
    return rates(rows, nper=11, last=3, ramp=4.0, dt_factor=1.2, f0=F0 * fb, block=256, n=n, prec="f4", sm=sm)


x0 = np.array([np.log(318 / 30) / np.log(14), np.log(282 / 30) / np.log(14), np.log(53 / 30) / np.log(14), np.log(1.35 / 0.6) / np.log(2.0 / 0.6), 0.35])
es, best, tic = [], [], time.time()
for k in KIND:
    z = x0.copy()
    if k.split("/")[0] in ("5", "2", "10"):                                    # stiffer screening: shorter cell
        z[:2] -= 0.08
    es.append(Cma(5, lam, z, 0.10, rng))
    best.append(dict(kind=k, score=-99.0))
for g in range(GEN):
    X = [e.ask() for e in es]
    rows = [decode(k, x) for k, xs in zip(KIND, X) for x in xs]
    o = judge(rows, 42, 0.2)
    ii = np.argsort([-score(r, ulim) for r in o])[:len(rows) // 2]
    for i, r in zip(ii, judge([rows[i] for i in ii], 61, 0.05)):
        if score(r, ulim) < score(o[i], ulim):
            o[i] = r
    for j, (e, b) in enumerate(zip(es, best)):
        f = np.array([score(r, ulim) if (r["dead"] or r["rate"] < 0.6) else -8.0 for r in o[j * lam:(j + 1) * lam]])
        e.tell(f)
        k = int(np.argmax(f))
        if f[k] > b["score"]:
            b.update(score=float(f[k]), row=rows[j * lam + k], result=o[j * lam + k], x=[float(v) for v in X[j][k]], gen=g + 1)
    if g % 5 == 4 or g == GEN - 1:
        print("gen %d, %.0f s: %s" % (g + 1, time.time() - tic, "  ".join("%s %+.3f" % (b["kind"], b["score"]) for b in best)), flush=True)
        json.dump(dict(tag=tag, tau_ps=tps, ulim=ulim, f_THz=fb, seed=seed, population=lam, generations=g + 1, best=[dict(b, island=b["kind"]) for b in best]), open(os.path.join(HERE, "s70_%s.json" % tag), "w"), indent=1)
for b in best:
    w = b["row"]
    print("%s: rate %+.4f speed %.3f hmin %.2f | lengths %s nm, density %.3f, voltage %.3f" % (b["kind"], b["result"]["rate"], b["result"]["urun"], b["result"]["hminrun"], "/".join("%.0f" % v for v in w["len"]), 1 + w["lev"]["T"], w["dr"][0][2]))
    for n, sm in ((84, 0.2), (84, 0.05), (126, 0.2), (126, 0.05)):
        r = rates([w], nper=20, last=5, n=n, sm=sm, f0=F0 * fb)[0]
        b["n %d sm %.2f" % (n, sm)] = r
        print("      %d cells, smoothing %.2f: %s" % (n, sm, "fails" if r["dead"] else "%+.3f (speed %.2f)" % (r["rate"], r["urun"])), flush=True)
json.dump(dict(tag=tag, tau_ps=tps, ulim=ulim, f_THz=fb, seed=seed, population=lam, generations=GEN, best=[dict(b, island=b["kind"]) for b in best]), open(os.path.join(HERE, "s70_%s.json" % tag), "w"), indent=1)
