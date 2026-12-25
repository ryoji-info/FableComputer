# -*- coding: utf-8 -*-
"""Checker's program for the arm and for a row of arms with electrical stages (claim 3).  Law G, finite differences on a staggered grid (the scheme of my fd2.py), Runge-Kutta 4, written for many rows.
Everything from PLAN2 (1.1 law G, 1.2 side contact with exchange, 1.3 edges of 10 nm, 1.4 noise with a smallest length of 15 nm, 1.5 read) and Part VI's slot;  the stage from the description in lane D's report.  No line from lane D's programs.

An arm: mirrored cell, stack, half lengths, contact (gc, lc, kappa), the levels of the two bits, clock (TR +, TL -, form V).  The level of a slot is given by lambda: levels = bit 0 + lambda x (bit 1 - bit 0), 0 <= lambda <= 1.
lambda [slots, rows] is known before the run (the arms of a row are computed one after another)."""
import json
import math
import os
import time

import numpy as np

from model2 import *

HERE = os.path.dirname(os.path.abspath(__file__))
OFF = 150.0                                             # the carrier is sin(w0 (t + 150)), t from the start of slot 0 (Part VI)
A85 = dict(stack=(5, 5, 5), len=(240.0, 60.0, 85.0), gc=0.5279, lc=160.0, kappa=0.45, bit0=(-0.20, 1.00), bit1=(1.00, 0.20))     # (Si, both So)
SIG = 15.0
READ = 42.864


def theta(W_um, T=353.0):
    return KB * T / (1e16 * LU * 1e-9 * W_um * 1e-6 * HBAR * KF / VF * SU ** 2)


