# -*- coding: utf-8 -*-
"""Stage B, part B1: why rows of P6N-G are lost, second look (the first look, b_lost.py, blamed the time step; b_finehalf.py showed on 198 cells that half the time step does not help).  Written 24 December 2026.
Processor only (sim3.py).   writes b_lost3.json
Idea: fluid that leaves through the source end carries small waves with it.  Above a critical speed no small wave can run from the sheet back into the end any more (both wave speeds point out of the sheet).  Then an end that keeps the density has
nothing to act with, and the first grid cells run empty.
Critical speed under law G, from the plan's 1.1 without friction and viscosity (E_s, v_F as there; b = u/v_F, y = 1 - b^2):   h_t + (h u)_x = 0,  p_t + B_x = 0;  a wave stands still where  b dB/db = h dB/dh ,  that is
        1 - 2 y = 2 sqrt(h) (E_s/v_F^2) y^(5/4) .        Law M: u_c = sqrt(h K).
usage: b_lost3.py critical                         the critical speeds at the source end of the published cell, for the densities that the clock gives
       b_lost3.py row <A|B> <kind> <pair> <cells factor> <npp> <time>     follows one row up to its loss (or to <time> + 1), prints the speed at the source over the critical one"""
import json
import math
import os
import sys
import time

import numpy as np

import b_rows as R
import cell3 as M
import sim3
from cell3 import HERE, LU, VF, VF2


def critical(h, hs, K, law="G"):
    """speed of the outflow at which a small wave stands still"""
    if law == "M":
        return math.sqrt(h * K)
    e = (math.sqrt(hs) * K - VF2 / (2 * math.sqrt(hs))) / VF2; a, b = 1e-9, 0.5
    for _ in range(80):
        y = 0.5 * (a + b); a, b = (y, b) if 1 - 2 * y > 2 * math.sqrt(h) * e * y ** 1.25 else (a, y)
    return VF * math.sqrt(1 - y)


def wave_speeds(h, u, hs, K):
    """the two wave speeds under law G at the density h and the speed u, from the matrix of the two equations (numerical derivatives); check of critical()"""
    E = math.sqrt(hs) * K - VF2 / (2 * math.sqrt(hs)); G = lambda b: (1 - b * b) ** -0.25; f = lambda h, u: np.array([h * u, math.sqrt(h) * VF2 * G(u / VF) + E * h]); v = lambda h, u: np.array([h, math.sqrt(h) * u * G(u / VF)]); d = 1e-6
    A = np.stack([(f(h + d, u) - f(h - d, u)) / 2 / d, (f(h, u + d) - f(h, u - d)) / 2 / d], 1); B = np.stack([(v(h + d, u) - v(h - d, u)) / 2 / d, (v(h, u + d) - v(h, u - d)) / 2 / d], 1); return np.sort(np.linalg.eigvals(np.linalg.solve(B, A)).real)


if sys.argv[1:2] == ["critical"]:
    c = M.Cell("quarter", N=99)
    for name, lv, clock in (("N, bit 0", -0.20, 0.120), ("N, bit 1", 0.40, 0.120), ("D, bit 0", -0.20, 0.060), ("D, bit 1", 0.40, 0.060)):
        hs = 1 + lv; K = float(c.K(np.full(c.NN, hs))[0])
        print("%-9s rest density at the source %.2f, K %.4f | " % (name, hs, K) + "; ".join("density %.2f: critical speed law G %.4f (%.3f of the ceiling), wave speeds there %.1e and %.3f; law M %.3f" % (h, critical(h, hs, K), critical(h, hs, K) / VF, *[x for x in wave_speeds(h, critical(h, hs, K), hs, K)], critical(h, hs, K, "M")) for h in (hs - clock, hs, hs + clock)))
elif sys.argv[1:2] == ["row"]:
    a, kind, k, f, npp, tl = sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), float(sys.argv[7]); s0 = R.BY["P6N-G"]; row = s0.row(kind, a, 1.0, k); c = s0.cell(f); job = M.Job(c, [row], "G", nslots=17, npp=npp, dec=npp // 200); step = job.hold
    n = int((tl - 4.2) / job.dt) // (2 * step) * (2 * step); t = time.time(); r = sim3.run(job, nsteps=n); s = r["state"]; hist = []; print("%s: %d cells, %d steps, run to t = %.2f in %.0f s; largest speed so far %.4f" % (row["tag"], c.N, npp, n * job.dt, time.time() - t, r["umax"][0]), flush=True)
    slot = int((tl - M.TSET) // M.SLOT); lv = row["lv1"] if row["bits"][slot] else row["lv0"]; hs = 1 + lv["S1"]; K = float(c.K(np.full(c.NN, hs))[0]); first = None
    while n * job.dt < tl + 1:
        with np.errstate(all="ignore"):
            h, p = s[0, 0], s[0, 1]; u = sim3.speed_g(p, h); u = u[0] if isinstance(u, tuple) else u; uc = critical(float(h[0]), hs, K); hist.append([n * job.dt, float(h[0]), float(u[0]), uc, float(h[1]), float(h.min()), float(np.abs(u).max())])
            if first is None and -u[0] > uc:
                first = n * job.dt
            r = sim3.run(job, nsteps=step, state=s, n0=n); n += step
        if r["dead"][0]:
            break
        s = r["state"]
    H = np.array(hist); i = int(np.argmax(-H[:, 2] / H[:, 3])); lost = float(r["dead_t"][0]) if r["dead"][0] else None
    print("   bit in this slot %d, rest density at the source %.2f; outflow at the source first above the critical speed at t = %s; lost at %s; largest ratio outflow / critical %.3f at t = %.3f (speed %.4f, critical %.4f, density at the end %.3f)" % (row["bits"][slot], hs, "%.3f" % first if first else "never", lost, -H[i, 2] / H[i, 3], H[i, 0], -H[i, 2], H[i, 3], H[i, 1]))
    b = lost or H[-1, 0]
    for e in H[(H[:, 0] > (first or H[i, 0]) - 0.25) & (H[:, 0] <= b)][:: max(1, int(0.05 / (step * job.dt)))][:16]:
        print("   t %.3f density at the end %.3f, next node %.3f; speed at the end %+.4f, critical %.4f; lowest density in the cell %.3f" % (e[0], e[1], e[4], e[2], e[3], e[5]))
    o = os.path.join(HERE, "b_lost3.json"); d = json.load(open(o)) if os.path.exists(o) else {}; d["%s_%d_%d" % (row["tag"], c.N, npp)] = dict(lost_at=lost, first_above_critical=first, bit=int(row["bits"][slot]), columns=["t", "density at the end", "speed at the end", "critical speed", "density next node", "lowest density", "largest speed"], history=[[float(x) if np.isfinite(x) else None for x in e] for e in H]); json.dump(d, open(o, "w"))
else:
    sys.exit(__doc__)
