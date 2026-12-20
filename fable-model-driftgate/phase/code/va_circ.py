# -*- coding: utf-8 -*-
"""VA: circuit driver. Copy of study/vg/vg_circ.py (VG's netlist driver on package H's engine) with these changes:
 (1) imports VA's copies (va_h_core, va_cell, va_run); output study/va/va_circ_<tag>.json (or the cfg's "out" path);
     env VA_TIME instead of VG_TIME;
 (2) cfg key "cell": "222" (default, VG's cell) or "single" (package D's single-layer control, va_cell.spec_single);
 (3) a cell may have BOTH "bits" (its own clamp signal) and "ins" (links into its clamp), e.g. a write link back into
     a latch; links may come from any cell of the circuit, of any level (a write link from a higher level is allowed);
 (4) cell key "cw": true -> the cell's pump is CONTINUOUS (no window); its clamp bits are then applied under a slot
     window of their own (duty 0.8, raised-cosine edges 4 units, offset level * S / 3: the same window the cell would have
     if gated), so "bits": [a0, 0, 0, ...] sets the cell once in slot 0 and then never drives it;
 (5) cell key "p" overrides the circuit's depth for that cell (e.g. the latch at 0.1555);
 (6) a gated source may sit at a level > 0 (its bits are clocked by its own window: a constant line at level 1);
 (7) circuit key "noise" as VG (amplitude of the clamp band noise, at EVERY clamp, seed seed0 + 97 j per cell j).
With none of the new keys a cfg runs EXACTLY as in vg_circ.py (regression: item 1).
usage: va_circ.py cfg.json"""
import sys, os, json, math, time
import numpy as np
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
torch.set_num_threads(1)
import va_h_core as hc
from va_h_core import PEngine, fitZ, F0, TAU, NU0_353, TEE_353, UCEIL, UT_PS
import va_cell
from va_run import ck_run, log, save_json
cfg = json.load(open(sys.argv[1]))
OUT = cfg.get("out") or os.path.join(HERE, "va_circ_%s.json" % cfg["tag"])
if os.path.exists(OUT) and not os.environ.get("VA_TIME"):
    print("SKIP (done)", OUT); sys.exit(0)
S = 14.49 / UT_PS
sp = va_cell.spec_single(pedge=10.0) if cfg.get("cell", "222") == "single" else va_cell.spec(pedge=10.0)
sch = cfg.get("sch", "RM"); nc = cfg.get("nc", 240)
e0 = PEngine([dict(spec=sp, J=0.0, tau=TAU, p=0.1, follow=1.0, vis=(NU0_353, TEE_353))], sch, nc, "cpu", torch.float64)
m = int(e0.m[0])
stag = S / 3.0
nsl = cfg["nslots"]
rows, meta = [], []
maxlev = 0
for ci, C in enumerate(cfg["circuits"]):
    r0 = len(rows); idx = {c["name"]: r0 + j for j, c in enumerate(C["cells"])}
    for j, c in enumerate(C["cells"]):
        lev = c["level"]; maxlev = max(maxlev, lev)
        pc = c.get("p", C["p"])
        r = dict(spec=sp, J=0.0, tau=TAU, p=pc, follow=1.0, vis=(NU0_353, TEE_353))
        if not c.get("cw"):
            r["gate"] = dict(slot=S, duty=0.8, edge=4.0, off=lev * stag)
        if "bits" in c:
            assert len(c["bits"]) == nsl
            if c.get("cw"):
                r["sig"] = dict(kind="bits", amp=c.get("a_in", cfg["a_in"]), ph=cfg["axis"], bits=c["bits"], gated=False,
                                slot=S, duty=0.8, edge=4.0, off=lev * stag)
            else:
                r["sig"] = dict(kind="bits", amp=c.get("a_in", cfg["a_in"]), ph=cfg["axis"], bits=c["bits"], gated=True)
        if "ins" in c:
            r["links"] = [(idx[s], 10 ** (-loss / 20.0) / cfg["P0"], int(round(ph / 360.0 * 2 * m))) for (s, loss, ph) in c["ins"]]
        if C.get("noise", 0) > 0:
            r["noise"] = dict(amp=C["noise"], fc=F0, bw=0.5 * F0, ntone=64, seed=C.get("seed0", 5000) + 97 * j)
        rows.append(r)
        meta.append(dict(circ=C["label"], ci=ci, name=c["name"], level=lev, off=lev * stag, p=pc, noise=C.get("noise", 0),
                         bits=c.get("bits"), ins=c.get("ins"), cw=bool(c.get("cw", False))))
TEND = (nsl + 1) * S + maxlev * stag + 1.0
eng = PEngine(rows, sch, nc, "cpu", torch.float64, sample=0.04)
log(cfg["tag"], "rows", len(rows), "n", eng.n, "m", m, "T", TEND, "steps", int(math.ceil(TEND / float(eng.dt64.min()))))
if os.environ.get("VA_TIME"):
    print("TIMING", ck_run(eng, TEND, time_only=int(os.environ.get("VA_TIME")))); sys.exit(0)
t0 = time.time()
res = ck_run(eng, TEND, ckpt=OUT + ".ckpt", every=cfg.get("ck_every", 180.0))
per = 1.0 / F0
out = dict(cfg=cfg, S=S, m=m, n=eng.n, dt=float(eng.dt64[0]), nsteps=res["nsteps"], seconds=time.time() - t0, rows=[])
for i, mm in enumerate(meta):
    t = res["t"][i]; dh = res["dh"][i]; um = res["um"][i]
    o = dict(mm); off = mm["off"]
    o["umax_run"] = float(res["umax"][i]); o["bad"] = bool(res["bad"][i])
    o["t_umax"] = float(t[int(np.argmax(um))])
    k_ = np.where(um > UCEIL)[0]
    o["t_first_ceil"] = float(t[k_[0]]) if len(k_) else None
    sl = []
    for k in range(nsl):
        a = off + k * S + 4.0; b = off + k * S + 0.8 * S - 4.0
        j1 = math.floor(b / per); ta = j1 * per - per
        if ta < a or ta + per > t[-1]:
            sl.append(None); continue
        zh = fitZ(t, dh, ta, ta + per, 2)[0]
        msk = (t >= off + k * S) & (t < off + (k + 1) * S)
        tb = off + (k + 1) * S - per
        zo = fitZ(t, dh, tb, tb + per, 2)[0] if tb + per <= t[-1] else complex("nan")
        sl.append(dict(zh=[zh.real, zh.imag], um=float(um[msk].max()), z_off=[zo.real, zo.imag]))
    o["slots"] = sl
    out["rows"].append(o)
save_json(OUT, out)
log("saved", OUT, "%.0f s" % (time.time() - t0))
print("JOB DONE")
