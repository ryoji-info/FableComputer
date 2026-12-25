# -*- coding: utf-8 -*-
"""Tables for the report that c2_count.py keeps in the result file only: Q1 for every x and the shares above every threshold (amendment A4); Q2 at the points next to zero; Q3 at the points next to a threshold (distance in spreads,
expected and counted misses).  Reads c2_result3_second.json only.   -> logs\\c2_extra.md
Subagent of part 2 that took the folder over at 17:46 (round 3, 24 December 2026, Claude Opus 5.6)."""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(os.path.join(HERE, "c2_result3_second.json"), encoding="utf-8")); A = R["analogue"]; P = []; p = P.append; phi = lambda z: 0.5 * math.erfc(-z / math.sqrt(2))
Q1 = {(q["friction_ps"], q["noise_scale"]): q for q in A["Q1"]}; K = [k for f in (0.85, 0.40) for k in ((f, 1), (f, 2)) if k in Q1]

if K:
    p("### Q1 for every input x: mean and standard deviation of u - x (reads)\n"); p("| x | " + " | ".join("%.2f ps, scale %d" % k for k in K) + " |"); p("|---" * (len(K) + 1) + "|")
    for i, x in enumerate(q["x"] for q in Q1[K[0]]["per_x"]):
        p("| %+.1f | %s |" % (x, " | ".join("%+.4f, %.4f (%d)" % (Q1[k]["per_x"][i]["mean_u_minus_x"], Q1[k]["per_x"][i]["std_u_minus_x"], Q1[k]["per_x"][i]["reads"]) for k in K)))
    p("\nMean and standard deviation of u itself for every x are in the result file (`per_x`: `mean_u`, `std_u`); u - x and u have the same standard deviation, because all reads of an entry have the same x.\n")
    p("### Q1: share of reads above the threshold r, for the inputs where it is neither 0 nor 1 (all inputs below have 0, all above have 1)\n"); p("| friction (ps) | noise scale | r | x: share (reads) | inputs with a share between 0.02 and 0.98 | fitted x*, width | reads on the wrong side of the threshold (without the reads whose x lies on it: x = 0 at r = 0) |"); p("|---|---|---|---|---|---|---|")
    for k in K:
        q = Q1[k]
        for t in q["thresholds"]:
            s = t["share_above"]; on = [(x["x"], v, x["reads"]) for x, v in zip(q["per_x"], s) if 0 < v < 1]; lo = [x["x"] for x, v in zip(q["per_x"], s) if v == 0]; hi = [x["x"] for x, v in zip(q["per_x"], s) if v == 1]; clean = (not on or (all(x < min(a for a, _, _ in on) for x in lo) and all(x > max(a for a, _, _ in on) for x in hi))) and (not lo or not hi or max(lo) < min(hi))
            p("| %.2f | %d | %+.4f | %s | %d | %s | %d of %d |" % (*k, t["r"], ("; ".join("%+.1f: %.3f (%d)" % v for v in on) or "none") + ("" if clean else " (not in order)"), t["inputs_on_the_slope"], "no fit" if t["x_star"] is None else "%+.4f, %.4f" % (t["x_star"], t["width"]), t["wrong_side"], q["reads"]))

if K:
    # not in the plan: one error function for the five thresholds together, share of reads above r = Phi((x - r + d)/w); maximum likelihood over all inputs of all thresholds
    import numpy as np
    from scipy.optimize import minimize
    from scipy.special import log_ndtr
    p("\n### Q1, not in the plan: one error function fitted to the shares of all five thresholds together (share above r = Phi((x - x*)/w), x* = r - d)\n"); p("| friction (ps) | noise scale | width w | shift d | standard deviation of u - x (the width of A4) | mean of u - x (the shift of A4) |"); p("|---|---|---|---|---|---|")
    for k in K:
        q = Q1[k]; n = np.array([v["reads"] for v in q["per_x"]], float); x = np.array([v["x"] for v in q["per_x"]]); m = np.array([t["share_above"] for t in q["thresholds"]]) * n; r = np.array([t["r"] for t in q["thresholds"]])[:, None]
        f = lambda c: -float(np.sum(m * log_ndtr((x - r + c[0]) / math.exp(c[1])) + (n - m) * log_ndtr(-(x - r + c[0]) / math.exp(c[1])))); best = min((minimize(f, [0.0, math.log(s)], method="Nelder-Mead", options=dict(xatol=1e-7, fatol=1e-9, maxiter=4000)) for s in (0.01, 0.03, 0.08)), key=lambda z: z.fun)
        p("| %.2f | %d | %.4f | %+.4f | %.4f | %+.4f |" % (*k, math.exp(best.x[1]), best.x[0], q["width_std_u_minus_x"], q["shift_mean_u_minus_x"]))

z = [x for x in A["Q3"] if x["noise_scale"] and x["variant"] == "corrected"]
if z:
    p("\n### Q3, corrected: the points next to a threshold (distance from the threshold in units of the spread about the noise-free read), and the misses\n"); p("| friction (ps) | w, grid, arm | noise scale | spread | points with a distance below 4 spreads: y, noise-free read, distance in spreads, expected share of misses, counted misses | misses at all other points |"); p("|---|---|---|---|---|---|")
    F = {(x["friction_ps"], x["w"], x["grid"], x["arm"]): {(q["x_A"], q["x_B"]): q["mean_read"] for q in x["per_point"]} for x in A["Q3"] if x["noise_scale"] == 0 and x["variant"] == "corrected"}
    for x in z:
        key = (x["friction_ps"], x["w"], x["grid"], x["arm"]); T = x["T"]; s = x.get("spread_about_the_noise_free_read"); M = {(m["x_A"], m["x_B"]): m["times"] for m in x["misses"]}
        if key not in F or not s:
            continue
        L = []; rest = x["wrong"]
        for q in sorted(x["per_point"], key=lambda q: q["y"]):
            f = F[key][q["x_A"], q["x_B"]]; d = min(abs(f - T), abs(f + T)) / s
            if d < 4:
                n = M.get((q["x_A"], q["x_B"]), 0); rest -= n; L.append("(%+g, %+g): %+.4f, %+.4f, %.1f, %.4f, %d of %d" % (q["x_A"], q["x_B"], q["y"], f, d, phi(-d), n, q["reads"]))
        p("| %.2f | %.1f, %s, %s | %d | %.4f | %s | %d |" % (*key, x["noise_scale"], s, "<br>".join(L) or "none", rest))

z = [x for x in A["Q2"] if x["variant"] == "corrected"]
if z:
    p("\n### Q2, corrected: the four points with the smallest abs(y) and their right signs\n"); p("| friction (ps) | w, sign of B | noise scale | y: right of reads |"); p("|---|---|---|---|")
    for x in z:
        M = {(round(m["x_A"], 6), round(m["x_B"], 6)): m["times"] for m in x["misses"]}; L = sorted((q for q in x["per_point"] if abs(q["y"]) > 1e-9), key=lambda q: (abs(q["y"]), q["y"]))[:4]
        p("| %.2f | %.1f, %s | %d | %s |" % (x["friction_ps"], x["w"], "+" if x["sign_B"] > 0 else "-", x["noise_scale"], "; ".join("%+.4f: %d of %d" % (q["y"], q["reads"] - M.get((round(q["x_A"], 6), round(q["x_B"], 6)), 0), q["reads"]) for q in L)))
open(os.path.join(HERE, "logs", "c2_extra.md"), "w", encoding="utf-8").write("\n".join(P) + "\n"); print("\n".join(P))
