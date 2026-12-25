# -*- coding: utf-8 -*-
"""test of cellnoise2.py: without the numerical smoothing the scatter of one cell must be the equipartition value (lane C)"""
import io, contextlib, sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cellnoise2.py"), encoding="utf-8-sig").read()
sys.argv = ["x", "50", "6"]
g = {"__file__": os.path.abspath(__file__), "__name__": "x"}
exec(compile(src.split("out = []\nfor name")[0], "cellnoise2", "exec"), g)
from scipy.linalg import solve_continuous_lyapunov
for name, lev, ln, gc, lc in g["CASES"]:
    for sm in (0.0, 0.1, 0.2):
        A, (ih, iq, ip), (aG, aq, aP), hc, mK, dx, cl, r = g["system"](lev, ln, gc, lc, smooth=sm)
        Q = np.zeros(len(A)); Q[ih], Q[iq], Q[ip] = aG ** 2, aq ** 2, aP ** 2
        C = solve_continuous_lyapunov(A, -np.diag(Q))
        sd = np.sqrt(np.diag(C)[ih]); eq = np.sqrt(g["TH"] / (mK * dx))
        inner = np.abs(cl.xc[0]) * g["LU"] < ln[0] - 20
        print("%-11s smoothing %.1f: scatter over equipartition, inner S stretch: mean %.4f (%.4f to %.4f); all cells %.4f to %.4f" % (name, sm, (sd / eq)[inner].mean(), (sd / eq)[inner].min(), (sd / eq)[inner].max(), (sd / eq).min(), (sd / eq).max()))
