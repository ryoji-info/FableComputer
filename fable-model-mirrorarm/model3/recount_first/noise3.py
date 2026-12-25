# -*- coding: utf-8 -*-
"""noise3.py - the noise of the stored rows against my linear value for a sheet at rest (noise_rest3.json): is the noise factor of every batch, width and read
the thermal one times the noise scale times sqrt(W0/W)? Deviations = output less the reference without noise (the twin with the same levels, else the mean
over the noise-free rows' table of held levels), slot by slot, per quadrature, mean shift taken off."""
import json
import math
import os
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reader3 as R  # noqa: E402

FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
rest = {}
for o in json.load(open(os.path.join(HERE, "noise_rest3.json"))):
    rest["A85S" if o["read"] == "strip" else "A85", o["friction"], o["W_over_W0"]] = PchipInterpolator(o["lam"], o["rms"])
files = [("rows", f) for f in sorted(os.listdir(os.path.join(FIRST, "rows")))] + [("c2_rows", f) for f in sorted(os.listdir(os.path.join(FIRST, "c2_rows")))]
D = {f: R.Rows(os.path.join(FIRST, a, f)) for a, f in files}
arm_of = lambda f: "A85S" if ("HS" in f or "Q3S" in f) else "A85"
held = {a: json.load(open(os.path.join(FIRST, g), encoding="utf-8"))["rows"] for a, g in (("A85", "c2_held_raw.json"), ("A85S", "c2_held_raw_strip.json"))}
tab = {}
for a in held:
    for fr in (0.85, 0.40):
        for W in {r["W_over_W0"] for r in held[a]}:
            q = sorted((r for r in held[a] if (r["friction_ps"], r["W_over_W0"]) == (fr, W)), key=lambda r: r["lam"])
            y = np.array([[complex(*z) for z in r["y"]] for r in q])
            tab[a, fr, W] = (PchipInterpolator([r["lam"] for r in q], y.real), PchipInterpolator([r["lam"] for r in q], y.imag))
free = {}
for f, d in D.items():
    for k in d.find(noise_scale=0):
        r = d.desc[k]
        free[arm_of(f), r["friction_ps"], r["clock"], r["W_over_W0"], tuple(r["levels"])] = d.y[k]
S = {}
for f, d in D.items():
    for k, r in enumerate(d.desc):
        if not r["noise_scale"]:
            continue
        a, fr, W = arm_of(f), r["friction_ps"], r["W_over_W0"]
        lam = np.array(r["levels"])
        key = (a, fr, r["clock"], W, tuple(r["levels"]))
        if key in free:
            ref, ends = free[key], (0, 1, 2)
        else:
            t = tab[a, fr, W]
            ref, ends = (t[0](lam) + 1j * t[1](lam)).T, (0, 1)          # at 46.864 the output hangs on the slot number: no reference from held levels
        for e in ends:
            for s in range(1, d.slots):
                l = lam[s]
                b = "bit 0" if l == 0 else "bit 1" if l == 1 else "between"
                z = d.y[k][e, s] - ref[e, s]
                S.setdefault((a, fr, r["clock"], W, r["noise_scale"], b, e), []).append((z, float(rest.get((a, fr, W), rest.get((a, fr, 1.0)))(l)) * r["noise_scale"]))
print("rms per quadrature of the rows with noise over my value at rest (scale and width in it); chance of one ratio about 0.85 / sqrt(slots)")
print("%-5s %5s %6s %7s %5s %-8s | %s" % ("arm", "fr", "clock", "W/W0", "scale", "level", "read end 38.864: ratio (slots)   42.864   46.864 (clock falling)"))
out = []
for key in sorted({k[:6] for k in S}, key=str):
    t = []
    for e in range(3):
        v = S.get(key + (e,))
        if not v:
            t.append((None, 0))
            continue
        z, r0 = np.array([x[0] for x in v]), np.array([x[1] for x in v])
        n = (z - z.mean()) / r0
        t.append((math.sqrt((np.abs(n) ** 2).mean() / 2), len(v)))
    out.append(dict(arm=key[0], friction=key[1], clock=key[2], W=key[3], scale=key[4], level=key[5], ratio=[x[0] for x in t], slots=[x[1] for x in t]))
    print("%-5s %5.2f %6.3f %7.4f %5d %-8s | %s" % (*key, "   ".join("  -  " if x[0] is None else "%.3f (%d)" % x for x in t)))
json.dump(out, open(os.path.join(HERE, "noise3.json"), "w"), indent=1)
# the width: ratio of the ratios to the standard arm's, levels between the bits, both scales together
print()
for a in ("A85", "A85S"):
    for fr in (0.85, 0.40):
        for W in (1.0, 1.2088, 0.7912):
            v = [(x[0], x[1]) for k, q in S.items() if k[0] == a and k[1] == fr and k[3] == W and k[5] == "between" and k[6] == 1 for x in q]
            if v:
                z, r0 = np.array([x[0] for x in v]), np.array([x[1] for x in v])
                n = (z - z.mean()) / r0
                print("%-4s %.2f ps W/W0 %.4f, levels between the bits, 42.864: rms over my value at rest for this width %.4f (chance %.4f), %d slots" % (a, fr, W, math.sqrt((np.abs(n) ** 2).mean() / 2), 0.85 / math.sqrt(len(v)), len(v)))
# scale 2 over scale 1
print()
for a in ("A85", "A85S"):
    for fr in (0.85, 0.40):
        q = []
        for s in (1, 2):
            v = [(x[0], x[1] / s) for k, w in S.items() if k[0] == a and k[1] == fr and k[4] == s and k[6] == 1 for x in w]
            z, r0 = np.array([x[0] for x in v]), np.array([x[1] for x in v])
            q.append((math.sqrt((np.abs(z / r0 - (z / r0).mean()) ** 2).mean() / 2), len(v)))
        print("%-4s %.2f ps: noise at scale 2 over that at scale 1: %.3f (2 expected, chance %.3f)" % (a, fr, q[1][0] / q[0][0], 2 * 0.85 * math.sqrt(1 / q[0][1] + 1 / q[1][1])))
