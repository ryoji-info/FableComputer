# -*- coding: utf-8 -*-
"""T1: with contact_first.py loaded and switched to Part VI's published conditions, stored rows of the package come out again.
The rows go through the package's own g3_row.py, with the class of contact_first.py in the place of GSim.
  published   CSim hands every step to GSim.run of the package                                      (tests that loading the module changes nothing)
  copy        the step of contact_first.py with Part VI's conditions at the source end              (tests that its lines inside the cell and at the drain are the package's)
usage: t1_regression.py cpu published | cpu copy       8 rows (noise-free, thermal, four times thermal; both designs)
       t1_regression.py cuda copy                      all rows of the lists below, recorded as a CUDA graph   (start it through with_gpu.py)"""
import json, os, sys, time
dev, ends = sys.argv[1:3]
os.environ["HA_DEVICE"] = dev
import numpy as np
import contact_first as C
C.torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__)); G_ = lambda *p: os.path.join(C.PACK, *p)
FILES = {"grid": G_("gain", "r2", "runs", "grid", "gridC.json"), "p1": G_("gain", "r3", "runs", "p1", "p1.json"), "p2": G_("gain", "r3", "runs", "p2", "p2.json"), "tune": G_("control", "first", "tune.json"), "test": G_("control", "first", "test.json")}
few = [("grid", "G09_A_nf"), ("grid", "G09_B_nf"), ("p1", "R2D1_A_n0.0038_0"), ("p1", "R2D1_B_n0.0038_0"), ("p2", "R2D1_B_n0.0152_0"), ("tune", "C5_A_nf"), ("tune", "C5_B_nf"), ("tune", "C5_A_n1_0")]
rows, want = [], []
for f, path in FILES.items():
    d = json.load(open(path, encoding="utf-8")); Z = np.array(d["Zre"]) + 1j * np.array(d["Zim"])
    for i, r in enumerate(d["job"]["rows"]):
        if (dev == "cpu" and (f, r["tag"]) not in few) or r.get("cell", "G1") != "G1" or r.get("edge", "E6") != "E6" or d["job"].get("fs", 1.0) != 1.0:
            continue
        if dev == "cuda" and not (f in ("tune", "test") or r["tag"].startswith(("G09_", "R2D1_"))):
            continue
        rows.append(dict(r, tag=f + ":" + r["tag"])); want.append((Z[i], d["umax"][i], d.get("device", "cpu")))
job = dict(cell="G1", N=99, npp=400, Tset=150.0, nslots=17, feed="top", rows=rows); base = os.path.join(HERE, "t1_%s_%s" % (dev, ends))
json.dump(job, open(base + ".job.json", "w"))
C.install(ends=ends, R=0.0, graph=dev == "cuda")
import g3_row
sys.argv = ["g3_row.py", base + ".job.json", base + ".json"]; t0 = time.time(); g3_row.main(); s = time.time() - t0
d = json.load(open(base + ".json")); Z = np.array(d["Zre"]) + 1j * np.array(d["Zim"]); res = []
for i, r in enumerate(rows):
    res.append((r["tag"], float(np.abs(Z[i] - want[i][0]).max()), abs(d["umax"][i] - want[i][1]), want[i][2]))
print("%s, conditions of Part VI (%s): %d stored rows, %.0f s" % (dev, ends, len(rows), s))
for f in FILES:
    q = [x for x in res if x[0].startswith(f + ":")]
    if q:
        print("  %-5s (stored from %s) %3d rows: largest difference of a drain phasor %.1e, of a largest fluid speed %.1e%s" % (f, "/".join(sorted({x[3] for x in q})), len(q), max(x[1] for x in q), max(x[2] for x in q), "   " + ", ".join(x[0].split(":")[1] for x in q) if dev == "cpu" else ""))
json.dump(dict(rows=[dict(tag=x[0], dZ=x[1], du=x[2]) for x in res], seconds=s), open(base + "_diff.json", "w"), indent=0); os.remove(base + ".json"); os.remove(base + ".job.json")
