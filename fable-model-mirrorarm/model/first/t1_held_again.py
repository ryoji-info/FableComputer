# -*- coding: utf-8 -*-
"""Test 1 of the plan's stage 1: the contact test's held states of this code come out again from the new module (quarter cell, R = 0, 57.2, 150 ohm um, design N, no drift).
Compared: every stored row of contact\\first\\held_first.json with design N, 99 cells, these contacts, forms "density" and "pressure": the phasors at the five read ends of the third slot and the
largest fluid speed.      usage: t1_held_again.py cpu|card"""
import json
import os
import sys
import time

import numpy as np

import cellmodel as M

OLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "first", "held_first.json")
dev = sys.argv[1]
old = [r for r in json.load(open(OLD, encoding="utf-8"))["rows"] if r["design"] == "N" and r["contact"] in (0, 57.2, 150) and r["cells"] == 99 and r["variant"] in ("density", "pressure")]
print("%d stored rows; contacts %s, variants %s, clocks %s" % (len(old), sorted({r["contact"] for r in old}), sorted({r["variant"] for r in old}), sorted({r["clock"] for r in old})))
geo = M.Geo("quarter")
rows = [dict(tag="%s_%g_%g_%d" % (r["variant"], r["contact"], r["clock"], r["bit"]), form="P", fast={"T": r["clock"]}, lv0={"S1": r["level"]}, lv1={"S1": r["level"]}, R=r["R_used"], end=r["variant"]) for r in old]
job = M.Job(geo, rows, nslots=3)
if dev == "cpu":
    import msim
    msim.torch.set_num_threads(2)
    res = msim.run(job)
else:
    import card
    res = card.run(job)
Z = res["Z"][:, :, 2]; Zo = np.array([[complex(*z) for z in r["Z"]] for r in old]); uo = np.array([r["umax"] for r in old]); fo = np.array([r["dead"] for r in old])
assert (fo == res["dead"]).all(), "another set of failed rows"
ok = ~fo
dZ, du = np.abs(Z - Zo)[ok], np.abs(res["umax"] - uo)[ok]
print("%s: %d rows compared (%d stored rows had failed, the same ones fail here), %.0f s" % (dev, ok.sum(), fo.sum(), res["seconds"]))
print("largest distance of a phasor %.2e (largest phasor %.3f), of the largest fluid speed %.2e" % (dZ.max(), np.abs(Zo[ok]).max(), du.max()))
tab = []
for c in (0, 57.2, 150):
    for v in ("density", "pressure"):
        line = []
        for k in sorted({r["clock"] for r in old}):
            i = [n for n, r in enumerate(old) if r["contact"] == c and r["variant"] == v and r["clock"] == k]
            if len(i) == 2:
                line.append((k, abs(Zo[i[0], 1] - Zo[i[1], 1]), abs(Z[i[0], 1] - Z[i[1], 1])))
        if line:
            print("R = %-5g %-8s wave for unequal bits at 42.864, stored / new: %s" % (c, v, ", ".join("%.3f: %.5f / %.5f" % x for x in line)))
            tab.append(dict(R=c, form=v, clocks=[x[0] for x in line], stored=[x[1] for x in line], new=[x[2] for x in line]))
passed = bool(dZ.max() < 1e-6)
print("test 1 (%s): %s" % (dev, "passed" if passed else "FAILED"))
json.dump(dict(test=1, device=dev, rows=int(ok.sum()), largest_distance_Z=float(dZ.max()), largest_distance_speed=float(du.max()), passed=passed, table=tab, seconds=res["seconds"], time=time.strftime("%Y-%m-%d %H:%M:%S")),
          open(os.path.join(M.HERE, "t1_held_again_%s.json" % dev), "w"), indent=1)
