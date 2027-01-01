# -*- coding: utf-8 -*-
"""g_check.py (lane design, second sitting): checks of the counts and the rows by another way.
 count   a second reader: axis and step by the plan's own rule (PLAN8 1.3: mean of y / g over the counted slots with |g| = 1 of rows without noise, in the four arm states), trits and inputs from sets8.draw, reads and decoded counts in plain loops; against card\\g_g2.json and card\\g_g4.json
 rows    a sample of arm rows without noise of G2 (every kind of set), G3 and G4, run again with the first sitting's leap8.py on the processor in 64 bit; against the stored rows of the card
Usage: python g_check.py count | rows      writes card\\g_check_<part>.json"""
import cmath
import json
import math
import os
import sys

import numpy as np

import g_common as gc
from g_common import CARD, ROWS, draw, fr

part = sys.argv[1]
J = lambda f: json.load(open(os.path.join(CARD, f), encoding="utf-8"))
Z = lambda n: np.load(os.path.join(ROWS, n + ".npz"))
res = dict(what=__doc__, checks=[])

if part == "count":
    def frame_by_plan(y, D):
        """y [group, cell, arm, slot, read] without noise"""
        a = {}
        for i, d in enumerate(D):
            for c in range(16):
                for r in (0, 1):
                    for k in range(1, 17):
                        g = d["g"][c, k]
                        if abs(abs(g) - 1) < 1e-12:
                            a.setdefault("PN"[r] + "LH"[int(d["hi"][c, r, k])], []).append(complex(y[i, c, r, k, 0]) / g)
        m = {k: sum(v) / len(v) for k, v in a.items()}
        S = ((m["PH"] + m["NL"]) - (m["PL"] + m["NH"])) / 2
        return cmath.phase(S), abs(S)

    def second_reader(y, D, th, s, K, f, parity):
        """f: 1 or 3 (counts in thirds of a step)"""
        rot = cmath.exp(-1j * th) / s
        cells = [(i, c) for i in range(len(D)) for c in range(16)]
        w1 = w2 = n = 0
        big = 0.0
        for q in range(len(cells) // K):
            mine = cells[q * K:(q + 1) * K]
            for k in range(1, 17):
                v = sum(((complex(y[i, c, 0, k, 0]) + complex(y[i, c, 1, k, 0])) * rot).real for i, c in mine) * f
                cnt = sum(int(D[i]["t"][c, k]) * int(D[i]["q"][c, k]) for i, c in mine)
                z = sum(1 for i, c in mine if D[i]["t"][c, k] != 0)
                n += 1
                big = max(big, abs(v - cnt))
                if math.floor(v + 0.5) != cnt:
                    w1 += 1
                if parity:                                                           # the integer of the parity of z that is nearest to v
                    near = min((m for m in range(-3 * K - 2, 3 * K + 3) if (m - z) % 2 == 0), key=lambda m: abs(m - v))
                    w2 += near != cnt
        return n, w1, w2 if parity else None, big
    G2 = {(s["name"], s["noise_scale"]): {r["K"]: r for r in s["per_K"]} for s in J("g_g2.json")["sets"]}
    for name, sc, Ks in (("R-SG-40", 2.0, (16, 32, 64)), ("R-OO-40", 2.0, (16, 64)), ("R-SG-85", 2.0, (64, 128)), ("U-40", 1.0, (16, 32)), ("S-SG-40", 2.0, (16, 64)), ("B2-SG-40", 1.0, (16,)), ("B2-OO-40", 1.0, (4, 16))):
        y0, y = Z("g2_%s_s0" % name)["y"], Z("g2_%s_s%g" % (name, sc))["y"]
        tab = gc.clock_table(fr(name)) if name[:2] == "B2" else None
        D = [draw(name, 2, g, tab) for g in range(len(y))]
        rs = "R-SG-" + name[-2:]                                                      # PLAN8: axis and step of U and B2 come from the R sets
        if name[:1] in "UB":
            yr = Z("g2_%s_s0" % rs)["y"][:4]
            th, s = frame_by_plan(yr, [draw(rs, 2, g) for g in range(4)])
        else:
            th, s = frame_by_plan(y0[:4], D[:4])
        for K in Ks:
            par = "SG" in name or name[0] == "U"
            f = 3 if name[:2] == "B2" else 1
            n, w1, w2, big = second_reader(y, D, th, s, K, f, par)                    # axis and step by the plan's rule
            T = gc.table(fr(name))
            m1, x1, x2, big_t = second_reader(y, D, math.radians(T["theta_deg"]), T["step"], K, f, par)      # axis and step of g_read.py (held arms, tables8.json)
            r = G2[(name, sc)][K]
            want = (r["reads"], r["wrong_plain"], r.get("wrong_parity"))
            c = dict(set=name, noise_scale=sc, K=K, reads=[n, r["reads"]], wrong_plain=[w1, r["wrong_plain"]], wrong_parity=[w2, r.get("wrong_parity")], largest_v_minus_c=dict(axis_and_step_by_the_plan=big, axis_and_step_of_g_read=big_t, g_read=r["largest"]), step=[s, T["step"]], axis_degrees=[math.degrees(th), T["theta_deg"]],
                     counts_equal_with_the_plans_axis_and_step=(n, w1, w2) == want, counts_equal_with_the_axis_and_step_of_g_read=(m1, x1, x2) == want, largest_error_equal_with_the_axis_and_step_of_g_read=abs(big_t - r["largest"]) < 1e-6)
            c["passed"] = bool(c["counts_equal_with_the_plans_axis_and_step"] and c["counts_equal_with_the_axis_and_step_of_g_read"] and c["largest_error_equal_with_the_axis_and_step_of_g_read"])
            res["checks"].append(c)
            print("%s x%g K %3d, %d reads: wrong plain %d (g_read %d), parity %s (%s); largest error %.4f with the plan's axis and step (%.6f; %.3f deg), %.6f with g_read's (%.6f; %.3f deg), g_read %.6f: %s" % (name, sc, K, n, w1, r["wrong_plain"], w2, r.get("wrong_parity"), big, s, math.degrees(th), big_t, T["step"], T["theta_deg"], r["largest"], "equal" if c["passed"] else "NOT EQUAL"), flush=True)
else:
    import torch
    torch.set_num_threads(2)
    from leap8 import row, run8
    rng = np.random.Generator(np.random.PCG64([20261227, 9001]))
    for name in ("R-SG-85", "R-OO-40", "U-85", "S-SG-40", "B2-SG-85", "B2-OO-40", "A8-85"):
        ps = fr(name)
        z = Z("g2_%s_s0" % name)
        tab = gc.clock_table(ps) if name[:2] in ("B2", "A8") else None
        pick = [(int(rng.integers(0, len(z["y"]))), int(rng.integers(0, 16)), int(rng.integers(0, 2))) for _ in range(2)]
        rows = []
        for g, c, a in pick:
            d = draw(name, 2, g, tab)
            rows.append(row(ps, gc.levels(d["hi"][c, a]), d["g"][c], "PN"[a], d["eps"][c, a]))
        s = gc.table(ps)["step"]
        for (g, c, a), rw in zip(pick, rows):
            y = run8([rw], reads=((42.864, 1),), dtype=torch.float64)["y"][0, :, 0]
            dif = float(np.abs(y - z["y"][g, c, a, :, 0]).max() / s)
            res["checks"].append(dict(rows="g2_%s_s0" % name, group=g, cell=c + 1, arm="PN"[a], eps=rw["eps"], slots=17, largest_difference_steps=dif, passed=dif < 1e-4))
            print("%s group %d cell %d arm %s (length %+.2f): leap8.py on the processor, 64 bit, against the card's row, 32 bit: %.1e steps" % (name, g, c + 1, "PN"[a], rw["eps"], dif), flush=True)
    for q, ps, cls in (("85", 0.85, "loose"), ("40", 0.40, "middle")):
        z = Z("g3_%s_%s_no_free_g0000" % (q, cls))
        gr = z["groups"].tolist()
        e = gc.errors(cls, ps, 3, gr)
        for _ in range(2):
            g, c, a = int(rng.integers(0, len(gr))), int(rng.integers(0, 16)), int(rng.integers(0, 2))
            d = draw("R-SG-" + q, 3, 1000 * list(gc.CLASSES).index(cls) + gr[g])
            h = int(d["hi"][c, a, 1])
            lv = np.array(gc.H if h else gc.L) + np.array([e["inner_mV"][g, c, a] / gc.SL(1.0 if h else -0.2)] + [e["outer_mV"][g, c, a] / gc.SL(0.2 if h else 1.0)] * 2)
            y = run8([row(ps, lv, [1 + e["line"][g, c]] * 3, "PN"[a], e["eps"][g, c, a], width=e["width"][g, c, a])], reads=((42.864, 1),), dtype=torch.float64)["y"][0, :, 0]
            dif = float(np.abs(y - z["y"][g, c, a, :, 0]).max() / gc.table(ps)["step"])
            res["checks"].append(dict(rows="g3_%s_%s_no_free_g0000" % (q, cls), group=gr[g], cell=c + 1, arm="PN"[a], eps=float(e["eps"][g, c, a]), width=float(e["width"][g, c, a]), slots=3, largest_difference_steps=dif, passed=dif < 1e-4))
            print("G3 %s %s group %d cell %d arm %s (length %+.4f, width %+.4f): %.1e steps" % (q, cls, gr[g], c + 1, "PN"[a], e["eps"][g, c, a], e["width"][g, c, a], dif), flush=True)
res["all_passed"] = all(c["passed"] for c in res["checks"])
res["written"] = gc.now()
gc.save_json("g_check_%s.json" % part, res)
print("all passed" if res["all_passed"] else "NOT ALL PASSED")
