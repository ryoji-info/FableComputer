# -*- coding: utf-8 -*-
"""P1, second part (physics check of round 3): nine levels lambda in the hot arm, more cases.
 A. the arm with strips A85S (strip read), and the held collision law, against the fluid's curve u(lambda) and against the hot arm A85 with the measured law (lev_*_p1, 2.5 ps of cooling);
 B. the cooling time changed by a tenth (2.25 and 2.75 ps) while axis, zero, size and thresholds stay as set at 2.5 ps: shift of the levels of the ladders in margins (as p1_levels.py, part C).
Same definitions as p1_levels.py (u, step, margin, ladders).  Files that do not exist are left out.
usage: python p1_more2.py      printed: p1_more2.out ; written: p1_more2.json   (copy of the first subagent's p1_more.py, only the name of the output changed)"""
import json
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ex = lambda f: os.path.exists(os.path.join(HERE, f + ".json"))
L = lambda f: json.load(open(os.path.join(HERE, f + ".json")))
ref = json.load(open(os.path.join(HERE, "..", "design", "analogue_reference.json")))
deg = lambda z: float(np.degrees(np.angle(z)))
OUT = {}


def fluid(ps):
    for t in ref["tables"]:
        if abs(t["W_over_W0"] - 1.0) < 1e-9 and abs(t["friction_ps"] - ps) < 1e-9:
            return (np.array(t["y_re"]) - 1j * np.array(t["y_im"]))[::5]        # nine of the 41 levels
    raise KeyError(ps)


def rows(f, key, tc=2.5):
    r = sorted([q for q in L(f)["rows"] if abs(q["tc"] - tc) < 1e-9], key=lambda q: q["lam"])
    lam = np.array([q["lam"] for q in r])
    assert np.allclose(lam, np.arange(9) / 8), (f, lam)
    return lam, np.array([complex(*q[key][-1]) for q in r]), r


frame = lambda y: ((y[0] + y[-1]) / 2, np.angle(y[-1] - y[0]), abs(y[-1] - y[0]) / 2)
u_of = lambda y, fr: ((y - fr[0]) * np.exp(-1j * fr[1]) / fr[2])
f3 = lambda v: " ".join("%+.3f" % q for q in v)


def fit(x, y):
    A = np.stack([np.ones_like(x), x], 1)
    q = np.linalg.lstsq(A, y, rcond=None)[0]
    return q, y - A @ q


def ladders(s, ub, lam):
    """s: shift of u at the nine levels (margin of a one-bit threshold = 1) ; ub: curve at the calibration"""
    o = {}
    for n in (1, 2, 3, 7):
        sh = np.array([j * s[-1] + (n - j) * s[0] for j in range(n + 1)])
        o["%d arms" % n] = [float(np.abs(sh).max()), float(min(min(1 - sh[j - 1], 1 + sh[j]) for j in range(1, n + 1)))]
    for N in (3, 4, 8):
        uu = -1 + 2 * np.arange(N) / (N - 1)
        sh = np.interp(np.interp(uu, ub, lam), lam, s) * (N - 1)
        o["one arm, %d levels" % N] = [float(np.abs(sh).max()), float(min(min(1 - sh[j - 1], 1 + sh[j]) for j in range(1, N)))]
    return o


