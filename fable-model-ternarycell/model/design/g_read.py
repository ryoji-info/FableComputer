# -*- coding: utf-8 -*-
"""g_read.py (lane design, second sitting): reads the arm rows of g_run.py (card\\rows) and counts.  Processor only, numpy and scipy (PY_VENV).
Usage: python g_read.py <part>      parts g1, g3, g4, g2, g5, g6, g7, g8; writes card\\g_<part>.json and prints the tables"""
import json
import math
import os
import sys

import numpy as np
from scipy.special import ndtr, ndtri

import g_common as gc
from g_common import CARD, HERE, ROWS, counts, draw, fr, join, load, now, save_json

part = sys.argv[1]
LAB = "in-model, one program (the design program, rows on the graphics card)"
FR = (0.85, 0.40)
q_ = lambda ps: "85" if ps == 0.85 else "40"
ld = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))


def mom(x):
    x = np.ravel(x)
    m, s = x.mean(), x.std()
    u = (x - m) / s
    return dict(n=int(x.size), mean=float(m), sd=float(s), skewness=float((u ** 3).mean()), skewness_chance=math.sqrt(6 / x.size), excess_kurtosis=float((u ** 4).mean() - 3), excess_kurtosis_chance=math.sqrt(24 / x.size))


if part == "g1":
    import read8
    out = dict(what="G1: rows with noise of the card (64 bit, Philox) against the first sitting's rows (processor, 32 bit, PyTorch's generator): the same sets, groups 0 to 17 (same trits and inputs), noise scale 1", label=LAB, rows=[])
    for name in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40"):
        ps = fr(name)
        a = read8.load(name, 1, 1.0)
        b = load("g1_%s_s1" % name)
        assert a["groups"] == list(range(18)) == b["groups"].tolist()
        z1, z0, C, N = read8.reads(name, a, ps)
        db = dict(a, y=b["y"][:, :, :, 1:, 0])
        z2, _, _, _ = read8.reads(name, db, ps)
        c1, c2 = (counts(z, z0, C, N, (1, 4, 16, 32), parity=name[2] == "S") for z in (z1, z2))
        for p, q in zip(c1, c2):
            r = dict(set=name, K=p["K"], reads=p["reads"], processor=dict(spread=p["spread"], rms_v_minus_c=p["rms_v_minus_c"], F_plain=p["F_plain"], wrong_plain=p["wrong_plain"]), card=dict(spread=q["spread"], rms_v_minus_c=q["rms_v_minus_c"], F_plain=q["F_plain"], wrong_plain=q["wrong_plain"]),
                     card_over_processor=q["spread"] / p["spread"], chance_error_of_the_ratio=math.sqrt(2) * p["chance_independent"])
            r["off_by_chance_errors"] = (r["card_over_processor"] - 1) / r["chance_error_of_the_ratio"]
            out["rows"].append(r)
            print("%s K %2d, %4d reads: spread of v - c processor %.5f, card %.5f, ratio %.4f +- %.4f (%.1f chance errors)" % (name, r["K"], r["reads"], p["spread"], q["spread"], r["card_over_processor"], r["chance_error_of_the_ratio"], r["off_by_chance_errors"]))
    out["written"] = now()
    save_json("g_g1.json", out)

