# -*- coding: utf-8 -*-
"""Second search for gain of the odd wave in the closed mirrored cell under even voltages, with better coordinates than search.py.
In a closed cell without contact a potential that is the same everywhere does nothing, so only the potential steps at the gate edges b0 and b1 count: any even drive at one frequency equals a drive of Si
and So alone (top gate not driven).  Free numbers of the drive: the two complex currents u0, u1 through b0 and b1, that is the largest fluid speed U, the angle th (u0 : u1 = cos th : sin th) and their phase
difference.  The voltages on Si and So that make these currents follow from the linear equations with friction and viscosity (volts()).  Everything is then judged by the full time-domain program.
usage: search2.py <tag> <harmonic 1 | 2> <friction time ps> <generations> <seed> <islands, comma separated: 555, 222, free> [speed limit] [bit wave in THz] [grid m]
Score = rate per carrier period of the odd wave - 0.5 x spread - 20 x (excess of the largest speed over the limit) - 5 x (shortfall of the lowest density below 0.10)."""
import os
import sys
import time

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onset import *

LN_LO, LN_HI = np.log([25.0, 25.0, 25.0]), np.log([420.0, 420.0, 420.0])
ST_LO, ST_HI = np.log([2.0, 1.5, 2.0]), np.log([30.0, 10.0, 60.0])
STACK = {"555": (5, 5, 5), "222": (2, 2, 2)}


def volts(stack, ln, U, th, ph, W, tau):
    """Si and So voltages (complex, in units of the swing over an S stretch at density 1, time factor exp(-i W t)) that drive currents with the largest speed U; also the profile's largest speed check"""
    gS, gG, _, _ = stack_g(stack)
    KS, KG = float(K_of(1.0, gS)), float(K_of(1.0, gG))
    l1, l2, l3 = [v / LU for v in ln]
    G = [k / (1j * W) - NU0 / (1 - 1j * W * TEE) for k in (KS, KG)]
    kap = [np.sqrt((1 / tau - 1j * W) / g) for g in G]
    u0, u1 = math.cos(th), math.sin(th) * np.exp(1j * ph)
    k1, k2 = kap
    cot = lambda z: np.cos(z) / np.sin(z)
    x = np.linspace(0, 1, 41)
    prof = np.concatenate([u0 * np.sin(k1 * x * l1) / np.sin(k1 * l1), (u0 * np.sin(k2 * (1 - x) * l2) + u1 * np.sin(k2 * x * l2)) / np.sin(k2 * l2), u1 * np.sin(k1 * (1 - x) * l3) / np.sin(k1 * l3)])
    s = U / np.abs(prof).max()
    u0, u1 = u0 * s, u1 * s
    left0, right0 = G[0] * k1 * u0 * cot(k1 * l1), G[1] * k2 * (-u0 * cot(k2 * l2) + u1 / np.sin(k2 * l2))
    left1, right1 = G[1] * k2 * (-u0 / np.sin(k2 * l2) + u1 * cot(k2 * l2)), -G[0] * k1 * u1 * cot(k1 * l3)
    return -(right0 - left0) / KS, (right1 - left1) / KS


def drive(vi, vo, hh, env="cw"):
    """voltage Re(v exp(-i W t)) as amplitude and phase of sin(W t + phase): Re(v) cos + Im(v) sin"""
    f = lambda v: (abs(v), math.degrees(math.atan2(v.real, v.imag)))
    return [("Si", hh, *f(vi), env), ("So", hh, *f(vo), env)]


def score(r, ulim):
    if r["dead"] or not np.isfinite(r["rate"]):
        return -8.0
    return r["rate"] - 0.5 * r["spread"] - 20 * max(0.0, r["urun"] - ulim) - 5 * max(0.0, 0.10 - r["hminrun"])


class Cma:
    def __init__(self, n, lam, x0, sig, rng):
        self.n, self.lam, self.m, self.sig, self.rng = n, lam, x0.copy(), sig, rng
        mu = lam // 2
        w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1))
        self.w, self.mu = w / w.sum(), mu
        self.me = 1 / (self.w ** 2).sum()
        self.cs, self.ds = (self.me + 2) / (n + self.me + 5), 1 + 2 * max(0, math.sqrt((self.me - 1) / (n + 1)) - 1) + (self.me + 2) / (n + self.me + 5)
        self.cc = (4 + self.me / n) / (n + 4 + 2 * self.me / n)
        self.c1 = 2 / ((n + 1.3) ** 2 + self.me)
        self.cm = min(1 - self.c1, 2 * (self.me - 2 + 1 / self.me) / ((n + 2) ** 2 + self.me))
        self.ps, self.pc, self.C, self.g = np.zeros(n), np.zeros(n), np.eye(n), 0
        self.chi = math.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))

    def ask(self):
        d, B = np.linalg.eigh(self.C)
        self.B, self.d = B, np.sqrt(np.maximum(d, 1e-14))
        self.y = (self.rng.standard_normal((self.lam, self.n)) * self.d) @ B.T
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
        self.sig = min(0.5, self.sig * math.exp((self.cs / self.ds) * (np.linalg.norm(self.ps) / self.chi - 1)))


