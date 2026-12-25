# -*- coding: utf-8 -*-
"""Q1: the two fluid laws for the final arm at a weak clock and at the nominal clock, and the second harmonic of test T4, with the design subagent's program core2.py (imported, not changed; constants replaced in memory only).
Variants:  plan  = as PLAN2 (viscosity and memory of collisions every 0.083 ps, stiffness of Part I's closed form)
           nu10  = collisions ten times more frequent (nu0/10, tau_ee/10)
           hyd   = nu10 and the stiffness that the kinetic equation has for very frequent collisions, m K = v_F^2 (1 + g m)/(2 m)  (then law G and the kinetic equation should be the same thing at the same lengths)
usage: python q1_fluid.py t4 | arm     (written: q1_fluid.json)"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from a85 import A85, DESIGN, M0, M220, deg

sys.path.insert(1, DESIGN)
import core
import core2
import par

NU, TE, KO = par.NU0, par.TEE, core.K_of
TU = 0.24735
T0 = time.time()


def variant(v):
    f = 1.0 if v == "plan" else 0.1
    for m in (core, core2):
        m.NU0, m.TEE = NU * f, TE * f
    core.K_of = (lambda hs, g1: core.VF2 * (1 + g1 * np.sqrt(hs)) / (2 * hs)) if v == "hyd" else KO
    core.MK1 = float(core.K_of(1.0, par.G_S))


def rows_of(d, clocks, taus):
    out, key = [], []
    for tau in taus:
        for A in clocks(tau) if callable(clocks) else clocks:
            for b in (0, 1):
                out.append(dict(A=A, form="V", len=d["len"], lc=d["lc"], gc=d["gc"], Si=d["si"][b], SoL=d["so"][b], SoR=d["so"][b], tau=tau / TU))
                key.append((tau, A, b))
    return out, key


def save(k, v):
    p = os.path.join(HERE, "q1_fluid.json")
    d = json.load(open(p)) if os.path.exists(p) else {}
    d[k] = v
    json.dump(d, open(p, "w"), indent=1)


def y2even(o):
    """2-THz density at the two walls, even part (har: middle, left, right)"""
    h = o["har"][:, -1]
    return np.abs(h[:, 1, 2] + h[:, 2, 2]) / 2


if __name__ == "__main__":
    job = sys.argv[1]
    if job == "t4":
        ck = (0.002, 0.02, 0.06, 0.10)
        rows = [dict(A=A, form="V", len=M0["len"], lc=0.0, gc=0.0, Si=0.0, SoL=0.0, SoR=0.0) for A in ck]
        for v in ("plan", "nu10", "hyd"):
            variant(v)
            for law in ("G", "M"):
                N = 100
                o = core2.run(rows, law=law, N=N, nslot=3, read_slots=(2,), reads=(38.864, 42.864), har=True, smooth=0.2 if v == "plan" else 0.05)
                e1, e2 = np.abs(o["Z"][:, 0, 1]), y2even(o)
                save("t4 %s %s" % (v, law), dict(clocks=ck, odd1=e1.tolist(), even2=e2.tolist(), R2=(e2 / e1 ** 2).tolist(), umax=o["umax"].tolist(), hmin=o["hmin"].tolist(), cells=N, dead=[None if np.isnan(q) else float(q) for q in o["dead"]]))
                print("T4 %-5s law %s: " % (v, law) + "  ".join("clock %.3f: odd %.5f even %.6f R2 %.4f" % q for q in zip(ck, e1, e2, e2 / e1 ** 2)) + "   %.0f s" % (time.time() - T0), flush=True)
    if job == "arm":
        for nm, d, cl, taus in (("A85", A85, lambda t: (0.005, 0.1, d["nominal"][t]), (0.85, 0.40)), ("M220", M220, lambda t: (0.005, 0.140), (0.85,))):
            rows, key = rows_of(d, cl, taus)
            for v in ("plan", "nu10", "hyd"):
                variant(v)
                for law in ("G", "M"):
                    N = 200 if v == "plan" else 100
                    o = core2.run(rows, law=law, N=N, nslot=1, reads=(38.864, 42.864), har=True, smooth=0.2 if v == "plan" else 0.05)
                    z, e2 = o["Z"][:, 0, 1], y2even(o)
                    res = []
                    for i in range(0, len(rows), 2):
                        tau, A, _ = key[i]
                        D = abs(z[i + 1] - z[i])
                        res.append(dict(tau=tau, A=A, D=D, D_over_A=D / A, z0=[z[i].real, z[i].imag], z1=[z[i + 1].real, z[i + 1].imag], u=o["umax"][i:i + 2].tolist(), hmin=o["hmin"][i:i + 2].tolist(), even2=e2[i:i + 2].tolist()))
                    save("%s %s %s" % (nm, v, law), dict(cells=N, rows=res))
                    for tau in taus:
                        r = [q for q in res if q["tau"] == tau]
                        w = r[0]["D_over_A"]
                        for q in r:
                            a0, a1 = complex(*q["z0"]), complex(*q["z1"])
                            print("%-5s %-5s law %s tau %.2f clock %.3f: sizes %.4f %.4f, apart %6.1f, D %.4f, D/clock %.3f (kept %.3f) ; speed %.3f %.3f = %.2f %.2f v_F ; density %.2f %.2f ; even 2 THz %.4f %.4f" % (
                                nm, v, law, tau, q["A"], abs(a0), abs(a1), deg(a1 / a0), q["D"], q["D_over_A"], q["D_over_A"] / w, *q["u"], q["u"][0] / core.VFM, q["u"][1] / core.VFM, *q["hmin"], *q["even2"]), flush=True)
                    print("      %.0f s" % (time.time() - T0), flush=True)
