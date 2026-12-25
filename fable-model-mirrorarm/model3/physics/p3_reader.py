# -*- coding: utf-8 -*-
"""P3 (physics check of round 3): what one read with several thresholds asks of the reader, and what a constant wave of the opposite phase changes.  Arithmetic from stored runs.
Arms: n equal arms on one read, held bits; output of an arm P0 (bit 0) or P1 (bit 1).  (a) fluid, law G, 200 cells (..\\design\\one_read_limits.json); (b) hot arm as to be built, 2.5 ps of cooling, measured collision law (lev_*.json of this folder, wall read);
 (c) hot arm with strips A85S (runs_a85s_076_*_p1.json).  All in the frame exp(-i w t); axis theta = arg(P1 - P0); v = Re(Z exp(-i theta)); margin M = |P1 - P0|/2; half of the margin may be used up by a setting that is wrong (the design subagent's rule).
Readers: "plain": n arms.  "constant wave": plain plus a constant that takes away the common part (from outside, exact).  "constant arms": plain plus arms held at a fixed level with the two halves of their clock exchanged (output times -1), as wide as needed.
 "constant bits": n constant arms with exchanged clock halves, half of their width held at bit 0 and half at bit 1 (they give minus the common part, whatever the heat does to it).
 "pairs": every arm has a partner at the opposite bit with its clock halves exchanged: the pair gives +(P1 - P0) or -(P1 - P0).
For each: largest size of the sum over the allowed error (range), phase error that uses up half of the margin, size error, noise, arms, and the shift of the levels when the cooling time changes and nothing is set again.
usage: python p3_reader.py          printed: p3_reader.out ; written: p3_reader.json"""
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(open(os.path.join(HERE, f)))
OUT = {}


def tol(levels, M, allowed, th0):
    """largest phase error (deg) and size error for which every level moves by at most 'allowed' along the axis; levels complex, already turned to the axis"""
    f = lambda d: max(abs((v * np.exp(1j * d)).real - v.real) for v in levels)
    out = []
    for sg in (1, -1):
        lo, hi = 0.0, math.radians(90)
        if f(sg * hi) < allowed:
            out.append(90.0)
            continue
        for d in np.radians(np.arange(0.01, 90, 0.01)):
            if f(sg * d) > allowed:
                out.append(math.degrees(d) - 0.01)
                break
    big = max(abs(v.real) for v in levels)
    return min(out), allowed / big if big > 0 else float("inf")


def bits(x):
    return math.log2(x)


def readers(P0, P1, n, Pc=None):
    """levels of the sum (turned to the axis) for the four readers; Pc: output of an arm at the middle level (hot arm) for the constant arms"""
    th = np.angle(P1 - P0)
    M = abs(P1 - P0) / 2
    p0, p1 = P0 * np.exp(-1j * th), P1 * np.exp(-1j * th)
    lev = [(n - j) * p0 + j * p1 for j in range(n + 1)]
    com = n * (p0 + p1) / 2
    r = dict(plain=dict(lev=lev, M=M, arms=n, noise=math.sqrt(n)), constant_wave=dict(lev=[v - com for v in lev], M=M, arms=n, noise=math.sqrt(n)))
    if Pc is not None:
        pc = Pc * np.exp(-1j * th)
        m = com.imag / pc.imag                                               # number (total width) of constant arms that takes the part across the axis away
        r["constant_arms"] = dict(lev=[v - m * pc for v in lev], M=M, arms=n + m, noise=math.sqrt(n + m), m=m)
    r["constant_bits"] = dict(lev=[v - com for v in lev], M=M, arms=2 * n, noise=math.sqrt(2 * n))    # n constant arms, half of the width at bit 0 and half at bit 1, clock halves exchanged
    r["pairs"] = dict(lev=[(2 * j - n) * (p1 - p0) for j in range(n + 1)], M=2 * M, arms=2 * n, noise=math.sqrt(2 * n))
    return th, r


lim = json.load(open(os.path.join(HERE, "..", "design", "one_read_limits.json")))
sets = {}
for ps, t2 in ((0.85, "85"), (0.40, "40")):
    q = lim["by_friction" if "by_friction" in lim else [k for k in lim if isinstance(lim[k], dict) and "0.85" in lim[k]][0]]["%.2f" % ps]["outputs_200_cells"]
    s = [("fluid (codes' law, lengths as modelled)", complex(*q["P0"]).conjugate(), complex(*q["P1"]).conjugate(), None, None)]
    f = os.path.join(HERE, "lev_076_%s_p1.json" % t2)
    if os.path.exists(f):
        r = json.load(open(f))
        y = {(v["tc"], v["lam"]): complex(*v["Y"][-1]) for v in r["rows"]}
        s.append(("hot arm A85 as to be built", y[2.5, 0.0], y[2.5, 1.0], y[2.5, 0.5], y))
    f = os.path.join(HERE, "runs_a85s_076_%s_p1.json" % t2)
    r = json.load(open(f))
    y = {(v["tc"], v["lam"]): complex(*v["S"][-1]) for v in r["rows"]}
    s.append(("hot arm A85S as to be built, strip read", y[2.5, 0.0], y[2.5, 1.0], None, y))
    sets[ps] = s

