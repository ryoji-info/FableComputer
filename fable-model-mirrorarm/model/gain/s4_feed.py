# -*- coding: utf-8 -*-
"""Second sitting: the 2-THz current through a RESISTIVE contact at the middle, driven by one voltage on all gates in phase (the same as a voltage on the contact's lead).  The odd wave does not see the contact, so its resistance
only costs voltage.  Common mode in form V: potential a everywhere = top gate 0.75 a, S gates 0.25 a (5/5/5 and 2/2/2: top share over the gap 4/3 of that over S).
contacts: hold R (node, density form of Part V) and the side contacts of the plan with its momentum rule ('plan': the exchanged fluid carries no momentum) and with 'real' (leaving fluid takes its own momentum, entering fluid brings none).
usage: s4_feed.py <m>"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *

HERE = os.path.dirname(os.path.abspath(__file__))


def common(a, ph=0.0, k=2):
    return [("T", k, 0.75 * a, ph, "cw"), ("Si", k, 0.25 * a, ph, "cw"), ("So", k, 0.25 * a, ph, "cw")]


if __name__ == "__main__":
    m = int(sys.argv[1])
    t0 = time.time()
    A = [0.1, 0.2, 0.3, 0.45, 0.6, 0.8, 1.0, 1.3, 1.6, 2.0]
    cons = [("hold 20", dict(hold=20.0)), ("hold 57.2", dict(hold=57.2)), ("hold 234", dict(hold=234.0)), ("c220 plan", dict(gc=0.7258, lc=220.0)), ("c220 real", dict(gc=0.7258, lc=220.0, mom="real")), ("c50 plan", dict(gc=0.1650, lc=50.0)),
            ("c50 real", dict(gc=0.1650, lc=50.0, mom="real"))]
    out = []
    for st, ln in (((2, 2, 2), PART5), ((5, 5, 5), MAIN)):
        for nm, kw in cons:
            rows = [dict(stack=st, len=ln, form="V", dr=common(a), **kw) for a in A]
            r = rates(rows, m, nper=16, last=4, dt_factor=1.4)
            for a, w, q in zip(A, rows, r):
                out.append(dict(stack=st, contact=nm, a=a, **q))
            print("%s %-10s %s" % (st, nm, "  ".join("%.2f:%+.3f(u%.2f,q0 %.2f)%s" % (a, q["rate"], q["urun"], q["Q2"], "D" if q["dead"] else "") for a, q in zip(A, r))), "%.0f s" % (time.time() - t0), flush=True)
    json.dump(out, open(os.path.join(HERE, "s4_feed_m%d.json" % m), "w"), indent=0)
