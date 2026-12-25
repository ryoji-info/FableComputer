# -*- coding: utf-8 -*-
"""d3_read.py (lane C, round 3): what the arm rows of d3_ana.py give for Q1, Q2, Q3 (and Q3S): spread, places of the thresholds, wrong signs and symbols.  Read end 42.864.  Tables of the same grid (d3_table.npz).
usage: d3_read.py <out json> <stem> [<stem> ...]      stems of d3_ana.py runs (each with <stem>.npz and <stem>_x.npz)
For a point (x_A, x_B) every read of arm A at x_A may be put together with every read of arm B at x_B (arms do not act on each other, rows of A and B have their own noise and their own history).
 expected_all_pairs: planned reads times the share of all pairs that is wrong;  expected_gauss: planned reads times the chance from a Gaussian with the measured spread around the held value of the table;
 seen: pairs in which no read is used twice within the case."""
import json
import math
import os
import sys
import time

import numpy as np
from scipy.optimize import curve_fit

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from ana3 import G5, G9, G11, G21, grid, symbol, p_symbol_wrong, Phi
from d3_ana import tables, cases_of
J = 1                                                     # read end 42.864
rng = np.random.default_rng(5)


def load(stems):
    y, lam, x, w = [], [], [], {}
    for s in stems:
        z = np.load(os.path.join(H, s + ".npz"))
        y.append(z["y"][:, :, J])
        lam.append(z["lam"])
        x.append(np.load(os.path.join(H, s + "_x.npz"))["x"])
        for k in ("case", "ps", "scale", "W", "arm"):
            w.setdefault(k, []).append(z["w_" + k])
        for k in ("dead",):
            w.setdefault(k, []).append(z[k])
        w.setdefault("umax", []).append(z["umax"].max(1))
        w.setdefault("hmin", []).append(z["hmin"].min(1))
    return np.concatenate(y), np.concatenate(lam), np.concatenate(x), {k: np.concatenate(v) for k, v in w.items()}


def reads(D, nm, ps, sc):
    y, lam, x, w = D
    q = (w["case"] == nm) & (np.abs(w["ps"] - ps) < 1e-9) & (w["scale"] == sc)
    return dict(y=y[q][:, 1:], lam=lam[q][:, 1:], x=np.round(x[q][:, 1:], 6), rows=int(q.sum()), lost=int(np.isfinite(w["dead"][q]).sum()), umax=float(w["umax"][q].max()) if q.any() else None, hmin=float(w["hmin"][q].min()) if q.any() else None)


