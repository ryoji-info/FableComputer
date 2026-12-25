# -*- coding: utf-8 -*-
"""rows17.py (lane C, round 2): pairs of rows of 17 slots with switching bits (order of Part VI's Appendix C), noise-free and with the thermal noise of PLAN2 1.4, for several sets at once.
usage: rows17.py <in.json> <out stem> <cells per half> <seed> <float32|float64>
in.json: list of {"name", "arm": {arguments of core.arm}, "law": "M"|"G", "friction_ps": 0.85|0.40, "clocks": [..], "pairs": {"1": n, "2": m}, "kappa": 0.45 (option)}
All sets of a file have the same lengths and the same law (one batch).  Writes <stem>.npz (phasors Z of the read 1.5 and Zy of Part VI, per set [row, slot, read end]; row order: per clock the noise-free pair, then the pairs of each scale;
arm A, arm B alternate) and <stem>.json (per clock and read end: wave, margins, F, counts)."""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core2 import *            # noqa
from core2 import run, arm
import rules
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
WID = 0.686
PS = {0.85: TAU, 0.40: 1.6169}


def tau_of(ps):
    return PS.get(round(ps, 4), ps / F0)


def bits_mean(ZA, ZB, j):
    """mean phasor of bit 0 and bit 1 over the counted slots of a noise-free pair"""
    b = np.concatenate([rules.AB[:, 0], rules.AB[:, 1]])
    z = np.concatenate([ZA[1:, j], ZB[1:, j]])
    m = z[b == 0].mean(), z[b == 1].mean()
    mem = max(np.abs(z[b == 0] - m[0]).max(), np.abs(z[b == 1] - m[1]).max())
    return m[0], m[1], mem


if __name__ == "__main__":
    L = json.load(open(sys.argv[1], encoding="utf-8-sig"))
    stem, N, seed, dt = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), dict(float32=torch.float32, float64=torch.float64)[sys.argv[5]]
    rows, th, place = [], [], []
    for x in L:
        a = arm(**x["arm"])
        a["tau"], a["kappa"] = tau_of(x["friction_ps"]), x.get("kappa", 0.45)
        s = len(rows)
        for A in x["clocks"]:
            for sc in [0.0] + sum([[float(k)] * n for k, n in sorted(x.get("pairs", {}).items())], []):
                for w in (0, 1):
                    rows.append(rules.rows_of(dict(a, A=A), w))
                    th.append(THETA1 / WID * sc * sc)
        place.append(slice(s, len(rows)))
    law = L[0]["law"]
    assert all(x["law"] == law for x in L)
    o = run(rows, law=law, N=N, nslot=17, theta=np.array(th), seed=seed, dtype=dt, log=10000)
    print("%d rows, %d cells per half, %d steps per period, %.0f s, %s" % (len(rows), N, o["npp"], o["seconds"], time.strftime("%H:%M:%S")), flush=True)
    npz, res = {}, []
    for x, pl in zip(L, place):
        nm = x["name"]
        Z, Zy, um, hm, dead = [o[k][pl] for k in ("Z", "Zy", "umax", "hmin", "dead")]
        npz[nm + "_Z"], npz[nm + "_Zy"], npz[nm + "_umax"], npz[nm + "_hmin"], npz[nm + "_dead"] = Z.astype(np.complex64), Zy.astype(np.complex64), um, hm, dead
        npz[nm + "_umax_x_nm"], npz[nm + "_hmin_x_nm"] = o["umax_x_nm"][pl], o["hmin_x_nm"][pl]
        sc = sorted(x.get("pairs", {}).items())
        per = 2 * (1 + sum(n for _, n in sc))
        for c, A in enumerate(x["clocks"]):
            s = slice(c * per, (c + 1) * per)
            ZA, ZB, YA, YB = Z[s][0::2], Z[s][1::2], Zy[s][0::2], Zy[s][1::2]
            u, h, d = np.maximum(um[s][0::2], um[s][1::2]), np.minimum(hm[s][0::2], hm[s][1::2]), np.isfinite(dead[s])
            rec = dict(set=nm, clock=A, law=law, friction_ps=x["friction_ps"], kappa=x.get("kappa", 0.45), cells=N, seed=seed, speed_noise_free=float(u[0]), density_min_noise_free=float(h[0]),
                       speed_at_x_nm=[float(v) for v in o["umax_x_nm"][pl][s][:2]], density_min_at_x_nm=[float(v) for v in o["hmin_x_nm"][pl][s][:2]], lost_noise_free=int(d[:2].sum()),
                       read_1p5_minus_y=float(max(np.abs(ZA[0, 1:, :3] - YA[0, 1:, :3]).max(), np.abs(ZB[0, 1:, :3] - YB[0, 1:, :3]).max())), read_ends=[])
            for j in range(5):
                ax = rules.axes(ZA[0, 1:, j], ZB[0, 1:, j])
                z0, z1, mem = bits_mean(ZA[0], ZB[0], j)
                e = dict(read_end=READS[j], size0=float(abs(z0)), size1=float(abs(z1)), angle_deg=float(np.degrees(np.angle(z1 / z0))), wave_unequal=float(abs(z1 - z0)), memory=float(mem / abs(z1 - z0)), margin={k: float(ax[k]["m"]) for k in ax}, noise={})
                i = 1
                for k, n in sc:
                    q = slice(i, i + n)
                    i += n
                    ok = ~(d[0::2][q] | d[1::2][q])
                    e["noise"][k] = dict(rules.decide(ax, ZA[q, 1:, j][ok], ZB[q, 1:, j][ok]) if ok.any() else {}, pairs=n, pairs_that_lived=int(ok.sum()))
                rec["read_ends"].append(e)
            i = 1
            for k, n in sc:
                q = slice(i, i + n)
                i += n
                rec["noise_%s" % k] = dict(speed=float(u[q].max()), density_min=float(h[q].min()), rows_lost=int(d[0::2][q].sum() + d[1::2][q].sum()), rows=2 * n)
            e = rec["read_ends"][1]
            print("%-12s clock %.3f: wave %.4f sizes %.3f %.3f angle %.1f memory %.4f margins %.4f %.4f %.4f | speed %.4f (at %.0f, %.0f nm) lowest density %.4f (at %.0f, %.0f nm)%s" % (
                nm, A, e["wave_unequal"], e["size0"], e["size1"], e["angle_deg"], e["memory"], *(e["margin"][k] for k in ("SUM", "CARRY", "OR")), rec["speed_noise_free"], *rec["speed_at_x_nm"], rec["density_min_noise_free"], *rec["density_min_at_x_nm"],
                "".join(" | noise %s: F %s wrong %s lost %d of %d, speed %.3f density %.3f" % (k, " ".join("%.2f" % e["noise"][k][p]["F"] if p in e["noise"][k] else "-" for p in ("SUM", "CARRY", "OR")), "/".join(str(e["noise"][k][p]["wrong"]) if p in e["noise"][k] else "-" for p in ("SUM", "CARRY", "OR")),
                                                                                                rec["noise_%s" % k]["rows_lost"], 2 * n, rec["noise_%s" % k]["speed"], rec["noise_%s" % k]["density_min"]) for k, n in sc)), flush=True)
            res.append(rec)
    json.dump(dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), input=L, cells=N, seed=seed, dtype=sys.argv[5], steps_per_period=o["npp"], seconds=o["seconds"], results=res), open(stem + ".json", "w"), indent=1)
    np.savez_compressed(stem + ".npz", **npz)
    print("done", time.strftime("%H:%M:%S"))
