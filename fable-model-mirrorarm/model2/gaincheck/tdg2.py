# -*- coding: utf-8 -*-
"""Checker's first program of round 2: the cell in time by a discontinuous Galerkin method (spectral elements), both laws.
Taken over from my tdg.py of round 1; law G, the 10-nm edge of the stiffness and the side contact of PLAN2 1.2 were put in by me from the plan.  No line from lane D's programs or from dtime.py.

State: density h, second field v (law M: flow q;  law G: momentum per carrier p), viscous stress P.  In an element all three are polynomials of degree p (Gauss-Lobatto-Legendre points, collocation).
Elements are joined by a two-sided flux: half of the jump of the equations' own fluxes along the straight path between the two states plus / minus half of  s x (jump of the state), s = largest speed of the waves.
No other smoothing.  Time: Runge-Kutta 4.
Ends:
   wall         mirror image, u -> 2 J/h - u
   held density the end state is found from the waves: what leaves the sheet is taken from the inside, what enters is set by the conditions (density, and stress 0 while fluid enters).
                While fluid leaves:  'density' sets the density only;  'both' and 'pressure' set the force  F(h) - P = F(h0)  with F = integral of (h/m) d(potential at rest).
Row keys: see model2.coefficients;  further keys:
   geom 'mirror' (-L..L, walls at both ends) | 'quarter' (0..L, held at x = 0, q = J at x = L)
   dr = [(gate, harmonic, amplitude, phase in degrees, envelope name)]        voltage = amplitude x envelope(t) x sin(harmonic w0 t + phase)
   src = 'both' | 'density' | 'pressure', R (ohm um), J                       quarter cell, source end
   mid = None | dict(R, head=(a, b), stress='both'|'density')                 mirrored cell: node at x = 0 tied to the lead through R (both halves together)
   load = dict(X, R, stress)                                                  mirrored cell: at each end a wire with the capacitance X (model units) behind R ohm um; whole head kept
   gc, lc, kappa, mom = 'new' | 'plan'                                        side contact around x = 0: PLAN2 1.2 (default) or round 1's (leaving fluid leaves its momentum)
   tau, nu0"""
import math
import time

import numpy as np

from model2 import *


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
    s = np.linspace(0, 1, n + 1)
    return s - a / (2 * math.pi) * np.sin(2 * math.pi * s)


def graded1(n, a):
    s = np.linspace(0, 1, n + 1)
    return s + a / math.pi * np.sin(math.pi * s) * 1.0 if a else s


def geometric(n, q, cap, ends):
    k = np.arange(n)
    k = {0: k, 1: k[::-1], 2: np.minimum(k, k[::-1])}[ends]
    s = np.minimum(float(q) ** k, cap)
    return np.concatenate([[0.0], np.cumsum(s)]) / s.sum()