class Arm:
    def __init__(self, B, lam, clock, arm=A85, N=48, npp=288, tau=TAU, scale=1.0, seed=0, dtype=np.float32, W=0.686, hold=False):
        """lam [slots, B] (hold: one level for the whole run);  scale: noise scale (1: a cell W um wide; 0: no noise)"""
        self.B, self.N, self.clock, self.ty = B, N, clock, dtype
        self.lam = np.atleast_2d(np.asarray(lam, float))
        self.hold = hold
        L = sum(arm["len"]) / LU
        self.L, self.dx = L, L / N
        b0, b1 = arm["len"][0] / LU, (arm["len"][0] + arm["len"][1]) / LU
        x = ((np.arange(2 * N) + 0.5) - N) * self.dx
        xf = (np.arange(1, 2 * N) - N) * self.dx
        self.x = x
        self.gS, self.gG, tS, tG = stack(arm["stack"])
        self.f = gap_share(x, b0, b1)[:, None]
        self.WSi, self.WSo = gate("Si", x, b0, b1)[:, None], gate("So", x, b0, b1)[:, None]
        self.K1 = float(stiff(1.0, self.gS))
        rT = 1 + (tG / tS - 1) * self.f
        self.Vs = (self.K1 * rT * (step(x) - step(-x))[:, None])                # clock's potential per unit
        self.a0, self.da = np.array(arm["bit0"], float), np.array(arm["bit1"], float) - np.array(arm["bit0"], float)
        self.tau = tau
        pr = lambda y: step(y + arm["lc"] / LU / 2) - step(y - arm["lc"] / LU / 2)
        self.Gc = arm["gc"] * (pr(x) / (self.dx * pr(x).sum()))[:, None] if arm["gc"] else np.zeros((2 * N, 1))
        self.Gf = 0.5 * (self.Gc[1:] + self.Gc[:-1])
        self.kappa = arm["kappa"]
        self.npp, self.dt = npp, T0 / npp
        cmax = 1.12 * self.dt / self.dx
        self.courant = cmax                                                     # Runge-Kutta 4 with central differences stands 1.41
        self.nup = NU0 / TEE
        self.lev_t = None
        self.set_levels(0.0)
        self.h = self.hs.astype(dtype).copy()
        self.p = np.zeros((2 * N - 1, B), dtype)
        self.P = np.zeros((2 * N, B), dtype)
        self.n, self.t = 0, 0.0
        self.dead = np.full(B, np.nan)
        self.scale = scale
        if scale:
            th = theta(W / scale ** 2)
            self.rng = np.random.default_rng(seed)
            sg = SIG / LU
            nr = int(math.ceil((2 * L + 8 * sg) / (sg / 2)))
            hr = (2 * L + 8 * sg) / nr
            xr = -L - 4 * sg + (np.arange(nr) + 0.5) * hr
            ker = lambda y: np.exp(-0.5 * ((y[:, None] - xr[None]) / sg) ** 2) / (sg * math.sqrt(2 * math.pi)) * math.sqrt(hr)
            self.nr = nr
            self.Mc, self.Mf = ker(x).astype(dtype), ker(xf).astype(dtype)
            self.aq, self.aP, self.aS = math.sqrt(2 * th / self.dt), math.sqrt(2 * th * NU0 / self.dt) / TEE, (np.sqrt(2 * th * self.Gc / self.dt)).astype(dtype)
        self.fn = None

    # ------------------------------------------------------------------ levels, slowly switched between the slots
    def lam_at(self, t):
        if self.hold:
            return self.lam[0], False
        k = int(math.floor(t / SLOT))
        s = t - k * SLOT
        n = len(self.lam)
        a = self.lam[min(max(k, 0), n - 1)]
        if s <= 51.0 or k + 1 >= n or k < 0:
            return a, False
        b = self.lam[k + 1]
        if s >= 57.0:
            return b, False
        return a + (b - a) * 0.5 * (1 - math.cos(math.pi * (s - 51.0) / 6.0)), True

    def set_levels(self, t):
        l, moving = self.lam_at(t)
        key = t if moving else (id(self.lam), int(math.floor(t / SLOT)), (t % SLOT) > 54.0) if not self.hold else 0
        if key == self.lev_t:
            return
        self.lev_t = key
        hs = 1 + (self.a0[0] + self.da[0] * l)[None] * self.WSi + (self.a0[1] + self.da[1] * l)[None] * self.WSo
        m = np.sqrt(hs)
        KS = (s_of(self.gS * m) / S0) ** 2 / hs
        KG = (s_of(self.gG * m) / S0) ** 2 / hs
        K = KS + (KG - KS) * self.f
        self.hs, self.m, self.K = hs, m, K
        ty = self.ty
        E_ = m * K - VF_ ** 2 / (2 * m)
        mf = 0.5 * (m[1:] + m[:-1])
        self.Es, self.c0 = E_.astype(ty), (-m * VF_ ** 2 - E_ * hs).astype(ty)
        fr = 1 / self.tau + self.kappa * self.Gf * VF_ ** 2 / (2 * mf)
        self.fr, self.mfx = fr.astype(ty), (mf / self.dx).astype(ty)
        self.sfr, self.smf, self.sim = np.sqrt(fr * mf).astype(ty), None, (1 / np.sqrt(m)).astype(ty)

    # ------------------------------------------------------------------ the equations of law G
    def rates(self, h, p, P, t):
        ty, idx, v2, iv = self.ty, self.ty(1 / self.dx), self.ty(VF_ ** 2), self.ty(1 / VF_)
        self.set_levels(t)
        w = self.clock * window(t % SLOT) * math.sin(W0 * (t + OFF)) if t >= 0 else 0.0
        hf = h[1:] + h[:-1]
        hf *= ty(0.5)
        r = np.sqrt(hf)
        X2 = p / r
        X2 *= iv
        X2 *= X2
        G = X2 * X2
        G += ty(4)
        np.sqrt(G, out=G)
        G += X2
        G *= ty(0.5)
        np.sqrt(G, out=G)                                                       # G(b)
        u = p / r
        u /= G
        k = G
        k -= ty(1)
        k *= r
        k *= ty(0.5) * v2                                                       # half of the kinetic part, to be added to both neighbours
        B = np.sqrt(h)
        B *= v2
        B += self.Es * h
        B += self.c0
        if w:
            B -= (w * self.Vs).astype(ty)
        B[:-1] += k
        B[1:] += k
        q = hf * u
        dp = B[:-1] - B[1:]
        dp *= idx
        ih = ty(1) / hf
        a = P[1:] - P[:-1]
        a *= self.mfx
        a *= ih
        dp += a
        dp -= p * self.fr
        S = self.Gcm * B
        Sf = S[1:] + S[:-1]
        Sf *= ty(0.5)
        np.maximum(Sf, 0, out=Sf)
        Sf *= p
        Sf *= ih
        dp -= Sf
        dh = S
        q *= idx
        dh[:-1] -= q
        dh[1:] += q
        dP = np.empty_like(P)
        u *= ty(self.nup / self.dx)
        dP[0], dP[-1] = u[0], -u[-1]
        np.subtract(u[1:], u[:-1], out=dP[1:-1])
        dP *= h
        dP -= P * ty(1 / TEE)
        if self.fn is not None:
            nq, nP, nS = self.fn
            dp += nq * np.sqrt(ih)
            dP += nP * np.sqrt(h) * self.sim
            dh += nS
        return dh, dp, dP

    def draw(self):
        ty = self.ty
        g = lambda: self.rng.standard_normal((self.nr, self.B), dtype=np.float32 if ty is np.float32 else np.float64)
        nq = self.Mf @ g()
        nq *= self.sfr * ty(self.aq)                                            # with sqrt(m/h): law M's force times m/h
        nP = self.Mc @ g()
        nP *= ty(self.aP)
        nS = self.Mc @ g()
        nS *= self.aS
        return nq, nP, nS

    def step1(self):
        dt, t, ty = self.dt, self.t, self.ty
        self.Gcm = (-self.Gc).astype(ty)
        if self.scale:
            self.fn = self.draw()
        y = (self.h, self.p, self.P)
        k = self.rates(*y, t)
        s = [a.copy() for a in k]
        for f, w in ((0.5, 2.0), (0.5, 2.0), (1.0, 1.0)):
            k = self.rates(*[a + ty(f * dt) * b for a, b in zip(y, k)], t + f * dt)
            for a, b in zip(s, k):
                a += ty(w) * b
        for a, b in zip(y, s):
            b *= ty(dt / 6)
            a += b
        self.n += 1
        self.t = self.t0 + self.n * dt if hasattr(self, "t0") else self.n * dt

    # ------------------------------------------------------------------ the read of PLAN2 1.5
    def wall_V(self):
        """V = m K (h - h_ref) - (m/h_s) P at the two walls (left, right), from the two cells next to the wall with zero slope at the wall"""
        t = self.t
        self.set_levels(t)
        w = self.clock * window(t % SLOT) * math.sin(W0 * (t + OFF)) if t >= 0 else 0.0
        out = []
        for i, j in ((0, 1), (-1, -2)):
            g = [self.m[a] * self.K[a] * (self.h[a] - self.hs[a]) - w * self.Vs[a] - self.m[a] / self.hs[a] * self.P[a] for a in (i, j)]
            out.append((9 * g[0] - g[1]) / 8)
        return out

    def speed(self):
        hf = 0.5 * (self.h[1:] + self.h[:-1])
        return np.abs(lawG(hf, self.p)[0]).max(0)


