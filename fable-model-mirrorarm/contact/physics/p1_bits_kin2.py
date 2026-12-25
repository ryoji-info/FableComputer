# -*- coding: utf-8 -*-
"""Does the kinetic cell confirm that D depends strongly on how the contact follows the bit's density?  NOT one of the cell codes.

The measured (zero-frequency) contact resistance of each bit is set to R_b = R1 n_b^(-a) by choosing the open share t of each bit.  353 K, 1 THz.
a = 0: the same resistance for both bits;  a = 0.26: exponent of the two points read from Wang et al. 2013, Fig. 1D;  a = 0.5: the plan's second law.
Compared with the linear fluid line (model's speeds) with the same R_b.
"""
import contextlib
import io
import math
import os
import sys
import time
import numpy as np
from scipy.optimize import brentq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    from p1_table import F_of
    from p1_kinetic import collocation, UNIT, G0
from p1_bits_kin import kinetic, fluid, TAU, TEE

T = 353.0
wl = 2 * math.pi * 1e9


def Rdc(t, n):
    k = math.sqrt(n) * F_of(n, T)
    r, q = collocation(TAU * wl, TEE * wl, G0 * k, trans=t, X=0.0126, nel=16)
    return ((1 + r) / (1 - r) * (1 + 1j / (TAU * wl)) / q * UNIT / k).real


t0 = time.time()
print("R1 (ohm um), a | R of bit 0 / bit 1, open share | kinetic: size 0, size 1, angle, D, D/D(a=0) | fluid line 1 with the same R: size 0, size 1, D, D/D(a=0) | D kinetic / D fluid")
for R1 in (114.1, 150.0, 200.0):
    base = None
    for a in (0.0, 0.26, 0.5):
        Rb = [R1 * n ** -a for n in (0.8, 1.4)]
        tb = [brentq(lambda t: Rdc(t, n) - R, 0.05, 1.0, xtol=1e-5) for n, R in zip((0.8, 1.4), Rb)]
        K = [kinetic(1e12, n, "contact", t, T=T) for n, t in zip((0.8, 1.4), tb)]
        L = [fluid(n, R, T, 1) for n, R in zip((0.8, 1.4), Rb)]
        dk, dl = abs(K[1] - K[0]), abs(L[1] - L[0])
        if base is None:
            base = (dk, dl)
        print("  %6.1f  %.2f | %6.1f / %6.1f  t %.3f / %.3f | %.3f %.3f  %4.1f deg  %.4f  %.2f | %.3f %.3f  %.4f  %.2f | %.2f" % (
            R1, a, *Rb, *tb, abs(K[0]), abs(K[1]), abs(math.degrees(np.angle(K[1] / K[0]))), dk, dk / base[0], abs(L[0]), abs(L[1]), dl, dl / base[1], dk / dl), flush=True)
print("time %.0f s" % (time.time() - t0))
