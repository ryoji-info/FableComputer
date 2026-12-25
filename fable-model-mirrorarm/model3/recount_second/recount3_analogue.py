# -*- coding: utf-8 -*-
"""Recount of the analogue unit (PLAN3.md 2.4 with A4 and A5) of the second code from the stored outputs y alone.  Rules: reader3.py; readings R12, R13: notes.md.
First the tables from the stored table rows, then v0, v_unit, gains and thresholds, then every count.  Writes part_analogue.json and part_analogue_slots.npz."""
import collections, json, math, os, time

import numpy as np

import reader3 as R

J = R.MAIN
FR = {"85": 0.85, "40": 0.40}
FILES, slots_out = {}, {}


def get(pattern):
    r, f = R.load(pattern)
    assert r, pattern
    FILES.update(f)
    return r


def of(rows, **k):
    return [r for r in rows if all(r[a] == b for a, b in k.items())]


print(time.strftime("%Y-%m-%d %H:%M:%S"), "start")
# ------------------------------------------------------------------------------------------------ the tables
T, tables = {}, []
held = get("c2_table_A85_*.json") + get("c2_table_A85S_*.json")
for key in sorted({(r["arm_type"], r["W_over_W0"], r["friction_ps"]) for r in held}, key=lambda k: (k[0], -k[2], -k[1])):
    t = R.Table([r for r in held if (r["arm_type"], r["W_over_W0"], r["friction_ps"]) == key])
    T[key] = t
    tables.append(dict(arm="W%.4f" % t.W, arm_type=t.arm_type, W_over_W0=t.W, friction_ps=t.friction, clock=t.clock, P0=[t.P0.real, t.P0.imag], P1=[t.P1.real, t.P1.imag], theta_deg=t.theta, M=t.M, u=[float(v) for v in t.u], **{"lambda": [float(v) for v in t.lam]}))
    print("table %-5s W %.4f %.2f ps clock %.3f  P0 %.6f %+.6fi  P1 %.6f %+.6fi  theta %.4f  M %.6f  u(1/2) %+.5f  Lambda(0) linear %.6f smooth %.6f" % (t.arm_type, t.W, t.friction, t.clock, t.P0.real, t.P0.imag, t.P1.real, t.P1.imag, t.theta, t.M, t.u[20], t.inverse_linear(0.0), t.inverse_smooth(0.0)))

zero = get("c2_zero_*.json")
for r in zero:
    assert r["noise_scale"] == 0 and len(set(r["lam"])) == 1 and set(r["x"]) == {0.0}
Z0 = {(r["arm_type"], r["W_over_W0"], r["friction_ps"], r["variant"]): r for r in zero}
assert len(Z0) == len(zero) == 16
for k, r in Z0.items():
    t = T[k[:3]]
    want = 0.5 if k[3] == "uncorrected" else None
    print("held at x = 0: %-5s W %.4f %.2f ps %-11s lambda %.12f  (my Lambda(0): linear %.12f, smooth %.12f)  u of the read %+.6f" % (*k, r["lam"][0], t.inverse_linear(0.0), t.inverse_smooth(0.0), t.read(r["y"][2, J])))
    assert want is None or r["lam"][0] == want
WID = {0.7: (1.2088, 0.7912), 0.5: (1.0, 1.0)}


def case(arm_type, fr, w, variant):
    tabs = [T[arm_type, W, fr] for W in WID[w]]
    return R.analogue_case(tabs, w, [Z0[arm_type, W, fr, variant] for W in WID[w]])


def exact_zero(w, s, xa, xb):
    """y = 0 in exact numbers: for w = 1/2 x_A + s x_B = 0, for w = 0.7 only x_A = x_B = 0 (sqrt(7/3) is not a fraction)"""
    a, b = round(xa * 1000), round(xb * 1000)
    return a + s * b == 0 if w == 0.5 else a == 0 and b == 0


