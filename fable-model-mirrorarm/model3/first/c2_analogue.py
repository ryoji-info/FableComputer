# -*- coding: utf-8 -*-
"""Part II's analogue unit on the arm (plan 3, 2.4, with A4 and A5): the rows of Q1, Q2, Q3 and their counts.  Written 24 December 2026.
usage (run: only through common\\with_gpu.py)
  c2_analogue.py run <set>:<friction>[:<case>] ...    set = Q1 | Q2 | Q3 | Q3n (grid of 9 x 9) | Q3S (arms A85S); friction = 0.85 | 0.40; case as in CASES below.  One row file per case; a file that is there is not run again
  c2_analogue.py count                                reads the row files alone (with the frozen tables and cases), writes c2_analogue.json, prints the counts
  c2_analogue.py plan                                 rows of every case, and that all seeds are different

How the reads lie in the rows.  A row has 17 slots; slot 0 is the warm-up and is not counted.  The reads of a noise scale come one after the other into the slots 1 ... 16 of group 0, group 1 ...  They are made of repetitions: each repetition is one
random order of all points of the grid, so the first 8 reads of every point are the first 8 repetitions.  Two neighbouring slots of a row (slot 0 included) always differ in BOTH inputs, so every arm changes its level in every slot.
What is left of the last group is filled with points of one more repetition; these slots are run and stored, but not counted (counted = 0).  Slot 0 has a random point that differs in both inputs from that of slot 1.
Q1: every slot has one of the 21 inputs, drawn at random among the 20 that differ from the slot before."""
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_ndtr, ndtr

import cell4 as M
from arms4 import ARM, FR
from c2_common import CLOCK, HERE, NSLOT, RE, ROWS, WIDTHS, check_new, load, now, num, row_seed, rows_of, set_seed, sha, store, tables, write

FILL = NSLOT - 1
GRID = {"5x5": [k / 2 for k in range(-2, 3)], "9x9": [k / 4 for k in range(-4, 5)], "11x11": [k / 5 for k in range(-5, 6)]}
V2 = ("cor", "unc"); LONG = dict(cor="corrected", unc="uncorrected")
# name of the case: (number, w, sign of B's weight, variant)
CASES = dict(Q2={"w0.7p_cor": (0, "0.7", 1, "cor"), "w0.7p_unc": (1, "0.7", 1, "unc"), "w0.7m_cor": (2, "0.7", -1, "cor"), "w0.7m_unc": (3, "0.7", -1, "unc"), "w0.5p_cor": (4, "0.5", 1, "cor"), "w0.5p_unc": (5, "0.5", 1, "unc")},
             Q3={"w0.7_cor": (0, "0.7", 1, "cor"), "w0.7_unc": (1, "0.7", 1, "unc"), "w0.5_cor": (2, "0.5", 1, "cor"), "w0.5_unc": (3, "0.5", 1, "unc")}, Q3n={"w0.7_cor": (0, "0.7", 1, "cor")}, Q3S={"w0.7_cor": (0, "0.7", 1, "cor")})
KIND = dict(Q2=("11x11", {0: 1, 1: 8, 2: 8}, "A85"), Q3=("5x5", {0: 1, 1: 40, 2: 8}, "A85"), Q3n=("9x9", {0: 1, 1: 4}, "A85"), Q3S=("5x5", {0: 1, 1: 40, 2: 8}, "A85S"))
Q1N = {1: 128, 2: 64}; X1 = [k / 10 for k in range(-10, 11)]
fname = lambda q, fr, case=None: "c2_%s_%s%s" % (q, {"0.85": "85", "0.40": "40"}[fr], "_" + case if case else "")


