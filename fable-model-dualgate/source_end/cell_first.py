# -*- coding: utf-8 -*-
"""The single pumped cell of Part V (2/2/2, continuous pump, no input) in the first code, with a chosen source end.
usage: cell_first.py <form> <what> <N> <npp> [memory] [w<width>]
  what = onset    growth rate of a seed of 1e-6 at several pump depths (Part V's method: ha3_job.py on159, ha3_cal.py)
         onset2   the same measured as in the second code (cell_second.py onset2): sudden pump start, seed 0.002, growth between t = 200 and 315, so at
                  wave sizes of about 0.01 to 0.1 instead of 1e-6
         states   the state that the cell reaches in 220 carrier periods from a seed of 0.002 at several depths, at 0.1560 also from -0.002 (both signs reach the
                  same state; Part V's stored states: ha/cal/*.json, A3)
         pair     the two states of one cell: continuous pump, and one input bit of +0.0197 or -0.0197 (the '1' of Part V) in the first slot, 220 periods
         axis     small-signal gain against the input phase and the unpumped answer, gated cell (ha3_job.py ax99), for the read of the axis
  memory          the stress of the source node decays by itself when the flow turns inward (forms.py), instead of being set to zero
  w<width>        the switch between the two cases fades over this range of fluid speed, for example w0.01 (forms.py), instead of being sharp
Result: first/<form>[_memory][_w<width>]/cell_<what>_MC<N>.json
The results go to the folder named by the environment variable SE_RESULTS; without it to out/ beside this script, where the stored results are, and a job
whose result is there is not run again."""
import json
import math
import os
import sys
import time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 5 or sys.argv[2] not in ("onset", "onset2", "states", "pair", "axis"):
    sys.exit(__doc__)
form, what, N, npp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
mem = "memory" in sys.argv[5:]
width = ([float(a[1:]) for a in sys.argv[5:] if a.startswith("w")] + [0.0])[0]
OUT = os.path.join(os.environ.get("SE_RESULTS") or os.path.join(HERE, "out"), "first", form + ("_memory" if mem else "") + ("_w%g" % width if width else ""))
fn = os.path.join(OUT, "cell_%s_MC%d.json" % (what, N))
if os.path.exists(fn):
    print("skip, done:", fn); sys.exit(0)
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "ha"))
import ha_fa_core as F
import forms
E = F.E
TC = E.TC
t0 = time.time()
res = dict(code="first", form=form, stress_at_turn="memory" if mem else "reset", width=width, what=what, N=N, npp=npp, rows=[])
if what == "onset":
    forms.first(E, form, "memory" if mem else "reset", width=width)
    ps = (0.12, 0.13, 0.135, 0.14, 0.145, 0.15, 0.155, 0.16)
    cfgs = [dict(cell="s2_2_2", p=p, nslots=1, cw=True, ramp=40.0, tcw=70 * TC, seed=1e-6, kind="onset") for p in ps]
    for r in F.run(N, npp, cfgs, "onset", ckpt=None, maxwall=1e9):
        Z = np.array(r["Zabs_per_period"]); k = np.arange(len(Z)); m = (k >= 20) & (Z > 1e-12) & (Z < 2e-3)
        rate = float(np.polyfit(k[m] * TC, np.log(Z[m]), 1)[0]) if m.sum() >= 8 else float("nan")
        res["rows"].append(dict(p=r["p"], rate=rate, umax=r["umax"], dead=r["dead"], Zabs_per_period=r["Zabs_per_period"]))
    p = np.array([r["p"] for r in res["rows"]]); g = np.array([r["rate"] for r in res["rows"]])
    i = np.where((g[:-1] < 0) & (g[1:] >= 0))[0]
    res["onset"] = float(p[i[0]] - g[i[0]] * (p[i[0] + 1] - p[i[0]]) / (g[i[0] + 1] - g[i[0]])) if len(i) else None
    a, b = g[p == 0.13][0], g[p == 0.15][0]
    res["onset_from_0.13_0.15"] = float(0.13 - a * 0.02 / (b - a))
    print(form, what, "MC%d" % N, "onset", res["onset"], "from 0.13/0.15:", res["onset_from_0.13_0.15"], "rates", dict(zip(p.tolist(), np.round(g, 5).tolist())))
elif what == "onset2":
    forms.first(E, form, "memory" if mem else "reset", width=width)
    ps = [round(0.1250 + 0.0025 * i, 4) for i in range(15)]
    cfgs = [dict(cell="s2_2_2", p=p, nslots=1, cw=True, ramp=0.0, tcw=79.2 * TC, seed=0.002, kind="onset2") for p in ps]
    for r in F.run(N, npp, cfgs, "onset2", ckpt=None, maxwall=1e9):
        Z = np.array(r["Zabs_per_period"]); t = (np.arange(len(Z)) + 0.5) * TC; m = (t >= 200) & (t <= 315)
        res["rows"].append(dict(p=r["p"], rate=float(np.polyfit(t[m], np.log(Z[m]), 1)[0]), umax=r["umax"], dead=r["dead"], Zabs_per_period=r["Zabs_per_period"]))
    p = np.array([r["p"] for r in res["rows"]]); g = np.array([r["rate"] for r in res["rows"]])
    i = np.where((g[:-1] < 0) & (g[1:] >= 0))[0]
    res["onset"] = float(p[i[0]] - g[i[0]] * (p[i[0] + 1] - p[i[0]]) / (g[i[0] + 1] - g[i[0]])) if len(i) else None
    print(form, what, "MC%d" % N, "onset", res["onset"], "rates", dict(zip(p.tolist(), np.round(g, 5).tolist())))
