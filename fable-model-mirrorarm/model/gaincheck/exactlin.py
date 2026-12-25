# -*- coding: utf-8 -*-
"""Exact linear waves of a half cell with sharp steps of K (one rest density everywhere, no static gate edges), by transfer matrices in the Laplace variable s:
    s h + q_x = 0,  (s + 1/tau) q + (h0/m) (m K) h_x - P_x - ... = 0,  P = nu^ q_x  (u = q/h0, linear),  nu^ = nu0/(1 + s tau_ee)
    =>  (Z_j q_x)_x = (s + 1/tau) q,   Z_j = h0 K_j / s + nu^        flow and traction Z q_x are continuous at a step
Middle x = 0: odd wave  q_x = 0 ;  even wave  q = 0.   Outer end x = L: q = 0.   Also the answer to a weak input on the outer S gates (form V, 10-nm edges by numerical integration)."""
import numpy as np
from scipy.optimize import fsolve

from model import *


def parts(row, h0=None):
    h0 = h0 if h0 is not None else 1 + row.get("lev", {}).get("T", 0.0)
    gS, gG, tS, tG = stack(row["stack"])
    KS, KG = float(stiff(h0, gS)), float(stiff(h0, gG))
    l = [v / LU for v in row["len"]]
    return h0, [(l[0], KS), (l[1], KG), (l[2], KS)]


def end_flow(s, row, odd=True):
    """q(L) for the solution that starts at x = 0 as an odd (even) wave"""
    h0, seg = parts(row)
    tau, nu0 = row.get("tau", TAU), row.get("nu0", NU0)
    a = s + 1 / tau
    nh = nu0 / (1 + s * TEE)
    y = np.array([1.0, 0.0], complex) if odd else np.array([0.0, 1.0], complex)          # (q, Z q_x)
    for l, K in seg:
        Z = h0 * K / s + nh
        k = np.sqrt(a / Z)
        c, d = np.cosh(k * l), np.sinh(k * l)
        y = np.array([[c, d / (Z * k)], [Z * k * d, c]]) @ y
    return y[0]


def free(row, f_THz, odd=True, decay=0.2):
    """free wave near f_THz: (frequency in THz, decay per time unit)"""
    g = lambda v: (lambda r: [r.real, r.imag])(end_flow(complex(v[0], v[1]), row, odd))
    v, info, ok, msg = fsolve(g, [-decay, f_THz * W0], full_output=True, xtol=1e-13)
    return v[1] / W0, -v[0], ok == 1 and np.hypot(*info["fvec"]) < 1e-9


if __name__ == "__main__":
    for name, st, ln, h0 in (("5/5/5 main", (5, 5, 5), MAIN, 1.0), ("2/2/2 Part V", (2, 2, 2), PART5, 1.0), ("simple So (run B)", (28, 6, 50), (339.50314133528735, 201.97824595939963, 57.79712706354892), 1.224178726536608)):
        row = dict(stack=st, len=ln, lev={"T": h0 - 1})
        for tps in (0.85, 0.40):
            r = dict(row, tau=TAU * tps / 0.85)
            print(name, "%.2f ps:" % tps, "  ".join("%s %.4f THz decay %.4f (rate per ps %.4f)" % ("odd" if o else "even", *(lambda z: (z[0], z[1], -z[1] * T0))(free(r, f, o))) for f, o in ((1.0, True), (2.0, False), (2.5 if h0 > 1 else 3.1, True), (3.3 if h0 > 1 else 4.2, False))))
