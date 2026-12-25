# -*- coding: utf-8 -*-
"""Test 5 for the mirrored arm in time on twice the plan's cells (960), array version on the processor (the kernel for the card ends at 480 cells).
24 rows, contact c220, level 0, no clock, W = 1 um, seeds S = 94; compared with the 64 rows of the same state on 480 cells (raw2\\t5m.npz) and with the linear values.
usage: t5m960_cpu.py run <slots>   -> raw2\\t5m960_cpu.npz        t5m960_cpu.py read   -> t5_mirror960.json, logs\\t5_mirror960.md"""
import json, math, os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_grad_enabled(False); torch.set_num_threads(2)
import cell2b as B, cell2 as M, stage1b as S
N = 24; F = os.path.join(S.RAW, "t5m960_cpu.npz")
if sys.argv[1] == "run":
    e = B.Cell2B(M.mirror(960), [M.row(dict(Si=[0.0]), gc=S.CON["c220"][0], lc=S.CON["c220"][1], W=1.0, seed=S.seed(94, i)) for i in range(N)], dev="cpu", m=3502); o = e.run(float(sys.argv[2]) * M.SLOT + 1.0, M.log)
    np.savez(F + ".tmp.npz", t=o["t"], dt=o["dt"], finite=o["finite"], hw=e.T.hw, kw=e.T.kw, sw=e.T.sw, m=3502, cells=960, **{k: o[k].astype(np.float32) for k in S.NOISE_KEYS}); os.replace(F + ".tmp.npz", F); M.log("done: %d rows, %d steps, %.0f s, finite %s" % (N, o["nsteps"], o["seconds"], bool(o["finite"].all())))
else:
    d, tb = S.load("t5m960_cpu"); q, tq = S.load("t5m"); f = lambda a, b: 0.5 * (a - b); order = [(c, l) for c in S.CON for l in (0.0, -0.2, 0.4)]; i = order.index(("c220", 0.0)); fd = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror", "fdt_mirror.json")))["sigma"]["c220"]["level0"]
    li = {(r["contact"], r["level"]): r["odd"]["wave"] for r in json.load(open(os.path.join(HERE, "lin2_mirror_960.json")))}["c220", 0.0]; v, n1, _ = S.rms(d, tb, slice(0, N), f); w, n2, _ = S.rms(q, tq, slice(i * S.NM, (i + 1) * S.NM), f); e1, e2 = 0.5 / math.sqrt(n1), 0.5 / math.sqrt(n2); s = math.hypot(e1, e2); r = v["plan"] / w["plan"]
    ok = abs(r - 1) < 0.03 + 2 * s and abs(v["plan"] / fd - 1) < 0.03 + 2 * e1; rec = dict(contact="c220", level=0.0, rows=N, rms_960=v["plan"], rms_480=w["plan"], ratio=r, chance=s, reads=[n1, n2], lane_C=fd, own_linear_960=li, cell_960=v["cell"], cell_480=w["cell"], passed=ok); M.save(os.path.join(HERE, "t5_mirror960.json"), rec)
    t = "Mirrored arm in time on 960 cells (array version on the processor, `t5m960_cpu.py`, contact c220, level 0, %d rows, %d reads): %.6f, against %.6f in the rows on 480 cells, ratio %.3f (one standard deviation %.3f), against lane C's linear value %.6f ratio %.3f (%.3f), against the own linear value on 960 cells %.6f ratio %.3f. Density of the last cell: %.5f on 960 cells, %.5f on 480. %s" % (
        N, n1, v["plan"], w["plan"], r, s, fd, v["plan"] / fd, e1, li, v["plan"] / li, v["cell"], w["cell"], "Passed." if ok else "FAILED.")
    print(t); open(os.path.join(HERE, "logs", "t5_mirror960.md"), "w", encoding="utf-8").write(t + "\n")