def reads(groups, C, w, sB):
    """every counted slot of the groups -> arrays x_A, x_B, y, v - v0, number of the read of its point; lost slots apart"""
    out = []
    lost = 0
    for g in groups:
        A, B = g
        assert A["counted"] == B["counted"] and A["read_no"] == B["read_no"] and not A["counted"][0]
        may = R.readable(g, J)
        v = R.along(A["W_over_W0"] * A["y"][:, J] + B["W_over_W0"] * B["y"][:, J], C["theta"]) - C["v0"]
        for k in range(len(v)):
            if A["counted"][k]:
                if not may[k]:
                    lost += 1
                    continue
                xa, xb = A["x"][k], B["x"][k]
                out.append((xa, xb, C["a"][0] * xa + sB * C["a"][1] * xb, v[k], A["read_no"][k], g[0]["group"], k))
    return np.array(out), lost


def per_point(q, n_points, n_reads):
    c = collections.Counter((round(a, 6), round(b, 6)) for a, b in q[:, :2])
    return len(c) == n_points and set(c.values()) == {n_reads}


Q1, Q2, Q3 = [], [], []
# ------------------------------------------------------------------------------------------------ Q3 (5 x 5, 9 x 9, strip read)
symbol = lambda z, t: np.where(z < -t, 0, np.where(z > t, 2, 1))
for fam, grid, npt, arm_type in (("Q3", "5x5", 25, "A85"), ("Q3G", "9x9", 81, "A85"), ("Q3S", "5x5", 25, "A85S")):
    for f in ("85", "40"):
        X = of(get("c2_%s-%s_*.json" % (fam, f)), set="%s-%s" % (fam, f), kind="analogue", friction_ps=FR[f], arm_type=arm_type)
        for w, variant in ((0.7, "corrected"), (0.5, "corrected"), (0.7, "uncorrected"), (0.5, "uncorrected")):
            rr = of(X, w=w, variant=variant)
            if not rr:
                continue
            C = case(arm_type, FR[f], w, variant)
            thr = C["T"] * C["v_unit"]
            for sc in (0, 1, 2):
                b = of(rr, noise_scale=sc)
                if not b:
                    continue
                g = R.group_rows(b, ["A", "B"])
                assert {r["sign_B"] for r in b} == {1}
                q, lost = reads(g, C, w, 1)
                xa, xb, y, v, no = q[:, 0], q[:, 1], q[:, 2], q[:, 3], q[:, 4]
                assert np.abs(np.abs(y) - C["T"]).min() > 1e-6
                s, s0 = symbol(v, thr), symbol(y, C["T"])
                bad = s != s0
                n = {(0, "5x5"): 1, (1, "5x5"): 40, (2, "5x5"): 8, (0, "9x9"): 1, (1, "9x9"): 4}[sc, grid]
                miss = collections.Counter((round(a, 6), round(b_, 6)) for a, b_ in q[bad, :2])
                e = v / C["v_unit"] - y
                near = np.minimum(np.abs(v - thr), np.abs(v + thr)) / C["v_unit"]
                Q3.append(dict(friction_ps=FR[f], w=w, grid=grid, variant=variant, arm=arm_type, noise_scale=sc, reads=len(q), wrong=int(bad.sum()), rows=len(b), rows_lost=sum(bool(r["lost"]) for r in b), slots_lost=lost, each_point_as_often_as_planned=per_point(q, npt, n),
                               first_8_per_point=dict(reads=int((no < 8).sum()), wrong=int((bad & (no < 8)).sum())) if sc == 1 and grid == "5x5" else None,
                               misses=[dict(x_A=a, x_B=b_, y=C["a"][0] * a + C["a"][1] * b_, times=c) for (a, b_), c in sorted(miss.items(), key=lambda t: (-t[1], t[0]))],
                               v_unit=C["v_unit"], g=C["g"], v0=C["v0"], theta_deg=C["theta"], T=C["T"], thresholds=[C["v0"] - thr, C["v0"] + thr], error_rms_in_y=R.rms(e), error_mean_in_y=float(e.mean()), closest_right_decision_in_y=float(near[~bad].min()),
                               speed=max(r["umax"] for r in b), density_min=min(r["density_min"] for r in b)))
                slots_out["%s|%s|%s|%s|%d" % (fam, f, w, variant, sc)] = np.column_stack([q, s, s0])
