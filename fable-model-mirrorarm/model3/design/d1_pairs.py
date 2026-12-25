# -*- coding: utf-8 -*-
"""d1_pairs.py (lane C, round 3): noise-free pairs of rows of 17 slots with switching bits (order of Part VI's Appendix C, rows A and B) for the strip arm A85S and the arm A85, at a list of clocks, read by the ladder read of PLAN3 1.1.
usage: d1_pairs.py <out stem> <friction ps> <cells> <float32|float64> <A85S clock> [...] [A85:<clock> ...]"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core3 import *            # noqa
from core3 import run3, ladder, A85, A85S, TAUS
import rules
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
RE = (38.864, 42.864, 46.864)


def pair_rows(d):
    return [rules.rows_of(d, w) for w in (0, 1)]


if __name__ == "__main__":
    stem, ps, N, dt = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), dict(float32=torch.float32, float64=torch.float64)[sys.argv[4]]
    ds = [dict(A85, A=float(v[4:])) if v.startswith("A85:") else dict(A85S, A=float(v)) for v in sys.argv[5:]]
    rows = sum([pair_rows(d) for d in ds], [])
    o = run3(rows, N=N, nslot=17, reads=RE, tau=TAUS[ps], dtype=dt, log=20000)
    level = rules.AB.sum(1)
    res = []
    for i, d in enumerate(ds):
        s = bool(d.get("strip"))
        Z = (o["Zs"] if s else o["Z"])[2 * i:2 * i + 2]
        u, h = o["umax"][2 * i:2 * i + 2], o["hmin"][2 * i:2 * i + 2]
        rec = dict(arm="A85S" if s else "A85", friction_ps=ps, clock=d["A"], cells_per_half=N, speed=float(u.max()), speed_at_nm=float(o["umax_x_nm"][2 * i + int(u.argmax())]), density_min=float(h.min()), density_min_at_nm=float(o["hmin_x_nm"][2 * i + int(h.argmin())]),
                   lost=int(np.isfinite(o["dead"][2 * i:2 * i + 2]).sum()), read_ends=[])
        bits = np.r_[rules.AB[:, 0], rules.AB[:, 1]]
        for j, r in enumerate(RE):
            V = Z[0, 1:, j] + Z[1, 1:, j]
            L = ladder(V, level)
            z = np.r_[Z[0, 1:, j], Z[1, 1:, j]]
            m0, m1 = z[bits == 0].mean(), z[bits == 1].mean()
            rec["read_ends"].append(dict(read_end=r, wave=float(abs(m1 - m0)), size0=float(abs(m0)), size1=float(abs(m1)), angle_deg=float(np.degrees(np.angle(m1 / m0))), memory=float(max(np.abs(z[bits == 0] - m0).max(), np.abs(z[bits == 1] - m1).max()) / abs(m1 - m0)),
                                         P0=[float(m0.real), float(m0.imag)], P1=[float(m1.real), float(m1.imag)], theta_deg=float(np.degrees(L["theta"])), thresholds=[float(v) for v in L["c"]], margins=[float(v) for v in L["m"]], all_right=bool(L["m"].min() > 0)))
        e = rec["read_ends"][1]
        rec["admissible"] = bool(e["all_right"] and rec["speed"] <= 0.36 and rec["density_min"] >= 0.45 and rec["lost"] == 0)
        res.append(rec)
        print("%-4s %.2f ps clock %.3f, %d cells: wave %.4f (%.4f, %.4f at the other read ends) sizes %.4f %.4f angle %.2f memory %.4f margins %s theta %.1f | speed %.4f (%.0f nm) density %.4f (%.0f nm) %s" % (
            rec["arm"], ps, d["A"], N, e["wave"], rec["read_ends"][0]["wave"], rec["read_ends"][2]["wave"], e["size0"], e["size1"], e["angle_deg"], e["memory"], " ".join("%.4f" % v for v in e["margins"]), e["theta_deg"], rec["speed"], rec["speed_at_nm"], rec["density_min"], rec["density_min_at_nm"], "admissible" if rec["admissible"] else "not admissible"), flush=True)
    np.savez_compressed(stem + ".npz", Z=o["Z"], Zs=o["Zs"], umax=o["umax"], hmin=o["hmin"], clocks=[d["A"] for d in ds], strip=[bool(d.get("strip")) for d in ds])
    json.dump(dict(made_by="d1_pairs.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), argv=sys.argv[1:], steps_per_period=o["npp"], seconds=o["seconds"], results=res), open(stem + ".json", "w", encoding="utf-8"), indent=1)
    print("%d rows, %d steps per period, %.0f s, done %s" % (len(rows), o["npp"], o["seconds"], time.strftime("%H:%M:%S")))
