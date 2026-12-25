# -*- coding: utf-8 -*-
"""Checker's first program: the cell in time by a discontinuous Galerkin method (spectral elements).  Written from the equations; no line is taken from lane D's programs or from third.py.

Every stretch is cut into elements; in an element h, q, P are polynomials of degree p (Gauss-Lobatto-Legendre points, collocation).  Elements are joined by a two-sided flux:
half of the jump of the equations' own fluxes (the force h dphi/m along the straight path between the two states) plus / minus half of  s x (jump of the state), s = |u| + sqrt(K h + nu0/tau_ee).
There is no other smoothing.  Element faces lie exactly on the steps of K; elements are smaller there (grading).  Time: Runge-Kutta 4.
A step of K at a face: density and flow are continuous there and the stress takes up the jump of the potential; the jump term of P is therefore taken without the part [phi at the mean density].
Ends:
   wall         mirror image, q -> 2 J - q
   held density the end state is found from the waves: what leaves the sheet is taken from the inside, what enters is set by the conditions (density, and stress 0 while fluid enters).
                While fluid leaves:  'density' sets the density only;  'both' and 'pressure' set the force  K h^2/2 - P = K h0^2/2  (a jump of the stress to 0 at the end acts just like this).
Rows (dicts) are run side by side as columns.  See model.coefficients for the keys of the cell; further keys:
   geom 'mirror' (-L..L, walls at both ends) | 'quarter' (0..L, held at x = 0, q = J at x = L)
   dr = [(gate, harmonic, amplitude, phase in degrees, envelope name)]        voltage = amplitude x envelope(t) x sin(harmonic w0 t + phase)
   src = 'both' | 'density' | 'pressure', R (ohm um), J                       quarter cell, source end
   mid = None | dict(R, head=(a, b), stress='both'|'density')                 mirrored cell: node at x = 0 tied to the lead through R (both halves together)
   load = dict(X, R, stress)                                                  mirrored cell: at each end a wire with the capacitance X (model units) behind R ohm um; whole head kept
   gc, lc, mom = 'plan' | 'real'                                              side contact around x = 0
   tau, nu0"""
import math
import time

import numpy as np

from model import *


def gll(p):
    """points and weights of Gauss-Lobatto-Legendre, and the derivative matrix"""
    P = np.polynomial.legendre.Legendre.basis(p)
    x = np.concatenate([[-1.0], np.sort(P.deriv().roots().real), [1.0]])
    w = 2 / (p * (p + 1) * P(x) ** 2)
    L = P(x)
    D = np.zeros((p + 1, p + 1))
    for i in range(p + 1):
        for j in range(p + 1):
            if i != j:
                D[i, j] = L[i] / L[j] / (x[i] - x[j])
    D[0, 0], D[-1, -1] = -p * (p + 1) / 4, p * (p + 1) / 4
    return x, w, D


def graded(n, a):
    """n + 1 points from 0 to 1, spaced closer at both ends (a: 0 even, towards 1: closer)"""
    s = np.linspace(0, 1, n + 1)
    return s - a / (2 * math.pi) * np.sin(2 * math.pi * s)


def graded1(n, a):
    """closer at the end 1 only"""
    s = np.linspace(0, 1, n + 1)
    return s + a / math.pi * np.sin(math.pi * s) * 1.0 if a else s


def geometric(n, q, cap, ends):
    """n + 1 points from 0 to 1; the elements grow by the factor q away from the refined end(s), at most cap times the smallest; ends: 0, 1 or 2 (both)"""
    k = np.arange(n)
    k = {0: k, 1: k[::-1], 2: np.minimum(k, k[::-1])}[ends]
    s = np.minimum(float(q) ** k, cap)
    return np.concatenate([[0.0], np.cumsum(s)]) / s.sum()


