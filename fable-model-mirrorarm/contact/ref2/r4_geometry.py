# -*- coding: utf-8 -*-
"""R4, the other candidates for the cause: length of the shifted stretch, gap, drain-side stretch, no contact (reference subagent, second part, 23 December 2026).
The simpler line (sharp steps; Line of r4_chain.py, here with any number of stretches), 1 THz, no drift, with the clock fed in three ways:
   source    a voltage at the source end only, the same swing of the density for both bits, density read                         (p1_bits.py)
   gate      the same swing of the density at every point through the top gate, h - h_ref read                                    (Part VI)
   voltage   one voltage on the top gate, the same force for both bits: potential 1 over the S stretches, 4/3 over the gap, h - h_ref read
Printed: D without the contact law (a = 0), then D(a = 0.26)/D(0) and D(a = 0.5)/D(0).  Writes r4_geometry.json."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lin_cell as LC

S1 = 1j * LC.W0
mK1 = float(LC.K_of(1.0, LC.G_S))


def answer(ns, gs, Ls, Zs, s=S1):
    """density at the drain (source) or h - h_ref (gate, voltage) per unit clock"""
    A = np.eye(2, dtype=complex)
    mK, pre = [], []
    for n, g, L in zip(ns, gs, Ls):
        K, m = float(LC.K_of(n, g)), math.sqrt(n)
        z = m / n * (s + 1 / LC.TAU)
        y = s / (m / n * (K * n + s * LC.NU0 / (1 + s * LC.TEE)))
        k, Zc = np.sqrt(z * y), np.sqrt(z / y)
        pre.append(A)
        mK.append(m * K)
        A = A @ np.array([[np.cosh(k * L), Zc * np.sinh(k * L)], [np.sinh(k * L) / Zc, np.cosh(k * L)]])
    VL = 1 / (A[0, 0] + Zs * A[1, 0])
    asked = dict(gate=mK, voltage=[mK1 * g / LC.G_S for g in gs])
    out = dict(source=mK[0] * VL / mK[-1])
    for q, p in asked.items():
        e = p[0] + sum((pre[i][0, 0] + Zs * pre[i][1, 0]) * (p[i] - p[i - 1]) for i in range(1, len(p)))
        out[q] = (e * VL - p[-1]) / mK[-1]
    return out


S, G, L_, g_ = LC.G_S, LC.G_G, LC.LS, LC.LG
GEO = [("the cell: 136 nm (bit) | gap 85 nm | 136 nm", lambda n: ((n, 1, 1), (S, G, S), (L_, g_, L_))),
       ("no gap (one capacitance everywhere)", lambda n: ((n, 1, 1), (S, S, S), (L_, g_, L_))),
       ("no drain-side S gate (the gap goes on to the drain)", lambda n: ((n, 1, 1), (S, G, G), (L_, g_, L_))),
       ("the cell ends behind the gap (cell 221 nm)", lambda n: ((n, 1), (S, G), (L_, g_))),
       ("the bit shifts half of its stretch (68 nm next to the contact)", lambda n: ((n, 1, 1, 1), (S, S, G, S), (L_ / 2, L_ / 2, g_, L_))),
       ("the bit shifts half of its stretch (68 nm next to the gap)", lambda n: ((1, n, 1, 1), (S, S, G, S), (L_ / 2, L_ / 2, g_, L_))),
       ("the bit shifts the stretch and the gap (221 nm)", lambda n: ((n, n, 1), (S, G, S), (L_, g_, L_))),
       ("the bit shifts the whole cell", lambda n: ((n, n, n), (S, G, S), (L_, g_, L_)))]
out = dict(note="R4, geometry; meaning: r4_geometry.py", rows=[])
for name, geo in GEO:
    print(name)
    for q in ("source", "gate", "voltage"):
        row = dict(geometry=name, feed=q, D={}, ratio={})
        t = []
        for R in (0.0, 57.2, 100.0, 150.0, 200.0):
            d = []
            for a in (0.0, 0.26, 0.5):
                z = [answer(*geo(n), R * n ** -a / LC.ZU)[q] if geo(0.5)[0][0] == 0.5 else answer(*geo(n), R / LC.ZU)[q] for n in (0.8, 1.4)]     # the law counts the density next to the contact
                d.append(abs(z[1] - z[0]))
            row["D"]["%g" % R], row["ratio"]["%g" % R] = d[0], [d[1] / d[0], d[2] / d[0]]
            t.append("%g: %.4f" % (R, d[0]) + ("" if R == 0 else " (%.2f, %.2f)" % (d[1] / d[0], d[2] / d[0])))
        out["rows"].append(row)
        print("     %-8s" % q + " | ".join(t))
json.dump(out, open(os.path.join(HERE, "r4_geometry.json"), "w"), indent=1)
