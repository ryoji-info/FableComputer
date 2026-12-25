# -*- coding: utf-8 -*-
"""Test 5 for lane C's designs: thermal noise at rest (no clock, a bit held, W = 1 um) against my linear values (lin_designs.json, made with the exact divisor), on 230 and on 460 cells.
Three reads: part A with the exact divisor m K + (m/h_s) nu^ s (that is what the linear value stands for), part A with the plan's divisor, Part VI's y.   through with_gpu.py"""
import json, math, os, time
import numpy as np
import cell2 as M2, cellmodel as M, rows2 as R, t_second as T
import card2

lin = {(x["design"], x["bit"]): x["model"] for x in json.load(open(os.path.join(M.HERE, "lin_designs.json")))}; out = []
print("| design | bit | cells | exact divisor over the linear value | the plan's divisor | Part VI's y | rows that failed |\n|---|---|---|---|---|---|---|")
for k, C, sd in ((1, 128, 797100000), (2, 96, 797110000)):
    st = [(n, b) for n in ("MC1", "MC2") for b in (0, 1)]; states = [dict(form="V", fast={}, lv0=R.BY[n].lv[b], lv1=R.BY[n].lv[b], gc=R.BY[n].gc, lc=R.BY[n].lc) for n, b in st]
    o, sec = T.rest(card2, R.BY["MC1"].geo(), k, states, [lin[s] for s in st], C, sd)
    for (n, b), x in zip(st, o):
        j = M2.Job(R.BY[n].geo(k), [dict(lv0=R.BY[n].lv[b], bits=[0])], nslots=1); m, K, h = (v[0, 0] for v in j.wall_level("right")); f = abs((K + M2.NUH * M2.SC) / (K + M2.NUH * M2.SC / h)); e = x["Z"]["ratio"] * f
        x.update(design=n, bit=b, grid_factor=k, factor_exact_over_plan=f, ratio_exact=e, passed=bool(x["rows_failed"] == 0 and abs(e - 1) < 0.03 + x["Z"]["chance"])); out.append(x)
        print("| %s | %d | %d | %.4f +- %.4f | %.4f | %.4f | %d | %s" % (n, b, x["cells"], e, x["Z"]["chance"] * e, x["Z"]["ratio"], x["Y"]["ratio"], x["rows_failed"], "passed" if x["passed"] else "FAILED"), flush=True)
two = []
for n, b in st:
    p, q = [[x for x in out if x["design"] == n and x["bit"] == b and x["grid_factor"] == k][0] for k in (1, 2)]; a, e = q["ratio_exact"] / p["ratio_exact"], math.hypot(q["Z"]["chance"], p["Z"]["chance"]); two.append(dict(design=n, bit=b, ratio=a, chance=e, passed=bool(abs(a - 1) < 0.03 + e))); print("two grids, %s bit %d: 460 over 230 cells %.4f +- %.4f: %s" % (n, b, a, e, "passed" if two[-1]["passed"] else "FAILED"))
ok = bool(all(x["passed"] for x in out) and all(x["passed"] for x in two)); json.dump(dict(test="5, designs of lane C", rows=out, two_grids=two, passed=ok, time=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(M.HERE, "t5_designs.json"), "w"), indent=1); print("test 5 for the designs:", "passed" if ok else "FAILED")
