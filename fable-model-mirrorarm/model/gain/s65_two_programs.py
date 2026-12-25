# -*- coding: utf-8 -*-
"""Second sitting: best rows of the late searches with the FIRST program (cell.py), normal and a quarter of the artificial smoothing.
Held middle: pair of quarter cells with the exact head relation (exacthead.pair_rates).  Closed cell or side contact with the plan's momentum rule: mirror geometry, power iteration of onset.py.  The 'real' rule and the exchange are not in cell.py: such rows are skipped here.
half.py (n cells in proportion to the lengths) beside it.     usage: s65_two_programs.py <out name> <search3 file> <m,m,...> [only=<island>] [closed] (closed: the held row also with a closed middle) [scale=0.9,1.0]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exacthead import half, pair_rates
import cell
import torch
from onset import grow
from s20_verify import quarter

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
name, fn, ms, tic, out = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3].split(",")], time.time(), []
opt = dict(a.split("=") for a in sys.argv[4:] if "=" in a)
f = lambda r: ("chokes" if r.get("choked") else "fails") if r["dead"] else "%+.3f(%.2f)" % (r["rate"], r["urun"])
src = json.load(open(os.path.join(HERE, fn)))
for b in (src["best"] if isinstance(src, dict) else src):
    if opt.get("only", b["island"]) != b["island"]:
        continue
    w0 = b["row"]
    V = [(b["island"], w0)] + ([(b["island"] + " closed", dict(w0, hold=None))] if "closed" in sys.argv and w0.get("hold") is not None else [])
    for nm, w in V:
        for s in [float(v) for v in opt.get("scale", "1.0").split(",")]:
            r = dict(w, dr=[(d[0], d[1], d[2] * s, d[3], d[4]) for d in w["dr"]], stack=tuple(w["stack"]), len=tuple(w["len"]))
            o = dict(file=fn, name=nm, scale=s, row=r, runs={})
            out.append(o)
            for m in ms:
                for sm in (0.2, 0.05):
                    cell.SMOOTH = sm
                    if r.get("hold") is not None:
                        x = pair_rates([quarter(r)], m, nper=18, last=4)[0]
                    elif r.get("gc") and r.get("mom", "plan") != "plan":
                        continue
                    else:
                        x = grow([r], m, nper=18, last=4)[0]
                    y = half.rates([r], nper=18, last=4, n=21 * m, sm=sm)[0]
                    o["runs"]["cell m %d sm %.2f" % (m, sm)], o["runs"]["half n %d sm %.2f" % (21 * m, sm)] = x, y
                    print("%s x %.2f, %d cells, sm %.2f: cell.py %s spread %.3f | half.py %s | %.0f s" % (nm, s, 21 * m, sm, f(x), x["spread"], f(y), time.time() - tic), flush=True)
            json.dump(out, open(os.path.join(HERE, "s65_%s.json" % name), "w"), indent=0)
cell.SMOOTH = 0.2
