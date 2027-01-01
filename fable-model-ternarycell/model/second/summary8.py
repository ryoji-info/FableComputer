# -*- coding: utf-8 -*-
"""Short tables over all sets for the report and for the paper, from result8_second.json, u8.json (inside it) and noise_facts8.json -> logs\\all_sets8.md, summary8.json.  No run.

  1. wrong reads at noise scale 1, one line per set, one column per K        2. the same at twice the noise
  3. step, F of one cell and of 16 cells, Gaussian estimates of the largest K    4. what the plan expected and what was found (numbers only)
Subagent "second, second sitting" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8")); D = J("result8_second.json"); N = J("noise_facts8.json"); KS = (1, 2, 4, 8, 16, 32, 64); P = []; p = P.append; OUT = {}
SETS = {s["name"]: s for s in D["sets"]}; UC = {q["name"]: q for q in D["U"].get("counted", [])}; tail = lambda x: math.erfc(x / math.sqrt(2)); signed = lambda s: s["input"] in ("sign", "signed digit")


def test(s, K, sc):
    for k in s["per_K"]:
        if k["K"] == K:
            for t in k["tests"]:
                if t["noise_scale"] == sc:
                    return t


def cell(s, K, sc):
    t = test(s, K, sc)
    if t is None:
        return "-"
    return "%d; %d of %s" % (t["wrong_parity"], t["wrong_plain"], format(t["reads"], ",")) if signed(s) else "%d of %s" % (t["wrong_plain"], format(t["reads"], ","))


def line(s, sc):
    return "| %s | %s |" % (s["name"], " | ".join(cell(s, K, sc) for K in KS))


def works(s):
    """largest K at which the set works in the plan's sense (Section 2); set U has no such word in the plan"""
    k = [(x["K"], x.get("works")) for x in s["per_K"]]; return "-" if all(w is None for _, w in k) else "K = %d" % max([K for K, w in k if w] or [0]) + ("" if any(w is False for _, w in k) else " (the largest counted)")


order = [n for n in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "U-85", "U-40", "S-SG-85", "S-SG-40", "B2-SG-85", "B2-SG-40", "B2-OO-85", "B2-OO-40")]; every = {**SETS, **UC}
p("### Wrong reads at thermal noise (noise scale 1), test groups\n\nSign input (SG): wrong with the parity decoding; wrong with the plain decoding, of the reads. Bursts on or off (OO): plain decoding. -85: friction time 0.85 ps, -40: 0.40 ps.\n\n| set | %s | works up to |\n|---|%s---|" % (" | ".join("K = %d" % K for K in KS), "---|" * len(KS)))
for n in order:
    if n in every:
        p(line(every[n], 1) + " %s |" % works(every[n]))
p("\n### Wrong reads at twice the thermal noise (noise scale 2)\n\n| set | %s | arm rows, lost |\n|---|%s---|" % (" | ".join("K = %d" % K for K in KS), "---|" * len(KS)))
for n in order:
    if n in SETS and test(SETS[n], 1, 2):
        t = test(SETS[n], 1, 2); p(line(SETS[n], 2) + " %d, %d |" % (32 * t["groups"], t["rows_lost"]))
noise = {(q["set"], q["noise_scale"], k["K"]): k for q in N["sets"] for k in q["per_K"]}


def largest_K(spread_per_cell, limit, half):
    """largest K whose Gaussian estimate of the rate of wrong reads stays below the limit: spread sqrt(K), threshold at `half` steps"""
    K = 0
    while tail(half / (spread_per_cell * math.sqrt(K + 1))) < limit and K < 100000:
        K += 1
    return K


