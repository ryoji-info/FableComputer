# -*- coding: utf-8 -*-
"""The single pumped cell of Part V (2/2/2, continuous pump, no input) in the second code, with a chosen source end.
usage: cell_second.py <form> <what> <nc> [w<width>]      w<width>: the switch between the two cases fades over this range of fluid speed (forms.py)
  what = onset    growth rates at several pump depths from a seed of 1e-6 (linear), 320 time units
         onset2   the same from a seed of 0.002, the method of va_cw.py (va/cfg_vacw_D_onset_single_RM240.json)
         single   the stored single-layer job cfg_vacw_D_onset_single_RM240.json, for the comparison with its stored result
         states   the state that the cell reaches in 220 carrier periods from a seed of 0.002 at several depths, at 0.1560 also from -0.002 (same state)
         pair     the two states of one cell: continuous pump, and one input bit of +0.0197 or -0.0197 (the '1' of Part V) in the first slot, 220 periods
Result: second/<form>[_w<width>]/cell_<what>_RM<nc>.json
The results go to the folder named by the environment variable SE_RESULTS; without it to out/ beside this script, where the stored results are, and a job
whose result is there is not run again."""
import json
import math
import os
import sys
import time
import numpy as np
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 4 or sys.argv[2] not in ("onset", "onset2", "single", "states", "pair"):
    sys.exit(__doc__)
form, what, nc = sys.argv[1], sys.argv[2], int(sys.argv[3])
VA = os.path.join(os.path.dirname(HERE), "va")
width = ([float(a[1:]) for a in sys.argv[4:] if a.startswith("w")] + [0.0])[0]
OUT = os.path.join(os.environ.get("SE_RESULTS") or os.path.join(HERE, "out"), "second", form + ("_w%g" % width if width else ""))
fn = os.path.join(OUT, "cell_%s_RM%d.json" % (what, nc))
if os.path.exists(fn):
    print("skip, done:", fn); sys.exit(0)
os.makedirs(OUT, exist_ok=True)
torch.set_num_threads(1)
sys.path.insert(0, HERE); sys.path.insert(0, VA)
import va_h_core as VH
import forms
import va_cell
from va_run import ck_run
per = 1.0 / VH.F0
t0 = time.time()
mk = lambda p, init, sp: dict(spec=sp, J=0.0, tau=VH.TAU, p=p, follow=1.0, vis=(VH.NU0_353, VH.TEE_353), init=init, sig=None, gate=None, noise=None)
res = dict(code="second", form=form, width=width, what=what, nc=nc, rows=[])
if what in ("onset", "onset2", "single"):
    forms.second(VH, form, width=width)
    if what == "single":
        cfg = json.load(open(os.path.join(VA, "cfg_vacw_D_onset_single_RM240.json")))
        ps = [r["p"] for r in cfg["rows"]]; init = 0.002; sp = va_cell.spec_single(pedge=10.0); T = cfg["T"]
    else:
        ps = [0.12, 0.13, 0.135, 0.14, 0.145, 0.15, 0.155, 0.16] if what == "onset" else [round(0.1250 + 0.0025 * i, 4) for i in range(15)]
        init = 1e-6 if what == "onset" else 0.002; sp = va_cell.spec(pedge=10.0); T = 320.0
    eng = VH.PEngine([mk(p, init, sp) for p in ps], "RM", nc, "cpu", torch.float64, sample=0.04)
    r = ck_run(eng, T, late_from=T - 20 * per)
    for i, p in enumerate(ps):
        t, y = r["t"][i], r["dh"][i]
        Z = VH.fitZ(t, y, t[-1] + 1e-9 - 20 * per, t[-1] + 1e-9, 4)[0]
        res["rows"].append(dict(p=p, init=init, level=float(abs(Z)), phase=float(math.degrees(np.angle(Z))), umax_run=float(r["umax"][i]), bad=bool(r["bad"][i]),
                                g_early=VH.growth(t, y, 60.0, 200.0, 2), g_mid=VH.growth(t, y, 120.0, 260.0, 2), g_late=VH.growth(t, y, 200.0, T - 5, 2)))
    key = "g_mid" if what == "onset" else "g_late"
    g = np.array([x[key] for x in res["rows"]]); p = np.array(ps)
    i = np.where((g[:-1] < 0) & (g[1:] >= 0))[0]
    i = [j for j in i if p[j] > 0.1]
    res["rate_used"] = key
    res["onset"] = float(p[i[0]] - g[i[0]] * (p[i[0] + 1] - p[i[0]]) / (g[i[0] + 1] - g[i[0]])) if len(i) else None
    res.update(n=eng.n, m=int(eng.m[0]), nsteps=int(r["nsteps"]))
    print(form, what, "RM%d" % nc, "m", int(eng.m[0]), "onset", res["onset"], "rates (%s)" % key, dict(zip(p.tolist(), np.round(g, 5).tolist())))