class DG:
    def __init__(self, rows, ne=(6, 4, 3), p=5, cfl=1.0, grade=0.6, sdiss=1.0, envs=None, f0=F0, law=None):
        """ne: elements in the three stretches of a half cell"""
        self.rows, self.p, self.B = rows, p, len(rows)
        self.law = law or rows[0].get("law", "G")
        assert all(r.get("law", self.law) == self.law for r in rows)
        self.geom = rows[0].get("geom", "mirror")
        assert all(r.get("geom", "mirror") == self.geom for r in rows)
        self.z, self.w, self.D = gll(p)
        B = self.B
        xe, side = [], None
        for r in rows:
            l1, l2, l3 = [v / LU for v in r["len"]]
            if isinstance(grade, tuple):
                s1, s2, s3 = geometric(ne[0], *grade[1:], 1), geometric(ne[1], *grade[1:], 2), geometric(ne[2], *grade[1:], 0)
            else:
                s1, s2, s3 = (graded1(ne[0], grade * 0.9) if self.geom == "mirror" and not r.get("mid") else graded(ne[0], grade)), graded(ne[1], grade), graded(ne[2], grade)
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
        cs = []
        for b, r in enumerate(rows):
            r = dict(r, gates=sorted({d[0] for d in r.get("dr", [])}))
            cs.append(coefficients(r, x[:, :, b], sides[:, :, b]))
        self.hs, self.m, self.K = [np.stack([c[i] for c in cs], 2) for i in range(3)]
        self.mK, self.im = self.m * self.K, 1 / self.m
        self.Es = self.mK - VF_ ** 2 / (2 * self.m)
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
        us = self.J[None, None] / self.hs
        self.vs = None                                                        # the rest value of the second field that friction pulls to
        if self.J.any():
            self.vs = self.m * us * (1 - (us / VF_) ** 2) ** -0.25 if self.law == "G" else us    # law M: h x this
        gc, lc = col("gc", 0.0), np.maximum(col("lc", 0.0), 1e-6) / LU
        self.G = None
        if gc.any():
            pr = step(x + lc / 2) - step(x - lc / 2)
            self.G = gc * pr / (self.wt * pr).sum((0, 1))
            self.new = np.array([r.get("mom", "new") == "new" for r in rows])[None, None]
            kap = np.array([float(r.get("kappa", 0.45)) if r.get("mom", "new") == "new" else 0.0 for r in rows])[None, None]
            self.it = self.it + kap * self.G * VF_ ** 2 / (2 * self.m)            # exchange of electrons under the contact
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
        q0 = np.broadcast_to(self.J, self.hs.shape).copy()
        self.h, self.P = self.hs.copy(), np.zeros_like(self.hs)
        self.v = p_of(self.hs, q0 / self.hs) if self.law == "G" else q0
        self.dead = np.full(B, np.nan)
        self.noise = None

    # ------------------------------------------------------------------ the law
    def speed(self, h=None, v=None):
        h, v = self.h if h is None else h, self.v if v is None else v
        return lawG(h, v)[0] if self.law == "G" else v / h

    def flow(self):
        return self.h * self.speed()

    # ------------------------------------------------------------------ voltages
    def V(self, t):
        s = 0.0
        for k, q, env, v in self.ch:
            a = self.envs[env](t)
            if a:
                s = s + v * (a * (math.sin(k * self.w0 * t) if q == "s" else math.cos(k * self.w0 * t)))
        return s

    # ------------------------------------------------------------------ one-sided states at the ends;  y = (h, u, P) with u > 0 into the sheet;  c = (m, K, hs) of the end
    def _waves(self, y, c):
        """speeds of the fast wave that enters and of the slow wave, and their stress parts per density"""
        h, u, P = y
        m, K, hs = c
        nup = self.nup[0, 0]
        a, c2, n = wave_numbers(self.law, h, u, m, K, nup)
        C = c2 + n
        lp, l3 = a + np.sqrt(C), n * u / (C - a * a)
        for _ in range(3):
            lp = lp - (lp * ((lp - a) ** 2 - C) + n * u) / ((lp - a) ** 2 - C + 2 * lp * (lp - a))
            l3 = l3 - (l3 * ((l3 - a) ** 2 - C) + n * u) / ((l3 - a) ** 2 - C + 2 * l3 * (l3 - a))
        return lp, l3, -nup * (lp - u) / lp, nup / n * (c2 - (l3 - a) ** 2)

    def _force(self, h, c):
        """F(h) = integral of (h/m) d(potential of the fluid at rest), and dF/dh"""
        m, K, hs = c
        if self.law == "M":
            return 0.5 * K * h * h, K * h
        E_ = m * K - VF_ ** 2 / (2 * m)
        r = np.sqrt(h)
        return (VF_ ** 2 * h * r / 3 + 0.5 * E_ * h * h) / m, (0.5 * VF_ ** 2 * r + E_ * h) / m

    def _star(self, y, c, form, h0, w):
        """end state for the wanted density h0: returns q*, h*, P*, dq*/dh0.  form 0 both, 1 density, 2 pressure"""
        h, u, P = y
        lp, l3, pp, p3 = w
        enter = u > 0
        d = h0 - h
        A = np.where(enter, (d * p3 + P) / (p3 - pp), d)                       # strength of the fast wave
        dA = np.where(enter, p3 / (p3 - pp), 1.0)
        f = (~enter) & (form != 1)
        if f.any():
            F0_, dF0 = self._force(h0, c)
            a = A
            for _ in range(3):
                Fa, dFa = self._force(h + a, c)
                a = a - (Fa - F0_ - P - a * pp) / (dFa - pp)
            A = np.where(f, a, A)
            dA = np.where(f, dF0 / (self._force(h + A, c)[1] - pp), dA)
        b = np.where(enter, d - A, 0.0)
        db = np.where(enter, 1 - dA, 0.0)
        return h * u + A * lp + b * l3, h + A + b, np.where(enter, 0.0, P + A * pp), dA * lp + db * l3

    def _head(self, h0, u, c):
        """potential of the lead that keeps the whole head: B at the density h0 and the speed u, without the voltages; and its derivatives with respect to h0 and u"""
        m, K, hs = c
        if self.law == "M":
            return m * K * (h0 - hs) + 0.5 * m * u * u, m * K, m * u
        b2 = np.minimum((u / VF_) ** 2, 0.98)
        G = (1 - b2) ** -0.25
        r, E_ = np.sqrt(h0), m * K - VF_ ** 2 / (2 * m)
        return VF_ ** 2 * (r * G - m) + E_ * (h0 - hs), VF_ ** 2 * G / (2 * r) + E_, 0.5 * r * u * G ** 5

    def end_load(self, y, c, form, U, z, key=None):
        """end of the sheet on a wire at the potential U (voltages of the gates included) behind the resistance z: B(h0, u*) = U - z q*
        key: which end; the last answer is then the start of the next search (two steps of Newton are enough, the change per time step is small)"""
        m, K, hs = c
        w = self._waves(y, c)
        old = self.__dict__.setdefault("_h0", {}).get(key) if key is not None else None
        if old is not None and np.isfinite(old).all():
            h0, nit = old, 2
        else:
            h0 = np.maximum(hs + U / (m * K), 0.05)
            h0, nit = 0.5 * (h0 + y[0]), 8
        for _ in range(nit):
            qs, h1, Ps, dq = self._star(y, c, form, h0, w)
            H, Hh, Hu = self._head(h0, qs / h0, c)
            f = H + z * qs - U
            h0 = np.maximum(h0 - f / (Hh + z * dq + Hu * (dq / h0 - qs / h0 ** 2)), 0.02)
        if key is not None:
            self._h0[key] = h0
        return self._star(y, c, form, h0, w)[:3]

    def end_state(self, y, c, form, H, z, J0):
        """density kept behind a resistance:  h0 = H - z (q* - J0)   (z = R / (169.75 m K))"""
        w = self._waves(y, c)
        h0 = H + 0.0 * y[0]
        for _ in range(4 if np.any(z) else 1):
            qs, hs, Ps, dq = self._star(y, c, form, h0, w)
            h0 = h0 - (h0 - H + z * (qs - J0)) / (1 + z * dq)
        return self._star(y, c, form, h0, w)[:3]

    def node_state(self, yr, yl, c, form, H, z, a, b):
        """two sheets that meet at one node;  density kept (a = b = 0):  h0 = H - z (q*r + q*l);  a, b: share of the whole head kept while fluid enters / leaves"""
        wr, wl = self._waves(yr, c), self._waves(yl, c)
        x, y = H + 0.0 * yr[0], H + 0.0 * yr[0]
        m, K, hs = c
        old = self.__dict__.get("_node")
        if old is not None and np.isfinite(old[0]).all() and np.isfinite(old[1]).all():
            (x, y), nit = old, 2                                                # start from the last answer: two steps of Newton
        else:
            nit = 8
        for _ in range(nit if (np.any(z) or np.any(a) or np.any(b)) else 1):
            qr, _, _, dr = self._star(yr, c, form, x, wr)
            ql, _, _, dl = self._star(yl, c, form, y, wl)
            g, j = [], []
            for h0, q_, d_ in ((x, qr, dr), (y, ql, dl)):
                k = np.where(q_ > 0, a, b)
                Hd, Hh, Hu = self._head(h0, q_ / h0, c)
                Hs = self._head(h0, 0.0 * h0, c)[0]
                e = k * (Hd - Hs) / (m * K)
                de = k * (Hu * (d_ / h0 - q_ / h0 ** 2)) / (m * K)
                g.append(h0 - H + z * (qr + ql) + e), j.append(1 + de)
            j11, j12, j21, j22 = j[0] + z * dr, z * dl, z * dr, j[1] + z * dl
            det = j11 * j22 - j12 * j21
            x, y = x - (g[0] * j22 - g[1] * j12) / det, y - (g[1] * j11 - g[0] * j21) / det
        if np.any(z) or np.any(a) or np.any(b):
            self._node = (x, y)
        return self._star(yr, c, form, x, wr)[:3], self._star(yl, c, form, y, wl)[:3]

    def _push(self, y, c, st):
        """what the end state adds at the end point (to be subtracted, times the lift): density, second field (u > 0 into the sheet), stress"""
        h, u, P = y
        qs, hs_, Ps = st
        us = qs / hs_
        m, K, hr = c
        hm = 0.5 * (h + hs_)
        if self.law == "M":
            f = h * u * u - P - hs_ * us * us + Ps + K * hm * (h - hs_)
        else:
            us = np.clip(us, -0.98 * VF_, 0.98 * VF_)
            f = VF_ ** 2 * (np.sqrt(h) * (1 - (u / VF_) ** 2) ** -0.25 - np.sqrt(hs_) * (1 - (us / VF_) ** 2) ** -0.25) + (m * K - VF_ ** 2 / (2 * m)) * (h - hs_) - m / hm * (P - Ps)
        return h * u - hs_ * us, f, -self.nup[0, 0] * hm * (u - us)

    # ------------------------------------------------------------------ the equations
    def rates(self, h, v, P, t, Uw=None):
        D, rj, p, Ne, B = self.D, self.rj, self.p, self.Ne, self.B
        sh = h.shape
        dx = lambda a: (D @ a.reshape(p + 1, Ne * B)).reshape(sh) * rj
        Vt = self.V(t)
        if self.law == "M":
            phi = self.mK * (h - self.hs) - Vt
            u = v / h
            hm_ = h * self.im
            dh = -dx(v)
            dv = -dx(v * u - P) - hm_ * dx(phi) - v * self.it
            if self.vs is not None:
                dv += h * self.vs * self.it
            q = v
            mb = None
        else:
            u, Bk, Gk, r = lawG(h, v)
            phi = Bk - self.m * VF_ ** 2 + self.Es * (h - self.hs) - Vt          # B
            q = h * u
            mb = self.m / h
            dh = -dx(q)
            dv = -dx(phi) + mb * dx(P) - (v if self.vs is None else v - self.vs) * self.it
        dP = self.nup * h * dx(u) - P / TEE
        # the states on the two sides of every face; faces 0..Ne
        e = lambda a: (np.concatenate([a[:1, 0], a[-1]]), np.concatenate([a[0], a[-1:, -1]]))
        hL, hR = e(h)
        qL, qR = e(q)
        vL, vR = e(v)
        uL, uR = e(u)
        PL, PR = e(P)
        fL, fR = e(phi)
        KL, _ = e(self.K)
        mL, _ = e(self.m)
        Va = Vt if isinstance(Vt, np.ndarray) else None
        V0_, Ve_ = (Va[0, 0], Va[-1, -1]) if Va is not None else (0.0, 0.0)
        # walls: mirror image; held ends are treated below
        if self.law == "M":
            vR[-1] = 2 * self.J - v[-1, -1]
            if self.geom == "mirror":
                vL[0] = -v[0, 0]
            qR[-1], qL[0] = vR[-1], vL[0]
            uR[-1], uL[0] = vR[-1] / hR[-1], vL[0] / hL[0]
        else:
            uR[-1] = 2 * self.J / hR[-1] - u[-1, -1]
            vR[-1] = -v[-1, -1] if not self.J.any() else p_of(hR[-1], uR[-1])
            fR[-1] = phi[-1, -1] if not self.J.any() else lawG(hR[-1], vR[-1])[1] + (phi[-1, -1] - lawG(h[-1, -1], v[-1, -1])[1])
            qR[-1] = hR[-1] * uR[-1]
            if self.geom == "mirror":
                uL[0], vL[0], qL[0] = -u[0, 0], -v[0, 0], -q[0, 0]
        ends, dU = [], None                                                     # (point, element, sign, push)
        nv = self.fn[2] if self.noise is not None and self.fn[2] is not None else (0.0, 0.0)
        at = lambda i, e_: (self.m[i, e_], self.K[i, e_], self.hs[i, e_])
        if self.loads:
            st = []
            for i, e_, sg, V_, U_ in ((0, 0, 1.0, V0_, Uw[0] + nv[0]), (-1, -1, -1.0, Ve_, Uw[1] + nv[1])):
                y, c = (h[i, e_], sg * u[i, e_], P[i, e_]), at(i, e_)
                st.append(self.end_load(y, c, self.lform, V_ + U_, self.zl, key=i))
                ends.append((i, e_, sg, self._push(y, c, st[-1])))
            dU = np.stack([-st[0][0], -st[1][0]]) / self.X                      # the charge is kept exactly
        elif self.geom == "quarter":
            y, c = (h[0, 0], u[0, 0], P[0, 0]), at(0, 0)
            mk = c[0] * c[1]
            ends.append((0, 0, 1.0, self._push(y, c, self.end_state(y, c, self.src, c[2] + (V0_ + nv[0]) / mk, self.zs / mk, self.J))))
        if self.anymid:                                                        # the middle face: two one-sided ends
            k = Ne // 2
            c = at(0, k)
            r_, l_ = (h[0, k], u[0, k], P[0, k]), (h[-1, k - 1], -u[-1, k - 1], P[-1, k - 1])
            mk = c[0] * c[1]
            Vm = Va[0, k] if Va is not None else 0.0
            sr, sl = self.node_state(r_, l_, c, self.mform, c[2] + Vm / mk, self.zm / mk, self.ha, self.hb)
            ends.append((0, k, 1.0, self._push(r_, c, sr)))
            ends.append((-1, k - 1, -1.0, self._push(l_, c, sl)))
        # two-sided flux
        hm = 0.5 * (hL + hR)
        jh, jq, jv, jP, ju = hR - hL, qR - qL, vR - vL, PR - PL, uR - uL
        nu_ = self.nup[0]
        if self.law == "M":
            fq = (qR * uR - PR) - (qL * uL - PL) + hm / mL * (fR - fL)
            s = np.maximum(np.abs(uL), np.abs(uR)) + np.sqrt(KL * hm + nu_)
        else:
            fq = (fR - fL) - mL / hm * jP
            um = np.maximum(np.abs(uL), np.abs(uR))
            b2 = np.minimum((um / VF_) ** 2, 1.0)
            # largest speed: |a| + sqrt(c2 + n) <= u/(2-b^2) + sqrt(K_eff) with the rest values of the bracket (c2 falls with b)
            s = um / (2 - b2) + np.sqrt(0.5 * VF_ ** 2 + np.sqrt(hm) * (mL * KL - VF_ ** 2 / (2 * mL)) + nu_ * mL / np.sqrt(hm))
        s = self.sd * s
        fP = -nu_ * hm * ju
        a = [0.5 * (jq - s * jh), 0.5 * (jq + s * jh), 0.5 * (fq - s * jv), 0.5 * (fq + s * jv), 0.5 * (fP - s * jP), 0.5 * (fP + s * jP)]
        for i, e_, sg, push in ends:                                            # held faces: the end state instead of the two-sided flux
            f_, k = (e_ % Ne, 1) if i == 0 else (e_ % Ne + 1, 0)
            for j, val in enumerate((push[0], sg * push[1], push[2])):
                a[2 * j + k][f_] = val
        s0 = rj[0] / self.w[0]
        dh[-1] -= s0 * a[0][1:]
        dh[0] -= s0 * a[1][:-1]
        dv[-1] -= s0 * a[2][1:]
        dv[0] -= s0 * a[3][:-1]
        dP[-1] -= s0 * a[4][1:]
        dP[0] -= s0 * a[5][:-1]
        if self.G is not None:                                                  # side contact
            S = -self.G * phi
            dh += S
            if self.law == "M":
                dv += np.where(self.new & (S < 0), S * u, 0.0)
            else:
                dv -= np.where(S > 0, S, 0.0) * v / h
        if self.noise is not None:
            nq, nP, _, nS = self.fn
            dv += nq * (np.sqrt(h * self.im) if self.law == "M" else np.sqrt(mb))
            dP += nP * np.sqrt(h / self.m)
            if nS is not None:
                dh += nS
        return dh, dv, dP, dU

    def step1(self):
        dt, t = self.dt, self.t
        if self.noise is not None:
            self.fn = self.noise()
        y = (self.h, self.v, self.P)
        U = self.Uw if self.loads else None
        k = self.rates(*y, t, U)
        s = list(k)
        for f, w in ((0.5, 2.0), (0.5, 2.0), (1.0, 1.0)):
            y2 = [a + f * dt * b for a, b in zip(y, k[:3])]
            k = self.rates(*y2, t + f * dt, U + f * dt * k[3] if U is not None else None)
            s = [a + w * b if a is not None else None for a, b in zip(s, k)]
        self.h, self.v, self.P = [a + dt / 6 * b for a, b in zip(y, s[:3])]
        if U is not None:
            self.Uw = U + dt / 6 * s[3]
        self.n += 1
        self.t = self.n * dt

    # ------------------------------------------------------------------ readings
    def y_ends(self):
        """density minus what the gates ask for at the two ends (left, right)"""
        Vt = self.V(self.t)
        Va = Vt if isinstance(Vt, np.ndarray) else np.zeros((1, 1, self.B))
        r = self.h[-1, -1] - self.hs[-1, -1] - Va[-1, -1] / self.mK[-1, -1]
        l = self.h[0, 0] - self.hs[0, 0] - Va[0, 0] / self.mK[0, 0]
        return l, r

    def check(self):
        bad = ~(np.isfinite(self.h).all((0, 1)) & (self.h.min((0, 1)) > 1e-3) & (np.abs(self.v).max((0, 1)) < 4))
        new = bad & np.isnan(self.dead)
        if new.any():
            self.dead[new] = self.t
        if bad.any():
            for b in np.where(bad)[0]:
                self.h[:, :, b], self.v[:, :, b], self.P[:, :, b] = self.hs[:, :, b], 0.0, 0.0
                for _, _, _, v in self.ch:
                    v[:, :, b] = 0.0
                if self.loads:
                    self.Uw[:, b] = 0.0

    def odd_part(self):
        """odd wave of the state of a mirrored cell (h odd, flow even, P odd), and the rest"""
        o = [0.5 * (a - s * a[::-1, ::-1]) for a, s in ((self.h, 1), (self.v, -1), (self.P, 1))]
        return o, [a - b for a, b in zip((self.h, self.v, self.P), o)]

    def seed_odd(self, a):
        xi = np.clip(self.x / self.xe[-1], -1, 1)
        self.h = self.h + a * np.sin(0.5 * np.pi * xi) / self.K
        self.v = self.v + 0.3 * a * np.cos(0.5 * np.pi * xi)


