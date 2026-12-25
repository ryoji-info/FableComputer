# -*- coding: utf-8 -*-
"""C3, second sitting: does the loss of rows (density reaches zero) depend on the grid, and does smoothing of the random force and stress along x stop it? Rows with switching bits, first slots of the order of Part VI, W = 0.686 um (lane C).
usage: lossgrid.py <out.json> <cells per half> <filter_nm> <scales, e.g. 1,2> <pairs> <slots> <seed> [names]"""
import json, os, sys, time
import numpy as np
import torch
torch.set_num_threads(int(os.environ.get("LANE_THREADS", "1")))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from des import *            # noqa
import mir6, rules

N, FILT, SC, NP, NS, seed = int(sys.argv[2]), float(sys.argv[3]), [float(v) for v in sys.argv[4].split(",")], int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
C, M = [255.0, 50.0, 110.0], list(MAIN)
mc = lambda si, so: dict(clock=dict(T=1.0), Si=si, So=so, len=C, gc=0.8248, lc=250.0, form="V")
m0 = lambda g, l: dict(clock=dict(T=1.0), Si=[-0.2, 0.4], So=[0.0, 0.0], len=M, gc=g, lc=l, form="V")
ALL = {"MC1 0.100": (mc([-0.5, 1.0], [1.0, 0.1]), 0.100), "MC1 0.120": (mc([-0.5, 1.0], [1.0, 0.1]), 0.120), "MC1 0.140": (mc([-0.5, 1.0], [1.0, 0.1]), 0.140), "MC1 0.155": (mc([-0.5, 1.0], [1.0, 0.1]), 0.155), "MC2 0.150": (mc([-0.3, 0.5], [0.5, 0.05]), 0.150), "MC2 0.165": (mc([-0.3, 0.5], [0.5, 0.05]), 0.165),
       "MC3 0.140": (mc([-0.3, 1.0], [1.0, 0.1]), 0.140), "MC3 0.165": (mc([-0.3, 1.0], [1.0, 0.1]), 0.165), "MC4 0.140": (mc([-0.2, 1.0], [1.0, 0.1]), 0.140), "MC4 0.165": (mc([-0.2, 1.0], [1.0, 0.1]), 0.165),
       "M220 0.100": (m0(0.7258, 220.0), 0.100), "M220 0.140": (m0(0.7258, 220.0), 0.140), "M50 0.140": (m0(0.1650, 50.0), 0.140), "M50 0.100": (m0(0.1650, 50.0), 0.100)}
names = sys.argv[8].split(",") if len(sys.argv) > 8 else ["MC1 0.120", "MC1 0.140", "MC2 0.165", "M220 0.140", "M50 0.140"]
out, t0 = [], time.time()
for ln in (C, M):
    use = [n for n in names if ALL[n][0]["len"] == ln]
    if not use:
        continue
    rows, th = [], []
    for n in use:
        base = row_of(dict(ALL[n][0], A=ALL[n][1]))
        for s in [0.0] + sum([[v] * NP for v in SC], []):
            for arm in (0, 1):
                rows.append(rules.rows_of(base, arm)); th.append(THETA1 / 0.686 * s * s)
    o = mir6.run(rows, N=N, nslot=NS, theta=np.array(th), seed=seed, dtype=torch.float32, every=2, filter_nm=FILT, avg_fs=40.0)
    per = 2 * (1 + NP * len(SC))
    for i, n in enumerate(use):
        s0 = i * per
        q = slice(s0, s0 + 2)
        for j, v in enumerate(SC):
            k = slice(s0 + 2 + 2 * NP * j, s0 + 2 + 2 * NP * (j + 1))
            d = o["dead"][k]
            lived = np.where(np.isfinite(d), d / SLOT, NS).sum()
            z, zq = o["Z"][k][:, 1:, 1], o["Z"][q][:, 1:, 1]
            e = z - np.tile(zq, (NP, 1))
            e = e[~np.isfinite(d)]
            zw, zwq = o["Zt"][k][:, 1:, 1], o["Zt"][q][:, 1:, 1]                     # V / (m K) at the walls (the plan's read without its fixed factor)
            ew = (zw - np.tile(zwq, (NP, 1)))[~np.isfinite(d)]
            out.append(dict(name=n, cells=N, filter_nm=FILT, noise=v, rows=2 * NP, slots=NS, lost=int(np.isfinite(d).sum()), row_slots_lived=float(lived), lost_per_row_slot=float(np.isfinite(d).sum() / lived), lowest_quiet=float(o["hmin"][q].min()),
                            lowest_noisy=float(o["hmin"][k][~np.isfinite(d)].min()) if (~np.isfinite(d)).any() else None, median_lowest=float(np.median(o["hmin"][k])), speed_quiet=float(o["umax"][q].max()), speed_noisy=float(o["umax"][k][~np.isfinite(d)].max()) if (~np.isfinite(d)).any() else None,
                            speed_40fs=float(o["uavg"][k][~np.isfinite(d)].max()) if (~np.isfinite(d)).any() else None, read_noise_per_quadrature=float(np.sqrt((np.abs(e) ** 2).mean() / 2)) if len(e) else None, wall_read_noise=float(np.sqrt((np.abs(ew) ** 2).mean() / 2)) if len(ew) else None, reads_wall=[[[c.real, c.imag] for c in r] for r in zw], quiet_wall=[[[c.real, c.imag] for c in r] for r in zwq], reads=[[[c.real, c.imag] for c in r] for r in z]))
            r = out[-1]
            print("%-10s %3d cells filter %2g nm noise %g: lost %d of %d rows in %d slots (%.3f per row and slot) | lowest density quiet %.3f, with noise: median %.3f | speed quiet %.3f noisy %s 40 fs %s | noise of the read %s (V at the wall %s)" % (
                n, N, FILT, v, r["lost"], r["rows"], NS, r["lost_per_row_slot"], r["lowest_quiet"], r["median_lowest"], r["speed_quiet"], "-" if r["speed_noisy"] is None else "%.3f" % r["speed_noisy"], "-" if r["speed_40fs"] is None else "%.3f" % r["speed_40fs"],
                "-" if r["read_noise_per_quadrature"] is None else "%.5f" % r["read_noise_per_quadrature"], "-" if r["wall_read_noise"] is None else "%.5f" % r["wall_read_noise"]), flush=True)
    print("   %d rows, %.0f s" % (len(rows), o["seconds"]), flush=True)
json.dump(dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(sys.argv[1], "w"), indent=1)
