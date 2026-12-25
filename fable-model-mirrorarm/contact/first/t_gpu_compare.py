# -*- coding: utf-8 -*-
"""The new source end on the graphics processor (step recorded as a CUDA graph, held_first.json) against the processor (t_gpu_cpu.json, t2_no_contact.json): the same rows.  numpy not needed."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); rd = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
H = {(r["design"], r["contact"], r["clock"], r["bit"], r["cells"], r["variant"]): r for r in rd("held_first.json")["rows"]}
C = rd("t_gpu_cpu.json"); keys = [("N", 0, 0.14, 0, 99, "density"), ("N", 57.2, 0.4, 0, 99, "density"), ("D", 57.2, 0.06, 1, 99, "density"), ("D", 200, 0.32, 0, 99, "density"), ("N", 57.2, 0.14, 1, 99, "pressure")]
big = [0.0, 0.0]
for i, k in enumerate(keys):
    r = H[k]; d = max(abs(complex(*r["Z"][e]) - complex(C["re"][i][e][2], C["im"][i][e][2])) for e in range(5)); u = abs(r["umax"] - C["umax"][i]); big = [max(big[0], d), max(big[1], u)]
    print("design %s, contact %g, clock %.3f, bit %d, %s: largest difference of a phasor %.1e, of the speed %.1e" % (k[0], k[1], k[2], k[3], k[5], d, u))
for r in rd("t2_no_contact.json"):
    if r["form"] == "this test":
        k = ("N" if r["case"].startswith("no drift") else "D", 0, 0.14 if r["case"].startswith("no drift") else 0.06, int(r["case"][-1]), r["cells"], "density"); h = H[k]
        d = abs(complex(*h["Z"][0]) - complex(*r["Z"])); u = abs(h["umax"] - r["umax"]); big = [max(big[0], d), max(big[1], u)]
        print("design %s, contact 0, clock %.3f, bit %d, %d cells: phasor %.1e, speed %.1e" % (k[0], k[2], k[3], k[4], d, u))
print("largest of all: phasor %.1e, speed %.1e" % tuple(big))
