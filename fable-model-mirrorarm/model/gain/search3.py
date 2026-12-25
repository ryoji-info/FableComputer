# -*- coding: utf-8 -*-
"""Second sitting: search for growth of the odd wave with half.py as the judge (evolution strategy with covariance adaptation, one per island; all islands of one process in one batch).
New against search.py / search2.py of the first sitting: static levels on Si, So and the top gate, a top gate cut into a centre part and the rest, side contacts, and both harmonics at once.
usage: search3.py <tag> <harmonics 1 | 2 | 12> <friction time ps> <generations> <seed> <population> <island> [<island> ...] [ulim=0.386] [m=2] [f=1.0] [start=<search3 file>]
island: stack:contact:options, for example 555:none:lev  222:c220:  free:c50r:lev,cut      (contact c50 / c220: momentum rule of the plan; c50r / c220r: 'real'; hR<number>: hold R ohm um)
Score = rate per carrier period - 0.5 x spread of the last periods - 20 x (excess of the largest speed over ulim) - 5 x (shortfall of the lowest density below 0.12); voltages limited to 1."""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *
from search2 import Cma

HERE = os.path.dirname(os.path.abspath(__file__))
np.seterr(all="ignore")
SIDE = {"none": {}, "c50": dict(gc=0.1650, lc=50.0), "c220": dict(gc=0.7258, lc=220.0), "c50r": dict(gc=0.1650, lc=50.0, mom="real"), "c220r": dict(gc=0.7258, lc=220.0, mom="real")}


def fold(v):
    return np.abs((np.asarray(v) + 1) % 2 - 1)


def spec(isl, harm):
    st, con, opt = (isl.split(":") + ["", ""])[:3]
    opt = [o for o in opt.split(",") if o]
    n = 3 + (3 if st == "free" else 0) + (3 if "lev" in opt else 0) + (1 if "cut" in opt else 0) + len(harm) * (2 * (4 if "cut" in opt else 3))
    return dict(name=isl, stack={"555": (5, 5, 5), "222": (2, 2, 2)}.get(st), con=SIDE[con] if con in SIDE else dict(hold=float(con[2:])), lev="lev" in opt, cut="cut" in opt, n=n)


def decode(s, x, harm, tau, fb):
    i = 3
    ln = np.exp(np.log(30.0) + (np.log(420.0) - np.log(30.0)) * fold(x[:3])) / fb
    ln = ln * max(1.0, 210.0 / fb / ln.sum())
    st = s["stack"]
    if st is None:
        st = tuple(float(v) for v in np.exp(np.log([2.0, 1.5, 2.0]) + (np.log([30.0, 10.0, 60.0]) - np.log([2.0, 1.5, 2.0])) * fold(x[3:6])))
        i = 6
    lev = {}
    if s["lev"]:
        a, b, c = fold(x[i:i + 3])
        hS, hO, hG = np.exp(np.log(0.45) + (np.log(2.2) - np.log(0.45)) * np.array([a, b, c]))      # rest density over Si, over So and over the gap
        lev = {"T": float(hG - 1), "Si": float(hS - hG), "So": float(hO - hG)}
        i += 3
    w = dict(stack=st, len=tuple(float(v) for v in ln), lev=lev, form="V", tau=tau, **s["con"])
    el = ["Si", "So", "T"]
    if s["cut"]:
        w["tc"] = float(fold(x[i]) * ln.sum())
        el.append("TC")
        i += 1
    dr = []
    for k in harm:
        for e in el:
            a, b = x[i] - 0.5, x[i + 1] - 0.5                                    # cosine and sine part of the voltage
            i += 2
            A = min(1.0, float(np.hypot(a, b)))
            dr.append((e, k, A, float(np.degrees(np.arctan2(b, a))) % 360.0, "cw"))
    w["dr"] = dr
    return w


def score(r, ulim):
    if r["dead"] or not np.isfinite(r["rate"]):
        return -8.0
    return r["rate"] - 0.5 * r["spread"] - 20 * max(0.0, r["urun"] - ulim) - 5 * max(0.0, 0.12 - r["hminrun"])


