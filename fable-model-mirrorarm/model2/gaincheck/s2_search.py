# -*- coding: utf-8 -*-
"""Claim 1, the case that lane D may have missed (second sitting): search for a closed pumped cell under law G that comes over the onset inside the limits, with gates down to a smaller distance than lane D's 5 nm.
Judge: s2_half.py (my own fast program).  Evolution: my own form of the covariance-matrix method (weights, two paths, rank-one and rank-mu update).
Variables: log dT, log dS, log dB, log l1, log l2, log l3, T, aSi, aSo, phSo (phSi = 0), and with 'three' also aT, phT.
Merit: growth rate per ps  - 25 x (speed - 0.358 if above)  - 5 x (lowest density allowed + 0.005 - density if below)  - penalties for leaving the box.
usage: s2_search.py <name> <start: best|W|loaded|rand<seed>|file:<json>:<index>> key=value ...
   keys: dmin=2 (smallest gate distance, nm)  hmin=0.30  umax=0.36  N=48  pop=96  gens=60  sigma=0.25  seed=1  three=0  ft=1 (friction time / 0.85 ps)  minutes=20  lmin=20 (shortest stretch, nm)  dSfix=0 (keep dS at this value)  ramp=4 (switching on of the pump, time units)  cfl=1  nset=14 (periods before the reading)  dTmax=120 dBmax=150 lmax=700 (upper ends of the box, nm; lane D: 80, 120, 450)  load=0 (1: with the next gate of the cell's own size as load behind R=57.2 ohm um)"""
import json
import os
import sys
import time

from s2_half import *
from s2_halfload import evaluate_load

HERE = os.path.dirname(os.path.abspath(__file__))
POOL = None


def decode(z, o):
    """search numbers -> rows of s2_half (13 numbers + friction factor), and the distance from the box"""
    z = np.atleast_2d(z)
    n = len(z)
    lo = np.log(np.array([o["dmin"], o["dmin"], o["dmin"], o["lmin"], o["lmin"], o["lmin"]]))
    hi = np.log(np.array([o["dTmax"], 60.0, o["dBmax"], o["lmax"], o["lmax"], o["lmax"]]))
    y = z[:, :6]
    c = np.clip(y, lo, hi)
    out = ((y - c) ** 2).sum(1)
    d = np.exp(c)
    if o["dSfix"]:
        d[:, 1] = o["dSfix"]
    tot = d[:, 3:6].sum(1)
    big = np.maximum(tot / 1300.0, 1.0)                                            # no longer than 1.3 um per half
    d[:, 3:6] /= big[:, None]
    out += (big - 1) ** 2
    T = np.clip(z[:, 6], -0.6, 1.5)
    out += (z[:, 6] - T) ** 2
    a1, a2 = np.clip(z[:, 7], 0, 1.2), np.clip(z[:, 8], 0, 1.5)
    out += (z[:, 7] - a1) ** 2 + (z[:, 8] - a2) ** 2
    r = np.zeros((n, 14))
    r[:, :6], r[:, 6], r[:, 7], r[:, 9], r[:, 10], r[:, 13] = d, T, a1, a2, np.degrees(z[:, 9]) % 360, o["ft"]
    if z.shape[1] > 10:
        a3 = np.clip(z[:, 10], 0, 1.0)
        out += (z[:, 10] - a3) ** 2
        r[:, 11], r[:, 12] = a3, np.degrees(z[:, 11]) % 360
    return r, out


def encode(c, three):
    z = list(np.log(np.array(c[:6], float))) + [c[6], c[7], c[9], math.radians(c[10] - c[8])]
    if three:
        z += [c[11], math.radians(c[12] - c[8])]
    return np.array(z)


def merit(r, out, o):
    kw = dict(N=o["N"], filt=o["filt"], pool=POOL, nset=int(o["nset"]), nmes=6, ramp=o["ramp"], cfl=o["cfl"])
    e = evaluate_load(r, R=o["R"], load=o["load"], **kw) if o["load"] else evaluate(r, **kw)
    rate = np.where(np.isfinite(e["rate"]), e["rate"], -4.0)
    f = rate - 25 * np.maximum(e["speed"] - (o["umax"] - 0.002), 0) - 5 * np.maximum(o["hmin"] + 0.005 - e["hmin"], 0) - 3 * out
    f = np.where(e["dead"], -5.0 - 3 * out, f)
    return f, e


