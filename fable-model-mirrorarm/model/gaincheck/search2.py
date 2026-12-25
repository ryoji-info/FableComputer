# -*- coding: utf-8 -*-
"""Checker's own search for a missed case: closed mirrored cells (no contact, no load), all lengths, stack distances, density levels, and voltages on Si, T and So at once, each with its own phase.
Judge: growth rate of the odd wave (tdg.floquet) with a penalty when the fluid is faster than the limit.  Method: CMA-ES (evolution strategy with covariance adaptation), written here.
usage: search.py <tag> <pump: 2 | 1 | 12 | 05> <tau_ps> <speed limit> <generations> <population> <seed> [start json]
   2: voltages at 2 THz;  1: voltages at 1 THz (an even 1-THz clock);  12: 1 THz and 2 THz together;  the bit wave has 1 THz in the first three.   05: 1-THz voltages, bit wave near 0.5 THz (rate still per ps)"""
import json
import os
import sys
import time
import warnings

from tdg import *

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))


class CMA:
    def __init__(self, x0, sig, pop, seed):
        self.n, self.lam = len(x0), pop
        self.mu = pop // 2
        w = np.log(self.mu + 0.5) - np.log(np.arange(1, self.mu + 1))
        self.w = w / w.sum()
        self.mue = 1 / (self.w ** 2).sum()
        n = self.n
        self.cc, self.cs = (4 + self.mue / n) / (n + 4 + 2 * self.mue / n), (self.mue + 2) / (n + self.mue + 5)
        self.c1 = 2 / ((n + 1.3) ** 2 + self.mue)
        self.cm = min(1 - self.c1, 2 * (self.mue - 2 + 1 / self.mue) / ((n + 2) ** 2 + self.mue))
        self.d = 1 + 2 * max(0, math.sqrt((self.mue - 1) / (n + 1)) - 1) + self.cs
        self.pc, self.ps, self.C = np.zeros(n), np.zeros(n), np.eye(n)
        self.m, self.s = np.array(x0, float), sig
        self.rng = np.random.default_rng(seed)
        self.chi = math.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))

    def ask(self):
        w, B = np.linalg.eigh(self.C)
        self.A = B * np.sqrt(np.maximum(w, 1e-14))
        self.iA = (B / np.sqrt(np.maximum(w, 1e-14))) @ B.T
        self.Y = self.rng.standard_normal((self.lam, self.n)) @ self.A.T
        return self.m + self.s * self.Y

    def tell(self, f):
        k = np.argsort(f)[:self.mu]
        y = self.w @ self.Y[k]
        self.m = self.m + self.s * y
        self.ps = (1 - self.cs) * self.ps + math.sqrt(self.cs * (2 - self.cs) * self.mue) * (self.iA @ y)
        hs = np.linalg.norm(self.ps) / math.sqrt(1 - (1 - self.cs) ** 40) < (1.4 + 2 / (self.n + 1)) * self.chi
        self.pc = (1 - self.cc) * self.pc + hs * math.sqrt(self.cc * (2 - self.cc) * self.mue) * y
        self.C = (1 - self.c1 - self.cm) * self.C + self.c1 * np.outer(self.pc, self.pc) + self.cm * (self.Y[k].T * self.w) @ self.Y[k]
        self.s *= math.exp(self.cs / self.d * (np.linalg.norm(self.ps) / self.chi - 1))


LO = dict(l1=60, l2=50, l3=40, dt=4, ds=2, db=4, nT=-0.5, nI=-0.4, nO=-0.4)
HI = dict(l1=700, l2=500, l3=400, dt=60, ds=30, db=100, nT=0.8, nI=0.4, nO=0.4)
GEO = list(LO)


KW = float(os.environ.get('GC_KW', 20))
OFF = [e for e in os.environ.get('GC_OFF', '').split(',') if e]              # electrodes without a fast voltage
FLAT = os.environ.get('GC_FLAT', '') == '1'                                  # uniform rest density
NE = tuple(int(v) for v in os.environ.get('GC_NE', '4-3-1').split('-'))


def build(x, pump, tau_ps, kw=KW):
    """vector (geometry in 0..1 by reflection, then a cos/sin pair for each voltage) -> row"""
    n = len(GEO)
    z = np.abs(((np.asarray(x[:n]) + 1) % 2) - 1)                              # reflect into 0..1
    v = {}
    for i, k in enumerate(GEO):
        v[k] = LO[k] * (HI[k] / LO[k]) ** z[i] if k[0] in "ld" else LO[k] + (HI[k] - LO[k]) * z[i]
    dr = []
    harm = dict([("2", (2,)), ("1", (1,)), ("12", (1, 2)), ("05", (1,))])[pump]
    a = np.asarray(x[n:]) * 0.4
    j = 0
    for h in harm:
        for e in ("Si", "T", "So"):
            c, s = (a[j], a[j + 1]) if e not in OFF else (0.0, 0.0)
            j += 2
            dr.append((e, h, float(math.hypot(c, s)), float(math.degrees(math.atan2(s, c))), "cw"))
    if FLAT:
        v["nI"] = v["nO"] = 0.0
    return dict(stack=(v["dt"], v["ds"], v["db"]), len=(v["l1"], v["l2"], v["l3"]), lev={"T": v["nT"], "Si": v["nI"], "So": v["nO"]}, form="V", dr=dr, tau=tau_ps * TAU / 0.85, kw=kw)


