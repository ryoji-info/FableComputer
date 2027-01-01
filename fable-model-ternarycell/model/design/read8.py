# -*- coding: utf-8 -*-
"""read8.py (lane design): reads the design program's own arm rows (rows\\*.npz, batch8.py) by the rules of PLAN8 1.3: no arm row twice inside one read, theta and s from the held states without noise (tables8.json, 100 cells per half).
The output without noise of a read is built from the held table (T0: histories and clock changes leave less than 0.002 steps, a changed weight 0.002).
Usage: python read8.py <out.json> [set ...]      as a module: load(name, test, scale), counts(...)"""
import glob
import json
import math
import os
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sets8 import fr                                                                 # noqa
J = 1


def tab(ps):
    return json.load(open(os.path.join(HERE, "tables8.json")))["%.2f_100" % ps]


def load(name, test, scale, read=J):
    """arrays [group, cell, arm, slot 1..16] of y (one read end), g, hi, t, q, eps [group, cell, arm]; groups in order without gaps"""
    fs = sorted(glob.glob(os.path.join(HERE, "rows", "%s_t%d_s%g_g*.npz" % (name, test, scale))))
    D, um, hm, lost = {}, 0.0, 9.0, 0
    for f in fs:
        z = np.load(f)
        um, hm, lost = max(um, z["umax"].max()), min(hm, z["hmin"].min()), lost + int(np.isfinite(z["dead"]).sum())
        for i in range(len(z["group"])):
            D[(int(z["group"][i]), int(z["cell"][i]) - 1, int(z["arm"][i]))] = (z["y"][i, 1:, read], z["g"][i, 1:], z["hi"][i, 1:], z["t"][i, 1:], z["q"][i, 1:], z["eps"][i])
    G = sorted({k[0] for k in D})
    a = lambda j: np.array([[[D[(g, c, r)][j] for r in (0, 1)] for c in range(16)] for g in G])
    return dict(groups=G, y=a(0), g=a(1), hi=a(2), t=a(3)[:, :, 0], q=a(4)[:, :, 0], eps=a(5), umax=float(um), hmin=float(hm), lost=lost)