# ------------------------------------------------------------------------------------------------ Q2
for f in ("85", "40"):
    X = of(get("c2_Q2-%s_*.json" % f), set="Q2-%s" % f, kind="analogue", friction_ps=FR[f], arm_type="A85")
    for variant in ("corrected", "uncorrected"):
        for w, sB in ((0.7, 1), (0.7, -1), (0.5, 1)):
            C = case("A85", FR[f], w, variant)
            for sc in (0, 1, 2):
                b = of(X, w=w, sign_B=sB, variant=variant, noise_scale=sc)
                q, lost = reads(R.group_rows(b, ["A", "B"]), C, w, sB)
                xa, xb, y, v = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
                zero_ = np.array([exact_zero(w, sB, a, c) for a, c in zip(xa, xb)])
                assert np.abs(y[zero_]).max() < 1e-12 and np.abs(y[~zero_]).min() > 1e-3
                right = (v > 0) == (y > 0)
                near = ~zero_ & (np.abs(y) < 0.02)
                far = ~zero_ & ~near
                pts = lambda m: len({(round(a, 6), round(c, 6)) for a, c in q[m, :2]})
                e = v / C["v_unit"] - y
                m = ~zero_ & ~right
                Q2.append(dict(friction_ps=FR[f], w=w, sign_B=sB, variant=variant, noise_scale=sc, points_counted=pts(~zero_), reads=int((~zero_).sum()), right=int((right & ~zero_).sum()), rows=len(b), rows_lost=sum(bool(r["lost"]) for r in b), slots_lost=lost, each_point_as_often_as_planned=per_point(q, 121, 8 if sc else 1),
                               v_unit=C["v_unit"], g=C["g"], v0=C["v0"], theta_deg=C["theta"], largest_abs_y_of_a_miss=float(np.abs(y[m]).max()) if m.any() else None, near_zero=dict(points=pts(near), reads=int(near.sum()), right=int((right & near).sum())), others=dict(points=pts(far), reads=int(far.sum()), right=int((right & far).sum())),
                               misses=[dict(x_A=a, x_B=c, y=C["a"][0] * a + sB * C["a"][1] * c, times=n) for (a, c), n in sorted(collections.Counter((round(a, 6), round(c, 6)) for a, c in q[m, :2]).items(), key=lambda t: (-t[1], t[0]))], error_rms_in_y=R.rms(e), error_mean_in_y=float(e.mean()),
                               speed=max(r["umax"] for r in b), density_min=min(r["density_min"] for r in b)))
                slots_out["Q2|%s|%s|%d|%s|%d" % (f, w, sB, variant, sc)] = np.column_stack([q, right, zero_])
# ------------------------------------------------------------------------------------------------ Q1
for f in ("85", "40"):
    X = of(get("c2_Q1-%s_*.json" % f), set="Q1-%s" % f, kind="analogue", friction_ps=FR[f], arm_type="A85", W_over_W0=1.0, variant="corrected")
    t = T["A85", 1.0, FR[f]]
    v0 = float(R.along(Z0["A85", 1.0, FR[f], "corrected"]["y"][2, J], t.theta))
    for sc in (0, 1, 2):
        b = of(X, noise_scale=sc)
        x, y, lost = [], [], 0
        for r in sorted(b, key=lambda r: r["group"]):
            may = R.readable([r], J)
            for k in range(17):
                if r["counted"][k]:
                    if may[k]:
                        x.append(r["x"][k]); y.append(r["y"][k, J])
                    else:
                        lost += 1
        x, y = np.array(x), np.array(y)
        u, v = t.read(y), R.along(y, t.theta) - v0
        d = u - x
        xs = sorted(set(np.round(x, 6)))
        per_x = []
        for a in xs:
            m = np.abs(x - a) < 1e-9
            per_x.append(dict(x=float(a), reads=int(m.sum()), mean_u=float(u[m].mean()), std_u=float(u[m].std()), mean_u_minus_x=float(d[m].mean()), std_u_minus_x=float(d[m].std())))
        thr = []
        for r3 in (-2, -1, 0, 1, 2):
            r_ = r3 / 3
            ab = np.array([int((v[np.abs(x - a) < 1e-9] > r_ * t.M).sum()) for a in xs]); n = np.array([p["reads"] for p in per_x]); s = ab / n
            on = int(((s >= 0.02) & (s <= 0.98)).sum())
            fit = R.fit_share(xs, ab, n) if on >= 3 else (None, None)
            ls = R.fit_share_least_squares(xs, ab, n) if on >= 3 else (None, None)
            thr.append(dict(r=r_, x_star=fit[0], width=fit[1], inputs_on_the_slope=on, x_star_least_squares=ls[0], width_least_squares=ls[1], share_above=[float(q) for q in s], reads_above=[int(q) for q in ab]))
        Q1.append(dict(friction_ps=FR[f], noise_scale=sc, reads=len(x), rows=len(b), rows_lost=sum(bool(r["lost"]) for r in b), slots_lost=lost, width_std_u_minus_x=float(d.std()), width_with_n_minus_1=float(d.std(ddof=1)), shift_mean_u_minus_x=float(d.mean()), v0=v0, M=t.M, per_x=per_x, thresholds=thr,
                       speed=max(r["umax"] for r in b), density_min=min(r["density_min"] for r in b)))
        slots_out["Q1|%s|%d" % (f, sc)] = np.column_stack([x, y.real, y.imag, u, v])

