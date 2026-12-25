# -*- coding: utf-8 -*-
"""noisy4.py: noisy2.py on mir4.py, with FILTER_NM (environment) as the width of the smoothing of the random numbers along x.
C3, second sitting: rows of 17 slots with thermal noise in this lane's own program (mir3.py), several clocks of a set at once (lane C).  Not a run of lanes A or B.
usage: noisy2.py <in.json> <out stem> <cells per half> <seed> <float32|float64>
in.json: list of {"name", "geom": "mirror"|"quarter", "design" (mirror) or "row" (quarter), "clocks": [...], "pairs": n, "scales": [1, 2]}
Read: V = m K (h - h_ref) - (m/h_s) P over m K + (m/h_s) nu^ s (exact at every level of the outer S gates; the plan's divisor m (K + nu^ s) is the same at h_s = 1).  Quarter cell: density form of the source end, no
random stress within 15 nm of it (plan, part A).  W = 0.686 um; scale n multiplies the noise amplitudes.  Writes <stem>.json and <stem>.npz (all phasors, both reads)."""
import json, os, sys, time
import numpy as np
import torch
torch.set_num_threads(int(os.environ.get("LANE_THREADS", "1")))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from des import *            # noqa
import mir4 as mir3, rules

L = json.load(open(sys.argv[1]))
stem, N, seed = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
dt = dict(float32=torch.float32, float64=torch.float64)[sys.argv[5]]
WID = 0.686
NH = NU0 * 1j * W0 / (1 + 1j * W0 * TEE)
bits = np.array(SEQ)
res, npz, t0 = [], {}, time.time()
rows, th, place = [], [], []                                                # all sets of the file in one batch (same geometry)
for x in L:
    assert x["geom"] == L[0]["geom"]
    start = len(rows)
    for A in x["clocks"]:
        base = row_of(dict(x["design"], A=A)) if x["geom"] == "mirror" else dict(x["row"], A=A)
        for sc in [0.0] + sum([[s] * x["pairs"] for s in x["scales"]], []):
            for arm in (0, 1):
                rows.append(rules.rows_of(base, arm))
                th.append(THETA1 / WID * sc * sc)
    place.append(slice(start, len(rows)))
O = mir3.run(rows, N=N, geom=L[0]["geom"], nslot=17, theta=np.array(th), seed=seed, dtype=dt, every=2, quiet_nm=0.0 if L[0]["geom"] == "mirror" else 15.0, avg_fs=40.0, log=10000, filter_nm=float(os.environ.get("FILTER_NM", "0")))
print("%d rows, %d cells per half, %d steps per period, %.0f s" % (len(rows), N, O["npp"], O["seconds"]), flush=True)
for x, pl in zip(L, place):
    geom, NP, SC = x["geom"], x["pairs"], x["scales"]
    o = {k: O[k][pl] for k in ("Z", "Zt", "umax", "uavg", "hmin", "dead")}
    rows = list(range(pl.stop - pl.start))
    lv = (x["design"].get("So", [0.0, 0.0]) if geom == "mirror" else [0.0, 0.0])
    f = np.array([1 / (1 + NH / (float(K_of(1 + v, G_S)) * (1 + v))) for v in lv])
    Z = o["Zt"].copy()
    per = 2 * (1 + NP * len(SC))
    arm = np.arange(len(rows)) % 2
    Z *= f[bits[:, arm].T][:, :, None]
    npz[x["name"] + "_Z"], npz[x["name"] + "_y"] = Z.astype(np.complex64), o["Z"].astype(np.complex64)
    for k in ("umax", "uavg", "hmin", "dead"):
        npz[x["name"] + "_" + k] = o[k]
    for c, A in enumerate(x["clocks"]):
        s0 = slice(c * per, (c + 1) * per)
        ZA, ZB, YA, YB = Z[s0][0::2], Z[s0][1::2], o["Z"][s0][0::2], o["Z"][s0][1::2]
        um, ua, dead = [np.maximum(v[s0][0::2], v[s0][1::2]) for v in (o["umax"], o["uavg"], np.isfinite(o["dead"]).astype(float))]
        rec = dict(set=x["name"], clock=A, cells=N, pairs=NP, seed=seed, speed_quiet=float(um[0]), speed_quiet_40fs=float(ua[0]), largest_difference_read_minus_y=float(max(np.abs(ZA[0, 1:] - YA[0, 1:]).max(), np.abs(ZB[0, 1:] - YB[0, 1:]).max())), read_ends=[])
        b = np.concatenate([rules.AB[:, 0], rules.AB[:, 1]])
        for j in range(5):
            ax = rules.axes(ZA[0, 1:, j], ZB[0, 1:, j])
            z = np.concatenate([ZA[0, 1:, j], ZB[0, 1:, j]])
            z0, z1 = z[b == 0].mean(), z[b == 1].mean()
            e = dict(read=READS[j], size0=float(abs(z0)), size1=float(abs(z1)), angle_deg=float(np.degrees(np.angle(z1 / z0))), wave_unequal=float(abs(z1 - z0)), margin={k: float(ax[k]["m"]) for k in ax}, noise={})
            for i, sc in enumerate(SC):
                s = slice(1 + i * NP, 1 + (i + 1) * NP)
                ok = dead[s] == 0
                q = rules.decide(ax, ZA[s, 1:, j][ok], ZB[s, 1:, j][ok])
                dd = np.concatenate([ZA[s, 1:, j][ok] - ZA[0, 1:, j], ZB[s, 1:, j][ok] - ZB[0, 1:, j]], 1) * np.exp(-1j * np.angle(z1 - z0))
                q["one_arm"] = {"bit%d" % v: dict(along=float(np.sqrt((dd[:, b == v].real ** 2).mean())), across=float(np.sqrt((dd[:, b == v].imag ** 2).mean()))) for v in (0, 1)}
                e["noise"]["%g" % sc] = q
            rec["read_ends"].append(e)
        for i, sc in enumerate(SC):
            s = slice(1 + i * NP, 1 + (i + 1) * NP)
            rec["speeds_%g" % sc] = dict(largest=float(um[s].max()), largest_40fs=float(ua[s].max()), rows_failed=int(dead[s].sum()))
        e = rec["read_ends"][1]
        q = e["noise"]["%g" % SC[0]]
        print("%-6s A %.3f: D %.4f margins %.4f %.4f %.4f | speed quiet %.4f, noisy %.3f, 40 fs %.3f, failed %d | noise %g at 42.864: spread %.5f %.5f %.5f F %.2f %.2f %.2f wrong %d %d %d of %d | one arm along the axis %.5f %.5f across %.5f %.5f" % (
            x["name"], A, e["wave_unequal"], *(e["margin"][k] for k in ("SUM", "CARRY", "OR")), rec["speed_quiet"], rec["speeds_%g" % SC[0]]["largest"], rec["speeds_%g" % SC[0]]["largest_40fs"], rec["speeds_%g" % SC[0]]["rows_failed"], SC[0],
            *(q[k]["spread"] for k in ("SUM", "CARRY", "OR")), *(q[k]["F"] for k in ("SUM", "CARRY", "OR")), *(q[k]["wrong"] for k in ("SUM", "CARRY", "OR")), 16 * NP, *(q["one_arm"]["bit%d" % v]["along"] for v in (0, 1)), *(q["one_arm"]["bit%d" % v]["across"] for v in (0, 1))), flush=True)
        res.append(rec)

    json.dump(dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), cells=N, seed=seed, dtype=sys.argv[5], results=res), open(stem + ".json", "w"), indent=1)
    np.savez_compressed(stem + ".npz", **npz)

