# -*- coding: utf-8 -*-
"""VA: copy of study/vb/vb_cw.py (VA imports; cfg key "cell": "single" = package D single-layer cell; per-row edge_nm option removed). VB: single cells (continuous or gated pump) on H's engine. usage: vb_cw.py cfg.json
cfg: tag, sch, nc, T, dtx (optional), rows: [dict(label, p, vis (bool), init, sig, gate, noise, follow)]
Output study/vb/vb_cw_<tag>.json: per row a track of the drain-density carrier phasor (windows of 2 carrier periods),
the level and phase on the last 20 carrier periods, growth rates, the largest |u| from t = 0 and per window."""
import sys, os, json, math, time
import numpy as np
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
torch.set_num_threads(1)
import va_h_core as hc
from va_h_core import PEngine, fitZ, growth, env_series, F0, TAU, NU0_353, TEE_353, UCEIL
import va_cell
from va_run import ck_run, log, save_json
cfg = json.load(open(sys.argv[1]))
OUT = os.path.join(HERE, "va_cw_%s.json" % cfg["tag"])
if os.path.exists(OUT) and not os.environ.get("VA_TIME"):
    print("SKIP (done)", OUT); sys.exit(0)
if cfg.get("dtx"):
    _d0 = hc.dt_of; hc.dt_of = lambda *a, **k: _d0(*a, **k) * cfg["dtx"]
sp0 = (va_cell.spec_single if cfg.get("cell") == "single" else va_cell.spec)(pedge=cfg.get("pedge", 10.0))
rows = []
for r in cfg["rows"]:
    # "edge_nm" per row (default: sharp K steps): only used by the method check of the unpumped RM480 cell
    sp = sp0
    rows.append(dict(spec=sp, J=0.0, tau=TAU, p=r.get("p", 0.0), follow=r.get("follow", 1.0),
                     vis=(NU0_353, TEE_353) if r.get("vis", True) else None, init=r.get("init", 0.0),
                     sig=r.get("sig"), gate=r.get("gate"), noise=r.get("noise")))
eng = PEngine(rows, cfg.get("sch", "RM"), cfg.get("nc", 240), "cpu", torch.float64, sample=0.04)
T = cfg["T"]
log(cfg["tag"], "rows", len(rows), "n", eng.n, "m (steps per pump period)", int(eng.m[0]), "dt", float(eng.dt64[0]))
if os.environ.get("VA_TIME"):
    print("TIMING", ck_run(eng, T, time_only=1000)); sys.exit(0)
t0 = time.time()
res = ck_run(eng, T, ckpt=OUT + ".ckpt", late_from=T - 20 / F0)
per = 1.0 / F0
out = dict(cfg=cfg, n=eng.n, m=int(eng.m[0]), dt=float(eng.dt64[0]), nsteps=res["nsteps"], seconds=time.time() - t0, rows=[])
for i, r in enumerate(cfg["rows"]):
    t = res["t"][i]; y = res["dh"][i]; um = res["um"][i]
    o = dict(r)
    Z, dc, _ = fitZ(t, y, t[-1] + 1e-9 - 20 * per, t[-1] + 1e-9, 4)
    o.update(level=abs(Z), phase=math.degrees(np.angle(Z)), Z=[Z.real, Z.imag], umax_run=float(res["umax"][i]),
             umax_late=float(res["umax_late"][i]), bad=bool(res["bad"][i]), hu2=float(res["hu2"][i]),
             g_early=growth(t, y, 60.0, 200.0, 2), g_mid=growth(t, y, 120.0, 260.0, 2), g_late=growth(t, y, 200.0, T - 5, 2))
    k = np.where(um > UCEIL)[0]
    o["t_first_ceil"] = float(t[k[0]]) if len(k) else None
    tr = []
    W = 2 * per; ta = 0.0
    while ta + W <= t[-1] + 1e-9:
        z = fitZ(t, y, ta, ta + W, 2)[0]
        msk = (t >= ta) & (t < ta + W)
        tr.append([round(ta + 0.5 * W, 3), float(abs(z)), float(np.degrees(np.angle(z))), float(um[msk].max())])
        ta += W
    o["track"] = tr
    if r.get("noise"):
        tc, a = env_series(t, y, 1)
        msk = tc > 0.3 * T
        o["rms_env"] = float(np.sqrt(np.mean(a[msk] ** 2)))
        mm = t > 0.3 * T
        o["rms_dh"] = float(np.sqrt(np.mean((y[mm] - y[mm].mean()) ** 2)))
    out["rows"].append(o)
save_json(OUT, out)
log("saved", OUT, "%.0f s" % (time.time() - t0))
print("JOB DONE")
