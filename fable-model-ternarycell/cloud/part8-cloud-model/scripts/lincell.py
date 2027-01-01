# -*- coding: utf-8 -*-
"""lincell.py: the ternary cell in the package's linear design program (lin2.Lin, numpy only; torch stubbed, not used).
A cell = two equal arms whose outputs are subtracted (the pair of Part VII, Section 11.3).  Trit +1: arm P at level set H, arm N at level set L; 0: both equal; -1: exchanged.
Linear, wall read, rest state at 353 K, one program.  Usage: python3 lincell.py <path to model3/design>"""
import math
import sys
from unittest.mock import MagicMock

sys.modules["torch"] = MagicMock()
sys.path.insert(0, sys.argv[1])
import numpy as np            # noqa
from core import arm          # noqa
from lin2 import Lin          # noqa
import par                    # noqa

TAUS = {0.85: 3.4359, 0.40: 1.6169}
NOM = {0.85: 0.185, 0.40: 0.255}
A85 = dict(len_=(240.0, 60.0, 85.0), lc=160.0, gc=0.5279)
WID0 = 0.686


def lin(si, so, ps, N=400):
    r = arm(A=NOM[ps], Si=(si, si), So=(so, so), **A85)
    r = dict(r, Si=float(si), SoL=float(so), SoR=float(so))
    return Lin(r, N, tau=TAUS[ps])


def ans(si, so, ps):
    return complex(lin(si, so, ps).answer(np.array([1j * par.W0]))[0])


def sig(si, so, ps):
    return lin(si, so, ps).noise((15.0,), 40.0)[0] / math.sqrt(WID0)       # rms per quadrature, one arm 0.686 um wide, thermal noise at 353 K


for ps in (0.85, 0.40):
    print("friction time %.2f ps, clock %.3f (linear answer)" % (ps, NOM[ps]))
    p0, p1 = ans(-0.20, 1.00, ps), ans(1.00, 0.20, ps)
    s0, s1 = sig(-0.20, 1.00, ps), sig(1.00, 0.20, ps)
    d = abs(p1 - p0)
    sg = math.sqrt((s0 * s0 + s1 * s1) / 2)
    print("  Part VII's bits: step %.4f, noise of one arm %.5f, %.5f; F of two arms %.1f (paper's design program: 34.7 and 23.8 at the strong clock)" % (d, s0, s1, d / 2 / (sg * math.sqrt(2))))
    print("  weight on the inner S gate alone, outer S gates held at one level:")
    for so in (0.20, 0.40, 0.60, 0.80, 1.00):
        best = None
        for lo in (-0.40, -0.30, -0.20):
            for hi in (0.80, 0.90, 1.00):
                a, b = ans(lo, so, ps), ans(hi, so, ps)
                if best is None or abs(b - a) > best[0]:
                    best = (abs(b - a), lo, hi)
        dd, lo, hi = best
        sa, sb = sig(lo, so, ps), sig(hi, so, ps)
        sg2 = math.sqrt((sa * sa + sb * sb) / 2)
        print("    outer %.2f: inner %.2f / %.2f, step %.4f = %.2f of the bits' step, F of one cell (two arms) %.1f" % (so, lo, hi, dd, dd / d, dd / 2 / (sg2 * math.sqrt(2))))
    print("  outer S gates as the second port (inner gate common to both arms of the cell, weight = outer level 0.20 against 1.00):")
    for si in (-0.30, -0.20, 0.0, 0.2, 0.3, 0.4, 0.6, 0.8, 1.0):
        a, b = ans(si, 0.20, ps), ans(si, 1.00, ps)
        print("    inner %.2f: |P(outer 0.20) - P(outer 1.00)| = %.4f = %.2f of the bits' step, at %.0f deg" % (si, abs(a - b), abs(a - b) / d, math.degrees(np.angle(a - b))))
