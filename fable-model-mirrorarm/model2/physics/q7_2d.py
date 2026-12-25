# -*- coding: utf-8 -*-
"""Q7 (and the finite width in Q4): the final arm A85 as a sheet with a width.  Linear fluid with raised friction, side contacts only at the two edges over the contact's length:
round 1's solver p1_2d.solve2 (copied, not changed; its import of the arm table is served from round 1's folder, read only).
Part A: wave for unequal bits at 1 THz, one-dimensional shunt against the sheet with a width.  Part B: even wave (2 THz) against the frequency, for three widths.
Written: q7_2d.json, q7_2d.out"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model", "physics"))
import kin_arm as ka
from a85 import A85, deg
from p1_2d import solve2

if __name__ == "__main__":
    t0 = time.time()
    out = {}
    ln, lc = A85["len"], A85["lc"]
    print("A. wave for unequal bits at 1 THz per clock (linear), exchange spread over the width (1-D) and at the edges only (2-D)")
    for s in (1.0, 0.92, 0.86):
        for W in (343.0, 686.0, 1029.0):
            z = {}
            for one in (True, False):
                z[one] = [solve2(ka.arm(ln, A85["si"][b], A85["so"][b], lc, W=W, scale=s), 1.0, "odd", W, "V", one=one) for b in (0, 1)]
            d1, d2 = abs(z[True][1][0] - z[True][0][0]), abs(z[False][1][0] - z[False][0][0])
            out["odd x%.2f W%.0f" % (s, W)] = [d1, d2]
            print("   lengths x %.2f, W %4.0f nm: 1-D %.3f (sizes %.2f %.2f) | 2-D %.3f (sizes %.2f %.2f) = %.3f of it ; largest over the width / mean %.3f %.3f" % (
                s, W, d1, abs(z[True][0][0]), abs(z[True][1][0]), d2, abs(z[False][0][0]), abs(z[False][1][0]), d2 / d1, z[False][0][1], z[False][1][1]), flush=True)
    print("B. even wave: inner S gate driven with size 1; size at the crest end, 1-D / 2-D (largest over the width / mean)")
    fs = np.arange(1.2, 2.61, 0.1)
    for s in (1.0, 0.86):
        for W in (343.0, 686.0, 1029.0):
            for b in (0, 1):
                n = 1 + A85["si"][b]
                g = ka.G_S * math.sqrt(n) * ka.F_of(n, 353.0)
                sp = math.sqrt((1 + g) / 2)
                row, rec = [], []
                for f in fs:
                    rg = ka.arm(ln, A85["si"][b], A85["so"][b], lc, W=W, scale=s)
                    a, _, _ = solve2(rg, float(f), "even", W, "Si", one=True)
                    c, u, h = solve2(rg, float(f), "even", W, "Si")
                    row.append("%.1f: %.2f/%.2f(%.2f)" % (f, abs(a), abs(c), u))
                    rec.append([float(f), abs(a), abs(c), u, float(np.abs(h).max())])
                out["even x%.2f W%.0f bit%d" % (s, W, b)] = rec
                print("   x %.2f W %4.0f bit %d (inner stretch %.2f v_F: one wavelength across the width at %.2f THz)  " % (s, W, b, sp, sp * 1000 / W) + "  ".join(row), flush=True)
    json.dump(out, open(os.path.join(HERE, "q7_2d.json"), "w"), indent=1)
    print("time %.0f s" % (time.time() - t0))
