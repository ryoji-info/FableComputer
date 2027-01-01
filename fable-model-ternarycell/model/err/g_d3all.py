# -*- coding: utf-8 -*-
"""g_d3all.py: D3 (d) of PLAN8.md, Section 7, on the card (second sitting of lane err, second subagent, 27 December 2026):
networks trained with the errors switched on from the first step against their controls, judged on ALL held-out windows.

usage: with_gpu.py err_d3 PY_VENV -B -X utf8 g_d3all.py <minutes> <network> [<network> ...]
Every network (a packed file card\\net\\<name>.npz or net\\<name>.npz) is tested clean and under every kind of error of ERRS, with
20 draws each; the draws of an error kind have the same seeds for every network (seed_of("d3all " + kind, draw)), so differences
between networks can be taken draw by draw.  Scored: every position of every window of 257 bytes of the held-out tenths without
overlap (data8.windows with a large count; check finding E11).  Results: card\\d3all.jsonl (key "<network> | <kind>"), with the loss
of every draw.  A job stops after <minutes> at the end of a case.  Label: a small ternary network (one program)."""
import os
os.environ["OMP_NUM_THREADS"] = "2"; os.environ["MKL_NUM_THREADS"] = "2"; os.environ["OPENBLAS_NUM_THREADS"] = "2"
import sys, json, time
import numpy as np
import torch
import g_common as GC
import g_engine as G
import data8

minutes = float(sys.argv[1]); nets = sys.argv[2:]
late = GC.stop_after(minutes)
st = GC.Store("d3all")
pa = data8.load(); allw = data8.windows(pa, GC.T, 100000); W = torch.from_numpy(data8.fetch(pa, allw, GC.T))
ERRS = {"none": None,
        "A8 hot arms, kinetic noise, 0.85 ps (0.0278 steps)": lambda s: G.Analogue(0.0278, s),
        "A8 hot arms, kinetic noise, 0.40 ps (0.0413 steps)": lambda s: G.Analogue(0.0413, s),
        "A8 10 dB": lambda s: G.Analogue(GC.sigma_of_db(10), s),
        "A8 5 dB": lambda s: G.Analogue(GC.sigma_of_db(5), s),
        "D16 p=1e-2": lambda s: G.Reads(G.rate_pmf(1e-2), "D16", s)}
done = True
for name in nets:
    eng = None
    for kind, make in ERRS.items():
        key = "%s | %s" % (name, kind)
        if st.has(key):
            continue
        if late():
            done = False; break
        if eng is None:
            eng = G.Engine(name)
        t0 = time.time(); draws = 1 if make is None else 20; ls = []
        for r in range(draws):
            e = None if make is None else make(GC.seed_of("d3all " + kind, r))
            s_, n_ = 0.0, 0
            for i in range(0, len(W), 32):
                w = W[i:i + 32]; z = eng.forward(w[:, :-1], e).double(); t_ = w[:, 1:].to(z.device)
                l = -torch.log_softmax(z, -1).gather(-1, t_[..., None])[..., 0]
                s_ += float(l.sum()); n_ += l.numel()
            ls.append(s_ / n_)
        r = dict(network=name, errors=kind, loss=GC.stat(ls), losses=ls, draws=draws, windows=len(allw), positions=n_, seconds=round(time.time() - t0, 1), parameters=eng.parameters, D=eng.D, L=eng.L)
        st.put(key, r)
        print("%-12s %-50s loss %.5f +- %.5f  (%d draws, %d positions, %.0f s)" % (name, kind, r["loss"]["mean"], r["loss"]["sd"], draws, n_, r["seconds"]), flush=True)
    if not done:
        break
print("D3ALL DONE" if done else "time limit of this job reached", time.strftime("%H:%M:%S"), flush=True)
