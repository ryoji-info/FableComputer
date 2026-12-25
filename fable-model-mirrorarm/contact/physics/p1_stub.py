# -*- coding: utf-8 -*-
"""Can anything be better than a perfect metal contact at 1 THz?  A tuned stretch of sheet behind the source end ("stub"), far end closed.

No electron has to enter a metal at 1 THz, so the limit of the contact (57 to 66 ohm um) does not apply.  Two kinds:
  1  a stretch with the cell's own gates (5 nm above and below), held at AC ground;
  2  a stretch covered by the metal of a top contact, 0.33 nm away, without any current into the metal.
Kinetic equation (p1_cell.py), 1 THz, zero temperature, 1e12 per cm^2 everywhere.  The value is what the plan's law would need as Z_s (at the edge of the stub).
Test: kind 1 against the fluid line of p4_noise.py with the wave speed of the kinetic equation.
"""
import contextlib
import io
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p1_cell import solve, region, contact_from_r, fmt, G0, VF, TAU, TEE
with contextlib.redirect_stdout(io.StringIO()):
    from p4_noise import m0, n0, e

f1 = 1.0e12


def stub(L, G, tau, f=f1, left="mirror", tl=1.0):
    x, a, b, r = solve([region(L, G, f, tau=tau), region(900.0, G0, f)], left, "wave", tl=tl, emf=0.0, wave=region(L, G, f)["L"])
    return contact_from_r(r, f)[1]


def fluid_stub(L, tau, f=f1):
    w = 2 * math.pi * f
    s2 = VF ** 2 * (1 + G0) / 2 - 1j * w * VF ** 2 * TEE / 4 / (1 - 1j * w * TEE)
    l = m0 / (n0 * e * e)
    z = l * (1 / tau - 1j * w)
    y = -1j * w / (l * s2)
    g = np.sqrt(z * y)
    return np.sqrt(z / y) / np.tanh(g * L * 1e-9) * 1e6


print("TEST  stub with the cell's gates, 0.85 ps, length 250 / 330 / 400 nm: kinetic %s ; fluid line %s ohm um" % (
    " / ".join(fmt(stub(L, G0, TAU)) for L in (250.0, 330.0, 400.0)), " / ".join(fmt(fluid_stub(L, TAU)) for L in (250.0, 330.0, 400.0))), flush=True)

print("\n1  cell's own gates: value at the source end against the length and the momentum time in the stub")
for tau in (0.85e-12, 0.4e-12, 0.2e-12):
    print("   tau %.2f ps: " % (tau * 1e12) + " | ".join("%.0f nm %s" % (L, fmt(stub(L, G0, tau))) for L in (260.0, 300.0, 340.0, 380.0)), flush=True)

print("\n2  under the metal of a top contact (0.33 nm away), no current into the metal")
Gc = 0.02745 / (8.854e-12 / 0.33e-9)
for tau in (0.85e-12, 0.4e-12, 0.2e-12, 0.1e-12):
    print("   tau %.2f ps: " % (tau * 1e12) + " | ".join("%.0f nm %s" % (L, fmt(stub(L, Gc, tau))) for L in (200.0, 240.0, 280.0)), flush=True)

print("\n3  the same as 1, 340 nm, but with a perfect metal contact at the far end of the stub (a path for a steady current): %s ohm um" % fmt(stub(340.0, G0, TAU, left="contact")))
print("4  frequency: stub 1 of 340 nm, 0.85 ps, at 0.90 / 0.95 / 1.00 / 1.05 / 1.10 THz: " + " / ".join(fmt(stub(340.0, G0, TAU, f=f)) for f in (0.90e12, 0.95e12, 1.0e12, 1.05e12, 1.10e12)))
