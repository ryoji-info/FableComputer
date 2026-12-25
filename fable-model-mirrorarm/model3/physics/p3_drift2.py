# -*- coding: utf-8 -*-
"""P3 (physics check of round 3): the reader is calibrated once on the hot arm (axis, zero, thresholds); then the heat's effect on the wave changes by a tenth.  How far do the levels move?  Arithmetic on stored runs.
 y_cold: electrons held at 353 K ; y_hot: own heat, 2.5 ps of cooling, measured collision law.  Heat's effect d = y_hot - y_cold, for each bit its own.
 (a) all of the effect a tenth larger: y' = y_hot + 0.1 d ; (b) only its turn a tenth larger ; (c) runs with the cooling time a tenth shorter or longer (2.25, 2.75 ps), where they exist ; (d) runs with the clock a few percent larger or smaller, where they exist.
 Readers: "plain" and "constant wave" (a constant from outside, which does not follow the heat): same shift ; "exchanged arms" (as many arms with exchanged clock halves at fixed bits, half of the width at 0 and half at 1, or a partner arm at the opposite bit): only the step between the bits counts.
 Unit of the shift: margin of a level (half of the step between two levels).  A setting may use up half of the margin (the design subagent's rule).
usage: python p3_drift2.py     printed: p3_drift2.out ; written: p3_drift2.json   (copy of p3_drift.py of the first subagent, only the name of the output changed; run again after the runs *_tenth of both friction times had ended)"""
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ex = lambda f: os.path.exists(os.path.join(HERE, f + ".json"))
L = lambda f: json.load(open(os.path.join(HERE, f + ".json")))
deg = lambda z: float(np.degrees(np.angle(z)))
OUT = {}


def bits(run, key, tc, A=None):
    r = {q["lam"]: complex(*q[key][-1]) for q in run["rows"] if abs(q["tc"] - tc) < 1e-9 and (A is None or abs(q["A"] - A) < 1e-9)}
    return r[0.0], r[1.0]


def shift(p, q, n):
    """p: calibrated outputs (bit 0, bit 1), q: changed ones ; largest shift of a level and smallest margin left, plain reader and exchanged arms"""
    th, M = np.angle(p[1] - p[0]), abs(p[1] - p[0]) / 2
    d = [((q[b] - p[b]) * np.exp(-1j * th)).real / M for b in (0, 1)]
    a = [(n - j) * d[0] + j * d[1] for j in range(n + 1)]
    e = [(j - n / 2) * (d[1] - d[0]) for j in range(n + 1)]
    left = lambda s: min(min(1 - s[j - 1], 1 + s[j]) for j in range(1, n + 1))
    return max(a, key=abs), left(a), max(e, key=abs), left(e)


for tau, t2 in ((0.85, "85"), (0.40, "40")):
    sets = [("A85 as to be built, wall read", "Y", "lev_076_%s_iso" % t2, "lev_076_%s_p1" % t2, "lev_076_%s_p1_tenth" % t2), ("A85S as to be built, strip read", "S", "runs_a85s_076_%s_iso" % t2, "runs_a85s_076_%s_p1" % t2, "runs_a85s_076_%s_p1_tenth" % t2)]
    for name, key, cold, hot, tenth in sets:
        if not (ex(hot)):
            continue
        h = bits(L(hot), key, 2.5)
        th, M = np.angle(h[1] - h[0]), abs(h[1] - h[0]) / 2
        cs = []
        print("=== %.2f ps, %s" % (tau, name))
        if ex(cold):
            c = bits(L(cold), key, 0.0)
            tb = [deg(h[b] / c[b]) for b in (0, 1)]
            tD = deg((h[1] - h[0]) / (c[1] - c[0]))
            print("   electrons held at 353 K: %.4f at %.1f, %.4f at %.1f deg ; hot: %.4f at %.1f, %.4f at %.1f deg ; the heat turns bit 0 by %.1f, bit 1 by %.1f, the step between the bits by %.1f deg, and changes the step's size by the factor %.3f" % (abs(c[0]), deg(c[0]), abs(c[1]), deg(c[1]), abs(h[0]), deg(h[0]), abs(h[1]), deg(h[1]), tb[0], tb[1], tD, abs(h[1] - h[0]) / abs(c[1] - c[0])))
            cs += [("a tenth more of the heat's effect", [h[b] + 0.1 * (h[b] - c[b]) for b in (0, 1)]), ("a tenth less", [h[b] - 0.1 * (h[b] - c[b]) for b in (0, 1)]),
                   ("a tenth more of the turn alone", [h[b] * np.exp(1j * math.radians(0.1 * tb[b])) for b in (0, 1)])]
            OUT.setdefault("%.2f" % tau, {}).setdefault(name, {})["heat"] = dict(cold=[[v.real, v.imag] for v in c], hot=[[v.real, v.imag] for v in h], turn_of_bits_deg=tb, turn_of_the_step_deg=tD, factor_of_the_step=abs(h[1] - h[0]) / abs(c[1] - c[0]))
        if ex(tenth):
            r = L(tenth)
            A0 = [q["A"] for q in L(hot)["rows"]][0]
            for tc in sorted({q["tc"] for q in r["rows"]}):
                for A in sorted({q["A"] for q in r["rows"]}):
                    if abs(tc - 2.5) < 1e-9 and abs(A - A0) < 1e-9:
                        continue
                    try:
                        q = bits(r, key, tc, A)
                    except KeyError:
                        continue
                    cs.append(("run: cooling %.2f ps, clock x %.3f" % (tc, A / A0), q))
        for nm, q in cs:
            t = [deg(q[b] / h[b]) for b in (0, 1)]
            s = "   %-34s bits turn by %+.2f, %+.2f deg, step by %+.2f deg |" % (nm, t[0], t[1], deg((q[1] - q[0]) / (h[1] - h[0])))
            e = {}
            for n in (1, 2, 3, 7):
                a, la, b, lb = shift(h, q, n)
                e["%d" % n] = dict(plain_shift=a, plain_left=la, exchanged_shift=b, exchanged_left=lb)
                s += " n %d: %+.3f (%.2f left), exchanged %+.3f (%.2f) |" % (n, a, la, b, lb)
            print(s)
            OUT.setdefault("%.2f" % tau, {}).setdefault(name, {})[nm] = e
OUT["written"] = time.strftime("%Y-%m-%d %H:%M:%S")
json.dump(OUT, open(os.path.join(HERE, "p3_drift2.json"), "w"), indent=1)
print("written", OUT["written"])
