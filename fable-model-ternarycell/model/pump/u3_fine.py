# -*- coding: utf-8 -*-
"""u3_fine.py (lane pump): the pair as a reader near the upper end of its pump range, where its wave grows slowly and it averages its own noise longer.
Edge 3 ps.  Per supply level and pump: noise as a current (linear method, read when a 54-uA seed has reached 100 mV), the time to 100 mV for seeds of one count (80.4 and 54.2 uA),
the level 12 ps later, what is left 25 ps after a seed of 14 ps has gone ('holds'), the net growth rate of a small wave, the DC power while on.
written: u3_fine.json, printed: u3_fine.out"""
import json
import math
import os
import time

import numpy as np

import pairfast as pf
import pumplib as pl

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
rows = []


def trace(c, S, T, env=None, noise=0.0, dt=0.005):
    """level per carrier period for noise-free seeds S (mA, complex)"""
    S = np.asarray(S, complex)
    P = pf.Pair(len(S), dt=dt, noise=noise)
    per = int(round(1 / pf.FD / dt))
    acc = np.zeros(len(S), complex)
    t_, a_, i_ = [], [], []
    ii = 0.0
    for k in range(int(T / dt)):
        tm = (k + 0.5) * dt
        e = 1.0 if env is None else env(tm)
        v = pl.supply(c, tm)
        P.step(v, (S.real * math.cos(pf.W * tm) - S.imag * math.sin(pf.W * tm)) * e)
        t = (k + 1) * dt
        acc += P.odd() * np.exp(-1j * pf.W * t)
        ii += (v - P.U[:, 0]) / P.c["Rb"] * v
        if (k + 1) % per == 0:
            t_.append(t)
            a_.append(acc * 2 / per)
            i_.append(ii / per)
            acc = np.zeros(len(S), complex)
            ii = 0.0
    return np.array(t_), np.array(a_), np.array(i_)


print("  V    pump | sigma, uA (m 1) | F of one count, m 1: 0.85 / 0.40 | 100 mV after (80.4 / 54.2 uA) | level 12 ps later | left 25 ps after the seed | growth per ps | mW while on")
for V in (0.88, 0.91, 0.94, 0.97):
    for p in (0.25, 0.30, 0.35, 0.38, 0.40, 0.42, 0.44, 0.46, 0.48, 0.50):
        c = pl.case(V=V, p=p, E=3.0, tc=4.5)
        u = np.exp(1j * math.radians(-174.5))
        t, a, pw = trace(c, np.array([80.4, 54.2, 1e-4, 0.0]) * 1e-3 * u, 45.0)
        lv = np.abs(a)
        hit = [next((x for x, y in zip(t, lv[:, k]) if y > 0.1), None) for k in (0, 1)]
        # growth of a tiny wave between 12 and 25 ps (difference from the run without a seed)
        d = np.abs(a[:, 2] - a[:, 3])
        g = np.polyfit(t[(t > 14) & (t < 26)], np.log(d[(t > 14) & (t < 26)]), 1)[0]
        q = dict(V=V, p=p, growth_per_ps=float(g), t100=[None if h is None else h - 3.0 for h in hit], power_on_mW=float(pw[-1, 0]))
        th, ah, _ = trace(c, np.array([54.2, -54.2]) * 1e-3 * u, 45.0, env=lambda x: 1.0 if x < 17.0 else 0.0)
        q["left_mV"] = float(np.abs(ah[-1]).mean() * 1e3)
        if hit[1] is not None:
            q["later_mV"] = float(np.interp(hit[1] + 12, t, lv[:, 1]) * 1e3)
            c["tr"] = hit[1]
            r = pl.linear(c, B=3000, eps=1e-6, seed=int(1000 * V + 1000 * p))
            q.update(r)
            q["F"] = [80.38 / r["sigma_uA"], 54.21 / r["sigma_uA"]]
            print(" %.2f  %.2f |  %5.2f | %5.2f / %5.2f | %5.1f / %5.1f ps | %4.0f mV | %4.0f mV | %+.3f | %.2f   phase %.1f ; %.0f s" % (V, p, r["sigma_uA"], q["F"][0], q["F"][1], q["t100"][0], q["t100"][1], q["later_mV"], q["left_mV"], g, q["power_on_mW"], r["phi0_deg"], time.time() - T0), flush=True)
        else:
            print(" %.2f  %.2f |  never 100 mV with 54 uA (largest %.0f mV) ; left %.0f mV ; growth %+.3f per ps ; %.2f mW" % (V, p, lv[:, 1].max() * 1e3, q["left_mV"], g, q["power_on_mW"]), flush=True)
        rows.append(q)
    json.dump(dict(what=__doc__.split("\n")[0], rows=rows), open(os.path.join(HERE, "u3_fine.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
