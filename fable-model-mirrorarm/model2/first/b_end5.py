# -*- coding: utf-8 -*-
"""Stage B, part B2: where do the pumped states of Part V's cell under law G end when the pump is raised, and is it the critical outflow speed at the source end?  Written 24 December 2026.  Processor only (sim3.py).   writes b_end5.json
For every pump: from rest with the pump switched on over 6 units, 10 carrier periods; then 40 times the mean of the state and the state half a carrier period later (takes a 1-THz wave out); then one carrier period in pieces of 10 steps:
largest ratio of the outflow at the source end to the critical speed (b_lost3.critical at the density that the end has at that moment), largest speed and its place.  A lost state: the last ratio before the loss is given."""
import importlib.util
import json
import math
import os
import sys
import time

import numpy as np

import b_card as C
import b_pump as B
import cell3 as M
import sim3
from cell3 import HERE, LU

sys.argv = sys.argv[:1] + ["critical_only"]; ns = {"__file__": os.path.join(HERE, "b_lost3.py")}; exec(open(ns["__file__"], encoding="utf-8").read().split('if sys.argv[1:2] == ["critical"]')[0], ns); critical = ns["critical"]
C.WIDTH[0] = B.WIDTH; out = []; c = B.part5(80); K = float(c.K(np.ones(c.NN))[0]); npp = 400


def speed(s):
    u = sim3.speed_g(s[:, 1], s[:, 0]); return u[0] if isinstance(u, tuple) else u


for tau, R, P in (("40", 0.0, (0.40, 0.44, 0.46, 0.47, 0.48)), ("85", 0.0, (0.32, 0.40, 0.44, 0.45, 0.46, 0.47)), ("85", 20.0, (0.36, 0.40, 0.43, 0.44, 0.45, 0.46)), ("85", 57.2, (0.36, 0.40, 0.41, 0.42, 0.44))):
    t = time.time()
    for p in P:
        job = C.steady(c, [B.row5(p, R, "density", tau)], "G", npp); s = job.start(0); n = 0; ratio, last, umax, place, lost = 0.0, None, 0.0, None, None

        def piece(s, n, steps, watch):
            """steps in pieces of 10; returns the state and whether it is lost"""
            global ratio, last, umax, place
            for k in range(0, steps, 10 if watch else steps):
                with np.errstate(all="ignore"):
                    r = sim3.run(job, nsteps=10 if watch else steps, state=s, n0=n + k)
                s = r["state"]
                if r["dead"][0] or not np.isfinite(s).all():
                    return s, True
                u = speed(s)[0]; h = s[0, 0]; q = -u[0] / critical(float(h[0]), 1.0, K); last = float(q)
                if q > ratio:
                    ratio = float(q)
                i = int(np.abs(u).argmax())
                if abs(u[i]) > umax:
                    umax, place = float(abs(u[i])), float(c.x[i] * LU)
            return s, False
        s, dead = piece(s, 0, 20 * npp, True); n0 = 20 * npp; first = dict(largest_ratio=ratio, umax=umax, lost=dead)
        if not dead:
            for m in range(40):
                a, dead = piece(s.copy(), n0, npp, False)
                if dead:
                    break
                s = 0.5 * (s + a)
        ratio, umax, place = 0.0, 0.0, None
        if not dead:
            a, dead = piece(s.copy(), n0, 2 * npp, True); half, _ = piece(s.copy(), n0, npp, False); rest = float(np.abs(half - s).max())
        else:
            a, _ = piece(s.copy(), n0, npp, True) if np.isfinite(s).all() else (None, True); rest = None
        out.append(dict(friction_ps=0.85 if tau == "85" else 0.40, R_ohm_um=R, p=p, first_ten_periods=first, state_lost=bool(dead), repeats_within=rest, largest_ratio_outflow_to_critical=ratio, umax=umax, place_of_the_largest_speed_nm=place))
        print("G %.2f ps R %4.1f p %.2f: %s largest outflow at the source / critical speed %.3f; largest speed %.4f at x = %s nm; repeats within %s | first ten periods: ratio %.3f, speed %.4f%s | %.0f s" % (out[-1]["friction_ps"], R, p, "STATE LOST;" if dead else "", ratio, umax, "-" if place is None else "%.0f" % place, "-" if rest is None else "%.0e" % rest, first["largest_ratio"], first["umax"], ", lost" if first["lost"] else "", time.time() - t), flush=True)
json.dump(dict(what="ends of the pumped states of Part V's cell under law G", cells=80, npp=npp, K_source=K, time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(HERE, "b_end5.json"), "w", encoding="utf-8"))
