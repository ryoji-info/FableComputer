# -*- coding: utf-8 -*-
"""Checks of lin_cell.py that do not rest on its own convergence (reference subagent, 23 December 2026).

 C1  limit J -> 0+ : with drift three waves and two conditions at x = 0 hold (contact law, zero stress).  As J goes to zero the third wave shrinks to a layer of no
     thickness at x = 0; the answer must go to that of the cell at rest in which the contact holds the whole pressure ('pres').
 C2  energy at rest, second order in the wave:  power of the clock = friction + viscous loss + Zs times the mean square of the contact current.  From the fields of the
     solution, integrated piece by piece.  The balance is exact for 'pres' and for the passive form of the stress; the model's own stress and 'dens' leave small terms.
 C3  a second solution by another method: the same linear equations with drift written as a first-order system y' = A(x) y and integrated through the cell with an
     adaptive implicit Runge-Kutta method (scipy, Radau, rest state and waves together), from x = 0 with the two unknown starting values, shooting on q(L) = 0.
     Own right-hand side, no matrices of lin_cell.py (only its constants, h_s and K).
"""
import json
import math
import os
import sys
import time

import numpy as np
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lin_cell import *          # noqa

out = {}
s1 = 1j * W0
print("C1  the drift taken to zero, clock through the top gate, size and phase of y, contact 0 and 57.2 ohm um")
rows = []
for sig in (0.0, -0.2, 0.4):
    c = Cell(sig, 0.0)
    ref = [c.answer(s1, [0.0, 57.2 / ZU], f)[0][:, 0] for f in ("dens", "pres")]
    for J in (0.02, 0.005, 0.00125):
        d = Cell(sig, J, 16, 4.0 if J < 0.01 else 1.0)
        y = d.answer(s1, [0.0, 57.2 / ZU])[0][:, 0]
        e = [np.abs(y / r - 1) for r in ref]
        rows.append(dict(level=sig, J=J, off_dens=e[0].tolist(), off_pres=e[1].tolist()))
        print("   level %+.1f J %.5f: distance from 'dens' %.4f %.4f, from 'pres' %.4f %.4f" % (sig, J, e[0][0], e[0][1], e[1][0], e[1][1]))
out["C1"] = rows


def quad(M):
    """weights of the integral over one piece for the Chebyshev points (Clenshaw-Curtis), interval length 1"""
    k = np.arange(M + 1)
    V = np.cos(np.outer(np.pi * k / M, k))                       # polynomials T_n at the points
    mom = np.array([0.0 if n % 2 else 1.0 / (1 - n * n) for n in k])
    return np.linalg.solve(V.T, mom)


print("C2  energy at rest (per unit clock squared, mean over a period)")
rows = []
wq = quad(16)
for passive in (False, True):
    for sig in (0.0, -0.2, 0.4):
        c = Cell(sig, 0.0, 16, 1.0, passive)
        o = c.solve(s1)
        nuh = NU0 / (1 + s1 * TEE)
        for R in (0.0, 57.2, 200.0):
            for form in ("dens", "pres"):
                Zs = R / ZU
                p = o["phi0"] - (o["str0"] if form == "pres" else 0)
                q0 = -p[1] / (p[0] + Zs)
                q = o["full"][:, 0] * q0 + o["full"][:, 1]
                Pc = Pf = Pv = 0.0
                for j in range(c.nP):
                    r = slice(j * 17, (j + 1) * 17)
                    len_ = c.x[j][-1] - c.x[j][0]
                    qq, D, hs, m, K = q[r], c.D[j], c.hs[j], c.m[j], c.K[j]
                    eta = -(D @ qq) / s1 - 1.0
                    ux = D @ (qq / hs)
                    Pi = nuh * hs * ux
                    Pc += -0.5 * len_ * float(np.sum(wq * (m * K * eta * np.conj(s1 * 1.0)).real))
                    Pf += 0.5 * len_ * float(np.sum(wq * m / hs * np.abs(qq) ** 2)) / TAU
                    Pv += 0.5 * len_ * float(np.sum(wq * m * (Pi * np.conj(ux)).real))
                Ps = 0.5 * Zs * abs(q0) ** 2
                bal = Pc - Pf - Pv - Ps
                rows.append(dict(passive=passive, level=sig, R=R, form=form, clock=Pc, friction=Pf, viscous=Pv, contact=Ps, left_over=bal / Pc))
                print("   %s level %+.1f R %5.1f %s: clock %.6f = friction %.6f + viscous %.6f + contact %.6f, left over %+.2e of the clock's power"
                      % ("passive stress" if passive else "model's stress", sig, R, form, Pc, Pf, Pv, Ps, bal / Pc))
out["C2"] = rows

print("C3  a second solution, by integration through the cell")