def phasor(ts, y, tend, f0=F0, harm=1):
    """y = Im(Z exp(i w t)) over the carrier period that ends at tend (trapezoidal rule on interpolated points)"""
    T = 1 / f0
    n = 1200
    tt = tend - T + (np.arange(n) + 0.5) * T / n
    e = np.exp(-2j * math.pi * harm * f0 * tt)
    i = np.clip(np.searchsorted(ts, tt) - 1, 0, len(ts) - 2)
    f = ((tt - ts[i]) / (ts[i + 1] - ts[i]))[:, None]
    yy = y[i] * (1 - f) + y[i + 1] * f
    return 2j * (yy * e[:, None]).mean(0)


def run_slot(rows, tend=38.864, reads=(38.864,), every=2, keep=False, **kw):
    """rows from rest through the clock window; phasors at 1 f0 of the two ends (left, right; then the wires) for every read end, largest speed (value, place nm, time) and lowest density"""
    d = DG(rows, **kw)
    n = int(round(max(reads) / d.dt)) + 1
    ys, ts = [], []
    um, ux, ut, hm = np.zeros(d.B), np.zeros(d.B), np.zeros(d.B), np.full(d.B, 9.0)
    tic = time.time()
    while d.n <= n:
        l, r = d.y_ends()
        ts.append(d.t), ys.append((l, r) + ((d.Uw[0].copy(), d.Uw[1].copy()) if d.loads else ()))
        if d.n % every == 0:
            a = np.abs(d.speed()).reshape(-1, d.B)
            i = a.argmax(0)
            val = a[i, np.arange(d.B)]
            up = val > um
            um, ux, ut = np.where(up, val, um), np.where(up, d.x.reshape(-1, d.B)[i, np.arange(d.B)] * LU, ux), np.where(up, d.t, ut)
            hm = np.minimum(hm, d.h.min((0, 1)))
        if d.n % 16 == 0:
            d.check()
        d.step1()
    ts, ys = np.array(ts), np.array(ys)                                        # [time, quantity, rows]
    Z = {te: np.stack([phasor(ts, ys[:, k], te, d.f0) for k in range(ys.shape[1])]) for te in reads}
    return dict(Z=Z, umax=um, ux=ux, ut=ut, hmin=hm, dead=d.dead, d=d, seconds=time.time() - tic, **(dict(ts=ts, ys=ys) if keep else {}))