def phase_mean(ts, ys, te):
    """phasor over the carrier period that ends at te, carrier sin(w0 (t + 150))"""
    n = 720
    tt = te - T0 + (np.arange(n) + 0.5) * T0 / n
    e = np.exp(-1j * W0 * (tt + OFF))
    i = np.clip(np.searchsorted(ts, tt) - 1, 0, len(ts) - 2)
    f = ((tt - ts[i]) / (ts[i + 1] - ts[i])).reshape((-1,) + (1,) * (ys.ndim - 1))
    return 2j * ((ys[i] * (1 - f) + ys[i + 1] * f) * e.reshape((-1,) + (1,) * (ys.ndim - 1))).mean(0)


def run(B, lam, clock, slots, reads=(READ,), track=8, log=None, **kw):
    """runs the arm through the slots; returns y [reads, slots, rows] (odd part of the two ends), largest speed and lowest density per row"""
    a = Arm(B, lam, clock, **kw)
    s = 1j * W0
    nh = NU0 / (1 + s * TEE)
    te = [k * SLOT + r for k in range(slots) for r in reads]
    last = max(te)
    buf, out = [], {}
    um, hm = np.zeros(B), np.full(B, 9.0)
    tic = time.time()
    while a.t <= last + 3 * a.dt:
        t = a.t
        near = [e for e in te if e - T0 - 2 * a.dt < t < e + 2 * a.dt]
        if near:
            buf.append((t, np.stack(a.wall_V())))
        for e in [e for e in te if t >= e + a.dt and e not in out]:
            ts = np.array([b[0] for b in buf])
            ys = np.stack([b[1] for b in buf])
            z = phase_mean(ts, ys, e)                                           # [left/right, rows]
            sl = []
            for i, side in ((0, 0), (-1, 1)):
                m, K, hs = a.m[i], a.K[i], a.hs[i]
                Vp = clock * a.Vs[i] * 1.0                                      # phasor of the clock's potential at the wall inside the window (sine: real)
                w = window(e % SLOT - T0 / 2) if e % SLOT < 46.864 + 1e-9 else None
                if w is None or w < 1:                                          # the read period lies outside the flat part of the window: phasor of the potential itself
                    tt = np.array(ts)
                    Vp = phase_mean(tt, np.array([clock * window(q % SLOT) * math.sin(W0 * (q + OFF)) for q in tt])[:, None], e) * a.Vs[i]
                ah = Vp / (m * K)
                sl.append((z[side] - m / hs * nh * s * ah) / (m * K + m / hs * nh * s))
            out[e] = 0.5 * (sl[1] - sl[0])
            buf = [b for b in buf if b[0] > e - T0]
        if a.n % track == 0:
            um = np.maximum(um, a.speed())
            hm = np.minimum(hm, a.h.min(0))
            bad = ~np.isfinite(a.p).all(0) | ~(a.h.min(0) > 0)
            new = bad & np.isnan(a.dead)
            a.dead[new] = t
            for b in np.where(bad)[0]:
                a.h[:, b], a.p[:, b], a.P[:, b] = a.hs[:, b], 0, 0
        if log and a.n % log == 0:
            print("      t %.1f of %.1f, %.0f s" % (t, last, time.time() - tic), flush=True)
        a.step1()
    y = np.array([[out[k * SLOT + r] for k in range(slots)] for r in reads])
    return dict(y=y, umax=um, hmin=hm, dead=a.dead, arm=a, seconds=time.time() - tic)


