# -*- coding: utf-8 -*-
"""Second sitting: the simple closed cells with the S gate of an equal next cell as the load at each end (load.py; load = factor x the cell's own outer S gate).  Same search as s70_simple.py, stack free or fixed.
part test:   the found cell of s70 with loads 0, 0.25, 0.5, 1 without new tuning, both programs (rate of the small odd wave), and a cell with load against the same cell made longer by hand
part search: usage  s75_load.py search <tag> <friction ps> <generations> <seed> <population> <load factor> <kind> [...] [ulim=0.36] [start=file:factor on So]"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import LoadRun, half
from half import F0, LIM, TAU, rates
from cell import cw
from search2 import Cma
from search3 import fold, score

HERE = os.path.dirname(os.path.abspath(__file__))
np.seterr(all="ignore")
opt = dict(a.split("=") for a in sys.argv[2:] if "=" in a)
arg = [a for a in sys.argv[2:] if "=" not in a]


def judge(rows, n, sm, **k):
    return rates(rows, nper=k.pop("nper", 11), last=3, ramp=4.0, dt_factor=k.pop("dtf", 1.2), f0=F0, block=256, n=n, prec=k.pop("prec", "f4"), sm=sm)


def odd_rate_cell(rows, m, nper=18):
    """rate per period of a small odd wave in cell.py's program with the load: difference of two runs with seeds + and - 1e-6 is the odd wave; here: odd part of the ends, small seed, fit over the last 5 periods"""
    r = LoadRun("mirror", [dict(w, seed=1e-7) for w in rows], m, envs={"cw": cw(4.0)}).go(nper)
    a = np.abs(r["odd"][1])
    return [(float(np.log(a[-1, i] / a[-6, i]) / 5), float(r["umax"][-1, i])) for i in range(len(rows))]


if __name__ == "__main__" and sys.argv[1] == "test":
    best = {b["island"]: b["row"] for b in json.load(open(os.path.join(HERE, "s70_u36_085.json")))["best"]}
    w = best["28/6/50:So"]
    w = dict(w, stack=tuple(w["stack"]), dr=[tuple(d) for d in w["dr"]])
    rows = [dict(w, load=f * w["len"][2]) for f in (0.0, 0.25, 0.5, 1.0)] + [dict(w, load=w["len"][2], len=(w["len"][0] * f, w["len"][1] * f, w["len"][2])) for f in (0.94, 0.90, 0.86, 0.82)] + [dict(w, load=w["len"][2], dr=[])]
    t0 = time.time()
    A = judge(rows, 84, 0.2, nper=20, prec="f8", dtf=1.0)
    print("half.py done, %.0f s" % (time.time() - t0), flush=True)
    B = odd_rate_cell(rows, 3)
    for r, a, b in zip(rows, A, B):
        print("load %.1f nm, lengths %s, %s: half.py 84 cells %.3f (%.2f); cell.py 63 cells %.3f (%.2f)" % (r["load"], "/".join("%.1f" % v for v in r["len"]), "pump" if r["dr"] else "no pump", a["rate"], a["urun"], b[0], b[1]), flush=True)
    print("%.0f s" % (time.time() - t0))

if __name__ == "__main__" and sys.argv[1] == "search":
    tag, tps, GEN, seed, lam, lf = arg[0], float(arg[1]), int(arg[2]), int(arg[3]), int(arg[4]), float(arg[5])
    KIND, ulim = arg[6:], float(opt.get("ulim", LIM))
    rng = np.random.default_rng(seed)
    free = opt.get("stack") == "free"

    def decode(kind, x):
        st, g = kind.split(":")
        ln = np.exp(np.log(20.0) + np.log(420.0 / 20.0) * fold(x[:3]))
        lv = float(np.exp(np.log(0.6) + np.log(2.0 / 0.6) * fold(x[3])))
        a = float(fold(x[4]))
        st = [float(v) for v in st.split("/")]
        if free:
            st = [st[0] * 3 ** (2 * float(fold(x[5])) - 1), st[1] * 2 ** (2 * float(fold(x[6])) - 1), st[2] * 3 ** (2 * float(fold(x[7])) - 1)]
        dr = {"SS": [("Si", 2, a, 0.0, "cw"), ("So", 2, a, 0.0, "cw")]}.get(g, [(g, 2, a, 0.0, "cw")])
        return dict(stack=tuple(st), len=tuple(float(v) for v in ln), lev={"T": lv - 1, "Si": 0.0, "So": 0.0}, form="V", tau=TAU * tps / 0.85, dr=dr, load=lf * float(ln[2]))

    best0 = {b["island"].split(":")[1]: b["row"] for b in json.load(open(os.path.join(HERE, "s70_u36_085.json")))["best"]}
    es, best, tic = [], [], time.time()
    for k in KIND:
        r = best0[k.split(":")[1]]
        z = np.array([np.log(r["len"][0] * 0.93 / 20) / np.log(21), np.log(r["len"][1] * 0.90 / 20) / np.log(21), np.log(r["len"][2] / 20) / np.log(21), np.log((1 + r["lev"]["T"]) / 0.6) / np.log(2.0 / 0.6), abs(r["dr"][0][2])] + ([0.5] * 3 if free else []))
        es.append(Cma(len(z), lam, z, 0.10, rng))
        best.append(dict(kind=k, island=k, score=-99.0))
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
        if (g + 1) % 5 == 0:
            print("gen %d, %.0f s: %s" % (g + 1, time.time() - tic, "  ".join("%s %.3f" % (b["kind"], b["score"]) for b in best)), flush=True)
            json.dump(dict(tag=tag, tau_ps=tps, ulim=ulim, load_factor=lf, seed=seed, population=lam, generations=g + 1, best=best), open(os.path.join(HERE, "s75_%s.json" % tag), "w"), indent=1)
    for b in best:
        w = b["row"]
        for n, sm in ((84, 0.2), (84, 0.05), (126, 0.2), (126, 0.05)):
            r = judge([w], n, sm, nper=18, prec="f8", dtf=1.0)[0]
            b["n %d sm %.2f" % (n, sm)] = r
        r0 = judge([dict(w, dr=[])], 84, 0.2, nper=18, prec="f8", dtf=1.0)[0]
        b["no pump"] = r0
        print("%s, load %.2f x own So: stack %s nm, lengths %s nm, density %.3f, voltage %.4f: rate %s; no pump %.3f" % (b["kind"], lf, "/".join("%.2f" % v for v in w["stack"]), "/".join("%.1f" % v for v in w["len"]), 1 + w["lev"]["T"], w["dr"][0][2],
              "; ".join("%s %.3f (%.2f)" % (k, b[k]["rate"], b[k]["urun"]) for k in ("n 84 sm 0.20", "n 84 sm 0.05", "n 126 sm 0.20", "n 126 sm 0.05")), r0["rate"]), flush=True)
    json.dump(dict(tag=tag, tau_ps=tps, ulim=ulim, load_factor=lf, seed=seed, population=lam, generations=GEN, best=best), open(os.path.join(HERE, "s75_%s.json" % tag), "w"), indent=1)
    print("%.0f s" % (time.time() - tic))
