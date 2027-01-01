# COPY of part7\model3\physics\p1_strip.py (Part VII's kinetic program), made 2026-12-27 for lane pump; nothing changed except this line.
# -*- coding: utf-8 -*-
"""P1: what the two side edges of the sheet do to a current that swings along it (kinetic, linear, uniform along x).

A strip of width W, force along x with exp(-i w t).  nu(y, theta), v_y = v_F sin(theta):
    v_F sin(theta) d nu/dy + (Gam - i w) nu = 2 gee cos(theta) M1(y) + cos(theta) ,   M1 = <cos(theta) nu>,  Gam = gee + 1/tau
Edges: a share t of the electrons that arrive is lost for the current (goes into a contact and is replaced by one from the lead at rest, or is scattered in a random
direction by a rough edge: for this flow both are the same), the rest is reflected like by a mirror.
Without the edges the mean current is (1/2)/(1/tau - i w).  Result: the additional rate X (complex, 1/ps) with mean M1 = (1/2)/(1/tau - i w + X);
real part = additional friction, - imaginary part/w = additional inertia.
Tests: t = 0 gives X = 0; very frequent collisions against the flow of a viscous fluid between two walls that hold it."""
import math
import sys
import os

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kin_arm import DM, P, TAU, TEE, VF, XI, lobatto, mesh


def strip(W, t, f=1.0, tau=TAU, tee=TEE, nth=32, grade=9, profile=False):
    w = 2 * math.pi * f
    gee = 1 / tee
    kap = gee + 1 / tau - 1j * w
    H = W / 2                                                            # y = 0: edge, y = H: middle (mirror)
    ed = H * np.concatenate([[0.0], 0.5 ** np.arange(grade, -1, -1)])
    e2 = [0.0]
    for a, b in zip(ed[:-1], ed[1:]):
        n = max(1, int(math.ceil((b - a) / 45.0)))
        e2 += list(a + (b - a) * np.arange(1, n + 1) / n)
    ed = np.array(e2)
    ne, Q = len(ed) - 1, P + 1
    y = np.concatenate([ed[e] + (ed[e + 1] - ed[e]) * (XI + 1) / 2 for e in range(ne)])
    nx = ne * Q
    # weights of the nodes for the mean over y
    lw = np.zeros(Q)
    V = np.polynomial.legendre.legvander(XI, P)
    lw = np.linalg.solve(V.T, np.r_[2.0, np.zeros(P)])
    wy = np.concatenate([(ed[e + 1] - ed[e]) / 2 * lw for e in range(ne)]) / H
    # angles: Gauss points in theta, squeezed towards theta = 0 (flat electrons travel far before they meet the edge)
    g, wg = np.polynomial.legendre.leggauss(nth)
    u = (g + 1) / 2
    th = math.pi / 2 * u ** 2
    wt = math.pi / 2 * 2 * u * wg / 2 / math.pi                          # <f> over theta and - theta, both signs of cos: (1/pi) int_0^{pi/2}
    M = np.eye(nx, dtype=complex)
    rhs = np.zeros(nx, complex)
    for s, c, q in zip(np.sin(th), np.cos(th), wt):
        A = np.zeros((2 * nx, 2 * nx), complex)
        B = np.zeros((2 * nx, nx + 1), complex)
        for e in range(ne):
            h = ed[e + 1] - ed[e]
            o = e * Q
            for i in range(Q):
                r = o + i                                                # away from the edge (+y)
                if i == 0:
                    A[r, r] = 1
                    if e == 0:
                        A[r, nx + r] = -(1 - t)
                    else:
                        A[r, r - 1] = -1
                else:
                    A[r, o:o + Q] += VF * s * DM[i] * 2 / h
                    A[r, r] += kap
                    B[r, r] = 2 * gee * c
                    B[r, nx] = c
                r = nx + o + i                                           # towards the edge (-y)
                if i == P:
                    A[r, r] = 1
                    A[r, (r - nx) if e == ne - 1 else r + 1] = -1
                else:
                    A[r, nx + o:nx + o + Q] += -VF * s * DM[i] * 2 / h
                    A[r, r] += kap
                    B[r, o + i] = 2 * gee * c
                    B[r, nx] = c
        S = np.linalg.solve(A, B)
        T = S[:nx] + S[nx:]
        M -= q * c * T[:, :nx]
        rhs += q * c * T[:, nx]
    m = np.linalg.solve(M, rhs)
    mean = (wy * m).sum()
    X = 0.5 / mean - (1 / tau - 1j * w)
    return (X, y, m) if profile else X


def viscous(W, f=1.0, tau=TAU, tee=TEE):
    """fluid that sticks to both edges"""
    w = 2 * math.pi * f
    z = 1 / tau - 1j * w
    nu = VF ** 2 / 4 / (1 / tee + 1 / tau - 1j * w)
    lam = np.sqrt(z / nu)
    a = lam * W / 2
    return z / (1 - np.tanh(a) / a) - z


if __name__ == "__main__":
    print("tests: t = 0: X = %s ; tee 0.002 ps, t = 1, 1 THz, W 686: kinetic %s, viscous fluid that sticks %s" % (np.round(strip(686.0, 0.0), 9), np.round(strip(686.0, 1.0, tee=0.002), 4), np.round(viscous(686.0, tee=0.002), 4)))
    print("mesh and angles, W 686, t 0.55: " + " | ".join("%s: %s" % (k, np.round(strip(686.0, 0.55, nth=k[0], grade=k[1]), 5)) for k in ((16, 7), (32, 9), (48, 11))))
    print("friction without edges 1/0.85 ps = %.3f per ps.  Additional complex rate X (1/ps) at 1 THz: real part = friction, imaginary part negative = inertia" % (1 / TAU))
    for W in (350.0, 500.0, 686.0, 1000.0, 1372.0, 2744.0):
        row = []
        for t in (0.25, 0.445, 0.55, 0.73, 1.0):
            row.append("t %.2f: %.3f%+.3fi" % (t, strip(W, t).real, strip(W, t).imag))
        print("   W %6.0f nm  " % W + "  ".join(row) + "   fluid that sticks %.3f%+.3fi" % (viscous(W).real, viscous(W).imag), flush=True)
    print("friction time of the whole sheet if its edges are rough everywhere (t = share of random reflections), 1 THz: " + ", ".join("W %.0f t %.2f: %.2f ps" % (W, t, 1 / (1 / TAU + strip(W, t).real)) for W in (686.0, 2744.0) for t in (0.25, 0.5, 1.0)))
    print("rate that the one-dimensional exchange model of kin_arm.py uses for R_c 150, W 686, density 1 / 0.5 / 2: %s" % ", ".join("%.3f" % (__import__("kin_arm").arm((255., 50., 110.), n - 1, 0.0, 250.0)[0]["gc"]) for n in (1.0, 0.5, 2.0)))
    for f in (0.1, 0.5, 1.0, 2.0):
        print("   frequency %.1f THz, W 686, t 0.55: X = %.3f%+.3fi" % (f, strip(686.0, 0.55, f).real, strip(686.0, 0.55, f).imag))