def order(P, reps, rng):
    """points of a noise scale: (index of the point [group, slot], number of the read [group, slot], -1 = not counted)"""
    K = len(P); n = reps * K; G = -(-n // FILL); ok = lambda i, j: P[i][0] != P[j][0] and P[i][1] != P[j][1]; s = []
    while len(s) < G * FILL:
        for _ in range(100000):
            left = [int(i) for i in rng.permutation(K)]; q = []; prev = s[-1] if len(s) % FILL else None
            while left:
                c = next((i for i in left if (len(s) + len(q)) % FILL == 0 or prev is None or ok(prev, i)), None)
                if c is None:
                    break
                left.remove(c); q.append(c); prev = c
            if not left:
                break
        assert not left; s += q
    s = np.array(s[:G * FILL]).reshape(G, FILL); first = [int(rng.choice([j for j in range(K) if ok(j, r[0])])) for r in s]; number = np.arange(G * FILL).reshape(G, FILL); number[number >= n] = -1
    return np.concatenate([np.array(first)[:, None], s], 1), np.concatenate([np.full((G, 1), -1), number], 1)


def pair_rows(q, fr, case):
    """rows of a case, group by group and arm by arm, noise scales 0, 1, 2 one after the other"""
    grid, reps, geo = KIND[q]; no, w, sign, var = CASES[q][case]; arm = ARM[geo]; ps = FR[fr]["ps"]; T = tables("c2_tables_strip.json" if geo == "A85S" else "c2_tables.json"); W = WIDTHS[w]; C = pair_case(geo, ps, w, LONG[var]); X = GRID[grid]; P = [(a, b) for a in X for b in X]; out = []
    for scale, n in reps.items():
        idx, number = order(P, n, np.random.default_rng(set_seed(q, fr, no, scale)))
        for g in range(len(idx)):
            for a in range(2):
                x = [P[i][a] for i in idx[g]]; s = 1 if a == 0 else sign
                lam = [float(v) for v in T[(ps, W[a])].Lam(np.array(x) * s * C["g"][a])] if var == "cor" else [(s * v + 1) / 2 for v in x]
                out.append(dict(arm.row(CLOCK[(geo, fr)], lam=lam, fr=fr, width=W[a], noise=scale, seed=row_seed(q, fr, no, scale, g, a) if scale else 0), tag="%s_n%d_g%d_%s" % (fname(q, fr, case)[3:], scale, g, "AB"[a]), set=q, kind=case, group=g, arm="AB"[a], arm_number=a, W_over_W0=W[a], friction_ps=ps, clock=CLOCK[(geo, fr)], noise_scale=scale,
                                x_of_slot=x, read_number=[int(v) if v >= 0 else None for v in number[g]], counted=[int(v >= 0) for v in number[g]], w=float(w), sign_B=sign, variant=LONG[var], grid=grid))
    return arm, out


def one_rows(fr):
    """Q1: rows at scale 1 and 2, and the same rows without noise (twin_of_scale)"""
    arm = ARM["A85"]; ps = FR[fr]["ps"]; T = tables()[(ps, 1.0)]; out = []
    for twin in (0, 1):
        for scale, n in Q1N.items():
            rng = np.random.default_rng(set_seed("Q1", fr, 0, scale))
            for g in range(n):
                k = [int(rng.integers(0, 21))]
                while len(k) < NSLOT:
                    j = int(rng.integers(0, 20)); k.append(j + (j >= k[-1]))
                x = [X1[i] for i in k]; nz = 0 if twin else scale
                out.append(dict(arm.row(CLOCK[("A85", fr)], lam=[float(v) for v in T.Lam(x)], fr=fr, noise=nz, seed=0 if twin else row_seed("Q1", fr, 0, scale, g, 0)), tag="%s_%s%d_r%d" % (fname("Q1", fr)[3:], "twin" if twin else "n", scale, g), set="Q1", kind="corrected", group=g, arm="A", arm_number=0, W_over_W0=1.0, friction_ps=ps, clock=CLOCK[("A85", fr)], noise_scale=nz,
                                twin_of_scale=scale if twin else None, x_of_slot=x, counted=[0] + [1] * FILL))
    return arm, out


def pair_case(geo, ps, w, variant):
    return next(c for c in load(HERE, "c2_cases.json")["pairs"] if (c["arm"], c["friction_ps"], c["w"], c["variant"]) == (geo, ps, float(w), variant))


def run(jobs):
    import card4
    for j in jobs:
        q, fr, *c = j.split(":")
        for case in c or ([None] if q == "Q1" else CASES[q]):
            name = fname(q, fr, case)
            if os.path.exists(os.path.join(ROWS, name + ".json")):
                print(name, "is there already"); continue
            arm, rows = one_rows(fr) if q == "Q1" else pair_rows(q, fr, case); check_new(rows); job = M.Job(arm.cell(), rows, "G", nslots=NSLOT); r = card4.run(job, two=False)
            keys = ("x_of_slot", "counted") + (("twin_of_scale",) if q == "Q1" else ("read_number", "w", "sign_B", "variant", "grid"))
            store(name, "arm rows of the analogue unit (plan 3, 2.4), %s, %s ps, first code, round 3" % (q, fr) + (", case %s" % case if case else ""), arm, job, r, keys, dict(tables_sha256=sha(os.path.join(HERE, "c2_tables_strip.json" if arm.has_strip else "c2_tables.json")), cases_sha256=sha(os.path.join(HERE, "c2_cases.json"))))


# ------------------------------------------------------------------ counting (row files, frozen tables and cases)
def pair_read(q, fr, case):
    """[(scale, x_A, x_B, Z, counted, read number)] of a case: arrays [group, slot]; Z not finite where an arm was not read"""
    d, y = rows_of(fname(q, fr, case)); R = d["rows"]; out = {}
    for scale in KIND[q][1]:
        k = [i for i, r in enumerate(R) if r["noise_scale"] == scale]; G = len(k) // 2; assert [(R[i]["group"], R[i]["arm_number"]) for i in k] == [(g, a) for g in range(G) for a in range(2)]
        A, B = k[0::2], k[1::2]; x = [np.array([R[i]["x_of_slot"] for i in q_]) for q_ in (A, B)]; W = [{R[i]["W_over_W0"] for i in q_} for q_ in (A, B)]; assert all(len(w) == 1 for w in W)
        out[scale] = dict(xA=x[0], xB=x[1], Z=W[0].pop() * y[A, RE] + W[1].pop() * y[B, RE], counted=np.array([R[i]["counted"] for i in A], bool), number=np.array([[-1 if v is None else v for v in R[i]["read_number"]] for i in A]), u=max(d["umax"][i] for i in k), h=min(d["hmin"][i] for i in k), lost=[R[i]["tag"] for i in k if d["lost"][i]])
    return out


def score(q, fr, case):
    grid, reps, geo = KIND[q]; no, w, sign, var = CASES[q][case]; C = pair_case(geo, FR[fr]["ps"], w, LONG[var]); D = pair_read(q, fr, case); a, b = C["a"]; T, unit = C["T"], C["v_unit"]; out = []; key = lambda s, g, k: (D[s]["xA"][g, k], D[s]["xB"][g, k])
    free = {}
    for g, k in np.argwhere(D[0]["counted"]):
        free[key(0, g, k)] = float(np.real(D[0]["Z"][g, k] * np.exp(-1j * math.radians(C["theta_deg"]))) - C["v0"])
    for scale in reps:
        s = D[scale]; v = np.real(s["Z"] * np.exp(-1j * math.radians(C["theta_deg"]))) - C["v0"]; y = a * s["xA"] + sign * b * s["xB"]; ok = np.isfinite(v); cnt = s["counted"] & ok; near = np.abs(y) < 1e-9
        e = dict(friction_ps=FR[fr]["ps"], clock=C["clock"], arm=geo, w=float(w), sign_B=sign, grid=grid, variant=LONG[var], noise_scale=scale, v_unit=unit, g=C["g"], G=C["G"], theta_deg=C["theta_deg"], v0=C["v0"], T=T, reads_planned=int(s["counted"].sum()), rows_lost=len(s["lost"]), lost_rows=s["lost"], speed=s["u"], density_min=s["h"])
        dev = (v / unit - y)[cnt]; vf = np.array([[free[key(scale, g, k)] for k in range(NSLOT)] for g in range(len(v))]); n = (v - vf)[cnt]; sd = float(np.sqrt(np.mean(n ** 2))) if scale else 0.0
        e.update(rms_of_the_read_less_y=float(np.sqrt(np.mean(dev ** 2))), mean_of_the_read_less_y=float(dev.mean()), largest_of_the_read_less_y=float(np.abs(dev).max()), noise_in_y=sd / unit, mean_shift_by_noise_in_y=float(n.mean()) / unit)
        if q == "Q2":
            use = cnt & ~near; right = (v > 0) == (y > 0); bad = use & ~right; small = np.abs(y) < 0.02; part = lambda m: dict(points=len({key(scale, g, k) for g, k in np.argwhere(m)}), reads=int(m.sum()), right=int((m & right).sum()))
            e.update(points_counted=part(use)["points"], reads=int(use.sum()), right=int((use & right).sum()), wrong=int(bad.sum()), near_zero=part(use & small), others=part(use & ~small), largest_abs_y_of_a_miss=float(np.abs(y[bad]).max()) if bad.any() else None)
            exp = ndtr(-np.sign(y) * vf / sd)[use].sum() if scale else None
        else:
            use = cnt; got = (v > -T * unit).astype(int) + (v > T * unit); true = (y > -T).astype(int) + (y > T); bad = use & (got != true); e.update(reads=int(use.sum()), wrong=int(bad.sum()), wrong_noise_free_points=None)
            f8 = use & (s["number"] < 8 * len(GRID[grid]) ** 2)
            if scale == 1 and q != "Q3n":
                e["first_8_per_point"] = dict(reads=int(f8.sum()), wrong=int((bad & f8).sum()))
            lo, hi = ndtr((-T * unit - vf) / sd) if scale else None, ndtr((T * unit - vf) / sd) if scale else None
            exp = np.where(true == 0, 1 - lo, np.where(true == 1, lo + 1 - hi, hi))[use].sum() if scale else None
            by = {}
            for g, k in np.argwhere(bad):
                m = by.setdefault(key(scale, g, k), dict(x_A=float(s["xA"][g, k]), x_B=float(s["xB"][g, k]), y=float(y[g, k]), true=int(true[g, k]), read_as=[], times=0)); m["times"] += 1; m["read_as"] = sorted(set(m["read_as"]) | {int(got[g, k])})
            e.pop("wrong_noise_free_points")
        if q == "Q2":
            by = {}
            for g, k in np.argwhere(bad):
                m = by.setdefault(key(scale, g, k), dict(x_A=float(s["xA"][g, k]), x_B=float(s["xB"][g, k]), y=float(y[g, k]), times=0)); m["times"] += 1
        per = {}
        for g, k in np.argwhere(use):
            per[key(scale, g, k)] = per.get(key(scale, g, k), 0) + 1
        e.update(misses=sorted(by.values(), key=lambda m: (-m["times"], m["x_A"], m["x_B"])), reads_per_point=sorted(set(per.values())), expected_wrong_from_the_noise=None if exp is None else float(exp)); out.append(e)
    return out


def fit(x, n, k):
    """error function through the shares k/n against x (largest likelihood over all inputs): (place where the share is one half, standard deviation)"""
    f = lambda p: -np.sum(k * log_ndtr((x - p[0]) / math.exp(p[1])) + (n - k) * log_ndtr(-(x - p[0]) / math.exp(p[1]))); s = k / n; x0 = x[np.argmin(np.abs(s - 0.5))]
    r = min((minimize(f, [x0, math.log(w)], method="Nelder-Mead", options=dict(xatol=1e-9, fatol=1e-10, maxiter=5000)) for w in (0.02, 0.05, 0.1)), key=lambda r: r.fun); return float(r.x[0]), float(math.exp(r.x[1]))


def score1(fr):
    d, y = rows_of(fname("Q1", fr)); ps = FR[fr]["ps"]; t = tables()[(ps, 1.0)]; C = next(c for c in load(HERE, "c2_cases.json")["Q1"] if c["friction_ps"] == ps); R = d["rows"]; out = []; X = np.array([r["x_of_slot"] for r in R]); cnt = np.array([r["counted"] for r in R], bool); U = t.u_of(y[:, RE]); v = np.real(y[:, RE] * np.exp(-1j * math.radians(C["theta_deg"])))
    for scale in (0, 1, 2):
        k = [i for i, r in enumerate(R) if r["noise_scale"] == scale]; m = cnt[k] & np.isfinite(U[k]); x, u, vv = X[k][m], U[k][m], v[k][m]; du = u - x; lost = [R[i]["tag"] for i in k if d["lost"][i]]
        e = dict(friction_ps=ps, noise_scale=scale, variant="corrected", rows=len(k), reads=int(m.sum()), reads_planned=int(cnt[k].sum()), rows_lost=len(lost), lost_rows=lost, width_std_u_minus_x=float(du.std()), shift_mean_u_minus_x=float(du.mean()), largest_abs_u_minus_x=float(np.abs(du).max()), speed=max(d["umax"][i] for i in k), density_min=min(d["hmin"][i] for i in k), per_x=[], thresholds=[], M=C["M"], theta_deg=C["theta_deg"], v0=C["v0"])
        for g in X1:
            q = np.abs(x - g) < 1e-9; e["per_x"].append(dict(x=g, reads=int(q.sum()), mean_u=float(u[q].mean()), std_u=float(u[q].std()), mean_u_minus_x=float(du[q].mean()), std_u_minus_x=float(du[q].std())))
        for r, c in zip(C["r"], C["thresholds"]):
            n = np.array([(np.abs(x - g) < 1e-9).sum() for g in X1]); above = np.array([((np.abs(x - g) < 1e-9) & (vv > c)).sum() for g in X1]); s = above / n; on = int(((s > 0.02) & (s < 0.98)).sum()); p = fit(np.array(X1), n, above) if on >= 3 else (None, None); wrong = int((((x > r) != (vv > c)) & (np.abs(x - r) > 1e-9)).sum())
            e["thresholds"].append(dict(r=r, threshold=c, x_star=p[0], width=p[1], inputs_on_the_slope=on, share_above=[float(q) for q in s], reads=[int(q) for q in n], above=[int(q) for q in above], reads_on_the_wrong_side=wrong, reads_with_x_not_at_the_threshold=int((np.abs(x - r) > 1e-9).sum())))
        out.append(e)
    return out


def count():
    T = []
    for n in ("c2_tables.json", "c2_tables_strip.json"):
        if os.path.exists(os.path.join(HERE, n)):
            h = sha(os.path.join(HERE, n)); d = load(HERE, n); T += [dict({k: t[k] for k in ("arm", "geometry", "W_over_W0", "friction_ps", "clock", "g_c", "P0", "P1", "theta_deg", "M", "lambda", "u", "across", "speed", "density_min")}, sha256=h, file=n, frozen_at=d["time"], inverse=d["inverse"]) for t in d["tables"]]
    there = lambda q, fr, c=None: os.path.exists(os.path.join(ROWS, fname(q, fr, c) + ".json"))
    out = dict(tables=T, cases=load(HERE, "c2_cases.json")["pairs"], Q1=[e for fr in FR if there("Q1", fr) for e in score1(fr)], Q2=[e for fr in FR for c in CASES["Q2"] if there("Q2", fr, c) for e in score("Q2", fr, c)], Q3=[e for q in ("Q3", "Q3n", "Q3S") for fr in FR for c in CASES[q] if there(q, fr, c) for e in score(q, fr, c)])
    out = json.loads(json.dumps(out)); f = os.path.join(HERE, "c2_analogue.json"); json.dump(dict(out, time=now()), open(f, "w", encoding="utf-8"), indent=1, allow_nan=False)
    for e in out["Q3"]:
        print("Q3 %-4s %-5s %.2f ps w %.1f %-11s scale %d: wrong %d of %d%s; expected from the noise %s; read less y: mean %+.4f rms %.4f; noise %.4f; misses %s" % (e["arm"], e["grid"], e["friction_ps"], e["w"], e["variant"], e["noise_scale"], e["wrong"], e["reads"], " (first 8: %d of %d)" % (e["first_8_per_point"]["wrong"], e["first_8_per_point"]["reads"]) if "first_8_per_point" in e else "", "-" if e["expected_wrong_from_the_noise"] is None else "%.2f" % e["expected_wrong_from_the_noise"], e["mean_of_the_read_less_y"], e["rms_of_the_read_less_y"], e["noise_in_y"], [(m["x_A"], m["x_B"], round(m["y"], 3), m["times"]) for m in e["misses"]]))
    for e in out["Q2"]:
        print("Q2 %.2f ps w %.1f sign %+d %-11s scale %d: right %d of %d (points %d); near zero %s; others %s; largest |y| of a miss %s; expected wrong %s; noise %.4f" % (e["friction_ps"], e["w"], e["sign_B"], e["variant"], e["noise_scale"], e["right"], e["reads"], e["points_counted"], e["near_zero"], e["others"], e["largest_abs_y_of_a_miss"], "-" if e["expected_wrong_from_the_noise"] is None else "%.2f" % e["expected_wrong_from_the_noise"], e["noise_in_y"]))
    for e in out["Q1"]:
        print("Q1 %.2f ps scale %d: reads %d, width %.5f, shift %+.5f, largest |u - x| %.4f; thresholds %s" % (e["friction_ps"], e["noise_scale"], e["reads"], e["width_std_u_minus_x"], e["shift_mean_u_minus_x"], e["largest_abs_u_minus_x"], [(round(t["r"], 3), t["inputs_on_the_slope"], t["x_star"] and round(t["x_star"], 4), t["width"] and round(t["width"], 4), t["reads_on_the_wrong_side"]) for t in e["thresholds"]]))
    return out


def plan():
    seen = []; total = 0
    for q in ("Q1",) + tuple(CASES):
        for fr in FR:
            for c in ([None] if q == "Q1" else CASES[q]):
                rows = (one_rows(fr) if q == "Q1" else pair_rows(q, fr, c))[1]; s = [r["seed"] for r in rows if r["noise"]]; seen += s; total += len(rows); x = np.array([r["x_of_slot"] for r in rows]); assert (x[:, 1:] != x[:, :-1]).all(), "an arm keeps its level"
                print("%-22s rows %4d (with noise %4d), reads per noise scale %s" % (fname(q, fr, c), len(rows), len(s), {z: sum(sum(r["counted"]) for r in rows if r["noise_scale"] == z and r["arm_number"] == 0) for z in (0, 1, 2)}))
    print("rows %d, with noise %d, seeds all different: %s" % (total, len(seen), len(set(seen)) == len(seen)))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""; print("==== c2_analogue", " ".join(sys.argv[1:]), now(), flush=True)
    if what == "run":
        run(sys.argv[2:])
    elif what in ("count", "plan"):
        globals()[what]()
    else:
        sys.exit(__doc__)
