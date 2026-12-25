# -*- coding: utf-8 -*-
"""P1/P2: what the thermal spread of the electron energies adds at 353 K, and what hotter electrons do.
In graphene all electrons have the same speed but not the same mass.  Electrons that collide with each other keep their momentum but not their current.  A known two-part form
(Sun, Basov, Fogler 2018; Xu et al. 2024, Eq. 3):  sigma ~ D_h/(Gd - i w) + (D_k - D_h)/(Gd + Ge - i w)
   D_k = <|E|>/E_F  (no collisions),  D_h = n E_F/W with W = enthalpy density = 1.5 x energy density  (many collisions); both are 1 at T = 0.
Written as one friction with a complex additional rate X:  sigma = D_k/(Gd + X - i w).  Re X = more friction, -Im X/w = more inertia.
Ge = 1/tee of the plan (0.083 ps) if not said otherwise.  Then the kinetic arm with X in every stretch."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from p1_arm import ARMS, fluid
from p1_contact import loss

E, KB, HB = ka.E, ka.KB, ka.HBAR


def weights(n, T):
    """D_k, D_h at density n (1e12) and temperature T"""
    from scipy.integrate import quad
    EF = HB * 1e6 * math.sqrt(math.pi * n * 1e16)
    b = KB * T / EF
    m = ka.mu_of(n, T) / b
    f = lambda x, s: x * x / (1 + math.exp(min(700.0, x - s)))
    en = 2 * b ** 3 * (quad(f, 0, 80, args=(m,), limit=400)[0] + quad(f, 0, 80, args=(-m,), limit=400)[0])     # energy density over n E_F (2/3 at T = 0)
    return ka.F_of(n, T), 1 / (1.5 * en)


def X(n, T, f=1.0, tau=ka.TAU, tee=ka.TEE):
    dk, dh = weights(n, T)
    w = 2 * math.pi * f
    gd, ge = 1 / tau, 1 / tee
    s = dh / (gd - 1j * w) + (dk - dh) / (gd + ge - 1j * w)
    return dk / s - (gd - 1j * w)


def answer(nm, b, f=1.0, s=1.0, T=353.0, tau=ka.TAU, tee=ka.TEE, thermal=True, contact=True, left="odd", drives=("V",), **kw):
    ln, si, so, lc, gc = ARMS[nm]
    rg = ka.arm(ln, si[b], so[b], lc if contact else 0.0, scale=s, T=T)
    ex = [X(r["n"], T, f, tau, tee) if thermal else 0.0 for r in rg]
    if lc and contact:
        ex[0] += loss(1 + si[b])
    v = ka.solve(rg, f, left, T=T, tau=tau, tee=tee, drives=drives, iso=True, extra=ex, **kw)
    return complex(v[0])


def D(nm, **kw):
    z = [answer(nm, b, **kw) for b in (0, 1)]
    return abs(z[1] - z[0]), z


if __name__ == "__main__":
    print("weights and the additional rate at 1 THz (friction 1.176 per ps, w = 6.283 per ps):")
    for T in (295.0, 353.0, 500.0, 650.0):
        for n in (0.5, 1.0, 2.0):
            dk, dh = weights(n, T)
            x = X(n, T)
            print("   T %3.0f K n %.1f: D_k %.3f D_h %.3f  X = %.3f%+.3fi per ps -> friction time of the current %.2f ps, inertia x %.3f" % (T, n, dk, dh, x.real, x.imag, 1 / ((1 / ka.TAU + x.real) / (1 - x.imag / 6.2832)), 1 - x.imag / 6.2832))
    out = {}
    print("\nD at 1 THz, form V, contact with the strip's loss; first without, then with the thermal part; lengths x s")
    for nm in ("M0 c220", "MC1", "MC2", "MC3"):
        dm = abs(fluid(nm, 1, 1.0) - fluid(nm, 0, 1.0))
        rows = []
        for s in np.arange(0.70, 1.001, 0.03):
            rows.append([float(s), D(nm, s=float(s), thermal=False, nth=12, grade=5)[0], D(nm, s=float(s), nth=12, grade=5)[0]])
        rows = np.array(rows)
        best = []
        for c in (1, 2):
            i = int(np.argmax(rows[:, c]))
            j = slice(max(0, i - 1), i + 2)
            p = np.polyfit(rows[j, 0], rows[j, c], 2)
            best.append((-p[1] / 2 / p[0], np.polyval(p, -p[1] / 2 / p[0])))
        out[nm] = dict(rows=rows.tolist(), best=[[float(q) for q in b] for b in best], model=dm)
        print("%-8s model %.3f | " % (nm, dm) + "  ".join("%.2f: %.2f %.2f" % tuple(r) for r in rows) + " | largest: %.2f at %.3f, %.2f at %.3f" % (best[0][1], best[0][0], best[1][1], best[1][0]), flush=True)
    print("\nhotter electrons (T_e; friction 0.85 ps kept, collisions 0.083 ps x (353/T)^2), arm cut for 353 K at the best factor with the thermal part:")
    for nm in ("MC1", "MC2", "M0 c220"):
        s = out[nm]["best"][1][0]
        row = []
        for T in (353.0, 450.0, 550.0, 650.0, 800.0):
            d, z = D(nm, s=s, T=T, tee=ka.TEE * (353.0 / T) ** 2, nth=12, grade=5)
            row.append("%.0f K: D %.2f (%.0f deg)" % (T, d, math.degrees(np.angle(z[1] - z[0]))))
        print("%-8s x %.3f: " % (nm, s) + "  ".join(row), flush=True)
    print("\nfriction time (353 K, thermal part in, best lengths each): D")
    for nm in ("MC1", "MC2", "M0 c220"):
        row = []
        for tau in (2.0, 1.2, 0.85, 0.6, 0.44, 0.40, 0.30):
            dd = max((D(nm, s=float(s), tau=tau, nth=10, grade=4)[0], float(s)) for s in np.arange(0.70, 0.96, 0.03))
            row.append("%.2f ps: %.2f (x %.2f)" % (tau, dd[0], dd[1]))
        print("%-8s " % nm + "  ".join(row), flush=True)
        out[nm]["tau"] = row
    json.dump(out, open(os.path.join(HERE, "p1_thermal.json"), "w"), indent=1)