def encode(row, pump):
    """row -> vector (inverse of build)"""
    v = dict(l1=row["len"][0], l2=row["len"][1], l3=row["len"][2], dt=row["stack"][0], ds=row["stack"][1], db=row["stack"][2], nT=row["lev"].get("T", 0), nI=row["lev"].get("Si", 0), nO=row["lev"].get("So", 0))
    z = [min(max(math.log(v[k] / LO[k]) / math.log(HI[k] / LO[k]) if k[0] in "ld" else (v[k] - LO[k]) / (HI[k] - LO[k]), 0.01), 0.99) for k in GEO]
    d = {(e, h): (a, ph) for e, h, a, ph, *_ in row["dr"]}
    for h in dict([("2", (2,)), ("1", (1,)), ("12", (1, 2)), ("05", (1,))])[pump]:
        for e in ("Si", "T", "So"):
            a, ph = d.get((e, h), (0.0, 0.0))
            z += [a * math.cos(math.radians(ph)) / 0.4, a * math.sin(math.radians(ph)) / 0.4]
    return z


def judge(rows, limit, pump, ne=NE, p=int(os.environ.get('GC_P', 3)), nset=12, nkry=5, grade=float(os.environ.get('GC_GRADE', 0))):
    """cost and results.  pump 05: the map covers two clock periods, so that a 0.5-THz wave is seen in full"""
    r, d = floquet(rows, nset=nset, nkry=nkry, ne=ne, p=p, grade=grade)
    f = []
    for v in r:
        if pump in ('1', '05') and not v["dead"]:                                  # which wave: 1 THz turns by about 0 per ps, 0.5 THz by about 180 degrees
            ok = [a for a in v["all"] if (abs(a[1]) < 60 if pump == '1' else abs(a[1]) > 120)]
            v["rate"], v["turn"] = ok[0] if ok else (-3.0, 90.0)
        v["cost"] = 9.0 if v["dead"] or not np.isfinite(v["rate"]) else -v["rate"] + 12 * max(0.0, v["speed"] - limit) + 3 * max(0.0, 0.3 - v["hmin"]) + 20 * max(0, v["drift"] - 0.02)
        f.append(v["cost"])
    return np.array(f), r


if __name__ == "__main__":
    tag, pump, tau_ps, limit, gens, pop, seed = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
    nv = len(GEO) + 6 * (2 if pump == "12" else 1)
    if len(sys.argv) > 8:
        x0 = np.array(encode(json.load(open(sys.argv[8]))["best"]["row"], pump))
        sg = float(os.environ.get('GC_SIG', 0.05))
    else:
        x0 = np.concatenate([np.random.default_rng(seed + 100).uniform(0.2, 0.8, len(GEO)), np.random.default_rng(seed + 200).normal(0, 0.4, nv - len(GEO))])
        sg = 0.25
    es = CMA(x0, sg, pop, seed)
    best = dict(cost=9e9)
    hist, t0 = [], time.time()
    out = os.path.join(HERE, "search_%s.json" % tag)
    for g in range(gens):
        X = es.ask()
        rows = [build(x, pump, tau_ps) for x in X]
        try:
            f, r = judge(rows, limit, pump)
        except Exception as ex:
            print("generation %d failed: %s" % (g, ex), flush=True)
            break
        k = int(np.argmin(f))
        if f[k] < best["cost"]:
            best = dict(cost=float(f[k]), x=[float(v) for v in X[k]], row=rows[k], res=r[k])
        es.tell(f)
        hist.append((float(np.median(f)), float(f[k]), best["cost"]))
        print("gen %d (%.0f s) best now %.4f (rate %.4f speed %.3f)  median %.3f  best so far %.4f  sigma %.3f" % (g + 1, time.time() - t0, f[k], r[k]["rate"], r[k]["speed"], np.median(f), best["cost"], es.s), flush=True)
        json.dump(dict(tag=tag, pump=pump, tau_ps=tau_ps, limit=limit, gens=g + 1, pop=pop, seed=seed, best=best, mean=[float(v) for v in es.m], sigma=es.s, hist=hist), open(out, "w"), indent=1)
    b = best["row"]
    print("best row:", json.dumps(b), best["res"], flush=True)
