# -*- coding: utf-8 -*-
"""t_pairfast.py (lane pump): pairfast.py (my integrator) against Part IV's released model (p4_fdtd3.PairFabric) on Part IV's own case.
1. constant supply 0.94 V, pump 25 %, twelve starting phases, seed 0.05 mA for 6 ps: levels, phases, currents (Part IV: 193 mV, 10.49 mA, six and six).
2. a clocked pair (edges 3 ps, slot 14.5 ps, seed 0.4 mA): level against time in both programs; half and quarter steps of mine.
3. own oscillation range without a pump, by the method of r1_pair.
4. speed of both programs.
written: t_pairfast.json, printed: t_pairfast.out"""
import json
import math
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

import p4_cellbase as cellbase
import p4_fdtd3 as fdtd3
import p4_rtdiv as rtdiv
import pairfast as pf

HERE = os.path.dirname(os.path.abspath(__file__))
IV = rtdiv.variant(*cellbase.IV)
out = {}
W = pf.W


def demod(sig, t, w=W):
    return 2 * np.mean(sig * np.exp(-1j * w * t)[:, None], 0)


def run_mine(B, T, vfun, sfun, dt=0.005, rec=1, **kw):
    p = pf.Pair(B, dt=dt, **kw)
    n = int(round(T / dt))
    sig = np.zeros((n // rec, B))
    isup = 0.0
    for k in range(n):
        tm = (k + 0.5) * dt
        v = vfun(tm)
        p.step(v, sfun(tm) if sfun else None)
        if (k + 1) % rec == 0:
            sig[(k + 1) // rec - 1] = p.odd()
    return p, (np.arange(n // rec) + 1) * rec * dt, sig


def run_p4(B, T, vfun, sfun, dt=0.0025, **kw):
    fab = fdtd3.PairFabric(B, 1, N=4, dt=dt, iv=IV, **cellbase.CELL_F, **kw)
    n = int(round(T / dt))
    sig = np.zeros((n, B))
    half = np.array([1.0, -1.0]).reshape(1, 1, 2)
    for k in range(n):
        t = (k + 1) * dt
        fab.step(np.full((B, 1), vfun(t)), (np.asarray(sfun(t)).reshape(-1, 1, 1) * half) if sfun else 0.0)
        sig[k] = fab.odd_B()[:, 0]
    return fab, (np.arange(n) + 1) * dt, sig


# ---- 1
ph0 = np.arange(12) * 2 * math.pi / 12
v1 = lambda t: 0.94 * 0.5 * (1 - math.cos(math.pi * min(t / 3.0, 1.0))) * (1 + 0.25 * math.cos(2 * W * t + math.pi))
s1 = lambda t: 0.05 * np.cos(W * t + ph0) * (1.0 if t < 6.0 else 0.0)
res = {}
for nm, f, kw in (("mine dt 5 fs", run_mine, dict(dt=0.005)), ("mine dt 2.5 fs", run_mine, dict(dt=0.0025)), ("Part IV", run_p4, {})):
    t0 = time.time()
    p, t, sig = f(12, 60.0, v1, s1, **kw)
    sel = t > 50.0
    z = demod(sig[sel][: int(9.2937 / (t[1] - t[0]))], t[sel][: int(9.2937 / (t[1] - t[0]))])          # ten carrier periods
    ang = np.degrees(np.angle(z))
    k = np.round((ang - ang[0]) / 180) % 2
    res[nm] = dict(level_mV=float(np.abs(z).mean() * 1e3), spread_mV=float(np.ptp(np.abs(z)) * 1e3), axis_deg=float(np.degrees(np.angle(z[0] ** 2)) / 2), on_two_phases=[int((k == 0).sum()), int((k == 1).sum())], seconds=time.time() - t0)
    print("1. %-14s level %.2f mV, axis %.2f deg, %s of twelve on the two phases ; %.1f s" % (nm, res[nm]["level_mV"], res[nm]["axis_deg"], res[nm]["on_two_phases"], res[nm]["seconds"]), flush=True)
out["constant_supply"] = res

# ---- 2 clocked, seed 0.4 mA
v2 = lambda t: 0.94 * pf.window(t, 3.0, 3.0 + 0.75 * 14.5, 3.0) * (1 + 0.25 * math.cos(2 * W * t + 0.25 * math.pi))
s2 = lambda t: 0.4 * np.cos(W * t + np.array([0.0, math.pi]))
tr = {}
for nm, f, kw in (("mine dt 5 fs", run_mine, dict(dt=0.005)), ("mine dt 2.5 fs", run_mine, dict(dt=0.0025)), ("mine dt 1.25 fs", run_mine, dict(dt=0.00125)), ("Part IV", run_p4, {}), ("Part IV, half step", run_p4, dict(dt=0.00125))):
    p, t, sig = f(2, 20.0, v2, s2, **kw)
    per = 1 / pf.FD
    lv = []
    for c in np.arange(1.0, 19.0, 1.0):
        q = (t > c - per / 2) & (t <= c + per / 2)
        a = np.stack([np.ones(q.sum()), t[q] - c, np.cos(W * t[q]), np.sin(W * t[q])], 1)
        co = np.linalg.lstsq(a, sig[q][:, 0], rcond=None)[0]
        lv.append(co[2] - 1j * co[3])
    tr[nm] = np.array(lv)
ref = tr["Part IV"]
print("2. level (mV) every 1 ps, Part IV: " + " ".join("%.0f" % (abs(v) * 1e3) for v in ref))
out["clocked"] = dict(time_ps=list(np.arange(1.0, 19.0)), level_mV={k: [float(abs(x) * 1e3) for x in v] for k, v in tr.items()}, phase_deg={k: [float(np.degrees(np.angle(x))) for x in v] for k, v in tr.items()})
for nm, v in tr.items():
    d = np.abs(v - ref)
    print("   %-20s largest difference of the phasor from Part IV's program %.2f mV ; at the flat top (8 to 12 ps) %.2f mV of %.0f mV" % (nm, d.max() * 1e3, d[7:12].max() * 1e3, abs(ref[9]) * 1e3), flush=True)
    out["clocked"].setdefault("largest_difference_mV", {})[nm] = [float(d.max() * 1e3), float(d[7:12].max() * 1e3)]

# ---- 3 own oscillation range
Vs = np.linspace(0.95, 1.17, 23)
p = pf.Pair(len(Vs), dt=0.005)
sg = []
for k in range(int(70 / 0.005)):
    t = (k + 0.5) * 0.005
    p.step(Vs * 0.5 * (1 - math.cos(math.pi * min(t / 3.0, 1.0))), 0.005 * math.exp(-((t - 2.0) / 0.5) ** 2) * math.cos(pf.W0 * 1.075 * t) if hasattr(pf, "W0") else 0.005 * math.exp(-((t - 2.0) / 0.5) ** 2) * math.cos(2 * math.pi * 1.075 * t))
    if t > 45:
        sg.append(p.odd().copy())
sg = np.array(sg)
amp = 0.5 * (sg.max(0) - sg.min(0)) * 1e3
osc = Vs[amp > 5.0]
print("3. oscillates by itself from %.2f to %.2f V (Part IV: 0.97 to 1.14 V) ; at 1.06 V %.1f mV (Part IV 283.2 mV)" % (osc[0], osc[-1], amp[np.argmin(abs(Vs - 1.06))]))
out["own_range_V"] = [float(osc[0]), float(osc[-1])]
out["swing_at_1.06_mV"] = float(amp[np.argmin(abs(Vs - 1.06))])

# ---- 4 speed with noise
for nm, B in (("mine", 4000), ("Part IV", 1000)):
    t0 = time.time()
    if nm == "mine":
        p = pf.Pair(B, noise=1.0, seed=3)
        for k in range(400):
            p.step(0.9, 0.0)
        ms = (time.time() - t0) / 400 * 1e3
        print("4. mine: %.2f ms per step of 5 fs for %d runs: %.1f s per slot of 14.5 ps" % (ms, B, ms * 2.9))
    else:
        fab = fdtd3.PairFabric(B, 1, N=4, dt=0.0025, iv=IV, **cellbase.CELL_F)
        fab.enable_noise(T=353.0, fano=1.0, scale=1.0, seed=3)
        for k in range(200):
            fab.step(np.full((B, 1), 0.9), 0.0)
        ms = (time.time() - t0) / 200 * 1e3
        print("   Part IV's: %.2f ms per step of 2.5 fs for %d runs: %.1f s per slot of 14.5 ps" % (ms, B, ms * 5.8))
    out.setdefault("ms_per_step", {})[nm] = [B, ms]
json.dump(out, open(os.path.join(HERE, "t_pairfast.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
