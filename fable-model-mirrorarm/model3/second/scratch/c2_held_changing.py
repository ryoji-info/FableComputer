# -*- coding: utf-8 -*-
"""How far the read of changing levels (noise-free rows of the grids) is from the read that the held outputs give (the 41 held rows of the table, complex output, monotone cubic in lambda for both parts), arm by arm and for the pair.
Reads stored rows only.  Also: the part that depends on the carrier's phase in the slot (slot number) is taken from the held rows at x = 0.   -> logs\\c2_held_changing.md"""
import glob, json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from scipy.interpolate import PchipInterpolator as P
import arms4 as A, c2_analogue as Q

D = Q.stored(); C = Q.cases(); held = {}; out = []; say = lambda s: (print(s), out.append(s))
for f in glob.glob(os.path.join(Q.OUT, "c2_table_*.json")):
    for r in A.load(f)["rows"]:
        held.setdefault((r["arm_type"], r["W_over_W0"], r["friction_ps"]), []).append((r["lam"][0], r["y"][2, 1]))
for k, v in held.items():
    v.sort(); l = np.array([x[0] for x in v]); y = np.array([x[1] for x in v]); held[k] = (lambda a, b: (lambda x: a(x) + 1j * b(x)))(P(l, y.real), P(l, y.imag))
say("| set | friction (ps) | w, sign of B, variant | reads | one arm: mean and largest abs(y - y of the held level), of M | pair: mean, standard deviation, largest of (read - read from held levels), of v_unit | largest wrong-way difference of the pair at a point next to a threshold |\n|---|---|---|---|---|---|---|")
for name in Q.S_NO:
    q = Q.kind_of(name)
    if q == "Q1":
        continue
    for ci, (w, sB) in enumerate(Q.CASE[q]):
        for v in Q.VARIANTS[q]:
            R = {(r["group"], r["arm"]): r for r in D.values() if r["set"] == name and r["case_index"] == ci and r["variant"] == v and r["noise_scale"] == 0}
            if not R:
                continue
            c = C[Q.arm_of(name), Q.friction_of(name), w, sB, v]; one = []; two = []
            for g in range(max(k[0] for k in R) + 1):
                z = zh = 0
                for i, a in enumerate("AB"):
                    r = R[g, a]; h = held[r["arm_type"], r["W_over_W0"], r["friction_ps"]](np.array(r["lam"])); d = r["y"][:, 1] - h; k = np.array(r["counted"], bool); one += list(np.abs(d[k]) / c["M_i"][i]); z = z + r["W_over_W0"] * r["y"][:, 1]; zh = zh + r["W_over_W0"] * h
                e = ((z - zh) * np.exp(-1j * math.radians(c["theta_deg"]))).real / c["v_unit"]; two += list(e[k])
            two = np.array(two); say("| %s | %.2f | %.1f, %s, %s | %d | %.4f, %.4f | %+.4f, %.4f, %.4f | |" % (name, c["friction_ps"], w, "+" if sB > 0 else "-", v, len(two), np.mean(one), np.max(one), two.mean(), two.std(), np.abs(two).max()))
open(os.path.join(Q.HERE, "logs", "c2_held_changing.md"), "w", encoding="utf-8").write("\n".join(out).replace(" | largest wrong-way difference of the pair at a point next to a threshold |\n|---|---|---|---|---|---|---|", " |\n|---|---|---|---|---|---|").replace(" | |", " |") + "\n")
