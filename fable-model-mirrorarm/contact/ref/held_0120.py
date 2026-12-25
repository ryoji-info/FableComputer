# -*- coding: utf-8 -*-
"""Part VI's second published clock without drift, 0.120, on 100, 200 and 400 cells (reference subagent, 23 December 2026).  Reads held_N_*_published.json, writes held_0120.json and held_0120.md.
Kept apart from held_ref.json, which was complete (with its hash) before these runs."""
import json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
out, L = [], ["**The published clock 0.120 of the version without drift** (read ends 38.864 / 42.864; file `held_0120.json`).", "", "| form, R | cells | bit 0 | bit 1 | angle (degrees) | unequal bits | over R = 0 | largest speed |", "|---|---|---|---|---|---|---|---|"]
for f in ("density", "pressure", "R_rest", "R_now"):
    for R in (0.0, 57.2):
        for N in (100, 200, 400):
            rows = [r for r in json.load(open(os.path.join(HERE, "held_N_%d_published.json" % N)))["rows"] if r["form"] == f and r["R"] == R and r["A"] == 0.12]
            if not rows:
                continue
            a, b = [next(r for r in rows if r["sig"] == s) for s in (-0.20, 0.40)]
            za, zb = [np.array([complex(*z) for z in x["Z"]])[:2] for x in (a, b)]
            u = np.abs(zb - za)
            rec = dict(form=f, R=R, cells=N, size0=np.abs(za).tolist(), size1=np.abs(zb).tolist(), angle_deg=np.degrees(np.angle(zb / za)).tolist(), unequal=u.tolist(), speed=max(a["umax"], b["umax"]))
            base = [x for x in out if x["R"] == 0 and x["cells"] == N and x["form"] == ("pressure" if f == "pressure" else "density")]
            rec["over_ideal"] = (u / np.array(base[0]["unequal"])).tolist() if base else [1.0, 1.0]
            out.append(rec)
            L.append("| %s, %g | %d | %.4f / %.4f | %.4f / %.4f | %+.2f / %+.2f | %.4f / %.4f | %.3f | %.3f |" % (f, R, N, *rec["size0"], *rec["size1"], *rec["angle_deg"], *rec["unequal"], rec["over_ideal"][1], rec["speed"]))
json.dump(out, open(os.path.join(HERE, "held_0120.json"), "w"), indent=1)
open(os.path.join(HERE, "held_0120.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
