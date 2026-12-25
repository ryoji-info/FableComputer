# -*- coding: utf-8 -*-
"""Test 5 for lane C's designs missed for MC1, bit 0, on 460 cells with half the base time step (t5_designs.log).  The same rows (same random numbers) with 1/8 of the base time step: is it the time step?   through with_gpu.py"""
import json, os, time
import numpy as np
import card2, cell2 as M2, cellmodel as M, rows2 as R

old = {(x["design"], x["bit"]): x for x in json.load(open(os.path.join(M.HERE, "t5_designs.json")))["rows"] if x["grid_factor"] == 2}; st = [("MC1", 0), ("MC1", 1), ("MC2", 0), ("MC2", 1)]; C = 96; out = []
print("| design | bit | cells | time step 1/2: exact divisor over the linear value | time step 1/8 | rows that failed | lowest density |\n|---|---|---|---|---|---|---|")
for i, (n, b) in enumerate(st):
    if (n, b) in (("MC1", 1), ("MC2", 0)):
        continue
    s = R.BY[n]; rows = [dict(form="V", fast={}, lv0=s.lv[b], lv1=s.lv[b], gc=s.gc, lc=s.lc, noise=1.0, W=1.0, seed=797110000 + i * C + c) for c in range(C)]; r = card2.run(M2.Job(s.geo(2), rows, npp=3200, dec=16, hold=64), chunk=6400)
    ok = ~r["dead"]; v = (np.abs(r["Z"][ok]) ** 2 / 2).mean(axis=(1, 2)); o = old[n, b]; e = float(np.sqrt(v.mean()) / o["target"] * o["factor_exact_over_plan"]); ch = float(v.std(ddof=1) / np.sqrt(len(v)) / 2 / v.mean())
    out.append(dict(design=n, bit=b, cells=460, ratio_exact_step_2=o["ratio_exact"], ratio_exact_step_8=e, chance=ch, rows_failed=int(r["dead"].sum()), lowest_density=float(r["hmin"][ok].min()))); print("| %s | %d | 460 | %.4f | %.4f +- %.4f | %d of %d | %.3f |" % (n, b, o["ratio_exact"], e, ch * e, r["dead"].sum(), C, r["hmin"][ok].min()), flush=True)
json.dump(dict(what=__doc__, time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(M.HERE, "t5_designs_fine.json"), "w"), indent=1)
