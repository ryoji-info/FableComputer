# -*- coding: utf-8 -*-
"""The step of Part VI's first code (MacCormack) for the laws M and G, on the processor (numpy, all rows at once).  Made by make8.py from sim4.py of Part VII's round 3 on 27 December 2026: new is the clock factor of a slot (Job.GF).
This is the reference for fast8.py.  Round 3's head:
It is the reference for card4.py (same step on the graphics processor), written apart from it: here every field gets a ghost node beyond each end.

Nodes 0 ... N.  Fields h, w, P with w = q = h u (law M) or w = p, the momentum per carrier (law G).  Two stages per step, one-sided differences D+ f = f[j+1] - f[j], D- f = f[j] - f[j-1]; the direction of the first
stage alternates from step to step, the second stage takes the other one:
  h* = h - lam D q + dt (S + f_I)
  w* = w - lam D A + c lam D C - dt [(w - w_s)/tau + Gamma w - R_c] + dt f_F
  P* = P + dt/tau_ee [nu0 h D u/dx - P] + dt f_P                                       lam = dt/dx
  new = (old + the same expression made of the starred fields)/2, the random terms once more with the factor 1/2
            law M                                          law G
  A         q u - P                                        B = v_F^2 (sqrt(h) G - m) + E_s (h - h_s) - V
  C, c      m K (h - h_s) - V,  - h/m                      P,  + m/h
  phi_c     C                                              A
  w_s       h J/h_s                                        p of the speed J/h_s at the rest density
  R_c       u min(S, 0)                                    - max(S, 0) p/h
S = - G_c phi_c, Gamma = kappa G_c v_F^2/(2 m).  All of these are taken at the node and at the stage where they stand; m, K, h_s, V belong to the old time level in the first stage and to the new one in the second.
Closed end: w = 0; ghost values h, P, A, C even and q, u odd about the end node; the density of the end node of a mirrored arm takes the flux of the scheme through the last half cell (charge is kept to rounding).
Drain end with a drift: q = J; ghost: h and P of the node inside, q = 2 J - q of the node inside.
Source end of a quarter cell: contact_first.py of the contact test (differences from inside for all fields, then the waves that enter are added so that h + Z_s (q - J)/(m K) = H0 and, while fluid flows in, P = 0).
Random numbers: raw unit numbers on the nodes and on NX nodes beyond each end, smoothed, times the local strength made of h and m at the start of the interval for which they are held."""
import math
import time

import numpy as np

import cell8 as M
from cell8 import NU0, TEE, VF, VF2, ZU

K0 = NU0 / TEE


def speed_g(w, h):
    """law G: (u, G) for the momentum w at the density h"""
    sh = np.sqrt(h); X2 = (w / (VF * sh)) ** 2; G = np.sqrt(0.5 * (X2 + np.sqrt(X2 * X2 + 4)))
    return w / (sh * G), G


def entering(law, h, u, K, m, Es):
    """speeds of the two waves that can enter at x = 0 and the stress that a unit of density carries in each (law M: contact_first.CSim.waves)"""
    if law == "M":
        k = K0; c2 = K * h; v0 = np.sqrt(c2 + k); lf = u + v0 - u * k / (2 * v0 * np.maximum(v0 + u, 0.05)); D = c2 + k - u * u
        s = k / D; s = (k - 2 * s * s * u * u + s * s * s * u * u) / D
        return lf, s * u, c2 - (lf - u) ** 2, c2 - (u - s * u) ** 2
    b2 = (u / VF) ** 2; e = 1 - 0.5 * b2; r = (1 - b2) / e; G = (1 - b2) ** -0.25; sh = np.sqrt(h)
    a, Ap, Bh = 0.5 * u / e, sh * r / G, VF2 * G * r / (2 * sh) + Es; k = Ap * K0 * m / h; cc = Ap * Bh + k
    out = []
    for l in (a + np.sqrt(cc), k * u / (cc - a * a)):
        for _ in range(3):
            l = l - (l * (l - a) ** 2 - cc * l + k * u) / ((l - a) ** 2 + 2 * l * (l - a) - cc)
        out.append(l)
    lf, ls = out
    return lf, ls, h / m * (Bh - (lf - a) ** 2 / Ap), h / m * (Bh - (ls - a) ** 2 / Ap)


