# -*- coding: utf-8 -*-
"""Claim 2, further attempts (second sitting), corrected finite differences (s2_fd3.py):
  size   input 0.002, 0.01, 0.03, 0.06, 0.10 at full voltage: output per input at the best phase of the small input, largest speed (whole cell, nothing linearised)
  read   read ends 22.864 ... 46.864 (gain at the best / worst phase)
  dt     half the time step
  steady pump on for longer: the window is left open, read ends up to 26 periods after the start ('a longer run')
  other  lane D's cell with two voltages; the loaded cell under law M; 0.60 and 0.40 ps
usage: s2_more2.py <what> <cells per half> [filter]"""
import json
import os
import sys
import time

from s2_fd3 import *
from tdg2 import DR_LOADED, LOADED, X_of, driven, phasor, response

HERE = os.path.dirname(os.path.abspath(__file__))
what, N = sys.argv[1], int(sys.argv[2])
filt = float(sys.argv[3]) if len(sys.argv) > 3 else 0.004
LD = dict(X=X_of(7.9, 94.3), R=57.2)
base = dict(LOADED, load=LD)
gS, gG, tS, tG = stack(LOADED["stack"])
fac = (1 - tS) / stiff(1.0, gS)


def rows_of(cell, dr, s, v, phs, env="win"):
    p = driven(cell, dr, s, env)
    return [dict(p, dr=list(p["dr"]) + [("SoR", 1, v, ph, env), ("SoL", 1, -v, ph, env)]) for ph in phs]


def go(rows, reads, cfl=0.9, envs=None):
    c = FD3(rows, N=N, filt=filt, cfl=cfl, envs=envs)
    um, hm, ts, ys = np.zeros(c.B), np.full(c.B, 9.0), [], []
    while c.t <= max(reads) + c.dt:
        ts.append(c.t), ys.append(0.5 * (c.y[3][1] - c.y[3][0]))
        if c.n % 2 == 0:
            um, hm = np.maximum(um, c.speed().max(0)), np.minimum(hm, c.y[0].min(0))
        if c.n % 16 == 0:
            c.check()
        c.step1()
    ts, ys = np.array(ts), np.array(ys)
    return [phasor(ts, ys, te) for te in reads], um, hm, c


tic = time.time()
print(time.strftime("%Y-%m-%d %H:%M:%S"), " ".join(sys.argv[1:]), flush=True)
res = {}
if what == "size":
    Z, um, hm, c = go(rows_of(base, DR_LOADED, 1.0, 0.002, (0.0, 90.0)), (38.864,))
    z = Z[0] * fac / 0.002
    U, S, Vt = np.linalg.svd(np.array([[z[0].real, z[1].real], [z[0].imag, z[1].imag]]))
    ph = math.degrees(math.atan2(Vt[0, 1], Vt[0, 0]))
    vs = (0.002, 0.01, 0.03, 0.06, 0.10, 0.15)
    rows = [rows_of(base, DR_LOADED, 1.0, v, (ph,))[0] for v in vs]
    Z, um, hm, c = go(rows, (38.864,))
    for v, z, u, h in zip(vs, Z[0] * fac, um, hm):
        print("   input %.3f: output %.4f, per input %.3f, largest speed %.3f, lowest density %.3f" % (v, abs(z), abs(z) / v, u, h), flush=True)
        res["%g" % v] = dict(out=float(abs(z)), gain=float(abs(z) / v), speed=float(u), density=float(h))
elif what == "read":
    reads = (18.864, 22.864, 26.864, 30.864, 34.864, 38.864, 42.864, 46.864)
    for s in (0.0, 1.0):
        Z, um, hm, c = go(rows_of(base, DR_LOADED, s, 0.002, (0.0, 90.0)), reads)
        g = [response(z[0] * fac, z[1] * fac, 0.002) for z in Z]
        print("   x %.1f: " % s + "; ".join("%.3f: %.3f / %.3f" % (t, *q) for t, q in zip(reads, g)) + "  (speed %.3f)" % um.max(), flush=True)
        res["x%g" % s] = [[float(a) for a in q] for q in g]
elif what == "steady":
    env = {"win": lambda t: 1.0 if t >= 4 else 0.5 * (1 - math.cos(math.pi * max(t, 0) / 4))}
    reads = tuple(38.864 + 4.0428 * k for k in (0, 2, 5, 10, 16))
    for s in (0.0, 0.9, 1.0):
        Z, um, hm, c = go(rows_of(base, DR_LOADED, s, 0.002, (0.0, 90.0)), reads, envs=env)
        g = [response(z[0] * fac, z[1] * fac, 0.002) for z in Z]
        print("   x %.1f, pump left on: " % s + "; ".join("%.1f: %.3f / %.3f" % (t, *q) for t, q in zip(reads, g)) + "  (speed %.3f)" % um.max(), flush=True)
        res["x%g" % s] = [[float(a) for a in q] for q in g]
elif what == "dt":
    for cfl in (0.9, 0.45):
        Z, um, hm, c = go(rows_of(base, DR_LOADED, 1.0, 0.002, (0.0, 90.0)), (38.864,), cfl=cfl)
        g = response(Z[0][0] * fac, Z[0][1] * fac, 0.002)
        print("   %d steps per period: %.4f / %.4f (speed %.4f)" % (c.npp, *g, um.max()), flush=True)
        res["%d" % c.npp] = [float(a) for a in g]
elif what == "other":
    c2 = dict(stack=(80.0, 8.4, 76.2), len=(152.2, 177.9, 80.5), lev={"T": -0.145}, form="V", load=dict(X=X_of(8.4, 80.5), R=57.2))
    d2 = (("Si", 2, 0.155, 0.0), ("So", 2, 0.399, 307.0))
    g_ = stack(c2["stack"])
    f2 = (1 - g_[2]) / stiff(1.0, g_[0])
    jobs = [("two voltages x %g" % s, c2, d2, s, f2, "G") for s in (0.0, 0.95, 1.0)] + [("loaded cell, law M, x %g" % s, base, DR_LOADED, s, fac, "M") for s in (0.0, 0.8, 1.0)]
    for n, cell, dr, s, f, law in jobs:
        Z, um, hm, c = go(rows_of(dict(cell, law=law), dr, s, 0.002, (0.0, 90.0)), (38.864,))
        g = response(Z[0][0] * f, Z[0][1] * f, 0.002)
        print("   %-28s %.3f / %.3f, largest speed %.3f, lowest density %.3f%s" % (n, *g, um.max(), hm.min(), "" if np.isnan(c.dead).all() else " LOST"), flush=True)
        res[n] = dict(gain=[float(a) for a in g], speed=float(um.max()), density=float(hm.min()))
json.dump(res, open(os.path.join(HERE, "s2_more2_%s_N%d.json" % (what, N)), "w"), indent=1)
print("%.0f s" % (time.time() - tic))
