# -*- coding: utf-8 -*-
"""Search for gain of the odd wave in the mirrored cell under EVEN voltages (evolution strategy with covariance adaptation, several islands in one batch, the full time-domain program as judge).
usage: search.py <tag> <harmonic: 1 | 2 | 12> <friction time ps> <generations> <seed> [limit of the fluid speed] [frequency of the bit wave in THz, default 1]
Free: lengths of the three stretches (40 to 350/400/350 nm); the stack for the islands that start with 'free' (top 2 to 30 nm, S 1.5 to 10 nm, back 2 to 60 nm); amplitude (0 to 0.6, form V) and phase of
the voltages on Si, So and the whole top gate (phase of Si = 0) at the given harmonic (12: both, with their own phases).
Score = rate per period of the odd wave - 0.5 x (spread of the last three periods: rows that have not settled lose) - 20 x (excess of the largest fluid speed over the limit) - 5 x (shortfall of the lowest density below 0.10).  Coarse grid (84 cells); winners are run again
on finer grids by another script."""
import os
import sys
import time

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onset import *

torch.set_num_threads(1)
tag, HARM, TPS, GEN, SEED = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
ULIM = float(sys.argv[6]) if len(sys.argv) > 6 else LIM
BASE = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0                # frequency of the bit wave in THz (harmonic 2 of 0.5 THz is the 1-THz clock)
harm = [int(c) for c in HARM]
rng = np.random.default_rng(SEED)
LEN_LO, LEN_HI = np.array([40.0, 40.0, 40.0]) / BASE ** 0.5, np.array([350.0, 400.0, 350.0]) / BASE
ST_LO, ST_HI = np.log([2.0, 1.5, 2.0]), np.log([30.0, 10.0, 60.0])
AMAX = 0.6
ISL = [("5/5/5", (5, 5, 5)), ("2/2/2", (2, 2, 2))] + [("free %d" % i, None) for i in range(4)]
nd = 5 if len(harm) == 1 else 11                                       # amplitudes 3 per harmonic; phases: all relative to Si's at the first harmonic
DIM = {k: 3 + nd + (0 if s else 3) for k, s in ISL}


def decode(name, stack, x):
    y = np.abs((x + 1) % 2 - 1)                                        # reflection into 0..1
    ln = LEN_LO + (LEN_HI - LEN_LO) * y[:3]
    dr, a, k = [], x[3:3 + nd], 0
    for ih, hh in enumerate(harm):
        for e in ("Si", "So", "T"):
            amp = AMAX * float(np.abs((a[k] + 1) % 2 - 1))
            k += 1
            if ih == 0 and e == "Si":
                ph = 0.0
            else:
                ph = 360.0 * float(a[k])
                k += 1
            dr.append((e, hh, amp, ph % 360.0, "cw"))
    st = stack or tuple(float(v) for v in np.exp(ST_LO + (ST_HI - ST_LO) * y[3 + nd:]))
    return dict(stack=st, len=tuple(float(v) for v in ln), form="V", tau=TAU * TPS / 0.85, dr=dr, island=name)


class Cma:
    def __init__(self, n, lam, x0, sig):
        self.n, self.lam, self.m, self.sig = n, lam, x0.copy(), sig
        mu = lam // 2
        w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1))
        self.w = w / w.sum()
        self.mu, self.me = mu, 1 / (self.w ** 2).sum()
        self.cs, self.ds = (self.me + 2) / (n + self.me + 5), 1 + 2 * max(0, math.sqrt((self.me - 1) / (n + 1)) - 1) + (self.me + 2) / (n + self.me + 5)
        self.cc = (4 + self.me / n) / (n + 4 + 2 * self.me / n)
        self.c1 = 2 / ((n + 1.3) ** 2 + self.me)
        self.cm = min(1 - self.c1, 2 * (self.me - 2 + 1 / self.me) / ((n + 2) ** 2 + self.me))
        self.ps, self.pc, self.C = np.zeros(n), np.zeros(n), np.eye(n)
        self.chi = math.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))
        self.g = 0

    def ask(self):
        d, B = np.linalg.eigh(self.C)
        self.B, self.d = B, np.sqrt(np.maximum(d, 1e-14))
        self.y = (rng.standard_normal((self.lam, self.n)) * self.d) @ B.T
        return self.m + self.sig * self.y

    def tell(self, f):
        o = np.argsort(-f)[:self.mu]
        yw = self.w @ self.y[o]
        self.m = self.m + self.sig * yw
        self.g += 1
        self.ps = (1 - self.cs) * self.ps + math.sqrt(self.cs * (2 - self.cs) * self.me) * self.B @ ((self.B.T @ yw) / self.d)
        hs = np.linalg.norm(self.ps) / math.sqrt(1 - (1 - self.cs) ** (2 * self.g)) < (1.4 + 2 / (self.n + 1)) * self.chi
        self.pc = (1 - self.cc) * self.pc + hs * math.sqrt(self.cc * (2 - self.cc) * self.me) * yw
        self.C = (1 - self.c1 - self.cm) * self.C + self.c1 * (np.outer(self.pc, self.pc) + (1 - hs) * self.cc * (2 - self.cc) * self.C) + self.cm * (self.y[o].T * self.w) @ self.y[o]
        self.sig *= math.exp((self.cs / self.ds) * (np.linalg.norm(self.ps) / self.chi - 1))
        self.sig = min(self.sig, 0.5)


def score(r):
    if r["dead"] or not np.isfinite(r["rate"]):
        return -8.0
    return r["rate"] - 0.5 * r["spread"] - 20 * max(0.0, r["urun"] - ULIM) - 5 * max(0.0, 0.10 - r["hminrun"])


lam = 40
es = {}
for k, s in ISL:
    x0 = rng.uniform(0.15, 0.6, DIM[k])
    x0[:3] = (np.array([rng.uniform(50, 150), rng.uniform(80, 220), rng.uniform(110, 170)]) / BASE - LEN_LO) / (LEN_HI - LEN_LO)
    es[k] = Cma(DIM[k], lam, x0, 0.18)
best = {k: (-99.0, None, None) for k, _ in ISL}
hist, tic, n = [], time.time(), 0
fn = os.path.join(HERE, "search_%s.json" % tag)
for g in range(GEN):
    X = {k: es[k].ask() for k, _ in ISL}
    rows = [decode(k, s, x) for k, s in ISL for x in X[k]]
    o = grow(rows, 2, nper=14 if BASE == 1.0 else 10, last=3, ramp=4.0, dt_factor=1.6, f0=F0 * BASE)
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
        json.dump(dict(tag=tag, harmonic=HARM, tau_ps=TPS, ulim=ULIM, base_THz=BASE, evaluations=n, history=hist, best={k: dict(score=v[0], row=v[1], result=v[2]) for k, v in best.items()}), open(fn, "w"), indent=1)
for k, (f, w, r) in best.items():
    print("%s: score %+.3f rate %+.3f speed %.3f hmin %.2f lock %.1f spread %.3f | stack %s lengths %s | %s" % (k, f, r["rate"], r["urun"], r["hminrun"], r["lock"], r["spread"], "/".join("%.1f" % v for v in w["stack"]),
          "/".join("%.0f" % v for v in w["len"]), " ".join("%s:%d %.3f@%.0f" % (e, hh, a, ph) for e, hh, a, ph, _ in w["dr"])))