for ps, t2 in ((0.85, "85"), (0.40, "40")):
    e = OUT.setdefault("%.2f" % ps, {})
    yf = fluid(ps)
    uf = u_of(yf, frame(yf)).real
    lam, yh, _ = rows("lev_076_%s_p1" % t2, "Y")
    uh = u_of(yh, frame(yh)).real
    print("=== friction %.2f ps" % ps)
    print("  lambda                                   " + " ".join("%6.3f" % v for v in lam))
    print("  fluid, A85                          u    " + f3(uf))
    print("  hot arm A85 x 0.76, measured law    u    " + f3(uh))
    for nm, f, key in (("hot arm A85 x 0.76, held law", "lev_076_%s_p0" % t2, "Y"), ("hot arm A85S x 0.76, strip read", "levs_076_%s_p1" % t2, "S")):
        if not ex(f):
            print("  %s: not there yet" % f)
            continue
        l, y, r = rows(f, key)
        fr = frame(y)
        u = u_of(y, fr)
        q, res = fit(yf, y)
        qa, ra = fit(yh, y)
        d, dh = u.real - uf, u.real - uh
        T = [v["T"][-1] for v in r]
        e[f] = dict(u=u.real.tolist(), across=u.imag.tolist(), M=fr[2], theta_deg=float(np.degrees(fr[1])), y=[[v.real, v.imag] for v in y], T=T, P_uW=[v["P"][-1] * 1e6 for v in r], rises=bool((np.diff(u.real) > 0).all()), largest_minus_fluid_in_steps=float(np.abs(d).max() / 2), rms_minus_fluid_in_steps=float(np.sqrt((d ** 2).mean()) / 2), largest_minus_hot_A85_in_steps=float(np.abs(dh).max() / 2),
                    map_from_the_fluid=dict(scale=abs(q[1]), turn_deg=deg(q[1]), left_largest_in_steps=float(np.abs(res).max() / 2 / fr[2])), map_from_hot_A85=dict(scale=abs(qa[1]), turn_deg=deg(qa[1]), left_largest_in_steps=float(np.abs(ra).max() / 2 / fr[2])))
        print("  %-35s u    " % nm + f3(u.real) + "   M %.4f, axis %.1f deg, mean T %.0f to %.0f K, %.1f to %.1f uW, rises everywhere: %s" % (fr[2], np.degrees(fr[1]), min(T), max(T), min(e[f]["P_uW"]), max(e[f]["P_uW"]), e[f]["rises"]))
        print("      - fluid %s   largest %.3f, rms %.3f of the step ; best map from the fluid: scale %.3f, turn %.1f deg, left over %.3f ; against the hot A85: largest %.3f of the step, best map scale %.3f, turn %.1f deg, left over %.3f" % (f3(d), np.abs(d).max() / 2, np.sqrt((d ** 2).mean()) / 2, abs(q[1]), deg(q[1]), np.abs(res).max() / 2 / fr[2], np.abs(dh).max() / 2, abs(qa[1]), deg(qa[1]), np.abs(ra).max() / 2 / fr[2]))
        # the levels that were set with the table of A85 (measured law), read with the axis, zero and size of this case's own two bits
        o = ladders(dh, uh, lam)
        e[f]["levels_set_with_the_table_of_A85_measured_law"] = {k: v for k, v in o.items() if k.startswith("one arm")}
        print("      held levels chosen with the table of A85 (measured law), but axis, zero and size from the case's own two bits: largest error of a level in margins " + " ; ".join("%s %.2f" % (k, v[0]) for k, v in o.items() if k.startswith("one arm")))
    f = "lev_076_%s_p1_tenth" % t2
    if ex(f):
        fr = frame(yh)
        for tc in (2.25, 2.75):
            l, y, r = rows(f, "Y", tc)
            u = u_of(y, fr).real
            own = u_of(y, frame(y)).real - uh
            o = ladders(u - uh, uh, lam)
            e["cooling %.2f ps" % tc] = dict(shift=(u - uh).tolist(), ladders=o, own_bits_largest_in_steps=float(np.abs(own).max() / 2))
            print("  A85, set at 2.5 ps, cooling %.2f ps: shift of u " % tc + f3(u - uh) + " ; with the new own two bits the curve differs by at most %.4f of the step" % (np.abs(own).max() / 2))
            print("      largest shift of a level in margins (smallest margin left): " + " ; ".join("%s %.2f (%.2f)" % (k, *v) for k, v in o.items()))
OUT["written"] = time.strftime("%Y-%m-%d %H:%M:%S")
json.dump(OUT, open(os.path.join(HERE, "p1_more2.json"), "w"), indent=1)
print("written", OUT["written"])
