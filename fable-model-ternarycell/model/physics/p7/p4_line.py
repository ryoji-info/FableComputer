# -*- coding: utf-8 -*-
"""P4 / P2 (physics check of round 3, second subagent): n arms A85S (as to be built, hot) side by side under ONE pair of clock lines.  In the codes the arms do not act on each other.  On a real clock line they do:
the load of an arm on the line changes with its bit, so the clock voltage that the other arms get changes with it (source resistance Z0 per half, and the resistance of the clock gate's own metal).
How much of the margin of the levels is left when axis and thresholds are set on the real gate (best axis, thresholds in the middle between the worst cases of neighbouring levels over ALL bit patterns)?
Load of an arm on one half of the clock gate: Y_b = I_b / V from the stored kinetic runs (bit b).  Line: one half of the clock gate, 239 nm wide, metal of thickness t, resistivity 5e-8 ohm m (as for the strip, p2_line.py), over arms of 0.686 um with 0.2 um of space between them (space: only the plates' capacitance to the back gate, 15 nm away).
Its inductance is left out (the return current runs 10 to 15 nm below: mu0 h/w = 0.08 pH/um, 0.5 ohm/um at 1 THz, small beside the metal's 2 to 10 ohm/um).
Output of an arm at the local clock v (complex, 1 = nominal): (P_b + s_b (|v| - 1)) exp(i arg v), s_b from the runs with the clock 3 % smaller and larger (runs_*_tenth, 2.5 ps of cooling).
Feed: at one end or at the middle.  Others: a second gate with as many arms on the same line, farther from the feed; its bits are unknown to the first gate, so its patterns count as a disturbance.
Source voltage: such that the mean of |v| over arms and patterns is 1.
usage: python p4_line.py     printed: p4_line.out ; written: p4_line.json"""
import itertools
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(open(os.path.join(HERE, f + ".json")))
c = lambda z: complex(*z)
W, GAP, WC = 0.686, 0.2, 0.239                                                # um
RHO = 5e-8
YG = -1j * 2 * math.pi * 1e12 * 5.879e-15 / 3 * GAP * WC                      # space between two arms, exp(-i w t): a capacitor has Y = -i w C
NS = 5                                                                        # pieces per arm


def data(tau):
    t2 = {0.85: "85", 0.40: "40"}[tau]
    r = {q["lam"]: q for q in L("runs_a85s_076_%s_p1" % t2)["rows"] if abs(q["tc"] - 2.5) < 1e-9}
    P = [c(r[b]["S"][-1]) for b in (0.0, 1.0)]
    Y = [c(r[b]["I"]) / r[b]["V"] for b in (0.0, 1.0)]
    A0 = r[0.0]["A"]
    s = []
    for b in (0.0, 1.0):
        q = {round(v["A"] / A0, 3): c(v["S"][-1]) for v in L("runs_a85s_076_%s_p1_tenth" % t2)["rows"] if abs(v["tc"] - 2.5) < 1e-9 and v["lam"] == b}
        assert abs(q[1.0] - P[int(b)]) < 2e-4, (q[1.0], P)
        s.append((q[1.03] - q[0.97]) / 0.06)
    return P, Y, s, r[0.0]["V"]


def line(bits, Y, Z0, r, feed):
    """mean local clock of every arm for a source of 1 V behind Z0 ; r ohm per um"""
    n = len(bits)
    if r == 0:
        Yt = sum(Y[b] for b in bits) + (n - 1) * YG
        return np.full(n, 1 / (1 + Z0 * Yt)), Yt / (1 + Z0 * Yt)
    N = n * NS + (n - 1)                                                      # nodes: NS per arm, one per space
    y, x, own = np.zeros(N, complex), np.zeros(N), np.full(N, -1)
    k, pos = 0, 0.0
    for i, b in enumerate(bits):
        for j in range(NS):
            y[k], x[k], own[k] = Y[b] / NS, pos + (j + 0.5) * W / NS, i
            k += 1
        pos += W
        if i < n - 1:
            y[k], x[k] = YG, pos + GAP / 2
            k += 1
            pos += GAP
    A = np.diag(y).astype(complex)
    for m in range(N - 1):
        g = 1 / (r * (x[m + 1] - x[m]))
        A[m, m] += g; A[m + 1, m + 1] += g; A[m, m + 1] -= g; A[m + 1, m] -= g
    b_ = np.zeros(N, complex)
    if feed == "end":
        nodes, d = [0], [x[0]]
    else:                                                                     # middle: the two nodes around it (or the node itself)
        mid = pos / 2
        i1 = int(np.searchsorted(x, mid))
        if abs(x[i1] - mid) < 1e-9:
            nodes, d = [i1], [0.0]
        else:
            nodes, d = [i1 - 1, i1], [mid - x[i1 - 1], x[i1] - mid]
    # source node behind Z0 as an extra unknown
    A = np.block([[A, np.zeros((N, 1))], [np.zeros((1, N + 1))]])
    b_ = np.append(b_, 0)
    zs = max(Z0, 1e-6)
    A[N, N] += 1 / zs
    b_[N] += 1 / zs
    for m, dd in zip(nodes, d):
        g = 1 / max(r * dd, 1e-6)
        A[m, m] += g; A[N, N] += g; A[m, N] -= g; A[N, m] -= g
    v = np.linalg.solve(A, b_)
    return np.array([v[:N][own == i].mean() for i in range(n)]), (1 - v[N]) / zs


