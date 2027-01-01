# -*- coding: utf-8 -*-
"""q_d_read.py (lane design, PLAN8 Section 4, 3 (d)): how exact things must be.  Reads q_d_85.npz and q_d_40.npz (q_d_runs.py: arms without noise) and the noise tables; everything in steps, sign input, full clock.
Cell: arm P minus arm N (mirror).  Row of 16: independent errors on every arm (or line), trits -1, 0, +1 with a third each, zero cells half zero-high and half zero-low.  Writes q_d_exact.json."""
import json
import math
import os

import numpy as np
from scipy.interpolate import PchipInterpolator, RegularGridInterpolator
from scipy.special import ndtr

HERE = os.path.dirname(os.path.abspath(__file__))
VOLT = lambda lev: 240 + 256.7 * lev + 290.0 * (np.sqrt(1 + lev) - 1)               # mV on an S gate for a level: a n + b sqrt(n) through the four voltages of Part VII, Table 4 (158, 240, 319, 617 mV at -0.20, 0, 0.20, 1.00); arithmetic
SL = lambda lev: 256.7 + 145.0 / math.sqrt(1 + lev)                                  # its slope, mV per unit of level
LEVEL = {("inner", "H"): 1.0, ("inner", "L"): -0.2, ("outer", "H"): 0.2, ("outer", "L"): 1.0}
out = {}
rng = np.random.Generator(np.random.PCG64([20261227, 4001]))
for ps in (0.85, 0.40):
    z = np.load(os.path.join(HERE, "q_d_%02d.npz" % round(100 * ps)))
    y, m = z["y"], json.loads(str(z["meta"]))
    um, hm = z["umax"], z["hmin"]
    get = {(q["lev"], q["name"], round(q["d"], 4), round(q["eps"], 4)): i for i, q in enumerate(m)}
    b = {k: y[get[(k, "base", 0.0, 0.0)]] for k in "HL"}
    S = b["H"] - b["L"]
    th, s = np.angle(S), abs(S)
    v = lambda q: q * np.exp(-1j * th) / s
    n = json.load(open(os.path.join(HERE, "noise8_%02d_100.json" % round(100 * ps))))
    sg = {q["lev"]: q["along"] / s for q in n["rows"] if q["g"] == 1.0 and q["eps"] == 0.0}
    cell = math.hypot(sg["H"], sg["L"])
    o = dict(friction_ps=ps, step=float(s), mV_per_unit_level={"%s %s" % k_: SL(q_) for k_, q_ in LEVEL.items()}, arm_output_steps={k: [float(v(b[k]).real), float(v(b[k]).imag)] for k in "HL"}, noise_cell=cell, noise_row_16=4 * cell, per_error={})
    slope = {}
    for nm in ("inner", "outer_both", "outer_left", "outer_right", "all_three", "clock", "width"):
        for k in "HL":
            f = lambda d: v(y[get[(k, nm, d, 0.0)]] * ((1 + d) if nm == "width" else 1.0))
            slope[(nm, k)] = (f(0.01) - f(-0.01)) / 0.02
        a, c = slope[(nm, "H")], slope[(nm, "L")]
        rms = math.sqrt((a.real ** 2 + c.real ** 2))                                   # a cell whose two arms have errors of their own (average over the trits: half of the arms at H, half at L)
        r = dict(along_per_unit={"H": float(a.real), "L": float(c.real)}, across_per_unit={"H": float(a.imag), "L": float(c.imag)})
        if nm in ("inner", "outer_both", "outer_left", "outer_right", "all_three"):
            gt = "inner" if nm in ("inner", "all_three") else "outer"
            rmv = math.hypot(a.real / SL(LEVEL[(gt, "H")]), c.real / SL(LEVEL[(gt, "L")]))
            r.update(cell_per_0p01=0.01 * rms, row16_per_0p01=0.04 * rms, cell_per_mV=rmv, row16_per_mV=4 * rmv, row16_across_per_0p01=0.04 * math.hypot(a.imag, c.imag), common_to_both_arms_plus_cell_per_0p01=0.01 * float((a - c).real),
                     level_error_for_half_the_noise=0.5 * cell / rms, mV_for_half_the_noise=0.5 * cell / rmv)
        elif nm == "clock":
            D = a - c                                                                  # both arms of a cell have the same clock line
            r.update(cell_plus_per_1_percent=0.01 * float(D.real), cell_plus_across_per_1_percent=0.01 * float(D.imag), zero_cell_per_1_percent=0.0, row16_rms_per_1_percent_independent_lines=0.01 * abs(float(D.real)) * math.sqrt(16 * 2 / 3),
                     row16_at_full_count_per_1_percent_all_lines=0.16 * float(D.real), rms_1_2_3_percent=[p * 0.01 * abs(float(D.real)) * math.sqrt(16 * 2 / 3) for p in (1, 2, 3)])
        else:
            r.update(cell_per_1_percent=0.01 * rms, row16_per_1_percent=0.04 * rms, row16_per_2_percent=0.08 * rms, row16_across_per_1_percent=0.04 * math.hypot(a.imag, c.imag))
        o["per_error"][nm] = r
    # arms of other lengths, with a shift of the inner gate
    E, Dd = np.round(np.arange(-0.06, 0.0601, 0.01), 10), np.round(np.arange(0, 0.4001, 0.05), 10)
    A = {k: np.array([[v(y[get[(k, "eps", round(float(d), 4), round(float(e), 4))]] - b[k]) for d in Dd] for e in E]) for k in "HL"}      # [eps, d]: difference from the nominal arm
    o["length"] = {k: dict(eps=E.tolist(), along=[float(q.real) for q in A[k][:, 0]], across=[float(q.imag) for q in A[k][:, 0]]) for k in "HL"}
    o["length"]["row16_per_1_percent_linear"] = 4 * math.hypot(*[(PchipInterpolator(E, A[k][:, 0].real)(0.01) - PchipInterpolator(E, A[k][:, 0].real)(-0.01)) / 2 for k in "HL"])
    f0 = {k: (PchipInterpolator(E, A[k][:, 0].real), PchipInterpolator(E, A[k][:, 0].imag)) for k in "HL"}
    Df = np.round(np.arange(0, 0.40001, 0.005), 10)
    fine = {}
    for k in "HL":
        a1 = PchipInterpolator(Dd, A[k].real, axis=1)(Df) + 1j * PchipInterpolator(Dd, A[k].imag, axis=1)(Df)
        fine[k] = a1
    R = {k: (RegularGridInterpolator((E, Df), fine[k].real, bounds_error=False, fill_value=None), RegularGridInterpolator((E, Df), fine[k].imag, bounds_error=False, fill_value=None)) for k in "HL"}

    def trim(k, el, es):
        """shift d of the inner gate of an arm of length el so that it reads as the arm of length es (el >= es) along the axis; nan if there is none up to 0.4"""
        tgt = f0[k][0](es)
        t = R[k][0](np.stack([np.repeat(el[:, None], len(Df), 1), np.repeat(Df[None], len(el), 0)], -1)) - tgt[:, None]
        up = t >= 0
        i = np.argmax(up, 1)
        ok = up.any(1)
        i1 = np.maximum(i, 1)
        t0_, t1_ = t[np.arange(len(el)), i1 - 1], t[np.arange(len(el)), i1]
        d = np.where(i == 0, 0.0, Df[i1 - 1] + (Df[i1] - Df[i1 - 1]) * np.clip(-t0_ / np.where(t1_ == t0_, 1, t1_ - t0_), 0, 1))
        return np.where(ok, d, np.nan)
    n_ = 400000
    o["unequal"] = []
    for sd in (0.005, 0.01, 0.02):
        eP, eN = np.clip(rng.normal(0, sd, n_), -0.06, 0.06), np.clip(rng.normal(0, sd, n_), -0.06, 0.06)
        t = rng.integers(-1, 2, n_)
        zh = rng.integers(0, 2, n_)
        hP, hN = np.where(t == 1, 1, np.where(t == -1, 0, zh)), np.where(t == 1, 0, np.where(t == -1, 1, zh))
        DP = np.where(hP == 1, f0["H"][0](eP), f0["L"][0](eP)) + 1j * np.where(hP == 1, f0["H"][1](eP), f0["L"][1](eP))
        DN = np.where(hN == 1, f0["H"][0](eN), f0["L"][0](eN)) + 1j * np.where(hN == 1, f0["H"][1](eN), f0["L"][1](eN))
        e0 = DP - DN
        el, es = np.maximum(eP, eN), np.minimum(eP, eN)
        d = {k: trim(k, el, es) for k in "HL"}
        fail = {k: float(np.isnan(d[k]).mean()) for k in "HL"}
        hl = np.where(eP >= eN, hP, hN)                                                 # the level set of the longer arm
        hs = np.where(eP >= eN, hN, hP)
        sgn = np.where(eP >= eN, 1.0, -1.0)
        Dl = lambda dd: np.where(hl == 1, R["H"][0](np.stack([el, dd["H"]], -1)), R["L"][0](np.stack([el, dd["L"]], -1))) + 1j * np.where(hl == 1, R["H"][1](np.stack([el, dd["H"]], -1)), R["L"][1](np.stack([el, dd["L"]], -1)))
        Ds = np.where(hs == 1, f0["H"][0](es), f0["L"][0](es)) + 1j * np.where(hs == 1, f0["H"][1](es), f0["L"][1](es))
        res = {}
        for nm, dd in (("trim, a shift of its own for each level set", {k: np.where(np.isnan(d[k]), 0.4, d[k]) for k in "HL"}), ("trim, one shift for both level sets (that of H)", {k: np.where(np.isnan(d["H"]), 0.4, d["H"]) for k in "HL"}),
                       ("trim, one shift (mean of the two)", {k: 0.5 * (np.where(np.isnan(d["H"]), 0.4, d["H"]) + np.where(np.isnan(d["L"]), 0.4, d["L"])) for k in "HL"})):
            res[nm] = sgn * (Dl(dd) - Ds)
        row = lambda e: (4 * math.sqrt((e.real ** 2).mean()), 4 * math.sqrt((e.imag ** 2).mean()))
        sig16 = 4 * cell
        G = {}
        for nm, e in [("no trim", e0)] + list(res.items()):
            al, ac = row(e)
            E16 = e.real[:n_ // 16 * 16].reshape(-1, 16) * np.where(rng.integers(0, 2, (n_ // 16, 16)) == 1, 1, -1)
            q = E16.sum(1)
            wrong = {h: float((ndtr(-(lim - q) / sig16) + ndtr(-(lim + q) / sig16)).mean()) for h, lim in (("plain", 0.5), ("parity", 1.0))}
            G[nm] = dict(row16_rms_along=al, row16_rms_across=ac, times_the_thermal_spread=al / sig16, wrong_reads_of_a_row_of_16=wrong)
        o["unequal"].append(dict(sd=sd, cases=G, no_trim_possible=fail, mean_shift=dict(H=float(np.nanmean(d["H"])), L=float(np.nanmean(d["L"]))), rms_shift_mV=dict(H=float(np.sqrt(np.nanmean((VOLT(1.0 + d["H"]) - VOLT(1.0)) ** 2))), L=float(np.sqrt(np.nanmean((VOLT(-0.2 + d["L"]) - VOLT(-0.2)) ** 2)))),
                                   share_of_shifts_above_0p25=dict(H=float((np.nan_to_num(d["H"], nan=9.0) > 0.25).mean()), L=float((np.nan_to_num(d["L"], nan=9.0) > 0.25).mean()))))
    # the reference's phase: v' = v cos d + w sin d
    o["phase"] = dict(error_at_full_count_16_steps={str(p): 16 * (1 - math.cos(math.radians(p))) for p in (1, 2, 3, 5, 10)}, degrees_for_half_a_step_at_16=math.degrees(math.acos(1 - 0.5 / 16)), across_part_of_a_row_of_16_with_1_percent_arms=[q for q in o["unequal"] if q["sd"] == 0.01][0]["cases"]["no trim"]["row16_rms_across"],
                       fs_per_degree_at_the_clock=1e3 / 360 * 0.98915 / 1.0)
    o["reader_scale"] = dict(row16_rms_per_1_percent=0.01 * math.sqrt(16 * 2 / 3), at_full_count_per_1_percent=0.16)      # an error of the step the reader divides by: v changes by (error) x (count)
    out["%.2f" % ps] = o
    print("\nfriction time %.2f ps: step %.4f; one arm reads (along, across) H %+.3f %+.3f, L %+.3f %+.3f steps; noise: cell %.4f, row of 16 %.4f steps" % (ps, s, *o["arm_output_steps"]["H"], *o["arm_output_steps"]["L"], cell, 4 * cell))
    for nm, r in o["per_error"].items():
        print("  %-11s along per unit H %+.3f L %+.3f, across %+.3f %+.3f; " % (nm, r["along_per_unit"]["H"], r["along_per_unit"]["L"], r["across_per_unit"]["H"], r["across_per_unit"]["L"]) + "; ".join("%s %s" % (k, "%.5f" % q if not isinstance(q, list) else " ".join("%.4f" % x for x in q)) for k, q in r.items() if not k.endswith("per_unit")))
    print("  length: row of 16 per 1 %% (linear) %.4f steps" % o["length"]["row16_per_1_percent_linear"])
    for q in o["unequal"]:
        print("  arms with a standard deviation of %.1f %%: no trim possible within 0.4: H %.4f L %.4f; shift rms %.0f and %.0f mV; above 0.25: %.4f %.4f" % (100 * q["sd"], q["no_trim_possible"]["H"], q["no_trim_possible"]["L"], q["rms_shift_mV"]["H"], q["rms_shift_mV"]["L"], q["share_of_shifts_above_0p25"]["H"], q["share_of_shifts_above_0p25"]["L"]))
        for nm, c in q["cases"].items():
            print("      %-50s row of 16: rms along %.4f (%.2f of the thermal spread), across %.4f; wrong reads plain %.2e parity %.2e" % (nm, c["row16_rms_along"], c["times_the_thermal_spread"], c["row16_rms_across"], c["wrong_reads_of_a_row_of_16"]["plain"], c["wrong_reads_of_a_row_of_16"]["parity"]))
    print("  phase: error at count 16 for 1, 2, 3, 5, 10 degrees: %s steps; half a step at %.1f degrees" % (" ".join("%.4f" % q for q in o["phase"]["error_at_full_count_16_steps"].values()), o["phase"]["degrees_for_half_a_step_at_16"]))
json.dump(out, open(os.path.join(HERE, "q_d_exact.json"), "w"), indent=1)
