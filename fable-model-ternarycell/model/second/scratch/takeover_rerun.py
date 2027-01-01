# -*- coding: utf-8 -*-
"""Take-over check (second subagent of the first sitting, 27 December 2026): tiles of stored rows run again with the first subagent's processor engine, whole tiles of 16 rows, as they were run.
    takeover_rerun.py <row file> <first row> <number of rows>      -> scratch\\takeover_<file>.json"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); sys.path.insert(0, TOP)
import numpy as np
import arms8 as A

name, a, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); f = os.path.join(TOP, "rows", name); D = A.load(f); old = D["rows"][a:a + n]; keys = ("y", "umax", "density_min", "lost", "lost_at", "file"); dtype = D["runs"][0]["precision"]; t = time.time()
new, info = A.run([{k: v for k, v in r.items() if k not in keys} for r in old], dtype); sec = time.time() - t; pk = lambda r: A.unpack(A.pack(r["y"])); d = [np.abs(pk(x) - y["y"]) for x, y in zip(new, old)]; same_nan = all(np.array_equal(np.isnan(pk(x)), np.isnan(y["y"])) for x, y in zip(new, old))
out = dict(file=name, rows=[a, a + n - 1], precision=dtype, noise=info[0]["noise"], largest_difference_y=float(max(np.nanmax(x) for x in d)), values=int(sum(np.isfinite(x).sum() for x in d)), same_missing=bool(same_nan), largest_difference_speed=float(max(abs(x["umax"] - y["umax"]) for x, y in zip(new, old))), largest_difference_density=float(max(abs(x["density_min"] - y["density_min"]) for x, y in zip(new, old))), lost=[(y["cell"], y["kind"], x["lost_at"], y["lost_at"]) for x, y in zip(new, old) if x["lost"] or y["lost"]], seconds=round(sec, 1), finished=time.strftime("%H:%M:%S"), python=sys.executable)
json.dump(out, open(os.path.join(HERE, "takeover_" + name), "w"), indent=1); print(json.dumps(out), flush=True)
