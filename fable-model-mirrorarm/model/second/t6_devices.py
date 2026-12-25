# -*- coding: utf-8 -*-
"""Test 6: the kernel on the graphics card against the array version on the processor, rows with noise and switching bits (seeds: S = 91).

usage: t6_devices.py cpu <tend> <tag> <batch>     batch: quarter | mirror | mirror2
       t6_devices.py gpu <tag>                    (through with_gpu.py; compares with every stored cpu file of that tag)"""
import json, os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell2 as M

seed = lambda i: 700000000 + 91 * 10000000 + i


def batch(name):
    a, b = [-0.2, 0.4, -0.2, 0.4], [0.4, -0.2, -0.2, 0.4]
    if name == "quarter":
        g = M.quarter(240); R = [M.row(dict(Ss=b if i % 2 else a), [("T", 1, A)], form, r, W=W, seed=None if W is None else seed(i))
                                 for i, (r, form, A, W) in enumerate([(0.0, "P", 0.12, 0.686), (0.0, "P", 0.12, None), (57.2, "V", 0.40, 0.686), (150.0, "P", 0.40, 0.686), (150.0, "V", 0.40, 0.1715), (150.0, "V", 0.40, None)])]
    elif name == "mirror":
        g = M.mirror(480); C = dict(none=(0.0, 0.0), c50=(0.1650, 50.0), c220=(0.7258, 220.0))
        R = [M.row(dict(Si=b if i % 2 else a), [("TL", 1, -A), ("TR", 1, A)], form, gc=C[c][0], lc=C[c][1], W=W, seed=None if W is None else seed(20 + i))
             for i, (c, form, A, W) in enumerate([("none", "P", 0.14, 0.686), ("c50", "V", 0.14, 0.686), ("c220", "V", 0.24, 0.1715), ("c220", "V", 0.18, None)])]
    else:
        g = M.mirror(480); R = [M.row(dict(Si=a, SoL=b, SoR=b), [("SoL", 1, -0.1), ("SoR", 1, 0.1), ("TL", 1, -0.1), ("TR", 1, 0.1), ("Si", 2, 0.05)], "V", gc=0.7258, lc=220.0, W=0.686, seed=seed(40)),
                                M.row(dict(Si=b, SoL=a, SoR=a), [("TL", 2, 0.1), ("TR", 2, 0.1), ("TR", 1, 0.05)], "P", gc=0.1650, lc=50.0, W=0.686, seed=seed(41))]
    return g, R


def main():
    path = lambda n, w: os.path.join(HERE, "raw", "t6_%s_%s_%s.npz" % (tag, n, w)); os.makedirs(os.path.join(HERE, "raw"), exist_ok=True)
    keep = ("yr", "yr_mean", "wr_mean", "yl", "yl_mean", "mid", "hr", "hl", "umax", "uav", "low", "charge")
    if sys.argv[1] == "cpu":
        global tag
        tend, tag, name = float(sys.argv[2]), sys.argv[3], sys.argv[4]; g, R = batch(name); e = M.Cell2(g, R); o = e.run(tend, M.log)
        np.savez(path(name, "cpu"), tend=tend, h=e.h.numpy(), q=e.q.numpy(), P=e.Pf.numpy(), t=o["t"], x0=o["x0speed"], shq=o["through_contact"], wl_mean=o["wl_mean"], **{k: o[k] for k in keep})
        print("%s: processor, %d steps, %.0f s, %.2f ms per step; finite %s" % (name, o["nsteps"], o["seconds"], 1e3 * o["seconds"] / o["nsteps"], o["finite"].all())); return
    import cell2_gpu as G
    tag = sys.argv[2]; res = {}
    for name in ("quarter", "mirror", "mirror2"):
        if not os.path.exists(path(name, "cpu")):
            continue
        d = dict(np.load(path(name, "cpu"))); g, R = batch(name); k = G.Kernel2(g, R); o = k.run(float(d["tend"])); h, q, P_ = o["state"]
        dev = {x: float(np.abs(o[x] - d[x]).max()) for x in keep}; dev.update(h=float(np.abs(h - d["h"]).max()), q=float(np.abs(q - d["q"]).max()), P=float(np.abs(P_ - d["P"]).max()), x0speed=float(np.abs(o["x0speed"] - d["x0"]).max()),
                                                                             through_contact=float(np.abs(o["through_contact"] - d["shq"]).max()))
        if g.mirror:
            dev["wl_mean"] = float(np.abs(o["wl_mean"] - d["wl_mean"]).max())
        t, f = M.mean_read("wr_mean", o["t"], o["dt"]); zz = []
        for s in range(int(float(d["tend"]) // M.SLOT)):
            zz.append([np.abs(M.fit(t, x["wr_mean"], s * M.SLOT + M.RT[1] - M.T0, s * M.SLOT + M.RT[1])[0]) for x in (o, d)])
        res[name] = dict(tend=float(d["tend"]), steps=int(o["nsteps"]), rows=len(R), largest_difference=dev, seconds_card=o["seconds"], registers=k.regs, threads=k.maxthreads, shared_bytes=k.shared,
                         sizes_card=[z[0].tolist() for z in zz], largest_size_difference=max([float(np.abs(z[0] - z[1]).max()) for z in zz], default=None))
        print("%-8s %d rows, %d steps, card %.1f s, registers %d, largest block %d threads, shared %d bytes" % (name, len(R), o["nsteps"], o["seconds"], k.regs, k.maxthreads, k.shared))
        print("   largest differences: " + "  ".join("%s %.1e" % x for x in dev.items()))
        print("   read phasor sizes per slot (card): %s; largest difference %s" % (np.round(np.array(res[name]["sizes_card"]), 5).tolist(), res[name]["largest_size_difference"])); k.close()
    M.save(os.path.join(HERE, "t6_%s.json" % tag), res)


if __name__ == "__main__":
    main()
