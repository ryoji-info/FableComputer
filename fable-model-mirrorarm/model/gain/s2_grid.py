# -*- coding: utf-8 -*-
"""Second sitting: closed mirrored cells of the plan, half.py against cell.py on several grids and with different smoothing (the odd wave sits in the steep front of the even wave there).
usage: s2_grid.py half|cell <m list, comma separated> [smoothing factors of half.py]"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from half import MAIN, PART5, pump, rates

which, ms = sys.argv[1], [int(v) for v in sys.argv[2].split(",")]
sms = [float(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else [0.1]
cases = [((2, 2, 2), PART5, "P", 0.04), ((2, 2, 2), PART5, "P", 0.08), ((2, 2, 2), PART5, "P", 0.16), ((2, 2, 2), PART5, "V", 0.16), ((5, 5, 5), MAIN, "P", 0.04), ((5, 5, 5), MAIN, "P", 0.12), ((5, 5, 5), MAIN, "V", 0.12)]
rows = [dict(stack=st, len=ln, form=f, dr=pump(p)) for st, ln, f, p in cases]
print("cases: " + "  ".join("%d/%s/%.2f" % (c[0][0], c[2], c[3]) for c in cases))
out = []
for m in ms:
    for sm in (sms if which == "half" else [0.2]):
        t = time.time()
        if which == "half":
            r = rates(rows, m, nper=16, last=4, sm=sm)
        else:
            import torch
            from onset import grow
            torch.set_num_threads(1)
            r = grow(rows, m, nper=16, last=4)
        print("%s m %2d smoothing %.2f: rate %s | speed %s | hmin %s | %.0f s" % (which, m, sm, " ".join("%+.4f" % q["rate"] for q in r), " ".join("%.4f" % q["urun"] for q in r), " ".join("%.3f" % q["hmin"] for q in r), time.time() - t), flush=True)
        out.append(dict(program=which, m=m, sm=sm, rows=r))
json.dump(out, open(os.path.join(HERE, "s2_grid_%s_%s.json" % (which, sys.argv[2].replace(",", "_"))), "w"), indent=0)