def join(a, K):
    """a [group, cell, slot] -> sums over K cells [read rows, slot]"""
    G = a.shape[0]
    if K <= 16:
        return a.reshape(G * (16 // K), K, 16).sum(1)
    m = K // 16
    return a[:G // m * m].reshape(G // m, m * 16, 16).sum(1)


def reads(name, d, ps):
    """per cell and slot: read z (complex, steps), the same without noise z0, count value c (in the unit of the set), nonzero trits"""
    t = tab(ps)
    s, th = t["step"], math.radians(t["theta_deg"])
    typ = name[:-3]
    z = d["y"].sum(2) * np.exp(-1j * th) / s                                            # P + N
    ag, sg = np.abs(d["g"][:, :, 0]), np.sign(d["g"][:, :, 0])
    c = t["clock_sizes"]
    u, w = PchipInterpolator(c["g"], c["u"]), PchipInterpolator(c["g"], c["w"])
    z0 = d["t"] * sg * (u(ag) + 1j * w(ag))
    if typ == "U":
        E = [-0.02, -0.01, 0.0, 0.01, 0.02]
        ia = np.round((d["eps"] + 0.02) / 0.01).astype(int)
        Dt = np.array([[complex(*q) for q in t["eps_arm"][k]] for k in "LH"])           # [level set, eps]
        e = np.where(d["hi"] == 1, Dt[1][ia][..., None], Dt[0][ia][..., None])
        z0 = z0 + sg * (e[:, :, 0] - e[:, :, 1])
    val = d["q"] / 3.0 if typ.startswith("B2") else d["q"].astype(float)
    return z, z0, d["t"] * val, (d["t"] != 0).astype(int)


def counts(name, d, ps, Ks):
    typ = name[:-3]
    f = 3.0 if typ.startswith("B2") else 1.0
    z, z0, c, n = reads(name, d, ps)
    out = []
    for K in Ks:
        Z, Z0, C, N = (join(x, K) for x in (z, z0, c, n))
        if Z.size == 0:
            continue
        v, v0, C = Z.real * f, Z0.real * f, C * f
        r = dict(K=K, reads=int(v.size), rms_v_minus_c=float(np.sqrt(((v - C) ** 2).mean())), mean_v_minus_c=float((v - C).mean()), largest=float(np.abs(v - C).max()), spread=float(np.sqrt(((v - v0) ** 2).mean())))
        r["across_rms"] = float(np.sqrt(((Z.imag - Z0.imag) ** 2).mean()) * f)
        r["F_plain"], r["F_parity"] = 0.5 / r["spread"], 1.0 / r["spread"]
        r["chance_error"] = 1 / math.sqrt(2 * v.size)
        if typ == "A8":
            r["ratio_dB"] = float(10 * np.log10((C ** 2).mean() / ((v - C) ** 2).mean()))
        else:
            r["wrong_plain"] = int((np.floor(v + 0.5) != np.round(C)).sum())
            r["wrong_plain_noise_free"] = int((np.floor(v0 + 0.5) != np.round(C)).sum())
            ok = np.floor(v + 0.5) == np.round(C)
            r["lowest_right_plain"] = float(((0.5 - np.abs(v - C))[ok]).min() / 0.5)
            if typ in ("R-SG", "U", "S-SG", "B2-SG"):
                dec = N - 2 * np.floor((N - v) / 2 + 0.5)
                r["wrong_parity"] = int((np.round(dec) != np.round(C)).sum())
                dec0 = N - 2 * np.floor((N - v0) / 2 + 0.5)
                r["wrong_parity_noise_free"] = int((np.round(dec0) != np.round(C)).sum())
                r["lowest_right_parity"] = float((1 - np.abs(v - C))[np.round(dec) == np.round(C)].min())
        out.append(r)
    return out


if __name__ == "__main__":
    res = {}
    names = sys.argv[2:] or sorted({os.path.basename(f).split("_t")[0] for f in glob.glob(os.path.join(HERE, "rows", "*.npz"))})
    for nm in names:
        for test in (0, 1):
            for sc in (0.0, 1.0, 2.0):
                if not glob.glob(os.path.join(HERE, "rows", "%s_t%d_s%g_g*.npz" % (nm, test, sc))):
                    continue
                d = load(nm, test, sc)
                ps = fr(nm)
                # noise of one arm by state, along the axis, from the rows
                t = tab(ps)
                th, s = math.radians(t["theta_deg"]), t["step"]
                c = counts(nm, d, ps, (1, 2, 4, 8, 16, 32, 64, 128))
                res["%s_t%d_s%g" % (nm, test, sc)] = dict(groups=len(d["groups"]), arm_rows=int(d["y"].shape[0] * 32), umax=d["umax"], hmin=d["hmin"], lost=d["lost"], per_K=c)
                print("%s, scale %g, %d groups, lost %d, speed %.3f, density %.3f" % (nm, sc, len(d["groups"]), d["lost"], d["umax"], d["hmin"]))
                for r in c:
                    print("   K %3d, %6d reads: spread %.5f (chance %.1f %%), F_plain %6.2f, F_parity %6.2f, rms of v - c %.4f, mean %+.4f, largest %.3f" % (r["K"], r["reads"], r["spread"], 100 * r["chance_error"], r["F_plain"], r["F_parity"], r["rms_v_minus_c"], r["mean_v_minus_c"], r["largest"]) + (
                        "; %.2f dB" % r["ratio_dB"] if "ratio_dB" in r else "; wrong plain %d (without noise %d)%s" % (r["wrong_plain"], r["wrong_plain_noise_free"], ", parity %d (%d)" % (r["wrong_parity"], r["wrong_parity_noise_free"]) if "wrong_parity" in r else "")))
    json.dump(res, open(sys.argv[1], "w"), indent=1)
