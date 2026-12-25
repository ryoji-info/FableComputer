# -*- coding: utf-8 -*-
"""Test 6 for the designs of lane C: card2.py against msim2.py on 4 rows of 3 slots with switching bits and noise, levels on the inner and the outer S gates, 230 cells.
usage:  t6c_designs.py cpu   (writes t6c_designs.npz)      t6c_designs.py card   (through with_gpu.py; compares, writes t6c_designs.json)"""
import json, os, sys, time
import numpy as np
import cell2 as M2, cellmodel as M, rows2 as R

KEYS = ("Z", "Zr", "Zl", "Yr", "Yl", "Zc", "umax", "umean", "hmin")


def job():
    out = []
    for i, (n, clk, bits, sc) in enumerate((("MC1", 0.155, [0, 1, 1], 1.0), ("MC1", 0.175, [1, 0, 1], 0.0), ("MC2", 0.165, [0, 1, 0], 2.0), ("MC2", 0.185, [1, 0, 0], 1.0))):
        out.append(dict(R.BY[n].row("tune", clk, "A", sc, 0), bits=bits, seed=781500000 + i))
    return M2.Job(R.BY["MC1"].geo(), out, nslots=3)


f = os.path.join(M.HERE, "t6c_designs.npz")
if sys.argv[1] == "cpu":
    import msim2
    msim2.torch.set_num_threads(2); j = job(); r = msim2.run(j); np.savez(f, seconds=r["seconds"], qin=r["sim"].qin, dead=r["dead"], **{k: r[k] for k in KEYS}); print("processor: %d rows of %d slots on %d cells in %.0f s, failed rows %d; largest speeds %s" % (j.B, j.nslots, j.geo.N, r["seconds"], r["dead"].sum(), np.round(r["umax"], 4)))
else:
    import card2
    o = np.load(f); j = job(); r = card2.run(j, chunk=2 * j.npp); d = {k: float(np.nanmax(np.abs(r[k] - o[k]))) for k in KEYS}; ok = bool((r["dead"] == o["dead"]).all() and max(d.values()) < 1e-6)
    json.dump(dict(test="6, designs of lane C", rows=j.B, slots=j.nslots, cells=j.geo.N, distances=d, charge_in=float(np.abs(r["qin"] - o["qin"]).max()), passed=ok, time=time.strftime("%Y-%m-%d %H:%M:%S")), open(f[:-4] + ".json", "w"), indent=1)
    print("designs: %d rows of %d slots on %d cells: processor %.0f s, card %.2f s; failed rows %d; largest distances %s: %s" % (j.B, j.nslots, j.geo.N, o["seconds"], r["seconds"], r["dead"].sum(), ", ".join("%s %.1e" % x for x in d.items()), "passed" if ok else "FAILED"))