class DG:
    def __init__(self, rows, ne=(6, 4, 3), p=5, cfl=1.0, grade=0.6, sdiss=1.0, envs=None, f0=F0):
        """ne: elements in the three stretches of a half cell"""
        self.rows, self.p, self.B = rows, p, len(rows)
        self.geom = rows[0].get("geom", "mirror")
        assert all(r.get("geom", "mirror") == self.geom for r in rows)
        self.z, self.w, self.D = gll(p)
        B = self.B
        xe, side = [], None
        for r in rows:
            l1, l2, l3 = [v / LU for v in r["len"]]
            s1, s2, s3 = (None, None, None) if isinstance(grade, tuple) else (graded1(ne[0], grade * 0.9) if self.geom == "mirror" and not r.get("mid") else graded(ne[0], grade), graded(ne[1], grade), graded(ne[2], grade))
            if isinstance(grade, tuple):                                               # ('geo', factor, cap): geometric grid towards the steps of K
                s1, s2, s3 = geometric(ne[0], *grade[1:], 1), geometric(ne[1], *grade[1:], 2), geometric(ne[2], *grade[1:], 0)
            half = np.concatenate([l1 * s1, l1 + l2 * s2[1:], l1 + l2 + l3 * s3[1:]])
            sd = np.r_[np.zeros(ne[0], int), np.ones(ne[1], int), np.zeros(ne[2], int)]
            if self.geom == "mirror":
                half = np.concatenate([-half[::-1], half[1:]])
                sd = np.r_[sd[::-1], sd]
            xe.append(half)
            side = sd
        xe = np.array(xe).T                                                   # [elements + 1, rows]
        self.xe, self.Ne = xe, xe.shape[0] - 1
        hel = xe[1:] - xe[:-1]
        x = 0.5 * (xe[1:] + xe[:-1])[None] + 0.5 * self.z[:, None, None] * hel[None]
        if self.geom == "mirror":
            x = 0.5 * (x - x[::-1, ::-1])
        self.x, self.rj = x, 2 / hel[None]
        self.wt = self.w[:, None, None] * hel[None] / 2                       # quadrature weights in space
        sides = np.broadcast_to(side[None, :, None], x.shape)
        cs, names = [], []
        for b, r in enumerate(rows):
            r = dict(r, gates=sorted({d[0] for d in r.get("dr", [])}))
            cs.append(coefficients(r, x[:, :, b], sides[:, :, b]))
            names += r["gates"]
        self.hs, self.m, self.K = [np.stack([c[i] for c in cs], 2) for i in range(3)]
        self.mK, self.im = self.m * self.K, 1 / self.m
        self.f0, self.w0, self.T0 = f0, 2 * math.pi * f0, 1 / f0
        self.envs = envs or {"cw": lambda t: 1.0 if t >= 6 else 0.5 * (1 - math.cos(math.pi * max(t, 0) / 6)), "win": window}
        self.ch = {}
        for b, r in enumerate(rows):
            for e, k, a, ph, env in r.get("dr", []):
                if a == 0:
                    continue
                for quad, c in (("s", math.cos(math.radians(ph))), ("c", math.sin(math.radians(ph)))):
                    if abs(c) > 1e-14:
                        self.ch.setdefault((k, quad, env), np.zeros_like(self.hs))[:, :, b] += a * c * cs[b][3][e]
        self.ch = [(k, q, env, v) for (k, q, env), v in self.ch.items()]
        col = lambda key, d: np.array([float(r.get(key, d)) for r in rows])
        self.it = 1 / col("tau", TAU)[None, None]
        self.nup = col("nu0", NU0)[None, None] / TEE                           # elastic modulus of the fast stress
        self.J = col("J", 0.0)
        self.JH = self.J[None, None] / self.hs if self.J.any() else None
        gc, lc = col("gc", 0.0), np.maximum(col("lc", 0.0), 1e-6) / LU
        self.G = None
        if gc.any():
            pr = step(x + lc / 2) - step(x - lc / 2)
            self.G = gc * pr / (self.wt * pr).sum((0, 1))
            self.real = np.array([r.get("mom", "plan") == "real" for r in rows])[None, None]
        self.src = np.array([{"both": 0, "density": 1, "pressure": 2}[r.get("src", "both")] for r in rows])
        self.zs = col("R", 0.0) / ZU
        self.mids = [r.get("mid") for r in rows]
        self.anymid = any(m is not None for m in self.mids)
        if self.anymid:
            assert all(m is not None for m in self.mids)
            self.zm = np.array([m.get("R", 0.0) for m in self.mids]) / ZU
            self.ha = np.array([m.get("head", (0, 0))[0] for m in self.mids], float)
            self.hb = np.array([m.get("head", (0, 0))[1] for m in self.mids], float)
            self.mform = np.array([{"both": 0, "density": 1, "pressure": 2}[m.get("stress", "both")] for m in self.mids])
        self.loads = any(r.get("load") for r in rows)
        if self.loads:
            assert all(r.get("load") for r in rows)
            self.X = np.array([r["load"]["X"] for r in rows])
            self.zl = np.array([r["load"].get("R", 0.0) for r in rows]) / ZU
            self.lform = np.array([{"both": 0, "density": 1, "pressure": 2}[r["load"].get("stress", "both")] for r in rows])
            self.Uw = np.zeros((2, B))                                         # potential of the wire at the left and the right end
        self.sd = sdiss
        cmax = 0.45 + math.sqrt(float((self.K * self.hs * 1.5).max()) + float(self.nup.max()))
        self.npp = int(math.ceil(self.T0 / (cfl * float(hel.min()) / cmax * 2.6 / p ** 2)))

        self.npp = 16 * int(math.ceil(self.npp / 16))
        self.dt = self.T0 / self.npp
        self.t, self.n = 0.0, 0
        self.h, self.q, self.P = self.hs.copy(), np.broadcast_to(self.J, self.hs.shape).copy(), np.zeros_like(self.hs)
        self.dead = np.full(B, np.nan)
        self.noise = None
        self.vel = None

    # ------------------------------------------------------------------ voltages
    def V(self, t):
        s = 0.0
        for k, q, env, v in self.ch:
            a = self.envs[env](t)
            if a:
                s = s + v * (a * (math.sin(k * self.w0 * t) if q == "s" else math.cos(k * self.w0 * t)))
        return s

    # ------------------------------------------------------------------ one-sided states at the ends
    def _waves(self, h, q, P, K):
        """waves at an end, q > 0 into the sheet: speeds and stress parts of the fast wave that enters and of the slow wave"""
        n = self.nup[0, 0]
        u = q / h
        c2 = K * h + n
        lp, l3 = u + np.sqrt(c2), n * u / (c2 - u * u)
        for _ in range(2):
            lp = lp - (((lp - 2 * u) * lp - (c2 - u * u)) * lp + n * u) / ((3 * lp - 4 * u) * lp - (c2 - u * u))
            l3 = l3 - (((l3 - 2 * u) * l3 - (c2 - u * u)) * l3 + n * u) / ((3 * l3 - 4 * u) * l3 - (c2 - u * u))
        return lp, l3, -n * (lp - u) / lp, K * h - (u - l3) ** 2

    def _star(self, h, q, P, K, form, h0, w):
        """end state for the wanted density h0: returns q*, h*, P*, dq*/dh0.  form 0 both, 1 density, 2 pressure"""
        lp, l3, pp, p3 = w
        enter = q > 0
        d = h0 - h
        A = np.where(enter, (d * p3 + P) / (p3 - pp), d)                       # strength of the fast wave
        dA = np.where(enter, p3 / (p3 - pp), 1.0)
        f = (~enter) & (form != 1)
        if f.any():
            a = A
            for _ in range(3):
                a = (0.5 * K * (h0 + h) * d + P) / (K * (h + 0.5 * a) - pp)
            A = np.where(f, a, A)
            dA = np.where(f, K * h0 / (K * (h + a) - pp), dA)
        b = np.where(enter, d - A, 0.0)
        db = np.where(enter, 1 - dA, 0.0)
        return q + A * lp + b * l3, h + A + b, np.where(enter, 0.0, P + A * pp), dA * lp + db * l3

    def end_state(self, h, q, P, K, form, H, z, J0, a, b):
        """density at the end  h0 = H - z (q* - J0) - head u*^2/(2K)   (head a while fluid enters, b while it leaves), q > 0 into the sheet"""
        w = self._waves(h, q, P, K)
        h0 = H + 0.0 * h
        for _ in range(4 if (np.any(z) or np.any(a) or np.any(b)) else 1):
            qs, hs, Ps, dq = self._star(h, q, P, K, form, h0, w)
            c = np.where(qs > 0, a, b) / (2 * K)
            G = h0 - H + z * (qs - J0) + c * (qs / h0) ** 2
            h0 = h0 - G / (1 + z * dq + 2 * c * qs / h0 * (dq / h0 - qs / h0 ** 2))
        qs, hs, Ps, dq = self._star(h, q, P, K, form, h0, w)
        return qs, hs, Ps

    def node_state(self, r, l, K, form, H, z, a, b):
        """two sheets that meet at one node; r, l = (h, q, P) with q > 0 into the sheet;  h0 = H - z (q*r + q*l) - head"""
        wr, wl = self._waves(*r, K), self._waves(*l, K)
        x, y = H + 0.0 * r[0], H + 0.0 * r[0]
        for _ in range(5 if (np.any(z) or np.any(a) or np.any(b)) else 1):
            qr, _, _, dr = self._star(*r, K, form, x, wr)
            ql, _, _, dl = self._star(*l, K, form, y, wl)
            cr, cl = np.where(qr > 0, a, b) / (2 * K), np.where(ql > 0, a, b) / (2 * K)
            g1 = x - H + z * (qr + ql) + cr * (qr / x) ** 2
            g2 = y - H + z * (qr + ql) + cl * (ql / y) ** 2
            j11, j12 = 1 + z * dr + 2 * cr * qr / x * (dr / x - qr / x ** 2), z * dl
            j21, j22 = z * dr, 1 + z * dl + 2 * cl * ql / y * (dl / y - ql / y ** 2)
            det = j11 * j22 - j12 * j21
            x, y = x - (g1 * j22 - g2 * j12) / det, y - (g2 * j11 - g1 * j21) / det
        return self._star(*r, K, form, x, wr)[:3], self._star(*l, K, form, y, wl)[:3]

    def _push(self, h, q, P, K, st):
        """what the end state adds at the end point (to be subtracted, times the lift): density, flow (q > 0 into the sheet), stress"""
        qs, hs, Ps = st
        hm = 0.5 * (h + hs)
        return q - qs, q * q / h - P - qs * qs / hs + Ps + K * hm * (h - hs), -self.nup[0, 0] * hm * (q / h - qs / hs)

    def rates(self, h, q, P, t, Uw=None):
        D, rj, p, Ne, B = self.D, self.rj, self.p, self.Ne, self.B
        sh = h.shape
        dx = lambda a: (D @ a.reshape(p + 1, Ne * B)).reshape(sh) * rj
        Vt = self.V(t)
        phi = self.mK * (h - self.hs) - Vt
        Va = Vt if isinstance(Vt, np.ndarray) else np.zeros((1,) * 3)
        u = q / h
        hm_ = h * self.im
        dh = -dx(q)
        dq = -dx(q * u - P) - hm_ * dx(phi) - q * self.it
        if self.JH is not None:
            dq += h * self.JH * self.it
        dP = self.nup * h * dx(u) - P / TEE
        # states on the two sides of every face; faces 0..Ne
        e = lambda a: (np.concatenate([a[:1, 0], a[-1]]), np.concatenate([a[0], a[-1:, -1]]))   # left and right states; the outer ones are overwritten below
        hL, hR = e(h)
        qL, qR = e(q)
        PL, PR = e(P)
        fL, fR = e(phi)
        mKL, mKR = e(self.mK)
        iml, _ = e(self.im)
        hsf, _ = e(self.hs)
        KL, KR = e(self.K)
        vL, vR = e(np.broadcast_to(Va, sh))
        hs0, hsL = self.hs[0, 0], self.hs[-1, -1]
        mK0, mKe = self.mK[0, 0], self.mK[-1, -1]
        V0, Ve = np.broadcast_to(Va, sh)[0, 0], np.broadcast_to(Va, sh)[-1, -1]
        # walls: mirror image; held ends are treated below
        qR[-1] = 2 * self.J - q[-1, -1]
        qL[0] = -q[0, 0] if self.geom == "mirror" else q[0, 0]
        ends, dU = [], None                                                     # (point, element, sign, push)
        nv = self.fn[2] if self.noise is not None and self.fn[2] is not None else (0.0, 0.0)      # noise voltages of the contacts at the left / right end
        if self.loads:
            st = []
            for i, e_, sg, V_, U_ in ((0, 0, 1.0, V0, Uw[0] + nv[0]), (-1, -1, -1.0, Ve, Uw[1] + nv[1])):
                y = (h[i, e_], sg * q[i, e_], P[i, e_])
                k_, mk_ = self.K[i, e_], self.mK[i, e_]
                st.append(self.end_state(*y, k_, self.lform, self.hs[i, e_] + (V_ + U_) / mk_, self.zl / mk_, 0.0, 1.0, 1.0))
                ends.append((i, e_, sg, self._push(*y, k_, st[-1])))
            dU = np.stack([-st[0][0], -st[1][0]]) / self.X                      # flow through the end faces: the charge is kept exactly
        elif self.geom == "quarter":
            y = (h[0, 0], q[0, 0], P[0, 0])
            s_ = self.end_state(*y, self.K[0, 0], self.src, hs0 + (V0 + nv[0]) / mK0, self.zs / mK0, self.J, 0.0, 0.0)
            ends.append((0, 0, 1.0, self._push(*y, self.K[0, 0], s_)))
        if self.anymid:                                                        # the middle face: two one-sided ends
            c = Ne // 2
            r_, l_ = (h[0, c], q[0, c], P[0, c]), (h[-1, c - 1], -q[-1, c - 1], P[-1, c - 1])
            mKm, Km = self.mK[0, c], self.K[0, c]
            Vm = np.broadcast_to(Va, sh)[0, c]
            sr, sl = self.node_state(r_, l_, Km, self.mform, self.hs[0, c] + Vm / mKm, self.zm / mKm, self.ha, self.hb)
            ends.append((0, c, 1.0, self._push(*r_, Km, sr)))
            ends.append((-1, c - 1, -1.0, self._push(*l_, Km, sl)))
        def fluct(hL, qL, PL, fL, vL, mKL, KL, hR, qR, PR, fR, vR, mKR, KR, im, hsf):
            hm = 0.5 * (hL + hR)
            uL, uR = qL / hL, qR / hR
            jh, jq, jP = hR - hL, qR - qL, PR - PL
            fq = (qR * uR - PR) - (qL * uL - PL) + hm * im * (fR - fL)
            fP = -self.nup[0] * hm * (uR - uL)
            jPs = jP - hm * im * ((mKR - mKL) * (hm - hsf) - (vR - vL))
            s = self.sd * (np.maximum(np.abs(uL), np.abs(uR)) + np.sqrt(np.maximum(KL, KR) * hm + self.nup[0]))
            return 0.5 * (jq - s * jh), 0.5 * (jq + s * jh), 0.5 * (fq - s * jq), 0.5 * (fq + s * jq), 0.5 * (fP - s * jPs), 0.5 * (fP + s * jPs)
        a = fluct(hL, qL, PL, fL, vL, mKL, KL, hR, qR, PR, fR, vR, mKR, KR, iml, hsf)
        for i, e_, sg, push in ends:                                            # held faces: the end state instead of the two-sided flux
            f_, k = (e_ % Ne, 1) if i == 0 else (e_ % Ne + 1, 0)
            for j, v in enumerate((push[0], sg * push[1], push[2])):
                a[2 * j + k][f_] = v
        s0 = rj[0] / self.w[0]
        dh[-1] -= s0 * a[0][1:]
        dh[0] -= s0 * a[1][:-1]
        dq[-1] -= s0 * a[2][1:]
        dq[0] -= s0 * a[3][:-1]
        dP[-1] -= s0 * a[4][1:]
        dP[0] -= s0 * a[5][:-1]
        if self.G is not None:
            S = -self.G * phi
            dh += S
            dq += np.where(self.real & (S < 0), S * u, 0.0)
        if self.noise is not None:
            nq, nP, _ = self.fn
            dq += nq * np.sqrt(hm_)
            dP += nP * np.sqrt(h / self.m)
        return dh, dq, dP, dU

    def step1(self):
        dt, t = self.dt, self.t
        if self.noise is not None:
            self.fn = self.noise()
        y = (self.h, self.q, self.P)
        U = self.Uw if self.loads else None
        k = self.rates(*y, t, U)
        s = list(k)
        for f, w in ((0.5, 2.0), (0.5, 2.0), (1.0, 1.0)):
            y2 = [a + f * dt * b for a, b in zip(y, k[:3])]
            k = self.rates(*y2, t + f * dt, U + f * dt * k[3] if U is not None else None)
            s = [a + w * b if a is not None else None for a, b in zip(s, k)]
        self.h, self.q, self.P = [a + dt / 6 * b for a, b in zip(y, s[:3])]
        if U is not None:
            self.Uw = U + dt / 6 * s[3]
        self.n += 1
        self.t = self.n * dt

    def y_ends(self):
        """density minus what the gates ask for at the two ends (left, right)"""
        Vt = self.V(self.t)
        Va = np.broadcast_to(Vt, self.h.shape) if isinstance(Vt, np.ndarray) else np.zeros((1, 1, self.B))
        r = self.h[-1, -1] - self.hs[-1, -1] - Va[-1, -1] / self.mK[-1, -1]
        l = self.h[0, 0] - self.hs[0, 0] - Va[0, 0] / self.mK[0, 0]
        return l, r

    def check(self):
        bad = ~(np.isfinite(self.h).all((0, 1)) & (self.h.min((0, 1)) > 1e-3) & (np.abs(self.q).max((0, 1)) < 4))
        new = bad & np.isnan(self.dead)
        if new.any():
            self.dead[new] = self.t
        if bad.any():
            for b in np.where(bad)[0]:
                self.h[:, :, b], self.q[:, :, b], self.P[:, :, b] = self.hs[:, :, b], self.J[b], 0.0
                for _, _, _, v in self.ch:
                    v[:, :, b] = 0.0
                if self.loads:
                    self.Uw[:, b] = 0.0

    def odd_part(self):
        """odd part of the state of a mirrored cell (h odd, q even, P odd) and the even part"""
        o = [0.5 * (a - s * a[::-1, ::-1]) for a, s in ((self.h, 1), (self.q, -1), (self.P, 1))]
        return o, [a - b for a, b in zip((self.h, self.q, self.P), o)]

    def odd_norm(self, o):
        return np.sqrt((self.wt * (self.mK * o[0] ** 2 + o[1] ** 2 / self.hs * self.m)).sum((0, 1)))

    def seed_odd(self, a, wave=None):
        xi = np.clip(self.x / self.xe[-1], -1, 1)
        self.h = self.h + a * np.sin(0.5 * np.pi * xi) / self.K
        self.q = self.q + 0.3 * a * np.cos(0.5 * np.pi * xi)


