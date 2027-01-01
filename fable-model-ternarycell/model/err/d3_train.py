# -*- coding: utf-8 -*-
"""d3_train.py: D3 (d) of PLAN8.md, Section 7: does training with the errors switched on win the loss back?
usage: d3_train.py train [threads]     the fine-tunes (each from ck\\ternary.pt, same data, same schedule), then packing
       d3_train.py eval                every fine-tuned network with the errors it was trained with, and the control with the same
Results: out\\d3_train.jsonl.  Label: a small ternary network (one program)."""
import os, sys, json, time, subprocess
import numpy as np
import common8 as C

HERE = C.HERE
PY = sys.executable
STEPS = 250
RUNS = [("ft_none", ""), ("ft_a8_hot", "noise=a8 level=0.020833"), ("ft_a8_10dB", "noise=a8 level=%.6f" % C.sigma_of_db(10)), ("ft_counts", "noise=counts level=0.001"), ("ft_chip", "noise=chip level=2.0 nseed=4242")]

if sys.argv[1] == "train":
    th = sys.argv[2] if len(sys.argv) > 2 else "3"
    for tag, extra in RUNS:
        ck = os.path.join(HERE, "ck", tag + ".pt")
        if not os.path.exists(os.path.join(HERE, "net", tag + ".npz")):
            cmd = [PY, "-B", "-X", "utf8", os.path.join(HERE, "train8.py"), tag, "init=ternary", "steps=%d" % STEPS, "warm=20", "lr=1e-3", "lr_end=0.05", "drop=0.1", "wd=0.05", "seed=7", "look=50", "threads=" + th] + extra.split()
            print(" ".join(cmd[3:]), flush=True)
            subprocess.check_call(cmd)
            subprocess.check_call([PY, "-B", "-X", "utf8", os.path.join(HERE, "pack8.py"), tag])

if sys.argv[1] == "eval":
    import torch
    import unitnet8 as U, noise8
    st = C.Store("d3_train")
    parts, pos, idx, tgt = C.held()
    tg = tgt[:, C.FROM:].reshape(-1)
    base = U.Engine("ternary"); zb = base.forward(idx)

    def chip(eng, seed, pct=2.0):
        pat = noise8.chip_pattern([(n, tuple(eng.m[n].t.shape)) for n in eng.names], seed)
        return {n: noise8.chip_offsets(eng.m[n].t, pat[n], pct) for n in eng.names}

    errs = {"none": None, "a8 hot arms 0.85 ps (21.5 dB)": lambda e, s: U.Analogue(0.020833, s), "a8 10 dB": lambda e, s: U.Analogue(C.sigma_of_db(10), s),
            "D16 p=1e-3": lambda e, s: U.Reads(U.rate_pmf(1e-3), "D16", s),
            "own chip, arms 2 % unequal, A8 with hot arms": lambda e, s: U.Analogue(0.020833, s, offsets=chip(e, 4242)),
            "other chips, arms 2 % unequal, A8 with hot arms": lambda e, s: U.Analogue(0.020833, s, offsets=chip(e, 5000 + s % 1000))}
    for tag, _ in RUNS:
        eng = U.Engine(tag); z = eng.forward(idx)
        for en, mk in errs.items():
            key = "%s | %s" % (tag, en)
            if st.has(key):
                continue
            if mk is None:
                c = U.compare(zb[:, C.FROM:].reshape(-1, 256), z[:, C.FROM:].reshape(-1, 256), tg)
                r = dict(loss=float(c["loss1"].mean()), loss_of_the_network_before_the_fine_tune=float(c["loss0"].mean()), kl_from_the_network_before=float(c["kl"].mean()), same_top_as_before=float(c["same"].mean()), positions=int(len(tg)))
            else:
                r = C.run_case(eng, idx, tgt, z, lambda s: mk(eng, s), "d3 " + en, 20)                # the same error draws for every network
            r.update(network=tag, errors=en); st.put(key, r)
            print(key, {k: (v["mean"] if isinstance(v, dict) and "mean" in v else v) for k, v in r.items() if k in ("loss", "kl", "same_top", "loss_added")}, flush=True)
    print("done", time.strftime("%H:%M:%S"))
