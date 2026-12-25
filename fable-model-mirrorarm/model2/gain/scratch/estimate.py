# -*- coding: utf-8 -*-
"""hand estimate: what a 2-THz standing wave of speed U can give back to a 1-THz wave in a uniform closed cell when no higher harmonics are made.
law M: characteristic speeds  u +- c,  c^2 = K(h) h / m...  -> d(speed)/du along a simple wave = 3/2
law G: +- c + u/2,  c^2 = v^2/2 + E_s sqrt(h)  -> 1/2 + (1/4)(1 - v^2/(2 c^2)) at h = 1
growth of the wave = beta * (w0/c) * U/4   (each of the two running parts of the standing pump has U/2; parametric growth beta k A/2)"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import gcell as G

w0 = 2 * math.pi * G.F0
v2 = G.VF_ ** 2
print("friction alone: %.4f per unit = %.3f per ps (0.85 ps)" % (0.5 / G.TAU, 0.5 / G.TAU / 0.24735))
for st in ((5, 5, 0), (71.5, 5.8, 67.8), (77.0, 7.9, 99.7), (2, 2, 0)):
    gS = G.stack_g(st)[0]
    for h in (0.6, 0.9, 1.0, 1.3):
        m = math.sqrt(h)
        K = float(G.K_of(h, gS))                     # law M's stiffness at that rest density; c^2 = K h for law M (mass sqrt(h) inside K)
        c = math.sqrt(K * h)
        # law G: B_h = v^2/(2 sqrt h) + E_s = m K ;  c^2 = h * B_h / sqrt(h) = sqrt(h) * m K = h K   (same small wave)
        Es = m * K - v2 / (2 * m)
        bG = 0.5 + Es / (4 * c * c) * math.sqrt(h)   # u/2  +  dc/dh * dh/du ,  dc/dh = E_s/(4 c sqrt h),  dh/du = h/c
        for U in (0.36,):
            print("stack %s h %.1f: c %.3f, beta law M 1.5, law G %.3f; gain at U = %.2f: law M %.2f, law G %.2f per ps" % (st, h, c, bG, U, 1.5 * w0 / c * U / 4 / 0.24735, bG * w0 / c * U / 4 / 0.24735))
