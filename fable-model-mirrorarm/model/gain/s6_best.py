# -*- coding: utf-8 -*-
"""Second sitting: the best rows of stored searches run again with half.py (and, with 'cell', with cell.py) on finer grids.  usage: s6_best.py <half|cell> <m,m,...> <file> [<file> ...]"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *

HERE = os.path.dirname(os.path.abspath(__file__))


def load(fn):
    d = json.load(open(os.path.join(HERE, fn)))
    b = d["best"]
    out = []
    for k, v in (b.items() if isinstance(b, dict) else [(x["island"], x) for x in b]):
        w = dict(v["row"])
        w["dr"] = [tuple(a) for a in w["dr"]]
        w["stack"], w["len"] = tuple(w["stack"]), tuple(w["len"])
        w.pop("island", None)
        out.append((fn, k, w, v["result"]))
    return out


if __name__ == "__main__":
    which, ms = sys.argv[1], [int(v) for v in sys.argv[2].split(",")]
    L = [x for f in sys.argv[3:] for x in load(f)]
    for f, k, w, r in L:
        print("%s %s: search rate %+.3f speed %.3f hmin %.2f | stack %s len %s lev %s tc %.0f %s| %s" % (f, k, r["rate"], r["urun"], r["hminrun"], "/".join("%.1f" % v for v in w["stack"]), "/".join("%.0f" % v for v in w["len"]), {a: round(b, 2) for a, b in w.get("lev", {}).items()}, w.get("tc", 0),
              ("gc %.3f %s " % (w["gc"], w.get("mom", "plan"))) if w.get("gc") else "", " ".join("%s:%d %.3f@%.0f" % (e, h, a, p) for e, h, a, p, _ in w["dr"])))
    for m in ms:
        t = time.time()
        if which == "half":
            q = rates([w for _, _, w, _ in L], m, nper=18, last=4)
        else:
            import torch
            from onset import grow
            torch.set_num_threads(1)
            q = grow([w for _, _, w, _ in L], m, nper=18, last=4)
        print("%s m %d: %s | %.0f s" % (which, m, "  ".join("%+.4f(%.3f,u%.3f)" % (x["rate"], x["spread"], x["urun"]) for x in q), time.time() - t), flush=True)