def rand_start(seed, o, n=1500):
    """random cells whose lowest odd wave at rest lies near 1 THz (from a one-dimensional estimate by my exact small waves is not needed: the fast program tells), voltages brought near the speed limit in two steps; the best one is the start"""
    rng = np.random.default_rng([9, seed])
    z = np.zeros((n, 12 if o["three"] else 10))
    lo, hi = np.log([10, o["dmin"], 5, 25, 25, 25]), np.log([110, min(4 * o["dmin"], 20), 120, 420, 420, 420])
    z[:, :6] = rng.uniform(lo, hi, (n, 6))
    z[:, 6] = rng.uniform(-0.3, 0.8, n)
    kind = rng.integers(0, 3, n)
    z[:, 7] = np.where(kind != 1, rng.uniform(0.05, 0.35, n), 0)
    z[:, 8] = np.where(kind != 0, rng.uniform(0.05, 0.5, n), 0)
    z[:, 9] = rng.uniform(0, 2 * np.pi, n)
    # lengths scaled so that the first or second odd wave of the uniform estimate lies at 1.0 to 1.15 THz
    r, _ = decode(z, o)
    c = lambda d: np.sqrt(stiff(1 + r[:, 6], g_of(d)) * (1 + r[:, 6]))
    cs, cg = c(1 / (1 / r[:, 0] + 1 / r[:, 1])), c(1 / (1 / r[:, 0] + 1 / (r[:, 1] + r[:, 2])))
    t = (r[:, 3] / cs + r[:, 4] / cg + r[:, 5] / cs) / LU                          # time over the half
    want = T0 / 4 / rng.uniform(0.95, 1.2, n) * np.where(rng.random(n) < 0.7, 1, 3)
    z[:, 3:6] += np.log(want / t)[:, None]
    for _ in range(2):
        r, out = decode(z, o)
        f, e = merit(r, out, dict(o, N=30))
        s = np.where(e["dead"], 0.6, np.clip(0.35 / np.maximum(e["speed"], 0.05), 0.5, 1.8))
        z[:, 7:9] *= s[:, None]
    r, out = decode(z, o)
    f, e = merit(r, out, dict(o, N=30))
    k = np.argsort(-f)
    print("   random start, seed %d: %d cells, best five %s (speeds %s)" % (seed, n, np.round(f[k[:5]], 3), np.round(e["speed"][k[:5]], 3)), flush=True)
    return z[k[0]]


