# -*- coding: utf-8 -*-
"""Works out, from the stored result files and row files alone, the numbers that the final report and FOR_THE_PAPER.md state in their own words -> logs\\final_facts.txt.  No run.
Subagent "second, second sitting" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import collections, glob, json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); J = lambda f: json.load(open(os.path.join(TOP, f), encoding="utf-8")); P = []; p = lambda *a: P.append(" ".join(str(x) for x in a)); D = J("result8_second.json"); S = {s["name"]: s for s in D["sets"]}; U = {q["name"]: q for q in D["U"]["counted"]}; N = J("noise_facts8.json"); tail = lambda x: math.erfc(x / math.sqrt(2)); PL = J("..\\common\\plan8_values.json")["cloud_record"]["design_program_numbers_for_comparison"]
get = lambda s, K, sc=1: next((t for k in s["per_K"] if k["K"] == K for t in k["tests"] if t["noise_scale"] == sc), None); noise = {(q["set"], q["noise_scale"], k["K"]): k for q in N["sets"] for k in q["per_K"]}
R = ["R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40"]; SW = ["S-SG-85", "S-SG-40"]
p("sizes:", {n: s["size"] for n, s in S.items()}, {n: q["size"] for n, q in U.items()}); p("arm rows:", {n: s["arm_rows"] for n, s in S.items()}, {n: q["arm_rows"] for n, q in U.items()}, "together", sum(s["arm_rows"] for s in S.values()) + sum(q["arm_rows"] for q in U.values()), "+ noise-free twins of S-SG", sum(s.get("arm_rows_of_noise_free_twins", 0) for s in S.values()))
for K in (16, 32, 64):
    for sc in (1, 2):
        for names, what in ((R, "R sets"), (["R-SG-85", "R-OO-85"], "R 0.85"), (["R-SG-40", "R-OO-40"], "R 0.40"), (SW, "S-SG"), (R + SW, "R and S"), (["R-SG-85", "R-OO-85", "S-SG-85"], "R and S 0.85"), (["R-SG-40", "R-OO-40", "S-SG-40"], "R and S 0.40")):
            t = [get(S[n], K, sc) for n in names if n in S]; t = [x for x in t if x]
            if t:
                q = [get(S[n], K, sc) for n in names if n in S and "SG" in n and get(S[n], K, sc)]; p("K %d scale %d %s: plain %d of %d; parity %d of %d" % (K, sc, what, sum(x["wrong_plain"] for x in t), sum(x["reads"] for x in t), sum(x["wrong_parity"] for x in q), sum(x["reads"] for x in q)))
p("all wrong plain reads:", [(n, k["K"], t["noise_scale"], t["wrong_plain"], t["reads"]) for n in R + SW if n in S for k in S[n]["per_K"] for t in k["tests"] if t["wrong_plain"]]); p("all wrong parity reads:", [(n, k["K"], t["noise_scale"], t["wrong_parity"], t["reads"]) for n in S if S[n]["input"] in ("sign", "signed digit") for k in S[n]["per_K"] for t in k["tests"] if t["wrong_parity"]] + [(n, k["K"], t["wrong_parity"], t["reads"]) for n in U for k in U[n]["per_K"] for t in k["tests"] if t["wrong_parity"]])
ALLR = [s for s in list(S.values())]; lost = []; dens = {1: [9, ""], 2: [9, ""]}; cnt = {1: 0, 2: 0}; spd = {1: 0.0, 2: 0.0}
for f in sorted(glob.glob(os.path.join(TOP, "rows", "*_g[0-9][0-9].json"))):
    for r in json.load(open(f, encoding="utf-8"))["rows"]:
        if r["noise_scale"] and r["part"].startswith("test"):
            sc = r["noise_scale"]; cnt[sc] += 1; spd[sc] = max(spd[sc], r["umax"]);
            if r["density_min"] < dens[sc][0] and not r["lost"]:
                dens[sc] = [r["density_min"], os.path.basename(f) + " cell %d %s" % (r["cell"], r["kind"])]
        if r["lost"]:
            lost.append("%s cell %d %s, states %s, lost at %.1f (slot %d), engine %s" % (os.path.basename(f)[:-5], r["cell"], r["kind"], "".join(sorted(set(r["states"]))), r["lost_at"], int(r["lost_at"] // 58.581193853837874), r.get("engine", "processor")))
p("test arm rows with noise:", cnt, "largest speed", spd, "lowest density of rows that were not lost", dens, "\nlost rows:", len(lost), "\n   " + "\n   ".join(lost))
for n in R + SW:
    if n in S:
        s = S[n]; f = "0.85" if n.endswith("85") else "0.40"; i = 0 if f == "0.85" else 1; one = noise[n, 1, 1]; e1 = {"0.85": 34, "0.40": 24}[f]; e16 = {"0.85": 8.1, "0.40": 5.8}[f]
        p("%s: step %.5f (against Part VII %s; against the cloud record's step %+.1f %%), F one cell %.2f (%+.1f %% against %g), F 16 cells %.2f +- %.2f (%+.1f %% against %.1f); tuning F16 %.2f (%+.0f %%); F sqrt K %.1f to %.1f; variance over K: 16: %.2f 64: %s; noise-free largest at 16: %.4f, 64: %s" % (n, s["step"], ["%+.1f %%" % (100 * (s["step"] / x - 1)) for x in PL["part_VII_two_codes_step"][f]], 100 * (s["step"] / PL["step"][f] - 1), 0.5 / one["spread_steps"], 100 * (0.5 / one["spread_steps"] / e1 - 1), e1, 0.5 / noise[n, 1, 16]["spread_steps"], 0.5 / noise[n, 1, 16]["spread_steps"] / math.sqrt(2 * noise[n, 1, 16]["reads"]), 100 * (0.5 / noise[n, 1, 16]["spread_steps"] / e16 - 1), e16, [k for k in s["per_K"] if k["K"] == 16][0]["F_plain"], 100 * ([k for k in s["per_K"] if k["K"] == 16][0]["F_plain"] / e16 - 1), min(0.5 / noise[n, 1, K]["spread_steps"] * math.sqrt(K) for K in (1, 2, 4, 8, 16, 32, 64) if (n, 1, K) in noise), max(0.5 / noise[n, 1, K]["spread_steps"] * math.sqrt(K) for K in (1, 2, 4, 8, 16, 32, 64) if (n, 1, K) in noise), noise[n, 1, 16]["variance_over_K_times_one_cell"], "%.2f" % noise[n, 1, 64]["variance_over_K_times_one_cell"] if (n, 1, 64) in noise else "-", [k for k in s["per_K"] if k["K"] == 16][0]["noise_free"]["largest_abs_v_minus_c"], [(k["noise_free"] or {}).get("largest_abs_v_minus_c") for k in s["per_K"] if k["K"] == 64]))
        p("    F of rows, test reads, against the cloud record:", {K: "%.2f +- %.2f (%.1f, %+.0f %%)" % (0.5 / noise[n, 1, int(K)]["spread_steps"], 0.5 / noise[n, 1, int(K)]["spread_steps"] / math.sqrt(2 * noise[n, 1, int(K)]["reads"]), v[i], 100 * (0.5 / noise[n, 1, int(K)]["spread_steps"] / v[i] - 1)) for K, v in PL["F_plain_row"].items() if (n, 1, int(K)) in noise})
        p("    works up to K =", max([k["K"] for k in s["per_K"] if k["works"]] or [0]), "not at", [k["K"] for k in s["per_K"] if k["works"] is False], "; scale 2, K 16 F %.2f, estimate plain %.2g" % (0.5 / noise[n, 2, 16]["spread_steps"], noise[n, 2, 16]["reads"] * tail(0.5 / noise[n, 2, 16]["spread_steps"])))
        for K in (1, 16):
            e = get(s, K)["by_engine"]; p("    engines, K = %d: %s" % (K, "; ".join("%s %d reads %.5f (%.5f)" % (k, v["reads"], v["rms_v_minus_c"], v["chance_error_of_rms"]) for k, v in e.items())))
for n, q in U.items():
    for k in q["per_K"]:
        a, b = k["tests"][0], k["noise_free"]; w = [x for x in q["wrong_reads"] if x["K"] == k["K"] and x["noise"] and x["plain"] != x["count"]]
        if k["K"] in (1, 8, 16, 32):
            p("%s K %d: %d reads; rms with noise %.4f, without %.4f, noise alone %.4f; wrong plain %d (%.1f %%) and %d without noise, from %d of %d groups or pairs; parity %d and %d; lowest right parity %.3f; Gaussian estimate parity %.2g of the reads" % (n, k["K"], a["reads"], a["rms_v_minus_c"], b["rms_v_minus_c"], k["spread_noise"], a["wrong_plain"], 100 * a["wrong_plain"] / a["reads"], b["wrong_plain"], len({tuple(x["groups"]) for x in w}), len({tuple(x["groups"]) for x in w}) and q["arm_rows"] // 32 // max(1, k["K"] // 16), a["wrong_parity"], b["wrong_parity"], a["lowest_right_parity"], tail(1 / a["rms_v_minus_c"])))
for n in ("B2-SG-85", "B2-SG-40", "B2-OO-85", "B2-OO-40"):
    if n in S:
        s = S[n]
        for k in s["per_K"]:
            t = k["tests"][0]; p("%s K %d: tuning F %.2f / %s; test F %.2f / %s; %d reads, wrong plain %d, parity %s; largest %.3f; noise-free tuning reads largest %.4f; without table: largest %.2f, wrong %d / %s of %d; works %s" % (n, k["K"], k["F_plain"], k["F_parity"] and "%.2f" % k["F_parity"], t["F_plain_test"], t["F_parity_test"] and "%.2f" % t["F_parity_test"], t["reads"], t["wrong_plain"], t["wrong_parity"], t["largest_abs_v_minus_c"], k["noise_free"]["largest_abs_v_minus_c"], k["without_table"]["largest_error_thirds"], k["without_table"]["wrong_noise_free_plain"], k["without_table"]["wrong_noise_free_parity"], k["without_table"]["reads"], k["works"]))
for n in ("A8-85", "A8-40"):
    if n in S:
        for k in S[n]["per_K"]:
            p("%s K %d: %d reads; rms sum %.3f; e %.5f without, %.4f (%.4f) with noise; ratio %.1f and %.1f dB; against the average sum %.1f dB" % (n, k["K"], k["reads"], k["rms_sum"], k["rms_e_noise_free"], k["rms_e_with_noise"], k["chance_error_of_rms_e_with_noise"], k["ratio_dB_noise_free"], k["ratio_dB_with_noise"], k["ratio_dB_with_noise_average_sum"]))
p("noise, all sets, one cell:", N["all_sets_one_cell"]); p("one cell by size and kind:", *["\n   %s: %s" % (x["slots"], {k: "%.5f (%.5f)" % (v["spread_steps"], v["chance_error"]) for k, v in x.items() if k != "slots"}) for x in N["one_cell_by_size_and_kind"]]); t = "\n".join(P); open(os.path.join(TOP, "logs", "final_facts.txt"), "w", encoding="utf-8").write(t + "\n"); print(t)
