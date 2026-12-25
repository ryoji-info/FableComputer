# -*- coding: utf-8 -*-
"""Test of the part of kin3.py that treats a strip which is not held (physics check of round 3, second subagent), against round 1's linear kinetic program (kin_arm.solve, another method and another code).
One arm A85S x 0.76, 353 K held, weak clock (0.01).  Strip without load: 123.5 mV per unit of density, 0.206 of the clock's voltage (p2_field.json).
In the linear program the strip that is not held is a stretch of 45.6 nm whose top gate gives way: its field stiffness grows from G_S to G_S + gam/E_F, and it is driven with 0.206 of the clock (top = 0.206) ; held: G_S and top = 0.
 (kin3 uses the mean of the density over the strip, the linear program the local density: over 46 nm of a crest nearly the same.)
Compared: wave of the strip read for each bit and for unequal bits, not held over held.
usage: python t_float_lin.py lin          (seconds)
       python t_float_lin.py run          (kin3, four rows, one to two minutes) ; then both are compared
printed: by the call to t_float_lin.out ; written: t_float_lin.json"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from a85 import A85, loss
from q2_lin import X

S, TAU, T = 0.76, 0.85, 353.0
F = {(r["strip_nm"], r["n"], r["gap_nm"], r["load_fF"]): r for r in json.load(open(os.path.join(HERE, "p2_field.json")))}
r0 = F[(46, 1, 0.0, 0.0)]
GAM, KC = r0["mV_per_unit_of_the_sum"], r0["clock_share"]
EF = ka.HBAR * 1e6 * np.sqrt(np.pi * 1e16) / ka.E
deg = lambda z: float(np.degrees(np.angle(z)))


def lin(b, held, gam=GAM, kc=KC):
    r = ka.arm(A85["len"], A85["si"][b], A85["so"][b], A85["lc"], W=686.0, T=T, scale=S)
    o = r.pop()
    slit, st = 10.0 * S, 60.0 * S
    r.append(dict(o, L=o["L"] - slit - st))
    r.append(dict(o, L=slit, top=0.0))
    r.append(dict(o, L=st, top=0.0 if held else kc, GB=o["GB"] + (0.0 if held else gam * 1e-3 / EF)))
    ex = [X(q["n"], T, 1.0, TAU, ka.TEE) for q in r]
    ex[0] += loss(1 + A85["si"][b], W=686.0, T=T, tau=TAU)
    out, pr = ka.solve(r, 1.0, "odd", T=T, tau=TAU, iso=True, extra=ex, nth=10, grade=4, full=True)
    x, h = pr["x"], pr["h"][:, 0]
    m = x >= x[-1] - st - 1e-9
    xs, hs = x[m], h[m]
    keep = np.concatenate([[True], np.diff(xs) > 1e-12])
    return complex(np.trapezoid(hs[keep], xs[keep]) / (xs[keep][-1] - xs[keep][0]))


L = {(h, b): lin(b, h) for h in (True, False) for b in (0, 1)}
res = dict(linear={("held" if h else "not_held") + "_bit%d" % b: [L[h, b].real, L[h, b].imag] for h in (True, False) for b in (0, 1)})
DL = {h: L[h, 1] - L[h, 0] for h in (True, False)}
print("strip not held: %.1f mV per unit of density = %.3f E_F, stiffness %.3f -> %.3f ; share of the clock %.3f" % (GAM, GAM * 1e-3 / EF, ka.G_S, ka.G_S + GAM * 1e-3 / EF, KC))
for h in (True, False):
    print("linear program, strip %-8s: bit 0 %.3f at %.1f, bit 1 %.3f at %.1f per clock ; wave for unequal bits %.3f at %.1f deg" % ("held" if h else "not held", abs(L[h, 0]), deg(L[h, 0]), abs(L[h, 1]), deg(L[h, 1]), abs(DL[h]), deg(DL[h])))
print("   not held over held: bit 0 %.3f, %+.1f deg ; bit 1 %.3f, %+.1f deg ; unequal bits %.3f, %+.1f deg" % (abs(L[False, 0] / L[True, 0]), deg(L[False, 0] / L[True, 0]), abs(L[False, 1] / L[True, 1]), deg(L[False, 1] / L[True, 1]), abs(DL[False] / DL[True]), deg(DL[False] / DL[True])))
if sys.argv[1] == "run":
    import torch
    torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "2")))
    from kin3 import Arm3
    A = 0.01
    rows = [dict(lam=0.0, A=A, group="h0", weight=1.0, gam=0.0, kc=0.0), dict(lam=1.0, A=A, group="h1", weight=1.0, gam=0.0, kc=0.0), dict(lam=0.0, A=A, group="f0", weight=1.0, gam=GAM, kc=KC), dict(lam=1.0, A=A, group="f1", weight=1.0, gam=GAM, kc=KC)]
    a = Arm3(rows, scale=S, tau=TAU, power=0.0, strip=[45.6, 7.6], dp=0.25, dt=0.005, dx=5.0, iso=True)
    o = a.run3(T_end=10.6)
    z = o["S"][:, -1] / A
    K = {(True, 0): z[0], (True, 1): z[1], (False, 0): z[2], (False, 1): z[3]}
    DK = {h: K[h, 1] - K[h, 0] for h in (True, False)}
    res["kin3"] = {("held" if h else "not_held") + "_bit%d" % b: [K[h, b].real, K[h, b].imag] for h in (True, False) for b in (0, 1)}
    for h in (True, False):
        print("kin3 (353 K held, clock 0.01), strip %-8s: bit 0 %.3f at %.1f, bit 1 %.3f at %.1f per clock ; wave for unequal bits %.3f at %.1f deg" % ("held" if h else "not held", abs(K[h, 0]), deg(K[h, 0]), abs(K[h, 1]), deg(K[h, 1]), abs(DK[h]), deg(DK[h])))
    q = [(abs(K[False, 0] / K[True, 0]), deg(K[False, 0] / K[True, 0])), (abs(K[False, 1] / K[True, 1]), deg(K[False, 1] / K[True, 1])), (abs(DK[False] / DK[True]), deg(DK[False] / DK[True]))]
    print("   not held over held: bit 0 %.3f, %+.1f deg ; bit 1 %.3f, %+.1f deg ; unequal bits %.3f, %+.1f deg ; %.0f s" % (*q[0], *q[1], *q[2], o["seconds"]))
    ql = [L[False, 0] / L[True, 0], L[False, 1] / L[True, 1], DL[False] / DL[True]]
    e = [abs(qk[0] * np.exp(1j * np.radians(qk[1])) / b - 1) for qk, b in zip(q, ql)]
    res["largest_difference_of_the_ratios"] = float(max(e))
    print("   the ratios of the two programs differ by at most %.3f" % max(e))
res["written"] = time.strftime("%Y-%m-%d %H:%M:%S")
json.dump(res, open(os.path.join(HERE, "t_float_lin.json" if sys.argv[1] == "run" else "t_float_lin_part1.json"), "w"), indent=1)
print("written", res["written"])
