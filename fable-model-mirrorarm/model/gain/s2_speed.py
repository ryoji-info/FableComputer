# -*- coding: utf-8 -*-
"""Second sitting: speed and accuracy of half.py's search settings (nearly equal cell widths, single precision)."""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *

rows = [dict(stack=st, len=ln, form="P", hold=h, dr=pump(p)) for st, ln in (((2, 2, 2), PART5), ((5, 5, 5), MAIN)) for h in (0.0, 20.0, None) for p in (0.0, 0.02, 0.08, 0.14, 0.15, 0.16)]
for kw in (dict(m=2, dt_factor=1.4), dict(n=42, dt_factor=1.4), dict(n=42, dt_factor=1.4, prec="f4"), dict(n=42, dt_factor=1.5, prec="f4")):
    for rr in (rows, rows * 6):
        t = time.time()
        r = rates(rr, nper=12, last=3, block=512, **kw)
        e = time.time() - t
        print(kw, len(rr), "%.1f s, %.4f s per row," % (e, e / len(rr)), Half(rr[:1], **kw).npp, "steps", " ".join("%+.3f" % q["rate"] for q in r[:18]), flush=True)
