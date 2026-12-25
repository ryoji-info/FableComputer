# -*- coding: utf-8 -*-
"""C2: search for a mirrored arm with a large [wave for unequal bits / linear thermal noise] at a largest fluid speed of at most 0.36 (lane C).
Evolution strategy (CMA-ES, own few lines), every generation is one batch of held bit states from rest, one slot, read end 42.864, form V, coarse grid.
usage: opt.py <tag> <json of settings>
settings: contact (none|c50|c220|free), vars: list of names out of a g o i0 i1 o0 o1 T S E Te Se lc;  lo/hi: dict of bounds;  fix: dict;  neutral: 1 = So follows from Si so that the charge stays the same,
          ulim, hlim (lowest density allowed), pop, gens, N, seed, start: dict"""
import json
import os
import sys
import time

import numpy as np
import torch

torch.set_num_threads(int(os.environ.get('LANE_THREADS', '1')))
from des import *            # noqa

tag, cfg = sys.argv[1], json.loads(sys.argv[2])
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = dict(a=136.056, g=85.29, o=136.056, i0=-0.2, i1=0.4, o0=0.0, o1=0.0, T=0.10, S=0.0, E=0.0, Te=0.0, Se=0.0, lc=220.0)
LO = dict(a=60, g=40, o=60, i0=-0.5, i1=-0.5, o0=-0.5, o1=-0.5, T=0.0, S=-0.3, E=-0.3, Te=-0.3, Se=-0.3, lc=40)
HI = dict(a=230, g=170, o=230, i0=1.0, i1=1.0, o0=1.0, o1=1.0, T=0.35, S=0.5, E=0.3, Te=0.3, Se=0.3, lc=260)
LO.update(cfg.get("lo", {}))
HI.update(cfg.get("hi", {}))
SCALE = dict(a=25, g=25, o=25, i0=0.15, i1=0.15, o0=0.15, o1=0.15, T=0.04, S=0.05, E=0.05, Te=0.05, Se=0.05, lc=40)
names, fix = cfg["vars"], dict(BASE, **cfg.get("fix", {}))
start = dict(fix, **cfg.get("start", {}))
ULIM, HLIM = cfg.get("ulim", 0.36), cfg.get("hlim", 0.15)
lam, gens, N = cfg.get("pop", 48), cfg.get("gens", 30), cfg.get("N", 40)
rng = np.random.default_rng(cfg.get("seed", 1))


def design(v):
    p = dict(fix)
    p.update(zip(names, v))
    if cfg.get("neutral"):                                               # a Si + o So the same for both bits: So(bit) = mean - (a/o) (Si(bit) - mean Si)
        ms, mo = 0.5 * (p["i0"] + p["i1"]), p["o0"]
        k = p["a"] / p["o"]
        p["o0"], p["o1"] = mo - k * (p["i0"] - ms), mo - k * (p["i1"] - ms)
    A = max(abs(p[k]) for k in ("T", "S", "E", "Te", "Se"))
    A = max(A, 1e-6)
    ck = {k2: p[k1] / A for k1, k2 in (("T", "T"), ("S", "So"), ("E", "Si"), ("Te", "Te"), ("Se", "Soe")) if p[k1]}
    d = dict(A=A, clock=ck, Si=(p["i0"], p["i1"]), So=(p["o0"], p["o1"]), len=(p["a"], p["g"], p["o"]), form="V")
    if cfg["contact"] == "free":
        d["lc"] = min(p["lc"], 2 * p["a"])
        d["gc"] = g_contact(d["lc"])
    else:
        d["contact"] = cfg["contact"]
    return d


