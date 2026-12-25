# -*- coding: utf-8 -*-
"""Second sitting: the area rule against runs.
Rule (by hand): per pass of the middle an end that keeps the density adds ln[(c+u)/(c-u)] to the logarithm of the wave's area; a 1-THz wave of a cell with one node passes twice per period (1 ps), a 0.5-THz wave of the cell twice as long once per ps.
So the flow needed at the middle is at least  u_min = c tanh(Lambda/4)  (1 THz)  and  c tanh(Lambda/2)  (0.5 THz), Lambda = loss per ps: 0.588 or 1.250 (friction alone), or the full loss of the passive cell (with viscosity).
(1) u_min against the largest speed at the onsets found.
(2) the cleanest cell: stiffness K the same everywhere (no steps; stack_g is patched in memory only), closed / head kept / density kept, pump 0 to 0.35: the rate of the closed cell and of the head-keeping one must stay below -0.588.
usage: s27_rule.py <m>"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import half
from half import *

HERE = os.path.dirname(os.path.abspath(__file__))
m = int(sys.argv[1])
out = dict(speeds=[], uniform=[])
s5 = json.load(open(os.path.join(HERE, "s5_holdscan_m3.json")))
s22 = json.load(open(os.path.join(HERE, "s22_half_m4.json")))
for st, ln in (((2, 2, 2), PART5), ((5, 5, 5), MAIN)):
    c = float(np.sqrt(K_of(np.ones(1), stack_g(st)[0]))[0])
    print("%s: wave speed over an S stretch %.4f (%.3f v_F)" % (st, c, c / CEIL))
    for tps in (0.85, 0.40):
        lam = -rates([dict(stack=st, len=ln, form="P", tau=TAU * tps / 0.85, hold=0.0, dr=[])], m)[0]["rate"]
        fr = 1 / (2 * TAU * tps / 0.85 * F0)
        out["speeds"].append(dict(stack=st, tau_ps=tps, f_bit=1.0, c=c, loss=lam, friction=fr, u_friction=c * np.tanh(fr / 4), u_full=c * np.tanh(lam / 4)))
        print("  1 THz, %.2f ps: loss %.3f per ps (friction alone %.3f); flow needed at the middle: %.3f (friction alone), %.3f (full loss)" % (tps, lam, fr, c * np.tanh(fr / 4), c * np.tanh(lam / 4)))
    f = 1.9 if st == (2, 2, 2) else 2.0
    for tps in (0.85, 0.40):
        lam = -rates([dict(stack=st, len=tuple(f * v for v in ln), form="P", tau=TAU * tps / 0.85, hold=0.0, dr=[])], m)[0]["rate"]
        fr = 1 / (2 * TAU * tps / 0.85 * F0)
        out["speeds"].append(dict(stack=st, tau_ps=tps, f_bit=0.5, c=c, loss=lam, friction=fr, u_friction=c * np.tanh(fr / 2), u_full=c * np.tanh(lam / 2)))
        print("  0.5 THz (cell x %.1f), %.2f ps: loss %.3f per ps (friction alone %.3f); flow needed: %.3f, %.3f" % (f, tps, lam, fr, c * np.tanh(fr / 2), c * np.tanh(lam / 2)))

keep = half.stack_g
half.stack_g = lambda st: (lambda g: (g[0], g[0], g[2], g[2]))(keep(st))
P = [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35]
for st, ln in (((2, 2, 2), PART5), ((5, 5, 5), MAIN)):
    c = float(np.sqrt(K_of(np.ones(1), keep(st)[0]))[0])
    L = c / (4 * F0) * LU                                             # a quarter of a wavelength without corrections
    for name, kw in (("closed", {}), ("head kept", dict(hold=0.0, head=(1.0, 1.0))), ("density kept", dict(hold=0.0))):
        for tps in (0.85, 0.40):
            q = rates([dict(stack=st, len=(0.4 * L, 0.2 * L, 0.4 * L), form="P", tau=TAU * tps / 0.85, dr=pump(p), **kw) for p in P], m, nper=24, last=6)
            out["uniform"].append(dict(stack=st, tau_ps=tps, end=name, L=L, scan=[dict(p=p, **r) for p, r in zip(P, q)]))
            print("uniform K, %s, half length %.0f nm, %.2f ps, %-12s: %s   (friction alone %.3f)" % (st, L, tps, name, " ".join("%.2f:%+.3f(%.2f)%s" % (p, r["rate"], r["urun"], "D" if r["dead"] else "") for p, r in zip(P, q)), -1 / (2 * TAU * tps / 0.85 * F0)), flush=True)
half.stack_g = keep
json.dump(out, open(os.path.join(HERE, "s27_rule_m%d.json" % m), "w"), indent=0, default=float)
