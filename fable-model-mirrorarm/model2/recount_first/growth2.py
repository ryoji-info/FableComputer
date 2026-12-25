# -*- coding: utf-8 -*-
"""growth2.py - step 6: growth rates, onsets and one-slot gains of stage B, parts B2 and B3, from the stored phasors alone.
Reads b_B2.json, b_B3_*.json, b_known.json (phasors only: Z..., Y...).  Writes stageB_recount.json.
stageB_first.json is not opened here.

Rate per ps = slope of ln|Z| over the carrier periods 20 to 39 (ROWS_B.md; one carrier period = 1.0000 ps).
Beside it a second estimate that also holds when the wave is not in step with the pump: the phasors of a linear motion with real
coefficients obey Z[k+n] = c1 Z[k+n-1] + ... + cn Z[k] with real c; the largest root in size gives the rate."""
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
J = lambda n: json.load(open(os.path.join(F, n), encoding="utf-8"))
F0 = 0.247350
PERIOD_PS = (1 / F0) * 0.24735                                                    # time unit 0.24735 ps


def cz(z):
    return np.array([np.nan if v is None else v for v in z[0]], float) + 1j * np.array([np.nan if v is None else v for v in z[1]], float)


def slope(z, a, b):
    """least squares line through ln|z[k]|, k = a ... b; returns slope per ps and the largest distance of a point from the line"""
    k = np.arange(a, b + 1)
    y = np.log(np.abs(z[a:b + 1]))
    if not np.isfinite(y).all():
        return None, None
    M = np.stack([k * PERIOD_PS, np.ones(len(k))], 1)
    c, *_ = np.linalg.lstsq(M, y, rcond=None)
    return float(c[0]), float(np.abs(M @ c - y).max())


def powers(z, a, b, n):
    """real linear recurrence of order n over the periods a ... b, each equation divided by the size of its terms; largest root"""
    rows, rhs = [], []
    for k in range(a, b - n + 1):
        w = 1 / np.abs(z[k:k + n + 1]).max()
        for part in (np.real, np.imag):
            rows.append(part(z[k:k + n]) * w)
            rhs.append(part(z[k + n]) * w)
    c, *_ = np.linalg.lstsq(np.array(rows), np.array(rhs), rcond=1e-12)
    r = np.roots(np.concatenate([[1.0], -c[::-1]]))
    r = r[np.argsort(-np.abs(r))]
    res = float(np.sqrt(np.mean((np.array(rows) @ c - np.array(rhs)) ** 2)))
    lam = r[0]
    return float(math.log(abs(lam)) / PERIOD_PS), float(abs(np.angle(lam)) / (2 * math.pi)), res


def crossing(x, y):
    """first x where y goes through 0 from below: inverse interpolation with a cubic through the four nearest points and with a
    straight line; None if it does not cross"""
    x, y = np.array(x, float), np.array(y, float)
    for i in range(len(x) - 1):
        if y[i] < 0 <= y[i + 1]:
            lin = x[i] - y[i] * (x[i + 1] - x[i]) / (y[i + 1] - y[i])
            lo = max(0, min(i - 1, len(x) - 4))
            idx = np.arange(lo, min(lo + 4, len(x)))
            c = np.polyfit(x[idx] - lin, y[idx], len(idx) - 1)
            r = [v.real for v in np.roots(c) if abs(v.imag) < 1e-9 and x[i] <= v.real + lin <= x[i + 1]]
            cub = float(r[0] + lin) if r else float(lin)
            return cub, float(lin), i
    return None, None, None


out = dict(code="first", made_by="recount", time=time.strftime("%Y-%m-%d %H:%M:%S"), what="growth rates and one-slot gains from the stored phasors", B2=[], B3=[])
print("one carrier period = %.7f ps" % PERIOD_PS)
b2 = J("b_B2.json")["rows"]
cases = {}
for r in b2:
    cases.setdefault((r["law"], r["friction_ps"], r["R_ohm_um"], r["source_end"]), []).append(r)
