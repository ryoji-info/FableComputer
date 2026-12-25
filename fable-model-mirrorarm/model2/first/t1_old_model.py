# -*- coding: utf-8 -*-
"""Test T1: with law M, sharp K, kappa = 0, round 1's contact rule and round 1's read, the noise-free pairs of M220 at 0.140 and MC2 at 0.130 against the rows that round 1 stored
(..\\..\\model\\first\\rows2\\tune_M220.json, tune_MC2.json).      usage: t1_old_model.py cpu|card [slots]      writes t1_<engine>.json"""
import json
import os
import sys

import numpy as np

import cell3 as M
from arms3 import ARMS, load

OLD = os.path.join(M.HERE, "..", "..", "model", "first", "rows2")


def stored(name, clk):
    d = load(OLD, "tune_%s.json" % name); tag = {r["tag"]: k for k, r in enumerate(d["job"]["rows"])}; ks = [tag["%s_c%.3f_%s_nf" % (name, clk, a)] for a in "AB"]
    z = lambda a, b: np.array([np.array(d[a][k], float) + 1j * np.array(d[b][k], float) for k in ks])
    return dict(Z1=z("Zre", "Zim"), Y=z("Y_re", "Y_im"), Z1r=z("Zright_re", "Zright_im"), Z1l=z("Zleft_re", "Zleft_im"), umax=[d["umax"][k] for k in ks], hmin=[d["hmin"][k] for k in ks], cells=d["job"]["cells"])


if __name__ == "__main__":
    engine = sys.argv[1]; ns = int(sys.argv[2]) if len(sys.argv) > 2 else 17; eng = __import__("sim3" if engine == "cpu" else "card3"); out = []
    for name, clk in (("M220", 0.140), ("MC2", 0.130)):
        a = ARMS[name]; cell = a.cell(edge=0.0); old = stored(name, clk); assert old["cells"] == cell.N
        rows = [dict(a.row(clk, b, kappa=0.0)) for b in "AB"]
        for r in rows:
            r["bits"] = r["bits"][:ns]
        job = M.Job(cell, rows, "M", nslots=ns, sigma=0.0, carry=False); r = eng.run(job)
        use = slice(0, ns if ns == 17 else ns - 1)                    # with fewer slots the last switching edge is missing
        d = {k: float(np.abs(r[k][:, :, use] - old[k][:, :, use]).max()) for k in ("Z1", "Y", "Z1r", "Z1l")}
        e = dict(set=name, clock=clk, engine=engine, slots=ns, largest_difference=d, umax=[float(x) for x in r["umax"]], umax_stored=old["umax"], hmin=[float(x) for x in r["hmin"]], hmin_stored=old["hmin"], seconds=r["seconds"]); out.append(e)
        print(json.dumps(e), flush=True)
    json.dump(out, open(os.path.join(M.HERE, "t1_%s_%d.json" % (engine, ns)), "w"), indent=1)
