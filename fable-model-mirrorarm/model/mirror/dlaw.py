# -*- coding: utf-8 -*-
"""C4 (G4 of the plan): Part VI's quarter cell with a drift, linear, under the model's law and under graphene's own drift law (lane C, own program, 23 December 2026).

MODEL'S LAW ('gal', Part VI, A.1):
    q_t + (q^2/h - P)_x + (h/m) [m K (h - h_ref)]_x = - (q - h J/h_s)/tau,                    m = sqrt(h_s) fixed
GRAPHENE'S LAW ('dirac').  Fluid of massless carriers at zero temperature: the filled region of momentum space with a drift u is the ellipse  eps(phi) = mu/(1 - b cos phi), b = u/vF.  Its integrals:
    density            h  ~ mu^2/(1 - b^2)^(3/2)
    momentum per carrier     p = m(h) u G(b),            m(h) = sqrt(h),   G = (1 - b^2)^(-1/4)                  (units: m = 1 at h = 1, where m vF^2 is the Fermi energy)
    energy per carrier       H = m(h) vF^2 G(b)                                                                  (then  h p_t + ... is  p_t + H_x = forces: the flow carries no vortices in one dimension)
    p_t + [ m(h) vF^2 G(b) - m(h_s) vF^2 + Es (h - h_s) - m K (swing) ]_x = - friction + (m_s/h) P_x
  Es = m_s K - m_s vF^2/(2 h_s): the part of the stiffness that does not come from the carriers' own pressure; so the wave without drift is the model's.
  friction 'p':  (p - p_s)/tau      one rate for the momentum;  p_s, u_s of the drift J at the density h_s (the field that holds the drift)
  friction 'v':  m_s (u - u_s)/tau  the form of the model and of arXiv:2106.01296, Eq. (17)
Both laws: h_t + q_x = 0;  tau_ee P_t + P = nu0 h u_x.
Expansion for a slow drift:  graphene  q_t + u q_x + (second order) + s^2 h_x,   model  q_t + 2 u q_x - u^2 h_x + s^2 h_x:  the drift moves the waves by u/2 in place of u.

Ends (J > 0, fluid flows in at x = 0): h' = a w - Zs q'/(m K) and P' = 0 at x = 0;  q' = 0 at x = L.  Output y = h'(L) - a w(L).
Method: the rest state (h_b, P_b) and the two columns (free wave, clock) are integrated from x = 0 to L with Runge-Kutta 4; the third wave (slow, carried by the flow) dies within a few nm downstream, so this direction is stable."""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from par import *            # noqa

VFM = 1.0e6 / SU                                                        # Fermi velocity in model units, 0.42896


def G0(b):
    return (1 - b * b) ** -0.25


