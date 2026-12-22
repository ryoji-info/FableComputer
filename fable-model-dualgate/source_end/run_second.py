# -*- coding: utf-8 -*-
"""Runs a stored configuration of Part V's second code, unchanged, with a chosen source end.
usage: run_second.py <form> <tag>        form = both | density | pressure | both_end (forms.py); tag = ../va/cfg_va_<tag>.json
       VA_TIME=<steps> in the environment: timing estimate only
       SE_DEV = cpu (default) | cuda     on cuda the engine's own GPU path is used (one CUDA graph per block of steps, as in PEngine.run); the
                                         run loop below is va_run.ck_run with the records kept on the GPU between two checkpoints
       SE_OUT = other name of the output folder under second/ (default: the form)
       SE_CFG = path of another configuration file (used by run_second_many.py for several stored configurations in one batch)
The configuration (circuits, noise seeds), the driver va_circ.py and the engine are Part V's own; only the place of the result is set.
Result: second/<form>/va_circ_<tag>.json; a checkpoint stands beside it while the job runs, and the same command resumes it.
The results go to the folder named by the environment variable SE_RESULTS; without it to out/ beside this script, where the stored results are, and a job
whose result is there is not run again."""
import json
import math
import os
import runpy
import sys
import time
import numpy as np
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 3:
    sys.exit(__doc__)
form, tag = sys.argv[1], sys.argv[2]
DEV = os.environ.get("SE_DEV", "cpu")
VA = os.path.join(os.path.dirname(HERE), "va")
OUT = os.path.join(os.environ.get("SE_RESULTS") or os.path.join(HERE, "out"), "second", os.environ.get("SE_OUT", form))
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); sys.path.insert(0, VA)
import va_h_core as VH
import va_run
import forms
forms.second(VH, form)


