# -*- coding: utf-8 -*-
"""P1: the arm as a sheet with a width (x along the arm, y across), linear, 1 THz: does the current spread to the side contacts the way the one-dimensional shunt says, and does the
sheet ring across its width?
Fluid without viscosity but with the friction raised to rate GAMMA, so that the odd wave is damped as in the plan's model (decay time of the size 1.18 ps):
   -i w k (g - U)/(1 + G k) = div( k Dw grad g ),   Dw = (v_F^2/2)/(GAMMA - i w),   g = electrochemical potential of the electrons, h = k (g - U)/(1 + G k) = density in units of n0
Edges closed, except the side contacts (|x| < lc/2 at y = 0 and y = W): outflow k v_c g, v_c = gam_c W/2 (the same conductance l_c/R_c per side as the shunt).
Symmetric in y, so half the width is computed.  In x half the arm, odd or even.
One-dimensional partner: the same equation with the outflow spread over the width (the plan's shunt)."""
import json
import math
import os
import sys
import time

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from p1_arm import ARMS

GAMMA = 2 / 1.18
VF2 = ka.VF ** 2


def solve2(regs, f, left, W, drive, d=5.0, one=False, gamma=GAMMA):
    """regs as in kin_arm.arm; drive 'V' or 'Si'; returns mean over y of h - h_ref at x = L, and the ratio of the largest to the mean size over y there"""
    w = 2 * math.pi * f
    Dw = VF2 / 2 / (gamma - 1j * w)
    xs, kx, Gx, Ux, gc = [], [], [], [], []
    for r in regs:
        m = max(2, int(round(r["L"] / d)))
        F = ka.F_of(float(r["n"]), 353.0)
        k = math.sqrt(r["n"]) * F
        F1 = ka.F_of(1.0, 353.0)
        u1 = -(1 + ka.G_S * F1) / F1
        U = u1 * (r["top"] if drive == "V" else r["si"])
        xs += [r["L"] / m] * m
        kx += [k] * m
        Gx += [r["GB"] * k] * m
        Ux += [U] * m
        gc += [r["gc"]] * m
    xs, kx, Gx, Ux, gc = map(np.array, (xs, kx, Gx, Ux, gc))
    nx = len(xs)
    ny = 1 if one else max(4, int(round(W / 2 / d)))
    dy = W / 2 / ny
    N = nx * ny
    idx = lambda i, j: i * ny + j
    I, J, V = [], [], []
    b = np.zeros(N, complex)

    def add(a, c, v):
        I.append(a); J.append(c); V.append(v)
    for i in range(nx):
        for j in range(ny):
            q = idx(i, j)
            vol = xs[i] * dy
            c0 = -1j * w * kx[i] / (1 + Gx[i]) * vol
            add(q, q, c0)
            b[q] += c0 * Ux[i]
            if i + 1 < nx:                                                  # flux to the right neighbour (harmonic mean)
                t = Dw * dy / (xs[i] / 2 / kx[i] + xs[i + 1] / 2 / kx[i + 1])
                p = idx(i + 1, j)
                add(q, q, t); add(q, p, -t); add(p, p, t); add(p, q, -t)
            if i == 0 and left == "odd":                                    # g = 0 at x = 0
                add(q, q, Dw * dy * kx[0] / (xs[0] / 2))
            if not one and j + 1 < ny:
                t = Dw * kx[i] * xs[i] / dy
                p = idx(i, j + 1)
                add(q, q, t); add(q, p, -t); add(p, p, t); add(p, q, -t)
            if gc[i] > 0:
                if one:
                    add(q, q, kx[i] * gc[i] * vol)
                elif j == 0:                                                # contact at y = 0: v_c in series with half a cell
                    vc = gc[i] * W / 2
                    add(q, q, kx[i] * xs[i] / (1 / vc + dy / 2 / Dw))
    A = sp.csc_matrix((V, (I, J)), shape=(N, N))
    g = sla.spsolve(A, b).reshape(nx, ny)
    h = (kx / (1 + Gx))[:, None] * g                                        # = h - h_ref
    e = h[-1]
    return complex(e.mean()), float(abs(e).max() / max(abs(e.mean()), 1e-300)), h


if __name__ == "__main__":
    t0 = time.time()
    out = {}
    print("D at 1 THz (odd wave, form V): shunt (1-D) | sheet with a width of 686 nm (2-D) ; largest size over y / mean at the crest end")
    for nm in ("M0 none", "M0 c220", "MC1", "MC2", "MC3"):
        ln, si, so, lc, gc = ARMS[nm]
        for s in (1.0, 0.9):
            r = {}
            for one in (True, False):
                z = [solve2(ka.arm(ln, si[b], so[b], lc, scale=s), 1.0, "odd", 686.0, "V", one=one) for b in (0, 1)]
                r[one] = (abs(z[1][0] - z[0][0]), z[0][1], z[1][1])
            print("   %-8s lengths x %.1f:  %.3f | %.3f (%.3f of it) ; %.3f %.3f" % (nm, s, r[True][0], r[False][0], r[False][0] / r[True][0], r[False][1], r[False][2]), flush=True)
            out[nm + " %.1f" % s] = [r[True][0], r[False][0]]
    ln, si, so, lc, gc = ARMS["MC1"]
    z5 = [solve2(ka.arm(ln, si[b], so[b], lc), 1.0, "odd", 686.0, "V")[0] for b in (0, 1)]
    z2 = [solve2(ka.arm(ln, si[b], so[b], lc), 1.0, "odd", 686.0, "V", d=2.5)[0] for b in (0, 1)]
    print("mesh 5 nm and 2.5 nm, MC1: D %.4f %.4f" % (abs(z5[1] - z5[0]), abs(z2[1] - z2[0])))
    print("\nEven wave (inner S gates driven alike): size at the crest end against the frequency, shunt / sheet with a width; speed over an S stretch here %.3f v_F, so one wavelength across 686 nm is %.2f THz (with the model's 1.401 v_F: 2.04 THz)" % (
        math.sqrt((1 + ka.G_S * ka.F_of(1.0, 353.0)) / 2), math.sqrt((1 + ka.G_S * ka.F_of(1.0, 353.0)) / 2) / 0.686))
    fs = [1.2, 1.4, 1.6, 1.7, 1.8, 1.9, 2.0, 2.2, 2.4]
    for nm, b in (("M0 c220", 0), ("M0 c220", 1), ("MC1", 0), ("MC1", 1)):
        ln, si, so, lc, gc = ARMS[nm]
        for W in (686.0, 343.0, 1029.0):
            row = []
            for f in fs:
                # same contact per length: gam_c scales as 1/W
                rg = ka.arm(ln, si[b], so[b], lc, W=W)
                a, _, _ = solve2(rg, f, "even", W, "Si", one=True)
                c, u, h = solve2(rg, f, "even", W, "Si")
                row.append("%.1f: %.2f/%.2f(%.2f)" % (f, abs(a), abs(c), u))
            print("   %-8s bit %d W %5.0f  " % (nm, b, W) + "  ".join(row), flush=True)
    json.dump(out, open(os.path.join(HERE, "p1_2d.json"), "w"), indent=1)
    print("time %.0f s" % (time.time() - t0))
