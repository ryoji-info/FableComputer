# -*- coding: utf-8 -*-
"""Second sitting: search for closed cells that amplify as an endless wired chain.  Every cell is equal, all pumps in step (theta 0), each end wired through Rc to the input gate of the next cell (part zeta of the outer stretch).
Ring of N = 1 cell (its own ends drive its own input gates: the wave with the same phase in all cells); the best rows are repeated with N = 4.  Judge: decay of the odd wave per ps (last 8 of 24 periods), steady pump, speed limit ulim.
usage: s87_ringsearch.py <tag> <friction ps> <generations> <seed> <population> <kind> [...] [ulim=0.386] [Rc=57.2] [stack=free]"""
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


def ring_rate(cand, N=1, m=(20, 13, 7), nper=24, last=8, sm=None, scale=1.0, load=False):
    """rates of the whole odd wave, one ring of N cells per candidate; load=True: no ring, the wire carries a capacitor (other plate at rest)"""
    if sm is not None:
        cell.SMOOTH = sm
    rng = np.random.default_rng(3)
    R = []
    for c in cand:
        base = len(R)
        for i in range(N):
            r = dict(stack=tuple(c["stack"]), len=tuple(c["len"]), lev=c["lev"], form="V", tau=c["tau"], Rc=c["Rc"], zeta=c["zeta"], seed=1e-4 if N == 1 else 1e-4 * rng.normal(), dr=[(p[0], 2, p[1] * scale, p[2], "cw") for p in c["pump"]])
            r.update(dict(load=c["zeta"]) if load else dict(to=base + (i + 1) % N))
            R.append(r)
    k = ChainRun("mirror", R, m, envs={"cw": cw(4.0)})
    cell.SMOOTH = 0.2
    dx = torch.tensor(k.g.dx)
    logs = []

    def hook(per, Z, umax):
        ho, qo = 0.5 * (k.h - k.h.flip(0)), 0.5 * (k.q + k.q.flip(0))
        e = (dx * (k.mK * ho ** 2 + (0.5 * (qo[1:] + qo[:-1])) ** 2)).sum(0)
        logs.append(0.5 * np.log(e.numpy().reshape(-1, N).sum(1)))
        return False

    r = k.go(nper, stop=hook)
    G = np.array(logs)
    um, dead = r["umax"].max(0).reshape(-1, N).max(1), (~np.isnan(r["dead"])).reshape(-1, N).any(1)
    out = []
    for i in range(len(cand)):
        g = np.diff(G[-last - 1:, i])
        out.append(dict(rate=float(g.mean()) if not dead[i] else -9.0, spread=float(np.ptp(g)), speed=float(um[i]), last_speed=float(r["umax"][-1].reshape(-1, N).max(1)[i]), dead=bool(dead[i])))
    return out


def score(o, ulim):
    return -9.0 if o["dead"] or not math.isfinite(o["rate"]) else min(o["rate"], 1.0) - 0.5 * max(0.0, o["spread"] - 0.1) - 5 * max(0.0, o["speed"] - ulim)


if __name__ == "__main__":
    tag, tps, GEN, seed, lam = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    opt = dict(a.split("=") for a in sys.argv[6:] if "=" in a)
    KIND = [a for a in sys.argv[6:] if "=" not in a]
    ulim, Rc, free = float(opt.get("ulim", 0.386)), float(opt.get("Rc", 57.2)), opt.get("stack") == "free"
    rng = np.random.default_rng(seed)

    def decode(kind, x):
        st, g = kind.split(":")
        ln = np.exp(np.log(20.0) + np.log(420.0 / 20.0) * fold(x[:3]))
        lv = float(np.exp(np.log(0.6) + np.log(2.0 / 0.6) * fold(x[3])))
        st = [float(v) for v in st.split("/")]
        if free:
            st = [st[0] * 3 ** (2 * float(fold(x[6])) - 1), st[1] * 2 ** (2 * float(fold(x[7])) - 1), st[2] * 3 ** (2 * float(fold(x[8])) - 1)]
        return dict(stack=tuple(st), len=tuple(float(v) for v in ln), lev={"T": lv - 1}, tau=TAU * tps / 0.85, Rc=Rc, zeta=float(np.exp(np.log(0.1) + np.log(10.0) * fold(x[5]))), pump=[(g, float(fold(x[4])), 0.0)])

    best0 = {b["island"].split(":")[1]: b["row"] for b in json.load(open(os.path.join(HERE, "s70_u36_085.json")))["best"]}
    es, best, tic = [], [], time.time()
    for k in KIND:
        r = best0[k.split(":")[1]]
        z = np.array([np.log(r["len"][0] * 0.95 / 20) / np.log(21), np.log(r["len"][1] * 0.95 / 20) / np.log(21), np.log(r["len"][2] / 20) / np.log(21), np.log((1 + r["lev"]["T"]) / 0.6) / np.log(2.0 / 0.6), abs(r["dr"][0][2]) * 0.9, np.log(0.45 / 0.1) / np.log(10.0)] + ([0.5] * 3 if free else []))
        es.append(Cma(len(z), lam, z, 0.06, rng))
        best.append(dict(kind=k, island=k, score=-99.0))
    for g in range(GEN):
        X = [e.ask() for e in es]
        cand = [decode(k, x) for k, xs in zip(KIND, X) for x in xs]
        o = ring_rate(cand)
        for j, (e, b) in enumerate(zip(es, best)):
            f = np.array([score(r, ulim) for r in o[j * lam:(j + 1) * lam]])
            e.tell(f)
            k = int(np.argmax(f))
            if f[k] > b["score"]:
                b.update(score=float(f[k]), cand=cand[j * lam + k], result=o[j * lam + k], gen=g + 1)
        if (g + 1) % 2 == 0 or g == 0:
            print("gen %d, %.0f s: %s" % (g + 1, time.time() - tic, "  ".join("%s %.3f (%.2f) %s zeta %.2f a %.3f" % (b["kind"], b["result"]["rate"], b["result"]["speed"], "/".join("%.0f" % v for v in b["cand"]["len"]), b["cand"]["zeta"], b["cand"]["pump"][0][1]) for b in best)), flush=True)
            json.dump(dict(tag=tag, tau_ps=tps, ulim=ulim, Rc=Rc, seed=seed, population=lam, generations=g + 1, best=best), open(os.path.join(HERE, "s87_%s.json" % tag), "w"), indent=1)
    cs = [b["cand"] for b in best]
    for name, k in (("ring of 4", dict(N=4)), ("finer grid, a quarter of the smoothing", dict(m=(32, 20, 11), sm=0.05)), ("no pump", dict(scale=0.0)), ("voltage x 0.9", dict(scale=0.9)), ("the cell alone with a capacitor", dict(load=True))):
        for b, r in zip(best, ring_rate(cs, **k)):
            b[name] = r
        print("%s: %s | %.0f s" % (name, "  ".join("%s %.3f (%.2f)" % (b["kind"], b[name]["rate"], b[name]["speed"]) for b in best), time.time() - tic), flush=True)
        json.dump(dict(tag=tag, tau_ps=tps, ulim=ulim, Rc=Rc, seed=seed, population=lam, generations=GEN, best=best), open(os.path.join(HERE, "s87_%s.json" % tag), "w"), indent=1)
    for b in best:
        w = b["cand"]
        print("%s: stack %s nm, lengths %s nm, density %.3f, voltage %.4f, zeta %.3f" % (b["kind"], "/".join("%.2f" % v for v in w["stack"]), "/".join("%.1f" % v for v in w["len"]), 1 + w["lev"]["T"], w["pump"][0][1], w["zeta"]), flush=True)
