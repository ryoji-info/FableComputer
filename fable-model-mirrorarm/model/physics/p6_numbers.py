# -*- coding: utf-8 -*-
"""P6: numbers for the outer components of a half adder (arithmetic, linear line for the power).
Everything per arm of the chosen design (half length 415 nm) and for widths of 0.686, 1 and 3 um."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from p1_contact import answer, loss
from p1_arm import ARMS

E, KB, EPS0 = 1.602176634e-19, 1.380649e-23, 8.8541878128e-12
C0 = 3.32 * EPS0 / 5e-9                                                    # F/m^2 of one 5-nm plate
N0 = 1e16                                                                  # 1/m^2
W0 = 2 * math.pi * 1e12
U0 = 58.31e-3                                                              # V (E_F/2)
KT = KB * 353
out = {}
print("plate 5 nm hBN: %.2f fF/um^2; 1e12 per cm^2 by plates: %.4f V" % (C0 * 1e3, E * N0 / C0))
own = {}
F1 = ka.F_of(1.0, 353.0)
# voltage on the top gate that moves the density of an S stretch by 1 when the sheet's own capacitance is counted: two plates, the S gate held: density n = C0 V/e * CQ/(CQ + 2 C0)
r = ka.G_S * F1
print("with the sheet's own capacitance (353 K): factor %.3f ; T = 0: %.3f" % ((1 + r) / r, (1 + ka.G_S) / ka.G_S))
fac = (1 + r) / r


def power(nm, s=1.0):
    """power per width that the sheet takes from the clock (linear, kinetic, with the strip's contact loss), per clock swing 1 squared, W/m; mean of the arm for unequal bits: half with bit 0 + half with bit 1"""
    ln, si, so, lc, gc = ARMS[nm]
    tot = 0
    for b in (0, 1):
        rg = ka.arm(ln, si[b], so[b], lc, scale=s)
        ex = [0.0] * len(rg)
        ex[0] = loss(1 + si[b])
        v, pr = ka.solve(rg, 1.0, "odd", drives=("V",), full=True, iso=True, extra=ex)
        # current of electrons at x: q(x) (density units x v_F); power = (1/2) Re( - integral of force x current ) = (w/2) Im sum U* h : work of the clock's potential on the density
        h = pr["h"][:, 0]
        U = np.array([-(1 + ka.G_S * F1) / F1 * rg[i]["top"] for i in pr["reg"]])
        x = pr["x"]
        # integral over x with the element weights: use trapezoid on the nodes (nodes repeat at the element ends)
        p = 0.5 * W0 * np.trapezoid((U * U0 * E) * np.imag(h) * N0, x * 1e-9)
        tot += abs(p)
    return tot


print("\nclock on the top gate, both halves driven against each other; I = w C0 A V per half (upper value: sheet at rest); P = power into the sheet (linear, kinetic, unequal bits, 0.85 ps)")
for nm, a, s in (("MC1", 0.155, 0.91), ("MC2", 0.165, 0.91), ("M0 c220", 0.14, 0.92), ("MC1", 0.40, 0.91)):
    p1 = power(nm, s)
    L = sum(ARMS[nm][0]) * s * 1e-9
    V = a * E * N0 / C0
    Vq = V * fac
    print("  %-8s clock %.3f, half length %.0f nm: gate %.0f mV by plates, %.0f mV with the sheet's capacitance" % (nm, a, L * 1e9, V * 1e3, Vq * 1e3))
    for W in (0.686e-6, 1e-6, 3e-6):
        I = W0 * C0 * L * W * Vq
        P = p1 * a * a * W
        # metal: gate 50 nm gold (4e-8 ohm m in a film), fed from one long edge: R_s W/(3 L)
        Rm = 4e-8 / 50e-9 * W / (3 * L)
        Pm = 2 * 0.5 * I * I * Rm
        A = 2 * L * W
        print("      W %.2f um: current per half %.2f mA, power into the sheet %.1f uW (%.1f kW/cm^2 while the burst lasts), lost in the two gate metals %.2f uW, charge per half %.2f fC, reactive |V I|/2 both halves %.0f uW" % (
            W * 1e6, I * 1e3, P * 1e6, P / A * 1e-7, Pm * 1e6, I / W0 * 1e15, Vq * I * 1e6))
        out["%s %.3f W%.3f" % (nm, a, W * 1e6)] = dict(V_plates=V, V=Vq, I=I, P=P, Pmetal=Pm)

print("\ndrivers of the S gates (one half): inner gate 255 x 0.91, outer 110 x 0.91 nm; the gate sees the sheet and the bottom gate at 5 nm each")
for W in (0.686e-6, 1e-6, 3e-6):
    for nm, dV in (("inner", 0.2384), ("inner", 0.2725 * 1.5 * fac), ("outer", 0.2725 * 0.9 * fac)):
        l = (255 if nm == "inner" else 110) * 0.91e-9
        C = 2 * C0 * l * W
        T = 1.48e-12
        print("   W %.2f um %s: C %.2f fF, step %.0f mV: charge %.2f fC, mean current over 1.48 ps %.2f mA, C V^2 x 69 GHz %.1f uW" % (W * 1e6, nm, C * 1e15, dV * 1e3, C * dV * 1e15, C * dV / T * 1e3, C * dV * dV * 69e9 * 1e6))

print("\nsettling of the mean density through the side contacts (W 0.686, two sides, R_c 150 ohm um, 353 K), half length 415 nm:")
for lc in (50e-9, 100e-9, 250e-9, 400e-9):
    W = 0.686e-6
    R = 150e-6 / (2 * lc)
    ctot = 2 * C0 * r / (1 + r) * 2 * 415e-9 * W                             # both plates in series with the quantum capacitance
    print("   contact %3.0f nm long: R %.0f ohm, C %.2f fF, R C %.2f ps ; current noise sqrt(4kT/R) %.1f pA/sqrt(Hz)" % (lc * 1e9, R, ctot * 1e15, R * ctot * 1e12, math.sqrt(4 * KT / R) * 1e12))
Q = E * N0 * (1.5 * 255e-9 - 0.9 * 110e-9) * 0.686e-6
print("charge that one half needs from bit 0 to bit 1 of MC1 (+1.5 under 255 nm, -0.9 under 110 nm, full lengths): %.2f fC, 1.48 ps -> %.2f mA through the side contacts, or %.0f mV over 300 ohm" % (Q * 1e15, Q / 1.48e-12 * 1e3, Q / 1.48e-12 * 300 * 1e3))
Q2 = E * N0 * (0.8 * 255e-9 - 0.45 * 110e-9) * 0.686e-6
print("the same for MC2 (+0.8, -0.45): %.2f fC, %.2f mA, %.0f mV" % (Q2 * 1e15, Q2 / 1.48e-12 * 1e3, Q2 / 1.48e-12 * 300 * 1e3))

print("\nthermal noise of the wave from equipartition: odd wave of the whole arm, energy kT/2 in the density")
for W in (0.686e-6, 1e-6, 3e-6):
    A = 830e-9 * W
    ceff = 2 * C0 * r / (1 + r)                                              # F/m^2 per electrochemical volt
    # h(x) = a sin: energy (1/2) (e n0 a)^2/ceff * A/2 = kT/2
    a = math.sqrt(2 * KT * ceff / A) / (E * N0)
    print("   W %.2f um: rms size %.4f of the rest density over the whole band (both quadratures: one amplitude at one time)" % (W * 1e6, a))

print("\nreading: wave of size 0.155 x 3.9 = 0.60 (kinetic D) and 0.2, as voltage of the sheet's electric potential at the crest (gates held): dphi = e n0 a/(2 C0)")
for a in (0.60, 0.2):
    V = a * E * N0 / (2 * C0)
    ZL = 1 / (W0 * 2 * C0 * 110e-9 * 0.686e-6)
    print("   size %.2f: %.0f mV; as a source behind the capacitance of a 110-nm strip over a 0.686-um sheet (one plate): |Z| = %.0f ohm" % (a, V * 1e3, 2 * ZL))
print("noise of an ideal matched read at 353 K in a window T_w: kT B with B = 1/(2 T_w): " + ", ".join("%.1f ps: %.1f nW" % (t, KT / (2 * t * 1e-12) * 1e9) for t in (0.5, 1.0, 3.0, 5.0)))
for Tn in (353, 3000, 5000):
    print("   receiver noise temperature %d K, window 1 ps and 3 ps: noise power %.1f and %.1f nW" % (Tn, KB * Tn / (2 * 1e-12) * 1e9, KB * Tn / (2 * 3e-12) * 1e9))

print("\nphase: 10 degrees at 1 THz = %.1f fs = %.1f um of line at c/2 (eps_eff 4), %.1f um at c/1.7" % (1e15 / 36 * 1e-12, 1e6 * 3e8 / 2 * (1 / 36) * 1e-12, 1e6 * 3e8 / 1.7 * (1 / 36) * 1e-12))

print("\nheat: flux through 5 nm of hBN (2 to 5 W/mK), interface 1e-8 to 2e-8 m^2 K/W, spreading into silicon (150 W/mK) or 300 nm of SiO2 (1.4 W/mK)")
for P, W in ((20e-6, 0.686e-6), (100e-6, 3e-6)):
    A = 830e-9 * W
    fl = P / A
    print("   %.0f uW in %.2f um^2 = %.2f kW/cm^2: hBN %.2f to %.2f K, one interface %.2f to %.2f K, spreading in Si %.2f K, through 300 nm SiO2 %.1f K" % (
        P * 1e6, A * 1e12, fl * 1e-7, fl * 5e-9 / 5, fl * 5e-9 / 2, fl * 1e-8, fl * 2e-8, P / (2 * 150 * math.sqrt(A)), fl * 300e-9 / 1.4))
HB = 1.054571817e-34


def heat(T):
    """electronic heat capacity per area of graphene at density 1e12 (exact Dirac bands), J/(m^2 K)"""
    from scipy.integrate import quad

    def en(T):
        mu = ka.mu_of(1.0, T) * 2 * U0 * E
        g = 2 / (math.pi * (HB * 1e6) ** 2)
        b = KB * T
        f = lambda x, m: x * x / (1 + math.exp(min(700.0, x - m)))
        return g * b ** 3 * (quad(f, 0, 80, args=(mu / b,), limit=400)[0] + quad(f, 0, 80, args=(-mu / b,), limit=400)[0])
    return (en(T + 2) - en(T - 2)) / 4, en(T)


print("\nelectron temperature in the burst (all friction heat first in the electrons, cooling to the lattice with one time t_c, steady state): energy(T_e) = energy(353) + P t_c")
c, e0 = heat(353.0)
print("   heat capacity at 353 K %.2e J/(m^2 K), at 600 K %.2e" % (c, heat(600.0)[0]))
from scipy.optimize import brentq
for P in (1e7, 2e7, 3.4e7, 5e7, 1e8):
    print("   %.1f kW/cm^2: " % (P * 1e-7) + ", ".join("t_c %.1f ps: %.0f K" % (t, brentq(lambda T: heat(T)[1] - e0 - P * t * 1e-12, 354, 3000)) for t in (1.0, 2.5, 5.0)))
json.dump(out, open(os.path.join(HERE, "p6_numbers.json"), "w"), indent=1)