def response(Z0, Z90, v):
    """largest and smallest singular value of the 2 x 2 response to the two quadratures of the input"""
    M = np.array([[Z0.real, Z90.real], [Z0.imag, Z90.imag]]) / v
    if not np.isfinite(M).all():
        return np.array([np.nan, np.nan])
    return np.linalg.svd(M, compute_uv=False)


def floquet(rows, nset=14, nkry=8, amp=1e-5, every=4, log=False, periods_per_map=1.0, **kw):
    """Floquet multipliers of the odd wave over one carrier period: the pumped state settles for nset periods (with a small odd wave riding on it), then Arnoldi steps on the map
    'odd part now -> odd part one period later' (the odd part is replaced by the next orthogonal vector after every period; the even state goes on undisturbed).
    rate = ln|largest multiplier| per period (1 period = 1 ps), turn = its angle in degrees per period; drift = change of the even state from period to period (relative)."""
    d = DG(rows, **kw)
    d.seed_odd(amp)
    npm = int(round(d.npp * periods_per_map))
    um, hm = np.zeros(d.B), np.full(d.B, 9.0)
    prev, drift, ulist = None, [], []

    def advance():
        u, h_ = np.zeros(d.B), np.full(d.B, 9.0)
        for i in range(npm):
            if i % every == 0:
                u, h_ = np.maximum(u, np.abs(d.speed()).max((0, 1))), np.minimum(h_, d.h.min((0, 1)))
            d.step1()
            if i % 16 == 0:
                d.check()
        return u, h_
    iw = 1.0 if d.law == "M" else 1 / d.im ** 2 * 1.0                          # law G: flow = p h_s/m = p m
    wv = d.m / d.hs * iw                                                       # m q^2/h_s with q = p m (law G)
    ip = lambda a, b: (d.wt * (d.mK * a[0] * b[0] + wv * a[1] * b[1] + a[2] * b[2])).sum((0, 1))
    for per in range(nset):
        u, h_ = advance()
        o, e = d.odd_part()
        n1 = np.sqrt(ip(o, o))
        d.h, d.v, d.P = [b + a * (amp / np.maximum(n1, 1e-300)) for a, b in zip(o, e)]
        if prev is not None:
            de = [a - b for a, b in zip(e, prev)]
            dr = [e[0] - d.hs, e[1], e[2]]
            drift.append(np.sqrt(ip(de, de) / np.maximum(ip(dr, dr), 1e-30)))
        prev = e
        ulist.append(u)
    o, e = d.odd_part()
    n1 = np.sqrt(ip(o, o))
    Q = [[a / np.maximum(n1, 1e-300) for a in o]]
    H = np.zeros((nkry + 1, nkry, d.B))
    d.h, d.v, d.P = [b + amp * a for a, b in zip(Q[0], e)]
    for j in range(nkry):
        u, h_ = advance()
        um, hm = np.maximum(um, u), np.minimum(hm, h_)
        o, e = d.odd_part()
        vv = [a / amp for a in o]
        for _ in range(2):
            for i in range(j + 1):
                c = ip(Q[i], vv)
                H[i, j] += c
                vv = [a - c * b for a, b in zip(vv, Q[i])]
        n1 = np.sqrt(ip(vv, vv))
        H[j + 1, j] = n1
        Q.append([a / np.maximum(n1, 1e-300) for a in vv])
        d.h, d.v, d.P = [b + amp * a for a, b in zip(Q[-1], e)]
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
            print("   row %d: rate %.4f turn %.1f residual %.1e | next %s | speed %.4f (while switching on %.4f) lowest density %.3f drift %.1e" % (b, out[-1]["rate"], out[-1]["turn"], res, [(round(x, 3), round(y)) for x, y in out[-1]["all"][1:3]], out[-1]["speed"], out[-1]["speed_run"], out[-1]["hmin"], out[-1]["drift"]), flush=True)
    return out, d


