# -*- coding: utf-8 -*-
"""Stage B, part B3: at x 0.5 the pumped state of run B's cell is smooth, and still this lane's program (-0.350) and the second one (-0.327) differ under law M.  Where?  Written 24 December 2026.  Processor only.   writes b_diff.json
Both programs, 166 cells, pump switched on over 6 units, 40 carrier periods, then the pumped state at 8 phases (largest difference of the density and its place, first harmonics at three places) and the rate of a small odd wave
(this lane: two runs with +-1e-6; second program: imaginary part) over 45 carrier periods, slope over the periods 25 to 44.   usage: b_diff.py [scale] [cells factor 1 or 2] [laws]"""
import json
import math
import os
import sys
import time

import numpy as np

import b_card as C
import b_closed as Q
import b_indep as I
import cell3 as M
import pump3
import sim3
from cell3 import HERE, LU, PS, TC

S = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5; F = int(sys.argv[2]) if len(sys.argv) > 2 else 1; LAWS = sys.argv[3] if len(sys.argv) > 3 else "MG"; N = 166 * F; PER = 1200 * F; out = {}
d = Q.block("run_B"); ln = d["half_lengths_nm"]; c = M.Cell("mirror", (ln["Si"], ln["gap"], ln["So"]), d["stack_nm"], N=N)
row = lambda s: dict(form="V", lv0=dict(d["levels"]), fast=[dict(v, a=v["a"] * s) for v in d["voltages_at_scale_1"]]); npp = 400 * F
for law in LAWS:
    t = time.time(); job = C.steady(c, [row(S)] * 3, law, npp); s = job.start(0); n = 80 * npp; r = sim3.run(job, nsteps=n, state=s); s = r["state"]; H, y = [], []
    a = s.copy(); shape = np.sin(math.pi / 2 * c.x / c.L) * a[0, 0]; a[1, 0] += 1e-6 * shape; a[2, 0] -= 1e-6 * shape; g = npp // 20
    for k in range(45 * 40):
        if k < 20:
            H.append(a[0, 0].copy())
        y.append(((a[1, 0, -1] - a[1, 0, 0]) - (a[2, 0, -1] - a[2, 0, 0])) / 4e-6); a = sim3.run(job, nsteps=g, state=a, n0=n + k * g)["state"]
    tt = (n + g * np.arange(1800)) * job.dt; y = np.array(y); Z = np.array([2j / 40 * (np.exp(-1j * M.W0 * tt[40 * k:40 * k + 40]) * (y[40 * k:40 * k + 40] - y[40 * k:40 * k + 40].mean())).sum() for k in range(45)]); k = np.arange(45); ra = float(np.polyfit(k[25:], np.log(np.abs(Z[25:])), 1)[0] / (TC * PS)); print("this lane, law %s: ln|Z(k+1)/Z(k)| per ps for k = 0, 4, 8 ...: " % law + " ".join("%.4f" % x for x in (np.diff(np.log(np.abs(Z))) / (TC * PS))[::4]), flush=True); H = np.array(H); t1 = time.time() - t
    t = time.time(); p = I.Prog("run_B", (S,), law, N, PER, 0.002); env = lambda t: 1.0 if t >= 6.0 else 0.5 * (1 - math.cos(math.pi * t / 6.0)); h, q, P = np.tile(p.hs, (1, 1)), np.zeros((1, N - 1)), np.zeros((1, N)); h, q, P, *_ = p.run(h, q, P, 0, 40 * PER, env); n2 = 40 * PER; G = []
    for i in range(20):
        G.append(h[0].copy()); h, q, P, *_ = p.run(h, q, P, n2 + 30 * F * i, 30 * F, env)
    G = np.array(G); D = np.array([np.interp(p.x, c.x, a) for a in H]) - G; j = np.unravel_index(np.abs(D).argmax(), D.shape); w = 2 * math.pi * np.arange(20) / 20; har = lambda a, m: 2 / 20 * (a * np.exp(-1j * m * w)[:, None]).sum(0)
    out[law] = dict(scale=S, rate_this_lane=ra, largest_difference=float(np.abs(D).max()), rms=float(np.sqrt((D ** 2).mean())), place_nm=float(p.x[j[1]] * LU))
    print("law %s x %.2f: this lane's rate %.4f (%.0f s) | pumped states: largest difference of the density %.4f at x = %.0f nm, rms %.4f (swing %.3f); mean density at the middle %.4f / %.4f, at the walls %.4f / %.4f" % (law, S, ra, t1, np.abs(D).max(), p.x[j[1]] * LU, np.sqrt((D ** 2).mean()), np.ptp(G, axis=0).max(), H.mean(0)[N // 2], np.interp(0, p.x, G.mean(0)), H.mean(0)[-1], 1.5 * G.mean(0)[-1] - 0.5 * G.mean(0)[-2]))
    for name, x in (("middle", 0.0), ("in the gap", 0.5 * (ln["Si"] + ln["Si"] + ln["gap"]) / LU), ("wall", p.x[-1])):
        print("      %-10s 2 THz: this lane %.4f at %.1f degrees, second %.4f at %.1f | 4 THz: %.4f, %.4f" % ((name,) + sum(((abs(z), math.degrees(np.angle(z))) for z in (np.interp(x, c.x, har(H, 1).real) + 1j * np.interp(x, c.x, har(H, 1).imag), np.interp(x, p.x, har(G, 1).real) + 1j * np.interp(x, p.x, har(G, 1).imag))), ()) + tuple(abs(np.interp(x, u, har(v, 2).real) + 1j * np.interp(x, u, har(v, 2).imag)) for u, v in ((c.x, H), (p.x, G)))))
json.dump(out, open(os.path.join(HERE, "b_diff.json"), "w"))
