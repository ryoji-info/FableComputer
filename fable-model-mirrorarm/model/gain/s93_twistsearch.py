# -*- coding: utf-8 -*-
"""Second sitting: search for closed cells that amplify as an endless chain of directly wired cells, with the RIGHT wave this time: ring of two cells with one crossed link (chain2.py) = phase step of 90 degrees from cell to cell, the wave that decays least (s91_modes.log).
Replaces s87_ringsearch.py, which judged a ring of one cell (equal phase in all cells).  All pumps in step, steady 2-THz voltage on one electrode.  Judge: rate of the odd wave per ps (last 6 of 20 periods) with a limit for the speed.
usage: s93_twistsearch.py <tag> <friction ps> <generations> <seed> <population> <kind> [ulim=0.386] [Rc=57.2] [stack=free]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chain2 import *
from search2 import Cma
from search3 import fold

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
tag, tps, GEN, seed, lam, kind = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
opt = dict(a.split("=") for a in sys.argv[7:] if "=" in a)
ulim, Rc, free = float(opt.get("ulim", 0.386)), float(opt.get("Rc", 57.2)), opt.get("stack") == "free"
rng = np.random.default_rng(seed)
st0, gate = kind.split(":")
st0 = [float(v) for v in st0.split("/")]


def decode(x):
    ln = np.exp(np.log(20.0) + np.log(420.0 / 20.0) * fold(x[:3]))
    lv = float(np.exp(np.log(0.6) + np.log(2.0 / 0.6) * fold(x[3])))
    st = [st0[0] * 3 ** (2 * float(fold(x[6])) - 1), st0[1] * 2 ** (2 * float(fold(x[7])) - 1), st0[2] * 3 ** (2 * float(fold(x[8])) - 1)] if free else st0
    return dict(stack=tuple(st), len=tuple(float(v) for v in ln), lev={"T": lv - 1}, tau=TAU * tps / 0.85, Rc=Rc, zeta=float(np.exp(np.log(0.15) + np.log(1.0 / 0.15) * fold(x[5]))), pump=[(gate, float(fold(x[4])), 0.0)])


def score(o):
    return -9.0 if o["dead"] or not math.isfinite(o["rate"]) else min(o["rate"], 1.0) - 0.5 * max(0.0, o["spread"] - 0.1) - 5 * max(0.0, o["speed"] - ulim)


r = {b["island"].split(":")[1]: b["row"] for b in json.load(open(os.path.join(HERE, "s70_u36_085.json")))["best"]}[gate]
f0 = 0.95
z = np.array([np.log(r["len"][0] * f0 / 20) / np.log(21), np.log(r["len"][1] * f0 / 20) / np.log(21), np.log(r["len"][2] / 20) / np.log(21), np.log((1 + r["lev"]["T"]) / 0.6) / np.log(2.0 / 0.6), abs(r["dr"][0][2]) * 0.9, np.log(0.45 / 0.15) / np.log(1 / 0.15)] + ([0.5] * 3 if free else []))
es, best, tic = Cma(len(z), lam, z, 0.05, rng), dict(kind=kind, score=-99.0), time.time()
save = lambda g: json.dump(dict(tag=tag, tau_ps=tps, ulim=ulim, Rc=Rc, seed=seed, population=lam, generations=g, best=[best]), open(os.path.join(HERE, "s93_%s.json" % tag), "w"), indent=1)
for g in range(GEN):
    X = es.ask()
    cand = [decode(x) for x in X]
    if g == 0:
        cand[0] = decode(z)
        X[0], es.y[0] = z, 0.0
    o = ring_rates(cand, nper=20, last=6)
    f = np.array([score(v) for v in o])
    es.tell(f)
    k = int(np.argmax(f))
    if f[k] > best["score"]:
        best.update(score=float(f[k]), cand=cand[k], result=o[k], gen=g + 1)
    if g == 0:
        print("start: rate %.3f (speed %.3f)" % (o[0]["rate"], o[0]["speed"]), flush=True)
    b = best
    print("gen %d, %.0f s: best %.3f (%.3f) of gen %d, %s nm, density %.2f, zeta %.2f, voltage %.3f%s; this gen: best %.3f, median %.3f" % (g + 1, time.time() - tic, b["result"]["rate"], b["result"]["speed"], b["gen"], "/".join("%.0f" % v for v in b["cand"]["len"]), 1 + b["cand"]["lev"]["T"], b["cand"]["zeta"], b["cand"]["pump"][0][1], ", stack %s" % "/".join("%.1f" % v for v in b["cand"]["stack"]) if free else "", f.max(), np.median(f)), flush=True)
    save(g + 1)
c = [best["cand"]]
for name, kw in (("ring of 4, random start", dict(N=4, twist=False, nper=28)), ("63 cells", dict(m=(32, 20, 11))), ("63 cells, a quarter of the smoothing", dict(m=(32, 20, 11), sm=0.05)), ("84 cells", dict(m=(42, 27, 15))), ("no pump", dict(scale=0.0)), ("voltage x 0.9", dict(scale=0.9)), ("voltage x 1.1", dict(scale=1.1))):
    best[name] = ring_rates(c, **kw)[0]
    print("%s: %.3f (%.3f) | %.0f s" % (name, best[name]["rate"], best[name]["speed"], time.time() - tic), flush=True)
    save(GEN)
for name, ch in (("friction 0.40 ps", dict(tau=TAU * 0.40 / 0.85)), ("friction 0.60 ps", dict(tau=TAU * 0.60 / 0.85)), ("friction 1.0 ps", dict(tau=TAU / 0.85)), ("contact 100 ohm um", dict(Rc=100.0)), ("contact 20 ohm um", dict(Rc=20.0))):
    best[name] = ring_rates([dict(best["cand"], **ch)])[0]
    print("%s: %.3f (%.3f) | %.0f s" % (name, best[name]["rate"], best[name]["speed"], time.time() - tic), flush=True)
    save(GEN)
w = best["cand"]
print("stack %s nm, lengths %s nm, density %.4f, voltage %.4f (shift), zeta %.3f" % ("/".join("%.2f" % v for v in w["stack"]), "/".join("%.1f" % v for v in w["len"]), 1 + w["lev"]["T"], w["pump"][0][1], w["zeta"]), flush=True)
