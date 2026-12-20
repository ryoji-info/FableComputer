# Round 2 check: the same short job (4 arm rows: switching S gate, noise, top-gate and clamp clock) on the processor and
# on the graphics processor (plain and CUDA graph); agreement and time per step.
import sys, os, json, time, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P, r2core as R2
OUT = os.path.join(HERE, "..", "r2", "runs", "t_r2gpu.json")
JT = 0.119222
cell = P.G1()
seq = [0, 1, 0, 1]
mk = lambda s0, s1: [s0 if b == 0 else s1 for b in seq]
rows = [dict(cell=cell, J=0.7 * JT, l1=mk(-0.1, 0.1), l2=[0.0] * 4, clk=dict(amp=0.0197, mode="tg"), noise=dict(amp=0.00384, seed=9001)),
        dict(cell=cell, J=0.7 * JT, l1=mk(-0.1, 0.3), l2=[0.0] * 4, clk=dict(amp=0.04, mode="tg"), noise=dict(amp=0.00384, seed=9002)),
        dict(cell=cell, J=0.5 * JT, l1=mk(0.0, 0.4), l2=mk(0.0, 0.4), clk=dict(amp=0.06, mode="clamp"), noise=None),
        dict(cell=cell, J=0.7 * JT, l1=mk(-0.1, 0.1), l2=[0.0] * 4, clk=dict(amp=0.0197, mode="clamp"), noise=dict(amp=0.00768, seed=9003))]
TEND = float(sys.argv[1]) if len(sys.argv) > 1 else 70.0
res = {}
for dev, gr in (("cpu", False), ("cuda", False), ("cuda", True)):
    e = R2.R2Engine(rows, dev=dev)
    r = e.run(TEND, use_graph=gr)
    res[(dev, gr)] = r
    P.log(dev, gr, "m", r["m"], "steps", r["nsteps"], "s", r["seconds"], "ms/step", 1000 * r["seconds"] / r["nsteps"])
ref = res[("cpu", False)]
out = dict(Tend=TEND, m=ref["m"], nsteps=ref["nsteps"])
for key in (("cuda", False), ("cuda", True)):
    r = res[key]
    d = np.abs(r["y"] - ref["y"]).max(); sc = np.abs(ref["y"]).max()
    du = np.abs(r["um"] - ref["um"]).max()
    out["%s_graph%d" % key] = dict(max_abs_dy=float(d), rel=float(d / sc), max_dum=float(du), seconds=r["seconds"],
                                   ms_per_step=1000 * r["seconds"] / r["nsteps"])
    P.log(key, "max|dy|", d, "rel", d / sc, "dum", du)
out["cpu_ms_per_step"] = 1000 * ref["seconds"] / ref["nsteps"]
out["y_scale"] = float(np.abs(ref["y"]).max())
P.save_json(OUT, out)