p("\n### Step, F and Gaussian estimates\n\nF: distance from a count to the threshold over the spread of the read (plain 0.5 steps, parity 1 step; B2 sets in thirds of a step). The estimates take the spread of the test reads of one cell, normal noise and a variance that grows with K. They are not counts.\n\n| set | step | angle (deg) | F of one cell, plain: tuning reads; test reads | F of 16 cells, plain: tuning reads; test reads | largest K with an estimated rate below 1e-6: plain; parity | below 1e-9: plain; parity |\n|---|---|---|---|---|---|---|"); OUT["F"] = []
for n in order:
    if n not in SETS:
        continue
    s = SETS[n]; k = {x["K"]: x for x in s["per_K"]}; third = 3 if n.startswith("B2") else 1; one = noise[n, 1, 1]["spread_steps"] * third; six = noise[n, 1, 16]["spread_steps"] * third; est = {(lim, h): largest_K(one, lim, h) for lim in (1e-6, 1e-9) for h in (0.5, 1.0)}; f = lambda lim: "%d; %s" % (est[lim, 0.5], est[lim, 1.0] if signed(s) else "-")
    p("| %s | %.5f | %.3f | %.1f; %.1f | %.2f; %.2f | %s | %s |" % (n, s["step"], s["theta_deg"], k[1]["F_plain"], 0.5 / one, k[16]["F_plain"], 0.5 / six, f(1e-6), f(1e-9))); OUT["F"].append(dict(set=n, step=s["step"], theta_deg=s["theta_deg"], F_one_cell_tuning=k[1]["F_plain"], F_one_cell_test=0.5 / one, F_16_cells_tuning=k[16]["F_plain"], F_16_cells_test=0.5 / six, reads_16=noise[n, 1, 16]["reads"], largest_K_gaussian={"1e-6": [est[1e-6, 0.5], est[1e-6, 1.0] if signed(s) else None], "1e-9": [est[1e-9, 0.5], est[1e-9, 1.0] if signed(s) else None]}, unit="third of a step" if third == 3 else "step"))
p("\n### Found and expected from the noise: wrong reads of the plain decoding at K = 16, 32 and 64\n\nEstimate: reads x erfc(threshold / (sqrt 2 x spread)), with the spread of the test reads of that K.\n\n| set | noise scale | K | reads | wrong plain: found; estimate | wrong parity: found; estimate |\n|---|---|---|---|---|---|"); OUT["estimates"] = []
for n in order:
    if n in SETS:
        s = SETS[n]; third = 3 if n.startswith("B2") else 1
        for sc in (1, 2):
            for K in (16, 32, 64):
                t = test(s, K, sc)
                if t:
                    sp = t["rms_v_minus_c"]; a, b = t["reads"] * tail(0.5 / sp), t["reads"] * tail(1 / sp); p("| %s | %d | %d | %d | %d; %.2g | %s |" % (n, sc, K, t["reads"], t["wrong_plain"], a, "%d; %.2g" % (t["wrong_parity"], b) if signed(s) else "-")); OUT["estimates"].append(dict(set=n, noise_scale=sc, K=K, reads=t["reads"], wrong_plain=t["wrong_plain"], estimate_plain=a, wrong_parity=t["wrong_parity"] if signed(s) else None, estimate_parity=b if signed(s) else None))
p("\n### One slot per activation, not rounded (A8): error of the read e = v - sum of t x\n\n| set | K | reads | root mean square of e in steps: without noise; with noise (chance error) | ratio of the mean squares of the sum and of e: without noise; with noise | the same with the mean square that the sum has on average |\n|---|---|---|---|---|---|")
for n in ("A8-85", "A8-40"):
    for k in SETS[n]["per_K"] if n in SETS else ():
        p("| %s | %d | %s | %.5f; %.4f (%.4f) | %.1f dB; %.1f dB | %.1f dB |" % (n, k["K"], format(k["reads"], ","), k["rms_e_noise_free"], k["rms_e_with_noise"], k["chance_error_of_rms_e_with_noise"], k["ratio_dB_noise_free"], k["ratio_dB_with_noise"], k["ratio_dB_with_noise_average_sum"]))
