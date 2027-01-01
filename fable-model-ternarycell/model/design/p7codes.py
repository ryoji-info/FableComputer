# -*- coding: utf-8 -*-
"""p7codes.py (lane design): what Part VII's two codes gave for the arm A85S at its nominal clock (round 3, sets HS-85 and HS-40): mean output at bit 1 (H) and bit 0 (L) without noise, step, axis, and the noise of one arm per bit from their rows with noise.
Reads only Part VII's stored rows (part7\\model3\\first\\rows, part7\\model3\\second\\rows).  Used to say what each code should give in Part VIII.  Writes p7codes.json."""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "part7", "model3")
out = {}
for ps, clk in ((0.85, 0.260), (0.40, 0.375)):
    nm = "HS-%02d" % round(100 * ps)
    # first code
    free, noisy = [], {1: [], 2: []}
    for f in ("tune_%s.json" % nm, "random1_%s.json" % nm, "random2_%s.json" % nm):
        d = json.load(open(os.path.join(R, "first", "rows", f), encoding="utf-8"))
        for i, r in enumerate(d["rows"]):
            if abs(r["clock"] - clk) > 1e-9 or d["lost"][i]:
                continue
            y = np.array(d["y_re"][i][1], float) + 1j * np.array(d["y_im"][i][1], float)
            b = np.array(r["bits_of_slot"])
            (free if r["noise_scale"] == 0 else noisy[int(r["noise_scale"])]).append((b[1:], y[1:]))
    # second code
    free2, noisy2 = [], {1: [], 2: []}
    for f in ("tune_%s_01.json" % nm, "test_%s_01.json" % nm):
        d = json.load(open(os.path.join(R, "second", "rows", f), encoding="utf-8"))
        for r in d["rows"]:
            if abs(r["clock"] - clk) > 1e-9 or r["lost"]:
                continue
            y = np.array([v[1][0] + 1j * v[1][1] for v in r["y"]])
            b = np.array(r["bits"])
            (free2 if not r["noise_scale"] else noisy2[int(r["noise_scale"])]).append((b[1:], y[1:]))
    for code, fr, no in (("first", free, noisy), ("second", free2, noisy2)):
        b, y = np.concatenate([q[0] for q in fr]), np.concatenate([q[1] for q in fr])
        aH, aL = y[b == 1].mean(), y[b == 0].mean()
        S = aH - aL
        th, s = np.angle(S), abs(S)
        o = dict(a_H=[aH.real, aH.imag], a_L=[aL.real, aL.imag], step=s, theta_deg=math.degrees(th), noise_free_slots=len(b))
        for sc in (1, 2):
            if no[sc]:
                b, y = np.concatenate([q[0] for q in no[sc]]), np.concatenate([q[1] for q in no[sc]])
                for k, nm_, a in ((1, "H", aH), (0, "L", aL)):
                    v = (y[b == k] - a) * np.exp(-1j * th)
                    o["scale_%d_%s" % (sc, nm_)] = dict(n=int(len(v)), along=float(np.sqrt((v.real ** 2).mean())), across=float(np.sqrt((v.imag ** 2).mean())), mean_along=float(v.real.mean()), mean_across=float(v.imag.mean()))
                sp = math.hypot(o["scale_%d_H" % sc]["along"], o["scale_%d_L" % sc]["along"])
                o["F_plain_cell_scale_%d" % sc] = 0.5 * s / sp
        out.setdefault(str(ps), {})[code] = o
        print("%.2f ps, %s code: step %.5f, axis %.2f deg; " % (ps, code, s, math.degrees(th)) + "; ".join("scale %d: H %.6f (%d), L %.6f (%d), F_plain of a cell %.2f; mean shift H %+.5f L %+.5f" % (
            sc, o["scale_%d_H" % sc]["along"], o["scale_%d_H" % sc]["n"], o["scale_%d_L" % sc]["along"], o["scale_%d_L" % sc]["n"], o["F_plain_cell_scale_%d" % sc], o["scale_%d_H" % sc]["mean_along"], o["scale_%d_L" % sc]["mean_along"]) for sc in (1, 2) if no[sc]))
json.dump(out, open(os.path.join(HERE, "p7codes.json"), "w"), indent=1)