def main(name, stems):
    D = load(stems)
    tab = tables()
    have = sorted(set(D[3]["case"]))
    out = dict(made_by="d3_read.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), cells_per_half=100, stems=stems, Q1=[], Q2=[], Q3=[], arms=[])
    for ps in sorted(set(np.round(D[3]["ps"], 2)), reverse=True):
        cas = cases_of(tab, ps)
        # ---- Q1
        if "q1" in have:
            t = tab["A85", ps][1.0]
            e = np.exp(-1j * t.theta)
            v0 = float((t.y(t.L(0.0)) * e).real)
            for sc in (0, 1, 2):
                r = reads(D, "q1", ps, sc)
                if not r["rows"]:
                    continue
                u = ((r["y"] * e).real - v0) / t.M
                per = [dict(x=float(q), reads=int((np.abs(r["x"] - q) < 1e-6).sum()), mean_u=float(u[np.abs(r["x"] - q) < 1e-6].mean()), std_u=float(u[np.abs(r["x"] - q) < 1e-6].std())) for q in G21 if (np.abs(r["x"] - q) < 1e-6).any()]
                res = u - r["x"]
                rec = dict(friction_ps=float(ps), noise_scale=sc, reads=int(u.size), rows=r["rows"], rows_lost=r["lost"], M=t.M, v0=v0, spread_in_M=float(res.std()), mean_shift_in_M=float(res.mean()), largest_deviation_in_M=float(np.abs(res).max()), speed=r["umax"], density_min=r["hmin"], per_x=per, thresholds=[])
                if sc:
                    for th in (-2 / 3, -1 / 3, 0.0, 1 / 3, 2 / 3):
                        X, S = r["x"].ravel(), (u.ravel() > th).astype(float)
                        near = np.abs(X - th) < 0.26
                        xs, ws = float(th), float(res.std())
                        try:                                                                  # greatest likelihood for a Gaussian step
                            from scipy.optimize import minimize
                            def nll(q):
                                p = np.clip(Phi((X[near] - q[0]) / abs(q[1])), 1e-9, 1 - 1e-9)
                                return -(S[near] * np.log(p) + (1 - S[near]) * np.log(1 - p)).sum()
                            f = minimize(nll, [th, ws], method="Nelder-Mead")
                            xs, ws = float(f.x[0]), float(abs(f.x[1]))
                        except Exception as ex:
                            print("fit failed", ex)
                        loc = np.abs(X - th) < 0.17
                        rec["thresholds"].append(dict(r=round(th, 4), x_star_fit=xs, width_fit=ws, width_from_spread_near=float(res.ravel()[loc].std()), shift_near=float(res.ravel()[loc].mean())))
                out["Q1"].append(rec)
                print("Q1 %.2f ps scale %d: %d reads, spread %.5f M, mean shift %+.5f M; %s" % (ps, sc, rec["reads"], rec["spread_in_M"], rec["mean_shift_in_M"], "; ".join("r %+.2f x* %+.4f width %.4f (from the spread %.4f)" % (q["r"], q["x_star_fit"], q["width_fit"], q["width_from_spread_near"]) for q in rec["thresholds"])))
        # ---- two arms
        for w, var, names in ((0.7, "corrected", ("c7A", "c7B")), (0.7, "uncorrected", ("u7A", "u7B")), (0.5, "corrected", ("c5", "c5")), (0.5, "uncorrected", ("u5", "u5")), (0.7, "strip corrected", ("s7A", "s7B"))):
            if names[0] not in have:
                continue
            c = cas[names[0]][0]
            e = np.exp(-1j * c.theta)
            for sc in (0, 1, 2):
                ra = [reads(D, n, ps, sc) for n in names]
                if not ra[0]["rows"]:
                    continue
                if names[0] == names[1]:                                                     # one pool for two equal arms: first half of the rows stands for A, second half for B
                    m = ra[0]["rows"] // 2
                    r = ra[0]
                    ra = [dict(r, y=r["y"][:m], lam=r["lam"][:m], x=r["x"][:m], rows=m), dict(r, y=r["y"][m:], lam=r["lam"][m:], x=r["x"][m:], rows=r["rows"] - m)]
                q, dev = [], []
                for i in (0, 1):
                    a = c.W[i] * (ra[i]["y"] * e).real
                    hld = c.W[i] * (c.t[i].y(ra[i]["lam"]) * e).real
                    q.append(a)
                    dev.append(a - hld)
                sd = [float(np.sqrt((d ** 2).mean())) for d in dev]
                rec0 = dict(friction_ps=float(ps), w=w, variant=var, noise_scale=sc, rows=[ra[0]["rows"], ra[1]["rows"]], rows_lost=ra[0]["lost"] + ra[1]["lost"], v0=c.v0, v_unit=c.vu, g=c.g, theta_deg=math.degrees(c.theta), T=c.T, spread_of_each_arm_in_v=sd, spread_in_v=float(np.hypot(*sd)), spread_in_v_unit=float(np.hypot(*sd) / c.vu),
                            mean_shift_in_v_unit=float((dev[0].mean() + dev[1].mean()) / c.vu), largest_speed=max(ra[0]["umax"], ra[1]["umax"]), lowest_density=min(ra[0]["hmin"], ra[1]["hmin"]))
                out["arms"].append(rec0)
                print("%.2f ps w %.1f %-15s scale %d: spread of the read %.5f = %.5f v_unit (arms %.5f %.5f), mean shift %+.5f v_unit, lost %d, speed %.3f density %.3f" % (ps, w, var, sc, rec0["spread_in_v"], rec0["spread_in_v_unit"], sd[0], sd[1], rec0["mean_shift_in_v_unit"], rec0["rows_lost"], rec0["largest_speed"], rec0["lowest_density"]))
                bag = [{float(xv): (q[i][np.abs(ra[i]["x"] - xv) < 1e-6]) for xv in np.unique(np.concatenate([G5, G9, G11]))} for i in (0, 1)]
                s_u = rec0["spread_in_v_unit"]
                jobs = [("Q3", "5x5", G5, 1, {0: 1, 1: 40, 2: 8})]
                if var == "strip corrected":
                    pass
                else:
                    if w == 0.7 and var == "corrected":
                        jobs.append(("Q3", "9x9", G9, 1, {0: 1, 1: 4}))
                    jobs.append(("Q2", "11x11", G11, 1, {0: 1, 1: 8, 2: 8}))
                    if w == 0.7:
                        jobs.append(("Q2", "11x11", G11, -1, {0: 1, 1: 8, 2: 8}))
                for what, gn, g, sB, plan in jobs:
                    if sc not in plan:
                        continue
                    xA, xB = grid(g)
                    yi = c.a[0] * xA + sB * c.a[1] * xB
                    use = np.abs(yi) > 1e-9 if what == "Q2" else np.ones(len(yi), bool)
                    held = (c.v(xA, sB * xB) - c.v0) / c.vu if c.signB == 1 else None
                    wrong = (lambda v, y: np.sign(v) != np.sign(y)) if what == "Q2" else (lambda v, y: symbol(v, c.T) != symbol(y, c.T))
                    if sc == 0:
                        pg = wrong(held, yi).astype(float)
                    elif what == "Q2":
                        pg = Phi(-np.sign(yi) * held / s_u)
                    else:
                        pg = p_symbol_wrong(held, c.T, s_u, symbol(yi, c.T))
                    pa, perm, seen_n, seen_w, miss = np.full(len(yi), np.nan), [{k: rng.permutation(v) for k, v in b.items()} for b in bag], 0, 0, []
                    pos = [{k: 0 for k in b} for b in bag]
                    todo = rng.permutation(np.nonzero(use)[0])
                    passes = plan[sc]
                    first8 = [0, 0]
                    used = np.zeros(len(yi))                                                  # how often every point was read
                    for k in range(passes):
                        for i in todo:
                            a, b = float(np.round(xA[i], 6)) + 0.0, float(np.round(sB * xB[i], 6)) + 0.0
                            if pos[0][a] < len(perm[0][a]) and pos[1][b] < len(perm[1][b]):
                                v = (perm[0][a][pos[0][a]] + perm[1][b][pos[1][b]] - c.v0) / c.vu
                                pos[0][a] += 1
                                pos[1][b] += 1
                                bad = bool(wrong(v, yi[i]))
                                seen_n += 1
                                used[i] += 1
                                seen_w += bad
                                if k < 8:
                                    first8[0] += 1
                                    first8[1] += bad
                                if bad:
                                    miss.append(i)
                    for i in np.nonzero(use)[0]:
                        a, b = bag[0][float(np.round(xA[i], 6)) + 0.0], bag[1][float(np.round(sB * xB[i], 6)) + 0.0]
                        if len(a) and len(b):
                            pa[i] = wrong((a[:, None] + b[None] - c.v0) / c.vu, yi[i]).mean()
                    n = plan[sc]
                    um, ct = np.unique(miss, return_counts=True) if miss else ([], [])
                    order = np.argsort(-np.nan_to_num(pg * use))[:8]
                    rec = dict(friction_ps=float(ps), w=w, sign_B=sB, variant=var, arm="A85S" if var.startswith("strip") else "A85", grid=gn, noise_scale=sc, points_counted=int(use.sum()), planned_reads=int(n * use.sum()), expected_wrong_gauss=float(n * pg[use].sum()), expected_wrong_all_pairs=float(n * np.nansum(pa[use])) if np.isfinite(pa[use]).all() else None,
                               seen=dict(reads=int(seen_n), wrong=int(seen_w), first_8_per_point=first8, expected_wrong_at_the_points_that_were_read=float((used * pg).sum()), variance=float((used * pg * (1 - pg)).sum())), misses_seen=[dict(x_A=float(xA[i]), x_B=float(xB[i]), y=round(float(yi[i]), 4), times=int(k)) for i, k in zip(um, ct)],
                               largest_abs_y_of_a_miss=float(np.abs(yi[um]).max()) if len(um) else None,
                               weakest_points=[dict(x_A=float(xA[i]), x_B=float(xB[i]), y=round(float(yi[i]), 4), read_held=round(float(held[i]), 4), chance_wrong_gauss=float(pg[i]), chance_wrong_all_pairs=None if not np.isfinite(pa[i]) else float(pa[i])) for i in order if use[i] and pg[i] > 1e-6],
                               v_unit=c.vu, g=c.g)
                    out[what].append(rec)
                    print("   %s %s sign %+d: planned %d reads: expected wrong %.2f (Gauss), %s (all pairs); seen %d of %d%s" % (what, gn, sB, rec["planned_reads"], rec["expected_wrong_gauss"], "%.2f" % rec["expected_wrong_all_pairs"] if rec["expected_wrong_all_pairs"] is not None else "-", seen_w, seen_n, "; at " + ", ".join("(%g, %g) y %.3f %dx" % (m["x_A"], m["x_B"], m["y"], m["times"]) for m in rec["misses_seen"][:8]) if miss else ""))
    json.dump(out, open(os.path.join(H, name), "w", encoding="utf-8"), indent=1)
    print("done", time.strftime("%H:%M:%S"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
