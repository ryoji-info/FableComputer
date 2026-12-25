# -*- coding: utf-8 -*-
"""Q7 at the lengths "as to be built": same calculation as q7_2d.py (round 1's solver p1_2d.solve2, linear fluid with raised friction, side contacts only at the two edges), any length factor and friction time.
Even wave: the inner S gate is driven with size 1 (this stands for the source of the second harmonic); size at the crest end against the frequency, exchange spread over the width (1-D) and at the edges only (2-D).
usage: python q7_final.py <factor>      written: q7_final.json, q7_final.out"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model", "physics"))
import kin_arm as ka
from a85 import A85
from p1_2d import solve2

if __name__ == "__main__":
    s = float(sys.argv[1])
    ln, lc = A85["len"], A85["lc"]
    out = {}
    for W in (343.0, 686.0, 1029.0):
        z = {one: [solve2(ka.arm(ln, A85["si"][b], A85["so"][b], lc, W=W, scale=s), 1.0, "odd", W, "V", one=one) for b in (0, 1)] for one in (True, False)}
        d1, d2 = abs(z[True][1][0] - z[True][0][0]), abs(z[False][1][0] - z[False][0][0])
        print("lengths x %.2f, W %4.0f nm, 1 THz: wave for unequal bits per clock %.3f (1-D), %.3f (2-D), ratio %.3f ; largest over the width / mean %.3f %.3f" % (s, W, d1, d2, d2 / d1, z[False][0][1], z[False][1][1]), flush=True)
        for b in (0, 1):
            n = 1 + A85["si"][b]
            sp = math.sqrt((1 + ka.G_S * math.sqrt(n) * ka.F_of(n, 353.0)) / 2)
            rec = []
            for f in np.arange(1.6, 2.61, 0.05):
                rg = ka.arm(ln, A85["si"][b], A85["so"][b], lc, W=W, scale=s)
                a = solve2(rg, float(f), "even", W, "Si", one=True)[0]
                c, u, h = solve2(rg, float(f), "even", W, "Si")
                rec.append([float(f), abs(a), abs(c), u, float(np.abs(h).max())])
            r = np.array(rec)
            i2 = int(np.argmin(abs(r[:, 0] - 2.0)))
            k1, k2, k3 = r[:, 1].argmax(), r[:, 2].argmax(), r[:, 3].argmax()
            print("   bit %d (one wavelength across the width at %.2f THz): at 2.0 THz %.2f (1-D) %.2f (2-D), largest over the width / mean %.2f ; largest even wave %.2f at %.2f THz (1-D), %.2f at %.2f THz (2-D) ; most uneven across the width %.2f at %.2f THz" % (
                b, sp * 1000 / W, r[i2, 1], r[i2, 2], r[i2, 3], r[k1, 1], r[k1, 0], r[k2, 2], r[k2, 0], r[k3, 3], r[k3, 0]), flush=True)
            out["W%.0f bit%d" % (W, b)] = rec
    json.dump(dict(scale=s, rows=out), open(os.path.join(HERE, "q7_final.json"), "w"), indent=1)
