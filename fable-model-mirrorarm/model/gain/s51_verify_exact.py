# -*- coding: utf-8 -*-
"""Second sitting: the best rows of the searches with a middle that keeps the head, again on finer grids with both programs (exact head relation, exacthead.py), then with changed middles and settings.
usage: s51_verify_exact.py <m,m,...> <search3 file> [<search3 file> ...]     writes s51_verify_exact.json"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exacthead import half, pair_rates
import torch
from s20_verify import quarter

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
f = lambda r: ("chokes" if r.get("choked") else "fails") if r["dead"] else "%+.3f (%.2f, M^2 %.2f, s %.2f)" % (r["rate"], r["urun"], r["M2"], r["spread"])
if __name__ == "__main__":
    ms, tic, L = [int(v) for v in sys.argv[1].split(",")], time.time(), []
    for fn in sys.argv[2:]:
        for b in json.load(open(os.path.join(HERE, fn)))["best"]:
            L.append((fn.replace("search3_", "").replace(".json", "") + " " + b["island"], b["row"], b["result"]))
    out = [dict(name=k, row=w, search=r) for k, w, r in L]
    save = lambda: json.dump(out, open(os.path.join(HERE, "s51_verify_exact.json"), "w"), indent=0)
    for k, w, r in L:
        print("%s: search %+.3f speed %.3f | stack %s len %s lev %s | %s" % (k, r["rate"], r["urun"], "/".join("%.1f" % v for v in w["stack"]), "/".join("%.1f" % v for v in w["len"]), {a: round(b, 3) for a, b in w["lev"].items()}, " ".join("%s:%d %.4f@%.1f" % tuple(d[:4]) for d in w["dr"])))
    for m in ms:
        for i, (k, w, r) in enumerate(L):                                 # row by row: each with its own time step
            a, b = half.rates([w], m, nper=20, last=5)[0], pair_rates([quarter(w)], m, nper=20, last=5)[0]
            out[i]["half_m%d" % m], out[i]["cell_m%d" % m] = a, b
            print("m %d %-26s half.py %s | cell.py %s | %.0f s" % (m, k, f(a), f(b), time.time() - tic), flush=True)
            save()
    var = [("density kept", dict(head=(0.0, 0.0))), ("no contact", dict(hold=None)), ("0.40 ps", dict(tau=half.TAU * 0.40 / 0.85)), ("voltages x 0.9", 0.9), ("voltages x 1.1", 1.1)]
    for nm, v in var:
        rows = [dict(w, **v) if isinstance(v, dict) else dict(w, dr=[(e, k, a * v, ph, env) for e, k, a, ph, env in w["dr"]]) for _, w, _ in L]
        a = half.rates(rows, 3, nper=20, last=5)
        for o, x in zip(out, a):
            o[nm] = x
        print("%-16s %s" % (nm, "   ".join("%s %s" % (k, f(x)) for (k, _, _), x in zip(L, a))), flush=True)
        save()
    print("%.0f s" % (time.time() - tic))
