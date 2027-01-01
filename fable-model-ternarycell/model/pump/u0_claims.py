# -*- coding: utf-8 -*-
"""u0_claims.py (lane pump, U0): the numbered claims of the cloud record RTD_PAIR_RECORD.md (Sections 1 to 3) that Part IV's released circuit lets one test, each run with a driver of my own.
Main engine here: Part IV's released integrator (p4_fdtd3.PairFabric) for the central claims, my own integrator (pairfast) for all of them.
Two seeds in time: 'lasting' (constant from t = 0) and 'burst' (Part VII's clock window of 11.6 ps with 1.48-ps edges, followed by an arm that needs 1.7 ps to build up its wave: my own stand-in for the arm's read, inferred).
A 'wrong' run: the sign of the pair's wave at the read is not that of its seed.  Seeds are the strip's current in uA; half of the runs have each sign.
written: u0_claims.json, printed: u0_claims.out"""
import json
import math
import os
import sys
import time

import numpy as np

import p4_rtdiv as rtdiv
import p4_cellbase as cellbase
import pairfast as pf
import pumplib as pl

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
out = dict(what=__doc__.split("\n")[0], rows=[])
rng = np.random.default_rng(1)

# the burst that reaches the pair: window of Part VII's clock, then the arm's own build-up time
_t = np.arange(0, 40, 0.01)
_w = np.array([pf.window(x, 0.74, 0.74 + 11.6, 1.48) for x in _t])
_e = np.zeros_like(_w)
for k in range(1, len(_t)):
    _e[k] = _e[k - 1] + (_w[k] - _e[k - 1]) * 0.01 / 1.7
burst = lambda t: float(np.interp(t, _t, _e))
ENV = dict(lasting=None, burst=burst)
PHI = {}


def phi(c, **cell):
    key = json.dumps([c["V"], c["p"], c["E"], c["tc"], c["th"], sorted(cell.items())])
    if key not in PHI:
        cc = dict(c)
        cc["env"] = None
        PHI[key] = pl.linear(cc, B=1500, eps=1e-4, **cell)
    return PHI[key]