if __name__ == "__main__":
    torch.set_num_threads(1)
    tag, hh, TPS, GEN, SEED = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    ISL = [("%s %d" % (k, i), STACK.get(k)) for i, k in enumerate(sys.argv[6].split(","))]
    ULIM = float(sys.argv[7]) if len(sys.argv) > 7 else LIM
    BASE = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0
    M = int(sys.argv[9]) if len(sys.argv) > 9 else 2
    rng = np.random.default_rng(SEED)
    tau, W = TAU * TPS / 0.85, hh * 2 * math.pi * F0 * BASE

    def decode(name, stack, x):
        y = np.abs((x + 1) % 2 - 1)                                    # reflection into 0..1
        ln = np.exp(LN_LO + (LN_HI - LN_LO) * y[:3]) / BASE
        U = (0.35 + 0.8 * y[3]) * ULIM
        st = stack or tuple(float(v) for v in np.exp(ST_LO + (ST_HI - ST_LO) * y[6:9]))
        vi, vo = volts(st, ln, U, 0.5 * math.pi * y[4], 2 * math.pi * x[5], W, tau)
        if max(abs(vi), abs(vo)) > 1.0:                                # no more than one unit of swing on any gate
            s = 1.0 / max(abs(vi), abs(vo))
            vi, vo = vi * s, vo * s
        turn = vi / abs(vi)                                            # phase of Si's voltage = 0
        return dict(stack=st, len=tuple(float(v) for v in ln), form="V", tau=tau, dr=drive(1j * vi / turn, 1j * vo / turn, hh), island=name)

    lam = 240 // len(ISL)
    lam = min(lam, 60)
    es = {}
    for k, s in ISL:
        x0 = rng.uniform(0.25, 0.75, 6 if s else 9)
        x0[3] = 0.6
        es[k] = Cma(len(x0), lam, x0, 0.22, rng)
    best = {k: (-99.0, None, None) for k, _ in ISL}
    hist, tic, n = [], time.time(), 0
    fn = os.path.join(HERE, "search2_%s.json" % tag)
    for g in range(GEN):
        X = {k: es[k].ask() for k, _ in ISL}
        rows = [decode(k, s, x) for k, s in ISL for x in X[k]]
        o = grow(rows, M, nper=14 if BASE == 1.0 else 10, last=3, ramp=4.0, dt_factor=1.6, f0=F0 * BASE)
        n += len(rows)
        now = {}
        for i, (k, _) in enumerate(ISL):
            rr, ww = o[i * lam:(i + 1) * lam], rows[i * lam:(i + 1) * lam]
            f = np.array([score(r, ULIM) for r in rr])
            es[k].tell(f)
            j = int(np.argmax(f))
            now[k] = float(np.median(f))
            if f[j] > best[k][0]:
                best[k] = (float(f[j]), ww[j], rr[j])
        hist.append({k: (best[k][0], now[k]) for k in best})
        if g % 4 == 3 or g == GEN - 1:
            print("gen %d, %.0f s: %s" % (g + 1, time.time() - tic, "  ".join("%s %+.3f (median %+.2f)" % (k, v[0], now[k]) for k, v in best.items())), flush=True)
            json.dump(dict(tag=tag, harmonic=hh, tau_ps=TPS, ulim=ULIM, base_THz=BASE, evaluations=n, history=hist, best={k: dict(score=v[0], row=v[1], result=v[2]) for k, v in best.items()}), open(fn, "w"), indent=1)
    for k, (f, w, r) in best.items():
        print("%s: score %+.3f rate %+.3f speed %.3f hmin %.2f lock %.1f spread %.3f | stack %s lengths %s | %s" % (k, f, r["rate"], r["urun"], r["hminrun"], r["lock"], r["spread"], "/".join("%.1f" % v for v in w["stack"]),
              "/".join("%.0f" % v for v in w["len"]), " ".join("%s:%d %.3f@%.0f" % (e, h, a, p) for e, h, a, p, _ in w["dr"])))