def speed_map(d, state=None):
    """|u| at all points, and interpolated to a finer set of points inside the elements"""
    return np.abs(d.q / d.h)


def run_slot(rows, tend=38.864, reads=(38.864,), every=4, log=False, keep=False, **kw):
    """rows from rest through the clock window; returns phasors at 1 f0 of the two ends (left, right) for every read end, largest speed (value, place nm, time) and lowest density"""
    d = DG(rows, **kw)
    n = int(round(max(reads) / d.dt)) + 1
    ys, ts = [], []
    um, ux, ut, hm = np.zeros(d.B), np.zeros(d.B), np.zeros(d.B), np.full(d.B, 9.0)
    tic = time.time()
    while d.n <= n:
        l, r = d.y_ends()
        ts.append(d.t), ys.append((l, r) + ((d.Uw[0].copy(), d.Uw[1].copy()) if d.loads else ()))
        if d.n % every == 0:
            a = np.abs(d.q / d.h).reshape(-1, d.B)
            i = a.argmax(0)
            v = a[i, np.arange(d.B)]
            up = v > um
            um, ux, ut = np.where(up, v, um), np.where(up, d.x.reshape(-1, d.B)[i, np.arange(d.B)] * LU, ux), np.where(up, d.t, ut)
            hm = np.minimum(hm, d.h.min((0, 1)))
        if d.n % 16 == 0:
            d.check()
        d.step1()
    ts, ys = np.array(ts), np.array(ys)                                        # [time, quantity, rows]
    Z = {}
    for te in reads:
        Z[te] = np.stack([phasor(ts, ys[:, k], te, d.f0) for k in range(ys.shape[1])])
    return dict(Z=Z, umax=um, ux=ux, ut=ut, hmin=hm, dead=d.dead, d=d, seconds=time.time() - tic, **(dict(ts=ts, ys=ys) if keep else {}))


