# -*- coding: utf-8 -*-
"""growth_fn.py - the functions of growth2.py (lines 1 to 69, copied without a change), so that they can be imported without running it."""
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
J = lambda n: json.load(open(os.path.join(F, n), encoding="utf-8"))
F0 = 0.247350
PERIOD_PS = (1 / F0) * 0.24735                                                    # time unit 0.24735 ps


def cz(z):
    return np.array([np.nan if v is None else v for v in z[0]], float) + 1j * np.array([np.nan if v is None else v for v in z[1]], float)


def slope(z, a, b):
    """least squares line through ln|z[k]|, k = a ... b; returns slope per ps and the largest distance of a point from the line"""
    k = np.arange(a, b + 1)
    y = np.log(np.abs(z[a:b + 1]))
    if not np.isfinite(y).all():
        return None, None
    M = np.stack([k * PERIOD_PS, np.ones(len(k))], 1)
    c, *_ = np.linalg.lstsq(M, y, rcond=None)
    return float(c[0]), float(np.abs(M @ c - y).max())


def powers(z, a, b, n):
    """real linear recurrence of order n over the periods a ... b, each equation divided by the size of its terms; largest root"""
    rows, rhs = [], []
    for k in range(a, b - n + 1):
        w = 1 / np.abs(z[k:k + n + 1]).max()
        for part in (np.real, np.imag):
            rows.append(part(z[k:k + n]) * w)
            rhs.append(part(z[k + n]) * w)
    c, *_ = np.linalg.lstsq(np.array(rows), np.array(rhs), rcond=1e-12)
    r = np.roots(np.concatenate([[1.0], -c[::-1]]))
    r = r[np.argsort(-np.abs(r))]
    res = float(np.sqrt(np.mean((np.array(rows) @ c - np.array(rhs)) ** 2)))
    lam = r[0]
    return float(math.log(abs(lam)) / PERIOD_PS), float(abs(np.angle(lam)) / (2 * math.pi)), res


def crossing(x, y):
    """first x where y goes through 0 from below: inverse interpolation with a cubic through the four nearest points and with a
    straight line; None if it does not cross"""
    x, y = np.array(x, float), np.array(y, float)
    for i in range(len(x) - 1):
        if y[i] < 0 <= y[i + 1]:
            lin = x[i] - y[i] * (x[i + 1] - x[i]) / (y[i + 1] - y[i])
            lo = max(0, min(i - 1, len(x) - 4))
            idx = np.arange(lo, min(lo + 4, len(x)))
            c = np.polyfit(x[idx] - lin, y[idx], len(idx) - 1)
            r = [v.real for v in np.roots(c) if abs(v.imag) < 1e-9 and x[i] <= v.real + lin <= x[i + 1]]
            cub = float(r[0] + lin) if r else float(lin)
            return cub, float(lin), i
    return None, None, None


