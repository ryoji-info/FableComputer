# -*- coding: utf-8 -*-
"""quad_standin.py (26 December 2026): my own small stand-ins for the two SciPy functions that the package's kinetic program calls (kin_arm.mu_of: scipy.integrate.quad, scipy.optimize.brentq).
SciPy is not installed on the cloud machine of this task and I did not ask to install it.  Used only when "import scipy" fails (see kin_gate.load); on a machine with SciPy the package runs as it is.
quad: Gauss-Legendre, 16 points on panels of at most 0.5 (the integrand of mu_of is a Fermi function, smooth on the scale 1).  brentq: bisection to xtol."""
import math
import sys
import types

import numpy as np

_X, _W = np.polynomial.legendre.leggauss(16)


def quad(f, a, b, limit=400, **kw):
    n = max(1, int(math.ceil((b - a) / 0.5)))
    h = (b - a) / n
    tot = 0.0
    for i in range(n):
        m = a + (i + 0.5) * h
        tot += sum(w * f(m + 0.5 * h * x) for x, w in zip(_X, _W)) * 0.5 * h
    return tot, 0.0


def brentq(f, a, b, xtol=1e-12, **kw):
    fa, fb = f(a), f(b)
    if fa == 0:
        return a
    if fb == 0:
        return b
    assert fa * fb < 0, "no change of sign"
    while b - a > xtol / 4:
        m = 0.5 * (a + b)
        fm = f(m)
        if fm == 0:
            return m
        if fa * fm < 0:
            b, fb = m, fm
        else:
            a, fa = m, fm
    return 0.5 * (a + b)


def install():
    """returns True when the stand-ins were put in place of a missing SciPy"""
    try:
        import scipy.integrate  # noqa
        import scipy.optimize  # noqa
        return False
    except ImportError:
        s, si, so = types.ModuleType("scipy"), types.ModuleType("scipy.integrate"), types.ModuleType("scipy.optimize")
        si.quad, so.brentq = quad, brentq
        s.integrate, s.optimize = si, so
        sys.modules["scipy"], sys.modules["scipy.integrate"], sys.modules["scipy.optimize"] = s, si, so
        return True