n = len(names)
lo, hi, sc = [np.array([D[k] for k in names], float) for D in (LO, HI, SCALE)]
m = np.array([start[k] for k in names], float)
mu = lam // 2
w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1))
w /= w.sum()
mueff = 1 / (w ** 2).sum()
cc, cs = (4 + mueff / n) / (n + 4 + 2 * mueff / n), (mueff + 2) / (n + mueff + 5)
c1, = [2 / ((n + 1.3) ** 2 + mueff)]
cmu = min(1 - c1, 2 * (mueff - 2 + 1 / mueff) / ((n + 2) ** 2 + mueff))
damps = 1 + 2 * max(0, np.sqrt((mueff - 1) / (n + 1)) - 1) + cs
pc, ps, C, sig = np.zeros(n), np.zeros(n), np.eye(n), cfg.get("sig", 0.8)
chiN = np.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n ** 2))
best, hist = None, open(os.path.join(HERE, "opt_%s.jsonl" % tag), "w")
t0 = time.time()
for g in range(gens):
    D2, Bm = np.linalg.eigh(C)
    D2 = np.sqrt(np.maximum(D2, 1e-14))
    y = (Bm * D2) @ rng.standard_normal((n, lam))
    x = m[:, None] + sig * sc[:, None] * y
    xr = np.clip(x, lo[:, None], hi[:, None])
    out_pen = (((x - xr) / sc[:, None]) ** 2).sum(0)
    ds = [design(xr[:, i]) for i in range(lam)]
    bad = np.array([min(d["So"]) < LO["o0"] - 1e-9 or max(d["So"]) > HI["o0"] + 1e-9 for d in ds])
    ok = np.where(~bad)[0]
    if cfg.get("switch"):
        r, _ = evaluate_switch([ds[i] for i in ok], N=30 if g < cfg.get("coarse", 0) else N)
    else:
        r, _ = evaluate([ds[i] for i in ok], N=N, nslot=cfg.get("nslot", 1), reads=(38.864, 42.864), dtype=torch.float64)
    if g == cfg.get("coarse", 0):
        best = None
    f = np.full(lam, -1e3)
    for i, q in zip(ok, r):
        if np.isfinite(q["D"]):
            f[i] = q["DoS"] - 400 * max(0.0, q["u"] - ULIM) - 150 * max(0.0, HLIM - q["hmin"]) - 3 * out_pen[i]
            hist.write(json.dumps(dict(gen=g, design=ds[i], result={k: q[k] for k in ("D", "u", "u0", "u1", "s0", "s1", "ang", "ph0", "sig", "DoS", "h2", "hmin", "where")}, score=f[i])) + "\n")
            if q["u"] <= ULIM and q["hmin"] >= HLIM and out_pen[i] == 0 and (best is None or q["DoS"] > best[1]["DoS"]):
                best = (ds[i], q)
    hist.flush()
    od = np.argsort(-f)
    ys = y[:, od[:mu]]
    yw = ys @ w
    m = m + sig * sc * yw
    ps = (1 - cs) * ps + np.sqrt(cs * (2 - cs) * mueff) * (Bm @ ((Bm.T @ yw) / D2))
    hs = np.linalg.norm(ps) / np.sqrt(1 - (1 - cs) ** (2 * (g + 1))) / chiN < 1.4 + 2 / (n + 1)
    pc = (1 - cc) * pc + hs * np.sqrt(cc * (2 - cc) * mueff) * yw
    C = (1 - c1 - cmu) * C + c1 * (np.outer(pc, pc) + (1 - hs) * cc * (2 - cc) * C) + cmu * (ys * w) @ ys.T
    sig *= np.exp((cs / damps) * (np.linalg.norm(ps) / chiN - 1))
    if g % 5 == 4 or g == gens - 1:
        print("%s gen %d, sigma %.2f, %.0f s, best score of this generation %.2f" % (tag, g + 1, sig, time.time() - t0, f.max()), flush=True)
        if best:
            print("   ", show("best so far", *best), "hmin %.2f at %s" % (best[1]["hmin"], np.round(best[1]["where"])), flush=True)
json.dump(dict(tag=tag, settings=cfg, best=None if best is None else dict(design=best[0], result=best[1]), mean=dict(zip(names, np.clip(m, lo, hi).tolist())), seconds=time.time() - t0), open(os.path.join(HERE, "opt_%s.json" % tag), "w"), indent=1)