def margins(levels):
    """levels: list (by number of ones) of arrays of complex reads ; best axis (0.5 deg) and smallest margin of the plan's rule"""
    best = (-9, 0)
    al = np.array([lv.mean() for lv in levels])
    th0 = np.angle(al[-1] - al[0])
    for d in np.radians(np.arange(-40, 40.01, 0.5)):
        e = np.exp(-1j * (th0 + d))
        lo, hi = [(lv * e).real.min() for lv in levels], [(lv * e).real.max() for lv in levels]
        m = min((lo[j] - hi[j - 1]) / 2 for j in range(1, len(levels)))
        best = max(best, (m, math.degrees(d)))
    return best


out = []
for tau in (0.85, 0.40):
    P, Y, s, V = data(tau)
    M = abs(P[1] - P[0]) / 2
    print("=== %.2f ps: P0 %.4f at %.1f, P1 %.4f at %.1f deg, margin M %.4f ; load per half and arm: bit 0 %.0f %+.0f i, bit 1 %.0f %+.0f i ohm ; change of the output per change of the clock by its own size: bit 0 %.2f at %.0f deg, bit 1 %.2f at %.0f deg ; clock %.1f mV" % (
        tau, abs(P[0]), np.degrees(np.angle(P[0])), abs(P[1]), np.degrees(np.angle(P[1])), M, (1 / Y[0]).real, (1 / Y[0]).imag, (1 / Y[1]).real, (1 / Y[1]).imag, abs(s[0]), np.degrees(np.angle(s[0])), abs(s[1]), np.degrees(np.angle(s[1])), V * 1e3))
    print("   arms, second gate, source ohm per half, metal, feed: smallest margin left over M (axis moved by) ; clock voltage between all arms at 0 and all at 1 ; largest difference between two arms ; power that the source must have available for both halves")
    for n, others in ((2, 0), (3, 0), (7, 0), (3, 3)):
        for Z0, t, feed in ((0, 0, "end"), (5, 0, "end"), (10, 0, "end"), (25, 0, "end"), (50, 0, "end"), (0, 20, "end"), (0, 20, "middle"), (0, 50, "end"), (0, 50, "middle"), (0, 100, "middle"), (10, 50, "middle"), (10, 100, "middle")):
            r = RHO / (WC * 1e-6 * t * 1e-9) * 1e-6 if t else 0.0
            N = n + others
            pats = list(itertools.product((0, 1), repeat=N))
            vs = [line(p, Y, Z0, r, feed) for p in pats]
            scale = np.mean([np.abs(v[0]).mean() for v in vs])
            lev = [[] for _ in range(n + 1)]
            for p, (v, _) in zip(pats, vs):
                v = v / scale
                rd = sum((P[b] + s[b] * (abs(u) - 1)) * np.exp(1j * np.angle(u)) for b, u in zip(p[:n], v[:n]))
                lev[sum(p[:n])].append(rd)
            m, d = margins([np.array(q) for q in lev])
            a, b = vs[0][0] / scale, vs[-1][0] / scale
            spread = max(np.abs(v[0] / scale).max() - np.abs(v[0] / scale).min() for v in vs)
            dph = max(np.degrees(np.angle(v[0] / v[0][0])).max() - np.degrees(np.angle(v[0] / v[0][0])).min() for v in vs)
            Vs = V / scale
            pw = 2 * Vs ** 2 / (8 * Z0) * 1e6 if Z0 else None
            e = dict(friction_ps=tau, arms=n, other_arms_on_the_line=others, source_ohm_per_half=Z0, metal_nm=t or None, metal_ohm_per_um=r, feed=feed, margin_left=m / M, axis_moved_deg=d, clock_all_ones_over_all_zeros=float(abs(b.mean()) / abs(a.mean())), phase_all_ones_minus_all_zeros_deg=float(np.degrees(np.angle(b.mean() / a.mean()))), largest_difference_of_size_between_arms=float(spread), largest_difference_of_phase_between_arms_deg=float(dph), source_voltage_over_gate_voltage=float(1 / scale), available_power_uW=pw)
            out.append(e)
            print("   n %d%s, %2d ohm, metal %-6s %-6s: margin left %.3f (%+.1f deg) ; all 1 / all 0: %.3f, %+.1f deg ; between arms %.3f, %.1f deg%s" % (n, " + %d" % others if others else "    ", Z0, "ideal" if not t else "%d nm" % t, feed, m / M, d, e["clock_all_ones_over_all_zeros"], e["phase_all_ones_minus_all_zeros_deg"], spread, dph, " ; %.0f uW" % pw if pw else ""))
json.dump(dict(rows=out, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, "p4_line.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
