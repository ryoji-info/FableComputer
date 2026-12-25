# -*- coding: utf-8 -*-
"""C2/C3, second sitting: where and how low does the density go, with and without thermal noise, and does it depend on the grid?  Held bits, two slots, W = 0.686 um (lane C).
usage: lowest.py <out.json> <cells per half> <noise rows per case> <seed> [filter_nm] [noise scale]"""
import json, os, sys, time
import numpy as np
import torch
torch.set_num_threads(int(os.environ.get("LANE_THREADS", "1")))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from des import *            # noqa
import mir4

N, NR, seed = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
FILT = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
SCALE = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
C = [255.0, 50.0, 110.0]
CASES = [("MC1", 0.120, dict(Si=(-0.5, 1.0), So=(1.0, 0.1))), ("MC1", 0.155, dict(Si=(-0.5, 1.0), So=(1.0, 0.1))), ("MC2", 0.165, dict(Si=(-0.3, 0.5), So=(0.5, 0.05)))]
rows, th, tag = [], [], []
for n, A, lv in CASES:
    for b in (0, 1):
        for r in range(NR + 1):
            rows.append(row_of(dict(A=A, clock=dict(T=1.0), Si=[lv["Si"][b]] * 2, So=[lv["So"][b]] * 2, len=C, gc=0.8248, lc=250.0, form="V")))
            rows[-1].update(Si=lv["Si"][b], SoL=lv["So"][b], SoR=lv["So"][b])
            th.append(0.0 if r == 0 else THETA1 / 0.686 * SCALE ** 2)
            tag.append((n, A, b, r))
low = {}


def trace(t, h, q, P, s0, c0):
    if t < SLOT:
        return
    if "h" not in low:
        low["h"], low["s"], low["ss"], low["n"] = h.clone(), torch.zeros_like(h), torch.zeros_like(h), 0
    low["h"] = torch.minimum(low["h"], h)


o = mir4.run(rows, N=N, nslot=2, theta=np.array(th), seed=seed, dtype=torch.float32, every=1, trace=trace, filter_nm=FILT)
x = (np.arange(2 * N) + 0.5) / N * 415.0 - 415.0
H = low["h"].numpy()
out = []
for n, A, lv in CASES:
    for b in (0, 1):
        i = [k for k, t in enumerate(tag) if t[:3] == (n, A, b)]
        q, z = i[0], i[1:]
        p = H[z]
        m = p.min(1)
        at = np.abs(x[p.argmin(1)])
        lost = np.isfinite(o["dead"][z])
        rec = dict(set=n, clock=A, bit=b, cells=N, filter_nm=FILT, scale=SCALE, quiet_lowest=float(H[q].min()), quiet_at_nm=float(abs(x[H[q].argmin()])), noisy_lowest=m.tolist(), noisy_at_nm=at.tolist(), rows_lost=int(lost.sum()), rows=len(z), quiet_profile=H[q].tolist(), noisy_mean_profile=p[~lost].mean(0).tolist() if (~lost).any() else None)
        out.append(rec)
        print("%s A %.3f bit %d, %3d cells, filter %g nm, noise %g: lowest density without noise %.3f at %.0f nm from the middle; with noise: median %.3f, lowest %.3f, places (nm) %s, lost %d of %d" % (
            n, A, b, N, FILT, SCALE, rec["quiet_lowest"], rec["quiet_at_nm"], float(np.median(m)), float(m.min()), " ".join("%.0f" % v for v in np.sort(at)[:: max(1, len(at) // 8)]), rec["rows_lost"], len(z)), flush=True)
print("%.0f s" % o["seconds"])
json.dump(out, open(sys.argv[1], "w"), indent=1)
