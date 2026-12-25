# -*- coding: utf-8 -*-
"""Tests of the spectral-element program with both laws, none of them from lane D.
 a  law M, run B's cell with a 10-nm step: my numbers of round 1 (rate -0.072 per ps at x 1.0, -0.12 at 0.9; one slot 1.37 / 4.66 / 5.30, speeds 0.308, 0.358)
 b  small wave at rest: law M = law G, and the exact transfer matrices of round 1 (sharp step)
 c  uniform channel with a drift between ideal ends, law G, against the exact formula (with and without friction and viscosity); and P3's numbers in the program itself
 d  second harmonic, plan's T4, against design\\law_reference.json
usage: t1_tests.py <letters> [p] [n1 n2 n3]"""
import json
import os
import sys

from tdg2 import *

HERE = os.path.dirname(os.path.abspath(__file__))
which = sys.argv[1]
p = int(sys.argv[2]) if len(sys.argv) > 2 else 5
ne = tuple(int(v) for v in sys.argv[3:6]) if len(sys.argv) > 5 else (6, 5, 3)
tag = "p%d_%d-%d-%d" % ((p,) + ne)
tic = time.time()
print("elements per half %s, degree %d; %s" % (ne, p, time.strftime("%Y-%m-%d %H:%M:%S")), flush=True)
res = {}
if "a" in which:
    for law in ("M",):
        rows = [driven(RUN_B, (("So", 2, A_B, 0.0),), s, law=law) for s in (0.0, 0.9, 1.0)]
        r, d = floquet(rows, nset=20, nkry=6, ne=ne, p=p)
        for s, v in zip((0.0, 0.9, 1.0), r):
            print("a  law %s run B x %.1f: rate %.4f per ps, turn %.1f, speed %.4f, density %.3f, drift %.0e" % (law, s, v["rate"], v["turn"], v["speed"], v["hmin"], v["drift"]), flush=True)
        g, _ = slot_gain([("a  law %s run B x %.1f" % (law, s), driven(RUN_B, (("So", 2, A_B, 0.0),), s, "win", law=law)) for s in (0.0, 0.9, 1.0)], v=0.01, ne=ne, p=p)
        res["a"] = dict(rates=r, slot=g, npp=d.npp)
        print("   steps per period %d, %.0f s" % (d.npp, time.time() - tic), flush=True)
if "b" in which:
    known = {"5/5/5 main": -0.7631, "2/2/2 Part V": -0.8574, "run B": -0.6691}
    cells = {"5/5/5 main": dict(stack=(5, 5, 5), len=MAIN), "2/2/2 Part V": dict(stack=(2, 2, 2), len=PART5), "run B": RUN_B, "lane D best": BEST, "lane D loaded": LOADED}
    o = {}
    for law in ("M", "G"):
        r, d = floquet([dict(c, law=law, dr=[]) for c in cells.values()], nset=6, nkry=10, ne=ne, p=p)
        o[law] = r
    for i, n in enumerate(cells):
        a, b = o["M"][i], o["G"][i]
        print("b  %-14s free odd wave: law M %.5f per ps, turn %.3f;  law G %.5f, %.3f%s" % (n, a["rate"], a["turn"], b["rate"], b["turn"], "   (exact with a sharp step %.4f)" % known[n] if n in known else ""), flush=True)
    res["b"] = dict(names=list(cells), M=o["M"], G=o["G"])
