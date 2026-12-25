# -*- coding: utf-8 -*-
"""T2 (and the held part of T1), read: no contact.  numpy only.
  1  Part VI's own conditions with the module loaded, against the package's control/source_closure_second.json (form "both")
  2  the package's forms density and pressure, made with this module's switches (drain in the ghost cell, state from the start of the step), against the same file
  3  what each correction of the ends does alone and together, in percent of the wave
  4  the corrected ends against the third program (control/source_third.json, 400 cells) and on finer grids
Read end 38.864, third slot, as in the stored files."""
import json, os, cmath, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
ST = {(r["form"], r["cells"], r["case"]): (complex(*r["Z"]), r["umax"]) for r in load(PKG, "control", "source_closure_second.json")}
TH = {(r["form"], r["cells"], r["case"]): (complex(*r["Z"]), r["umax"]) for r in load(PKG, "control", "source_third.json")}
CASES = ["no drift, 0.140, bit 0", "no drift, 0.140, bit 1", "final design, bit 0", "final design, bit 1"]; PAIRS = [("no drift, 0.140", 0, 1), ("final design", 2, 3)]
RUN = {}
for f in ("t1_held", "t2_120", "t2_240", "t2_480"):
    if os.path.exists(os.path.join(HERE, "raw", f + ".json")):
        d = load(HERE, "raw", f + ".json")
        for r in d["rows"]:
            RUN[(r.get("form", "published"), r.get("drain", ""), r.get("face", ""), d["cells"], r["case"])] = (complex(*r["Z"][2][0]), r["umax_all"], r["umax_x0"])
pct = lambda a, b: 100 * (a / b - 1); ang = lambda a, b: math.degrees(cmath.phase(a / b))

if ("published", "", "", 240, CASES[0]) in RUN:
    dz = [abs(RUN["published", "", "", 240, c][0] - ST["both", 240, c][0]) for c in CASES]; du = [abs(RUN["published", "", "", 240, c][1] - ST["both", 240, c][1]) for c in CASES]
    print("1  Part VI's own conditions, held states: largest difference from the stored result: wave %.1e, fluid speed %.1e" % (max(dz), max(du)))
for form, n in (("density", 240), ("pressure", 240), ("density", 480)):
    k = [(form, "published", "start", n, c) for c in CASES]
    if k[0] in RUN:
        print("2  form %-8s as control/source_forms.py has it, %d cells: largest difference from the stored result: wave %.1e, fluid speed %.1e" % (
            form, n, max(abs(RUN[a][0] - ST[form, n, c][0]) for a, c in zip(k, CASES)), max(abs(RUN[a][1] - ST[form, n, c][1]) for a, c in zip(k, CASES))))
for form in ("density", "pressure", "both_end"):
    for n in (240, 480):
        base = [RUN.get((form, "published", "start", n, c)) for c in CASES]
        if base[0] is None:
            continue
        print("\n3  form %s, %d cells: change against control/source_forms.py's way (wave: size in %% and phase in degrees; largest fluid speed in %%; wave for unequal bits in %%)" % (form, n))
        for lab, dr, fc in (("drain at x = L alone", "end", "start"), ("state at mid-step alone", "published", "mid"), ("both corrections", "end", "mid")):
            x = [RUN.get((form, dr, fc, n, c)) for c in CASES]
            if x[0] is None:
                continue
            print("   %-24s" % lab + " | ".join("%s: %+.2f %%, %+.2f deg, speed %+.2f %%" % (c.replace("no drift, ", "N ").replace("final design", "D"), pct(abs(a[0]), abs(b[0])), ang(a[0], b[0]), pct(a[1], b[1])) for c, a, b in zip(CASES, x, base)))
            print("   %-24s" % "" + " | ".join("unequal bits, %s: %+.2f %%" % (p, pct(abs(x[j][0] - x[i][0]), abs(base[j][0] - base[i][0]))) for p, i, j in PAIRS))
print("\n4  corrected ends against the third program (control/source_third.json): difference in % of the wave, degrees, % of the largest fluid speed; and the wave for unequal bits")
for form in ("density", "pressure", "both_end"):
    for n in (120, 240, 480):
        for lab, dr, fc in (("as source_forms.py", "published", "start"), ("corrected ends", "end", "mid")):
            x = [RUN.get((form, dr, fc, n, c)) for c in CASES]
            if x[0] is None or form == "both_end":
                continue
            t = [TH[form, 400, c] for c in CASES]
            print("   %-8s %-19s %3d cells: " % (form, lab, n) + " | ".join("%+.2f %%, %+.2f deg, %+.2f %%" % (pct(abs(a[0]), abs(b[0])), ang(a[0], b[0]), pct(a[1], b[1])) for a, b in zip(x, t)) +
                  " | " + ", ".join("unequal %s %.4f (third %.4f, %+.2f %%)" % (p, abs(x[j][0] - x[i][0]), abs(t[j][0] - t[i][0]), pct(abs(x[j][0] - x[i][0]), abs(t[j][0] - t[i][0]))) for p, i, j in PAIRS))
print("\n   the waves themselves (size, phase in degrees, largest fluid speed in the grid cells, at x = 0)")
for k in sorted(RUN, key=lambda k: (k[4], k[0], k[1], k[2], k[3])):
    z, u, v = RUN[k]; print("   %-24s %-9s %-9s %-5s %3d cells  %.4f %8.2f  %.4f  %.4f" % (k[4], k[0], k[1], k[2], k[3], abs(z), math.degrees(cmath.phase(z)), u, v))
print("\n   straight-line limit of a grid pair (error falling with the square of the grid spacing), form density, corrected ends")
for i, c in enumerate(CASES):
    v = {n: RUN.get(("density", "end", "mid", n, c)) for n in (120, 240, 480)}; t = {n: TH["density", n, c][0] for n in (100, 200, 400)}
    if v[480]:
        lim = v[480][0] + (v[480][0] - v[240][0]) / 3; tl = t[400] + (t[400] - t[200]) / 3
        print("   %-24s this code 120/240/480: %s, limit %.4f at %.2f deg | third program 100/200/400: %s, limit %.4f at %.2f deg" % (
            c, " ".join("%.4f" % abs(v[n][0]) for n in (120, 240, 480) if v[n]), abs(lim), math.degrees(cmath.phase(lim)), " ".join("%.4f" % abs(t[n]) for n in (100, 200, 400)), abs(tl), math.degrees(cmath.phase(tl))))
