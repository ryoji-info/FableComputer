# -*- coding: utf-8 -*-
"""u2_load2_threshold.py (lane pump): the function threshold() of u2_load2.py alone, so that other programs can use it without running that program."""
import math
import numpy as np
import pairfast as pf


def threshold(GL, CL, cell):
    """first supply level (steps of 5 mV) at which a small wave stays without a pump"""
    Vs = np.arange(0.84, 1.021, 0.005)
    P = pf.Pair(len(Vs), dt=0.005, GL=GL, CL=CL, **cell)
    a = np.zeros(len(Vs), complex)
    n = int(90 / 0.005)
    per = int(round(4 / pf.FD / 0.005))
    for k in range(n):
        tm = (k + 0.5) * 0.005
        P.step(Vs * pf.edge(tm, 3.0, 3.0), 0.02 * math.cos(pf.W * tm) if tm < 10 else 0.0)
        if k >= n - per:
            a += P.odd() * np.exp(-1j * pf.W * (k + 1) * 0.005)
    on = np.where(np.abs(a) * 2 / per * 1e3 > 5.0)[0]
    return float(Vs[on[0]]) if len(on) else None