elif what in ("states", "pair"):
    obs = max(1, npp // 75)                                    # 150 looks per carrier period
    forms.first(E, form, "memory" if mem else "reset", observe=obs, width=width)
    runs = [(0.1407, 0.002), (0.1445, 0.002), (0.1481, 0.002), (0.152, 0.002), (0.156, 0.002), (0.156, -0.002), (0.1635, 0.002), (0.1783, 0.002)]
    if what == "pair":
        runs = [(p, b * 0.0197) for p in (0.1407, 0.1481, 0.156, 0.1635) for b in (1, -1)]      # second entry: the input bit, not a seed
    nper = 220
    axis = json.load(open(os.path.join(os.path.dirname(HERE), "ha", "cal", "v3_%s_s2_2_2_visc_odd.json" % {99: "MC99_750", 159: "MC159_1200"}.get(N, "MC159_1200"))))["axis"]["psi_max_deg"]
    sim = F.FSim("MC", N, npp, ["s2_2_2"] * len(runs), C=1, p=[r[0] for r in runs], follow=1.0, gain=0.0, gated=True, nslots=1,
                 seed=[r[1] if what == "states" else 0.0 for r in runs], visc=True, pi_bc="odd", nu0=E.NU0, tau_ee=E.TAU_EE, dec=max(1, npp // 150))
    sim.set_cfg([dict(cell="s2_2_2", p=r[0], nslots=1, cw=True, ramp=0.0, tcw=nper * TC, **(dict(amps=[r[1]], axis_deg=axis) if what == "pair" else {})) for r in runs])
    sim.run(nper * 2 * npp)
    t, y = sim.series(); um = sim.umax_np()
    ns = (2 * npp) // sim.dec
    e = np.exp(-1j * E.W0 * t)
    n = np.array([s[0] for s in forms.seen]); us = np.array([s[1] for s in forms.seen])[:, :, 0]; Ps = np.array([s[2] for s in forms.seen])[:, :, 0]
    last = n >= (nper - 1) * 2 * npp
    for b, (p, seed) in enumerate(runs):
        Z = np.array([2j * np.sum(e[k * ns:(k + 1) * ns] * y[k * ns:(k + 1) * ns, b, 0]) / ns for k in range(nper)])
        res["rows"].append(dict(p=p, seed=seed, Zabs=float(abs(Z[-1])), phase_deg=float(np.degrees(np.angle(Z[-1]))), Zabs_20per_earlier=float(abs(Z[-21])),
                                umax_whole_run=float(um[b, 0]), dead=bool(sim.dead[b]), Zabs_per_period=[float(x) for x in np.abs(Z)],
                                source_out_share=float(np.mean(us[last, b] < 0)), source_u_min=float(us[last, b].min()), source_u_max=float(us[last, b].max()),
                                source_P_min=float(Ps[last, b].min()), source_P_max=float(Ps[last, b].max()),
                                source_u_last_period=[float(x) for x in us[last, b]], source_P_last_period=[float(x) for x in Ps[last, b]]))
        r = res["rows"][-1]
        print("%s MC%d p %.4f start %+.4f |Z| %.5f (20 periods earlier %.5f) phase %.2f umax %.4f | source: out %.0f %% of the last period, u %.3f to %.3f, P %.4f to %.4f" % (
            form, N, p, seed, r["Zabs"], r["Zabs_20per_earlier"], r["phase_deg"], r["umax_whole_run"], 100 * r["source_out_share"], r["source_u_min"], r["source_u_max"], r["source_P_min"], r["source_P_max"]))
elif what == "axis":
    forms.first(E, form, "memory" if mem else "reset", width=width)
    cfgs = [dict(cell="s2_2_2", p=0.1337, nslots=4, amps=[3e-4, -3e-4, 3e-4, -3e-4], axis_deg=15.0 * k_, kind="axis") for k_ in range(12)]
    cfgs.append(dict(cell="s2_2_2", p=0.0, nslots=4, amps=[1e-3, -1e-3, 1e-3, -1e-3], axis_deg=0.0, kind="passive"))
    rr = F.run(N, npp, cfgs, "axis", ckpt=None, maxwall=1e9)
    ax = rr[:12]
    psi = np.radians([r["axis_deg"] for r in ax]); g = np.array([np.mean(np.abs(F.Zof(r)[1:])) / 3e-4 for r in ax])
    c = np.linalg.lstsq(np.c_[np.ones_like(psi), np.cos(2 * psi), np.sin(2 * psi)], g ** 2, rcond=None)[0]
    res.update(axis_deg=float(math.degrees(0.5 * math.atan2(c[2], c[1])) % 180), gmax=float(g.max()), gmin=float(g.min()),
               passive=float(np.mean(np.abs(F.Zof(rr[12])[1:])) / 1e-3), rows=rr)
    print(form, what, "MC%d" % N, "axis %.2f deg, gain %.2f to %.2f, unpumped answer %.4f" % (res["axis_deg"], res["gmin"], res["gmax"], res["passive"]))
res["seconds"] = time.time() - t0
json.dump(res, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
print("saved", fn, "%.0f s" % res["seconds"])
