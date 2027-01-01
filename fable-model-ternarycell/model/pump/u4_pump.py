# -*- coding: utf-8 -*-
"""u4_pump.py (lane pump, U4): what the pump source of one pair carries, at the operating points of the unit, with Part IV's own integrator and Part IV's own way of counting (r1_pair.py, part 3).
u4_ops.py had 6.50 mA and +0.020 mW at 0.94 V and 25 % where Part IV has 6.13 mA and -0.006 mW: it took the supply current at the end of a step while my integrator holds the supply at its mid-step value; the error is one of reading, not of the circuit.
Here: constant supply, seed of one count that lasts (as in the unit), read over 20 carrier periods from 40 ps on; and as a test the case of r1_pair (seed removed).  In-model, one program.
written: u4_pump.json, printed: u4_pump.out"""
import json
import math
import os
import time

import numpy as np

import p4_cellbase as cellbase
import p4_fdtd3 as fdtd3
import p4_rtdiv as rtdiv

HERE = os.path.dirname(os.path.abspath(__file__))
IV = rtdiv.variant(*cellbase.IV)
T0 = time.time()
FD = 1.076
w, w2 = fdtd3.W0 * FD, 2 * fdtd3.W0 * FD
out = dict(what=__doc__.split("\n")[0], rows=[])
P = [(0.94, 0.25), (0.94, 0.30), (0.94, 0.35), (0.94, 0.38), (0.94, 0.40), (0.94, 0.42), (0.94, 0.43), (0.94, 0.44), (0.91, 0.46), (0.935, 0.25), (0.925, 0.25), (0.915, 0.25), (0.90, 0.25)]
for lasting in (False, True):
    B = len(P)
    V, p = np.array([q[0] for q in P]).reshape(B, 1), np.array([q[1] for q in P]).reshape(B, 1)
    fab = fdtd3.PairFabric(B, 1, N=4, dt=0.0025, iv=IV, **cellbase.CELL_F)
    half = np.array([1.0, -1.0]).reshape(1, 1, 2)
    n0, n1 = int(40 / 0.0025), int((40 + 20 / FD) / 0.0025)
    a2, a0, z, e0, e2, en = np.zeros(B, complex), np.zeros(B), np.zeros(B, complex), np.zeros(B), np.zeros(B, complex), np.zeros(B)
    for i in range(n1):
        t = (i + 1) * 0.0025
        v = V * 0.5 * (1 - math.cos(math.pi * min(t / 3.0, 1.0))) * (1 + p * math.cos(w2 * t + 0.25 * math.pi))
        fab.step(v, 0.0542 * half * math.cos(w * t + math.pi) * (1.0 if (lasting or t < 6.0) else 0.0))
        if i >= n0:
            I = np.asarray(fab.supply_current(v))[:, 0]
            a2 += I * np.exp(-1j * (w2 * t + 0.25 * math.pi))
            a0 += I
            en += I * v[:, 0]
            z += np.asarray(fab.odd_B())[:, 0] * np.exp(-1j * w * t)
            ev = np.asarray(fab.even_B())[:, 0]
            e0 += ev
            e2 += ev * np.exp(-1j * w2 * t)
    m = n1 - n0
    for k, (v_, p_) in enumerate(P):
        I2 = 2 * a2[k] / m
        r = dict(V=v_, pump=p_, seed="lasting" if lasting else "6 ps", direct_mA=float(a0[k] / m), supply_mW=float(en[k] / m), pump_mV=v_ * p_ * 1e3, pump_mA=float(abs(I2)), pump_mVA=float(0.5 * v_ * p_ * abs(I2)), pump_real_mW=float(0.5 * v_ * p_ * I2.real), level_mV=float(abs(z[k]) * 2 / m * 1e3), pads_common_direct_mV=float(e0[k] / m * 1e3), pads_common_at_the_pump_mV=float(abs(e2[k]) * 2 / m * 1e3))
        out["rows"].append(r)
        print("%.3f V %2.0f %%, seed %-7s: %.2f mA direct, %.2f mW ; pump %.0f mV, %.2f mA, %.3f mVA, real %+.4f mW ; level %.0f mV ; common to the pads %.0f mV direct, %.0f mV at the pump" % (v_, 100 * p_, r["seed"], r["direct_mA"], r["supply_mW"], r["pump_mV"], r["pump_mA"], r["pump_mVA"], r["pump_real_mW"], r["level_mV"], r["pads_common_direct_mV"], r["pads_common_at_the_pump_mV"]), flush=True)
json.dump(out, open(os.path.join(HERE, "u4_pump.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"), "%.0f s" % (time.time() - T0))
