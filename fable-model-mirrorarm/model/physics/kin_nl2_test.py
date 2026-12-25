# -*- coding: utf-8 -*-
"""Test of the nonlinear kinetic program (kin_nl2.py) against second-order perturbation theory, which can be written down exactly.
Uniform closed cell |x| < L, no field of the charge itself, given potential u = U0 sin(q x) sin(w t), q = pi/(2L), one collision rate g to the mean over the angle.
First order:   (g - i w +- i q v c) W+- = g <W+-> + F c ,   F = -i v U0 q / 2
Second order (2 w):  (g - 2 i w +- 2 i q v c) W2+- = g <W2+-> + (F/2) d(sin W+-)/dtheta       (from f d(sin(theta) P)/dtheta with P = 1 + W)
Density n = 2 <w>;  at the wall exp(i q L) = i.  Also the law of large collisions: the same with the drifting Fermi line is not tested here (see p1_strong.py sh)."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_nl2 as k2

V = k2.V
L, f, g = 330.0, 1.0, 1 / 0.5
w, q = 2 * math.pi * f, math.pi / (2 * L)
th = (np.arange(4000) + 0.5) * math.pi / 4000
c, s = np.cos(th), np.sin(th)


def theory(U0):
    F = -0.5j * V * U0 * q
    n1 = n2 = 0
    for sg in (1, -1):
        k = sg * q * V
        D = g - 1j * w + 1j * k * c
        a = F * (c / D).mean() / (1 - g * (1 / D).mean())
        W = (g * a + F * c) / D
        dW = -s * (F / D - 1j * k * (g * a + F * c) / D ** 2)
        S = 0.5 * F * (c * W + s * dW)
        D2 = g - 2j * w + 2j * k * c
        a2 = (S / D2).mean() / (1 - g * (1 / D2).mean())
        n1 += 2 * a * (1j * sg)                                              # exp(+-i q L) = +-i
        n2 += 2 * a2 * (-1)                                                  # exp(+-2 i q L) = -1
    return n1, n2


if __name__ == "__main__":
    U = (0.01, 0.02, 0.04)
    for dx, M in ((4.0, 24), (4.0, 48), (2.5, 48)):
        a = k2.Arms([dict(si=0.0, so=0.0, A=u) for u in U], (L / 2, L / 4, L / 4), dx=dx, M=M)
        a.G = np.zeros_like(a.G)
        a.npl = np.ones_like(a.npl)
        a.uclk = np.sin(math.pi * a.x / 2 / (a.x[-1] + a.dx / 2))
        a.gee, a.gam = 0.0, g
        a.ref = lambda t: np.ones((2, len(U)))
        r = a.run(T_end=14.0)
        for i, u in enumerate(U):
            n1, n2 = theory(u)
            z1, z2 = 1j * r["h1"][i, 2], r["h2"][i, 1]
            print("grid %.1f nm, %d angles, U0 %.2f E_F: density at the wall, 1st order %.5f%+.5fi (theory %.5f%+.5fi, ratio of sizes %.4f) ; 2nd order x 1000: %.4f%+.4fi (theory %.4f%+.4fi, ratio %.4f)" % (
                dx, M, u, z1.real, z1.imag, n1.real, n1.imag, abs(z1 / n1), 1e3 * z2.real, 1e3 * z2.imag, 1e3 * n2.real, 1e3 * n2.imag, abs(z2 / n2)), flush=True)
