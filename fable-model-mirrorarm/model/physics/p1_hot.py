# -*- coding: utf-8 -*-
"""P1 and P6(e): electron temperature of each arm in the burst, bit by bit, and what it does to D.
Steady state of the burst.  Heat in: the power the sheet takes from the clock (linear, kinetic, thermal part in, at the temperature itself).
Heat out: (1) to the lattice and the hBN with one time t_c:  [e(T) - e(353 K)] x area / t_c ;  (2) with the electrons through the two side contacts:  L0 (T^2 - T_lead^2)/(2 R)  (Wiedemann and Franz, R = R_c/(2 l_c)).
One temperature for the whole arm: in 2.5 ps electron heat spreads over sqrt(v^2 tau/2 x 2.5 ps) = 1.0 um, more than the half length.
The gate voltage is kept (a clock of size 1 is defined at 353 K).  Friction time 0.85 ps kept, collisions 0.083 ps x (353/T)^2."""
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from p1_arm import ARMS
from p1_contact import loss
from p1_thermal import X, weights

E, KB, HB = ka.E, ka.KB, ka.HBAR
L0, T0, W, U0 = 2.443e-8, 353.0, 0.686e-6, 58.31e-3
w0 = 2 * math.pi * 1e12
u1 = lambda T: 1 / ka.F_of(1.0, T) + ka.G_S


def energy(n, T):
    """J/m^2 of the electrons (measured from the neutral point), density n"""
    ef = HB * 1e6 * math.sqrt(math.pi * n * 1e16)
    return n * 1e16 * ef / (1.5 * weights(n, T)[1])


def arm(nm, b, s, T, tau=ka.TAU):
    """answer per clock and power (W, both halves, per clock squared) at the electron temperature T"""
    ln, si, so, lc, gc = ARMS[nm]
    T = round(T, 1)
    rg = ka.arm(ln, si[b], so[b], lc, scale=s, T=T)
    tee = ka.TEE * (T0 / T) ** 2
    ex = [X(r["n"], T, 1.0, tau, tee) for r in rg]
    ex[0] += loss(1 + si[b])
    v, pr = ka.solve(rg, 1.0, "odd", T=T, tau=tau, tee=tee, drives=("V",), full=True, iso=True, extra=ex, nth=10, grade=4)
    g = u1(T0) / u1(T)
    top = np.array([rg[i]["top"] for i in pr["reg"]])
    p = 0.5 * w0 * abs(np.trapezoid(u1(T) * top * U0 * E * np.imag(pr["h"][:, 0]) * 1e16, pr["x"] * 1e-9))
    return complex(v[0]) * g, 2 * p * g * g * W, rg


def temperature(nm, b, s, A, tc, cont=True, tau=ka.TAU, share=1.0):
    ln, si, so, lc, gc = ARMS[nm]
    R = 150e-6 / (2 * lc * s * 1e-9)
    T = T0
    for _ in range(12):
        y, p, rg = arm(nm, b, s, T, tau)
        P = p * A * A * share
        e = lambda T: sum(2 * r["L"] * 1e-9 * W * energy(r["n"], T) for r in rg)
        e0 = e(T0)
        out = lambda T: (e(T) - e0) / (tc * 1e-12) + (L0 * (T * T - T0 * T0) / (2 * R) if cont else 0.0)
        Tn = brentq(lambda T: out(T) - P, T0, 4000.0) if P > 0 else T0
        if abs(Tn - T) < 1.0:
            T = Tn
            break
        T = 0.5 * (T + Tn)
    y, p, rg = arm(nm, b, s, T, tau)
    qc = L0 * (T * T - T0 * T0) / (2 * R) if cont else 0.0
    return T, y, p * A * A * share, qc


if __name__ == "__main__":
    deg = lambda z: math.degrees(np.angle(z))
    res = {}
    print("electrons' heat capacity check at 353 K, density 1: %.2e J/(m^2 K)" % ((energy(1.0, 355.0) - energy(1.0, 351.0)) / 4))
    for tau in (0.85, 0.40):
        for nm, A, scales in (("MC1", 0.155, (0.81, 0.91)), ("MC2", 0.165, (0.75, 0.91)), ("M0 c220", 0.140, (0.86, 0.92))):
            for s in scales:
                z = [arm(nm, b, s, T0, tau)[0] for b in (0, 1)]
                d0 = z[1] - z[0]
                print("%-8s lengths x %.2f, clock %.3f, friction time %.2f ps: electrons at 353 K: D %.2f per clock at %.0f deg, bits apart %.0f deg" % (nm, s, A, tau, abs(d0), deg(d0), deg(z[1] / z[0])), flush=True)
                for tc, cont in ((1.0, True), (2.5, True), (2.5, False), (5.0, True)):
                    a = [temperature(nm, b, s, A, tc, cont, tau) for b in (0, 1)]
                    d = a[1][1] - a[0][1]
                    print("      cooling %.1f ps%s: bit 0 %.0f K (%.1f uW, %.1f through the contact), bit 1 %.0f K (%.1f uW, %.1f through the contact) ; D %.2f at %.0f deg (turned by %.0f), bits apart %.0f deg" % (
                        tc, "" if cont else ", no heat through the contact", a[0][0], a[0][2] * 1e6, a[0][3] * 1e6, a[1][0], a[1][2] * 1e6, a[1][3] * 1e6, abs(d), deg(d), deg(d / d0), deg(a[1][1] / a[0][1])), flush=True)
                    res["%s x%.2f tau%.2f tc%.1f %s" % (nm, s, tau, tc, "contact" if cont else "no contact")] = dict(T=[a[0][0], a[1][0]], P=[a[0][2], a[1][2]], Pc=[a[0][3], a[1][3]], D=abs(d), angle=deg(d), D353=abs(d0), angle353=deg(d0))
                    json.dump(res, open(os.path.join(HERE, "p1_hot.json"), "w"), indent=1)
