# -*- coding: utf-8 -*-
"""The step on the graphics processor (plain and recorded as a CUDA graph) against the processor: same rows, same numbers?  And the time per step against the
number of rows.  usage: t_gpu.py cpu | t_gpu.py cuda      (cpu first: it stores t_gpu_cpu.json)"""
import json, os, sys, time
dev = sys.argv[1]
os.environ["HA_DEVICE"] = dev
import numpy as np
import contact_first as C
C.torch.set_num_threads(2)
import held as H
HERE = os.path.dirname(os.path.abspath(__file__)); f = os.path.join(HERE, "t_gpu_cpu.json")
J = 0.5 * C.JTH
base = [dict(J=0.0, A=0.14, s=-0.2, R=0.0), dict(J=0.0, A=0.40, s=-0.2, R=57.2), dict(J=J, A=0.06, s=0.4, R=57.2), dict(J=J, A=0.32, s=-0.2, R=200.0),
        dict(J=0.0, A=0.14, s=0.4, R=57.2, form="pressure"), dict(J=J, A=0.06, s=-0.2, R=1000.0)]
if dev == "cpu":
    r = H.run_held(base)
    json.dump(dict(re=r["Z"].real.tolist(), im=r["Z"].imag.tolist(), umax=r["umax"].tolist(), seconds=r["seconds"]), open(f, "w"))
    print("processor, 6 rows, 3 slots: %.0f s; sizes at 42.864: %s; speeds %s; dead %s" % (r["seconds"], np.round(np.abs(r["Z"][:, 1, 2]), 4), np.round(r["umax"], 4), r["dead"]))
else:
    d = json.load(open(f)); Z = np.array(d["re"]) + 1j * np.array(d["im"]); u = np.array(d["umax"])
    for graph in (True,):
        r = H.run_held(base, graph=graph)
        print("graphics processor, %s: %.0f s; largest difference from the processor: phasor %.1e, speed %.1e" % ("CUDA graph" if graph else "plain", r["seconds"], np.abs(r["Z"] - Z).max(), np.abs(r["umax"] - u).max()), flush=True)
    for n in (60, 240, 480):
        r = H.run_held(base * (n // 6), graph=True)
        ns = int(np.ceil((150 + 3 * C.E.SLOT + 1) / (C.E.TP / 400)))
        print("graphics processor, CUDA graph, %3d rows, 3 slots: %.0f s, %.3f ms per step; largest difference from the processor %.1e" % (n, r["seconds"], 1e3 * r["seconds"] / ns, np.abs(r["Z"][:6] - Z).max()), flush=True)
