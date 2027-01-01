# Copy of part8\cloud\part8-cloud-model\model\s1_read.py (the author's cloud task, 26 and 27 December 2026), made by lane design on 27 December 2026 to check it.  Changed: this line only
# -*- coding: utf-8 -*-
"""s1_read.py: reads s1_free.json.  Everything is given in units of the step: the distance between the reads of an arm at bit 1 levels (H) and at bit 0 levels (L) with the full clock.
A cell with weight +1 or -1 and its clock on gives +1 or -1 step; "along" is along the read axis (through H and L), "across" is at right angles to it (a reader that projects on the axis does not see it).
Usage: python3 s1_read.py s1_free.json"""
import json
import sys

import numpy as np

d = json.load(open(sys.argv[1]))
P7 = {"0.85": (0.578, 0.570), "0.4": (0.400, 0.396)}          # twice Part VII's smallest margin of two strip-read arms, first; second code (Table 8)
for ps, r in d.items():
    m, y = r["meta"], np.array(r["re"]) + 1j * np.array(r["im"])
    S = y.shape[1]
    ix = lambda group, **kw: [i for i, q in enumerate(m) if q["group"] == group and all(abs(q[k] - v) < 1e-9 if isinstance(v, float) else q[k] == v for k, v in kw.items())]
    one = lambda group, **kw: ix(group, **kw)[0]
    YH, YL, YM = (y[one("ref", lev=k), -1] for k in "HLM")
    D = YH - YL
    step, ax = abs(D), D / abs(D)
    u = lambda z: z * np.conj(ax) / step                         # complex: real part along the axis, imaginary part across, in steps
    Y = {"H": YH, "L": YL}
    print("\nfriction time %s ps, clock %.3f, strip-read arm, 100 cells per half; no row lost: %s" % (ps, r["clock"], all(v is None for v in r["dead"])))
    print("  step %.4f of the rest density (Part VII's two codes: %.3f; %.3f), axis at %.1f deg; halfway levels lie %+.3f steps from the middle (across %+.3f)" % (step, *P7[ps], np.degrees(np.angle(D)), u(YM - 0.5 * (YH + YL)).real, u(YM - 0.5 * (YH + YL)).imag))
    print("  held levels, clock on in every slot: slots 1 to %d differ from the last by at most %.4f steps; largest speed %.3f, lowest density %.3f (limits of Part VII: 0.36 and 0.45)" % (
        S - 1, max(abs(u(y[one("ref", lev=k), 1:] - Y[k])).max() for k in "HL"), max(r["umax"][one("ref", lev=k)] for k in "HL"), min(r["hmin"][one("ref", lev=k)] for k in "HL")))
    # the burst present or absent
    e = {k: [] for k in ("on after on", "on after off", "off after on", "off after off")}
    for k in "HL":
        i = one("hist", lev=k)
        g = np.array(m[i]["gate"])
        for s in range(1, S):
            key = ("on" if g[s] else "off") + " after " + ("on" if g[s - 1] else "off")
            e[key].append(u(y[i, s] - g[s] * Y[k]))
    print("  burst present or absent (held levels), difference from the ideal read, largest along / across: " + "; ".join("%s %.4f / %.4f" % (k, max(abs(np.real(v))), max(abs(np.imag(v)))) for k, v in e.items()))
    cell = y[one("hist", lev="H")] - y[one("hist", lev="L")]
    g = np.array(m[one("hist", lev="H")]["gate"])
    print("     the cell (H against L) in these slots: %s steps along" % " ".join("%.3f" % v for v in u(cell[1:]).real))
    # weights swapped in
    ch, st = [], []
    for i in ix("swap"):
        b, g = np.array(m[i]["bits"]), np.array(m[i]["gate"])
        for s in range(1, S):
            v = u(y[i, s] - g[s] * (YH if b[s] else YL))
            (ch if b[s] != b[s - 1] else st).append((v, g[s]))
    for nm, L in (("first slot after a change of level", ch), ("other slots", st)):
        for gg, gn in ((1, "burst on"), (0, "burst off")):
            v = np.array([a for a, q in L if q == gg])
            if len(v):
                print("  levels changing between slots, %s, %s (%d slots): largest difference along %.4f, across %.4f" % (nm, gn, len(v), abs(v.real).max(), abs(v.imag).max()))
    # smaller clocks
    cs = sorted({q["c"] for q in m if q["group"] == "size" and q["c"] > 0})
    tab = [(0.0, 0j)] + [(c, u(y[one("size", lev="H", c=c), -1] - y[one("size", lev="L", c=c), -1])) for c in cs] + [(1.0, u(D))]
    print("  smaller clocks, the cell's read in steps (along, across): " + "; ".join("clock x %.2f: %.3f, %+.3f" % (c, v.real, v.imag) for c, v in tab[1:-1]))
    iH, iL = one("size", lev="H", c=-1.0), one("size", lev="L", c=-1.0)
    gq = np.array(m[iH]["gate"])
    lut = {round(c, 6): v for c, v in tab}
    dv = np.array([u(y[iH, s] - y[iL, s]) - lut[round(gq[s], 6)] for s in range(1, S)])
    print("     clock size changing from slot to slot (0, 1/3, 2/3, 1): the cell differs from the held table by at most %.4f along, %.4f across" % (abs(dv.real).max(), abs(dv.imag).max()))
    # weight on the inner gate alone
    for o in (0.20, 0.60, 1.00):
        a, b = (y[i, -1] for i in ix("inner", o=o))
        print("  weight on the inner S gate alone, outer gates held at %.2f: step %.3f of the full step, %.1f deg from its axis" % (o, abs(a - b) / step, np.degrees(np.angle((a - b) / D))))
    # unequal arms
    for f in (0.98, 0.99, 1.01, 1.02):
        v = [u(y[one("len", lev=k, f=f), -1] - Y[k]) for k in "HL"]
        print("  one arm of a cell cut x %.2f: what is left of a zero: at H levels %+.3f along, %+.3f across; at L levels %+.3f along, %+.3f across" % (f, v[0].real, v[0].imag, v[1].real, v[1].imag))
    for f in (0.99, 1.01):
        for key, nm in (("d_out", "outer"), ("d_in", "inner")):
            s = "  arm x %.2f trimmed by its %s S gates:" % (f, nm)
            for k in "HL":
                pts = sorted([(m[i][key], u(y[i, -1] - Y[k])) for i in ix("trim", lev=k, f=f) if abs(m[i][key]) > 0] + [(0.0, u(y[one("len", lev=k, f=f), -1] - Y[k]))])
                x, v = np.array([p[0] for p in pts]), np.array([p[1] for p in pts])
                cr = [j for j in range(len(x) - 1) if v[j].real * v[j + 1].real <= 0]
                if cr:
                    j = cr[0]
                    w = v[j].real / (v[j].real - v[j + 1].real)
                    s += " %s levels: zero along the axis at a shift of %+.3f, then %+.3f across;" % (k, x[j] + w * (x[j + 1] - x[j]), (v[j] + w * (v[j + 1] - v[j])).imag)
                else:
                    s += " %s levels: no zero within %+.2f to %+.2f (along %+.3f to %+.3f);" % (k, x[0], x[-1], v[0].real, v[-1].real)
            print(s)
    print("  all rows: largest speed %.3f, lowest density %.3f" % (max(r["umax"]), min(r["hmin"])))