def count(name, uA, n, engine="fast", env="burst", dphi=0.0, seed=1, dt=None, tr=None, shot=True, thermal=True, cell=None, phase_from=None, **ck):
    """phase_from: case whose best phase is used (the phase stays that of the standard case when one thing is changed)"""
    cell = cell or {}
    c = pl.case(env=ENV[env], **ck)
    c["tr"] = tr or c["tc"] + 9.0
    std = pl.case()
    ph = phi(std if phase_from is None else phase_from)["phi0_deg"]
    ax = pl.axis_of(c, ph, engine=engine, **cell)
    sg = np.where(np.arange(n) % 2 == 0, 1.0, -1.0)
    k = tot = 0
    lev = []
    for a in range(0, n, 8000):
        s = sg[a:a + 8000]
        z = pl.run(c, uA * 1e-3 * s * np.exp(1j * math.radians(ph + dphi)), noise=1.0, engine=engine, seed=seed + 1000 * (a // 8000 + 1), dt=dt, shot=shot, thermal=thermal, **cell)["z"][-1]
        d = np.where((z * np.conj(ax)).real > 0, 1.0, -1.0)
        k += int((d != s).sum())
        lev.append(np.abs(z))
    lev = np.concatenate(lev)
    sh, lo, hi = pl.wrong_share(k, n)
    f, f0, f1 = pl.F_of(k, n)
    r = dict(name=name, engine=engine, seed_in_time=env, uA=uA, m=c["m"], wrong=k, runs=n, share=sh, interval=[lo, hi], F=f, F_interval=[f0, f1], sigma_uA=(uA / f if 0 < f < 50 else None), median_level_mV=float(np.median(lev) * 1e3), lowest_level_mV=float(lev.min() * 1e3), axis_mV=float(abs(ax) * 1e3))
    out["rows"].append(r)
    print("%-52s %-4s %-7s m %.0f %5.1f uA: %5d of %6d wrong = %6.3f %% (%.3f to %.3f) ; F %.2f (%.2f to %.2f)%s ; level %.0f mV ; %.0f s" % (
        name, engine, env, c["m"], uA, k, n, 100 * sh, 100 * lo, 100 * hi, f, f0, f1, " sigma %.1f uA" % (uA / f) if 0 < f < 50 else "", np.median(lev) * 1e3, time.time() - T0), flush=True)
    json.dump(out, open(os.path.join(HERE, "u0_claims.json"), "w"), indent=1)
    return r


print("best phase of the seed for the standard case: %.2f deg ; linear method, lasting seed: sigma %.2f uA" % (phi(pl.case())["phi0_deg"], phi(pl.case())["sigma_uA"]))

# --- claim 1: level and power with 0.4 mA
for eng in ("p4", "fast"):
    c = pl.case(tc=3.0, toff=3.0 + 0.75 * 14.5, tr=12.0)
    ph = phi(pl.case())["phi0_deg"]
    r = pl.run(c, 0.4 * np.exp(1j * math.radians(ph)) * np.array([1, -1]), noise=0.0, engine=eng, marks=[8.0, 9.0, 10.0, 11.0, 12.0], power=False)
    cc = pl.case(tc=3.0, toff=3.0 + 0.75 * 14.5)
    e = pl.run(cc, 0.4 * np.exp(1j * math.radians(ph)) * np.array([1, -1]), noise=0.0, engine=eng, marks=[17.5], power=True)
    # steady state: power while on, from 9 to 12 ps
    e1 = pl.run(cc, 0.4 * np.exp(1j * math.radians(ph)) * np.array([1, -1]), noise=0.0, engine=eng, marks=[6.0], power=True)["energy_fJ"][0]
    e2 = pl.run(cc, 0.4 * np.exp(1j * math.radians(ph)) * np.array([1, -1]), noise=0.0, engine=eng, marks=[6.0 + 4 / pf.FD], power=True)["energy_fJ"][0]
    q = dict(engine=eng, level_mV=[float(abs(z[0]) * 1e3) for z in r["z"]], power_on_mW=float((e2 - e1) / (4 / pf.FD)), energy_per_slot_fJ=float(e["energy_fJ"][0]), mean_power_mW=float(e["energy_fJ"][0] / 14.5))
    out.setdefault("claim1", []).append(q)
    print("0.4 mA, %-4s: level %s mV at 8 to 12 ps ; %.2f mW while on ; %.1f fJ per slot of 14.5 ps on for 0.75 of it: %.2f mW on the mean" % (eng, " ".join("%.0f" % v for v in q["level_mV"]), q["power_on_mW"], q["energy_per_slot_fJ"], q["mean_power_mW"]), flush=True)
# with a small seed the pair on a held supply (record: 195 mV) and its power
for eng in ("p4", "fast"):
    cc = pl.case(tc=3.0)
    a = pl.run(cc, [0.0402 * np.exp(1j * math.radians(ph))], noise=0.0, engine=eng, marks=[20.0], power=True)
    b = pl.run(cc, [0.0402 * np.exp(1j * math.radians(ph))], noise=0.0, engine=eng, marks=[20.0 + 6 / pf.FD], power=True)
    q = dict(engine=eng, level_mV=float(abs(b["z"][-1][0]) * 1e3), power_on_mW=float((b["energy_fJ"][0] - a["energy_fJ"][0]) / (6 / pf.FD)))
    out.setdefault("claim1_small_seed", []).append(q)
    print("40 uA lasting, %-4s: %.0f mV, %.2f mW while on" % (eng, q["level_mV"], q["power_on_mW"]), flush=True)

# --- claims 2, 5: noise at one seed for the pair as Part IV has it ; both engines, both seeds in time
for env in ("burst", "lasting"):
    count("one arm, 0.85 ps margin", 40.2, 6000, "p4", env, seed=5)
    count("one arm, 0.85 ps margin", 40.2, 24000, "fast", env, seed=6)
    count("one arm, 0.40 ps margin", 27.1, 6000, "p4", env, seed=7)
    count("one arm, 0.40 ps margin", 27.1, 24000, "fast", env, seed=8)
for env in ("burst", "lasting"):
    count("pump 35 %", 27.1, 16000, "fast", env, seed=9, p=0.35, phase_from=pl.case(p=0.35))
    count("pump 35 %", 40.2, 16000, "fast", env, seed=10, p=0.35, phase_from=pl.case(p=0.35))
# --- claim 3: the law of the errors is a normal one
for uA in (10.0, 20.0, 30.0, 50.0):
    count("normal law", uA, 16000, "fast", "burst", seed=int(uA))
# --- claim 4: shot noise off, thermal noise off
count("shot noise off", 40.2, 8000, "fast", "burst", seed=31, shot=False)
count("shot noise off", 20.0, 8000, "fast", "burst", seed=32, shot=False)
count("thermal noise off", 40.2, 8000, "fast", "burst", seed=33, thermal=False)
# --- claim 7: the root of m
for m, uA in ((2.0, 40.2 / math.sqrt(2)), (4.0, 20.1), (5.0, 40.2 / math.sqrt(5))):
    count("root of m: the same F expected", uA, 24000 if m != 5 else 16000, "fast", "burst", seed=int(40 + m), m=m)
count("root of m, Part IV's integrator", 20.1, 6000, "p4", "burst", seed=47, m=4.0)
# --- claim 10: half the time step
count("half the time step", 40.2, 24000, "fast", "burst", seed=51, dt=0.0025)
count("half the time step, Part IV's integrator", 40.2, 6000, "p4", "burst", seed=52, dt=0.00125)
json.dump(out, open(os.path.join(HERE, "u0_claims.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"), "%.0f s" % (time.time() - T0))
