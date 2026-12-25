# -*- coding: utf-8 -*-
"""Test 6 for lane C's arms, after the repair of K (19:28 JST): the kernel on the card against the array version on the processor, three slots with switching bits (all three S gates switch) and noise.
Rows: MC1 at the clocks 0.140 (noise scale 1) and 0.175 (scale 2), MC2 at 0.150 (scale 1) and 0.130 (scale 2); seeds S = 91, 70 to 73.
usage: t6c.py cpu    t6c.py run (through with_gpu.py; writes t6c.json)"""
import json, os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell2b as B, cell2 as M, t6_devices as T6, kwide as KW
F = os.path.join(HERE, "raw2", "t6c_cpu.npz"); DES = {d["name"]: d for d in json.load(open(os.path.join(HERE, "designs_C.json")))}; TEND = 3 * M.SLOT + 1.0
ROWS = [("MC1", 0.140, 0.686, (0, 1, 1)), ("MC1", 0.175, 0.1715, (1, 0, 0)), ("MC2", 0.150, 0.686, (1, 0, 1)), ("MC2", 0.130, 0.1715, (0, 1, 0))]


def batch():
    g = M.mirror(480, tuple(DES["MC1"]["lengths"])); KW.widen(g, [{k: v[b] for k, v in d["bit"].items()} for d in DES.values() for b in (0, 1)], M.log)
    return g, [M.row({k: [v[b] for b in bits] for k, v in DES[n]["bit"].items()}, [(e, k, s * A) for e, k, s in DES[n]["clock_on"]], "V", gc=DES[n]["gc"], lc=DES[n]["lc"], W=W, seed=T6.seed(70 + i)) for i, (n, A, W, bits) in enumerate(ROWS)]


g, R = batch()
if sys.argv[1] == "cpu":
    e = B.Cell2B(g, R); o = e.run(TEND, M.log); np.savez(F, h=e.h.numpy(), q=e.q.numpy(), P=e.Pf.numpy(), t=o["t"], dt=o["dt"], shq=o["through_contact"], finite=o["finite"], **{k: o[k] for k in B.NAMES}); M.log("processor, %d steps, %.0f s, finite %s" % (o["nsteps"], o["seconds"], o["finite"].tolist()))
else:
    import cell2b_gpu as GB
    d = dict(np.load(F)); k = GB.Kernel2B(g, R); o = k.run(TEND); h, q, P_ = o["state"]; d2 = dict({x: d[x] for x in B.NAMES}, t=d["t"], dt=float(d["dt"])); za, zb = (B.reads(x, k.T, 3) for x in (o, d2)); out = []
    for i, r in enumerate(ROWS):
        first = [int(np.argmax(~np.isfinite(x["yr"][:, i]))) if not np.isfinite(x["yr"][:, i]).all() else len(x["t"]) for x in (o, d)]; m = max(min(first) - (40 if min(first) < len(d["t"]) else 0), 1); dev = {x: float(np.abs(o[x][:m, i] - d[x][:m, i]).max()) for x in B.NAMES}
        if min(first) == len(d["t"]):
            dev.update(h=float(np.abs(h[i] - d["h"][i]).max()), q=float(np.abs(q[i] - d["q"][i]).max()), P=float(np.abs(P_[i] - d["P"][i]).max())); dev.update({"read_" + n: float(np.abs(za[n][i] - zb[n][i]).max()) for n in za})
        out.append(dict(row=list(r[:3]), bits=r[3], first_block_not_finite=first, blocks=len(d["t"]), compared=m, largest=max(dev.values()), differences=dev)); print("%s, clock %.3f, W %.4f um: first block that is not finite %s of %d; largest difference %.1e (%s) over %d blocks; read of part A %.1e" % (*r[:3], first, len(d["t"]), out[-1]["largest"], max(dev, key=dev.get), m, dev.get("read_plan", np.nan)))
    M.save(os.path.join(HERE, "t6c.json"), out); k.close()