def phasor(ts, y, tend, f0=F0, harm=1):
    """y = Im(Z exp(i w t)) over the carrier period that ends at tend (trapezoidal rule on interpolated end points)"""
    T = 1 / f0
    n = 1200
    tt = tend - T + (np.arange(n) + 0.5) * T / n
    e = np.exp(-2j * math.pi * harm * f0 * tt)
    i = np.clip(np.searchsorted(ts, tt) - 1, 0, len(ts) - 2)
    f = ((tt - ts[i]) / (ts[i + 1] - ts[i]))[:, None]
    yy = y[i] * (1 - f) + y[i + 1] * f
    return 2j * (yy * e[:, None]).mean(0)


def rates_by_iteration(rows, nper=20, last=5, amp=1e-5, log=False, every=4, **kw):
    """growth of a small odd wave on the even pumped state of a mirrored cell: the odd part of the state is scaled back to the size amp after every carrier period.  ln growth per period, largest speed"""
    d = DG(rows, **kw)
    d.seed_odd(amp)
    g, um, hm = [], [], []
    o, e = d.odd_part()
    n0 = d.odd_norm(o)
    a0 = n0.copy()
    for per in range(nper):
        u, h_ = np.zeros(d.B), np.full(d.B, 9.0)
        for i in range(d.npp):
            if i % every == 0:
                u, h_ = np.maximum(u, np.abs(d.q / d.h).max((0, 1))), np.minimum(h_, d.h.min((0, 1)))
            d.step1()
            if i % 16 == 0:
                d.check()
        o, e = d.odd_part()
        n1 = d.odd_norm(o)
        g.append(np.log(n1 / a0))
        um.append(u), hm.append(h_)
        d.h, d.q, d.P = [b + a * (a0 / np.maximum(n1, 1e-300)) for a, b in zip(o, e)]
        if log:
            print("   period %d: %s  speed %s" % (per + 1, np.round(g[-1], 4), np.round(u, 4)), flush=True)
    g, um, hm = np.array(g), np.array(um), np.array(hm)
    dead = ~np.isnan(d.dead)
    rate = np.where(dead, np.nan, g[-last:].mean(0))
    return dict(rate=rate, spread=np.ptp(g[-last:], 0), speed=um[-1], speed_run=um.max(0), hmin=hm[-1], dead=dead, g=g, d=d)