for key, rows in cases.items():
    ent = dict(law=key[0], friction_ps=key[1], R_ohm_um=key[2], source_end=key[3], rows=[])
    print("\nB2  law %s, %.2f ps, R = %g ohm um, source end '%s'" % key)
    for r in rows:
        zs, zw = cz(r["Z_sine_start"]), cz(r["Z_wave_start"])
        s1, d1 = slope(zs, 20, 39)
        s2, d2 = slope(zw, 20, 39)
        p2 = powers(zw, 0, 19, 2)
        p3 = powers(zs, 10, 39, 3)
        f = r["run_from_rest"]
        zr = cz(f["Z"]) if f else None
        fr = None
        if f and not f["lost"] and np.isfinite(zr).all():
            sz = np.abs(zr)
            good = np.nonzero((sz > 1e-7) & (sz < 0.02))[0]                     # neither the floor nor a size where the wave acts on the pump
            hi = 78 if (sz[20:] > 1e-7).all() else int(np.nonzero(sz[20:] <= 1e-7)[0][0]) + 19
            hi2 = hi if (sz[20:hi + 1] < 0.02).all() else int(np.nonzero(sz[20:hi + 1] >= 0.02)[0][0]) + 19
            if hi2 - 20 >= 8:
                fr = (slope(zr, 20, hi2)[0], 20, hi2)
        ent["rows"].append(dict(p=r["p"], rate_per_ps=s1, largest_distance_from_the_line=d1, rate_wave_start=s2, distance_wave_start=d2, rate_two_powers=p2[0],
                                turns_per_period=p2[1], misfit_two_powers=p2[2], rate_three_powers_sine_start=p3[0], turns_three_powers=p3[1], rate_from_rest=fr[0] if fr else None,
                                periods_from_rest=fr[1:] if fr else None, umax=r["umax"], density_min=r["density_min"], lost_state=r["lost_state"],
                                lost_from_rest=f["lost"] if f else None))
        q = ent["rows"][-1]
        # which one counts: the line, where the points lie on it; otherwise the powers
        q["in_step"] = bool(d1 is not None and d1 < 0.02)
        q["rate_counted"] = s1 if q["in_step"] else p2[0]
        print("   p %.2f  line %s (points within %s)  other start %s  two powers %+.4f (turns %.3f, misfit %.1e)  three powers %+.4f  from rest %s   umax %.4f  lost %s"
              % (r["p"], "%+.4f" % s1, "%.4f" % d1, "%+.4f" % s2, p2[0], p2[1], p2[2], p3[0], "-" if not fr else "%+.4f (periods %d-%d)" % fr, r["umax"], (r["lost_state"], f["lost"] if f else None)))
    x = [q["p"] for q in ent["rows"]]
    y = [q["rate_counted"] for q in ent["rows"]]
    c, l, i = crossing(x, y)
    ent["onset_p"], ent["onset_p_straight_line"] = c, l
    if c is not None:
        um = [q["umax"] for q in ent["rows"]]
        idx = np.arange(max(0, min(i - 1, len(x) - 4)), max(0, min(i - 1, len(x) - 4)) + 4)
        ent["umax_at_onset"] = float(np.polyval(np.polyfit(np.array(x)[idx] - c, np.array(um)[idx], 3), 0.0))
        print("   onset at p = %.4f (cubic through four points), %.4f (straight line); speed there %.4f" % (c, l, ent["umax_at_onset"]))
    else:
        ent["umax_at_onset"] = None
        print("   no onset up to p = %.2f; largest rate %+.4f at p = %.2f, speed there %.4f" % (x[-1], max(y), x[int(np.argmax(y))], ent["rows"][int(np.argmax(y))]["umax"]))
    out["B2"].append(ent)