if __name__ == "__main__":
    name, start = sys.argv[1], sys.argv[2]
    o = dict(dmin=2.0, hmin=0.30, umax=0.36, N=48, pop=96, gens=60, sigma=0.25, seed=1, three=0, ft=1.0, minutes=20.0, lmin=20.0, dSfix=0.0, filt=0.004, nset=14, ramp=4.0, cfl=1.0, dTmax=120.0, dBmax=150.0, lmax=700.0, load=0.0, R=57.2)
    for a in sys.argv[3:]:
        k, v = a.split("=")
        o[k] = type(o[k])(float(v)) if k in o else float(v)
    print(time.strftime("%Y-%m-%d %H:%M:%S"), name, start, o, flush=True)
    from multiprocessing import Pool
    POOL = Pool(2)
    three = bool(o["three"])
    W = [51.22692208262582, 2.1779020149833768, 93.54516551237595, 248.43209759913537, 247.81560180308907, 50.03118302710334, 0.3, 0.13199, -178.259, 0.30582, -24.373, 0.0314, -42.2]
    LO = [77.0, 7.9, 99.7, 179.5, 153.9, 94.3, 0.309, 0.172, 0, 0.0, 0, 0, 0]
    if start == "best":
        x0 = encode(BEST_D, three)
    elif start == "W":
        x0 = encode(W, three)
    elif start == "loaded":
        x0 = encode(LO, three)
    elif start.startswith("file:"):
        _, fn, i = start.split(":")
        q = json.load(open(os.path.join(HERE, fn)))["best"][int(i)]
        x0 = encode(q["cell"], three)
    else:
        x0 = rand_start(int(start[4:]), o)
    rng = np.random.default_rng([3, o["seed"]])
    n = len(x0)
    lam = o["pop"]
    mu = lam // 2
    w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1))
    w /= w.sum()
    me = 1 / (w ** 2).sum()
    cc, cs = (4 + me / n) / (n + 4 + 2 * me / n), (me + 2) / (n + me + 5)
    c1 = 2 / ((n + 1.3) ** 2 + me)
    cm = min(1 - c1, 2 * (me - 2 + 1 / me) / ((n + 2) ** 2 + me))
    ds = 1 + 2 * max(0, math.sqrt((me - 1) / (n + 1)) - 1) + cs
    chi = math.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))
    scale = np.array([0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.3, 0.15, 0.25, 0.8] + ([0.1, 1.0] if three else []))
    m, sg, C, pc, ps = x0.copy(), o["sigma"], np.eye(n), np.zeros(n), np.zeros(n)
    best, tic = [], time.time()
    hist = []
    for gen in range(o["gens"]):
        d2, V = np.linalg.eigh(C)
        D = np.sqrt(np.maximum(d2, 1e-14))
        z = rng.standard_normal((lam, n)) @ (V * D).T
        X = m + sg * z * scale
        if gen == 0:
            X[0] = x0
        r, out = decode(X, o)
        f, e = merit(r, out, o)
        k = np.argsort(-f)
        for j in k[:3]:
            best.append(dict(merit=float(f[j]), rate=float(e["rate"][j]), speed=float(e["speed"][j]), density=float(e["hmin"][j]), speed_run=float(e["speed_run"][j]), turn=float(e["turn"][j]), cell=[float(v) for v in r[j][:13]], ft=o["ft"], gen=gen))
        best = sorted(best, key=lambda q: -q["merit"])[:12]
        y = z[k[:mu]].T @ w
        m = m + sg * y * scale
        ps = (1 - cs) * ps + math.sqrt(cs * (2 - cs) * me) * (V @ ((V.T @ y) / D))
        hs = np.linalg.norm(ps) / math.sqrt(1 - (1 - cs) ** (2 * gen + 2)) < (1.4 + 2 / (n + 1)) * chi
        pc = (1 - cc) * pc + hs * math.sqrt(cc * (2 - cc) * me) * y
        C = (1 - c1 - cm) * C + c1 * (np.outer(pc, pc) + (1 - hs) * cc * (2 - cc) * C) + cm * (z[k[:mu]].T * w) @ z[k[:mu]]
        sg *= math.exp(min(0.6, cs / ds * (np.linalg.norm(ps) / chi - 1)))
        b = best[0]
        hist.append([gen, float(f[k[0]]), float(np.median(f)), sg])
        if gen % 5 == 0 or gen == o["gens"] - 1:
            print("   gen %3d %5.0f s: best %.4f (rate %.4f, speed %.4f, density %.3f) | %s | this one %.4f, median %.3f, step %.3f, dead %d" % (gen, time.time() - tic, b["merit"], b["rate"], b["speed"], b["density"], " ".join("%.4g" % v for v in b["cell"]), f[k[0]], np.median(f), sg, int(e["dead"].sum())), flush=True)
        json.dump(dict(name=name, start=start, options=o, best=best, history=hist, complete=False), open(os.path.join(HERE, "s2_search_%s.json" % name), "w"), indent=1)
        if time.time() - tic > 60 * o["minutes"] or sg < 1e-3:
            break
    json.dump(dict(name=name, start=start, options=o, best=best, history=hist, complete=True), open(os.path.join(HERE, "s2_search_%s.json" % name), "w"), indent=1)
    print("end %s after %d generations, %.0f s" % (time.strftime("%H:%M:%S"), gen + 1, time.time() - tic))
