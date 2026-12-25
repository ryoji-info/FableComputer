# -*- coding: utf-8 -*-
"""Checker's own search for the voltage gain with load: mirrored cell, no contact in the middle, at each end a wire behind 57.2 ohm um that feeds the S gate (So) of an equal cell.  2-THz voltages on Si, T, So with own phases.
Judge: largest gain in one slot from rest (best input phase), penalty above the speed limit.  usage: search_load.py <tag> <tau_ps> <speed limit> <generations> <population> <seed> <start json> [sigma]"""
import json
import os
import sys
import time
import warnings

from c1_slot import *
from search2 import CMA, GEO, HERE, build, encode

warnings.filterwarnings("ignore")
V0 = 169.75e-6 * E * 1e16 * LU * 1e-9 / (F0 * 1e-12)                              # volt per unit of potential


def load_of(row, R=57.2):
    """capacitance of the next cell's S gate against the sheet, model units"""
    return dict(X=EPS0 * EPSZ / (row["stack"][1] * 1e-9) * V0 / (E * 1e16) * row["len"][2] / LU, R=R)


if __name__ == "__main__":
    print("check of the load: lane D's fixed stack X = %.5f (0.16488)" % load_of(dict(stack=(28, 6, 50), len=(0, 0, 49.037)))["X"])
    tag, tau_ps, limit, gens, pop, seed = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
    x0 = np.array(encode(json.load(open(sys.argv[7]))["best"]["row"], "2"))
    es = CMA(x0, float(sys.argv[8]) if len(sys.argv) > 8 else 0.08, pop, seed)
    best, t0 = dict(cost=9e9), time.time()
    for g in range(gens):
        X = es.ask()
        cells = []
        for x in X:
            r = build(x, "2", tau_ps)
            r["dr"] = [(e, h, a, ph, "win") for e, h, a, ph, _ in r["dr"]]
            cells.append(("", dict(r, load=load_of(r))))
        try:
            res, d = slot_gain(cells, log=False, chunk=200, ne=tuple(int(v) for v in os.environ.get("GC_NE", "4-3-1").split("-")), p=int(os.environ.get("GC_P", 3)), grade=float(os.environ.get("GC_GRADE", 0)))
        except Exception as ex:
            print("generation %d failed: %s" % (g, ex), flush=True)
            break
        f = np.array([9.0 if v["dead"] or not np.isfinite(v["gain_38.864"][0]) else -math.log(max(v["gain_38.864"][0], 1e-6)) + 15 * max(0, v["speed"] - limit) + 3 * max(0, 0.25 - v["hmin"]) for v in res])
        k = int(np.argmin(f))
        if f[k] < best["cost"]:
            best = dict(cost=float(f[k]), x=[float(v) for v in X[k]], row=cells[k][1], res=res[k])
        es.tell(f)
        print("gen %d (%.0f s) best now %.3f (gain %.3f speed %.3f)  median cost %.3f  best so far %.3f  sigma %.3f" % (g + 1, time.time() - t0, f[k], res[k]["gain_38.864"][0], res[k]["speed"], np.median(f), best["res"]["gain_38.864"][0], es.s), flush=True)
        json.dump(dict(tag=tag, tau_ps=tau_ps, limit=limit, gens=g + 1, best=best, sigma=es.s), open(os.path.join(HERE, "loadsearch_%s.json" % tag), "w"), indent=1)
    print("best row", json.dumps(best["row"]), best["res"])
