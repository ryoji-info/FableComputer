# -*- coding: utf-8 -*-
"""The read of part A against the density of the last cell on rows without noise: held states (rows/held_01.json) and the noise-free pairs of the tuning rows.  No run.
"Part VI's y": h - h_ref in the last cell, one sample every 32 steps (Part VI's own read).  "last cell, 4 samples": the same cell, mean over the samples after 8, 16, 24, 32 steps."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import driveb as D
z = lambda r, k: np.array([complex(*v) for v in r[k]]); meta = json.load(open(os.path.join(HERE, "held_second.json")))["rows"]; raw = json.load(open(os.path.join(HERE, "rows", "held_01.json")))["rows"]; rows = []
for a, b in zip(meta, raw):
    assert a["clock"] == b["clock"] and a["bit"] == b["bit"] and a["Z"] == b["Z"]; rows.append(dict(b, geometry=a["geometry"], R_ohm_um=a["R_ohm_um"], contact=a["contact"]))
P = ["| rows without noise | number of rows | part A as written - Part VI's y | part A without the clock's swing, divisor exact - Part VI's y | the same - last cell, 4 samples |", "|---|---|---|---|---|"]
G = [("held, mirrored arm, clocks up to 0.140", lambda r: r["geometry"] == "mirror" and r["clock"] < 0.15), ("held, mirrored arm, clocks 0.180 and 0.240", lambda r: r["geometry"] == "mirror" and r["clock"] > 0.15), ("held, quarter cell, ideal end, clocks up to 0.140", lambda r: r["R_ohm_um"] == 0 and r["clock"] < 0.15),
     ("held, quarter cell, ideal end, clocks 0.180 and 0.240", lambda r: r["R_ohm_um"] == 0 and r["clock"] > 0.15), ("held, quarter cell, 150 ohm um, all clocks up to 0.400", lambda r: r["R_ohm_um"] == 150)]
for lab, f in G:
    q = [r for r in rows if f(r) and not r["failed"]]; P.append("| %s | %d | %s |" % (lab, len(q), " | ".join("%.4f" % max(np.abs(z(r, a) - z(r, b)).max() for r in q) for a, b in (("Z", "Z_part6"), ("Z_plan_y", "Z_part6"), ("Z_plan_y", "Z_cell")))))
S = D.stored()
for n, st in D.SETS.items():
    q = [S.get(D.key(r)) for c in st["clocks"] for r in D.rows_of(st, "tune", 0, c)]
    if all(r is not None for r in q):
        P.append("| noise-free pairs of the set %s, slots 1 to 16, read ends 38.864 to 50.864 | %d | %s |" % (n, len(q), " | ".join("%.4f" % max(np.abs(r[a][:4, 1:] - r[b][:4, 1:]).max() for r in q) for a, b in (("Z", "Z_part6"), ("Z_plan_y", "Z_part6"), ("Z_plan_y", "Z_cell")))))
t = "\n".join(P); print(t); open(os.path.join(HERE, "logs", "read_check.md"), "w", encoding="utf-8").write(t + "\n")