class Drift:
    def __init__(self, law, J, sig=0.0, fric="p", lengths=MAIN, dx=0.0004, clock="P", uniform=None):
        """uniform: dict(L, K) = a uniform channel at density 1 (tests);  clock 'P': the same swing everywhere, 'V': one voltage"""
        self.law, self.J, self.sig, self.fric, self.clock, self.uni = law, J, sig, fric, clock, uniform
        if uniform:
            e = [0.0, uniform["L"]]
            ks = [None]
        else:
            a, g, o = [v / LU for v in lengths]
            e, ks = [0.0, a, a + g, a + g + o], [G_S, G_G, G_S]
        self.b0 = e[1]
        self.pc = []
        for lo, hi, gk in zip(e[:-1], e[1:], ks):
            n = max(4, int(math.ceil((hi - lo) / dx)))
            self.pc.append((lo, hi, gk, n))
        self.base()

    # ---- coefficients that do not depend on the state
    def stat(self, x, gk):
        if self.uni:
            K = self.uni["K"]
            return 1.0, 0.0, 1.0, 0.0, K, 0.0, 1.0, 0.0
        t = math.tanh((x - self.b0) / WE)
        hs = 1 + self.sig * 0.5 * (1 - t)
        dhs = -self.sig * 0.5 * (1 - t * t) / WE
        m = math.sqrt(hs)
        K = float(K_of(hs, gk))
        e = 1e-5
        dK = float(K_of(hs * (1 + e), gk) - K_of(hs * (1 - e), gk)) / (2 * e * hs) * dhs
        mK, dmK = m * K, dhs / (2 * m) * K + m * dK
        if self.clock == "V":
            v = MK1 * (4 / 3 if gk is G_G else 1.0)
            return hs, dhs, m, dhs / (2 * m), mK, dmK, v, 0.0                    # v = m K w, constant within a stretch
        return hs, dhs, m, dhs / (2 * m), mK, dmK, mK, dmK

    def rest_rhs(self, x, gk, h, P):
        hs, dhs, m, dm, mK, dmK, _, _ = self.stat(x, gk)
        J = self.J
        dh = -P * h / (NU0 * J)
        u = J / h
        if self.law == "gal":
            dP = -J * J * dh / h ** 2 + (h / m) * (dmK * (h - hs) + mK * (dh - dhs)) + J * (1 - h / hs) / TAU
        else:
            du = -J * dh / h ** 2
            b = u / VFM
            G = G0(b)
            Gu = 0.5 * b / (1 - b * b) * G / VFM
            Es, dEs = mK - m * VFM ** 2 / (2 * hs), dmK - VFM ** 2 * (dm / (2 * hs) - m * dhs / (2 * hs ** 2))
            r = math.sqrt(h)
            dH = VFM ** 2 * (G * dh / (2 * r) + r * Gu * du - dm) + dEs * (h - hs) + Es * (dh - dhs)
            us = J / hs
            f = (r * u * G - m * us * G0(us / VFM)) / TAU if self.fric == "p" else m * (u - us) / TAU
            dP = (h / m) * (dH + f)
        return dh, dP

    def base(self):
        """rest state on the points and middles of the grid"""
        self.tab = []
        h, P = self.stat(0.0, self.pc[0][2])[0], 0.0
        prev = None
        for lo, hi, gk, n in self.pc:
            d = (hi - lo) / n
            if prev is not None:                                              # m K jumps: h stays, P jumps
                a, b = self.stat(lo, prev), self.stat(lo, gk)
                P = P + (h / a[2]) * (b[4] - a[4]) * (h - a[0])
            X, H, PP = [lo], [h], [P]
            for k in range(2 * n):                                           # half steps, so that the middles are there too
                x, e = lo + k * d / 2, d / 2
                a1 = self.rest_rhs(x, gk, h, P)
                a2 = self.rest_rhs(x + e / 2, gk, h + e / 2 * a1[0], P + e / 2 * a1[1])
                a3 = self.rest_rhs(x + e / 2, gk, h + e / 2 * a2[0], P + e / 2 * a2[1])
                a4 = self.rest_rhs(x + e, gk, h + e * a3[0], P + e * a3[1])
                h += e / 6 * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0])
                P += e / 6 * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1])
                X.append(x + e); H.append(h); PP.append(P)
            self.tab.append((np.array(X), np.array(H), np.array(PP), gk, d, n))
            prev = gk
        self.coefs = [[self.coef(x, gk, h, P) for x, h, P in zip(X, H, PP)] for X, H, PP, gk, d, n in self.tab]
        self.umax = max(float((self.J / t[1]).max()) for t in self.tab)

    def coef(self, x, gk, h, P):
        hs, dhs, m, dm, mK, dmK, v, dv = self.stat(x, gk)
        J = self.J
        dh, dP = self.rest_rhs(x, gk, h, P)
        u, du = J / h, -J * dh / h ** 2
        c = dict(hs=hs, m=m, mK=mK, v=v, dv=dv, h=h, dh=dh, u=u, du=du, P=P, dP=dP, dmK=dmK)
        if self.law == "gal":
            c["phix"] = (dmK * (h - hs) + mK * (dh - dhs)) / m
        else:
            b = u / VFM
            G = G0(b)
            r = 0.5 * b / (1 - b * b)
            rb = 0.5 * (1 + b * b) / (1 - b * b) ** 2
            Gu, Guu = r * G / VFM, (rb + r * r) * G / VFM ** 2
            w2 = VFM ** 2
            q = math.sqrt(h)
            Es, dEs = mK - m * w2 / (2 * hs), dmK - w2 * (dm / (2 * hs) - m * dhs / (2 * hs ** 2))
            c.update(ph=u * G / (2 * q), pu=q * (G + u * Gu), c1=w2 * G / (2 * q) + Es, c2=w2 * q * Gu, Es=Es,
                     dc1=-w2 * G / (4 * h ** 1.5) * dh + w2 * Gu / (2 * q) * du + dEs, dc2=w2 * Gu / (2 * q) * dh + w2 * q * Guu * du)
        return c

    def rhs(self, c, s, q, u1, P1, a):
        h, u = c["h"], c["u"]
        h1 = (q - h * u1) / u
        dq = -s * h1
        du1 = (P1 * (1 + s * TEE) / NU0 - h1 * c["du"]) / h
        dh1 = (dq - c["dh"] * u1 - h * du1 - c["du"] * h1) / u
        m = c["m"]
        if self.law == "gal":
            dP = (s + 1 / TAU) * q - h1 * self.J / c["hs"] / TAU + 2 * u * dq + 2 * c["du"] * q - u * u * dh1 - 2 * u * c["du"] * h1 \
                + (h / m) * (c["dmK"] * h1 + c["mK"] * dh1 - c["dv"] * a) + h1 * c["phix"]
        else:
            p1 = c["ph"] * h1 + c["pu"] * u1
            f1 = p1 / TAU if self.fric == "p" else m * u1 / TAU
            dH = c["dc1"] * h1 + c["c1"] * dh1 + c["dc2"] * u1 + c["c2"] * du1 - c["dv"] * a
            dP = (h / m) * (s * p1 + dH + f1) + h1 / h * c["dP"]
        return dq, du1, dP

    def shoot(self, s, Zs=0.0):
        s = np.atleast_1d(np.asarray(s, complex))
        o, z = np.ones_like(s), np.zeros_like(s)
        c = self.coefs[0][0]
        a = np.array([[0.0], [1.0]])
        q = np.array([o, z])
        w0 = c["v"] / c["mK"]
        h1 = np.array([-Zs / c["mK"] * o, w0 * o])
        u1 = (q - c["u"] * h1) / c["h"]
        P1 = np.array([z, z])
        prev = None
        for cs, (X, H, PP, gk, d, n) in zip(self.coefs, self.tab):
            c = cs[0]
            if prev is not None:
                h1 = (q - c["h"] * u1) / c["u"]
                P1 = P1 + (c["h"] / c["m"]) * ((c["mK"] - prev["mK"]) * h1 - (c["v"] - prev["v"]) * a) + (h1 / c["m"]) * (c["mK"] - prev["mK"]) * (c["h"] - c["hs"])
            for k in range(n):
                c0, cm, c1 = cs[2 * k], cs[2 * k + 1], cs[2 * k + 2]
                a1 = self.rhs(c0, s, q, u1, P1, a)
                a2 = self.rhs(cm, s, q + d / 2 * a1[0], u1 + d / 2 * a1[1], P1 + d / 2 * a1[2], a)
                a3 = self.rhs(cm, s, q + d / 2 * a2[0], u1 + d / 2 * a2[1], P1 + d / 2 * a2[2], a)
                a4 = self.rhs(c1, s, q + d * a3[0], u1 + d * a3[1], P1 + d * a3[2], a)
                q = q + d / 6 * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0])
                u1 = u1 + d / 6 * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1])
                P1 = P1 + d / 6 * (a1[2] + 2 * a2[2] + 2 * a3[2] + a4[2])
            prev = cs[-1]
        h1 = (q - prev["h"] * u1) / prev["u"]
        return q, h1, prev["v"] / prev["mK"]

    def answer(self, s, Zs=0.0):
        """h' - h_ref' at x = L per unit clock"""
        q, h1, wL = self.shoot(s, Zs)
        return h1[1] - q[1] / q[0] * h1[0] - wL

    def mode(self, Zs=0.0, s0=None, tol=1e-9):
        """free wave next to s0: q'(L) of the free column is zero"""
        f = lambda s: complex(self.shoot(s, Zs)[0][0][0])
        a = complex(-0.05, W0) if s0 is None else s0
        b = a * (1 + 1e-4)
        fa, fb = f(a), f(b)
        for _ in range(60):
            c = b - fb * (b - a) / (fb - fa)
            if abs(c - b) > 0.3:
                c = b + 0.3 * (c - b) / abs(c - b)
            a, fa, b = b, fb, c
            if abs(b - a) < tol * abs(b):
                break
            fb = f(b)
        return b


def threshold(law, sig=0.0, fric="p", Zs=0.0, J0=0.1, uniform=None, lo=0.02, hi=0.6, dx=0.0004, **kw):
    """drift current at which the fundamental wave neither grows nor dies; None if there is none below a rest speed of 0.98 vF"""
    s, hist = None, []

    def g(J):
        nonlocal s
        c = Drift(law, J, sig, fric, dx=dx, uniform=uniform, **kw)
        s = c.mode(Zs, s)
        hist.append((J, s.real, s.imag / (2 * math.pi * F0), c.umax / VFM))
        return s.real
    # walk up in the drift, then bisect by secant
    J, step = J0, 0.02
    ga = g(J)
    top = 0.97 * VFM * (1 + min(sig, 0.0))
    if ga > 0:
        while ga > 0 and J > 0.03:
            J -= step
            ga = g(J)
        a, b = J, J + step
    else:
        b = J
        gb = ga
        while gb < 0:
            a, b = b, b + step
            if b >= top:
                return None, hist
            gb = g(b)
    ga, gb = g(a), g(b)
    for _ in range(40):
        c = b - gb * (b - a) / (gb - ga)
        a, ga, b = b, gb, c
        gb = g(b)
        if abs(gb) < 1e-8:
            break
    return b, hist