if __name__ == "__main__":
    import sys
    what = sys.argv[1]
    if what == "graded":                                                        # answer to a graded level against lane C's program (design\graded_response.json)
        N, npp = int(sys.argv[2]), int(sys.argv[3])
        ref = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "design", "graded_response.json"), encoding="utf-8"))["answers"]
        res = []
        for r in ref:
            if r["arm"] != "A85":
                continue
            tau = TAU if r["friction_ps"] == 0.85 else 1.6169
            lam = np.linspace(0, 1, 11)
            o = run(11, lam, r["clock"], 3, dtype=np.float64, N=N, npp=npp, tau=tau, scale=0, hold=True)
            y = o["y"][0, 2]
            d = y[10] - y[0]
            al = ((y - y[0]) * np.conj(d)).real / abs(d) ** 2
            print("A85, %.2f ps, clock %.3f, N %d (%d steps per period), %.0f s: distance of the bits %.4f (design %.4f), speed %.4f, density %.3f" % (r["friction_ps"], r["clock"], N, npp, o["seconds"], abs(d), r["wave_unequal"], o["umax"].max(), o["hmin"].min()))
            print("   s        " + " ".join("%7.1f" % v for v in lam))
            print("   mine     " + " ".join("%7.4f" % v for v in al))
            print("   design   " + " ".join("%7.4f" % q["along_the_axis_of_the_bits"] for q in r["points"]))
            print("   sizes: mine %.4f %.4f, design %.4f %.4f;  y(0) mine %.4f %+.4fi, design %.4f %+.4fi" % (abs(y[0]), abs(y[10]), r["points"][0]["size"], r["points"][-1]["size"], y[0].real, y[0].imag, *r["points"][0]["y"]))
            print("   in units of M around the middle of the bits: " + " ".join("%.3f" % (2 * v - 1) for v in al), "; slope at 0.5: %.3f" % ((al[6] - al[4]) / 0.2), flush=True)
            res.append(dict(friction=r["friction_ps"], clock=r["clock"], N=N, npp=npp, along=list(al), design=[q["along_the_axis_of_the_bits"] for q in r["points"]], size=[abs(v) for v in y], distance=abs(d), speed=float(o["umax"].max()), hmin=float(o["hmin"].min())))
        json.dump(res, open(os.path.join(HERE, "c3_graded_N%d.json" % N), "w"), indent=1)
    elif what == "rest":                                                        # noise at rest against lane C's linear values (W = 1 um, smoothed): bit 0 0.005387, bit 1 0.004934
        N, npp, B = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
        lam = np.repeat([0.0, 1.0], B // 2)
        slots = 4
        o = run(B, lam, 0.0, slots, reads=(14.864, 22.864, 30.864, 38.864, 46.0, 54.0), N=N, npp=npp, scale=1.0, W=1.0, hold=True, seed=3)
        y = o["y"][:, 1:].reshape(-1, B)
        for i, (n, ref) in enumerate((("bit 0", 0.005387), ("bit 1", 0.004934))):
            z = y[:, i * B // 2:(i + 1) * B // 2]
            r = math.sqrt((np.abs(z) ** 2).mean() / 2)
            print("noise at rest, %s, N %d, %d steps: rms per quadrature %.6f (lane C's linear value %.6f), ratio %.4f, statistical error %.1f %%; %.0f s" % (n, N, npp, r, ref, r / ref, 100 / math.sqrt(2 * z.size) * 1.2, o["seconds"]), flush=True)
