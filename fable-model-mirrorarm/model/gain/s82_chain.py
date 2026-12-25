# -*- coding: utf-8 -*-
"""Second sitting: a chain of equal closed mirrored cells, each end wired to the outer S gate of the next cell (chain.py: exact two-way coupling, Rc in series at every end; the last cell drives a capacitor as large as one such gate).
Cell i: 2-THz pump (on Si or T) inside the plan's window (on for 0.8 slot, edges 1 ps), window delta slots later than that of cell i-1, pump phase theta degrees later (2-THz phase).  Input: weak odd 1-THz voltage on the outer S gates of cell 0 inside its window, 0 and 90 degrees.
Output of cell i: odd wire voltage, period that ends 38.864 + i delta slot; best input phase.  stage gain = output of the last cell / output of the one before it.
dummy=1: the last cell is only the load of the one before it, the score takes the cells before it.
usage: s82_chain.py search <tag> <friction ps> <generations> <seed> <population> <search file> <kind> [n=3] [ulim=0.36] [Rc=57.2] [delta=0.5]      free: three lengths, density, voltage, theta, zeta (0.1 to 1: part of the outer stretch that the input gate covers);  delta=0.4,0.5 tries several delays in the first scan and searches with the first one"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chain import *
from search2 import Cma
from search3 import fold

HERE = os.path.dirname(os.path.abspath(__file__))


def chain_rows(c, n, v, ph, base, scale=1.0, sign=None):
    """rows of one chain; base = index of its first row"""
    R = []
    for i in range(n):
        r = dict(stack=c["stack"], len=c["len"], lev=c["lev"], form="V", tau=c["tau"], Rc=c.get("Rc", 57.2), zeta=c.get("zeta", 1.0), dr=[(e, 2, a * scale, p + c["theta"] * i, "w%d" % i) for e, a, p in c["pump"]])
        if i == 0:
            r["dr"] += [("SoR", 1, v, ph, "w0"), ("SoL", 1, -v, ph, "w0")]
        if i < n - 1:
            r["to"] = base + i + 1
        else:
            r["load"] = c.get("zeta", 1.0) * c.get("last", 1.0)
        R.append(r)
    return R


def run_chains(cand, n=3, m=(20, 13, 7), v=0.002, phases=(0.0, 90.0), scale=1.0, sm=None, extra=0.0, dtf=1.0):
    """all candidates in one batch must have the same delta (the windows are shared): run per delta"""
    out = [None] * len(cand)
    for dl in sorted({c["delta"] for c in cand}):
        ii = [i for i, c in enumerate(cand) if c["delta"] == dl]
        if sm is not None:
            cell.SMOOTH = sm
        R = []
        for i in ii:
            for ph in phases:
                R += chain_rows(cand[i], n, v, ph, len(R), scale)
        env = {"w%d" % k: (lambda t, k=k: window(t - k * dl * SLOT, 1)) for k in range(n)}
        c = ChainRun("mirror", R, m, envs=env, dt_factor=dtf)
        r = c.go(int(math.ceil((38.864 + (n - 1) * dl * SLOT) * F0 + extra)))
        cell.SMOOTH = 0.2
        t, y = c.odd()
        q = 0
        for i in ii:
            o = dict(Z=[], speed=[], dead=False)
            for ph in phases:
                o["Z"].append([complex(phasor_at(t, y[:, q + k:q + k + 1], 38.864 + k * dl * SLOT)[0]) for k in range(n)])
                o["speed"].append([float(r["umax"][:, q + k].max()) for k in range(n)])
                o["dead"] = o["dead"] or bool((~np.isnan(r["dead"][q:q + n])).any())
                q += n
            sf = shift_factor(cand[i]["stack"])
            if len(phases) == 2 and not o["dead"]:
                g = []
                for k in range(n):
                    U, s, Vh = svd2(o["Z"][0][k], o["Z"][1][k], v)
                    g.append((float(s[0] * sf), float(s[1] * sf)))
                U, s, Vh = svd2(o["Z"][0][-1], o["Z"][1][-1], v)
                best = Vh[0]                                                          # input phase that is best for the last cell
                o["gain"] = g
                o["along"] = [float(abs(best[0] * o["Z"][0][k] + best[1] * o["Z"][1][k]) / v * sf) for k in range(n)]          # voltage at each cell per input voltage, for that input phase
                o["phase_in"] = float(np.degrees(np.arctan2(best[1], best[0])))
            out[i] = o
    return out


SKIP = 0


def score(o, ulim):
    if o["dead"] or "along" not in o:
        return -9.0
    a = o["along"][:len(o["along"]) - SKIP]
    s = max(max(x) for x in o["speed"])
    return a[-1] / max(a[-2], 1e-9) * min(1.0, a[-1] / a[0] if a[0] > 0 else 0.0) ** 0.5 - 20 * max(0.0, s - ulim)


if __name__ == "__main__" and sys.argv[1] == "search":
    torch.set_num_threads(2)
    tag, tps, GEN, seed, lam, fn, kind = sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7], sys.argv[8]
    opt = dict(a.split("=") for a in sys.argv[9:] if "=" in a)
    n, ulim, Rc = int(opt.get("n", 3)), float(opt.get("ulim", 0.36)), float(opt.get("Rc", 57.2))
    SKIP = int(opt.get("dummy", 0))
    rng = np.random.default_rng(seed)
    b = [q for q in json.load(open(os.path.join(HERE, fn)))["best"] if q["island"] == kind][0]
    b = b["cand"] if "cand" in b else dict(b["row"], pump=b["row"]["dr"])
    gate = b["pump"][0][0]
    DL = tuple(float(q) for q in opt.get("delta", "0.5").split(","))
    ZE = float(opt.get("zeta", 0.3))

    def decode(x):
        ln = np.exp(np.log(20.0) + np.log(420.0 / 20.0) * fold(x[:3]))
        lv = float(np.exp(np.log(0.6) + np.log(2.0 / 0.6) * fold(x[3])))
        return dict(stack=tuple(b["stack"]), len=tuple(float(q) for q in ln), lev={"T": lv - 1}, tau=TAU * tps / 0.85, Rc=Rc, pump=[(gate, float(fold(x[4])), 0.0)], theta=360.0 * float(x[5]), delta=DL[0], zeta=float(np.exp(np.log(0.1) + np.log(10.0) * fold(x[6]))))

    z = np.array([np.log(v / 20) / np.log(21) for v in b["len"]] + [np.log((1 + b["lev"]["T"]) / 0.6) / np.log(2.0 / 0.6), b["pump"][0][2], 0.5, np.log(ZE / 0.1) / np.log(10.0)])
    tic, best = time.time(), dict(score=-99.0)
    first = []
    for th in np.arange(0, 360, 30.0):                                                # first: the pump phase from cell to cell, with the cell as found (three delays)
        for dl in DL:
            first.append(dict(decode(z), theta=float(th), delta=dl))
    o = run_chains(first, n)
    f = [score(q, ulim) for q in o]
    k = int(np.argmax(f))
    for dl in DL:
        print("cell as found, delta %.1f: theta, voltage per input at cells 1..%d: %s" % (dl, n, "  ".join("%d: %s" % (c["theta"], "/".join("%.2f" % a for a in q.get("along", [0]))) for c, q in zip(first, o) if c["delta"] == dl)), flush=True)
    best.update(score=f[k], cand=first[k], result=dict(along=o[k].get("along"), speed=o[k]["speed"], gain=o[k].get("gain")), gen=0)
    z[5] = first[k]["theta"] / 360.0
    print("best start: theta %.0f delta %.1f score %.2f, %.0f s" % (first[k]["theta"], first[k]["delta"], f[k], time.time() - tic), flush=True)
    e = Cma(7, lam, z, 0.08, rng)
    for g in range(GEN):
        X = e.ask()
        cand = [decode(x) for x in X]
        o = run_chains(cand, n)
        f = np.array([score(q, ulim) for q in o])
        e.tell(f)
        k = int(np.argmax(f))
        if f[k] > best["score"]:
            best = dict(score=float(f[k]), cand=cand[k], result=dict(along=o[k]["along"], speed=o[k]["speed"], gain=o[k]["gain"]), gen=g + 1)
        c = best["cand"]
        print("gen %d, %.0f s: score %.2f, along %s, speed %.2f, lengths %s, density %.2f, voltage %.3f, theta %.0f, delta %.2f, zeta %.2f" % (g + 1, time.time() - tic, best["score"], "/".join("%.2f" % a for a in best["result"]["along"]), max(max(s) for s in best["result"]["speed"]),
              "/".join("%.0f" % v for v in c["len"]), 1 + c["lev"]["T"], c["pump"][0][1], c["theta"] % 360, c["delta"], c["zeta"]), flush=True)
        json.dump(dict(tag=tag, tau_ps=tps, n=n, ulim=ulim, Rc=Rc, seed=seed, population=lam, generations=g + 1, start=dict(file=fn, kind=kind), best=best), open(os.path.join(HERE, "s82_%s.json" % tag), "w"), indent=1)
