# -*- coding: utf-8 -*-
"""VB: a restartable run loop around H's PEngine (vb_h_core, unchanged copy). It repeats PEngine.run's set-up for
the CPU (no CUDA graph) and adds a checkpoint of the WHOLE state (h, q, t, stress, link buffers, maxima, records)
every `every` seconds, so that a machine restart loses at most that. The physics is PEngine._block, untouched."""
import os, math, time, json
import numpy as np
import torch
import va_h_core as hc

NAMES = ["h", "q", "t", "umax", "umax_late", "blk_um", "bad", "rec_dh", "rec_du", "rec_um", "hu2", "tl"]


def log(*a):
    print(time.strftime("[%H:%M:%S]", time.gmtime()), *a, flush=True)


def save_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1)
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)


def ck_run(eng, Tend, ckpt=None, every=240.0, late_from=None, time_only=0):
    B, n, dev = eng.B, eng.n, eng.dev
    eng.dec = dec = max(1, int(round(eng.sample / float(eng.dt64.max()))))
    eng.t = torch.zeros(B, dtype=torch.float64, device=dev)
    eng.h = eng.Hs.clone(); eng.q = eng.J[:, None].expand(B, n).clone()
    if np.any(eng.init != 0):
        x = (torch.arange(n, dtype=eng.dt_, device=dev)[None, :] + 0.5) / n
        eng.h = eng.h + eng.T(eng.init)[:, None] * torch.sin(math.pi * x / 2)
    eng.late_from = eng.T64(np.full(B, Tend if late_from is None else late_from))
    eng.umax = torch.zeros(B, dtype=torch.float64, device=dev); eng.umax_late = torch.zeros_like(eng.umax)
    eng.blk_um = torch.zeros(B, dtype=eng.dt_, device=dev)
    eng.bad = torch.zeros(B, dtype=torch.bool, device=dev)
    eng.rec_dh = torch.zeros(B, dtype=eng.dt_, device=dev); eng.rec_du = torch.zeros_like(eng.rec_dh)
    eng.rec_um = torch.zeros(B, dtype=torch.float64, device=dev)
    eng.hu2 = torch.zeros(B, dtype=torch.float64, device=dev); eng.tl = torch.zeros(B, dtype=torch.float64, device=dev)
    names = list(NAMES)
    if eng.has_vis:
        eng.Pf = torch.zeros(B, n + 1, dtype=eng.dt_, device=dev); names.append("Pf")
    if eng.has_links:
        eng.hh = torch.zeros(B, eng.Lbuf, dtype=eng.dt_, device=dev)
        eng.xh = torch.zeros(B, eng.Lbuf, dtype=eng.dt_, device=dev)
        eng.rsum = torch.zeros(B, dtype=eng.dt_, device=dev)
        eng.ptr = torch.zeros((), dtype=torch.long, device=dev)
        names += ["hh", "xh", "rsum", "ptr"]
    nsteps = int(math.ceil(Tend / float(eng.dt64.min())))
    nblk = int(math.ceil(nsteps / dec))
    if time_only:
        t0 = time.time()
        for _ in range(max(1, time_only // dec)):
            eng._block()
        s = (time.time() - t0) / (max(1, time_only // dec) * dec)
        return dict(ms_per_step=1e3 * s, nsteps=nsteps, est_s=s * nsteps)
    R1 = np.zeros((B, nblk)); R3 = np.zeros((B, nblk)); Tt = np.zeros((B, nblk))
    kb0 = 0
    if ckpt and os.path.exists(ckpt):
        ck = torch.load(ckpt, weights_only=False)
        for k in names:
            setattr(eng, k, ck[k])
        kb0 = ck["kb"]; R1[:, :kb0] = ck["R1"]; R3[:, :kb0] = ck["R3"]; Tt[:, :kb0] = ck["Tt"]
        log("RESUMED from checkpoint at block", kb0, "of", nblk)
    tl = time.time(); t0 = time.time(); np10 = max(1, nblk // 10)
    for kb in range(kb0, nblk):
        eng._block()
        R1[:, kb] = eng.rec_dh.double().numpy(); R3[:, kb] = eng.rec_um.numpy(); Tt[:, kb] = eng.t.numpy()
        if kb % np10 == np10 - 1:
            log("   run %3.0f %%, %.0f s" % (100.0 * (kb + 1) / nblk, time.time() - t0))
        if ckpt and time.time() - tl > every and kb < nblk - 1:
            ck = {k: getattr(eng, k).clone() for k in names}
            ck.update(kb=kb + 1, R1=R1[:, :kb + 1].copy(), R3=R3[:, :kb + 1].copy(), Tt=Tt[:, :kb + 1].copy())
            torch.save(ck, ckpt + ".tmp"); os.replace(ckpt + ".tmp", ckpt)
            tl = time.time()
    out = dict(t=Tt, dh=R1, um=R3, umax=eng.umax.numpy(), umax_late=eng.umax_late.numpy(), bad=eng.bad.numpy(),
               hu2=(eng.hu2 / torch.clamp(eng.tl, min=1e-30)).numpy(), dec=dec, m=eng.m, nsteps=nsteps)
    if ckpt and os.path.exists(ckpt):
        os.remove(ckpt)
    return out