def profile(x, sig, g1):
    t = math.tanh((x - B0) / WE)
    h = 1 + sig * 0.5 * (1 - t)
    hx = -sig * 0.5 * (1 - t * t) / WE
    sq = math.sqrt(h)
    g = g1 * sq
    gx = g1 * 0.5 / sq * hx
    v = (1 + g) / math.sqrt(1 + 2 * g) / SREF
    vx = (g / (1 + 2 * g) ** 1.5) / SREF * gx                    # d/dg [(1+g)/sqrt(1+2g)] = g/(1+2g)^1.5
    K = v * v / h
    Kx = 2 * v * vx / h - v * v * hx / h ** 2
    m, mx = sq, 0.5 / sq * hx
    return h, hx, m, mx, K, Kx


def shoot(sig, J, f, Zs, tol=1e-10):
    s = 2j * math.pi * F0 * f
    cuts = [(0.0, B0, G_S), (B0, B1, G_G), (B1, L, G_S)]

    def rhs(x, y, g1):
        """y = rest state (h, P), then two waves (h', q', P') started with unit h'(0) and with unit clock"""
        hs, hsx, m, mx, K, Kx = profile(x, sig, g1)
        h, P = y[0].real, y[1].real
        hx = -P * h / (NU0 * J)
        mK, mKx = m * K, mx * K + m * Kx
        phx = mKx * (h - hs) + mK * (hx - hsx)
        Px = -J * J * hx / h ** 2 + h / m * phx + J * (1 - h / hs) / TAU
        u, ux = J / h, -J * hx / h ** 2
        d = np.empty(8, complex)
        d[0], d[1] = hx, Px
        for k, a in ((2, 0.0), (5, 1.0)):
            hh, q, S = y[k:k + 3]
            qx = -s * hh
            v = (q - u * hh) / h                                    # u'
            # (1 + s tee) S = nu0 (h' u_x + h v_x);  h v_x = q'_x - u h'_x - u_x h' - v h_x
            hv = ((1 + s * TEE) * S / NU0 - hh * ux)
            hhx = (qx - ux * hh - v * hx - hv) / u
            Sx = s * q + 2 * ux * q + 2 * u * qx - 2 * u * ux * hh - u * u * hhx + hh / m * phx + h / m * (mKx * (hh - a) + mK * hhx) + q / TAU - hh * J / hs / TAU
            d[k], d[k + 1], d[k + 2] = hhx, qx, Sx
        return d

    hs0, _, m0, _, K0, _ = profile(0.0, sig, G_S)
    mK0 = m0 * K0
    # unknown: h'(0) = z.  Contact: mK0 (z - a) = - Zs q(0).  With Zs = 0: z = a and q(0) is unknown; so take q(0) = c as the unknown and z = a - Zs c / mK0
    y = np.zeros(8, complex)
    y[0] = hs0
    y[2], y[3] = -Zs / mK0, 1.0                                     # unit current, no clock
    y[5], y[6] = 1.0, 0.0                                           # unit clock, no current
    for i, (a, b, g1) in enumerate(cuts):
        if i:                                                       # the jump of K at the start of this stretch
            hs, _, m, _, K1, _ = profile(a, sig, g1)
            dK = K1 - K_of(hs, cuts[i - 1][2])
            h = y[0].real
            y[1] += h * dK * (h - hs)
            for k, cl in ((2, 0.0), (5, 1.0)):
                y[k + 2] += dK * (h * (y[k] - cl) + (h - hs) * y[k])
        r = solve_ivp(lambda x, z: (lambda d: np.r_[d.real, d.imag])(rhs(x, z[:8] + 1j * z[8:], g1)), (a, b), np.r_[y.real, y.imag], method="Radau", rtol=tol, atol=tol * 1e-2)
        assert r.success, r.message                                 # (Radau takes real numbers only: real and imaginary parts side by side)
        y = r.y[:8, -1] + 1j * r.y[8:, -1]
    c = -y[6] / y[3]
    return complex(y[2] * c + y[5] - 1.0), complex(c)


rows = []
for sig, J, f, R in ((0.0, 0.05975, 1.0, 0.0), (0.0, 0.05975, 1.0, 57.2), (-0.2, 0.05975, 1.0, 0.0), (-0.2, 0.05975, 1.0, 57.2), (0.4, 0.05975, 1.0, 0.0), (0.4, 0.05975, 1.0, 57.2),
                     (0.4, 0.08365, 0.8, 20.0), (-0.2, 0.08365, 1.2, 150.0)):
    t = time.time()
    a, q = shoot(sig, J, f, R / ZU)
    c = Cell(sig, J)
    y, _, q0 = c.answer(1j * W0 * f, R / ZU)
    b = complex(y[0, 0])
    rows.append(dict(level=sig, J=J, f=f, R=R, shooting=[a.real, a.imag], lin_cell=[b.real, b.imag], off=abs(a / b - 1), off_current=abs(q / complex(q0[0, 0]) - 1)))
    print("   level %+.1f J %.5f f %.1f R %5.1f: integrated %.7f%+.7fi, lin_cell.py %.7f%+.7fi, relative distance %.1e (current at the source end %.1e)  %.0f s"
          % (sig, J, f, R, a.real, a.imag, b.real, b.imag, abs(a / b - 1), abs(q / complex(q0[0, 0]) - 1), time.time() - t), flush=True)
out["C3"] = rows
json.dump(out, open(os.path.join(HERE, "lin_check.json"), "w"), indent=1)