def response(Z0, Z90, v):
    """largest and smallest singular value of the 2 x 2 response to the two quadratures of the input"""
    M = np.array([[Z0.real, Z90.real], [Z0.imag, Z90.imag]]) / v
    if not np.isfinite(M).all():
        return np.array([np.nan, np.nan])
    return np.linalg.svd(M, compute_uv=False)


def floquet(rows, nset=14, nkry=8, amp=1e-5, every=4, periods_per_map=1.0, log=False, **kw):
    """Floquet multipliers of the odd wave over one carrier period: the pumped state settles for nset periods (with a small odd wave riding on it), then Arnoldi steps on the map
    'odd part now -> odd part one period later' (the odd part is replaced by the next orthogonal vector after every period; the even state goes on undisturbed).
    Returns for every row the multipliers mu sorted by size: rate = ln|mu| per period, turn = arg mu (degrees per period); drift = change of the even state from period to period (relative)."""
    d = DG(rows, **kw)
    d.seed_odd(amp)
    npm = int(round(d.npp * periods_per_map))
    um, hm = np.zeros(d.B), np.full(d.B, 9.0)
    prev, drift, ulist = None, [], []

    def advance():
        u, h_ = np.zeros(d.B), np.full(d.B, 9.0)
        for i in range(npm):
            if i % every == 0:
                u, h_ = np.maximum(u, np.abs(d.q / d.h).max((0, 1))), np.minimum(h_, d.h.min((0, 1)))
            d.step1()
            if i % 16 == 0:
                d.check()
        return u, h_

    ip = lambda a, b: (d.wt * (d.mK * a[0] * b[0] + a[1] * b[1] / d.hs * d.m + a[2] * b[2])).sum((0, 1))
    for per in range(nset):
        u, h_ = advance()
        o, e = d.odd_part()
        n1 = np.sqrt(ip(o, o))
        d.h, d.q, d.P = [b + a * (amp / np.maximum(n1, 1e-300)) for a, b in zip(o, e)]
        if prev is not None:
            drift.append(np.sqrt(ip([a - b for a, b in zip(e, prev)], [a - b for a, b in zip(e, prev)]) / np.maximum(ip([e[0] - d.hs, e[1], e[2]], [e[0] - d.hs, e[1], e[2]]), 1e-30)))
        prev = e
        ulist.append(u)
    o, e = d.odd_part()
    n1 = np.sqrt(ip(o, o))
    Q = [[a / np.maximum(n1, 1e-300) for a in o]]
    H = np.zeros((nkry + 1, nkry, d.B))
    d.h, d.q, d.P = [b + amp * a for a, b in zip(Q[0], e)]
    for j in range(nkry):
        u, h_ = advance()
        um, hm = np.maximum(um, u), np.minimum(hm, h_)
        o, e = d.odd_part()
        v = [a / amp for a in o]
        for _ in range(2):
            for i in range(j + 1):
                c = ip(Q[i], v)
                H[i, j] += c
                v = [a - c * b for a, b in zip(v, Q[i])]
        n1 = np.sqrt(ip(v, v))
        H[j + 1, j] = n1
        Q.append([a / np.maximum(n1, 1e-300) for a in v])
        d.h, d.q, d.P = [b + amp * a for a, b in zip(Q[-1], e)]
        ulist.append(u)
    out = []
    dead = ~np.isnan(d.dead)
    for b in range(d.B):
        if dead[b]:
            out.append(dict(rate=float("nan"), turn=float("nan"), dead=True, dead_t=float(d.dead[b]), speed=float(np.max([v[b] for v in ulist])), hmin=float(hm[b]), drift=float("nan"), all=[], resid=float("nan")))
            continue
        w, S = np.linalg.eig(H[:nkry, :nkry, b])
        k = np.argsort(-np.abs(w))
        res = np.abs(H[nkry, nkry - 1, b] * S[-1, k[0]]) / max(abs(w[k[0]]), 1e-300)
        out.append(dict(rate=float(np.log(abs(w[k[0]])) / periods_per_map), turn=float(np.degrees(np.angle(w[k[0]]))), dead=False, speed=float(um[b]), speed_run=float(np.max([v[b] for v in ulist])), hmin=float(hm[b]),
                        drift=float(drift[-1][b]) if drift else 0.0, resid=float(res), all=[(float(np.log(max(abs(w[i]), 1e-300)) / periods_per_map), float(np.degrees(np.angle(w[i])))) for i in k[:4]]))
        if log:
            print("   row %d: rate %.4f turn %.1f residual %.1e | next %s | speed %.4f lowest density %.3f drift %.1e" % (b, out[-1]["rate"], out[-1]["turn"], res, out[-1]["all"][1:3], out[-1]["speed"], out[-1]["hmin"], out[-1]["drift"]), flush=True)
    return out, d
