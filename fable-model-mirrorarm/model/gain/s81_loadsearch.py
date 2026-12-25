# -*- coding: utf-8 -*-
"""Second sitting: closed mirrored cells WITH A LOAD, searched for the voltage gain itself.  chain.py; each end drives a capacitor as large as the next cell's outer S gate (= the cell's own), other plate at rest, through Rc ohm um.
Every candidate: one slot of the plan from rest, 2-THz pump on one kind of gate, weak odd 1-THz input (0.002) on SoR and SoL at 0 and 90 degrees.  Score: voltage of the wire (odd, period that ends at 38.864) per input voltage, best phase, minus 20 x (speed above ulim).
usage: s81_loadsearch.py <tag> <friction ps> <generations> <seed> <population> <kind> [...] [ulim=0.36] [Rc=57.2] [load=1.0] [stack=free]      kinds  <top>/<S>/<depth>:<T|Si|So|SS>"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chain import *
from search2 import Cma
from search3 import fold

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
tag, tps, GEN, seed, lam = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
opt = dict(a.split("=") for a in sys.argv[6:] if "=" in a)
KIND = [a for a in sys.argv[6:] if "=" not in a]
ulim, Rc, load, free = float(opt.get("ulim", 0.36)), float(opt.get("Rc", 57.2)), float(opt.get("load", 1.0)), opt.get("stack") == "free"
SPLIT = (20, 13, 7)
rng = np.random.default_rng(seed)
win = {"win": lambda t: window(t, 1)}


def decode(kind, x):
    st, g = kind.split(":")
    ln = np.exp(np.log(20.0) + np.log(420.0 / 20.0) * fold(x[:3]))
    lv = float(np.exp(np.log(0.6) + np.log(2.0 / 0.6) * fold(x[3])))
    a = float(fold(x[4]))
    st = [float(v) for v in st.split("/")]
    if free:
        st = [st[0] * 3 ** (2 * float(fold(x[5])) - 1), st[1] * 2 ** (2 * float(fold(x[6])) - 1), st[2] * 3 ** (2 * float(fold(x[7])) - 1)]
    return dict(stack=tuple(st), len=tuple(float(v) for v in ln), lev={"T": lv - 1}, form="V", tau=TAU * tps / 0.85, load=load, Rc=Rc, pump=[(e, 2, a, 0.0, "win") for e in {"SS": ("Si", "So")}.get(g, (g,))])


def judge(cand, m=SPLIT, scale=1.0, v=0.002, sm=None):
    """voltage gain best; worst phase, speed, for every candidate"""
    if sm is not None:
        cell.SMOOTH = sm
    R = [dict({k: q for k, q in c.items() if k != "pump"}, dr=[(e, k, a * scale, p, n) for e, k, a, p, n in c["pump"]] + [("SoR", 1, v, ph, "win"), ("SoL", 1, -v, ph, "win")]) for c in cand for ph in (0.0, 90.0)]
    c = ChainRun("mirror", R, m, envs=win)
    r = c.go(10)
    cell.SMOOTH = 0.2
    t, y = c.odd()
    Z = phasor_at(t, y, 38.864)
    out = []
    for i, w in enumerate(cand):
        dead = bool((~np.isnan(r["dead"][2 * i:2 * i + 2])).any())
        g = svd2(Z[2 * i], Z[2 * i + 1], v)[1] * shift_factor(w["stack"]) if not dead else (0.0, 0.0)
        out.append(dict(gain=float(g[0]), worst=float(g[1]), speed=float(r["umax"][:, 2 * i:2 * i + 2].max()), dead=dead, hmin=float(r["hmin"][:, 2 * i:2 * i + 2].min())))
    return out


def score(o):
    return -9.0 if o["dead"] else o["gain"] - 20 * max(0.0, o["speed"] - ulim)


if __name__ == "__main__":
    best0 = {b["island"].split(":")[1]: b["row"] for b in json.load(open(os.path.join(HERE, "s70_u36_085.json")))["best"]}
    es, best, tic = [], [], time.time()
    for k in KIND:
        r = best0[k.split(":")[1]]
        z = np.array([np.log(r["len"][0] * 0.85 / 20) / np.log(21), np.log(r["len"][1] * 0.85 / 20) / np.log(21), np.log(r["len"][2] / 20) / np.log(21), np.log((1 + r["lev"]["T"]) / 0.6) / np.log(2.0 / 0.6), abs(r["dr"][0][2])] + ([0.5] * 3 if free else []))
        es.append(Cma(len(z), lam, z, 0.10, rng))
        best.append(dict(kind=k, island=k, score=-99.0))
    for g in range(GEN):
        X = [e.ask() for e in es]
        cand = [decode(k, x) for k, xs in zip(KIND, X) for x in xs]
        o = judge(cand)
        for j, (e, b) in enumerate(zip(es, best)):
            f = np.array([score(r) for r in o[j * lam:(j + 1) * lam]])
            e.tell(f)
            k = int(np.argmax(f))
            if f[k] > b["score"]:
                b.update(score=float(f[k]), cand=cand[j * lam + k], result=o[j * lam + k], x=[float(v) for v in X[j][k]], gen=g + 1)
        if (g + 1) % 3 == 0 or g == 0:
            print("gen %d, %.0f s: %s" % (g + 1, time.time() - tic, "  ".join("%s %.2f (worst %.2f, speed %.2f)" % (b["kind"], b["score"], b["result"]["worst"], b["result"]["speed"]) for b in best)), flush=True)
            json.dump(dict(tag=tag, tau_ps=tps, ulim=ulim, Rc=Rc, load=load, seed=seed, population=lam, generations=g + 1, best=best), open(os.path.join(HERE, "s81_%s.json" % tag), "w"), indent=1)
    cs = [b["cand"] for b in best]
    for name, k in (("63 cells", dict(m=3)), ("63 cells, no pump", dict(m=3, scale=0.0)), ("63 cells, voltage x 0.9", dict(m=3, scale=0.9)), ("63 cells, a quarter of the smoothing", dict(m=3, sm=0.05)), ("63 cells, input 0.03", dict(m=3, v=0.03))):
        for b, r in zip(best, judge(cs, **k)):
            b[name] = r
        print("%s: %s | %.0f s" % (name, "  ".join("%s %.2f; %.2f (%.2f)" % (b["kind"], b[name]["gain"], b[name]["worst"], b[name]["speed"]) for b in best), time.time() - tic), flush=True)
        json.dump(dict(tag=tag, tau_ps=tps, ulim=ulim, Rc=Rc, load=load, seed=seed, population=lam, generations=GEN, best=best), open(os.path.join(HERE, "s81_%s.json" % tag), "w"), indent=1)
    for b in best:
        w = b["cand"]
        print("%s: stack %s nm, lengths %s nm, density %.3f, voltage %.4f" % (b["kind"], "/".join("%.2f" % v for v in w["stack"]), "/".join("%.1f" % v for v in w["len"]), 1 + w["lev"]["T"], w["pump"][0][2]), flush=True)