def ck_run_gpu(eng, Tend, ckpt=None, every=240.0, late_from=None, time_only=0):
    """va_run.ck_run on the GPU: the same set-up, the same blocks, the same records"""
    B, n, dev, T0 = eng.B, eng.n, eng.dev, time.time()
    eng.dec = dec = max(1, int(round(eng.sample / float(eng.dt64.max()))))
    eng.t = torch.zeros(B, dtype=torch.float64, device=dev)
    eng.h = eng.Hs.clone(); eng.q = eng.J[:, None].expand(B, n).clone()
    assert not np.any(eng.init != 0)
    eng.late_from = eng.T64(np.full(B, Tend if late_from is None else late_from))
    eng.umax = torch.zeros(B, dtype=torch.float64, device=dev); eng.umax_late = torch.zeros_like(eng.umax)
    eng.blk_um = torch.zeros(B, dtype=eng.dt_, device=dev)
    eng.bad = torch.zeros(B, dtype=torch.bool, device=dev)
    eng.rec_dh = torch.zeros(B, dtype=eng.dt_, device=dev); eng.rec_du = torch.zeros_like(eng.rec_dh)
    eng.rec_um = torch.zeros(B, dtype=torch.float64, device=dev)
    eng.hu2 = torch.zeros(B, dtype=torch.float64, device=dev); eng.tl = torch.zeros(B, dtype=torch.float64, device=dev)
    names = list(va_run.NAMES)
    eng.Pf = torch.zeros(B, n + 1, dtype=eng.dt_, device=dev); names.append("Pf")
    if eng.has_links:
        eng.hh = torch.zeros(B, eng.Lbuf, dtype=eng.dt_, device=dev); eng.xh = torch.zeros(B, eng.Lbuf, dtype=eng.dt_, device=dev)
        eng.rsum = torch.zeros(B, dtype=eng.dt_, device=dev); eng.ptr = torch.zeros((), dtype=torch.long, device=dev)
        names += ["hh", "xh", "rsum", "ptr"]
    nsteps = int(math.ceil(Tend / float(eng.dt64.min()))); nblk = int(math.ceil(nsteps / dec))
    kb0 = 0
    R1 = np.zeros((B, nblk)); R3 = np.zeros((B, nblk)); Tt = np.zeros((B, nblk))
    if ckpt and os.path.exists(ckpt) and not time_only:
        ck = torch.load(ckpt, weights_only=False, map_location=dev)
        for k in names:
            getattr(eng, k).copy_(ck[k])
        kb0 = ck["kb"]; R1[:, :kb0] = ck["R1"]; R3[:, :kb0] = ck["R3"]; Tt[:, :kb0] = ck["Tt"]
        va_run.log("RESUMED from checkpoint at block", kb0, "of", nblk)
    save = {k: getattr(eng, k).clone() for k in names}              # graph capture as in PEngine.run
    s = torch.cuda.Stream(); s.wait_stream(torch.cuda.current_stream())
    with torch.cuda.stream(s):
        eng._block()
    torch.cuda.current_stream().wait_stream(s)
    restore = lambda: [getattr(eng, k).copy_(save[k]) for k in names]
    restore()
    gr = torch.cuda.CUDAGraph()
    with torch.cuda.graph(gr):
        eng._block()
    restore()
    if time_only:
        torch.cuda.synchronize(); t0 = time.time(); nb = max(1, time_only // dec)
        for _ in range(nb):
            gr.replay()
        torch.cuda.synchronize()
        ms = 1e3 * (time.time() - t0) / (nb * dec)
        return dict(device="cuda", rows=B, ms_per_step=ms, nsteps=nsteps, est_s=ms * 1e-3 * nsteps)
    CH = 256                                                        # records leave the GPU every CH blocks
    G1 = torch.zeros(CH, B, dtype=torch.float64, device=dev); G3 = torch.zeros_like(G1); Gt = torch.zeros_like(G1)
    tl = time.time(); t1 = time.time(); np10 = max(1, nblk // 10)

    def flush(a, b):
        R1[:, a:b] = G1[:b - a].cpu().numpy().T; R3[:, a:b] = G3[:b - a].cpu().numpy().T; Tt[:, a:b] = Gt[:b - a].cpu().numpy().T
    a = kb0
    for kb in range(kb0, nblk):
        gr.replay()
        i = kb - a
        G1[i].copy_(eng.rec_dh); G3[i].copy_(eng.rec_um); Gt[i].copy_(eng.t)
        if i == CH - 1 or kb == nblk - 1:
            flush(a, kb + 1); a = kb + 1
            if ckpt and time.time() - tl > every and kb < nblk - 1:
                ck = {k: getattr(eng, k).cpu().clone() for k in names}
                ck.update(kb=kb + 1, R1=R1[:, :kb + 1].copy(), R3=R3[:, :kb + 1].copy(), Tt=Tt[:, :kb + 1].copy())
                torch.save(ck, ckpt + ".tmp"); os.replace(ckpt + ".tmp", ckpt); tl = time.time()
        if kb % np10 == np10 - 1:
            va_run.log("   run %3.0f %%, %.0f s" % (100.0 * (kb + 1) / nblk, time.time() - t1))
    out = dict(t=Tt, dh=R1, um=R3, umax=eng.umax.cpu().numpy(), umax_late=eng.umax_late.cpu().numpy(), bad=eng.bad.cpu().numpy(),
               hu2=(eng.hu2 / torch.clamp(eng.tl, min=1e-30)).cpu().numpy(), dec=dec, m=eng.m, nsteps=nsteps)
    if ckpt and os.path.exists(ckpt):
        os.remove(ckpt)
    return out


if DEV == "cuda":
    init_as_used = VH.PEngine.__init__

    def init(self, rows, scheme="LF", ncell=240, dev="cuda", dtype=torch.float32, sample=0.04):
        init_as_used(self, rows, scheme, ncell, "cuda", dtype, sample)
    VH.PEngine.__init__ = init
    va_run.ck_run = ck_run_gpu
cfg = json.load(open(os.environ.get("SE_CFG") or os.path.join(VA, "cfg_va_%s.json" % tag)))
assert cfg["tag"] == tag
cfg["out"] = os.path.join(OUT, "va_circ_%s.json" % tag)
cfg["source_end"] = form
cfg["device"] = DEV
c = os.path.join(OUT, "cfg_va_%s.json" % tag)
json.dump(cfg, open(c, "w"))
sys.argv = ["va_circ.py", c]
runpy.run_path(os.path.join(VA, "va_circ.py"), run_name="__main__")
