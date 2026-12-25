# -*- coding: utf-8 -*-
"""Quick look, processor: the copied step against GSim.run of the package (bit for bit), and the new source end without a contact against the stored results of
control/source_closure.py (form "density", 99 cells)."""
import cmath, json, math, os, sys
os.environ["HA_DEVICE"] = "cpu"
import numpy as np
import contact_first as C
C.torch.set_num_threads(2)
import held as H
CASES = [("no drift, 0.140, bit 0", 0.0, 0.140, -0.20), ("no drift, 0.140, bit 1", 0.0, 0.140, 0.40), ("final design, bit 0", 0.5, 0.060, -0.20), ("final design, bit 1", 0.5, 0.060, 0.40)]
rows = [dict(J=f * C.JTH, A=a, s=s) for _, f, a, s in CASES]
st = [r for r in json.load(open(os.path.join(C.PACK, "control", "source_closure_first.json"), encoding="utf-8")) if r["cells"] == 99]
res = {}
for ends in ("package", "copy", "wave"):
    r = res[ends] = H.run_held(rows, ends=ends)
    print("%-8s %5.1f s" % (ends, r["seconds"]), flush=True)
print("copied step against the package's: largest difference of a phasor %.1e, of a speed %.1e" % (np.abs(res["copy"]["Z"] - res["package"]["Z"]).max(), np.abs(res["copy"]["umax"] - res["package"]["umax"]).max()))
for i, c in enumerate(CASES):
    z = res["wave"]["Z"][i, 0, 2]
    for form in ("both", "density", "pressure"):
        q = [x for x in st if x["case"] == c[0] and x["form"] == form][0]; w = complex(*q["Z"])
        print("%-24s new end %.4f at %7.2f, speed %.4f | stored %-8s %.4f at %7.2f, speed %.4f | %+.2f %%, %+.2f deg, %+.2f %%" % (
            c[0], abs(z), math.degrees(cmath.phase(z)), res["wave"]["umax"][i], form, abs(w), math.degrees(cmath.phase(w)), q["umax"],
            100 * (abs(z) / abs(w) - 1), math.degrees(cmath.phase(z / w)), 100 * (res["wave"]["umax"][i] / q["umax"] - 1)))
