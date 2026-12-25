# -*- coding: utf-8 -*-
"""Regression on rows that both parts of the test have run on the graphics processor: the noise-free pair at 57.2 ohm um, clock 0.140 (this morning's trial, first/tiny/tune_0.json) against the same
pair in my tuning rows; and the held states of this morning against the noise-free pairs of every set (sizes of the two waves at the same read end; a held state is the answer to a constant bit,
a tuning row switches bits, so these two agree only as well as the drain forgets the slot before)."""
import cmath, glob, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); new = {}
for f in glob.glob(os.path.join(HERE, "rows", "tune_*.json")):
    if not f.endswith(".job.json"):
        d = load(f)
        for i, r in enumerate(d["job"]["rows"]):
            if r["scale"] == 0:
                new[r["design"], r["R"], r["law"], r["rule"], r["clock"], r["arm"]] = (np.array(d["Zre"][i]) + 1j * np.array(d["Zim"][i]), d["umax"][i], np.array(r["bits"]))
d = load(HERE, "..", "first", "tiny", "tune_0.json"); big = 0.0
for i, r in enumerate(d["job"]["rows"]):
    if r["noiseA"] == 0:
        a = r["tag"].split("_")[-2]; z, u, b = new["N", 57.2, 0.0, "B", 0.14, a]; assert list(b) == r["bits"]; e = float(np.abs(z - (np.array(d["Zre"][i]) + 1j * np.array(d["Zim"][i]))).max()); big = max(big, e, abs(u - d["umax"][i])); print("trial row %s against mine: largest difference of a phasor %.1e, of the largest speed %.1e" % (r["tag"], e, abs(u - d["umax"][i])))
print("noise-free pair of this morning's trial comes out again:", big < 1e-12)
held = {(r["design"], float(r["contact"]), 0.0, r["clock"], r["bit"]): r["Z"] for r in load(HERE, "..", "first", "held_first.json")["rows"] if r["cells"] == 99 and r["variant"] == "density" and not r["dead"]}
held.update({(r["design"], r["R"], r["law"], r["clock"], r["bit"]): r["Z"] for r in load(HERE, "held2_first.json")["rows"] if not r["failed"]}); worst = {}
for (de, R, a, rule, A, arm), (z, u, b) in new.items():
    for bit in (0, 1):
        if (de, R, a, A, bit) in held:
            for e in range(2):                                      # read ends 38.864 and 42.864 (window still full)
                h = complex(*held[de, R, a, A, bit][e]); q = z[e][1:][b[1:] == bit]; k = (de, R, a); worst[k] = max(worst.get(k, 0), float(np.abs(q - h).max() / abs(h)))
print("largest relative difference between a slot of the noise-free rows and the held state of the same bit (read ends 38.864, 42.864):")
for k in sorted(worst):
    print("  design %s, contact %g, law %g: %.1e" % (*k, worst[k]))
