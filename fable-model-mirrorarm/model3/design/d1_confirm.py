# -*- coding: utf-8 -*-
"""d1_confirm.py (lane C, round 3): as d1_pairs.py, but the rows of both friction times in one run, for the third digit of the nominal clocks of A85S.
usage: d1_confirm.py <out stem> <cells> <friction>:<clock> [...]"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core3 import *            # noqa
from core3 import run3, ladder, A85S, TAUS
import rules
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
RE = (38.864, 42.864, 46.864)
stem, N = sys.argv[1], int(sys.argv[2])
ds = []
for v in sys.argv[3:]:
    ps, A = [float(q) for q in v.split(":")]
    ds.append(dict(A85S, A=A, tau=TAUS[ps], ps=ps))
rows = sum([[rules.rows_of(d, w) for w in (0, 1)] for d in ds], [])
o = run3(rows, N=N, nslot=17, reads=RE, log=20000)
level = rules.AB.sum(1)
bits = np.r_[rules.AB[:, 0], rules.AB[:, 1]]
res = []
for i, d in enumerate(ds):
    Z = o["Zs"][2 * i:2 * i + 2]
    u, h = o["umax"][2 * i:2 * i + 2], o["hmin"][2 * i:2 * i + 2]
    rec = dict(arm="A85S", friction_ps=d["ps"], clock=d["A"], cells_per_half=N, speed=float(u.max()), speed_at_nm=float(o["umax_x_nm"][2 * i + int(u.argmax())]), density_min=float(h.min()), density_min_at_nm=float(o["hmin_x_nm"][2 * i + int(h.argmin())]),
               lost=int(np.isfinite(o["dead"][2 * i:2 * i + 2]).sum()), read_ends=[])
    for j, r in enumerate(RE):
        L = ladder(Z[0, 1:, j] + Z[1, 1:, j], level)
        z = np.r_[Z[0, 1:, j], Z[1, 1:, j]]
        m0, m1 = z[bits == 0].mean(), z[bits == 1].mean()
        rec["read_ends"].append(dict(read_end=r, wave=float(abs(m1 - m0)), size0=float(abs(m0)), size1=float(abs(m1)), angle_deg=float(np.degrees(np.angle(m1 / m0))), memory=float(max(np.abs(z[bits == 0] - m0).max(), np.abs(z[bits == 1] - m1).max()) / abs(m1 - m0)),
                                     P0=[float(m0.real), float(m0.imag)], P1=[float(m1.real), float(m1.imag)], theta_deg=float(np.degrees(L["theta"])), thresholds=[float(v) for v in L["c"]], margins=[float(v) for v in L["m"]], all_right=bool(L["m"].min() > 0)))
    e = rec["read_ends"][1]
    rec["admissible"] = bool(e["all_right"] and rec["speed"] <= 0.36 and rec["density_min"] >= 0.45 and rec["lost"] == 0)
    res.append(rec)
    print("A85S %.2f ps clock %.3f, %d cells: wave %.4f margins %s | speed %.5f (%.0f nm) density %.5f (%.0f nm) %s" % (d["ps"], d["A"], N, e["wave"], " ".join("%.4f" % v for v in e["margins"]), rec["speed"], rec["speed_at_nm"], rec["density_min"], rec["density_min_at_nm"], "admissible" if rec["admissible"] else "not admissible"), flush=True)
np.savez_compressed(stem + ".npz", Zs=o["Zs"], umax=o["umax"], hmin=o["hmin"], clocks=[d["A"] for d in ds], ps=[d["ps"] for d in ds])
json.dump(dict(made_by="d1_confirm.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), argv=sys.argv[1:], steps_per_period=o["npp"], seconds=o["seconds"], results=res), open(stem + ".json", "w", encoding="utf-8"), indent=1)
print("%d rows, %d steps per period, %.0f s, done %s" % (len(rows), o["npp"], o["seconds"], time.strftime("%H:%M:%S")))