def judge(rows, m, fb):
    """rates on 21 m cells per half (42 m for cells longer than 430 nm), single precision"""
    o = [None] * len(rows)
    for lo, hi, nn in ((0, 430, 21 * m), (430, 9999, 42 * m)):
        ii = [i for i, w in enumerate(rows) if lo <= sum(w["len"]) * fb < hi]
        for i, r in zip(ii, rates([rows[i] for i in ii], nper=11, last=3, ramp=4.0, dt_factor=1.5, f0=F0 * fb, block=256, n=int(nn), prec="f4") if ii else []):
            o[i] = r
    return o


def second(rows, o, m, fb, ulim):
    """the better half of the rows once more on a grid 1.45 times finer; the worse of the two results counts (the first sitting's search had found rates that existed on its coarse grid only)"""
    f = np.array([score(r, ulim) for r in o])
    ii = np.argsort(-f)[:len(rows) // 2]
    for i, r in zip(ii, judge([rows[i] for i in ii], 1.45 * m, fb)):
        a = o[i]
        a["rate_coarse"], a["rate_fine"] = a["rate"], r["rate"]
        if score(r, ulim) < score(a, ulim):
            r["rate_coarse"], r["rate_fine"] = a["rate_coarse"], a["rate_fine"]
            o[i] = r
    return o

if __name__ == "__main__":
    tag, harm, tps, GEN, seed, lam = sys.argv[1], [int(c) for c in sys.argv[2]], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
    opt = dict(a.split("=") for a in sys.argv[7:] if "=" in a)
    isl = [spec(a, harm) for a in sys.argv[7:] if "=" not in a]
    ulim, m, fb = float(opt.get("ulim", LIM)), int(opt.get("m", 2)), float(opt.get("f", 1.0))
    tau = TAU * tps / 0.85
    rng = np.random.default_rng(seed)
    es, best = [], []
    old = json.load(open(os.path.join(HERE, opt["start"]))) if "start" in opt else None
    for s in isl:
        x0 = rng.uniform(0.25, 0.75, s["n"])
        nd = len(harm) * (8 if s["cut"] else 6)
        x0[-nd:] = 0.5 + rng.normal(0, 0.15, nd)
        sig = 0.15
        if old:
            o = [b for b in old["best"] if b["island"] == s["name"]]
            if o:
                x0, sig = np.array(o[0]["x"]), 0.05
        es.append(Cma(s["n"], lam, x0, sig, rng))
        best.append(dict(island=s["name"], score=-99.0))
    fn, tic, hist = os.path.join(HERE, "search3_%s.json" % tag), time.time(), []
    for g in range(GEN):
        X = [e.ask() for e in es]
        rows = [decode(s, x, harm, tau, fb) for s, xs in zip(isl, X) for x in xs]
        o = judge(rows, m, fb)
        o = second(rows, o, m, fb, ulim)
        for j, (s, e, b) in enumerate(zip(isl, es, best)):
            rr, ww = o[j * lam:(j + 1) * lam], rows[j * lam:(j + 1) * lam]
            f = np.array([score(r, ulim) for r in rr])
            e.tell(f)
            k = int(np.argmax(f))
            if f[k] > b["score"]:
                b.update(score=float(f[k]), row=ww[k], result=rr[k], x=[float(v) for v in X[j][k]], gen=g + 1)
        hist.append([b["score"] for b in best])
        if g % 5 == 4 or g == GEN - 1 or g == 0:
            print("gen %d, %.0f s: %s" % (g + 1, time.time() - tic, "  ".join("%s %+.3f" % (b["island"], b["score"]) for b in best)), flush=True)
            json.dump(dict(tag=tag, harm=harm, tau_ps=tps, ulim=ulim, m=m, f_THz=fb, seed=seed, population=lam, generations=g + 1, evaluations=(g + 1) * len(rows), history=hist, best=best), open(fn, "w"), indent=1)
    for b in best:
        r, w = b["result"], b["row"]
        print("%s: rate %+.4f spread %.3f speed %.3f hmin %.2f lock %.0f | stack %s len %s lev %s tc %.0f | %s" % (b["island"], r["rate"], r["spread"], r["urun"], r["hminrun"], r["lock"], "/".join("%.1f" % v for v in w["stack"]), "/".join("%.0f" % v for v in w["len"]),
              {k: round(v, 2) for k, v in w["lev"].items()}, w.get("tc", 0), " ".join("%s:%d %.3f@%.0f" % (e, k, a, p) for e, k, a, p, _ in w["dr"])))