# ------------------------------------------------------------------ the cells of the checks
RUN_B = dict(stack=(28, 6, 50), len=(339.50314133528735, 201.97824595939963, 57.79712706354892), lev={"T": 0.224178726536608}, form="V")
A_B = 0.3512137769964725
CELL_W = dict(stack=(51.22692208262582, 2.1779020149833768, 93.54516551237595), len=(248.43209759913537, 247.81560180308907, 50.03118302710334), lev={"T": 0.34622079484489776, "Si": -0.07304480076778486, "So": 0.2416019360395225}, form="V")
DR_W = (("Si", 2, 0.13199332356587892, -178.25915953240022), ("T", 2, 0.03142721857517777, -42.21596382570087), ("So", 2, 0.30582236309673444, -24.37328426220042))
BEST = dict(stack=(68.5, 5.4, 81.0), len=(287.8, 414.7, 20.3), lev={"T": -0.031}, form="V")                    # lane D's best closed cell (run 4)
DR_BEST = (("Si", 2, 0.283, 0.0), ("So", 2, 0.232, 274.0))
LOADED = dict(stack=(77.0, 7.9, 99.7), len=(179.5, 153.9, 94.3), lev={"T": 0.309}, form="V")                    # lane D's loaded cell (run 1)
DR_LOADED = (("Si", 2, 0.172, 0.0),)


