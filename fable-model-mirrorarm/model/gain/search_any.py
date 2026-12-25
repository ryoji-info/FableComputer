# -*- coding: utf-8 -*-
"""Search for gain from a 1-THz clock ALONE with any pattern of voltages, even and odd mixed (contains D3(a), an odd clock, and D3(b), an even clock, as special cases).
Voltages at 1 THz, form V, amplitude 0 to 0.6 and phase each: Si; SoL = SoR; TL = TR; SoR = -SoL; TR = -TL.  Lengths free; the stack free for the islands 'free'.
Growth of ANY small disturbance: every cell runs twice, with and without a small disturbance, and the difference is scaled back every period (d1_contact.grow_q).
usage: search_any.py <tag> <kind: any | odd> <friction time ps> <generations> <seed> [limit of the fluid speed]      kind odd: only the two odd patterns (D3(a))"""
import os
import sys
import time

import torch

sys.argv, ARGS = sys.argv[:1] + ["0", "2", "0.85", "0", "0"], sys.argv[1:]            # search.py is imported for its Cma class only: no generations there
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d1_contact import grow_q
from onset import *

torch.set_num_threads(1)
tag, kind, TPS, GEN, SEED = ARGS[0], ARGS[1], float(ARGS[2]), int(ARGS[3]), int(ARGS[4])
ULIM = float(ARGS[5]) if len(ARGS) > 5 else LIM
rng = np.random.default_rng(SEED)
LEN_LO, LEN_HI = np.array([40.0, 40.0, 40.0]), np.array([350.0, 400.0, 350.0])
ST_LO, ST_HI = np.log([2.0, 1.5, 2.0]), np.log([30.0, 10.0, 60.0])
AMAX = 0.6
PAT = [("TR", "TL", -1), ("SoR", "SoL", -1)] + ([("Si", None, 0), ("SoR", "SoL", 1), ("TR", "TL", 1)] if kind == "any" else [])
nd = 2 * len(PAT) - 1
ISL = [("5/5/5", (5, 5, 5)), ("2/2/2", (2, 2, 2)), ("free 0", None)]
DIM = {k: 3 + nd + (0 if s else 3) for k, s in ISL}


def cma_class():
    src = open(os.path.join(HERE, "search.py"), encoding="utf-8").read()
    ns = dict(np=np, math=math, rng=rng)
    exec(src[src.index("class Cma:"):src.index("def score(r):")], ns)
    return ns["Cma"]


Cma = cma_class()


def decode(name, stack, x):
    y = np.abs((x + 1) % 2 - 1)
    a, k, dr = x[3:3 + nd], 0, []
    for i, (e1, e2, sg) in enumerate(PAT):
        amp = AMAX * float(np.abs((a[k] + 1) % 2 - 1))
        k += 1
        ph = 0.0
        if i:
            ph = (360.0 * float(a[k])) % 360.0
            k += 1
        dr.append((e1, 1, amp, ph, "cw"))
        if e2:
            dr.append((e2, 1, sg * amp, ph, "cw"))
    st = stack or tuple(float(v) for v in np.exp(ST_LO + (ST_HI - ST_LO) * y[3 + nd:]))
    return dict(stack=st, len=tuple(float(v) for v in LEN_LO + (LEN_HI - LEN_LO) * y[:3]), form="V", tau=TAU * TPS / 0.85, dr=dr, island=name)


def score(r):
    if r["dead"] or not np.isfinite(r["rate"]):
        return -8.0
    return r["rate"] - 0.5 * r["spread"] - 20 * max(0.0, r["urun"] - ULIM) - 5 * max(0.0, 0.10 - r["hminrun"])


lam = 40
es = {}
for k, s in ISL:
    x0 = rng.uniform(0.15, 0.6, DIM[k])
    x0[:3] = (np.array([rng.uniform(80, 160), rng.uniform(60, 180), rng.uniform(110, 220)]) - LEN_LO) / (LEN_HI - LEN_LO)
    es[k] = Cma(DIM[k], lam, x0, 0.18)
best = {k: (-99.0, None, None) for k, _ in ISL}
hist, tic, n = [], time.time(), 0
fn = os.path.join(HERE, "search_%s.json" % tag)
for g in range(GEN):
    X = {k: es[k].ask() for k, _ in ISL}
    rows = [decode(k, s, x) for k, s in ISL for x in X[k]]
    o = grow_q(rows, 2, nper=14, last=3, ramp=4.0, dt_factor=1.6, geom="mirror")
    n += len(rows)
    for i, (k, _) in enumerate(ISL):
        rr, ww = o[i * lam:(i + 1) * lam], rows[i * lam:(i + 1) * lam]
        f = np.array([score(r) for r in rr])
        es[k].tell(f)
        j = int(np.argmax(f))
        if f[j] > best[k][0]:
            best[k] = (float(f[j]), ww[j], rr[j])
    hist.append({k: best[k][0] for k in best})
    if g % 5 == 4 or g == GEN - 1:
        print("gen %d, %.0f s: %s" % (g + 1, time.time() - tic, "  ".join("%s %+.3f" % (k, v[0]) for k, v in best.items())), flush=True)
        json.dump(dict(tag=tag, kind=kind, tau_ps=TPS, ulim=ULIM, evaluations=n, history=hist, best={k: dict(score=v[0], row=v[1], result=v[2]) for k, v in best.items()}), open(fn, "w"), indent=1)
for k, (f, w, r) in best.items():
    print("%s: score %+.3f rate %+.3f speed %.3f hmin %.2f lock %.1f spread %.3f | stack %s lengths %s | %s" % (k, f, r["rate"], r["urun"], r["hminrun"], r["lock"], r["spread"], "/".join("%.1f" % v for v in w["stack"]),
          "/".join("%.0f" % v for v in w["len"]), " ".join("%s %.3f@%.0f" % (e, a, ph) for e, hh, a, ph, _ in w["dr"])))
