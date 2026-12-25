# -*- coding: utf-8 -*-
"""C2, second sitting, after the choice: how the two chosen designs answer to one change at a time (contact resistance, lengths, levels, unequal halves, friction time); no noise, 100 cells per half (lane C).
Four rows of two slots per variant (bits 0 0, 1 0, 0 1, 1 1): wave for unequal bits after a change of the bit, memory = distance between the second slot after a change and after no change, over D.
usage: robust.py <MC1|MC2> <out.json> [cells]"""
import json, os, sys, time
import numpy as np
import torch
torch.set_num_threads(int(os.environ.get("LANE_THREADS", "1")))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from des import *            # noqa
import mir3

name, N = sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 100
c = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "design_choice.json")))
x = [q for q in c["designs"] if q["name"] == name][0]
b0, b1, l = x["levels"]["bit0"], x["levels"]["bit1"], x["lengths_nm"]
A = x["expected"]["at_clock"]
B = dict(A=A, form="V", clock=dict(TL=-1.0, TR=1.0), Si=(b0["Si"], b1["Si"]), SoL=(b0["SoL"], b1["SoL"]), SoR=(b0["SoR"], b1["SoR"]), len=(l["inner_S"], l["gap"], l["outer_S"]), gc=x["contact"]["g_c"], lc=x["contact"]["l_c_nm"])
V = [("as chosen", {}, TAU)]
for R in (57.2, 100.0, 200.0, 300.0, 500.0, 1000.0, 2000.0):
    V.append(("R_c %g ohm um" % R, dict(gc=B["gc"] * 150 / R), TAU))
V.append(("no contact", dict(gc=0.0), TAU))
for lc in (150.0, 200.0, 300.0, 350.0):
    V.append(("contact %g nm long" % lc, dict(lc=lc, gc=g_contact(lc)), TAU))
for k, n in ((0, "inner S"), (1, "gap"), (2, "outer S")):
    for s in (-5.0, 5.0):
        q = list(B["len"]); q[k] += s
        V.append(("%s %+g nm (both halves)" % (n, s), dict(len=tuple(q)), TAU))
for s in (0.95, 1.05):
    V.append(("all levels x %.2f" % s, {k: tuple(v * s for v in B[k]) for k in ("Si", "SoL", "SoR")}, TAU))
    V.append(("clock x %.2f" % s, dict(A=A * s), TAU))
    V.append(("clock on TR x %.2f" % s, dict(clock=dict(TL=-1.0, TR=s)), TAU))
    V.append(("SoR levels x %.2f" % s, dict(SoR=tuple(v * s for v in B["SoR"])), TAU))
V.append(("SoR levels +0.05", dict(SoR=tuple(v + 0.05 for v in B["SoR"])), TAU))
V.append(("friction time 0.60 ps", {}, 0.60 / F0))
V.append(("friction time 0.40 ps", {}, 0.40 / F0))
V.append(("friction time 0.60 ps, clock x 1.3", dict(A=A * 1.3), 0.60 / F0))
V.append(("friction time 0.40 ps, clock x 1.6", dict(A=A * 1.6), 0.40 / F0))
out, t0 = [None] * len(V), time.time()
for tau in sorted({v[2] for v in V}, reverse=True):
    idx = [i for i, v in enumerate(V) if v[2] == tau]
    rows = []
    for i in idx:
        r = dict(B, **V[i][1])
        for p, s in ((0, 0), (1, 0), (0, 1), (1, 1)):
            rows.append(dict(r, **{k: [r[k][p], r[k][s]] for k in ("Si", "SoL", "SoR")}))
    o = mir3.run(rows, N=N, nslot=2, read_slots=(1,), reads=(38.864, 42.864), tau=tau, every=2)
    z = o["Z"][:, 0, 1]
    for j, i in enumerate(idx):
        a = z[4 * j:4 * j + 4]
        D = abs(a[2] - a[1])
        ends = o["Zend"][4 * j:4 * j + 4, 0, 1]
        ev = [abs(e[0] + e[1]) / 2 for e in ends]
        # distance of the four phasors of a bit pair along the axis: smallest gap between the two bits after any history
        ax = np.exp(-1j * np.angle(a[3] - a[0]))
        g = min((a[2] * ax).real, (a[3] * ax).real) - max((a[0] * ax).real, (a[1] * ax).real)
        out[i] = dict(name=V[i][0], tau_ps=tau * F0, D_after_change=float(D), D_held=float(abs(a[3] - a[0])), smallest_gap=float(g), memory=[float(abs(a[1] - a[0]) / D), float(abs(a[2] - a[3]) / D)], size=[float(abs(a[0])), float(abs(a[3]))], angle=float(np.degrees(np.angle(a[3] / a[0]))),
                      umax=float(o["umax"][4 * j:4 * j + 4].max()), umax_held=float(max(o["umax"][4 * j], o["umax"][4 * j + 3])), even_part_of_ends=[float(v) for v in ev], dead=int(np.isfinite(o["dead"][4 * j:4 * j + 4]).sum()))
ref = out[0]
for q in out:
    print("%s %-36s D after a change %.4f (%.3f of the chosen) held %.4f smallest gap %.4f memory %.4f %.4f sizes %.3f %.3f angle %.1f speed %.4f (held %.4f) even part of the ends %.4f %.4f lost %d" % (
        name, q["name"], q["D_after_change"], q["D_after_change"] / ref["D_after_change"], q["D_held"], q["smallest_gap"], *q["memory"], *q["size"], q["angle"], q["umax"], q["umax_held"], q["even_part_of_ends"][0], q["even_part_of_ends"][3], q["dead"]), flush=True)
print("%d cells per half, %.0f s" % (N, time.time() - t0))
json.dump(dict(design=x, clock=A, cells=N, made=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(sys.argv[2], "w"), indent=1)
