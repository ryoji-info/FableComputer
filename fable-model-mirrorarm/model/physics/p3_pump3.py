# -*- coding: utf-8 -*-
"""P3: the pump at 2 f in the kinetic picture with the plan's side contact (220 nm x 0.88, 150 ohm um) at the middle.  Same cell, seed and reading of the decay as p3_pump2.py.
Electrons that leave through the contact take their own momentum with them; X is the strip's extra loss of momentum (p1_contact.out: 0.279 per ps at the rest density)."""
import json, math, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_nl2 as k2
from p3_pump2 import slope, MAIN
T0 = time.time()
fs = (0.98, 1.02, 1.06, 1.10)
rows, om = [], []
for A in (0.0, 0.025, 0.05):
    for f in fs:
        rows.append(dict(si=0.0, so=0.0, A=0.0, AP=A, X=0.279))
        om.append(2 * math.pi * f)
om = np.array(om)[:, None]
a = k2.Arms(rows, MAIN, scale=0.88, lc=220.0)
AP = a.AP
a.drive = lambda t: (0.0 * om, AP * min(max(t / 1.5, 0.0), 1.0) * np.sin(2 * om * t))
rec = []
a.w = a.w * (1 + 1e-3 * np.sin(math.pi * a.x / 2 / a.x[-1]))[None, :, None]
for _ in range(int(19.8 / a.dt)):
    t = a.t
    n = a.step()
    rec.append((t, 0.5 * (n[:, -1] - n[:, 0]), 0.5 * (n[:, -1] + n[:, 0]) - 1.0))
t, y, e = np.array([r[0] for r in rec]), np.array([r[1] for r in rec]), np.array([r[2] for r in rec])
last = t > t[-1] - 2.0
out = []
for i, r in enumerate(rows):
    f = om[i, 0] / 2 / math.pi
    out.append(dict(AP=r["AP"], f=f, rate=slope(t, y[:, i], f), even=float(np.abs(e[last, i]).max())))
    print("kinetic, side contact 220 nm: pump %.3f at 2 x %.2f THz: decay %.4f per ps, even wave %.3f" % (r["AP"], f, out[-1]["rate"], out[-1]["even"]), flush=True)
json.dump(out, open(os.path.join(HERE, "p3_pump3_kin.json"), "w"), indent=1)
print("time %.0f s" % (time.time() - T0))