for cell in ("run_B", "cell_W", "law_G_closed"):
    d = J("b_B3_%s.json" % cell)
    for l in d["laws"]:
        ent = dict(cell=cell, law=l["law"], rates=[], one_slot=[])
        print("\nB3  %s, law %s" % (cell, l["law"]))
        for r in l["rates"]:
            zs, zw = cz(r["Z_sine_start"]), cz(r["Z_wave_start"])
            s1, d1 = slope(zs, 20, 39)
            s2, d2 = slope(zw, 20, 39)
            p2 = powers(zw, 0, 19, 2)
            p3 = powers(zs, 10, 39, 3)
            q = dict(scale=r["scale"], rate_per_ps=s1, largest_distance_from_the_line=d1, rate_wave_start=s2, rate_two_powers=p2[0], turns_per_period=p2[1], misfit_two_powers=p2[2],
                     rate_three_powers_sine_start=p3[0], umax=r["umax"], density_min=r["density_min"], in_step=bool(d1 < 0.02))
            q["rate_counted"] = s1 if q["in_step"] else p2[0]
            ent["rates"].append(q)
            print("   rate at scale %.2f: line %+.4f (points within %.4f), other start %+.4f, two powers %+.4f (turns %.3f, misfit %.1e), three powers %+.4f; umax %.4f" %
                  (r["scale"], s1, d1, s2, p2[0], p2[1], p2[2], p3[0], r["umax"]))
        for r in l["one_slot"]:
            Y = np.array([cz(y) for y in r["Y"]])
            Yr, Yl = np.array([cz(y) for y in r["Y_right"]]), np.array([cz(y) for y in r["Y_left"]])
            odd = np.abs(Y - (Yr - Yl) / 2).max()
            k = [i for i, t in enumerate(r["read_ends_after_the_start_of_the_slot"]) if abs(t - 38.864) < 1e-6][0]
            resp = [(Y[1, k] - Y[0, k]) / r["input_a"], (Y[2, k] - Y[0, k]) / r["input_a"]]
            sv = np.linalg.svd(np.array([[z.real for z in resp], [z.imag for z in resp]]), compute_uv=False)
            # the largest over the read periods of the window as well, for information
            every = [float(np.linalg.svd(np.array([[((Y[i, j] - Y[0, j]) / r["input_a"]).real for i in (1, 2)], [((Y[i, j] - Y[0, j]) / r["input_a"]).imag for i in (1, 2)]]),
                                         compute_uv=False)[0]) for j in range(Y.shape[1])]
            ent["one_slot"].append(dict(scale=r["scale"], input_a=r["input_a"], gain_largest=float(sv[0]), gain_smallest=float(sv[1]), umax=r["umax"], density_min=r["density_min"], lost=r["lost"],
                                        response=[[z.real, z.imag] for z in resp], read_end=r["read_ends_after_the_start_of_the_slot"][k], odd_part_check=float(odd), gain_largest_at_all_read_ends=every))
            print("   one slot at scale %.2f: gains %.4f and %.4f (read end %.3f), umax %.4f, lost %s, |Y - odd part of the ends| %.1e" %
                  (r["scale"], sv[0], sv[1], r["read_ends_after_the_start_of_the_slot"][k], r["umax"], r["lost"], odd))
        out["B3"].append(ent)

d = J("b_B3_law_G_loaded_with_load.json")
out["B3_with_load"] = []
print("\nB3, the loaded cell of lane D's file")
for l in d["laws_with_load"]:
    for kind in ("one_slot_with_load", "one_slot_with_load_input_0_01", "one_slot_closed_ends"):
        for r in l[kind]:
            Y = np.array([cz(y) for y in r["Y"]])
            k = [i for i, t in enumerate(r["read_ends_after_the_start_of_the_slot"]) if abs(t - 38.864) < 1e-6][0]
            resp = [(Y[1, k] - Y[0, k]) / r["input_a"], (Y[2, k] - Y[0, k]) / r["input_a"]]
            sv = np.linalg.svd(np.array([[z.real for z in resp], [z.imag for z in resp]]), compute_uv=False)
            out["B3_with_load"].append(dict(law=l["law"], kind=kind, scale=r["scale"], input_a=r["input_a"], gain_largest=float(sv[0]), gain_smallest=float(sv[1]), umax=r["umax"]))
            print("   law %s %-30s scale %.2f input %.3f: gains %.4f and %.4f, umax %.4f" % (l["law"], kind, r["scale"], r["input_a"], sv[0], sv[1], r["umax"]))
with open(os.path.join(HERE, "stageB_recount.json"), "w", encoding="utf-8", newline="\n") as fh:
    json.dump(out, fh, indent=1, allow_nan=False)
print("\nwritten stageB_recount.json", time.strftime("%H:%M:%S"))