p("\n### Unequal arms (U), standard deviation of the lengths 1.0 %, no trim: size of the error\n\n| set | K | reads (rows) | root mean square of v - c: with noise; without noise (from the table) | noise alone | wrong plain: with noise; without | wrong parity: with noise; without | smallest distance of a right parity read from its threshold (1 = none used up) |\n|---|---|---|---|---|---|---|---|")
for n, q in UC.items():
    for k in q["per_K"]:
        a, b = k["tests"][0], k["noise_free"]; p("| %s | %d | %s (%d) | %.4f; %.4f | %.4f | %d (%.1f %%); %d | %d; %d | %.3f; %.3f |" % (n, k["K"], format(a["reads"], ","), a["reads"] // 16, a["rms_v_minus_c"], b["rms_v_minus_c"], k["spread_noise"], a["wrong_plain"], 100 * a["wrong_plain"] / a["reads"], b["wrong_plain"], a["wrong_parity"], b["wrong_parity"], a["lowest_right_parity"], b["lowest_right_parity"]))
E = ["### Spread of v - c in the test reads at noise scale 1, engine by engine (amendment A1, item 5)\n\nThe chance error of a root mean square from n reads is taken as 1 / sqrt(2 n) of it. The sets that are not named here hold rows of the card's single-precision engine only.\n\n| set | K | processor: wrong plain of reads; spread (chance error) | card, double precision | card, single precision | all together |\n|---|---|---|---|---|---|"]
for n in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40"):
    for K in (1, 16):
        t_ = test(SETS[n], K, 1); f = lambda a: "-" if a is None else "%d of %s; %.5f (%.5f)" % (a["wrong_plain"], format(a["reads"], ","), a["rms_v_minus_c"], a["rms_v_minus_c"] / math.sqrt(2 * a["reads"])); E.append("| %s | %d | %s | %s |" % (n, K, " | ".join(f(t_["by_engine"].get(e)) for e in ("processor", "card, double", "card, single")), f(t_)))
open(os.path.join(HERE, "logs", "engines8.md"), "w", encoding="utf-8").write("\n".join(E) + "\n"); print("\n".join(E))
W = {"R-SG": "held, sign of the burst", "R-OO": "held, burst on or off", "S-SG": "new in every slot, sign of the burst"}; Q = ["**Table A. Rows of equal arms with full bursts: wrong reads.** With the sign input: wrong with parity / wrong with the nearest count, of the reads. With bursts on or off: nearest count.\n\n| weights, input | friction time (ps) | step | spread of one cell (steps) | 16 cells, thermal noise | 16 cells, twice the noise | 64 cells, thermal noise | 64 cells, twice the noise |\n|---|---|---|---|---|---|---|---|"]
c_ = lambda s, K, sc: (lambda t_: "%d / %d of %s" % (t_["wrong_parity"], t_["wrong_plain"], format(t_["reads"], ",")) if signed(s) else "%d of %s" % (t_["wrong_plain"], format(t_["reads"], ",")))(test(s, K, sc))
for n in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "S-SG-85", "S-SG-40"):
    s = SETS[n]; Q.append("| %s | %.2f | %.4f | %.4f | %s | %s | %s | %s |" % (W[n[:4]], s["friction_ps"], s["step"], noise[n, 1, 1]["spread_steps"], c_(s, 16, 1), c_(s, 16, 2), c_(s, 64, 1), c_(s, 64, 2)))
Q.append("\nFour arm rows were lost at twice the noise and 0.40 ps, none at thermal noise; the reads that hold them are left out.\n\n**Table B. Unequal arms and two bits per slot, thermal noise: wrong reads** (wrong with parity / wrong with the nearest count, of the reads; digits from zero: nearest count).\n\n| what | friction time (ps) | 4 cells | 8 cells | 16 cells | 32 cells |\n|---|---|---|---|---|---|")
for n, w in (("U-85", "arms of unequal length (1.0 %), sign input"), ("U-40", "the same"), ("B2-SG-85", "two bits, digits -3, -1, +1, +3"), ("B2-SG-40", "the same"), ("B2-OO-85", "two bits, digits 0, 1, 2, 3"), ("B2-OO-40", "the same")):
    s = every[n]; Q.append("| %s | %.2f | %s |" % (w, s["friction_ps"], " | ".join(c_(s, K, 1) if test(s, K, 1) else "-" for K in (4, 8, 16, 32))))
open(os.path.join(HERE, "logs", "paper_tables8.md"), "w", encoding="utf-8").write("\n".join(Q) + "\n"); print("\n".join(Q))
OUT.update(code="second", made_by="summary8.py", written=time.strftime("%Y-%m-%d %H:%M:%S"), from_=["result8_second.json", "noise_facts8.json"]); json.dump(OUT, open(os.path.join(HERE, "summary8.json"), "w"), indent=1, allow_nan=False); t = "\n".join(P); open(os.path.join(HERE, "logs", "all_sets8.md"), "w", encoding="utf-8").write(t + "\n"); print(t)
