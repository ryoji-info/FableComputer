# -*- coding: utf-8 -*-
"""The fit of damped waves of tests3.py, apart from it, so that it can be used without the graphics processor.  Written 24 December 2026."""
import math

import numpy as np


def pencil(t, y, keep=6):
    """sum of damped waves y = Re sum a exp(s t) by the matrix pencil: list of (rate, frequency, size at t[0]), largest first; t evenly spaced"""
    y = np.asarray(y, float); n = len(y); L = n // 2; H = np.lib.stride_tricks.sliding_window_view(y, L + 1); U, S, Vh = np.linalg.svd(H, full_matrices=False); k = min(keep, int((S > 1e-9 * S[0]).sum())); Vh = Vh[:k]
    z = np.linalg.eigvals(np.linalg.pinv(Vh[:, :-1].T) @ Vh[:, 1:].T); a = np.linalg.lstsq(z[None] ** np.arange(n)[:, None], y.astype(complex), rcond=None)[0]; s = np.log(z) / (t[1] - t[0])
    out = [(float(v.real), float(v.imag / 2 / math.pi), float(2 * abs(b))) for v, b in zip(s, a) if v.imag > 1e-9]
    return sorted(out, key=lambda x: -x[2])
