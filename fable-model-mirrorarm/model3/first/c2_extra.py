# -*- coding: utf-8 -*-
"""Further looks at the stored rows of part 2: no new run, used for no count of the plan.  Written 24 December 2026.  writes c2_extra.json
(1) the uncorrected cases read with the measured zero of the corrected case (the other reading of "minus v0"): wrong symbols and right signs
(2) noise of the single arms of the pairs along the set's axis, against the standard arm's and sqrt(W0/W)
(3) the read without noise at every point of the 5 x 5 grids, in units of v_unit, beside y
(4) distance of the closest grid point from its threshold, without noise, in units of the noise at scale 1
(5) Q1: the shift that the noise makes, and the width, by parts of x"""
import json
import math
import os
import time

import numpy as np

import c2_analogue as A
from c2_common import HERE, RE, ROWS, load, rows_of

out = dict(other_zero=[], arm_noise=[], free=[], closest=[]); rot = lambda t: np.exp(-1j * math.radians(t))
for q in ("Q2", "Q3", "Q3n", "Q3S"):
    for fr in ("0.85", "0.40"):
        for case, (no, w, sign, var) in A.CASES[q].items():
            f = A.fname(q, fr, case)
            if not os.path.exists(os.path.join(ROWS, f + ".json")):
                continue
            grid, reps, geo = A.KIND[q]; ps = A.FR[fr]["ps"]; C = A.pair_case(geo, ps, w, A.LONG[var]); D = A.pair_read(q, fr, case); a, b = C["a"]; T, unit = C["T"], C["v_unit"]; base = dict(set=q, arm=geo, friction_ps=ps, w=float(w), sign_B=sign, grid=grid, variant=A.LONG[var])
            if var == "unc":                                          # (1)
                v0 = A.pair_case(geo, ps, w, "corrected")["v0"]
                for s in reps:
                    d = D[s]; v = np.real(d["Z"] * rot(C["theta_deg"])) - v0; y = a * d["xA"] + sign * b * d["xB"]; use = d["counted"] & np.isfinite(v)
                    if q == "Q2":
                        use &= np.abs(y) > 1e-9; bad = use & ((v > 0) != (y > 0)); out["other_zero"].append(dict(base, noise_scale=s, reads=int(use.sum()), wrong=int(bad.sum()), largest_abs_y_of_a_miss=float(np.abs(y[bad]).max()) if bad.any() else None))
                    else:
                        g = (v > -T * unit).astype(int) + (v > T * unit); t = (y > -T).astype(int) + (y > T); bad = use & (g != t); out["other_zero"].append(dict(base, noise_scale=s, reads=int(use.sum()), wrong=int(bad.sum()), zero_moves_by_in_y=float((v0 - C["v0"]) / unit)))
            d, y = rows_of(f); R = d["rows"]; y = y[:, RE]; free = {}                                                                   # (2)
            for i, r in enumerate(R):
                if r["noise_scale"] == 0:
                    for k in range(1, 17):
                        free.setdefault((r["arm_number"], r["x_of_slot"][k]), []).append(y[i, k])
            free = {k: np.mean(v) for k, v in free.items()}
            for s in reps:
                if s:
                    for n in (0, 1):
                        e = np.array([np.real((y[i, k] - free[(n, r["x_of_slot"][k])]) * rot(C["theta_deg"])) for i, r in enumerate(R) if r["noise_scale"] == s and r["arm_number"] == n for k in range(1, 17)]); e = e[np.isfinite(e)]; W = C["widths"][n]; out["arm_noise"].append(dict(base, noise_scale=s, arm_of_the_pair="AB"[n], W_over_W0=W, slots=len(e), rms=float(np.sqrt(np.mean(e ** 2))), mean=float(e.mean()), rms_times_sqrt_W_over_scale=float(np.sqrt(np.mean(e ** 2)) * math.sqrt(W) / s)))
            s = D[0]; v = (np.real(s["Z"] * rot(C["theta_deg"])) - C["v0"]) / unit; pts = sorted((float(s["xA"][g, k]), float(s["xB"][g, k]), float(v[g, k])) for g, k in np.argwhere(s["counted"]))                       # (3), (4)
            if grid == "5x5":
                out["free"].append(dict(base, T=T, points=[dict(x_A=p, x_B=q_, y=a * p + sign * b * q_, read=r) for p, q_, r in pts]))
            if q != "Q2":
                sd = math.sqrt(np.mean([(np.real(z * rot(C["theta_deg"])) - C["v0"] - unit * {(p, q_): r for p, q_, r in pts}[(float(xa), float(xb))]) ** 2 for z, xa, xb, c in zip(D[1]["Z"].ravel(), D[1]["xA"].ravel(), D[1]["xB"].ravel(), D[1]["counted"].ravel()) if c and np.isfinite(z)])) / unit
                c = min(pts, key=lambda p: min(abs(p[2] - T), abs(p[2] + T))); i = min(pts, key=lambda p: min(abs(a * p[0] + sign * b * p[1] - T), abs(a * p[0] + sign * b * p[1] + T))); out["closest"].append(dict(base, T=T, noise_in_y_scale_1=sd, closest_read=dict(x_A=c[0], x_B=c[1], y=a * c[0] + sign * b * c[1], read=c[2], distance=min(abs(c[2] - T), abs(c[2] + T)), in_noise=min(abs(c[2] - T), abs(c[2] + T)) / sd), closest_of_the_exact_unit=dict(x_A=i[0], x_B=i[1], distance=min(abs(a * i[0] + sign * b * i[1] - T), abs(a * i[0] + sign * b * i[1] + T)))))
