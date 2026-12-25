# -*- coding: utf-8 -*-
"""Where the odd and the even resonance of a mirrored arm lie, per bit (linear, lin.py): peak of the real part of the end impedance against frequency, and its width (lane C)."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lin
from par import *            # noqa


def peaks(sig_i, sig_o, lengths, gc, lc):
    c = lin.Half(sig_i, sig_o, lengths, gc, lc, clock=dict(T=1.0), form="V", dx=0.002)
    out = {}
    for end, lo, hi in (("odd", 0.5, 1.7), ("even", 1.2, 3.2)):
        f = np.linspace(lo, hi, 501)
        r = c.answer(2j * np.pi * F0 * f, end)
        z = r["ZD"].real
        i = int(np.argmax(z))
        h = f[z > z[i] / 2]
        out[end] = (f[i], h[-1] - h[0], z[i])
        if end == "odd":
            y = c.answer(1j * W0, "odd")["y"][0]
            out["y1"] = y
    z2 = c.answer(2j * W0, "even")["ZD"][0]
    out["even at 2 THz over its peak"] = abs(z2.real) / out["even"][2]
    return out


if __name__ == "__main__":
    D = dict(M0=(MAIN, (-0.2, 0.4), (0.0, 0.0)), neutral=(MAIN, (-0.2, 0.4), (0.2, -0.4)), S2=((267.0, 104.0, 65.0), (-0.5, 1.0), (0.0, 0.0)), S2main=(MAIN, (-0.5, 1.0), (0.0, 0.0)), S2_small_swing=((267.0, 104.0, 65.0), (-0.2, 0.4), (0.0, 0.0)))
    for n, (ln, si, so) in D.items():
        for con, (gc, lc) in dict(none=(0, 0), c220=(0.7258, 220.0)).items():
            a, b = [peaks(si[k], so[k], ln, gc, lc) for k in (0, 1)]
            print("%-15s %-5s odd resonance bit 0 %.3f THz (width %.2f), bit 1 %.3f (%.2f) | even %.3f (%.2f), %.3f (%.2f); even answer at 2 THz over its peak %.2f %.2f | linear answer at 1 THz per clock %.2f at %.0f, %.2f at %.0f deg, unequal %.2f" % (
                n, con, a["odd"][0], a["odd"][1], b["odd"][0], b["odd"][1], a["even"][0], a["even"][1], b["even"][0], b["even"][1], a["even at 2 THz over its peak"], b["even at 2 THz over its peak"],
                abs(a["y1"]), np.degrees(np.angle(a["y1"])), abs(b["y1"]), np.degrees(np.angle(b["y1"])), abs(a["y1"] - b["y1"])))
