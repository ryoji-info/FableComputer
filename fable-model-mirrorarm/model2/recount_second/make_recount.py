# -*- coding: utf-8 -*-
"""Puts recount_A.json, recount_B1.json and recount_held.json together: recount_second.json (common\\result_schema2.md, part 2; the sets of part B1 under "B1", as in part 3; extra keys stay)."""
import json, os, time
import rowfiles as F

L = lambda n: json.load(open(os.path.join(F.HERE, n), encoding="utf-8")); a, b, h = L("recount_A.json"), L("recount_B1.json"), L("recount_held.json")
for s in b["sets"]:
    if s["law"] == "G":
        s["held_150_ohm_um"] = {d: {k: h["G %s R=150" % d][k] for k in ("wave_unequal", "sizes", "angle_deg", "read_end", "umax", "density_min")} for d in ("N", "D")}
out = dict(code="second", made_by="recount", written=time.strftime("%Y-%m-%d %H:%M:%S"), read="y of PLAN2.md, 1.5; output of a mirrored arm made here from its two ends", files=dict(a["files"], **b["files"]), sets=a["sets"], B1=b["sets"])
p = os.path.join(F.HERE, "recount_second.json"); assert not os.path.exists(p), "exists already; it is not overwritten"
json.dump(out, open(p, "w", encoding="utf-8"), indent=1, allow_nan=False); print("recount_second.json  %s  SHA-256 %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), F.sha(p)))
for n in ("recount_A.json", "recount_B1.json", "recount_held.json", "recount_A_details.json", "recount_B1_details.json"):
    print("%s  SHA-256 %s" % (n, F.sha(os.path.join(F.HERE, n))))
