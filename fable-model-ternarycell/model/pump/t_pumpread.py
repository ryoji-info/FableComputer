# -*- coding: utf-8 -*-
"""t_pumpread.py (lane pump): why the pump current of one pair reads 6.13 mA and -0.006 mW in Part IV (Section 6.3; r1_pair.out) and 6.26 mA and +0.021 mW here.
Part IV's integrator, Part IV's own run (0.94 V, 25 %, pump phase pi, seed 0.05 mA for 6 ps, twelve phases), read twice: over 109 to 120 ps as r1_pair does (11 ps = 23.67 pump periods) and over 10 whole carrier periods from 109 ps on.  written: t_pumpread.json"""
import json, math, os, time
import numpy as np
import p4_cellbase as cb, p4_fdtd3 as fd, p4_rtdiv as rt
HERE = os.path.dirname(os.path.abspath(__file__))
B, dt, FD = 12, 0.0025, 1.076
fab = fd.PairFabric(B, 1, N=4, dt=dt, iv=rt.variant(*cb.IV), **cb.CELL_F)
half = np.array([1.0, -1.0]).reshape(1, 1, 2)
ph0 = (np.arange(12) * 2 * math.pi / 12).reshape(B, 1, 1)
w, w2 = fd.W0 * FD, 2 * fd.W0 * FD
n0, nst, n1 = int(109.0 / dt), int(120.0 / dt), int(109.0 / dt) + int(round(10 / FD / dt))
a = {"as Part IV, 11 ps": [0, 0, 0], "10 whole carrier periods": [0, 0, 0]}
for i in range(nst):
    t = (i + 1) * dt
    v = np.full((B, 1), 0.94) * 0.5 * (1 - math.cos(math.pi * min(t / 3.0, 1.0))) * (1.0 + 0.25 * math.cos(w2 * t + math.pi))
    fab.step(v, 0.05 * half * np.cos(w * t + ph0) * (1.0 if t < 6.0 else 0.0))
    if i >= n0:
        I = np.asarray(fab.supply_current(v))[:, 0]
        for k, on in (("as Part IV, 11 ps", True), ("10 whole carrier periods", i < n1)):
            if on:
                a[k][0] = a[k][0] + I * np.exp(-1j * w2 * t); a[k][1] += 1; a[k][2] = a[k][2] + I
out = {}
for k, (s, m, d) in a.items():
    I2 = 2 * s / m
    P = 0.5 * np.real(0.94 * 0.25 * np.exp(1j * math.pi) * np.conj(I2))
    out[k] = dict(pump_mA=float(np.abs(I2).mean()), real_mW=float(P.mean()), direct_mA=float((d / m).mean()))
    print("%-26s: %.2f mA at the pump frequency, %+.4f mW from the pump source, %.2f mA direct" % (k, out[k]["pump_mA"], out[k]["real_mW"], out[k]["direct_mA"]))
json.dump(dict(what=__doc__.split("\n")[0], rows=out), open(os.path.join(HERE, "t_pumpread.json"), "w"), indent=1)