# -*- coding: utf-8 -*-
"""ana3.py (lane C, round 3): the arithmetic of PLAN3 2.4: the table of an arm, a set of two arms with weights, its gains, thresholds and the read of every point.
Tab(y): y = held outputs at lambda = 0, 0.025 ... 1.  Case(tabs, w, corrected, signB): tabs = {width: Tab}."""
import math

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

LAM = np.round(np.arange(41) * 0.025, 6)
WIDTHS = {0.7: (1.2088, 0.7912), 0.5: (1.0, 1.0)}
G5 = np.round(np.linspace(-1, 1, 5), 6)
G9 = np.round(np.linspace(-1, 1, 9), 6)
G11 = np.round(np.linspace(-1, 1, 11), 6)
G21 = np.round(np.linspace(-1, 1, 21), 6)


class Tab:
    def __init__(self, y, lam=LAM):
        y = np.asarray(y, complex)
        self.y_, self.lam = y, lam
        self.P0, self.P1 = y[0], y[-1]
        self.theta, self.M = float(np.angle(y[-1] - y[0])), float(abs(y[-1] - y[0]) / 2)
        z = (y - (y[0] + y[-1]) / 2) * np.exp(-1j * self.theta) / self.M
        self.u, self.across = z.real, z.imag
        self.rises = bool((np.diff(self.u) > 0).all())
        self._L = PchipInterpolator(self.u, lam) if self.rises else None
        self._r, self._i = CubicSpline(lam, y.real), CubicSpline(lam, y.imag)

    def L(self, x):
        """Lambda(x): the level whose held output is x on the arm's own axis"""
        return np.clip(self._L(np.clip(x, -1, 1)), 0, 1)

    def y(self, lam):
        return self._r(lam) + 1j * self._i(lam)


class Case:
    """two arms A and B with nominal weights sqrt(w), sqrt(1-w); widths W; read Z = sum W_i y_i"""

    def __init__(self, tabs, w, corrected, signB=1):
        self.w, self.corrected, self.signB = w, corrected, signB
        self.a = (math.sqrt(w), math.sqrt(1 - w))
        self.W = WIDTHS[w]
        self.t = [tabs[W] for W in self.W]
        s = sum(W * (t.P1 - t.P0) for W, t in zip(self.W, self.t))
        self.theta = float(np.angle(s))
        self.G = [W * t.M * math.cos(t.theta - self.theta) / a for W, t, a in zip(self.W, self.t, self.a)]
        self.vu = min(self.G)
        self.g = [self.vu / G for G in self.G] if corrected else [1.0, 1.0]
        self.T = sum(self.a) / 3
        self.v0 = float(self.v(0.0, 0.0))

    def lam(self, i, x):
        """level of arm i (0 = A, 1 = B) for the input x; a negative weight reads the table at -x"""
        x = np.asarray(x, float) * (self.signB if i == 1 else 1)
        return self.t[i].L(self.g[i] * x) if self.corrected else (x + 1) / 2

    def v(self, xA, xB):
        z = self.W[0] * self.t[0].y(self.lam(0, xA)) + self.W[1] * self.t[1].y(self.lam(1, xB))
        return (z * np.exp(-1j * self.theta)).real

    def ideal(self, xA, xB):
        return self.a[0] * np.asarray(xA, float) + self.signB * self.a[1] * np.asarray(xB, float)

    def read(self, xA, xB):
        """noise-free (held levels) v - v0 in units of v_unit"""
        return (self.v(xA, xB) - self.v0) / self.vu


def grid(g):
    a, b = np.meshgrid(g, g, indexing="ij")
    return a.ravel(), b.ravel()


def symbol(y, T):
    return (np.asarray(y) > T).astype(int) - (np.asarray(y) < -T).astype(int)


def Phi(z):
    from scipy.special import ndtr
    return ndtr(z)


def p_symbol_wrong(v, T, s, sym):
    """chance that a read v (units of v_unit) with a Gaussian spread s falls into another symbol than sym"""
    lo, hi = Phi((-T - v) / s), 1 - Phi((T - v) / s)
    p = {-1: lo, 0: 1 - lo - hi, 1: hi}
    return 1 - np.choose(np.asarray(sym) + 1, [p[-1], p[0], p[1]])
