# -*- coding: utf-8 -*-
"""Second sitting: rows with a held middle (key hold) from a search3 file, again on several grids with both programs: half.py and the pair of quarter cells of cell.py (mid.py).
Then: what the held middle must keep.  The same row with the head kept (1, 1), (1, 0), with other R, and with the friction time 0.40 ps.
usage: s20_verify.py <search3 file> <m,m,...>"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import half
import mid
from s12_headcheck import HeadPair
from s6_best import load
import torch

torch.set_num_threads(2)
mid.Pair = HeadPair
EL = {"Si": "S1", "So": "S2", "T": "T"}


def quarter(w):
    q = {k: v for k, v in w.items() if k in ("stack", "len", "form", "tau", "head")}
    q.update(src="both", Rm=w["hold"], lev={EL[e]: v for e, v in w.get("lev", {}).items()}, dr=[(EL[e], k, a, ph, env) for e, k, a, ph, env in w["dr"]])
    return q


if __name__ == "__main__":
    fn, ms = sys.argv[1], [int(v) for v in sys.argv[2].split(",")]
    L = [(k, w, r) for _, k, w, r in load(fn) if w.get("hold") is not None]
    out = [dict(island=k, row=w, search=r) for k, w, r in L]
    for k, w, r in L:
        print("%s: search %+.3f speed %.3f | stack %s len %s lev %s | %s" % (k, r["rate"], r["urun"], "/".join("%.1f" % v for v in w["stack"]), "/".join("%.1f" % v for v in w["len"]), {a: round(b, 3) for a, b in w["lev"].items()}, " ".join("%s:%d %.4f@%.1f" % d[:4] for d in w["dr"])))
    for m in ms:
        t = time.time()
        a, b = half.rates([w for _, w, _ in L], m, nper=20, last=5), mid.grow_pair([quarter(w) for _, w, _ in L], m, nper=20, last=5)
        for o, x, y in zip(out, a, b):
            o["half_m%d" % m], o["cell_m%d" % m] = x, y
        print("m %d (%d cells per half): %s | %.0f s" % (m, 21 * m, "   ".join("%s half %+.4f (%.3f) cell %+.4f (%.3f)" % (k, x["rate"], x["urun"], y["rate"], y["urun"]) for (k, _, _), x, y in zip(L, a, b)), time.time() - t), flush=True)
    m = 3
    var = [("head kept both ways", dict(head=(1.0, 1.0))), ("head in, density out", dict(head=(1.0, 0.0))), ("R 0", dict(hold=0.0)), ("R 5", dict(hold=5.0)), ("R 10", dict(hold=10.0)), ("R 25", dict(hold=25.0)), ("R 40", dict(hold=40.0)), ("R 57.2", dict(hold=57.2)), ("no contact", dict(hold=None)),
           ("0.40 ps", dict(tau=half.TAU * 0.40 / 0.85)), ("voltages x 0.8", 0.8), ("voltages x 0.9", 0.9), ("voltages x 1.1", 1.1)]
    for nm, v in var:
        rows = [dict(w, **v) if isinstance(v, dict) else dict(w, dr=[(e, k, a * v, ph, env) for e, k, a, ph, env in w["dr"]]) for _, w, _ in L]
        a = half.rates(rows, m, nper=20, last=5)
        for o, x in zip(out, a):
            o[nm] = x
        print("%-22s %s" % (nm, "   ".join("%s %+.4f (%.3f)" % (k, x["rate"], x["urun"]) for (k, _, _), x in zip(L, a))), flush=True)
    json.dump(out, open(os.path.join(half.HERE if hasattr(half, "HERE") else os.path.dirname(os.path.abspath(__file__)), "s20_" + fn), "w"), indent=0)
