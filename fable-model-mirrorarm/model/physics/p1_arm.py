# -*- coding: utf-8 -*-
"""P1: the mirrored arm in the kinetic picture (353 K, linear, no drift) beside the plan's fluid model (lane C's linear program with its 10-nm edges).
Output per arm: sizes and phases of the two bit waves per unit clock (form V), D, the odd and even resonances as poles, all against a common scale of the lengths.
usage: python p1_arm.py main | scale | parts"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror"))
import fluid_arm as fl
import kin_arm as ka
import lin
import par

C, MAIN = (255.0, 50.0, 110.0), (136.056, 85.290, 136.056)
#        name        lengths  Si            So            l_c    g_c
ARMS = {"M0 none": (MAIN, (-0.2, 0.4), (0.0, 0.0), 0.0, 0.0), "M0 c50": (MAIN, (-0.2, 0.4), (0.0, 0.0), 50.0, 0.1650), "M0 c220": (MAIN, (-0.2, 0.4), (0.0, 0.0), 220.0, 0.7258),
        "MC1": (C, (-0.5, 1.0), (1.0, 0.1), 250.0, 0.8248), "MC2": (C, (-0.3, 0.5), (0.5, 0.05), 250.0, 0.8248), "MC3": (C, (-0.3, 1.0), (1.0, 0.1), 250.0, 0.8248)}
# start values for the poles: the peaks of mirror\t10_modes.log (MC3: between them)
PEAK = {"M0 none": dict(odd=(0.975, 1.066), even=(2.028, 2.060)), "M0 c50": dict(odd=(0.975, 1.066), even=(2.028, 2.060)), "M0 c220": dict(odd=(0.978, 1.069), even=(2.028, 2.060)),
        "MC1": dict(odd=(0.711, 0.985), even=(1.65, 1.948)), "MC2": dict(odd=(0.786, 0.930), even=(1.684, 1.848)), "MC3": dict(odd=(0.74, 0.985), even=(1.67, 1.948))}
T0 = time.time()


def near(fun, f0):
    """the pole nearest to f0: Muller from several starts, kept only if it lies within 30 % of f0 and decays"""
    best = None
    for q in (0.12, 0.2, 0.3, 0.05):
        for m in (1.0, 0.95, 1.05):
            try:
                z = ka.pole(fun, f0 * m - 1j * q * f0)
            except (ZeroDivisionError, OverflowError, FloatingPointError, np.linalg.LinAlgError):
                continue
            if np.isfinite(z) and abs(z.real / f0 - 1) < 0.3 and -1.2 * f0 < z.imag < 0:
                if best is None or abs(z - f0) < abs(best - f0) - 1e-4:
                    best = z
                if abs(z.real / f0 - 1) < 0.12 and abs(z.imag) < 0.3 * f0:
                    return z
    return best if best is not None else complex(np.nan, np.nan)


def fluid(name, bit, f, left="odd", scale=1.0, dx=0.002, clock=None):
    ln, si, so, lc, gc = ARMS[name]
    c = lin.Half(si[bit], so[bit], [v * scale for v in ln], gc * scale, lc * scale, clock=clock or dict(T=1.0), form="V", dx=dx, half_top=left == "odd")
    s = np.conj(-2j * np.pi * par.F0 * complex(f))                       # exp(-i w t) here, exp(s t) there: take the conjugate answer
    return complex(np.conj(c.answer(s, left)["y"][0]))


def kin(name, bit, f, left="odd", scale=1.0, T=353.0, drives=("V",), exchange=1.0, contact=True, **kw):
    ln, si, so, lc, gc = ARMS[name]
    r = ka.arm(ln, si[bit], so[bit], lc if contact else 0.0, scale=scale, T=T, exchange=exchange)
    v = ka.solve(r, f, left, T=T, drives=drives, **kw)
    return complex(v[0]) if len(drives) == 1 else v


def two(fun, f=1.0, **kw):
    a, b = fun(0, f, **kw), fun(1, f, **kw)
    return a, b, abs(b - a)


def show(z):
    return "%.3f at %6.1f" % (abs(z), math.degrees(np.angle(z)))


if __name__ == "__main__":
    job = sys.argv[1]
    out = {}
    if job == "main":
        print("volt that asks for a swing 1 over an S stretch at density 1 (top gate, own capacitance of the sheet in; E_F/2 = 58.3 mV): model %.1f mV, kinetic 353 K %.1f mV, kinetic 0 K %.1f mV of potential energy in the sheet" % (
            58.31 * 2 * (1 + ka.G_S) ** 2 / (1 + 2 * ka.G_S), 58.31 * (1 + ka.G_S * ka.F_of(1.0, 353.0)) / ka.F_of(1.0, 353.0), 58.31 * (1 + ka.G_S)))
        for nm in ARMS:
            A = two(lambda b, f: fluid(nm, b, f, dx=0.0008))
            K = two(lambda b, f: kin(nm, b, f))
            K0 = two(lambda b, f: kin(nm, b, f, T=0.0))
            H = two(lambda b, f: complex(fl.solve(ka.arm(ARMS[nm][0], ARMS[nm][1][b], ARMS[nm][2][b], ARMS[nm][3]), f, kind="hydro", mom=True)[0]))
            r = dict(model=[[z.real, z.imag] for z in A[:2]], kinetic_353=[[z.real, z.imag] for z in K[:2]], kinetic_0=[[z.real, z.imag] for z in K0[:2]], D=dict(model=A[2], kinetic_353=K[2], kinetic_0=K0[2], hydro=H[2]))
            print("%-8s model   bit 0 %s  bit 1 %s  apart %5.1f  D %.3f" % (nm, show(A[0]), show(A[1]), math.degrees(np.angle(A[1] / A[0])), A[2]))
            print("         kinetic bit 0 %s  bit 1 %s  apart %5.1f  D %.3f = %.2f of the model   (0 K: %.3f; fluid with frequent collisions, 353 K, abrupt edges: %.3f)" % (show(K[0]), show(K[1]), math.degrees(np.angle(K[1] / K[0])), K[2], K[2] / A[2], K0[2], H[2]), flush=True)
            # poles (odd: driven by the top gate; even: driven by the inner S gate)
            P = {}
            for left in ("odd", "even"):
                for b in (0, 1):
                    f0 = PEAK[nm][left][b]
                    ck = dict(T=1.0) if left == "odd" else dict(Si=1.0)
                    dr = ("V",) if left == "odd" else ("Si",)
                    zm = near(lambda f: fluid(nm, b, f, left, clock=ck), f0)
                    zk = near(lambda f: kin(nm, b, f, left, drives=dr, nth=10, grade=5), zm.real * 0.88)
                    P["%s bit %d" % (left, b)] = dict(model=[zm.real, zm.imag], kinetic=[zk.real, zk.imag])
                    print("         %-4s bit %d: pole of the model %.3f THz, decay time of the size %.2f ps, Q %.1f | kinetic %.3f THz, %.2f ps, Q %.1f | ratio of the frequencies %.3f" % (
                        left, b, zm.real, -1 / (2 * math.pi * zm.imag), -zm.real / 2 / zm.imag, zk.real, -1 / (2 * math.pi * zk.imag), -zk.real / 2 / zk.imag, zk.real / zm.real), flush=True)
            r["poles"] = P
            out[nm] = r
            json.dump(out, open(os.path.join(HERE, "p1_arm_main.json"), "w"), indent=1)
    if job == "scale":
        for nm in ("M0 c220", "MC1", "MC2", "MC3"):
            rows = []
            A = two(lambda b, f: fluid(nm, b, f))
            for s in np.arange(0.76, 1.0601, 0.02):
                K = two(lambda b, f: kin(nm, b, f, scale=float(s), nth=12, grade=5))
                rows.append([float(s), abs(K[0]), abs(K[1]), math.degrees(np.angle(K[1] / K[0])), K[2]])
            rows = np.array(rows)
            i = int(np.argmax(rows[:, 4]))
            j = slice(max(0, i - 1), i + 2)
            p = np.polyfit(rows[j, 0], rows[j, 4], 2)
            best = -p[1] / 2 / p[0]
            out[nm] = dict(rows=rows.tolist(), best_scale=best, best_D=float(np.polyval(p, best)), D_model=A[2])
            print("%-8s D of the model at the plan's lengths %.3f.  Kinetic, all lengths times s:" % (nm, A[2]))
            for q in rows:
                print("     s %.2f  sizes %.3f %.3f  apart %5.1f  D %.3f  (%.2f of the model)" % (*q, q[4] / A[2]))
            print("     largest D %.3f at s = %.3f, %.2f of the model's" % (out[nm]["best_D"], best, out[nm]["best_D"] / A[2]), flush=True)
            json.dump(out, open(os.path.join(HERE, "p1_arm_scale.json"), "w"), indent=1)
    print("time %.0f s" % (time.time() - T0))
