# -*- coding: utf-8 -*-
"""Second sitting, test 5 for the mirrored arm on twice the number of cells (960).  The kernel's shared memory ends at 480 cells, so this is the array version (cell2b.Cell2B) on the card.
Noise rows: contacts none, c50, c220 at level 0 and c220 at both bit levels, W = 1 um, seeds S = 94.  Compared with the kernel's rows on 480 cells (raw2\\t5m.npz) and with the linear values.
In the same batch 8 rows without noise: design M0, form V, contacts c50 and c220, clocks 0.140 and 0.240, both bits held (grid check of the held states).

usage: t5_mirror960.py time            (through with_gpu.py) 200 blocks, to see the time per step
       t5_mirror960.py run <slots>     (through with_gpu.py) writes raw2\\t5m960.npz
       t5_mirror960.py read            writes t5_mirror960.json"""
import json, math, os, sys, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_grad_enabled(False); torch.set_num_threads(2)
import cell2b as B, cell2 as M, stage1b as S

STATES = [("none", 0.0), ("c50", 0.0), ("c220", 0.0), ("c220", -0.2), ("c220", 0.4)]; N = 60; HELD = [(c, A, b) for c in ("c50", "c220") for A in (0.14, 0.24) for b in (0, 1)]


def rows():
    return [M.row(dict(Si=[l]), gc=S.CON[c][0], lc=S.CON[c][1], W=1.0, seed=S.seed(94, 1000 * j + i)) for j, (c, l) in enumerate(STATES) for i in range(N)] + [S.m_row([S.BIT[b]], A, "V", c) for c, A, b in HELD]


if sys.argv[1] in ("time", "run"):
    e = B.Cell2B(M.mirror(960), rows(), dev="cuda", m=3502); tend = 200 * 32 * e.dt if sys.argv[1] == "time" else float(sys.argv[2]) * M.SLOT + 1.0
    o = e.run(tend, M.log); torch.cuda.synchronize(); M.log("%d rows on 960 cells, %d steps, %.0f s, %.3f ms per step, finite %s" % (e.B, o["nsteps"], o["seconds"], 1e3 * o["seconds"] / o["nsteps"], bool(o["finite"].all())))
    if sys.argv[1] == "run":
        f = os.path.join(S.RAW, "t5m960.npz"); np.savez(f + ".tmp.npz", t=o["t"], dt=o["dt"], finite=o["finite"], hw=e.T.hw, kw=e.T.kw, sw=e.T.sw, m=3502, cells=960, **{k: o[k].astype(np.float32) for k in S.NOISE_KEYS}); os.replace(f + ".tmp.npz", f)
else:
    d, tb = S.load("t5m960"); q, tq = S.load("t5m"); fd = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror", "fdt_mirror.json")))["sigma"]; li = {(r["contact"], r["level"]): r["odd"]["wave"] for r in json.load(open(os.path.join(HERE, "lin2_mirror_960.json")))}; out = []
    order = [(c, l) for c in S.CON for l in (0.0, -0.2, 0.4)]
    print("| contact, level | 960 cells | 480 cells | 960 over 480 | one standard deviation | lane C's linear value | 960 cells over it | own linear value on 960 cells | density of the last cell 960, 480 | passed (3 % + 2 standard deviations) |\n|---|---|---|---|---|---|---|---|---|---|")
    for j, (c, l) in enumerate(STATES):
        f = lambda a, b: 0.5 * (a - b); v, n1, lag = S.rms(d, tb, slice(j * N, (j + 1) * N), f); i = order.index((c, l)); w, n2, _ = S.rms(q, tq, slice(i * S.NM, (i + 1) * S.NM), f); e1, e2 = 0.5 / math.sqrt(n1), 0.5 / math.sqrt(n2); s = math.hypot(e1, e2); r = fd[c][{0.0: "level0", -0.2: "bit0", 0.4: "bit1"}[l]]
        good = abs(v["plan"] / w["plan"] - 1) < 0.03 + 2 * s; out.append(dict(contact=c, level=l, rms_960=v["plan"], rms_480=w["plan"], ratio=v["plan"] / w["plan"], chance=s, reads=[n1, n2], reference=r, own_linear_960=li.get((c, l)), cell_960=v["cell"], cell_480=w["cell"], passed=good))
        print("| %s, %+.2f | %.6f | %.6f | %.4f | %.4f | %.6f | %.4f | %.6f | %.6f, %.6f | %s |" % (c, l, v["plan"], w["plan"], v["plan"] / w["plan"], s, r, v["plan"] / r, li[c, l], v["cell"], w["cell"], "yes" if good else "NO"))
    h = {(r["contact"], r["form"], r["clock"], r["bit"]): r for r in json.load(open(os.path.join(HERE, "held_second.json")))["rows"] if r["geometry"] == "mirror"}; b = 2 * M.SLOT + 42.864; g = M.mirror(960); k0 = N * len(STATES); res = []
    print("\n| contact, clock | wave for unequal bits 480 cells, 960 cells | difference | sizes bit 0, bit 1: 480; 960 | largest speed 480, 960 |\n|---|---|---|---|---|")
    z = B.output(B.phasor(d, tb, "plan", b - M.T0, b, 0), g)[k0:]; um = np.nanmax(np.where((d["t"] < 3 * M.SLOT + 1.0)[:, None], d["umax"], 0), 0)[k0:]
    for i in range(0, len(HELD), 2):
        c, A, _ = HELD[i]; x = [complex(*h[c, "V", A, bb]["Z"][1]) for bb in (0, 1)]; u1, u2 = abs(x[1] - x[0]), abs(z[i + 1] - z[i]); v1, v2 = max(h[c, "V", A, bb]["umax"] for bb in (0, 1)), float(um[i:i + 2].max())
        res.append(dict(contact=c, clock=A, unequal_480=u1, unequal_960=float(u2), umax_480=v1, umax_960=v2)); print("| %s, %.3f | %.5f, %.5f | %+.2f %% | %.4f, %.4f; %.4f, %.4f | %.4f, %.4f |" % (c, A, u1, u2, 100 * (u2 / u1 - 1), abs(x[0]), abs(x[1]), abs(z[i]), abs(z[i + 1]), v1, v2))
    M.save(os.path.join(HERE, "t5_mirror960.json"), dict(noise=out, held=res))
