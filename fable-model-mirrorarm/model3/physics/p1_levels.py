# -*- coding: utf-8 -*-
"""P1 (physics check of round 3): the output of the hot arm at nine levels against the fluid's table, and what a change of the cooling time does to thresholds that are set once.
Reads lev_*.json (r1.py: nine levels lam = 0 ... 1, wall read, last period) and ..\\design\\analogue_reference.json (tables of the fluid, law G, lengths as modelled, 41 levels).
Kinetic phases are for exp(-i w t), the fluid's for exp(+i w t): the complex conjugate of the fluid's output is used.
 u(lam) = Re((y - (P0 + P1)/2) exp(-i theta))/M , M = |P1 - P0|/2 , theta = arg(P1 - P0): from -1 to +1; the step between the bits is 2.
 A. hot arm against the fluid: difference of the two curves u, each with its own two bits ; best map y_hot = a + b conj(y_fluid) (shift, turn, scale) and what is left ;
 B. another cooling time read with the table (P0, P1, theta) of 2.5 ps: shift of u ; the same after the best map ;
 C. ladders: n equal arms at bits 0 or 1 (3, 4, 8 levels: n = 2, 3, 7; margin M): the shift of level j is j d1 + (n - j) d0 ; one arm with 3, 4, 8 levels equally spaced in u (margin 1/(levels - 1)).
usage: python p1_levels.py <kinetic run 0.85> <kinetic run 0.40> [<held-temperature run 0.85> <held 0.40>]    printed lines to p1_levels*.out by the call; numbers to <stem>.json (last argument starting with out=)"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith("out=")]
stem = ([a[4:] for a in sys.argv[1:] if a.startswith("out=")] or ["p1_levels"])[0]
ref = json.load(open(os.path.join(HERE, "..", "design", "analogue_reference.json")))
deg = lambda z: float(np.degrees(np.angle(z)))
OUT = {}


def fluid(ps):
    for t in ref["tables"]:
        if abs(t["W_over_W0"] - 1.0) < 1e-9 and abs(t["friction_ps"] - ps) < 1e-9:
            return np.array(t["y_re"]) - 1j * np.array(t["y_im"])
    raise KeyError(ps)


def frame(y):
    """middle, axis, half distance of the two bits (first and last entry)"""
    d = y[-1] - y[0]
    return (y[0] + y[-1]) / 2, np.angle(d), abs(d) / 2


def u_of(y, fr):
    c, th, M = fr
    return (y - c) * np.exp(-1j * th) / M


def fit(x, y):
    """y = a + b x, complex least squares"""
    A = np.stack([np.ones_like(x), x], 1)
    q = np.linalg.lstsq(A, y, rcond=None)[0]
    return q, y - A @ q


def rows(run, tc=None):
    r = [q for q in run["rows"] if tc is None or abs(q["tc"] - tc) < 1e-9]
    r.sort(key=lambda q: q["lam"])
    return np.array([q["lam"] for q in r]), np.array([complex(*q["Y"][-1]) for q in r]), r


f3 = lambda v: " ".join("%+.3f" % q for q in v)
for i, ps in enumerate((0.85, 0.40)):
    if len(args) <= i:
        break
    run = json.load(open(os.path.join(HERE, args[i] + ".json")))
    assert abs(run["tau"] - ps) < 1e-9
    tcs = sorted({q["tc"] for q in run["rows"]})
    lam, _, _ = rows(run, tcs[0])
    F = fluid(ps)
    k = np.round(lam * 40).astype(int)
    assert np.allclose(k / 40, lam)
    yf = F[k]
    fF = frame(yf)
    uf = u_of(yf, fF)
    o = dict(run=args[i], lam=lam.tolist(), fluid=dict(P0=[yf[0].real, yf[0].imag], P1=[yf[-1].real, yf[-1].imag], M=fF[2], theta_deg=float(np.degrees(fF[1])), u=uf.real.tolist(), across=uf.imag.tolist()))
    print("=== friction %.2f ps ; %s ; lengths x %.2f ; collision law power %s ; output = wall read of the last period before %.1f ps" % (ps, args[i], run["s"], run["power"], run["t_end"][-1]))
    print("  lambda                    " + " ".join("%6.3f" % v for v in lam))
    print("  fluid   u                 " + f3(uf.real) + "   M %.4f, axis %.1f deg" % (fF[2], np.degrees(fF[1])))
    print("          across            " + f3(uf.imag))
    cases = [(tc, rows(run, tc)) for tc in tcs]
    if len(args) > 2 + i:
        r2 = json.load(open(os.path.join(HERE, args[2 + i] + ".json")))
        cases = [(0.0, rows(r2))] + cases
    Y = {}
    for tc, (l, y, r) in cases:
        assert np.allclose(l, lam)
        Y[tc] = y
        fr = frame(y)
        u = u_of(y, fr)
        q, res = fit(yf, y)
        T = [v["T"][-1] for v in r]
        nm = "held at 353 K" if tc == 0 else "cooling %.2f ps" % tc
        d = u.real - uf.real
        o["%.2f" % tc] = dict(y=[[v.real, v.imag] for v in y], M=fr[2], theta_deg=float(np.degrees(fr[1])), u=u.real.tolist(), across=u.imag.tolist(), T=T, Tmax=[max(v["Tmax"]) for v in r], P_uW=[v["P"][-1] * 1e6 for v in r], minus_fluid=d.tolist(),
                              largest_difference_in_steps_between_the_bits=float(np.abs(d).max() / 2), rms_difference_in_steps=float(np.sqrt((d ** 2).mean()) / 2), rises=bool((np.diff(u.real) > 0).all()),
                              best_map=dict(scale=abs(q[1]), turn_deg=deg(q[1]), shift=[q[0].real, q[0].imag], left_largest_in_steps=float(np.abs(res).max() / 2 / fr[2]), left_rms_in_steps=float(np.sqrt((abs(res) ** 2).mean()) / 2 / fr[2]),
                                            left_along_the_axis_largest_in_steps=float(np.abs((res * np.exp(-1j * fr[1])).real).max() / 2 / fr[2])))
        print("  %-15s size      " % nm + " ".join("%6.3f" % abs(v) for v in y) + "   mean T " + " ".join("%.0f" % v for v in T) + " K")
        print("                  phase     " + " ".join("%6.1f" % deg(v) for v in y))
        print("                  u         " + f3(u.real) + "   M %.4f, axis %.1f deg, rises everywhere: %s" % (fr[2], np.degrees(fr[1]), (np.diff(u.real) > 0).all()))
        print("                  across    " + f3(u.imag))
        print("                  - fluid   " + f3(d) + "   largest %.3f, rms %.3f of the step between the bits" % (np.abs(d).max() / 2, np.sqrt((d ** 2).mean()) / 2))
        print("                  best map of the fluid's outputs onto these: scale %.3f, turn %.1f deg ; left over: largest %.3f, rms %.3f of the step, along the axis at most %.3f" % (abs(q[1]), deg(q[1]), np.abs(res).max() / 2 / fr[2], np.sqrt((abs(res) ** 2).mean()) / 2 / fr[2], np.abs((res * np.exp(-1j * fr[1])).real).max() / 2 / fr[2]))
    base = 2.5
    fr = frame(Y[base])
    ub = u_of(Y[base], fr).real
    print("  -- read with axis, zero and size of cooling 2.5 ps (set once):")
    for tc in Y:
        if tc == base:
            continue
        u = u_of(Y[tc], fr)
        s = u.real - ub
        q, res = fit(Y[base], Y[tc])
        d0, d1 = s[0], s[-1]
        e = o["%.2f" % tc]
        e["read_with_the_table_of_2.5_ps"] = dict(shift_of_u=s.tolist(), best_map=dict(scale=abs(q[1]), turn_deg=deg(q[1]), shift=[q[0].real, q[0].imag], left_largest_in_steps=float(np.abs(res).max() / 2 / fr[2]), left_along_the_axis_largest_in_steps=float(np.abs((res * np.exp(-1j * fr[1])).real).max() / 2 / fr[2])))
        own = u_of(Y[tc], frame(Y[tc])).real - ub
        e["own_axis_minus_2.5_ps_largest_in_steps"] = float(np.abs(own).max() / 2)
        print("     %-15s shift of u " % ("held at 353 K" if tc == 0 else "cooling %.2f ps" % tc) + f3(s) + "   (in margins of a one-bit threshold, M = 1)")
        print("                     best map from 2.5 ps: scale %.3f, turn %.1f deg ; left over: largest %.3f of the step, along the axis at most %.3f ; each curve on its own two bits: largest difference %.4f of the step" % (abs(q[1]), deg(q[1]), np.abs(res).max() / 2 / fr[2], np.abs((res * np.exp(-1j * fr[1])).real).max() / 2 / fr[2], np.abs(own).max() / 2))
        lad = {}
        for n in (1, 2, 3, 4, 7):
            sh = np.array([j * d1 + (n - j) * d0 for j in range(n + 1)])
            # one threshold between level j-1 and j: what is left of its margin on both sides
            left = min(min(1 - sh[j - 1], 1 + sh[j]) for j in range(1, n + 1))
            lad["%d arms" % n] = dict(largest_shift_in_margins=float(np.abs(sh).max()), smallest_margin_left=float(left), by_level=sh.tolist())
        for L in (3, 4, 8):
            uu = -1 + 2 * np.arange(L) / (L - 1)
            ll = np.interp(uu, ub, lam)                                        # lambda that gives the level in the table of 2.5 ps
            sh = np.interp(ll, lam, s) * (L - 1)
            left = min(min(1 - sh[j - 1], 1 + sh[j]) for j in range(1, L))
            lad["one arm, %d levels" % L] = dict(largest_shift_in_margins=float(np.abs(sh).max()), smallest_margin_left=float(left), by_level=sh.tolist())
        e["read_with_the_table_of_2.5_ps"]["ladders"] = lad
        print("                     ladders, largest shift of a level in units of the margin (smallest margin that is left; below 0 = a wrong level without noise): " + " ; ".join("%s %.2f (%.2f)" % (k_, v["largest_shift_in_margins"], v["smallest_margin_left"]) for k_, v in lad.items()))
    OUT["%.2f" % ps] = o
OUT["written"] = time.strftime("%Y-%m-%d %H:%M:%S")
json.dump(OUT, open(os.path.join(HERE, stem + ".json"), "w"), indent=1)
print("written %s.json %s" % (stem, OUT["written"]))