if "c" in which:
    # one uniform sheet: K the same number everywhere; quarter cell, density kept and stress 0 while fluid enters ('both'), q = J at the drain
    L = 315.0
    ln = (L * 0.4, L * 0.3, L * 0.3)
    out = []
    for name, K, tau, nu0, h0 in (("P3's sheet, no friction, no viscosity", VF_ ** 2 * (1 + g_of(2.5)) / 2, 1e9, 1e-9, 1.0), ("the plan's stiffness 5/5/5, no losses", float(stiff(1.0, stack((5, 5, 5))[0])), 1e9, 1e-9, 1.0),
                                  ("the plan's stiffness, 0.85 ps, viscosity", float(stiff(1.0, stack((5, 5, 5))[0])), TAU, NU0, 1.0), ("the plan's stiffness at the density 1.5, 0.85 ps, viscosity", float(stiff(1.0, stack((5, 5, 5))[0])), TAU, NU0, 1.5)):
        for law in ("G", "M"):
            b = (0.0, 0.1, 0.2, 0.3)
            rows = [dict(geom="quarter", stack=(5, 5, 5), len=ln, lev={"T": h0 - 1}, Kflat=K, J=x * VF_ * h0, src="both", tau=tau, nu0=nu0, law=law, dr=[]) for x in b]
            d = DG(rows, ne=ne, p=p)
            hr, vr = d.h.copy(), d.v.copy()
            xi = d.x / d.xe[-1]
            a = 1e-6
            d.h = d.h + a * np.sin(0.5 * np.pi * xi)
            nper = 14
            ts, ys = [], []
            for i in range(nper * d.npp):
                ts.append(d.t), ys.append((d.h[-1, -1] - hr[-1, -1]) / a)
                d.step1()
            ts, ys = np.array(ts), np.array(ys)
            r = []
            for j, x in enumerate(b):
                ex = channel_exact(law, L / LU, h0, x * VF_ * h0, math.sqrt(h0), K, tau, nu0) if x else channel_exact(law, L / LU, h0, 1e-7, math.sqrt(h0), K, tau, nu0)
                # complex frequency by a fit of one damped wave to the late signal (Prony with two real coefficients, least squares), step of 1/40 period
                k = ts > 6 * T0
                m_ = max(1, d.npp // 40)
                y = ys[k, j][::m_]
                A = np.stack([y[1:-1], y[:-2]], 1)
                c = np.linalg.lstsq(A, y[2:], rcond=None)[0]
                z = np.roots([1, -c[0], -c[1]])
                s = np.log(z[np.argmax(z.imag)] + 0j) / (m_ * d.dt)
                r.append((s.real, abs(s.imag), ex[0], ex[1]))
            base = r[0]
            print("c  %-60s law %s: " % (name, law) + "; ".join("b %.1f rate %.4f (exact %.4f), f %.4f (%.4f) THz" % (x, q[0] / F0, q[2] / F0, q[1] / W0, q[3] / W0) for x, q in zip(b, r)), flush=True)
            print("      change by the drift, per ps: " + ", ".join("%+.4f (exact %+.4f)" % ((q[0] - base[0]) / F0, (q[2] - base[2]) / F0) for q in r[1:]), flush=True)
            out.append(dict(name=name, law=law, b=b, rows=r))
    res["c"] = out
if "d" in which:
    ref = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "design", "law_reference.json"), encoding="utf-8"))["T4_second_harmonic"]
    env = {"slots": lambda t: window(t % SLOT)}
    te = 2 * SLOT + 42.864
    out = []
    for law in ("M", "G"):
        A = (0.002, 0.02, 0.06, 0.10, 0.14)
        d = DG([dict(stack=(5, 5, 5), len=MAIN, law=law, dr=[("TR", 1, a, 0.0, "slots"), ("TL", 1, -a, 0.0, "slots")]) for a in A], ne=ne, p=p, envs=env)
        ts, ys, um = [], [], np.zeros(d.B)
        while d.t <= te + d.dt:
            if d.t > te - T0 - 3 * d.dt:
                l, r = d.y_ends()
                ts.append(d.t), ys.append((l, r, d.h[0, 0] - 1, d.h[-1, -1] - 1))
            if d.n % 4 == 0:
                um = np.maximum(um, np.abs(d.speed()).max((0, 1)))
            d.step1()
        ts, ys = np.array(ts), np.array(ys)
        Z1 = [phasor(ts, ys[:, i], te) for i in (0, 1)]
        Z2 = [phasor(ts, ys[:, i], te, harm=2) for i in (2, 3)]
        odd, even = np.abs(Z1[1] - Z1[0]) / 2, np.abs(Z2[1] + Z2[0]) / 2
        for i, a in enumerate(A):
            q = ref["values_law_" + law]["%.3f" % a]
            print("d  law %s clock %.3f: odd 1-THz wave %.5f (design %.5f), even 2-THz part %.6f (%.6f), R2 %.4f (%.4f): %+.2f %%; speed %.4f (%.4f)" % (law, a, odd[i], q["odd_1THz"], even[i], q["even_2THz"], even[i] / odd[i] ** 2, q["R2"], 100 * (even[i] / odd[i] ** 2 / q["R2"] - 1), um[i], q["largest_speed"]), flush=True)
            out.append(dict(law=law, clock=a, odd=float(odd[i]), even=float(even[i]), R2=float(even[i] / odd[i] ** 2), design_R2=q["R2"], speed=float(um[i])))
    res["d"] = out
print("%.0f s" % (time.time() - tic))
json.dump(res, open(os.path.join(HERE, "t1_%s_%s.json" % (which, tag)), "w"), indent=1, default=float)
