# -*- coding: utf-8 -*-
"""Tests of dlaw.py (C4): a uniform channel with ideal ends (constant density at x = 0, constant current at x = L) against formulas (lane C).

Formulas (no viscosity):
  model's law     (w + i/tau - u k)(w - u k) = s^2 k^2                                      both laws: h' = 0 at x = 0, q' = 0 at x = L with q' = (w/k) h':   k2 exp(i k1 L) = k1 exp(i k2 L)
  graphene's law  p_h (w + i/tau) h' + p_u (w + i/tau) u' = k (c1 h' + c2 u'),   u' = (w/k - u) h'/h_s
  without friction, model's law:  growth = (s^2 - u^2)/(2 L s) ln[(s + u)/(s - u)]   (Dyakonov and Shur 1993),   frequency pi (s^2 - u^2)/(2 L s)
  without friction, graphene's law:  waves run at c1' = u/2-like and are found from the quadratic below:  growth = ln(-c2/c1 ...)  written out in the code
The program holds the viscosity; it is run with nu0/4, nu0/8, nu0/16 and carried to zero."""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dlaw
from par import *            # noqa

L0, K0 = (2 * MAIN[0] + MAIN[1]) / LU, MK1                              # length of Part VI's cell, stiffness of an S stretch at density 1


def speeds(law, u):
    """velocities of the two waves along and against the flow, no friction"""
    if law == "gal":
        s = math.sqrt(K0)
        return u + s, u - s
    b = u / dlaw.VFM
    G = dlaw.G0(b)
    Gu = 0.5 * b / (1 - b * b) * G / dlaw.VFM
    ph, pu = 0.5 * u * G, G + u * Gu
    Es = K0 - dlaw.VFM ** 2 / 2
    c1, c2 = dlaw.VFM ** 2 * G / 2 + Es, dlaw.VFM ** 2 * Gu
    # c (ph + pu (c - u)) = c1 + c2 (c - u)
    A, B, C = pu, ph - pu * u - c2, -(c1 - c2 * u)
    r = math.sqrt(B * B - 4 * A * C)
    return (-B + r) / (2 * A), (-B - r) / (2 * A)


def exact(law, u, tau, fric="p"):
    """root w of the end conditions with friction (no viscosity), s = -i w -> returns s"""
    b = u / dlaw.VFM
    if law == "gal":
        def ks(s):
            # (s + i u k)(s + 1/tau + i u k) + K k^2 = 0
            return np.roots([K0 - u * u, 1j * u * (2 * s + 1 / tau), s * (s + 1 / tau)])
    else:
        G = dlaw.G0(b)
        Gu = 0.5 * b / (1 - b * b) * G / dlaw.VFM
        ph, pu = 0.5 * u * G, G + u * Gu
        Es = K0 - dlaw.VFM ** 2 / 2
        c1, c2 = dlaw.VFM ** 2 * G / 2 + Es, dlaw.VFM ** 2 * Gu

        def ks(s):
            # u' = -(s + i u k) h'/(i k);   (s + g)(ph h + pu u') + i k (c1 h + c2 u') = 0, multiplied by i k;  for friction 'v' the 1/tau acts on u' alone
            gh, gu = (s + 1 / tau, s + 1 / tau) if fric == "p" else (s, s + 1 / (tau * pu))
            # i k ph gh - pu gu (s + i u k) - k^2 c1 - i k c2 (s + i u k)
            return np.roots([-c1 + c2 * u, 1j * (ph * gh - pu * gu * u - c2 * s), -pu * gu * s])

    def f(s):
        k1, k2 = ks(s)
        return (k2 * np.exp(1j * k1 * L0) - k1 * np.exp(1j * k2 * L0)) / (k1 - k2)
    cp, cm = speeds(law, u)
    w = math.pi / (L0 * (1 / cp - 1 / cm))
    a = complex(math.log(-cp / cm) * w / math.pi - 0.5 / tau, w)
    bb = a * (1 + 1e-3)
    fa, fb = f(a), f(bb)
    for _ in range(50):
        c = bb - fb * (bb - a) / (fb - fa)
        a, fa, bb = bb, fb, c
        if abs(bb - a) < 1e-13:
            break
        fb = f(bb)
    return bb


out = []
nu, tau = dlaw.NU0, dlaw.TAU
for law, fric in (("gal", "p"), ("dirac", "p"), ("dirac", "v")):
    for J in (0.05975, 0.12, 0.18):
        cp, cm = speeds(law, J)
        w = math.pi / (L0 * (1 / cp - 1 / cm))
        for tt in (1e9, tau):
            ref = exact(law, J, tt, fric)
            dlaw.TAU = tt
            v = []
            for k in (4, 8, 16):
                dlaw.NU0 = nu / k
                v.append(dlaw.Drift(law, J, fric=fric, dx=min(0.004, 2.0 * nu / k * J / K0), uniform=dict(L=L0, K=K0)).mode(0.0, ref))
            dlaw.NU0 = nu
            ext = (8 * v[2] - 6 * v[1] + v[0]) / 3
            # with the full viscosity, for the record
            dlaw.TAU = tau
            r = dict(law=law, friction=fric, J=J, tau=tt, program=[ext.real, ext.imag], formula=[ref.real, ref.imag], step_from_formula=abs(ext - ref))
            if tt > 1e8:
                r["growth without friction, closed form"] = math.log(-cp / cm) * w / math.pi
                r["frequency, closed form"] = w
            out.append(r)
            print("%-5s friction %s J %.5f %-12s program %+.6f %+.6fi   formula %+.6f %+.6fi   difference %.1e %s" % (law, fric, J, "no friction" if tt > 1e8 else "tau 3.4359", ext.real, ext.imag, ref.real, ref.imag, abs(ext - ref), (
                "closed form %+.6f %.6f" % (r["growth without friction, closed form"], w) if tt > 1e8 else "")), flush=True)
json.dump(out, open(__file__.replace(".py", ".json"), "w"), indent=1)