elif part == "g3":
    B = ld("q_d_budget.json")
    out = dict(what="G3: every error of the first sitting's budget drawn at once, rows of 16 cells, sign input, one-period read, thermal noise at scale 1; beside it q_d_budget.json (added in squares)", label=LAB, errors="standard deviations: " + json.dumps(gc.CLASSES), cases=[])
    for ps in FR:
        F = json.load(open(os.path.join(CARD, "g3_frames_%s.json" % q_(ps))))["frames"]["%.2f" % ps]
        for ic, cls in enumerate(gc.CLASSES):
            for trim in ("no", "yes"):
                nm = "g3_%s_%s_%s" % (q_(ps), cls, trim)
                fz, nz = load(nm + "_free_"), load(nm + "_s1_")
                gr = nz["groups"].tolist()
                D = [draw("R-SG-" + q_(ps), 3, 1000 * ic + g) for g in gr]
                e = gc.errors(cls, ps, 3, gr)
                turn = (np.exp(-1j * (F["theta"] + np.radians(e["phase_deg"]))) * (1 + e["scale"]) / F["step"])[:, None, None]
                qv = np.array([d["q"][:, 1:] for d in D]).astype(float)
                t = np.array([d["t"][:, 1:] for d in D])
                share = (1 + e["width"])[:, :, :, None]                               # a wider arm has a larger share in the row's sum (leap8.row: the reader applies this factor, as q_d_read.py does)
                z = (nz["y"][:, :, :, 1:, 0] * share).sum(2) * turn
                z0 = (fz["y"][:, :, :, -1:, 0] * share).sum(2) * qv * turn
                r = counts(z, z0, t * qv, (t != 0).astype(int), (16,))[0]
                pure = (fz["y"][:, :, :, -1:, 0] * share).sum(2) * qv * np.exp(-1j * F["theta"]) / F["step"]      # without the errors of the reader (phase, scale)
                e_arm = join(pure, 16).real - join(t * qv, 16)
                b = [x for x in B if abs(x["friction_ps"] - ps) < 1e-9 and x["tolerances"] == cls and x["trim"] == ("no trim" if trim == "no" else "trimmed")][0]
                ms = ((join(z0, 16).real - join(t * qv, 16)) ** 2).mean(1)
                c = dict(friction_ps=ps, tolerances=cls, trim="no trim" if trim == "no" else "longer arm trimmed", rows_of_16=len(gr), reads=r["reads"], lost=nz["lost"] + fz["lost"], speed=nz["umax"], density_min=nz["hmin"], cells_without_a_shift_within_0p4=sum(i["cells_without_a_shift_within_0p4"] for i in nz["info"]),
                         run=dict(thermal_spread=r["spread"], fixed_error=r["fixed_error"], fixed_error_chance_relative=r["fixed_error_chance"], fixed_error_of_the_cells_alone=float(np.sqrt((e_arm ** 2).mean())), largest_fixed_error_of_a_read=float(np.abs(join(z0, 16).real - join(t * qv, 16)).max()), rows_with_the_largest_tenth_share=float(np.sort(ms)[-max(1, len(ms) // 10):].sum() / ms.sum()),
                                  total=r["rms_v_minus_c"], total_chance_relative=r["rms_v_minus_c_chance"], F_plain=r["F_plain_total"], F_parity=r["F_parity_total"], wrong_plain=r["wrong_plain"], rows_with_a_wrong_plain_read=r["rows_with_a_wrong_plain_read"], wrong_parity=r["wrong_parity"], rows_with_a_wrong_parity_read=r["rows_with_a_wrong_parity_read"],
                                  normal_estimate_plain_given_the_fixed_errors=r["normal_estimate_plain"], normal_estimate_parity_given_the_fixed_errors=r["normal_estimate_parity"], lowest_right_parity=r["lowest_right_parity"], largest_v_minus_c=r["largest"]),
                         budget=dict(thermal_spread=b["lines_steps"]["thermal noise, 353 K"], fixed_error=b["fixed_errors"], total=b["cold"]["total"], F_plain=b["cold"]["F_plain"], F_parity=b["cold"]["F_parity"], wrong_plain_per_read=b["cold"]["wrong_plain"], wrong_parity_per_read=b["cold"]["wrong_parity"], expected_wrong_plain=b["cold"]["wrong_plain"] * r["reads"], expected_wrong_parity=b["cold"]["wrong_parity"] * r["reads"]))
                c["fixed_error_run_over_budget"] = c["run"]["fixed_error"] / c["budget"]["fixed_error"]
                c["F_parity_run_over_budget"] = c["run"]["F_parity"] / c["budget"]["F_parity"]
                if cls == "middle":
                    fu = load(nm + "_full_")
                    zf = (fu["y"][:, :, :, 1:, 0] * share[:8]).sum(2) * turn[:8]
                    c["held_arm_times_sign_against_full_rows"] = dict(groups=8, largest_difference_of_a_cell_steps=float(np.abs(zf - z0[:8]).max()), largest_difference_of_a_row_steps=float(np.abs(join(zf, 16) - join(z0[:8], 16)).max()))
                out["cases"].append(c)
                R, b_ = c["run"], c["budget"]
                print("%.2f ps %-6s %-18s %5d reads: fixed %.4f (+-%.0f %%) budget %.4f; total %.4f / %.4f; F_parity %.2f / %.2f; wrong plain %d (given the fixed errors %.1f; budget %.1f), parity %d (%.2g; %.2g); no shift %d; lost %d%s" % (
                    ps, cls, c["trim"], c["reads"], R["fixed_error"], 100 * R["fixed_error_chance_relative"], b_["fixed_error"], R["total"], b_["total"], R["F_parity"], b_["F_parity"], R["wrong_plain"], R["normal_estimate_plain_given_the_fixed_errors"], b_["expected_wrong_plain"],
                    R["wrong_parity"], R["normal_estimate_parity_given_the_fixed_errors"], b_["expected_wrong_parity"], c["cells_without_a_shift_within_0p4"], c["lost"], "; twins %.1e" % c["held_arm_times_sign_against_full_rows"]["largest_difference_of_a_cell_steps"] if cls == "middle" else ""))
    out["written"] = now()
    save_json("g_g3.json", out)

elif part == "g4":
    P = json.load(open(os.path.join(CARD, "g_pred4.json")))["rows"]
    Q = ld("design_choice8.json")["numbers"]
    out = dict(what="G4: the chosen unit as a whole (design_choice8.json): rows of 16, sign input, parity, weight on the inner gate alone (outer gates at +0.20), longer arm trimmed, read over three carrier periods; for comparison the same rows read over two and one periods, and without the trim", label=LAB, cases=[])
    for ps in FR:
        F = json.load(open(os.path.join(CARD, "g4_frames_%s.json" % q_(ps))))["frames"]["%.2f" % ps]
        for ic, case in enumerate(("equal", "middle_yes", "middle_no")):
            nm = "g4_%s_%s" % (q_(ps), case)
            fz = load(nm + "_free_")
            gr = fz["groups"].tolist()
            D = [draw("R-SG-" + q_(ps), 4, 1000 * (ic > 0) + g) for g in gr]
            qv = np.array([d["q"][:, 1:] for d in D]).astype(float)
            t = np.array([d["t"][:, 1:] for d in D])
            e = gc.errors("middle", ps, 4, gr) if ic else dict(phase_deg=np.zeros(len(gr)), scale=np.zeros(len(gr)), width=np.zeros((len(gr), 16, 2)))
            share = (1 + e["width"])[:, :, :, None]
            for sc in (1.0, 2.0):
                nz = load(nm + "_s%g_" % sc)
                assert nz["groups"].tolist() == gr
                for j, n in enumerate((3, 2, 1)):
                    turn = (np.exp(-1j * (F["theta"][j] + np.radians(e["phase_deg"]))) * (1 + e["scale"]) / F["step"][j])[:, None, None]
                    z = (nz["y"][:, :, :, 1:, j] * share).sum(2) * turn
                    z0 = (fz["y"][:, :, :, -1:, j] * share).sum(2) * qv * turn
                    r = counts(z, z0, t * qv, (t != 0).astype(int), (1, 16) if not ic else (16,))
                    r1 = r[0] if not ic else None
                    r = r[-1]
                    p = [x for x in P if abs(x["friction_ps"] - ps) < 1e-9 and x["periods"] == n][0]
                    ex = p["F_parity_K16"] / sc if not ic else 1 / math.hypot(p["middle, " + ("trimmed" if ic == 1 else "no trim")]["fixed_error_budget"], sc / p["F_parity_K16"])
                    c = dict(friction_ps=ps, case=("equal arms", "middle class of errors, longer arm trimmed", "middle class of errors, no trim")[ic], noise_scale=sc, periods=n, rows_of_16=len(gr), reads=r["reads"], lost=nz["lost"], speed=nz["umax"], density_min=nz["hmin"], thermal_spread=r["spread"], thermal_spread_chance=r["chance_independent"], F_parity_thermal=r["F_parity"],
                             fixed_error=r["fixed_error"], fixed_error_chance_relative=r["fixed_error_chance"], total=r["rms_v_minus_c"], total_chance_relative=r["rms_v_minus_c_chance"], F_parity=r["F_parity_total"], F_plain=r["F_plain_total"], wrong_plain=r["wrong_plain"], wrong_parity=r["wrong_parity"], normal_estimate_plain=r["normal_estimate_plain"], normal_estimate_parity=r["normal_estimate_parity"],
                             lowest_right_parity=r["lowest_right_parity"], largest_v_minus_c=r["largest"], expected_F_parity=ex, F_plain_of_a_cell=r1["F_plain"] if r1 else None, F_plain_of_a_cell_chance=r1["chance_independent"] if r1 else None)
                    out["cases"].append(c)
                    print("%.2f ps %-42s noise %g, %d periods, %5d reads: thermal %.4f, fixed %.4f, total %.4f (+-%.1f %%), F_parity %.2f (expected %.2f), wrong plain %d (%.2g) parity %d (%.2g), lost %d%s" % (ps, c["case"], sc, n, c["reads"], c["thermal_spread"], c["fixed_error"], c["total"], 100 * c["total_chance_relative"], c["F_parity"], ex, c["wrong_plain"], c["normal_estimate_plain"], c["wrong_parity"], c["normal_estimate_parity"], c["lost"], "; F of a cell %.2f" % r1["F_plain"] if r1 else ""))
    out["design_choice8"] = {k: Q[k] for k in ("F_parity_K16_with_a_read_of_3_periods", "F_parity_K16_all_errors_middle_trimmed", "F_parity_K16")}
    out["written"] = now()
    save_json("g_g4.json", out)

elif part == "g2":
    P = {s["name"]: s for s in ld("predictions8.json")["sets"]}
    out = dict(what="G2: the plan's sets in full size with the design program's own rows (card, 32 bit; the first 8 groups of every set again in 64 bit), new trits, inputs and noise; the read without noise from twin rows; beside them predictions8.json (program design_100, stored 04:16:46)", label=LAB, sets=[])
    X2 = 2 / 3 * (256 ** 2 - 1) / (3 * 255 ** 2)
    for name in gc.SETS:
        if not os.path.exists(os.path.join(ROWS, "g2_%s_s1.npz" % name)):
            continue
        ps, typ = fr(name), name[:-3]
        T = gc.table(ps)
        tab = gc.clock_table(ps) if typ in ("B2-SG", "B2-OO", "A8") else None
        fz = load("g2_%s_s0" % name)
        gr = fz["groups"].tolist()
        D = [draw(name, 2, g, tab) for g in gr]
        f = 3.0 if typ[:2] == "B2" else 1.0
        C = np.array([(d["t"] * d["q"])[:, 1:] for d in D]) / f
        N = np.array([(d["t"] != 0)[:, 1:] for d in D]).astype(int)
        turn = np.exp(-1j * math.radians(T["theta_deg"])) / T["step"]
        z0 = fz["y"][:, :, :, 1:, 0].sum(2) * turn
        p1 = P[name]["programs"]["design_100"]
        for sc in (1.0, 2.0):
            if not os.path.exists(os.path.join(ROWS, "g2_%s_s%g.npz" % (name, sc))):
                continue
            nz = load("g2_%s_s%g" % (name, sc))
            n = len(nz["groups"])
            z = nz["y"][:, :, :, 1:, 0].sum(2) * turn
            par = typ in ("R-SG", "U", "S-SG", "B2-SG")
            o = dict(name=name, friction_ps=ps, noise_scale=sc, groups=n, arm_rows=32 * n, lost=nz["lost"] + fz["lost"], speed=nz["umax"], density_min=nz["hmin"], unit="third of a step" if f == 3 else "step", per_K=[])
            if sc == 1.0 and os.path.exists(os.path.join(ROWS, "g2x64_%s_s1.npz" % name)):          # the first 8 groups again in 64 bit with the same random numbers
                a = load("g2x64_%s_s1" % name)["y"][:, :, :, 1:, 0].sum(2) * turn
                va, vb = join(a, 16).real * f, join(z[:8], 16).real * f
                o["format_test"] = dict(groups=8, largest_difference_of_a_cell_steps=float(np.abs(a - z[:8]).max()), largest_difference_of_a_row_of_16_steps=float(np.abs(va - vb).max() / f), decoded_counts_that_differ=int((np.floor(va + 0.5) != np.floor(vb + 0.5)).sum()))
                print("%s: 32 bit against 64 bit, same random numbers, 8 groups: largest difference of a cell %.1e steps, of a row of 16 %.1e, decoded counts that differ %d" % (name, *[o["format_test"][k] for k in ("largest_difference_of_a_cell_steps", "largest_difference_of_a_row_of_16_steps", "decoded_counts_that_differ")]))
            for r in counts(z, z0[:n], C[:n], N[:n], (1, 2, 4, 8, 16, 32, 64, 128), f, par):
                q = [x for x in p1["per_K"] if x["K"] == r["K"]]
                if typ == "A8":
                    e = join(z, r["K"]).real - join(C[:n], r["K"])
                    e0 = join(z0[:n], r["K"]).real - join(C[:n], r["K"])
                    k = dict(K=r["K"], reads=r["reads"], rms_e_with_noise=float(np.sqrt((e ** 2).mean())), chance=r["chance_independent"], rms_e_noise_free=float(np.sqrt((e0 ** 2).mean())), ratio_dB_expected_signal=10 * math.log10(r["K"] * X2 / float((e ** 2).mean())), ratio_dB_own_signal=10 * math.log10(float((join(C[:n], r["K"]) ** 2).mean()) / float((e ** 2).mean())), predicted_dB=q[0]["ratio_dB_with_noise"] if q else None)
                    k["chance_dB"] = 20 * math.log10(1 + k["chance"])
                    o["per_K"].append(k)
                    if k["K"] in (1, 16, 64):
                        print("%s x%g K %3d %5d reads: rms of e %.5f (without noise %.1e), %.2f +- %.2f dB against the expected signal (own signal %.2f), predicted %s" % (name, sc, k["K"], k["reads"], k["rms_e_with_noise"], k["rms_e_noise_free"], k["ratio_dB_expected_signal"], k["chance_dB"], k["ratio_dB_own_signal"], "%.2f" % k["predicted_dB"] if q else "-"))
                    continue
                Fp = q[0]["F_plain"] if q else [x for x in p1["per_K"] if x["K"] == 1][0]["F_plain"] / math.sqrt(r["K"])
                r["predicted_F_plain"] = Fp / sc
                r["predicted_from"] = "predictions8.json" if q else "its K = 1 over the root of K"
                r["F_over_prediction"] = r["F_plain"] / r["predicted_F_plain"]
                r["off_by_chance_errors"] = (r["F_over_prediction"] - 1) / r["chance_independent"]
                w = [x for x in (q[0]["expected_wrong"] if q else []) if x["noise_scale"] == sc and x["size"] == "full"]
                if w:
                    r["predicted_wrong"] = {k: w[0].get(k) for k in ("reads", "plain", "plain_95", "parity", "parity_95")}
                elif typ != "U" and typ != "A8":
                    m = {k: r["reads"] * 2 * float(ndtr(-lim * 2 * Fp / sc)) for k, lim in (("plain", 0.5), ("parity", 1.0))}
                    r["predicted_wrong"] = dict(reads=r["reads"], plain=m["plain"], plain_95=gc.poisson_range(m["plain"]), parity=m["parity"], parity_95=gc.poisson_range(m["parity"]), note="normal distribution with the F above")
                o["per_K"].append(r)
                w = r.get("predicted_wrong")
                print("%s x%g K %3d %5d reads: F_plain %.2f +- %.1f %% (predicted %.2f, %+.1f chance errors), F_parity %.2f; wrong plain %d%s%s; fixed error %.4f, rms of v - c %.4f" % (
                    name, sc, r["K"], r["reads"], r["F_plain"], 100 * r["chance_independent"], r["predicted_F_plain"], r["off_by_chance_errors"], r["F_parity"], r["wrong_plain"], " (predicted %.2g, %d to %d)" % (w["plain"], *w["plain_95"]) if w else "", ", parity %d%s" % (r["wrong_parity"], " (%.2g)" % w["parity"] if w and w["parity"] is not None else "") if par else "", r["fixed_error"], r["rms_v_minus_c"]))
            out["sets"].append(o)
    out["written"] = now()
    save_json("g_g2.json", out)

elif part == "g5":
    Q = ld("q_efg.json")
    out = dict(what="G5: the far tail: reads of 16 to 256 cells, sign input, equal arms, Part VII's levels, one-period read; every arm row is used once; independent rows; 32 bit", label=LAB, cases=[])
    for ps in FR:
        T = gc.table(ps)
        turn = np.exp(-1j * math.radians(T["theta_deg"])) / T["step"]
        q1 = [s for s in ld("predictions8.json")["sets"] if s["name"] == "R-SG-" + q_(ps)][0]["programs"]["design_100"]["per_K"][0]
        for sc in (1.0, 2.0):
            nz = load("g5_%s_s%g_b" % (q_(ps), sc))
            gr = nz["groups"].tolist()
            D = [draw("R-SG-" + q_(ps), 5, 100000 * int(sc) + g) for g in gr]
            q, t = np.array([d["q"][:, 1:] for d in D]), np.array([d["t"][:, 1:] for d in D])
            hi = np.array([d["hi"][:, :, 1] for d in D])
            y = (nz["y"][:, :, :, 1:, 0] * turn).real
            sg = q[:, :, None] * np.array([1, -1])[None, None, :, None]                    # the sign with which the clock drives the arm
            arm = y * sg                                                                   # the arm's read with the clock at +1, kind P
            one = {k: arm[hi == b] for k, b in (("H", 1), ("L", 0))}
            c = dict(friction_ps=ps, noise_scale=sc, groups=len(gr), arm_rows=32 * len(gr), lost=nz["lost"], speed=nz["umax"], density_min=nz["hmin"], arm={k: mom(v) for k, v in one.items()}, per_K=[])
            e_cell = y.sum(2) - t * q
            N = (t != 0).astype(int)
            C = (t * q).astype(float)
            c["cell"] = mom(e_cell)
            held = {k: float((complex(*T["a"]["P" + k]) * np.exp(-1j * math.radians(T["theta_deg"]))).real / T["step"]) for k in "HL"}      # the arm's read without noise
            c["step_with_noise"] = float((one["H"].mean() - one["L"].mean()) / (held["H"] - held["L"]))
            c["step_with_noise_chance"] = float(math.sqrt(one["H"].var() / one["H"].size + one["L"].var() / one["L"].size))
            c["F_plain_of_a_cell"], c["F_plain_of_a_cell_chance"] = 0.5 / math.sqrt(one["H"].var() + one["L"].var()), 0.5 / math.sqrt(one["H"].var() + one["L"].var()) / math.sqrt(2 * e_cell.size)
            dev = {k: v - v.mean() for k, v in one.items()}
            for K in (16, 32, 64, 128, 256):
                e, n_ = join(e_cell, K), join(N, K)
                if e.size < 64:
                    continue
                r = counts(y.sum(2) + 0j, C + 0j, C, N, (K,))[0]
                s = r["rms_v_minus_c"]
                u = np.abs(e) / s
                o = {k: r[k] for k in ("K", "read_rows", "reads", "spread", "chance_independent", "mean_v_minus_c", "largest", "F_plain", "F_parity", "wrong_plain", "wrong_parity")}
                o["reads_with_twice_or_more_wrong"] = int((np.abs(e) >= 2).sum())
                sp = q1["spread"] * sc * math.sqrt(K)
                for nm, lim in (("plain", 0.5), ("parity", 1.0)):
                    o["normal_estimate_%s_measured_spread" % nm] = r["reads"] * 2 * float(ndtr(-lim / s))
                    o["normal_estimate_%s_first_order_spread" % nm] = r["reads"] * 2 * float(ndtr(-lim / sp))
                    # saddle point (Lugannani and Rice) with the measured distributions of one arm's error at H and at L, no normal distribution assumed: chance that a sum of K cells is beyond lim.  A row holds as many arms at H as at L
                    # (zero cells alternate), and the sign of the clock turns every arm's error with equal chance, so the two distributions are taken as symmetric
                    dH, dL = dev["H"], dev["L"]
                    sc_ = math.sqrt(dH.var() + dL.var())                                     # spread of one cell

                    def cgf(a_):
                        k = np.zeros(3)
                        for x in (dH, dL):
                            ch, sh = np.cosh(a_ * x), np.sinh(a_ * x)
                            m0, m1, m2 = ch.mean(), (x * sh).mean(), (x * x * ch).mean()
                            k += (math.log(m0), m1 / m0, m2 / m0 - (m1 / m0) ** 2)
                        return k
                    if lim / K / sc_ < 1.6:
                        a_ = lim / K / sc_ ** 2
                        for _ in range(20):
                            k = cgf(a_)
                            a_ -= (k[1] - lim / K) / k[2]
                        k = cgf(a_)
                        w_, v_ = math.sqrt(2 * K * (a_ * lim / K - k[0])), a_ * math.sqrt(K * k[2])
                        p2 = 2 * (float(ndtr(-w_)) + math.exp(-w_ * w_ / 2) / math.sqrt(2 * math.pi) * (1 / v_ - 1 / w_))
                        o["per_read_%s_from_the_measured_arm_distributions" % nm] = p2
                        o["tilt_in_cell_spreads_%s" % nm] = a_ * sc_
                        o["the_same_over_normal_%s" % nm] = p2 / (2 * float(ndtr(-lim / (sc_ * math.sqrt(K)))))
                o["tail"] = [dict(beyond_spreads=b, reads=int((u > b).sum()), normal=float(e.size * 2 * ndtr(-b))) for b in (2.0, 2.5, 3.0, 3.5, 4.0, 4.5)]
                o["moments"] = mom(e)
                c["per_K"].append(o)
                print("%.2f ps noise %g K %3d %6d reads: F_plain %.3f, F_parity %.3f (+-%.1f %%); wrong plain %d (normal %.1f; first order %.1f), parity %d (%.2g; %.2g)%s; beyond 3, 4 spreads %d (%.1f), %d (%.2f); largest %.2f" % (
                    ps, sc, K, o["reads"], o["F_plain"], o["F_parity"], 100 * o["chance_independent"], o["wrong_plain"], o["normal_estimate_plain_measured_spread"], o["normal_estimate_plain_first_order_spread"], o["wrong_parity"], o["normal_estimate_parity_measured_spread"], o["normal_estimate_parity_first_order_spread"],
                    "; per read from the arms' own distributions: parity %.2e = %.3f of normal" % (o["per_read_parity_from_the_measured_arm_distributions"], o["the_same_over_normal_parity"]) if "the_same_over_normal_parity" in o else "", o["tail"][2]["reads"], o["tail"][2]["normal"], o["tail"][4]["reads"], o["tail"][4]["normal"], o["largest"]))
            print("     step with noise %.5f +- %.5f of the step without; F of a cell %.3f +- %.3f" % (c["step_with_noise"], c["step_with_noise_chance"], c["F_plain_of_a_cell"], c["F_plain_of_a_cell_chance"]))
            print("     one arm: " + "; ".join("%s mean %.4f sd %.5f skewness %+.4f (+-%.4f) excess kurtosis %+.4f (+-%.4f)" % (k, v["mean"], v["sd"], v["skewness"], v["skewness_chance"], v["excess_kurtosis"], v["excess_kurtosis_chance"]) for k, v in c["arm"].items()))
            out["cases"].append(c)
    out["written"] = now()
    save_json("g_g5.json", out)

elif part == "g6":
    A = ld("q_a8_read.json")
    X2 = 2 / 3 * (256 ** 2 - 1) / (3 * 255 ** 2)
    out = dict(what="G6: one slot per activation, long reads, run: rows of 16 cells, x = (2a - 255)/255, clock size from the frozen table (clock_table8.json); ratio in dB of the expected signal (16 x %.4f) to the mean square error of v" % X2, label=LAB, line_of_part_III_dB=42.5, cases=[], clock_sizes=[])
    for ps in [float(x) for x in sys.argv[2:]] or FR:                                   # one friction time only: a look, not stored
        F = json.load(open(os.path.join(CARD, "g6_frames_%s.json" % q_(ps))))
        tab = gc.clock_table(ps)
        T = ld("clock_table8.json")[str(ps)]
        a8 = [x for x in A["rows"] if abs(x["friction_ps"] - ps) < 1e-9][0]
        out["clock_sizes"].append(dict(friction_ps=ps, periods=F["periods"], step=F["step"], theta=F["theta"], largest_difference_of_u_from_the_frozen_table=[float(np.abs(np.array(u) - np.interp(F["g"], T["g"], T["u"])).max()) for u in F["u"]], slot_ps=F["slot_ps"], speed=F["speed"], density_min=F["density_min"]))
        S = 8
        for sd, trim in ((0.0, "no"), (0.005, "no"), (0.005, "yes"), (0.01, "no"), (0.01, "yes")):
            nm = "g6_%s_%s_%s" % (q_(ps), ("%g" % (100 * sd)).replace(".", "p"), trim)
            fz, nz = load(nm + "_s0"), load(nm + "_s1")
            D = [draw("A8-" + q_(ps), 6, 1000 * int(round(200 * sd)) + g, tab) for g in nz["groups"]]
            C = np.array([(d["t"] * d["q"])[:, 1:S + 1] for d in D])
            for j, n in enumerate(F["periods"]):
                turn = np.exp(-1j * F["theta"][j]) / F["step"][j]
                e = (nz["y"][..., j].sum(2) * turn).real - C
                e0 = (fz["y"][..., j].sum(2) * turn).real - C
                dB = lambda x, K=16: 10 * math.log10(K * X2 / float((join(x, K) ** 2).mean()))
                ms = (join(e, 16) ** 2).mean(1)
                c = dict(friction_ps=ps, scatter_of_the_lengths=sd, trim="-" if sd == 0 else ("no trim" if trim == "no" else "longer arm trimmed"), periods=n, reads=int(join(e, 16).size), rows_of_16=len(D), rms_e=float(np.sqrt((join(e, 16) ** 2).mean())), rms_e_noise_free=float(np.sqrt((join(e0, 16) ** 2).mean())), rms_noise=float(np.sqrt((join(e - e0, 16) ** 2).mean())),
                         ratio_dB=dB(e), ratio_dB_chance=20 * math.log10(1 + gc.rel(ms)), ratio_dB_from_single_cells=dB(e, 1), ratio_dB_from_single_cells_chance=20 * math.log10(1 + gc.rel((e.reshape(-1, S) ** 2).mean(1))), ratio_dB_fixed_error_alone=dB(e0, 1), ratio_dB_noise_alone=dB(e - e0, 1), lost=nz["lost"] + fz["lost"], speed=nz["umax"], density_min=nz["hmin"])
                if sd == 0:
                    f2 = [x["times_one_period"] ** 2 for x in ld("q_b.json")["%.2f" % ps]["reads"] if x["periods"] == n]
                    c["first_sitting_dB"] = a8["dB_one_period"] + 10 * math.log10(f2[0] if f2 else [x["times_one_period"] ** 2 for x in ld("q_b.json")["%.2f" % ps]["reads"] if x["periods"] == 16][0] + a8["F2_per_period_at_long_reads"] * (n - 16))
                    c["first_sitting_is"] = "first order, run" if f2 else "extrapolated"
                out["cases"].append(c)
                print("%.2f ps, scatter %.1f %% %-18s read over %2d periods: %.2f +- %.2f dB in rows of 16 (single cells %.2f +- %.2f; fixed error alone %.1f, noise alone %.2f)%s" % (ps, 100 * sd, c["trim"], n, c["ratio_dB"], c["ratio_dB_chance"], c["ratio_dB_from_single_cells"], c["ratio_dB_from_single_cells_chance"], c["ratio_dB_fixed_error_alone"], c["ratio_dB_noise_alone"], "; first sitting %.2f (%s)" % (c["first_sitting_dB"], c["first_sitting_is"]) if sd == 0 else ""))
    out["written"] = now()
    if len(out["clock_sizes"]) == 2:
        save_json("g_g6.json", out)

elif part == "g7":
    F = json.load(open(os.path.join(CARD, "g7_frames.json")))["frames"]
    out = dict(what="G7: noise on the fine grid: the same rows (trits, inputs) on 100 and on 200 cells per half, R-SG, noise scale 1.  'the same random numbers': held over 4 steps in place of 2 on 200 cells, so that both grids get the same numbers at nearly the same times (667 and 1,333 steps per period: the times drift apart by 0.075 %, so the errors of the two grids go together in the first slots and less and less later); 'its own': held over 2 steps, as on 100 cells", label=LAB, cases=[])
    for ps in FR:
        zz = {}
        for N, h in ((100, 2), (200, 4), (200, 2)):
            nz = load("g7_%s_N%d_h%d_" % (q_(ps), N, h))
            f = F["%.2f_%d" % (ps, N)]
            D = [draw("R-SG-" + q_(ps), 7, g) for g in nz["groups"]]
            q, t = np.array([d["q"][:, 1:] for d in D]), np.array([d["t"][:, 1:] for d in D])
            z = (nz["y"][:, :, :, 1:, 0].sum(2) * np.exp(-1j * f["theta"]) / f["step"])
            C = (t * q).astype(float)
            zz[(N, h)] = (z.real - C, counts(z, C + 0j, C, (t != 0).astype(int), (1, 16)), nz, f)
        e1 = zz[(100, 2)][0]
        for k in ((200, 4), (200, 2)):
            e2, r, nz, f = zz[k]
            a, b = zz[(100, 2)][1], r
            rho = float((e1 * e2).mean() / math.sqrt((e1 ** 2).mean() * (e2 ** 2).mean()))
            c = dict(friction_ps=ps, noise="the same random numbers" if k[1] == 4 else "its own", groups=len(nz["groups"]), step_100=zz[(100, 2)][3]["step"], step_200=f["step"], step_ratio=f["step"] / zz[(100, 2)][3]["step"], spread_cell_100=a[0]["spread"], spread_cell_200=b[0]["spread"], ratio_cell=b[0]["spread"] / a[0]["spread"],
                     correlation_of_the_two_errors=rho, ratio_cell_chance=math.sqrt((1 - rho ** 2) / e1.size), spread_row16_100=a[1]["spread"], spread_row16_200=b[1]["spread"], ratio_row16=b[1]["spread"] / a[1]["spread"], ratio_row16_chance=math.sqrt((1 - rho ** 2) / join(e1, 16).size), F_parity_K16_100=a[1]["F_parity"], F_parity_K16_200=b[1]["F_parity"], reads_of_16=a[1]["reads"], wrong_plain=[a[1]["wrong_plain"], b[1]["wrong_plain"]], wrong_parity=[a[1]["wrong_parity"], b[1]["wrong_parity"]], lost=nz["lost"] + zz[(100, 2)][2]["lost"])
            pr = [ld("noise8_%s_%d.json" % (q_(ps), N)) for N in (100, 200)]
            sp = [math.hypot(*[[x["along"] for x in p["rows"] if x["lev"] == lv and x["g"] == 1.0 and x["eps"] == 0.0][0] for lv in "HL"]) for p in pr]
            c["first_order_ratio_in_steps"] = sp[1] / sp[0] / c["step_ratio"]
            rk = np.array([np.corrcoef(e1[:, :, i].ravel(), e2[:, :, i].ravel())[0, 1] for i in range(16)])
            c["correlation_in_slot_1"], c["correlation_in_slot_16"] = float(rk[0]), float(rk[-1])
            c["ratio_cell_slots_1_to_4"] = float(np.sqrt((e2[:, :, :4] ** 2).mean() / (e1[:, :, :4] ** 2).mean()))
            c["ratio_cell_slots_1_to_4_chance"] = float(math.sqrt((1 - rk[:4] ** 2).mean() / e1[:, :, :4].size))
            out["cases"].append(c)
            print("%.2f ps, %s: step on 200 cells %.4f of that on 100; spread of a cell %.5f / %.5f steps, ratio %.4f +- %.4f (first order %.4f); of a row of 16 %.4f / %.4f, ratio %.4f +- %.4f; F_parity %.2f / %.2f; correlation of the errors %.4f (slot 1 %.3f, slot 16 %.3f); ratio in the slots 1 to 4 %.4f +- %.4f" % (ps, c["noise"], c["step_ratio"], c["spread_cell_200"], c["spread_cell_100"], c["ratio_cell"], c["ratio_cell_chance"], c["first_order_ratio_in_steps"], c["spread_row16_200"], c["spread_row16_100"], c["ratio_row16"], c["ratio_row16_chance"], c["F_parity_K16_200"], c["F_parity_K16_100"], rho, rk[0], rk[-1], c["ratio_cell_slots_1_to_4"], c["ratio_cell_slots_1_to_4_chance"]))
    out["written"] = now()
    save_json("g_g7.json", out)

elif part == "g8":
    R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cloud", "part8-cloud-model", "model", "out")
    out = dict(what="G8: the noise runs of the cloud program (copy cloudcheck\\cl_s2_noise.py, processor, 64 bit as the program sets it) against the record's stored rows", label="check of the cloud record", runs=[])
    for k, d in (("85", os.path.join(HERE, "cloudcheck", "out")), ("40", os.path.join(CARD, "cloud")), ("85_x2", os.path.join(CARD, "cloud")), ("40_x2", os.path.join(CARD, "cloud"))):
        f = os.path.join(d, "s2_%s.npz" % k)
        if not os.path.exists(f):
            print("s2_%s: not here" % k)
            continue
        a, b = np.load(os.path.join(R, "s2_%s.npz" % k)), np.load(f)
        o = dict(run="s2_" + k, by="first sitting" if k == "85" else "second sitting", rows=int(a["y"].shape[0]), rows_with_noise=int(a["noisy"].sum()), same_gates_levels_and_seed=bool(np.array_equal(a["gate"], b["gate"]) and np.array_equal(a["lev"], b["lev"]) and int(a["seed"]) == int(b["seed"]) and float(a["scale"]) == float(b["scale"])), largest_difference_of_y=float(np.abs(a["y"] - b["y"]).max()), largest_size_of_y=float(np.abs(a["y"]).max()), largest_difference_of_speed=float(np.abs(a["umax"] - b["umax"]).max()), largest_difference_of_density=float(np.abs(a["hmin"] - b["hmin"]).max()), lost=[int(np.isfinite(x["dead"]).sum()) for x in (a, b)], number_format_of_y=str(b["y"].dtype))
        out["runs"].append(o)
        print(json.dumps(o))
    out["written"] = now()
    save_json("g_g8.json", out)

elif part == "g3b":
    B, G3 = ld("q_d_budget.json"), json.load(open(os.path.join(CARD, "g_g3.json")))["cases"]
    out = dict(what="addition to G3: chance of a wrong read of 16 cells from the fixed errors of many rows (run without noise) and a normal thermal noise with the spread of G3's rows; 64 random sign patterns of the input for every row; beside it the normal estimate from the same total error, as a budget gives it", label=LAB + "; the noise is put in as a normal distribution", cases=[])
    for ps in [float(x) for x in sys.argv[2:]] or FR:                                   # one friction time only: a look, not stored
        F = json.load(open(os.path.join(CARD, "g3_frames_%s.json" % q_(ps))))["frames"]["%.2f" % ps]
        for ic, cls in enumerate(gc.CLASSES):
            for trim in ("no", "yes"):
                z = np.load(os.path.join(ROWS, "g3b_%s_%s_%s.npz" % (q_(ps), cls, trim)))
                y = z["y"].astype(complex)
                n = len(y)
                e = gc.errors(cls, ps, 3, [1000 + g for g in range(n)])
                t = np.array([draw("R-SG-" + q_(ps), 3, 10000 * (ic + 1) + g)["t"][:, 1] for g in range(n)])
                a = (y * (1 + e["width"])).sum(2) * (np.exp(-1j * (F["theta"] + np.radians(e["phase_deg"]))) * (1 + e["scale"]) / F["step"])[:, None]
                E = a.real - t
                q = 2.0 * np.random.Generator(np.random.PCG64([20261227, 7103, int(round(100 * ps)), ic])).integers(0, 2, (n, 64, 16)) - 1
                e0 = (q * E[:, None]).sum(2)                                             # [row, pattern]
                g3 = [c for c in G3 if abs(c["friction_ps"] - ps) < 1e-9 and c["tolerances"] == cls and (c["trim"] == "no trim") == (trim == "no")][0]
                sp = g3["run"]["thermal_spread"]
                fx = float(np.sqrt((e0 ** 2).mean()))
                tot = math.hypot(fx, sp)
                c = dict(friction_ps=ps, tolerances=cls, trim=g3["trim"], rows_of_16=n, thermal_spread=sp, fixed_error=fx, fixed_error_chance_relative=gc.rel((e0 ** 2).mean(1)), total=tot, F_parity=1 / tot, F_parity_budget=g3["budget"]["F_parity"], excess_kurtosis_of_the_fixed_error=mom(e0)["excess_kurtosis"], largest_fixed_error=float(np.abs(e0).max()), cells_without_a_shift_within_0p4=json.loads(str(z["info"]))["cells_without_a_shift_within_0p4"], cells=16 * n)
                for nm, lim in (("plain", 0.5), ("parity", 1.0)):
                    p = (ndtr(-(lim - e0) / sp) + ndtr(-(lim + e0) / sp)).mean(1)
                    c["wrong_per_read_" + nm] = float(p.mean())
                    c["wrong_per_read_%s_chance" % nm] = float(p.std(ddof=1) / math.sqrt(n))
                    c["wrong_per_read_%s_normal_estimate" % nm] = 2 * float(ndtr(-lim / tot))
                    c["wrong_per_read_%s_budget" % nm] = g3["budget"]["wrong_%s_per_read" % nm]
                    c["share_of_the_ten_worst_rows_" + nm] = float(np.sort(p)[-10:].sum() / p.sum()) if p.sum() > 0 else None
                out["cases"].append(c)
                print("%.2f ps %-6s %-18s %d rows: fixed %.4f (+-%.1f %%), F_parity %.2f (budget %.2f), kurtosis %+.2f, largest %.2f; wrong per read plain %.2e +- %.0e (normal %.2e, budget %.2e), parity %.2e +- %.0e (normal %.2e, budget %.2e), ten worst rows hold %s" % (
                    ps, cls, c["trim"], n, fx, 100 * c["fixed_error_chance_relative"], c["F_parity"], c["F_parity_budget"], c["excess_kurtosis_of_the_fixed_error"], c["largest_fixed_error"], c["wrong_per_read_plain"], c["wrong_per_read_plain_chance"], c["wrong_per_read_plain_normal_estimate"], c["wrong_per_read_plain_budget"],
                    c["wrong_per_read_parity"], c["wrong_per_read_parity_chance"], c["wrong_per_read_parity_normal_estimate"], c["wrong_per_read_parity_budget"], "%.2f" % c["share_of_the_ten_worst_rows_parity"] if c["share_of_the_ten_worst_rows_parity"] else "-"))
    out["written"] = now()
    if len({c["friction_ps"] for c in out["cases"]}) == 2:
        save_json("g_g3b.json", out)

elif part == "g6t":
    from scipy.interpolate import PchipInterpolator
    X2 = 2 / 3 * (256 ** 2 - 1) / (3 * 255 ** 2)
    G6 = json.load(open(os.path.join(CARD, "g_g6.json")))["cases"]
    out = dict(what="addition to G6: fixed error of one slot per activation for arms of unequal length, from a table of held arms (length, shift of the inner gate, clock size; interpolated), 4,000 cells per case, x even in 0 to 1: with the trim as in G6 (null of the longer arm at the full clock), with one shift chosen for the least mean square error over all x, and with one shift on each arm chosen so",
               label=LAB + "; tables without noise, arithmetic on them", cases=[])
    for ps in FR:
        z = np.load(os.path.join(ROWS, "g6t_%s.npz" % q_(ps)))
        E, Ds, GS, v = z["eps"], z["shift"], z["g"], z["v"].real
        T = ld("clock_table8.json")[str(ps)]
        xk = np.r_[0, PchipInterpolator(T["g"], T["u"])(GS)]                               # the values x that these clock sizes stand for
        fine = np.linspace(0, 1, 2001)
        B = np.array([np.interp(fine, xk, np.eye(len(xk))[i]) for i in range(1, len(xk))])   # [node, fine x]: the error between the nodes is taken as linear
        W = B @ B.T / len(fine)
        Df = np.round(np.arange(-0.25, 0.4001, 0.0025), 10)
        V = PchipInterpolator(Ds, v, axis=2)(Df)                                           # [level set, length, shift, size]
        rng = np.random.Generator(np.random.PCG64([20261227, 7106, int(round(100 * ps))]))
        n = 4000
        for sd in (0.0025, 0.005, 0.01):
            eps = np.clip(rng.normal(0, sd, (n, 2)), -0.04, 0.04)
            t = rng.integers(-1, 2, n)
            zh = rng.integers(0, 2, n)
            hi = np.stack([np.where(t == 1, 1, np.where(t == -1, 0, zh)), np.where(t == 1, 0, np.where(t == -1, 1, zh))], 1)
            j = np.clip(((eps - E[0]) / (E[1] - E[0])).astype(int), 0, len(E) - 2)
            w = (eps - E[j]) / (E[1] - E[0])
            arm = [(1 - w[:, a])[:, None, None] * V[1 - hi[:, a], j[:, a]] + w[:, a][:, None, None] * V[1 - hi[:, a], j[:, a] + 1] for a in (0, 1)]      # [cell, shift, size] of arm P and arm N (level set 0 = H)
            i0 = int(np.argmin(np.abs(Df)))
            long_ = np.argmax(eps, 1)
            c = np.arange(n)
            lg, so = np.where((long_ == 0)[:, None, None], arm[0], arm[1]), np.where((long_ == 0)[:, None], arm[1][:, i0], arm[0][:, i0])      # longer arm for every shift; shorter arm without a shift
            sg = np.where(long_ == 0, 1.0, -1.0)
            tx = t[:, None] * xk[None, 1:]
            ms = lambda e: np.einsum("...i,ij,...j->...", e, W, e)
            e1 = sg[:, None, None] * (lg - so[:, None]) - tx[:, None]                      # [cell, shift, size]
            m1 = ms(e1)
            res = {"no trim": m1[:, i0].mean()}
            # as in G6: the shift >= 0 at which the longer arm reads at the full clock as an arm of the shorter length at the same level set
            es = eps[c, 1 - long_]
            js = np.clip(((es - E[0]) / (E[1] - E[0])).astype(int), 0, len(E) - 2)
            ws = (es - E[js]) / (E[1] - E[0])
            ks = 1 - hi[c, long_]
            tgt = (1 - ws) * V[ks, js, i0, -1] + ws * V[ks, js + 1, i0, -1]
            d = lg[:, i0:, -1] - tgt[:, None]
            k = np.argmax(d >= 0, 1)
            ok = (d >= 0).any(1)
            k1 = np.maximum(k, 1)
            f = np.where(k == 0, 0.0, np.clip(-d[c, k1 - 1] / np.where(d[c, k1] == d[c, k1 - 1], 1, d[c, k1] - d[c, k1 - 1]), 0, 1))
            pos = np.where(ok, k1 - 1 + f, d.shape[1] - 1.0) + i0
            p0 = np.minimum(pos.astype(int), len(Df) - 2)
            fr_ = (pos - p0)[:, None]
            e_run = (1 - fr_) * e1[c, p0] + fr_ * e1[c, p0 + 1]
            res["the longer arm, null at the full clock (as run in G6)"] = ms(e_run).mean()
            res["the longer arm, shift for the least error over all x"] = m1[:, i0:].min(1).mean()
            m2, best = np.empty(n), np.empty((n, 2))
            co = np.arange(0, len(Df), 10)                                             # first every tenth shift (0.025), then all shifts (0.0025) around the best pair
            for a in range(0, n, 200):
                q = np.arange(a, min(a + 200, n))
                e2 = arm[0][q][:, co][:, :, None] - arm[1][q][:, co][:, None] - tx[q][:, None, None]      # [cell, shift P, shift N, size]
                k_ = ms(e2).reshape(len(q), -1).argmin(1)
                ip, in_ = [np.clip(co[x][:, None] + np.arange(-10, 11)[None], 0, len(Df) - 1) for x in (k_ // len(co), k_ % len(co))]
                r_ = np.arange(len(q))[:, None]
                e2 = arm[0][q][r_, ip][:, :, None] - arm[1][q][r_, in_][:, None] - tx[q][:, None, None]
                m_ = ms(e2).reshape(len(q), -1)
                k_ = m_.argmin(1)
                m2[q] = m_.min(1)
                best[q] = np.stack([Df[ip[r_[:, 0], k_ // 21]], Df[in_[r_[:, 0], k_ % 21]]], 1)
            res["a shift on each arm for the least error over all x"] = m2.mean()
            o = dict(friction_ps=ps, scatter_of_the_lengths=sd, cells=n, rms_shift_on_each_arm=float(np.sqrt((best ** 2).mean())), share_of_shifts_at_the_end_of_the_range=float(((best <= Df[0]) | (best >= Df[-1])).mean()), dB={k_: 10 * math.log10(X2 / x) for k_, x in res.items()}, chance_dB=20 * math.log10(1 + float(0.5 * m2.std() / m2.mean() / math.sqrt(n))))
            for k_, tr in (("no trim", "no trim"), ("the longer arm, null at the full clock (as run in G6)", "longer arm trimmed")):
                g = [x for x in G6 if abs(x["friction_ps"] - ps) < 1e-9 and x["scatter_of_the_lengths"] == sd and x["trim"] == tr and x["periods"] == 64]
                if g:
                    o.setdefault("run_in_G6_dB", {})[k_] = g[0]["ratio_dB_fixed_error_alone"]
            out["cases"].append(o)
            print("%.2f ps, scatter %.2f %%: " % (ps, 100 * sd) + "; ".join("%s %.1f dB" % (k_, x) for k_, x in o["dB"].items()) + ("; rows of G6: %s" % ", ".join("%.1f" % x for x in o["run_in_G6_dB"].values()) if "run_in_G6_dB" in o else ""))
    out["written"] = now()
    save_json("g_g6t.json", out)

elif part == "g3w":                                                                     # why: which rows and cells make the wrong reads with parity in the loose class with the trim (rows of G3b)
    from scipy.interpolate import RegularGridInterpolator
    G3 = json.load(open(os.path.join(CARD, "g_g3.json")))["cases"]
    out = dict(what="which rows and which cells make the wrong reads with parity in the loose class with the trim (G3b, 2,048 rows of 16 cells per friction time).  'Not reached': even the largest shift of the inner gate (0.4 of level) does not make the longer arm read as the shorter one at the full clock (from the table of G6t, lengths cut at +-4 %, so this share is approximate; the run itself counted the cells in g_g3b.json)", label=LAB, cases=[])
    for ps in FR:
        q = q_(ps)
        F = json.load(open(os.path.join(CARD, "g3_frames_%s.json" % q)))["frames"]["%.2f" % ps]
        y = np.load(os.path.join(ROWS, "g3b_%s_loose_yes.npz" % q))["y"].astype(complex)
        n = len(y)
        e = gc.errors("loose", ps, 3, [1000 + g for g in range(n)])
        D = [draw("R-SG-" + q, 3, 30000 + g) for g in range(n)]
        t, hi = np.array([d["t"][:, 1] for d in D]), np.array([d["hi"][:, :, 1] for d in D])
        c0 = (y * (1 + e["width"])).sum(2) * np.exp(-1j * F["theta"]) / F["step"]
        a = c0.real - t                                                                 # error of the cell alone
        ar = (c0 * (np.exp(-1j * np.radians(e["phase_deg"])) * (1 + e["scale"]))[:, None]).real - t      # with the errors of the reader
        sg = 2 * np.random.Generator(np.random.PCG64([20261227, 7107, int(round(100 * ps))])).integers(0, 2, (n, 64, 16)) - 1
        e0 = (sg * ar[:, None]).sum(2)
        sp = [c for c in G3 if abs(c["friction_ps"] - ps) < 1e-9 and c["tolerances"] == "loose" and c["trim"] != "no trim"][0]["run"]["thermal_spread"]
        p = (ndtr(-(1 - e0) / sp) + ndtr(-(1 + e0) / sp)).mean(1)
        w = np.argsort(p)[-10:]
        big = np.abs(a).max(1)
        z = np.load(os.path.join(ROWS, "g6t_%s.npz" % q))
        T = [RegularGridInterpolator((z["eps"], z["shift"]), z["v"][i, :, :, -1].real) for i in (0, 1)]          # level sets H, L at the full clock
        eps = np.clip(e["eps"], -0.04, 0.04)
        k = np.take_along_axis(hi, eps.argmax(2)[:, :, None], 2)[:, :, 0].ravel()
        end, tgt = np.stack([eps.max(2).ravel(), np.full(k.size, 0.4)], 1), np.stack([eps.min(2).ravel(), np.zeros(k.size)], 1)
        r = np.where(k == 1, T[0](tgt) - T[0](end), T[1](tgt) - T[1](end)) > 0
        o = np.argsort(np.abs(a).ravel())[::-1][:200]
        rate = lambda c_: float((lambda q_e: (ndtr(-(1 - q_e) / sp) + ndtr(-(1 + q_e) / sp)).mean())((sg * (c_.real - t)[:, None]).sum(2)))
        ph, sl = np.exp(-1j * np.radians(e["phase_deg"]))[:, None], (1 + e["scale"])[:, None]
        parts = {"errors of the arms and lines alone": rate(c0), "with the reader's scale": rate(c0 * sl), "with the reference phase": rate(c0 * ph), "with both (as in G3 and G3b)": rate(c0 * ph * sl)}
        across = float(np.sqrt((((sg * c0.imag[:, None]).sum(2)) ** 2).mean()))
        c = dict(friction_ps=ps, wrong_per_read_with_parity_by_source=parts, rms_part_across_the_axis_of_a_row=across, phase_error_degrees_in_the_ten_worst_rows=np.abs(e["phase_deg"][w]).round(1).tolist(), scale_error_percent_in_the_ten_worst_rows=(100 * np.abs(e["scale"][w])).round(1).tolist(), rows_of_16=n, share_of_the_ten_worst_rows=float(p[w].sum() / p.sum()), largest_cell_error_in_the_ten_worst_rows=[float(big[w].min()), float(np.median(big[w])), float(big[w].max())], largest_cell_error_of_a_usual_row_median=float(np.median(big)), cells_not_reached_share=float(r.mean()), cells_not_reached_among_the_200_worst_cells=float(r[o].mean()),
                 rms_error_of_a_cell_reached=float(np.sqrt((a.ravel()[~r] ** 2).mean())), rms_error_of_a_cell_not_reached=float(np.sqrt((a.ravel()[r] ** 2).mean())), median_error_of_the_200_worst_cells=float(np.median(np.abs(a.ravel()[o]))))
        out["cases"].append(c)
        print(json.dumps(c))
    out["written"] = now()
    save_json("g_g3b_rows.json", out)

elif part == "g3p":                                                                     # the rate of wrong reads again, sharper than g3b: 4 million rows of 16 cells drawn from the pool of the cells that G3b ran (32,768 per case), each with its own signs, reference phase and scale
    G3B = json.load(open(os.path.join(CARD, "g_g3b.json")))["cases"]
    M, CH = 4000000, 500000
    out = dict(what="chance of a wrong read of 16 cells with all errors at once: %d rows drawn from the 32,768 cells per case that were run without noise in G3b (cells drawn with replacement; signs of the input, reference phase and scale drawn new for every row), thermal noise normal with the spread of G3's rows.  By source: the same rows without the errors of the reader, with its scale only, with its phase only, with both" % M, label=LAB + "; drawn from the pool of run cells, the noise put in as a normal distribution", cases=[])
    for ps in FR:
        F = json.load(open(os.path.join(CARD, "g3_frames_%s.json" % q_(ps))))["frames"]["%.2f" % ps]
        for ic, cls in enumerate(gc.CLASSES):
            for it, trim in enumerate(("no", "yes")):
                y = np.load(os.path.join(ROWS, "g3b_%s_%s_%s.npz" % (q_(ps), cls, trim)))["y"].astype(complex)
                n = len(y)
                e = gc.errors(cls, ps, 3, [1000 + g for g in range(n)])
                t = np.array([draw("R-SG-" + q_(ps), 3, 10000 * (ic + 1) + g)["t"][:, 1] for g in range(n)]).ravel().astype(float)
                c0 = ((y * (1 + e["width"])).sum(2) * np.exp(-1j * F["theta"]) / F["step"]).ravel()
                b = [c for c in G3B if abs(c["friction_ps"] - ps) < 1e-9 and c["tolerances"] == cls and (c["trim"] == "no trim") == (trim == "no")][0]
                sp = b["thermal_spread"]
                rng = np.random.Generator(np.random.PCG64([20261227, 7108, int(round(100 * ps)), ic, it]))
                S = {k: np.zeros(3) for k in ("plain", "parity", "parity, no error of the reader", "parity, scale only", "parity, phase only")}
                sq = np.zeros(2)
                ac = 0.0
                for _ in range(M // CH):
                    i = rng.integers(0, c0.size, (CH, 16))
                    g = 2.0 * rng.integers(0, 2, (CH, 16)) - 1
                    Z, C = (g * c0[i]).sum(1), (g * t[i]).sum(1)
                    ph, sl = np.radians(gc.CLASSES[cls]["phase"] * rng.standard_normal(CH)), 1 + gc.CLASSES[cls]["scale"] * rng.standard_normal(CH)
                    turned = (Z * np.exp(-1j * ph)).real
                    for k, v, lim in (("plain", turned * sl, 0.5), ("parity", turned * sl, 1.0), ("parity, no error of the reader", Z.real, 1.0), ("parity, scale only", Z.real * sl, 1.0), ("parity, phase only", turned, 1.0)):
                        p = ndtr(-(lim - (v - C)) / sp) + ndtr(-(lim + (v - C)) / sp)
                        S[k] += (p.sum(), (p ** 2).sum(), p.max())
                    sq += (((turned * sl - C) ** 2).sum(), CH)
                    ac += (Z.imag ** 2).sum()
                r = {k: dict(per_read=v[0] / M, chance=math.sqrt(max(v[1] / M - (v[0] / M) ** 2, 0) / M)) for k, v in S.items()}
                fx = math.sqrt(sq[0] / sq[1])
                tot = math.hypot(fx, sp)
                c = dict(friction_ps=ps, tolerances=cls, trim=b["trim"], rows=M, cells_in_the_pool=int(c0.size), thermal_spread=sp, fixed_error=fx, F_parity=1 / tot, rms_part_across_the_axis_of_a_row=math.sqrt(ac / M), wrong_per_read=r, normal_estimate=dict(plain=2 * float(ndtr(-0.5 / tot)), parity=2 * float(ndtr(-1 / tot))), budget=dict(plain=b["wrong_per_read_plain_budget"], parity=b["wrong_per_read_parity_budget"]))
                out["cases"].append(c)
                print("%.2f ps %-6s trim %-3s fixed %.4f F_parity %.2f across %.2f: plain %.2e +- %.0e (normal %.1e, budget %.1e); parity %.2e +- %.0e (normal %.1e, budget %.1e); without the reader's errors %.1e, scale only %.1e, phase only %.1e" % (
                    ps, cls, trim, fx, 1 / tot, c["rms_part_across_the_axis_of_a_row"], r["plain"]["per_read"], r["plain"]["chance"], c["normal_estimate"]["plain"], c["budget"]["plain"], r["parity"]["per_read"], r["parity"]["chance"], c["normal_estimate"]["parity"], c["budget"]["parity"], r["parity, no error of the reader"]["per_read"], r["parity, scale only"]["per_read"], r["parity, phase only"]["per_read"]), flush=True)
    out["written"] = now()
    save_json("g_g3p.json", out)
