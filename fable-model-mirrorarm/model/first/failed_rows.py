# -*- coding: utf-8 -*-
"""The rows of the second version that failed (the density of a node reached zero), run again with the same noise: as they were, with a quarter of the time step, with twice the cells and half the time step.  Through with_gpu.py.
usage: failed_rows.py            writes failed_rows.json.   If a row fails again with the finer steps, the noise itself is the cause and not the time step."""
import json, os, time
import numpy as np
import card2 as X, cell2 as M2, cellmodel as M, rows2 as R2

out = []
print("| row | seed | noise scale | as it was: failed at (time units after the start of the slot) | time step 1/4: failed at | twice the cells, time step 1/2: failed at | lowest density in the three runs | largest speed |\n|---|---|---|---|---|---|---|---|", flush=True)
for f in sorted(os.listdir(R2.ROWS)):
    if f.endswith(".json") and f.split("_")[0] in ("tune", "test", "half"):
        d = json.load(open(os.path.join(R2.ROWS, f), encoding="utf-8")); bad = [r for r, x in zip(d["job"]["rows"], d["dead"]) if x]
        if bad:
            s = R2.BY[bad[0]["set"]]; res = []
            for kx, kt, ni in ((1, 1, 1), (1, 4, 1), (2, 2, 2)):
                r = X.run(M2.Job(s.geo(kx), bad, nslots=R2.NS, npp=400 * kt, dec=2 * kt, hold=M.HOLD * kt, nint=ni), chunk=800 * kt); res.append(r)
            old = {r["tag"]: t for r, t in zip(d["job"]["rows"], d["dead_t"])}; at = lambda t: "slot %d + %.2f" % ((t - M.TSET) // M.SLOT, (t - M.TSET) % M.SLOT) if np.isfinite(t) else "did not fail"
            for i, b in enumerate(bad):
                o = dict(tag=b["tag"], seed=b["seed"], noise_scale=b["noise_scale"], stored_dead_t=old[b["tag"]], runs=[dict(what=w, failed=bool(r["dead"][i]), dead_t=float(r["dead_t"][i]) if r["dead"][i] else None, lowest_density=None if r["dead"][i] else float(r["hmin"][i]), umax=None if r["dead"][i] else float(r["umax"][i])) for w, r in zip(("as it was", "time step 1/4", "twice the cells, time step 1/2, same noise"), res)])
                out.append(o); assert abs(o["runs"][0]["dead_t"] - old[b["tag"]]) < 1e-9
                print("| %s | %d | %g | %s | %s | %s | %s | %s |" % (b["tag"], b["seed"], b["noise_scale"], *[at(float(r["dead_t"][i]) if r["dead"][i] else np.nan) for r in res], " / ".join("failed" if r["dead"][i] else "%.3f" % r["hmin"][i] for r in res), " / ".join("failed" if r["dead"][i] else "%.3f" % r["umax"][i] for r in res)), flush=True)
json.dump(dict(what=__doc__, time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(M.HERE, "failed_rows.json"), "w"), indent=1)
