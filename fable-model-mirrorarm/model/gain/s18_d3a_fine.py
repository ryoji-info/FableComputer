# -*- coding: utf-8 -*-
"""Second sitting, D3(a), finer: around the best points of d3a_wave_m3.json, with the contacts of the plan.  Same definition of the gain as d3a_wave.py (response to a weak input of the best and of the worst phase, over the response of the same
cell without clock); besides, the response over the largest passive response of the cell at any length (is anything won against a cell in resonance?).
usage: s18_d3a_fine.py <m> [wide]   (wide: larger clocks and lengths further out, no contact; added after the first scan had its best point at its edge)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d3a_wave import *

torch.set_num_threads(2)
if __name__ == "__main__":
    m = int(sys.argv[1])
    wide = "wide" in sys.argv; A = [0.0, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35] if wide else [0.0, 0.03, 0.05, 0.075, 0.10, 0.125, 0.15]
    F = [0.52, 0.56, 0.60, 0.64, 0.68, 0.72, 0.76, 1.00, 1.20, 1.30, 1.40, 1.50] if wide else [0.68, 0.72, 0.76, 0.80, 0.84, 0.88, 1.00]
    cells = [dict(stack=st, len=tuple(f * v for v in ln), form="V", dr=[("TR", 1, a, 0.0, "cw"), ("TL", 1, -a, 0.0, "cw")], A=a, f=f, con=k, **CON[k]) for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)) for k in (("none",) if wide else ("none", "c50", "c220")) for f in F for a in A]
    o = response(cells, m)
    res = []
    for w, r in zip(cells, o):
        same = [(v, x) for v, x in zip(cells, o) if v["stack"] == w["stack"] and v["con"] == w["con"] and v["A"] == 0.0]
        p = next(x for v, x in same if v["f"] == w["f"])
        res.append(dict(stack="/".join(map(str, w["stack"])), con=w["con"], f=w["f"], A=w["A"], passive=p["best"], passive_max=max(x["best"] for _, x in same), gain_best=r["best"] / p["best"], gain_worst=r["worst"] / p["best"], **r))
    json.dump(res, open(os.path.join(HERE, "s18_d3a_%s_m%d.json" % ("wide" if wide else "fine", m)), "w"), indent=0)
    for st in ("5/5/5", "2/2/2"):
        for k in (("none",) if wide else ("none", "c50", "c220")):
            s = [r for r in res if r["stack"] == st and r["con"] == k]
            ins = [r for r in s if r["urun"] <= CEIL and not r["dead"] and r["A"] > 0]
            b = max(ins, key=lambda r: r["gain_best"])
            c = max(ins, key=lambda r: r["best"])
            print("%s %-4s largest gain %.3f (worst phase %.3f) at lengths x %.2f, clock %.3f, speed %.3f, clock wave %.3f, response %.2f; largest response with clock %.2f (x %.2f, clock %.3f), without clock %.2f" % (
                st, k, b["gain_best"], b["gain_worst"], b["f"], b["A"], b["urun"], b["wave"], b["best"], c["best"], c["f"], c["A"], c["passive_max"]))
            if k == "none":
                for f in F:
                    print("     x %.2f  %s" % (f, "  ".join("%.3f/%.2f(%.2f)" % (r["gain_best"], r["gain_worst"], r["urun"]) for r in s if r["f"] == f)))
