# -*- coding: utf-8 -*-
"""Output per input in one clock slot from rest, for mirrored cells (closed or with a wire at each end).  Written for claim 1.
Input: the two outer S gates +v / -v at 1 THz (right / left) in the clock window, v = 0.01 (density units, uniform form V unless the row says P); two runs with input phase 0 and 90 degrees.
Output, closed cell: odd part (right - left)/2 of the density at the ends minus what the gates ask for, phasor at 1 THz over the period that ends at 38.864; with wires: the odd part of the wires' potential x (1 - tS)/K_S(1),
that is the shift that a next S gate would get.  Largest and smallest singular value of the 2 x 2 response."""
import json
import sys
import time
import warnings

from tdg import *

warnings.filterwarnings("ignore")
CB = dict(stack=(28, 6, 50), len=(339.50314133528735, 201.97824595939963, 57.79712706354892), lev={"T": 0.224178726536608}, form="V")
AB = 0.3512137769964725
FREE = dict(stack=(50.84297184441983, 5.787586832655514, 65.76085619195831), len=(334.16589552584645, 219.60086715236585, 37.360904086012155), lev={"T": 0.26723793759161807}, form="V", load=dict(X=0.13023, R=57.2))
FIXED = dict(stack=(28, 6, 50), len=(316.9502288687551, 184.48013341967797, 49.037070828394825), lev={"T": 0.5529587913176541}, form="V", load=dict(X=0.16488, R=57.2))


def cellB(s=1.0, **kw):
    return dict(CB, **dict(dict(dr=[("So", 2, AB * s, 0.0, "win")]), **kw))


def cellFree(s=1.0, **kw):
    return dict(FREE, **dict(dict(dr=[("Si", 2, 0.27017853645548406 * s, 0.0, "win")]), **kw))


def cellFixed(s=1.0, **kw):
    return dict(FIXED, **dict(dict(dr=[("Si", 2, 0.31058338842649413 * s, 0.0, "win")]), **kw))


def scaled(row, f):
    return dict(row, len=tuple(f * v for v in row["len"]))


def slot_gain(cells, v=0.01, reads=(38.864,), log=True, chunk=24, **kw):
    """cells: list of (name, row).  Returns a list of dicts"""
    out = []
    rows = []
    for name, r in cells:
        for ph in (0.0, 90.0):
            rows.append(dict(r, dr=list(r.get("dr", [])) + [("SoR", 1, v, ph, "win"), ("SoL", 1, -v, ph, "win")]))
    for i in range(0, len(rows), chunk):
        o = run_slot(rows[i:i + chunk], reads=reads, **kw)
        for j in range(0, len(rows[i:i + chunk]), 2):
            name, r = cells[(i + j) // 2]
            res = dict(name=name, speed=float(max(o["umax"][j], o["umax"][j + 1])), place=float(o["ux"][j]), time=float(o["ut"][j]), hmin=float(min(o["hmin"][j], o["hmin"][j + 1])), dead=bool(~np.isnan(o["dead"][j]) or ~np.isnan(o["dead"][j + 1])))
            for te in reads:
                Z = o["Z"][te]
                if r.get("load"):
                    gS, gG, tS, tG = stack(r["stack"])
                    kS = stiff(1.0, gS)
                    odd = 0.5 * (Z[3] - Z[2]) * (1 - tS) / kS
                    sh = 0.5 * (Z[1] - Z[0])
                    res["sheet_%g" % te] = [float(x) for x in response(sh[j], sh[j + 1], v)]
                else:
                    odd = 0.5 * (Z[1] - Z[0])
                s = response(odd[j], odd[j + 1], v)
                res["gain_%g" % te] = [float(x) for x in s]
            out.append(res)
            if log:
                print("   %-34s gain %.3f / %.3f   largest speed %.4f at %.0f nm, t %.1f, lowest density %.3f %s" % (name, *res["gain_%g" % reads[0]], res["speed"], res["place"], res["time"], res["hmin"], "DEAD" if res["dead"] else ""), flush=True)
    return out, o["d"]


if __name__ == "__main__":
    p = int(sys.argv[1])
    ne = tuple(int(x) for x in sys.argv[2:5])
    tag = sys.argv[5] if len(sys.argv) > 5 else ""
    t = time.time()
    cells = []
    for kw in (0, 20):
        for s in (0, 0.5, 0.9, 1.0):
            cells.append(("B kw %g x %.2f" % (kw, s), cellB(s, kw=kw)))
    print("closed cell of run B; elements %s degree %d" % (ne, p))
    a, d = slot_gain(cells, ne=ne, p=p)
    print("   steps per period %d, %.0f s" % (d.npp, time.time() - t), flush=True)
    cells = []
    for nm, c in (("free", cellFree), ("fixed", cellFixed)):
        for kw in (0, 20):
            for s in (0, 0.9, 1.0):
                cells.append(("%s kw %g x %.2f" % (nm, kw, s), c(s, kw=kw)))
    print("cells with a wire at each end")
    b, d = slot_gain(cells, ne=ne, p=p)
    print("   steps per period %d, %.0f s" % (d.npp, time.time() - t), flush=True)
    json.dump(dict(ne=ne, p=p, npp=d.npp, closed=a, loaded=b), open("c1_slot_p%d_%d-%d-%d%s.json" % ((p,) + ne + (tag,)), "w"), indent=1)
