# -*- coding: utf-8 -*-
"""Second sitting, test 6: the extended kernel on the card (cell2b_gpu.py) against the extended array version on the processor (cell2b.py), rows with noise and switching bits.
Rows: the first sitting's batches (t6_devices.batch, seeds S = 91) and three rows with the pressure form of the source end (S = 91, 60 to 62).  Compared row by row: every recorded number
of every block, the whole state at the end, and the read phasors with all five reads.  A row that fails must fail on both devices in the same block.

usage: t6b.py cpu <tend> <batch>        batch: quarter | mirror | mirror2 | quarter_p
       t6b.py gpu                       (through with_gpu.py)  compares with every stored cpu file; writes t6b.json
       t6b.py old <batch>               the new record against the first sitting's stored processor file of the same rows (raw\\t6_full_<batch>_cpu.npz)"""
import os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell2b as B, cell2 as M, t6_devices as T6

RAW2 = os.path.join(HERE, "raw2"); os.makedirs(RAW2, exist_ok=True)
path = lambda n: os.path.join(RAW2, "t6b_%s_cpu.npz" % n)


def batch(name):
    if name == "quarter_p":
        a, b = [-0.2, 0.4, -0.2, 0.4], [0.4, -0.2, -0.2, 0.4]
        return M.quarter(240), [M.row(dict(Ss=v), [("T", 1, A)], f, r, W=W, seed=T6.seed(60 + i), end="pressure") for i, (v, r, f, A, W) in enumerate([(a, 0.0, "P", 0.12, 0.686), (b, 150.0, "P", 0.40, 0.686), (a, 150.0, "V", 0.40, 0.1715)])]
    return T6.batch(name)


def main():
    if sys.argv[1] == "cpu":
        tend, name = float(sys.argv[2]), sys.argv[3]; g, R = batch(name); e = B.Cell2B(g, R); o = e.run(tend, M.log)
        np.savez(path(name), tend=tend, h=e.h.numpy(), q=e.q.numpy(), P=e.Pf.numpy(), t=o["t"], dt=o["dt"], x0=o["x0speed"], shq=o["through_contact"], finite=o["finite"], **{k: o[k] for k in B.NAMES})
        print("%s: processor, %d steps, %.0f s, %.2f ms per step; finite %s" % (name, o["nsteps"], o["seconds"], 1e3 * o["seconds"] / o["nsteps"], o["finite"].tolist())); return
    if sys.argv[1] == "old":
        n = sys.argv[2]; a, b = dict(np.load(path(n))), dict(np.load(os.path.join(HERE, "raw", "t6_full_%s_cpu.npz" % n))); k = min(len(a["t"]), len(b["t"]))
        print(n, "blocks", k, "largest difference of the new array version from the first sitting's stored rows:", {x: float(np.nanmax(np.abs(a[x][:k] - b[x][:k]))) for x in ("yr", "wr_mean", "yl", "mid", "umax", "uav", "low", "charge")}); return
    import cell2b_gpu as GB
    res = {}
    for name in ("quarter", "quarter_p", "mirror", "mirror2"):
        if not os.path.exists(path(name)):
            print(name, "no processor file"); continue
        d = dict(np.load(path(name))); g, R = batch(name); k = GB.Kernel2B(g, R); o = k.run(float(d["tend"])); h, q, P_ = o["state"]; keys = [x for x in B.NAMES if g.mirror or x not in ("al", "bl", "wl_mean", "hl", "yl", "yl_mean")]; rows = []
        nsl = int(float(d["tend"]) // M.SLOT); d2 = dict({x: d[x] for x in B.NAMES}, t=d["t"], dt=float(d["dt"])); za, zb = (B.reads(x, k.T, nsl) for x in (o, d2))
        for i in range(len(R)):
            ok = [bool(o["finite"][i]), bool(d["finite"][i])]; first = [int(np.argmax(~np.isfinite(x["yr"][:, i]))) if not np.isfinite(x["yr"][:, i]).all() else len(x["t"]) for x in (o, d)]; m = min(first)
            dev = {x: float(np.abs(o[x][:max(m - 40, 1), i] - d[x][:max(m - 40, 1), i]).max()) for x in keys}
            if all(ok):
                dev.update(h=float(np.abs(h[i] - d["h"][i]).max()), q=float(np.abs(q[i] - d["q"][i]).max()), P=float(np.abs(P_[i] - d["P"][i]).max()), through_contact=float(abs(o["through_contact"][i] - d["shq"][i])))
                for n in za:
                    c = za[n][i] - zb[n][i]; dev["read_" + n] = float(np.abs(c if g.mirror else c[..., 0]).max())
            low = [int(np.argmax(~(x["low"][:, i] > 0))) if (~(x["low"][:, i] > 0)).any() else -1 for x in (o, d)]
            rows.append(dict(row=i, finite_card_processor=ok, first_block_not_finite=first, first_block_with_density_not_positive=low, blocks_compared=max(m - 40, 1), largest=max(dev.values()), differences=dev))
            print("%-9s row %d: finite %s, first block that is not finite %s, first block with a density not above zero %s; largest difference %.1e (%s) over %d blocks; read plan %.1e" % (
                name, i, ok, first, low, rows[-1]["largest"], max(dev, key=dev.get), rows[-1]["blocks_compared"], dev.get("read_plan", np.nan)))
        res[name] = dict(tend=float(d["tend"]), steps=int(o["nsteps"]), seconds_card=o["seconds"], registers=k.regs, threads=k.maxthreads, shared_bytes=k.shared, rows=rows); k.close()
    M.save(os.path.join(HERE, "t6b.json"), res)


if __name__ == "__main__":
    main()