def driven(cell, dr, s=1.0, env="cw", **kw):
    return dict(cell, **dict(dict(dr=[(e, k, a * s, ph, env) for e, k, a, ph in dr]), **kw))


def X_of(ds_nm, length_nm):
    """charge (units e n0 LU) that a gate of this length and distance takes per unit of potential"""
    return EPS0 * EPSZ / (ds_nm * 1e-9) * V0 / (E * 1e16) * length_nm / LU


def slot_gain(cells, v=0.002, reads=(38.864,), log=True, chunk=24, **kw):
    """output per input in one clock slot from rest;  cells: list of (name, row), rows with their pump inside the window ('win').  Input +v on SoR, -v on SoL at 1 THz, phases 0 and 90 degrees.
    closed cell: odd part of y at the ends;  with a load: odd part of the wires' potential x (1 - tS)/K_S(1), the shift that an S gate of the same stack would give at this potential"""
    out, rows = [], []
    for name, r in cells:
        for ph in (0.0, 90.0):
            rows.append(dict(r, dr=list(r.get("dr", [])) + [("SoR", 1, v, ph, "win"), ("SoL", 1, -v, ph, "win")]))
    for i in range(0, len(rows), chunk):
        o = run_slot(rows[i:i + chunk], reads=reads, **kw)
        for j in range(0, len(rows[i:i + chunk]), 2):
            name, r = cells[(i + j) // 2]
            res = dict(name=name, speed=float(max(o["umax"][j], o["umax"][j + 1])), place=float(o["ux"][j]), time=float(o["ut"][j]), hmin=float(min(o["hmin"][j], o["hmin"][j + 1])), dead=bool(~np.isnan(o["dead"][j]) or ~np.isnan(o["dead"][j + 1])), npp=o["d"].npp)
            for te in reads:
                Z = o["Z"][te]
                if r.get("load"):
                    gS, gG, tS, tG = stack(r["stack"])
                    odd = 0.5 * (Z[3] - Z[2]) * (1 - tS) / stiff(1.0, gS)
                    sh = 0.5 * (Z[1] - Z[0])
                    res["sheet_%g" % te] = [float(x) for x in response(sh[j], sh[j + 1], v)]
                else:
                    odd = 0.5 * (Z[1] - Z[0])
                res["gain_%g" % te] = [float(x) for x in response(odd[j], odd[j + 1], v)]
                res["Z_%g" % te] = [[float(odd[j].real / v), float(odd[j].imag / v)], [float(odd[j + 1].real / v), float(odd[j + 1].imag / v)]]
            out.append(res)
            if log:
                print("   %-46s gain %.3f / %.3f   largest speed %.4f at %.0f nm, t %.1f, lowest density %.3f %s" % (name, *res["gain_%g" % reads[0]], res["speed"], res["place"], res["time"], res["hmin"], "DEAD" if res["dead"] else ""), flush=True)
    return out, o["d"]