for ps, s in sets.items():
    for name, P0, P1, Pc, y in s:
        print("=== %.2f ps, %s: P0 %.4f at %.1f, P1 %.4f at %.1f deg ; M %.4f ; common part %.4f, of it across the axis %.4f, along %.4f" % (ps, name, abs(P0), np.degrees(np.angle(P0)), abs(P1), np.degrees(np.angle(P1)), abs(P1 - P0) / 2, abs(P0 + P1) / 2,
              ((P0 + P1) / 2 * np.exp(-1j * np.angle(P1 - P0))).imag, ((P0 + P1) / 2 * np.exp(-1j * np.angle(P1 - P0))).real))
        for n in (2, 3, 7):
            th, R = readers(P0, P1, n, Pc)
            for rn, r in R.items():
                al = r["M"] / 2
                ph, sz = tol(r["lev"], r["M"], al, th)
                big = max(abs(v) for v in r["lev"])
                # rms jitter of a random phase that alone leaves the margin at 7 standard deviations: sigma = M / (7 x part of the level across the axis)
                ac = max(abs(v.imag) for v in r["lev"])
                jit = r["M"] / 7 / ac / (2 * math.pi * 1e12) * 1e15 if ac > 1e-9 else float("inf")
                e = dict(levels=n + 1, arms=r["arms"], constant_arms_width=r.get("m", 0.0), margin=r["M"], largest_size=big, range_over_allowed_error=big / al, range_bits=bits(big / al), phase_error_deg=ph, phase_error_fs=ph / 360 * 1000, size_error=sz, noise_in_arms=r["noise"], margin_over_noise_rel=r["M"] / r["noise"] / (abs(P1 - P0) / 2 / math.sqrt(n)), jitter_fs_rms_for_7=jit)
                txt = ""
                if y is not None:
                    e["drift"] = {}
                    for tc in sorted({k[0] for k in y}):
                        if tc == 2.5 or (tc, 1.0) not in y:
                            continue
                        q0, q1 = [y[tc, b] * np.exp(-1j * th) for b in (0.0, 1.0)]
                        o0, o1 = [y[2.5, b] * np.exp(-1j * th) for b in (0.0, 1.0)]
                        if rn == "plain" or rn == "constant_wave":
                            sh = [((n - j) * (q0 - o0) + j * (q1 - o1)).real for j in range(n + 1)]
                        elif rn == "constant_bits":
                            sh = [((j - n / 2) * ((q1 - q0) - (o1 - o0))).real for j in range(n + 1)]
                        elif rn == "constant_arms":
                            pc = (y[tc, 0.5] - y[2.5, 0.5]) * np.exp(-1j * th)
                            sh = [((n - j) * (q0 - o0) + j * (q1 - o1) - r["m"] * pc).real for j in range(n + 1)]
                        else:
                            sh = [((2 * j - n) * ((q1 - q0) - (o1 - o0))).real for j in range(n + 1)]
                        w = max(sh, key=abs) / r["M"]
                        left = min(min(1 - sh[j - 1] / r["M"], 1 + sh[j] / r["M"]) for j in range(1, n + 1))
                        e["drift"]["%.2f" % tc] = dict(largest_shift_in_margins=w, smallest_margin_left=left)
                        txt += " ; tc %.2f: %+.2f (%.2f)" % (tc, w, left)
                OUT.setdefault("%.2f" % ps, {}).setdefault(name, {}).setdefault("%d" % n, {})[rn] = e
                print("   n %d %-14s arms %5.2f | largest / allowed error %5.1f = %.1f bits | phase %5.1f deg = %5.1f fs, size %4.1f %% | jitter for 7 sigma %5.1f fs | margin/noise %.2f of plain%s" % (n, rn, r["arms"], big / al, bits(big / al), ph, ph / 0.36, 100 * sz, jit, e["margin_over_noise_rel"], txt))
OUT["written"] = time.strftime("%Y-%m-%d %H:%M:%S")
json.dump(OUT, open(os.path.join(HERE, "p3_reader.json"), "w"), indent=1)
print("written", OUT["written"])
