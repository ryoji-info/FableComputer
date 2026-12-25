# -*- coding: utf-8 -*-
"""Second sitting, D2: the plan's mirrored pumped cell as a gate cell in one slot (cell.py, mirror geometry, from rest).
2-THz pump on Si (+p) and both So (-p), and a weak odd 1-THz input on the outer S gates (SoR +v, SoL -v), form V, both inside the plan's window.  Contacts none, c50, c220 (plan's momentum rule).
Output: odd part of the two ends, phasor over the period that ends at 38.864.  From the inputs at 0 and at 90 degrees: response at the best and at the worst phase (singular values of the 2 x 2 matrix), and what opposite inputs do.
usage: s26_plan_slot.py <m>"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cand import *

if __name__ == "__main__":
    m = int(sys.argv[1])
    CONT = (("none", {}), ("c50", dict(gc=0.1650, lc=50.0)), ("c220", dict(gc=0.7258, lc=220.0)))
    PP, INP = [0.0, 0.05, 0.10, 0.15, 0.20, 0.25], [(0.01, 0.0), (0.01, 90.0), (-0.01, 0.0), (0.03, 0.0), (0.03, 90.0), (-0.03, 0.0)]
    cond = [(st, ln, tps, con, ck, p) for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)) for tps in (0.85, 0.40) for con, ck in CONT for p in PP]
    rows = [dict(stack=st, len=ln, form="V", tau=TAU * tps / 0.85, **ck, dr=[("Si", 2, p, 0.0, "win"), ("SoR", 2, -p, 0.0, "win"), ("SoL", 2, -p, 0.0, "win"), ("SoR", 1, v, ph, "win"), ("SoL", 1, -v, ph, "win")])
            for st, ln, tps, con, ck, p in cond for v, ph in INP]
    t, Z, U, D = time.time(), [], [], []
    for a in range(0, len(rows), 216):
        c = Run("mirror", rows[a:a + 216], m, envs={"win": lambda t: window(t, 1)}, dt_factor=1.0)
        r = c.go(10, keep=True)
        y = 0.5 * (r["raw"]["R"] - r["raw"]["L"])
        Z.append(phasor(r["ts"], y, READS[0]))
        U.append(r["umax"].max(0))
        D.append(~np.isnan(r["dead"]))
        print("%d of %d rows, %.0f s" % (min(a + 216, len(rows)), len(rows), time.time() - t), flush=True)
    Z, U, D = (np.concatenate(a).reshape(len(cond), 6) for a in (Z, U, D))
    out = []
    for i, (st, ln, tps, con, ck, p) in enumerate(cond):
        s = []
        for j, v in ((0, 0.01), (3, 0.03)):
            d0, d9 = Z[i, j] / v, Z[i, j + 1] / v
            # the input is v sin(w t + phase): phase 0 and 90 degrees are two real directions
            s.append(np.linalg.svd(np.array([[d0.real, d9.real], [d0.imag, d9.imag]]), compute_uv=False))
        opp = [abs(Z[i, j] + Z[i, j + 2]) / max(abs(Z[i, j] - Z[i, j + 2]), 1e-12) for j in (0, 3)]
        out.append(dict(stack="/".join(map(str, st)), tau_ps=tps, contact=con, p=p, best_001=float(s[0][0]), worst_001=float(s[0][1]), best_003=float(s[1][0]), worst_003=float(s[1][1]), opposite_001=float(opp[0]), opposite_003=float(opp[1]), speed=float(U[i].max()), dead=int(D[i].sum())))
    json.dump(out, open(os.path.join(HERE, "s26_plan_slot_m%d.json" % m), "w"), indent=0)
    for a in range(0, len(out), len(PP)):
        o = out[a:a + len(PP)]
        print("%s %.2f ps %-4s: output per input 0.01, best/worst phase (speed): %s | at 0.03: %s | sum/difference of opposite inputs at most %.1e" % (
            o[0]["stack"], o[0]["tau_ps"], o[0]["contact"], "  ".join("p %.2f %.2f/%.2f (%.2f%s)" % (x["p"], x["best_001"], x["worst_001"], x["speed"], " DEAD" if x["dead"] else "") for x in o), "  ".join("%.2f/%.2f" % (x["best_003"], x["worst_003"]) for x in o),
            max(max(x["opposite_001"], x["opposite_003"]) for x in o)))
    print("%.0f s" % (time.time() - t))