json.dump(dict(analogue=dict(tables=tables, Q1=Q1, Q2=Q2, Q3=Q3), files={k: v["sha256"] for k, v in FILES.items()}), open(os.path.join(R.HERE, "part_analogue.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)
np.savez_compressed(os.path.join(R.HERE, "part_analogue_slots.npz"), **slots_out)

print("\nQ1")
for q in Q1:
    print("  %.2f ps x%d reads %d lost %d  width %.5f shift %+.5f | per x: std from %.4f to %.4f, mean u - x from %+.4f to %+.4f, reads %d to %d | %s" % (q["friction_ps"], q["noise_scale"], q["reads"], q["rows_lost"], q["width_std_u_minus_x"], q["shift_mean_u_minus_x"], min(p["std_u_minus_x"] for p in q["per_x"]), max(p["std_u_minus_x"] for p in q["per_x"]),
          min(p["mean_u_minus_x"] for p in q["per_x"]), max(p["mean_u_minus_x"] for p in q["per_x"]), min(p["reads"] for p in q["per_x"]), max(p["reads"] for p in q["per_x"]), "; ".join("r %+.3f slope %d %s" % (h["r"], h["inputs_on_the_slope"], "no fit" if h["x_star"] is None else "x* %.4f width %.4f (least squares %.4f %.4f)" % (h["x_star"], h["width"], h["x_star_least_squares"], h["width_least_squares"])) for h in q["thresholds"])))
print("\nQ2")
for q in Q2:
    print("  %.2f ps w %.1f sign %+d %-11s x%d points %d reads %d right %d | near zero %s others %s | largest |y| of a miss %s | v_unit %.5f g %.4f %.4f | error rms %.4f mean %+.4f | plan %s lost %d" % (q["friction_ps"], q["w"], q["sign_B"], q["variant"], q["noise_scale"], q["points_counted"], q["reads"], q["right"], tuple(q["near_zero"].values()), tuple(q["others"].values()), q["largest_abs_y_of_a_miss"], q["v_unit"], *q["g"], q["error_rms_in_y"], q["error_mean_in_y"], q["each_point_as_often_as_planned"], q["rows_lost"]))
print("\nQ3")
for q in Q3:
    print("  %.2f ps %s %-4s w %.1f %-11s x%d reads %d wrong %d first 8 %s | v_unit %.5f g %.4f %.4f | error rms %.4f mean %+.4f closest right %.4f | plan %s lost %d | %s" % (q["friction_ps"], q["grid"], q["arm"], q["w"], q["variant"], q["noise_scale"], q["reads"], q["wrong"], q["first_8_per_point"], q["v_unit"], *q["g"], q["error_rms_in_y"], q["error_mean_in_y"], q["closest_right_decision_in_y"], q["each_point_as_often_as_planned"], q["rows_lost"],
          "; ".join("(%g, %g) y %.4f x%d" % (m["x_A"], m["x_B"], m["y"], m["times"]) for m in q["misses"][:12])))
print("\n", time.strftime("%Y-%m-%d %H:%M:%S"), "part_analogue.json written, SHA-256", R.sha(os.path.join(R.HERE, "part_analogue.json")))
