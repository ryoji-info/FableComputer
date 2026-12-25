# -*- coding: utf-8 -*-
"""Extra check of the contact value.  Arm A holds bit 0 in the slots 0, 1, 2 and 3, so its slot 2 without noise is the held state of bit 0 (three slots, the third one read), which was run
in other jobs and with the other engine of the same code (contact_second.py; the rows with noise ran with contact_fast.py).  The two must agree far better than two contacts differ."""
import json
import os

import numpy as np

import reader as R
import recount as Q

HERE = os.path.dirname(os.path.abspath(__file__)); CONTACT = os.path.dirname(HERE)
H = {}
for f in (os.path.join(CONTACT, "second", "held_second.json"), os.path.join(CONTACT, "second2", "held2_second.json")):
    for r in json.load(open(f, encoding="utf-8"))["rows"]:
        if r.get("cells", 240) == 240 and r.get("variant", "main") == "main":                 # the morning's file also holds other forms of the source end at 0 and 57.2 ohm um
            H.setdefault((r["design"], r.get("R", r.get("contact")), r.get("law", 0) or 0, round(r["clock"], 3), r["bit"]), []).append((np.array(r["Z"], float) @ np.array([1, 1j]), f, {k: v for k, v in r.items() if not isinstance(v, list)}))
print("held states:", len(H), "; places with more than one:", sum(len(v) > 1 for v in H.values()))
print("one of the morning's rows:", H["N", 57.2, 0, 0.14, 0][0][2])
rows, _ = Q.read_files(); out = []
for r in rows:
    if r["scale"] == 0 and r["arm"] == "A":
        k = (r["design"], r["R"], r["law"], round(r["clock"], 3), 0)
        if k not in H:
            print("no held state:", k); continue
        for z, f, q in H[k]:
            other = min((np.abs(r["Z"][2] - v[0][0]).max(), kk) for kk, v in H.items() if kk[0] == k[0] and kk[3:] == k[3:] and kk != k)
            out.append((np.abs(r["Z"][2] - z).max(), r["set"], r["clock"], abs(z[1]), other, f.split("\\")[-1], max(r["umax_slot"][:3]), q.get("umax_whole_run", q["umax"])))      # both over the three slots (umax of held_second.json is that of the whole run)
out.sort(key=lambda t: t[0], reverse=True)
print("%d rows compared; largest difference of slot 2 from the held state at any of the five read ends:" % len(out))
for x in out[:12]:
    print("   %.2e   %-18s clock %.3f  size %.4f   nearest other contact %.2e away (%s, law %s)   %s   umax slots 0 to 2 %.6f, held %.6f" % (x[0], x[1], x[2], x[3], x[4][0], x[4][1][1], x[4][1][2], x[5], x[6], x[7]))
print("median %.2e; smallest distance of the nearest other contact %.2e; every row nearest to its own: %s" % (np.median([x[0] for x in out]), min(x[4][0] for x in out), all(x[0] < x[4][0] for x in out)))
print("largest ratio (distance to the own held state) / (distance to the nearest other one): %.4f" % max(x[0] / x[4][0] for x in out))
print("largest difference of the largest fluid speed over slots 0 to 2: %.1e" % max(abs(x[6] - x[7]) for x in out))

