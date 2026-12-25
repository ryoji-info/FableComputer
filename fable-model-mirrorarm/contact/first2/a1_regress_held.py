# -*- coding: utf-8 -*-
"""Step A: my copies (contact_first.py, held.py of this folder) give this morning's held states again (first/held_first.json, run on the graphics processor).
The variant "contact follows the density" of the morning was a fixed resistance 57.2 (1 + level)^-1/2; here it is run through the new law with the exponent 0.5.
usage: a1_regress_held.py cpu      12 rows: both designs at the published clocks, contacts 0 and 57.2 with one R, and 57.2 with the law, both bits
       a1_regress_held.py cuda     all 246 rows of the morning's file on 99 grid cells   (start it through with_gpu.py)"""
import json, os, sys, time
dev = sys.argv[1]; os.environ["HA_DEVICE"] = dev
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import held as H
assert os.path.dirname(os.path.abspath(H.C.__file__)) == HERE and str(H.C.G.DEV) == dev, (H.C.__file__, H.C.G.DEV)
H.C.torch.set_num_threads(2); PUB = dict(N=0.140, D=0.060)
D = [r for r in json.load(open(os.path.join(HERE, "..", "first", "held_first.json"), encoding="utf-8"))["rows"] if r["cells"] == 99]
if dev == "cpu":
    D = [r for r in D if r["clock"] == PUB[r["design"]] and r["contact"] in (0, 57.2) and r["variant"] != "pressure"]
q = []
for r in D:
    law = 0.5 if r["variant"] == "contact follows the density" else 0.0
    q.append(dict(J=r["J"], A=r["clock"], s=r["level"], R=float(r["contact"]), law=law, form="pressure" if r["variant"] == "pressure" else "density"))
o = H.run_held(q, N=99, graph=True); rec = []
for i, r in enumerate(D):
    dz = max(abs(complex(*r[k][e]) - complex(o["Z"][i, e, s])) for k, s in (("Z", 2), ("Z_slot_before", 1)) for e in range(5)); du = abs(r["umax"] - float(o["umax"][i]))
    rec.append(dict(design=r["design"], contact=r["contact"], clock=r["clock"], bit=r["bit"], variant=r["variant"], dead_then=r["dead"], dead_now=bool(o["dead"][i]), dZ=dz, du=du))
json.dump(dict(device=dev, stored="first/held_first.json (cuda)", seconds=o["seconds"], rows=rec), open(os.path.join(HERE, "a1_regress_held_%s.json" % dev), "w"), indent=0)
ok = [x for x in rec if not x["dead_then"]]
print("%s  regression of the held states on the %s: %d rows in %.0f s; rows that failed this morning %d, now %d, the same rows: %s" % (time.strftime("%H:%M:%S"), dev, len(rec), o["seconds"], sum(x["dead_then"] for x in rec), sum(x["dead_now"] for x in rec), all(x["dead_then"] == x["dead_now"] for x in rec)))
for v in ("density", "contact follows the density", "pressure"):
    for d in "ND":
        for c in sorted({x["contact"] for x in ok}):
            w = [x for x in ok if (x["variant"], x["design"], x["contact"]) == (v, d, c)]
            if w and (dev == "cpu" or c in (0, 57.2)):
                print("  %s, contact %g, %s: %d rows, largest difference of a phasor %.1e, of a fluid speed %.1e" % (d, c, "one R" if v == "density" else "law with the exponent 0.5" if v[0] == "c" else "pressure form", len(w), max(x["dZ"] for x in w), max(x["du"] for x in w)))
b = max(ok, key=lambda x: x["dZ"]); print("largest difference of all %d rows that did not fail: phasor %.1e (design %s, contact %g, clock %.3f, bit %d, %s), fluid speed %.1e" % (len(ok), b["dZ"], b["design"], b["contact"], b["clock"], b["bit"], b["variant"], max(x["du"] for x in ok)))
print("passed (1e-12):", max(max(x["dZ"], x["du"]) for x in ok) <= 1e-12 and all(x["dead_then"] == x["dead_now"] for x in rec))
