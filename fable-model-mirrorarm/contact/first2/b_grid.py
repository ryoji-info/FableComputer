# -*- coding: utf-8 -*-
"""A check of the grid for some of the added held states: 65 ohm um with the exponent 0.5, 150 ohm um with 0.26 and 65 ohm um with one R, both designs, the published clock and the strongest clock
that rule 9 can allow (N 0.400, D 0.260 at 65 and 0.320 at 150), on 199 grid cells on the processor, against held2_first.json (99 cells).  Not asked for; run while the card was taken.
usage: b_grid.py run | read"""
import cmath, json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import b_held2 as B
OF = os.path.join(HERE, "b_grid_199.json"); CASES = [(65.0, 0.5), (150.0, 0.26), (65.0, 0.0)]
rows = [dict(design=d, R=R, law=a, clock=A, bit=b) for R, a in CASES for d, As in (("N", (0.14, 0.4)), ("D", (0.06, 0.26 if R == 65 else 0.32))) for A in As for b in (0, 1)]
if sys.argv[1] == "run":
    os.environ["HA_DEVICE"] = "cpu"; import held as H; H.C.torch.set_num_threads(2)
    o = H.run_held([dict(J=B.JD[x["design"]], A=x["clock"], s=B.LEV[x["bit"]], R=x["R"], law=x["law"]) for x in rows], N=199)
    for i, x in enumerate(rows):
        x.update(Z=[[float(v.real), float(v.imag)] for v in o["Z"][i, :, 2]], umax=float(o["umax"][i]), failed=bool(o["dead"][i]))
    json.dump(dict(cells=199, seconds=o["seconds"], rows=rows), open(OF, "w"), indent=0); print("%d rows on 199 cells, %.0f s, failed %d" % (len(rows), o["seconds"], sum(x["failed"] for x in rows)))
else:
    T = B.table(); g = {(r["design"], r["R"], r["law"], r["clock"], r["bit"]): complex(*r["Z"][1]) for r in json.load(open(OF, encoding="utf-8"))["rows"]}
    print("| design | contact | exponent | clock | sizes on 99 cells | on 199 cells | angle 99, 199 | wave for unequal bits 99, 199 | difference |\n|---|---|---|---|---|---|---|---|---|")
    for d, R, a, A, b in g:
        if b == 0:
            z0, z1 = g[d, R, a, A, 0], g[d, R, a, A, 1]; t = T[d, R, a, A]; w = abs(z1 - z0)
            print("| %s | %g | %g | %.3f | %.4f, %.4f | %.4f, %.4f | %.2f, %.2f | %.4f, %.4f | %+.1f %% |" % (d, R, a, A, t["s0"], t["s1"], abs(z0), abs(z1), t["angle"], math.degrees(cmath.phase(z1 / z0)), t["wave"], w, 100 * (t["wave"] / w - 1)))