elif what in ("states", "pair"):
    e0 = VH.PEngine([mk(0.1, 0.0, va_cell.spec(pedge=10.0))], "RM", nc, "cpu", torch.float64)
    m = int(e0.m[0])
    obs = max(1, m // 75)
    forms.second(VH, form, observe=obs, width=width)
    runs = [(0.1407, 0.002), (0.1445, 0.002), (0.1481, 0.002), (0.152, 0.002), (0.156, 0.002), (0.156, -0.002), (0.1635, 0.002), (0.1783, 0.002)]
    if what == "pair":
        runs = [(p, b * 0.0197) for p in (0.1407, 0.1481, 0.156, 0.1635) for b in (1, -1)]      # second entry: the input bit, not a seed
    nper = 220
    sp = va_cell.spec(pedge=10.0)
    rows = [mk(p, s if what == "states" else 0.0, sp) for p, s in runs]
    if what == "pair":
        for r, (p, s) in zip(rows, runs):
            r["sig"] = dict(kind="bits", amp=0.0197, ph=75.6, bits=[1 if s > 0 else -1], slot=58.58, duty=0.8, edge=4.0, off=0.0)
    eng = VH.PEngine(rows, "RM", nc, "cpu", torch.float64, sample=0.04)
    r = ck_run(eng, nper * per, late_from=(nper - 20) * per)
    n = np.array([s[0] for s in forms.seen]); us = np.array([s[1] for s in forms.seen]); Ps = np.array([s[2] for s in forms.seen])
    last = (n >= (nper - 1) * 2 * m) & (n < nper * 2 * m)
    for i, (p, s) in enumerate(runs):
        t, y = r["t"][i], r["dh"][i]
        fit = lambda a, b: VH.fitZ(t, y, a, b, 4)[0]
        Z = fit((nper - 1) * per, nper * per); Zb = fit((nper - 21) * per, (nper - 20) * per)
        res["rows"].append(dict(p=p, seed=s, Zabs=float(abs(Z)), phase_deg=float(math.degrees(np.angle(Z))), Zabs_20per_earlier=float(abs(Zb)), umax_whole_run=float(r["umax"][i]), dead=bool(r["bad"][i]),
                                Zabs_per_period=[float(abs(fit(k * per, (k + 1) * per))) for k in range(nper)],
                                source_out_share=float(np.mean(us[last, i] < 0)), source_u_min=float(us[last, i].min()), source_u_max=float(us[last, i].max()),
                                source_P_min=float(Ps[last, i].min()), source_P_max=float(Ps[last, i].max()),
                                source_u_last_period=[float(x) for x in us[last, i]], source_P_last_period=[float(x) for x in Ps[last, i]]))
        x = res["rows"][-1]
        print("%s RM%d p %.4f start %+.4f |Z| %.5f (20 periods earlier %.5f) phase %.2f umax %.4f | source: out %.0f %% of the last period, u %.3f to %.3f, P %.4f to %.4f" % (
            form, nc, p, s, x["Zabs"], x["Zabs_20per_earlier"], x["phase_deg"], x["umax_whole_run"], 100 * x["source_out_share"], x["source_u_min"], x["source_u_max"], x["source_P_min"], x["source_P_max"]))
    res.update(n=eng.n, m=m, nsteps=int(r["nsteps"]))
res["seconds"] = time.time() - t0
json.dump(res, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
print("saved", fn, "%.0f s" % res["seconds"])
