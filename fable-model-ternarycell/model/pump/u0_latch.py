# -*- coding: utf-8 -*-
"""u0_latch.py (lane pump, U0): the static levels of two of Part IV's diodes in series on one supply (the cloud record's latch), by my own way: the net current into the middle node on a grid of the two junction voltages' node, contacts of 12 ohm solved by Newton's rule, stable roots counted.
Record: step of 766 mV at 1.60 V and of 1,118 mV at 2.00 V, about 3 mA, 5 to 6.6 mW.  written: u0_latch.json, printed: u0_latch.out"""
import json, os
import numpy as np
import p4_rtdiv as rtdiv, p4_cellbase as cb
HERE = os.path.dirname(os.path.abspath(__file__))
IV = rtdiv.variant(*cb.IV)
R, AREA = 0.012, 0.25


def idiode(v):
    u = np.asarray(v, float).copy()
    for _ in range(80):                                                        # u + R I(u) = v
        h = 1e-6
        g = u + R * AREA * rtdiv.J(u, IV) - v
        dg = 1 + R * AREA * (rtdiv.J(u + h, IV) - rtdiv.J(u - h, IV)) / (2 * h)
        u -= np.clip(g / dg, -0.05, 0.05)
    return AREA * rtdiv.J(u, IV)


rows = []
for VL in (1.50, 1.55, 1.60, 1.65, 1.80, 2.00):
    x = np.linspace(0.0, VL, 40001)
    net = idiode(VL - x) - idiode(x)
    k = np.where((net[:-1] > 0) & (net[1:] <= 0))[0]
    st = 0.5 * (x[k] + x[k + 1])
    i = idiode(st)
    rows.append(dict(supply_V=VL, stable_V=[float(v) for v in st], step_mV=float((st[-1] - st[0]) * 1e3), current_mA=float(i[0]), power_mW=float(i[0] * VL)))
    print("supply %.2f V: stable at %s V, step %.0f mV, %.2f mA, %.2f mW" % (VL, " ".join("%.3f" % v for v in st), rows[-1]["step_mV"], i[0], i[0] * VL))
json.dump(dict(what=__doc__.split("\n")[0], rows=rows), open(os.path.join(HERE, "u0_latch.json"), "w"), indent=1)