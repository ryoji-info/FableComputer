# -*- coding: utf-8 -*-
"""R4, the rest of the difference: what the 10-nm density step does in the model (reference subagent, second part, 23 December 2026).
The flow q is the same on both sides of the step, so the fluid speed u = q/h changes inside it and the viscous stress P = nu^ h du/dx takes energy out:
     R_step = nu^ integral of m h_s'^2 / h_s^3 dx ,     nu^ = nu0/(1 + s tau_ee)          (for the energy-true form of the stress, step short against the wave)
Test: the simpler line with sharp steps, clock through the top gate (A2 of r4_chain.py), plus R_step in series at the edge of the bit gate, against the cell with the smooth step (A3).
Also: how R_step goes with the width of the step (it grows as 1/width, so a sharp step is not the limit of a narrow one).  Writes r4_step.json."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lin_cell as LC
import lin_swing as LS

S1 = 1j * LC.W0
DEN, LEV = (0.80, 1.40), (-0.20, 0.40)


def r_step(sig, width=1.0):
    x = np.linspace(-20, 20, 40001) * LC.WE * width
    h = 1 + sig * 0.5 * (1 - np.tanh(x / (LC.WE * width)))
    hx = np.gradient(h, x)
    return LC.NU0 / (1 + S1 * LC.TEE) * np.trapezoid(np.sqrt(h) * hx ** 2 / h ** 3, x)


def line(n1, Zs, Rs, gate=True):
    ns, gs, Ls = (n1, 1, 1), (LC.G_S, LC.G_G, LC.G_S), (LC.LS, LC.LG, LC.LS)
    A = np.eye(2, dtype=complex)
    mK, pre = [], []
    for i, (n, g, L) in enumerate(zip(ns, gs, Ls)):
        K, m = float(LC.K_of(n, g)), math.sqrt(n)
        z, y = m / n * (S1 + 1 / LC.TAU), S1 / (m / n * (K * n + S1 * LC.NU0 / (1 + S1 * LC.TEE)))
        k, Zc = np.sqrt(z * y), np.sqrt(z / y)
        if i == 1:
            A = A @ np.array([[1, Rs], [0, 1]])
        pre.append(A)
        mK.append(m * K)
        A = A @ np.array([[np.cosh(k * L), Zc * np.sinh(k * L)], [np.sinh(k * L) / Zc, np.cosh(k * L)]])
    VL = 1 / (A[0, 0] + Zs * A[1, 0])
    if not gate:
        return mK[0] * VL / mK[-1]
    e = mK[0] + sum((pre[i][0, 0] + Zs * pre[i][1, 0]) * (mK[i] - mK[i - 1]) for i in (1, 2))
    return (e * VL - mK[-1]) / mK[-1]


out = dict(note="R4, density step; meaning: r4_step.py", R_step_ohm_um={}, rows=[])
for w in (0.25, 0.5, 1.0, 2.0, 4.0):
    v = [complex(r_step(s, w)) * LC.ZU for s in LEV]
    out["R_step_ohm_um"]["%g nm" % (10 * w)] = [[q.real, q.imag] for q in v]
    print("step %4.1f nm: loss of the step as a series impedance, bit 0 %.1f%+.1fi, bit 1 %.1f%+.1fi ohm um" % (10 * w, v[0].real, v[0].imag, v[1].real, v[1].imag))
rs = [complex(r_step(s)) for s in LEV]
cells = [LS.CellW(s, 0.0, ("uniform", "end"), passive_stress=True) for s in LEV]
for R in (0.0, 57.2, 100.0, 150.0, 200.0):
    t = []
    for name in ("sharp step", "sharp step + R_step", "smooth step"):
        d = []
        for a in (0.0, 0.26, 0.5):
            z = []
            for b in (0, 1):
                Zs = R * DEN[b] ** -a / LC.ZU
                z.append(complex(cells[b].clock(S1, Zs, "pres")[0][0, 0]) if name == "smooth step" else line(DEN[b], Zs, rs[b] if "+" in name else 0.0))
            d.append(abs(z[1] - z[0]))
        t.append("%s: %.4f (%.2f, %.2f)" % (name, d[0], d[1] / d[0], d[2] / d[0]))
        out["rows"].append(dict(R=R, what=name, D=d[0], ratio=[d[1] / d[0], d[2] / d[0]]))
    print("R %5.1f  " % R + " | ".join(t))
json.dump(out, open(os.path.join(HERE, "r4_step.json"), "w"), indent=1)
