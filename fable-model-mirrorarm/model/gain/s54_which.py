# -*- coding: utf-8 -*-
"""Second sitting: one row on which the two programs differ (x2_085, free stack, middle keeps the head through R = 15): half.py -0.13 to -0.15, cell.py -0.37 on 63 cells.  Which is right?
Both programs on the same grid (8 m, 5 m, 8 m cells), with normal and other smoothing in half.py, with the density kept and with the middle closed (where the head does not enter), and without levels.
usage: s54_which.py <m,m,..> [cell m,m,..]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exacthead import half, pair_rates
import torch
from s20_verify import quarter

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
f = lambda r: ("chokes" if r.get("choked") else "fails") if r["dead"] else "%+.4f (speed %.3f, M^2 %.2f)" % (r["rate"], r["urun"], r["M2"])
w = next(b["row"] for b in json.load(open(os.path.join(HERE, "search3_x2_085.json")))["best"] if b["island"] == "free:k15:lev")
ms, mc = [int(v) for v in sys.argv[1].split(",")], [int(v) for v in sys.argv[2].split(",")] if len(sys.argv) > 2 else []
tic, out = time.time(), []
var = [("as found", w), ("density kept", dict(w, head=(0.0, 0.0))), ("voltages x 0.5", dict(w, dr=[(e, k, 0.5 * a, p, env) for e, k, a, p, env in w["dr"]])), ("voltages x 0.02", dict(w, dr=[(e, k, 0.02 * a, p, env) for e, k, a, p, env in w["dr"]])), ("no levels, voltages x 0.5", dict(w, lev={}, dr=[(e, k, 0.5 * a, p, env) for e, k, a, p, env in w["dr"]]))]
for m in ms:
    r = half.rates([v for _, v in var], m, nper=18, last=4)
    s = half.rates([w], m, nper=18, last=4, sm=0.05)[0]
    print("m %d half.py  %s | smoothing a quarter: %s | %.0f s" % (m, "  ".join("%s %s" % (k, f(x)) for (k, _), x in zip(var, r)), f(s), time.time() - tic), flush=True)
    out.append(dict(m=m, program="half.py", rows={k: x for (k, _), x in zip(var, r)}, quarter_smoothing=s))
    if m in mc:
        r = pair_rates([quarter(v) for _, v in var], m, nper=18, last=4)
        print("m %d cell.py  %s | %.0f s" % (m, "  ".join("%s %s" % (k, f(x)) for (k, _), x in zip(var, r)), time.time() - tic), flush=True)
        out.append(dict(m=m, program="cell.py", rows={k: x for (k, _), x in zip(var, r)}))
    json.dump(out, open(os.path.join(HERE, "s54_which.json"), "w"), indent=0)