out["Q1_parts"] = []                                                  # (5) Q1: shift by the noise (mean of u - x with noise less that without) and width, by parts of x
if os.path.exists(os.path.join(ROWS, "c2_Q1_85.json")) and os.path.exists(os.path.join(ROWS, "c2_Q1_40.json")):
    for fr in ("0.85", "0.40"):
        e = {x["noise_scale"]: x for x in A.score1(fr)}
        for s in (1, 2):
            p, f = e[s]["per_x"], e[0]["per_x"]; n = np.array([q["reads"] for q in p]); m = np.array([q["mean_u_minus_x"] - r["mean_u_minus_x"] for q, r in zip(p, f)]); sd = np.array([q["std_u_minus_x"] for q in p]); x = np.array([q["x"] for q in p]); w = n / sd ** 2
            for name, k in (("all", x < 9), ("-1.0 to -0.7", x < -0.65), ("-0.6 to -0.1", (x > -0.65) & (x < -0.05)), ("0 to 0.5", (x > -0.05) & (x < 0.55)), ("0.6 to 1.0", x > 0.55)):
                out["Q1_parts"].append(dict(friction_ps=A.FR[fr]["ps"], noise_scale=s, x=name, reads=int(n[k].sum()), shift_by_the_noise=float((m[k] * w[k]).sum() / w[k].sum()), chance=float(w[k].sum() ** -0.5), width=float(np.sqrt((sd[k] ** 2 * n[k]).sum() / n[k].sum()))))
            c = out["Q1_parts"][-5]; out.setdefault("Q1_constant_shift", []).append(dict(friction_ps=A.FR[fr]["ps"], noise_scale=s, chi2=float(((m - c["shift_by_the_noise"]) ** 2 * w).sum()), degrees_of_freedom=20))
json.dump(dict(out, time=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, "c2_extra.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)
for e in out["other_zero"]:
    print("other zero:", {k: v for k, v in e.items() if k not in ("grid", "arm")})
for e in out["closest"]:
    print("closest: %s %.2f w %.1f %s %s: noise %.4f; read %+.4f at (%g, %g), %.4f from its threshold = %.2f noises; exact unit %.4f" % (e["arm"], e["friction_ps"], e["w"], e["grid"], e["variant"], e["noise_in_y_scale_1"], e["closest_read"]["read"], e["closest_read"]["x_A"], e["closest_read"]["x_B"], e["closest_read"]["distance"], e["closest_read"]["in_noise"], e["closest_of_the_exact_unit"]["distance"]))
for g in sorted({(e["friction_ps"], e["W_over_W0"], e["arm"]) for e in out["arm_noise"]}, reverse=True):
    x = [e for e in out["arm_noise"] if (e["friction_ps"], e["W_over_W0"], e["arm"]) == g]; n = sum(e["slots"] for e in x); print("noise of an arm %s %.2f ps width %.4f: rms x sqrt(W) / scale %.5f (%d slots)" % (g[2], g[0], g[1], math.sqrt(sum(e["rms_times_sqrt_W_over_scale"] ** 2 * e["slots"] for e in x) / n), n))
