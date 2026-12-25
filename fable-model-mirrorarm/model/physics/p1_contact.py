# -*- coding: utf-8 -*-
"""P1: what the side contact at the node does, taken apart (kinetic, 353 K, 1 THz, form V).
  a) no contact,  b) contact takes density only,  c) density + the momentum loss X of the strip calculation (p1_strip.py) for the share t of electrons that enter,
  d) every electron density AND momentum at the full rate, uniformly over the width (upper bound; that is the 'exchange' of p1_arm.py).
t = R_min(n, 353 K)/R_c with R_min = 57.2 ohm um/(sqrt(n) F): share of the arriving electrons that enter a contact of R_c = 150 ohm um.
Then the best common factor of the lengths with c)."""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
import p1_arm as pa
from p1_strip import strip

T0 = time.time()
RC = 150.0


def share(n, rc=RC, T=353.0):
    return min(1.0, 57.2 / (math.sqrt(n) * ka.F_of(n, T)) / rc)


_X = {}


def loss(n, rc=RC, W=686.0, f=1.0):
    key = (round(n, 6), rc, W, f)
    if key not in _X:
        _X[key] = strip(W, share(n, rc), f)
    return _X[key]


def answer(nm, bit, mode, f=1.0, scale=1.0, left="odd", drives=("V",), rc=RC, W=686.0, **kw):
    ln, si, so, lc, gc = pa.ARMS[nm]
    if mode == "none":
        r = ka.arm(ln, si[bit], so[bit], 0.0, scale=scale)
        return complex(ka.solve(r, f, left, drives=drives, **kw)[0])
    r = ka.arm(ln, si[bit], so[bit], lc, Rc=rc, W=W, scale=scale)
    if mode == "full":
        return complex(ka.solve(r, f, left, drives=drives, **kw)[0])
    ex = [0.0] * len(r)
    if mode == "strip":
        ex[0] = loss(1 + si[bit], rc, W, f)
    return complex(ka.solve(r, f, left, drives=drives, iso=True, extra=ex, **kw)[0])


if __name__ == "__main__":
    out = {}
    print("check: iso with X = gam_c is the full exchange for the density and the momentum but not for higher harmonics; numbers below")
    for nm in ("M0 c50", "M0 c220", "MC1", "MC2", "MC3"):
        si = pa.ARMS[nm][1]
        A = [pa.fluid(nm, b, 1.0) for b in (0, 1)]
        dm = abs(A[1] - A[0])
        row = {}
        for mode in ("none", "density", "strip", "full"):
            z = [answer(nm, b, mode) for b in (0, 1)]
            row[mode] = abs(z[1] - z[0])
        X = [loss(1 + si[b]) for b in (0, 1)]
        print("%-8s model with contact %.3f | kinetic: none %.3f, density only %.3f, with the strip's momentum loss %.3f, full exchange %.3f | t %.2f %.2f, X %.3f%+.3fi %.3f%+.3fi per ps, gam_c %.2f %.2f per ps" % (
            nm, dm, row["none"], row["density"], row["strip"], row["full"], share(1 + si[0]), share(1 + si[1]), X[0].real, X[0].imag, X[1].real, X[1].imag, *[ka.arm(pa.ARMS[nm][0], si[b], 0.0, 250.0)[0]["gc"] for b in (0, 1)]), flush=True)
        out[nm] = dict(model=dm, **row)
    print("\nbest lengths with the strip's momentum loss:")
    for nm in ("M0 c220", "MC1", "MC2", "MC3"):
        A = [pa.fluid(nm, b, 1.0) for b in (0, 1)]
        am, dm = math.degrees(np.angle(A[1] / A[0])), abs(A[1] - A[0])
        rows = []
        for s in np.arange(0.74, 1.001, 0.02):
            z = [answer(nm, b, "strip", scale=float(s), nth=12, grade=5) for b in (0, 1)]
            rows.append([float(s), abs(z[0]), abs(z[1]), math.degrees(np.angle(z[1] / z[0])), abs(z[1] - z[0])])
        rows = np.array(rows)
        i = int(np.argmax(rows[:, 4]))
        j = slice(max(0, i - 1), i + 2)
        p = np.polyfit(rows[j, 0], rows[j, 4], 2)
        best = -p[1] / 2 / p[0]
        sa = float(np.interp(am, rows[:, 3], rows[:, 0])) if np.all(np.diff(rows[:, 3]) > 0) else float("nan")
        out[nm]["strip_rows"] = rows.tolist()
        out[nm]["best"] = [best, float(np.polyval(p, best))]
        print("%-8s model: angle %.1f, D %.3f.  " % (nm, am, dm) + "  ".join("%.2f: %.2f/%.2f %.0f D %.2f" % tuple(q) for q in rows))
        print("         largest D %.3f at %.3f (%.2f of the model); the model's angle at %.3f with D %.3f" % (np.polyval(p, best), best, np.polyval(p, best) / dm, sa, float(np.interp(sa, rows[:, 0], rows[:, 4])) if sa == sa else float("nan")), flush=True)
    json.dump(out, open(os.path.join(HERE, "p1_contact.json"), "w"), indent=1)
    print("time %.0f s" % (time.time() - T0))
