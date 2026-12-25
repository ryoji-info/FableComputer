# -*- coding: utf-8 -*-
"""Why does the linear prediction miss the noise of P6D-M?  The noise in the stored rows (64 pairs, scale 1), split by direction, by the bit of the slot before, by slot and by read end, against own2_<job>.json.
look_drift.py <set> [<set> ...]"""
import json, math, os, sys
import numpy as np
from second_reading import everything, group, READ_ENDS, PAIRS_AB, COUNTED, HERE
D = everything("rows"); D.update(everything("b_rows")); ME = json.load(open(os.path.join(HERE, "recount_second.json"), encoding="utf-8"))


def ell(C):
    w, v = np.linalg.eigh(C); a = math.degrees(math.atan2(v[1, 1], v[0, 1])) % 180; return "%.5f, %.5f, largest at %5.1f deg" % (math.sqrt(w[0]), math.sqrt(w[1]), a)


for name in sys.argv[1:]:
    S = next(s for s in ME["sets"] + ME["B1"] if s["name"] == name); c = S["nominal_clock"]; e0 = READ_ENDS.index(next(k for k in S["clocks"] if k["clock"] == c)["read_end"] or 46.864); f = os.path.join(HERE, "own2_%s.json" % name); own = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else None
    free = group(D, name, "tune", 0, c)[0]; P = group(D, name, "test", 1, c); print("== %s, clock %.3f, %d pairs; read end used %.3f" % (name, c, len(P), READ_ENDS[e0]))
    for e in range(5):
        R = {}                                                                           # (bit, bit before) -> residuals; slot -> residuals
        for p in P:
            for i in (0, 1):
                for s in COUNTED:
                    q = p[i]["y"][s][e] - free[i]["y"][s][e]; b, b0 = PAIRS_AB[s][i], PAIRS_AB[s - 1][i]; R.setdefault((b, b0), []).append(q)
        for b in (0, 1):
            z = np.array(R[b, 0] + R[b, 1]); v = np.stack([z.real, z.imag]); one = lambda z: math.sqrt((abs(np.array(z)) ** 2).mean() / 2); amp = [abs(free[i]["y"][s][e]) for i in (0, 1) for s in COUNTED if PAIRS_AB[s][i] == b]; ph = np.mean([free[i]["y"][s][e] for i in (0, 1) for s in COUNTED if PAIRS_AB[s][i] == b])
            print("  read end %.3f bit %d: per quadrature %.5f (after 0: %.5f, after 1: %.5f, n %d); smallest, largest direction %s | mean shift %.5f at %.0f deg | noise-free size %.4f to %.4f, mean phase %.1f" % (READ_ENDS[e], b, one(z), one(R[b, 0]), one(R[b, 1]), len(z), ell(v @ v.T / z.size), abs(z.mean()), math.degrees(np.angle(z.mean())), min(amp), max(amp), math.degrees(np.angle(ph))))
            if own and e == e0:
                for q in own["rows"]:
                    if q["bit"] == b: C = np.array(q["cov"]) / 0.686; print("       own program, clock %.3f: per quadrature %.5f; smallest, largest direction %s" % (q["clock"], math.sqrt(np.trace(C) / 2), ell(C)))
