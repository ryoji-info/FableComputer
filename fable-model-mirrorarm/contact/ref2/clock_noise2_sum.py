# -*- coding: utf-8 -*-
"""R5: thermal noise and source noise of the driven cell side by side -> clock_noise2.json, clock_noise2.md (reference subagent, second part, 23 December 2026).
Input: clock_noise2_thermal.npz/.json, clock_noise2_source.npz/.json (clock_noise2.py), ref/clock_noise.json (this morning's six states), ref/noise_ref.json, ref/noise_drift.json, common/noise_sizes.json.
growth = noise with the clock on over noise with the clock off, same contact and drift.  Rule B over thermal noise, clock on = base x growth of the source noise / growth of the thermal noise;
base = 1 without drift, and with drift the ratio at rest from the linear solution (ref/noise_drift_sum.json: rule B is a few percent high there).
Scatter: jackknife over the copies (a copy has the same random numbers in every state).
Also written, for R6: the noise per bit at rest (linear solution) and a curve g = 1/(1 + c clock^2) of the source noise for every contact, with c from all measured clocks of both parts."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
J = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
JD = 0.05975
T, S = np.load(os.path.join(HERE, "clock_noise2_thermal.npz")), np.load(os.path.join(HERE, "clock_noise2_source.npz"))
mt, ms = J(HERE, "clock_noise2_thermal.json"), J(HERE, "clock_noise2_source.json")
assert mt["states"] == ms["states"]
old, nr, nd, dsum, ns = J(C, "ref", "clock_noise.json"), J(C, "ref", "noise_ref.json"), J(C, "ref", "noise_drift.json"), J(C, "ref", "noise_drift_sum.json"), J(C, "common", "noise_sizes.json")
C9 = nr["contacts_ohm_um"]
assert sum(map(sum, mt["lost"])) == 0 and sum(map(sum, ms["lost"])) == 0, "a copy was lost"


def var(Z, keep):
    """mean square per quadrature, [bit]"""
    z = Z[:, keep]
    d = z - z.mean(1, keepdims=True)
    return (np.abs(d) ** 2).sum(1).mean((1, 2)) / (len(keep) - 1) / 2


states = mt["states"]
idx = {(s["contact"], s["J"], s["A"]): i for i, s in enumerate(states)}


def growth(i, o, keep):
    """thermal growth, source growth, their ratio; for both bits together, bit 0, bit 1"""
    g = []
    for z in (T["Z"], S["Z"]):
        a, b = var(z[i], np.asarray(keep) % z.shape[2]) if z.shape[2] < len(keep) else var(z[i], keep), var(z[o], np.asarray(keep) % z.shape[2]) if z.shape[2] < len(keep) else var(z[o], keep)
        g.append(np.sqrt(np.r_[a.mean() / b.mean(), a / b]))
    return np.array([g[0], g[1], g[1] / g[0]])


def with_error(i, o):
    M = T["Z"].shape[2]
    assert S["Z"].shape[2] == M
    full = growth(i, o, list(range(M)))
    jk = np.array([growth(i, o, [c for c in range(M) if c != k]) for k in range(M)])
    return full, np.sqrt((M - 1) / M * ((jk - jk.mean(0)) ** 2).sum(0))


def on_axis(z, i, o, keep):
    """noise on the axis of the unequal bits (the axis on which SUM is decided) over the noise per quadrature with the clock off: bit 0, bit 1; and the same for the direction across it"""
    a = z[i][:, keep]
    m = a.mean((1, 2, 3))
    u = (m[1] - m[0]) / abs(m[1] - m[0])
    n = (a - a.mean(1, keepdims=True)) * np.conj(u)
    b = var(z[o], keep)
    f = lambda v: np.sqrt((v ** 2).sum(1).mean((1, 2)) / (len(keep) - 1) / b)
    return np.array([f(n.real), f(n.imag)])


def rest(s):
    """linear numbers with the clock off: thermal noise 1 um (terminal, model's stress) and source noise per unit size (pressure form), both bits"""
    if s["contact"] in ("%g" % c for c in C9):
        q = [("%g" % c) for c in C9].index(s["contact"])
        e = [r for r in J(C, "ref", "noise_equi.json")["rows"] if r["N"] == 120 and r["R"] == C9[q]]
        if s["J"] == 0:
            return float(np.sqrt(np.mean([[r["terminal_model_stress"] for r in e if r["level"] == lv][0] ** 2 for lv in (-0.20, 0.40)]))), nr["k_lin"]["pres"]["bits"][q]
        return dsum["drifts"]["0.05975"]["sigma_T_bits_1um"][q], nd["k"]["0.05975"]["k_drift"][q]
    return None, None


chk, rows = [], []
for (c, j, A), i in idx.items():
    if A == 0:
        M = T["Z"].shape[2]
        a, b = [math.sqrt(var(z["Z"][i], list(range(M))).mean()) * float(z["scale"]) for z in (T, S)]
        la, lb = rest(states[i])
        chk.append(dict(contact=c, J=j, thermal=a, thermal_linear=la, source=b, source_linear=lb))
        continue
    f, e = with_error(i, idx[c, j, 0.0])
    M = T["Z"].shape[2]
    ax = [on_axis(z, i, idx[c, j, 0.0], list(range(M))) for z in (T["Z"], S["Z"])]
    jk = np.array([on_axis(S["Z"], i, idx[c, j, 0.0], [q for q in range(M) if q != k]) for k in range(M)])
    axe = np.sqrt((M - 1) / M * ((jk - jk.mean(0)) ** 2).sum(0))
    rb = dsum["drifts"]["0.05975"]["rule_B_over_thermal_bits"]
    base = 1.0 if j == 0 else rb[[("%g" % q) for q in C9].index(c)] if c in [("%g" % q) for q in C9] else float(np.interp(65, C9, rb))        # 65 law 0.5: between 57.2 and 100
    rows.append(dict(contact=c, J=j, clock=A, base=base, thermal_growth=f[0, 0], thermal_growth_error=e[0, 0], source_growth=f[1, 0], source_growth_error=e[1, 0], rule_B_over_thermal=base * f[2, 0], error=base * e[2, 0],
                     thermal_growth_bits=f[0, 1:].tolist(), thermal_growth_bits_error=e[0, 1:].tolist(), source_growth_bits=f[1, 1:].tolist(), source_growth_bits_error=e[1, 1:].tolist(),
                     thermal_on_axis_bits=ax[0][0].tolist(), thermal_across_bits=ax[0][1].tolist(), source_on_axis_bits=ax[1][0].tolist(), source_on_axis_bits_error=axe[0].tolist(), source_across_bits=ax[1][1].tolist(),
                     fastest_fluid=[max(mt["fastest"][i][b], ms["fastest"][i][b]) for b in (0, 1)], lowest_density=[min(mt["lowest_density"][i][b], ms["lowest_density"][i][b]) for b in (0, 1)]))

# ------------------------------------------------------------------------------------------------- for R6
k_rest = {}
for q, c in enumerate(C9):
    k_rest["N|%g" % c] = [nr["k_lin"]["half"]["-0.20"][q], nr["k_lin"]["half"]["+0.40"][q]]
    k_rest["D|%g" % c] = [nr["k_lin_drift_0p05975"]["-0.20"][q], nr["k_lin_drift_0p05975"]["+0.40"][q]]
sys.path.insert(0, HERE)
import lin_cell as LC                                                    # noqa: E402
import noise_fdt as NF                                                    # noqa: E402
for name, R, a in (("65 law 0.5", 65.0, 0.5), ("150 law 0.26", 150.0, 0.26)):
    for d, jj, fo in (("N", 0.0, "half"), ("D", JD, "dens")):
        v = []
        for lv, n in ((-0.20, 0.80), (0.40, 1.40)):
            NF.CONTACTS = (R * n ** -a,)                                 # the function reads this list of its module
            v.append(float(np.ravel(NF.k_lin(lv, jj, fo))[0]))
        k_rest["%s|%s" % (d, name)] = v
pts = {}
for r in rows:
    pts.setdefault(("N" if r["J"] == 0 else "D") + "|" + r["contact"], []).append((r["clock"], r["source_growth_bits"], r["source_growth_bits_error"]))
for r in old["rows"]:
    pts.setdefault(("N" if r["J"] == 0 else "D") + "|%g" % r["R"], []).append((r["A"], r["source_levels"], [0.045, 0.045]))
curve = {}
for k, p in pts.items():
    c = []
    for b in (0, 1):
        x = np.array([a * a for a, _, _ in p])
        y = np.array([1 / g[b] - 1 for _, g, _ in p])
        w = np.array([(g[b] ** 2 / max(e[b], 0.01)) ** 2 for _, g, e in p])
        c.append(float((w * x * y).sum() / (w * x * x).sum()))
    curve[k] = c
HE, H2 = J(C, "ref", "held_ref.json")["states"], J(HERE, "held2_ref.json")["rows"]


def quiet(c, j, A):
    """largest speed on the cell faces of the held states without any noise (larger of the two bits): pressure form, 100 cells, where this morning has it, else density form on the finest grid"""
    d = "N" if j == 0 else "D"
    if c == "65 law 0.5":
        return max(r["umax_run_faces"] for r in H2 if r["design"] == d and r["R"] == 65 and r["law"] == 0.5 and r["clock"] == A and r["cells"] == 200)
    for form, n in (("pressure", 100), ("pressure", 400), ("density", 200), ("density", 400)):
        s = [x["speed"] for x in HE if x["design"] == d and x["form"] == form and "%g" % x["R"] == c and x["clock"] == A and x["cells"] == n]
        if s:
            return s[0]
    raise ValueError((c, j, A))


speed_step = {}                                                          # rise of the largest speed (16 copies x 5 slots, both bits) by source noise of the size 0.00384
for r in rows:
    i = idx[r["contact"], r["J"], r["clock"]]
    r["speed_quiet"], r["speed_with_source_noise_0p00384"] = quiet(r["contact"], r["J"], r["clock"]), max(ms["fastest"][i])
    speed_step.setdefault(("N" if r["J"] == 0 else "D") + "|" + r["contact"], []).append(r["speed_with_source_noise_0p00384"] - r["speed_quiet"])
speed_step = {k: float(np.mean(v)) for k, v in speed_step.items()}
speed_step["N|65 law 0.5"] = float(np.interp(65, (57.2, 100), (speed_step["N|57.2"], speed_step["N|100"])))      # its quiet speed is known in the density form only: interpolated between 57.2 and 100 instead
curve_axis = {}
for r in rows:
    k = ("N" if r["J"] == 0 else "D") + "|" + r["contact"]
    curve_axis.setdefault(k, []).append([(1 / g - 1) / r["clock"] ** 2 for g in r["source_on_axis_bits"]])
curve_axis = {k: np.mean(v, 0).tolist() for k, v in curve_axis.items()}
curve_axis["N|150 law 0.26"] = curve_axis["N|150"]
fallback = [k for k in curve if k not in curve_axis]                      # measured this morning only, where the noise on the axis of SUM was not taken apart: the mean over both directions is used
Rn = {"N": [0, 20, 57.2, 100, 150, 200], "D": [0, 57.2, 150]}
curve["N|150 law 0.26"] = curve["N|150"]                                 # not measured: taken from 150 with one R
curve_axis.update({k: curve[k] for k in fallback})
W = nr["width_um_where_0p00384_is_thermal"]["bits"]["half"]
rb = dsum["drifts"]["0.05975"]["rule_B_over_thermal_bits"]
base_rest = {k: 1.0 if k[0] == "N" else float(np.interp(float(k[2:].split(" ")[0]), C9, rb)) for k in k_rest}      # rule B over thermal noise at rest
out = dict(note="R5; meaning: clock_noise2.py, clock_noise2_sum.py", base_rest=base_rest, check=chk, rows=rows, this_morning=old["rows"], speed_step=speed_step, k_rest=k_rest, curve=curve, curve_axis=curve_axis, curve_axis_from_the_mean_of_both_directions=fallback, curve_points={k: [[a, g] for a, g, _ in p] for k, p in pts.items()}, width_um=W,
           copies=int(T["Z"].shape[2]), wide_um=mt["wide_um"], steps_per_period=[mt["steps_per_period"], ms["steps_per_period"]])
json.dump(out, open(os.path.join(HERE, "clock_noise2.json"), "w"), indent=1)
L = ["| clock off: design, contact | thermal noise, 1 um: this run | linear | source noise per unit size: this run | linear |", "|---|---|---|---|---|"]
for x in chk:
    L.append("| %s, %s | %.5f | %s | %.4f | %s |" % ("N" if x["J"] == 0 else "D", x["contact"], x["thermal"], "-" if x["thermal_linear"] is None else "%.5f" % x["thermal_linear"], x["source"], "-" if x["source_linear"] is None else "%.4f" % x["source_linear"]))
L += ["", "| clock on: design, contact, clock | thermal noise on over off (bit 0, bit 1) | source noise on over off (bit 0, bit 1) | rule B over thermal noise, clock on | width of the cell whose thermal noise in the burst this is (um) | noise on the axis of SUM, on over off (bit 0, bit 1): thermal; source | largest speed without noise; with source noise 0.00384 |", "|---|---|---|---|---|---|---|"]
for x in rows:
    L.append("| %s, %s, %.3f | %.3f +- %.3f (%.2f, %.2f) | %.3f +- %.3f (%.2f, %.2f) | **%.2f** +- %.3f | %.2f | %.2f, %.2f; %.2f, %.2f | %.3f; %.3f |" % ("N" if x["J"] == 0 else "D", x["contact"], x["clock"], x["thermal_growth"], x["thermal_growth_error"], *x["thermal_growth_bits"],
                                                                                                    x["source_growth"], x["source_growth_error"], *x["source_growth_bits"], x["rule_B_over_thermal"], x["error"], W / x["rule_B_over_thermal"] ** 2, *x["thermal_on_axis_bits"], *x["source_on_axis_bits"], x["speed_quiet"], x["speed_with_source_noise_0p00384"]))
open(os.path.join(HERE, "clock_noise2.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
print("rise of the largest speed by source noise of the size 0.00384:", {k: round(v, 4) for k, v in speed_step.items()})
print("curves g = 1/(1 + c clock^2):", {k: [round(x, 2) for x in v] for k, v in curve.items()})