def close_end(law, hp, qp, Pp, H0, K, m, Es, Zs, J, press):
    """(h, q, P) at the source end from the provisional state; arrays (rows,)"""
    lf, ls, Pl, Ps = entering(law, hp, qp / hp, K, m, Es); z = Zs / (m * K); r = H0 - hp - z * (qp - J)
    out = r / (1 + z * lf)
    if press.any():
        x = out
        for _ in range(4):
            Hc = H0 - z * (qp + lf * x - J); x = x - (0.5 * K * (hp + x) ** 2 - Pp - Pl * x - 0.5 * K * Hc ** 2) / (K * (hp + x) - Pl + K * Hc * z * lf)
        out = np.where(press, x, out)
    pr = Pl / Ps; a2 = (r + Pp / Ps * (1 + z * ls)) / (1 - pr + z * (lf - ls * pr)); b2 = -(Pp + Pl * a2) / Ps
    inn = qp > 0; a = np.where(inn, a2, out); b = np.where(inn, b2, 0.0); q = qp + lf * a + ls * b
    return np.where(press & ~inn, hp + a, H0 - z * (q - J)), q, np.where(inn, 0.0, Pp + Pl * a)


class Sim:
    def __init__(self, job, state=None, n0=0):
        self.job = j = job; self.c = j.cell; self.n = n0; self.lawG = j.law == "G"
        s = j.start(n0) if state is None else np.array(state, float); self.h, self.w, self.P = s[:, 0].copy(), s[:, 1].copy(), s[:, 2].copy()
        self.itau = (1 / j.tau)[:, None]; self.kf = (j.kappa * VF2 / 2)[:, None] * j.Gc; self.J = j.J[:, None]; self.Zs = j.R / ZU
        self.umax = np.zeros(j.B); self.hmin = np.full(j.B, 9.0); self.dead_t = np.full(j.B, np.nan); self.f = None; self._key = None; self.qin = np.zeros(j.B)

    # -------------------------------------------------------------- the rest state and the fast voltages at a time level
    def profile(self, k, w, T, s):
        j, c = self.job, self.c; key = (int(k), float(w))
        if key != self._key:
            a = j.LV[:, k]; hs = 1.0 + (a + w * (j.LV[:, min(k + 1, j.nslots - 1)] - a)) @ j.WL; m = np.sqrt(hs); K = c.K(hs); us = self.J / hs
            self._key, self._rest = key, dict(hs=hs, m=m, K=K, mK=m * K, Es=m * K - VF2 / (2 * m), ws=M.p_of(us, hs) if self.lawG else us)
        p = dict(self._rest); V = np.einsum("bkx,k->bx", j.RV, T) * j.GF[:, s][:, None]; p["V"] = np.where(j.formV[:, None], V, V * p["mK"])
        return p

    def parts(self, h, w, P, p):
        """q, u, A, C, phi_c at the nodes"""
        if self.lawG:
            u, G = speed_g(w, h); A = VF2 * (np.sqrt(h) * G - p["m"]) + p["Es"] * (h - p["hs"]) - p["V"]
            return h * u, u, A, P, A
        u = w / h; C = p["mK"] * (h - p["hs"]) - p["V"]
        return w, u, w * u - P, C, C

    def ghosts(self, h, w, P, p, x):
        """x = parts(...) with a ghost column on both sides"""
        q, u, A, C, _ = x; out = []
        J = self.job.J
        qg = 2 * J - q[:, -2]; hg, Pg = h[:, -2], P[:, -2]; ug = qg / hg                                    # beyond x = L
        if self.lawG:
            G = lambda v: (1 - (v / VF) ** 2) ** -0.25; Ag = A[:, -2] + VF2 * np.sqrt(hg) * (G(ug) - G(u[:, -2])); Cg = Pg
        else:
            Ag = qg * ug - Pg; Cg = C[:, -2]
        if self.c.mirror:
            left = (-q[:, 1], -u[:, 1], A[:, 1], C[:, 1])
        else:
            left = tuple(2 * v[:, 0] - v[:, 1] for v in (q, u, A, C))                                          # not used: the source node is made apart
        for v, l, r in zip((q, u, A, C), left, (qg, ug, Ag, Cg)):
            out.append(np.concatenate([l[:, None], v, r[:, None]], 1))
        return out

    def rate(self, h, w, P, p, plus, f):
        """right-hand sides (h, w, P) with one-sided differences: plus = D+"""
        j = self.job; idx = 1 / self.c.dx; x = self.parts(h, w, P, p); g = self.ghosts(h, w, P, p, x)
        dq, du, dA, dC = ((v[:, 2:] - v[:, 1:-1] if plus else v[:, 1:-1] - v[:, :-2]) * idx for v in g)
        q, u, _, _, phi = x; S = -j.Gc * phi; m = p["m"]; c = m / h if self.lawG else -h / m
        ws = p["ws"] if self.lawG else h * p["ws"]
        rh = -dq + S; rw = -dA + c * dC - (w - ws) * self.itau - self.kf / m * w; rP = (NU0 * h * du - P) / TEE
        if j.carry:
            rw = rw + (-np.maximum(S, 0) * w / h if self.lawG else u * np.minimum(S, 0))
        return rh, rw, rP, S, (dq, dA, dC, du), x

    def source(self, h, w, P, p, p1, f, old=None):
        """provisional state at node 0 with differences from inside; old: (h, w, P) of the step's start for the second stage"""
        rh, rw, rP, *_ = self.rate(h, w, P, p, True, f); dt = self.job.dt; F = f[1][:, 0] if f is not None else 0.0
        if old is None:
            hp, wp, Pp = h[:, 0] + dt * rh[:, 0], w[:, 0] + dt * (rw[:, 0] + F), P[:, 0] + dt * rP[:, 0]
        else:
            hp, wp, Pp = (0.5 * (a[:, 0] + b[:, 0] + dt * r[:, 0]) for a, b, r in zip(old, (h, w, P), (rh, rw, rP))); wp = wp + 0.5 * dt * F
        mK = p1["mK"][:, 0]; H0 = p1["hs"][:, 0] + p1["V"][:, 0] / mK + (f[3] / mK if f is not None else 0.0)
        qp = hp * speed_g(wp, hp)[0] if self.lawG else wp
        hn, qn, Pn = close_end(self.job.law, hp, qp, Pp, H0, p1["K"][:, 0], p1["m"][:, 0], p1["Es"][:, 0], self.Zs, self.job.J, self.job.press)
        return hn, M.p_of(qn / hn, hn) if self.lawG else qn, Pn

    def close_walls(self, w, h):
        J = self.job.J; w[:, -1] = (M.p_of(J / h[:, -1], h[:, -1]) if self.lawG else J) if J.any() else 0.0
        if self.c.mirror:
            w[:, 0] = 0.0

    def noise(self, p):
        j = self.job; nn = self.c.NN; z = M.draw(j.seed, self.n // j.hold, nn + 2 * j.NX); k = np.concatenate([j.gw[:0:-1], j.gw]); r2 = self.h / p["m"]
        s = [np.stack([np.convolve(z[b, :, i], k, mode="valid") for b in range(j.B)]) for i in range(3)]
        F = s[0] * j.aF * np.sqrt((self.itau + self.kf / p["m"]) * r2)
        return s[2] * j.aI, F / r2 if self.lawG else F, s[1] * j.aP * np.sqrt(r2), z[:, j.NX, 3] * j.aV

    def step(self, p0, p1):
        j = self.job; dt = j.dt; plus = self.n % 2 == 0; h, w, P = self.h, self.w, self.P
        if j.has_noise and (self.n % j.hold == 0 or self.f is None):
            self.f = self.noise(p0)
        f = self.f; fI, fF, fP = f[:3] if f is not None else (0.0, 0.0, 0.0)
        rh, rw, rP, S0, _, x0 = self.rate(h, w, P, p0, plus, f)
        hs, ws, Ps = h + dt * (rh + fI), w + dt * (rw + fF), P + dt * (rP + fP)
        if not self.c.mirror:
            hs[:, 0], ws[:, 0], Ps[:, 0] = self.source(h, w, P, p0, p1, f)
        self.close_walls(ws, hs)
        rh, rw, rP, S1, _, x1 = self.rate(hs, ws, Ps, p1, not plus, f)
        hn, wn, Pn = 0.5 * (h + hs + dt * rh) + 0.5 * dt * fI, 0.5 * (w + ws + dt * rw) + 0.5 * dt * fF, 0.5 * (P + Ps + dt * rP) + 0.5 * dt * fP
        if not self.c.mirror:
            hn[:, 0], wn[:, 0], Pn[:, 0] = self.source(hs, ws, Ps, p1, p1, f, old=(h, w, P))
        if j.wall == "flux":
            lam = dt / self.c.dx; qa, qb = x0[0], x1[0]                                                        # flux between two nodes in this step: (q of one node at one stage + q of the other at the other)/2, times two halves
            hn[:, -1] = h[:, -1] + lam * (qb if plus else qa)[:, -2]; hn[:, 0] = h[:, 0] - lam * (qa if plus else qb)[:, 1]
        self.close_walls(wn, hn)
        self.qin += ((0.5 * dt * (S0 + S1) + dt * fI)[:, 1:-1]).sum(1) * self.c.dx
        self.h, self.w, self.P = hn, wn, Pn; self.n += 1

    def speed(self):
        return self.parts(self.h, self.w, self.P, self._rest | dict(V=0.0))[1]

    def go(self, nsteps=None, readers=(), keep=False, chunk=800, after=None):
        j, c = self.job, self.c; nsteps = j.nsteps if nsteps is None else nsteps; done = 0; self.rec = []; t0 = time.time(); jc = (c.NN - 1) // 2 if c.mirror else 0
        with np.errstate(all="ignore"):
            while done < nsteps:
                nt = min(chunk, nsteps - done); n0 = self.n; T, k, w = j.tables(n0, nt + 1); sl = j.slot_of(n0, nt + 1); rec = np.zeros(((nt + j.dec - 1) // j.dec, j.B, j.NY)); p0 = self.profile(k[0], w[0], T[0], sl[0])
                for i in range(nt):
                    if i % j.dec == 0:
                        for a, e in ((0, -1), (1, 0)):
                            y = self.h[:, e] - p0["hs"][:, e] - p0["V"][:, e] / p0["mK"][:, e]; rec[i // j.dec, :, a] = p0["mK"][:, e] * y - self.P[:, e] / p0["m"][:, e]; rec[i // j.dec, :, 2 + a] = y
                        rec[i // j.dec, :, 4] = self.h[:, jc]
                        if j.NY == 7:                                 # mean of h - h_s over the strip at each end
                            d = self.h - p0["hs"]; nw = len(c.sw); rec[i // j.dec, :, 5] = d[:, ::-1][:, :nw] @ c.sw; rec[i // j.dec, :, 6] = d[:, :nw] @ c.sw
                    u = np.abs(speed_g(self.w, self.h)[0] if self.lawG else self.w / self.h); um, hm = u.max(1), self.h.min(1)
                    bad = (~(hm > 1e-6) | ~(um < 1e9)) & np.isnan(self.dead_t); self.dead_t[bad] = self.n * j.dt
                    self.umax = np.fmax(self.umax, um); self.hmin = np.fmin(self.hmin, hm)
                    p1 = self.profile(k[i + 1], w[i + 1], T[i + 1], sl[i + 1]); self.step(p0, p1); p0 = p1
                tt = (n0 + np.arange(0, nt, j.dec)) * j.dt
                for R in readers:
                    R.add(tt, rec)
                if keep:
                    self.rec.append((tt, rec))
                done += nt
                if after is not None and after(self.n, readers[0]):    # the levels in job.LV were changed
                    self._key = None
        self.seconds = time.time() - t0
        return self

    def charge(self):
        h = self.h
        return (h[:, 1:-1].sum(1) + 0.5 * (h[:, 0] + h[:, -1])) * self.c.dx


def run(job, keep=False, nsteps=None, state=None, n0=0, after=None):
    s = Sim(job, state, n0); R, R2 = M.Reader(job.reads, shape=(job.B, job.NY)), M.Reader(job.reads, 2 * M.W0, (job.B, job.NY)); s.go(nsteps, (R, R2), keep, after=after)
    out = M.finish(job, R); two = M.finish(job, R2, 2 * M.W0)
    return dict(out, two={k: two[k] for k in ("Z", "E", "Y", "EY")}, umax=s.umax, hmin=s.hmin, dead=~np.isnan(s.dead_t), dead_t=s.dead_t, seconds=s.seconds, state=np.stack([s.h, s.w, s.P], 1), qin=s.qin, sim=s, rec=s.rec)
