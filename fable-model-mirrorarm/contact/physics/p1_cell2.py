# -*- coding: utf-8 -*-
"""Where does the difference between the kinetic line and the fluid line with a resistance come from: from the contact law or from the wave?
And how much does a contact damp the resonance?  Uses the solver of p1_cell.py.  NOT one of the cell codes.

Fluid line 1: the model's wave speeds (the ones without collisions, 1.401 and 1.530 v_F) plus viscosity.
Fluid line 2: the speed of a collision-dominated fluid, v_F sqrt((1 + C_q/C)/2), plus the same viscosity with memory.  At 1 THz and 0.083 ps
this line has the wave speed of the Boltzmann equation (within 1 %).  The resistance is the zero-frequency value of the contact in both.
"""
import contextlib
import io
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p1_cell import cell_kinetic, t_nom, CELL, VF, TAU, TEE
with contextlib.redirect_stdout(io.StringIO()):
    from p4_noise import Line
    from p1_table import F_of
    from p1_kinetic import collocation, UNIT, G0

fs = np.array([0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4]) * 1e12


def fluid2(F):
    c = Line(1.0)
    c.s = [VF * math.sqrt((1 + g * F) / 2) for _, g in CELL]
    c.l = [l / F for l in c.l]                                          # Drude weight at the temperature
    return c


print("A  answer at the drain / density asked for by the lead: kinetic against the two fluid lines (unshifted cell, no drift)")
for T in (0.0, 353.0):
    F = F_of(1.0, T)
    for Rn in (57.19, 100.0, 150.0, 200.0):
        t = t_nom(Rn)
        wl = 2 * math.pi * 1e9
        rlo, qlo = collocation(TAU * wl, TEE * wl, G0 * F, trans=t, X=0.0126, nel=16)
        Rdc = ((1 + rlo) / (1 - rlo) * (1 + 1j / (TAU * wl)) / qlo * UNIT / F).real
        k = np.array([cell_kinetic(f, trans=t, F=F)[0] for f in fs])
        a1, a2 = Line(1.0), fluid2(F)
        f1 = np.array([a1.transfer(f, Rdc * 1e-6)[0] for f in fs])
        f2 = np.array([a2.transfer(f, Rdc * 1e-6)[0] for f in fs])
        i = 5
        print("  T %3.0f K, contact %5.1f ohm um (zero frequency): |answer| at 0.6/0.8/1.0/1.2 THz: kinetic %s | line 1 %s | line 2 %s" % (
            T, Rdc, " ".join("%.3f" % abs(k[j]) for j in (1, 3, 5, 7)), " ".join("%.3f" % abs(f1[j]) for j in (1, 3, 5, 7)), " ".join("%.3f" % abs(f2[j]) for j in (1, 3, 5, 7))))
        print("        kinetic / line at 1 THz: line 1 %.3f, %+.1f deg; line 2 %.3f, %+.1f deg.   Largest difference of line 2 over 0.5-1.4 THz: %.1f %% in size, %.1f deg" % (
            abs(k[i] / f1[i]), math.degrees(np.angle(k[i] / f1[i])), abs(k[i] / f2[i]), math.degrees(np.angle(k[i] / f2[i])),
            100 * np.max(np.abs(np.abs(k / f2) - 1)), np.max(np.abs(np.degrees(np.angle(k / f2))))), flush=True)

print("\nB  damping of the resonance by the contact, by the rule of Bandurin et al. (2018), supplement Eq. 25: rate = (s/L) ln(1/|r|), added to 1/tau")
s, L, Z = 1.401e6, 357.402e-9, 102.0
w = 2 * math.pi * 1e12
# loss by viscosity: rate = nu_eff q^2 (energy), nu_eff = Re of v^2 tee/4/(1 - i w tee)
nu = VF ** 2 * TEE / 4 / (1 + (w * TEE) ** 2)
gv = nu * (w / s) ** 2
print("   without a contact: friction alone Q = %.1f, friction and viscosity Q = %.1f" % (w * TAU, w / (1 / TAU + gv)))
print("   R (ohm um)   reflected share of the wave's power   part kept in size, sign   contact rate (1/ps)   Q of the cell")
for R in (10, 20, 30, 45, 57.2, 65, 100, 150, 200):
    r = (R - Z) / (R + Z)
    g = s / L * math.log(1 / abs(r))
    print("   %6.1f       %.3f                                 %+.2f                     %5.2f                 %.2f" % (R, r * r, r, g / 1e12, w / (1 / TAU + gv + g)))
print("   (Q below about 1 means: no resonance.  The rule is meant for weak damping and is only a guide there.)")
print("   lifetimes measured at room temperature near 1e12 per cm^2 without metal at the ends: 0.4 to 1 ps (inverse amplitude rate). Q = w t/2 at 1 THz: %.1f to %.1f" % (w * 0.38e-12 / 2, w * 1.0e-12 / 2))
