# -*- coding: utf-8 -*-
"""Why do the two earlier programs give 63.5 - 5.4i and 51.6 - 0.2i ohm um for the same perfect contact?

Three definitions, one solution of the Boltzmann equation (p1_kinetic.py), 1 THz, 1e12 per cm^2, tau 0.85 ps, tee 0.083 ps, zero temperature:
  (a) from the reflected wave, multiplied by the lossless wave impedance of the model, 102.0 (real number)
  (b) from the reflected wave, multiplied by the wave's own impedance in the sheet (complex because of friction)
  (c) potential at the edge itself, (1+G) M0(0), over the current at the edge: the last mean free path in the sheet is then not counted
"""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p1_kinetic import collocation, UNIT, G0

w = 2 * math.pi
tau, tee = 0.85 * w, 0.083009 * w
print("zero-frequency theory: potential at the edge 1/sqrt(2) x 72.817 = %.1f, extrapolated from the sheet 0.8183 x 72.817 = %.1f, Landauer count pi/4 x 72.817 = %.1f" % (
    UNIT / math.sqrt(2), 0.8183 * UNIT, math.pi / 4 * UNIT))
for t in (1.0, 0.7, 0.4):
    r, q, x, m0, m1 = collocation(tau, tee, G0, trans=t, profile=True)
    z = (1 + r) / (1 - r)
    a = z * 102.0
    b = z * (1 + 1j / tau) / q * UNIT
    c = -(1 + G0) * m0[0] / (2 * m1[0]) * UNIT
    print("t = %.1f: z = %.4f%+.4fi | (a) %.1f%+.1fi | (b) %.1f%+.1fi | (c) %.1f%+.1fi ohm um" % (t, z.real, z.imag, a.real, a.imag, b.real, b.imag, c.real, c.imag))
