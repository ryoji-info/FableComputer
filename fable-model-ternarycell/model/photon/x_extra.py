# -*- coding: utf-8 -*-
"""x_extra.py (lane photon, Part VIII): two loose ends of the check.
 1  the record's "0.2 to 0.5 %" (one count changes the sheet's absorption at 1.55 um): over which densities and temperatures does it hold?
 2  another way to wire the two strips to the modulator: both strips on every slot (each slot sees twice the voltage, each strip four times the slot's capacitance)
Label: design arithmetic (one program).  written: x_extra.json ; usage: PY_VENV -B -X utf8 x_extra.py > x_extra.out"""
import json
import math
import os
import time

import numpy as np

import photlib as P

OUT = dict(made_by="lane photon, x_extra.py", label="design arithmetic (one program)", time=time.strftime("%Y-%m-%d %H:%M:%S"))
HV = 1.054571817e-34 / P.QE * 1e6
E = np.linspace(0, 3.0, 30001)
fd = lambda x: 1 / (np.exp(np.clip(x, -700, 700)) + 1)


def share(n, T):
    kT = P.KB * T / P.QE
    a, b = 0.0, 1.5
    for _ in range(50):
        m = (a + b) / 2
        y = 2 * E / (math.pi * HV ** 2) * (fd((E - m) / kT) - fd((E + m) / kT))
        q = float(np.sum((y[1:] + y[:-1]) / 2) * (E[1] - E[0]))
        a, b = (m, b) if q < n else (a, m)
    e = P.HNU / P.QE / 2
    return float(fd((-e - m) / kT) - fd((e - m) / kT))


print("extra checks of lane photon", OUT["time"])
print("\n1. change of the absorption by one count, %, density under the strip in units of 1e12 per cm2")
rows = []
for step, nm in ((0.5556, "0.85 ps"), (0.3747, "0.40 ps")):
    for n0 in (0.8, 1.2, 2.0, 2.5, 3.0):
        r = []
        for T in (353, 568, 619, 726, 800):
            r.append(100 * (share((n0 - step / 2) * 1e16, T) - share((n0 + step / 2) * 1e16, T)) / share(n0 * 1e16, T))
        rows.append(dict(friction=nm, density=n0, change_percent_at_353_568_619_726_800_K=r))
        print("   %s, density %.1f: %s at 353, 568, 619, 726, 800 K" % (nm, n0, ", ".join("%.2f" % x for x in r)))
OUT["absorption"] = rows

print("\n2. both strips on every slot, tap of 4 cells")
w = []
for dev in (P.HENI, P.CLASS40):
    for t in P.PS:
        L, C = P.geometry(4)
        c = dev["c_slot"] * L
        s1, s2 = C / (C + c), C / (C + 4 * c)
        p1, p2 = s1 * P.action(t, s1), 2 * s2 * P.action(t, s2)
        w.append(dict(modulator=dev["name"], friction_ps=t, phase_gain=p2 / p1, light_less_by=(p2 / p1) ** 2))
        print("   %-10s %s ps: phase %.2f times, light %.2f times less" % (dev["name"].split(" (")[0], t, p2 / p1, (p2 / p1) ** 2))
OUT["both_strips_on_every_slot"] = w
json.dump(OUT, open(os.path.join(P.HERE, "x_extra.json"), "w", encoding="utf-8"), indent=1)
print("\nwritten", time.strftime("%Y-%m-%d %H:%M:%S"))
