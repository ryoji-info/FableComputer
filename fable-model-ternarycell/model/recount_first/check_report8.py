# -*- coding: utf-8 -*-
"""Recount of the first code: the numbers PRINTED in the driver's REPORT.md (tables) against my recount, token by token.
A printed number is right if my number rounds to it (half a unit of its last digit).  Tables of additions are compared with extra8.json, noise8.json and
fine8.json, whose numbers compare8b.py has confirmed.  Output: check_report8.json and a printed list."""
import json
import math
import os
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
M = json.load(open(os.path.join(HERE, "blind", "recount8_first.json"), encoding="utf-8"))
X = json.load(open(os.path.join(FIRST, "extra8.json"), encoding="utf-8"))
D = json.load(open(os.path.join(FIRST, "result8_first.json"), encoding="utf-8"))
NZ = {x["set"]: x for x in json.load(open(os.path.join(FIRST, "noise8.json"), encoding="utf-8"))["sets"]}
TXT = open(os.path.join(FIRST, "REPORT.md"), encoding="utf-8").read()
S = {s["name"]: s for s in M["sets"]}
UC = {s["name"]: s for s in M["U"]["counted"]}
DU = {s["name"]: s for s in D["U"]["counted"]}
T0 = {t["friction_ps"]: t for t in M["T0"]}
TOK = re.compile(r"(?<![A-Za-z0-9_])[-+]?\d[\d,]*(?:\.\d+)?(?:e[-+]?\d+)?")
res, bad = {}, []


def tables(text):
    """heading -> list of tables, a table = list of rows, a row = list of cells"""
    out, head, cur = {}, None, None
    for ln in text.split("\n"):
        if ln.startswith("#"):
            head, cur = ln.lstrip("# ").strip(), None
        elif ln.startswith("**") and head and head.startswith("Answers"):
            cur = None
        elif ln.startswith("|"):
            c = [x.strip() for x in re.split(r"(?<!\\)\|", ln)[1:-1]]
            if cur is None:
                cur = []
                out.setdefault(head, []).append(cur)
            if not all(re.fullmatch(r":?-+:?", x) for x in c):
                cur.append(c)
        else:
            cur = None
    return out


TB = tables(TXT)


def toks(cell):
    L = []
    for t in TOK.findall(cell.replace("**", "").replace("\u2212", "-")):
        s = t.replace(",", "")
        if "e" in s:
            m, e = s.split("e")
            d = len(m.split(".")[1]) if "." in m else 0
            tol = 0.5 * 10 ** (int(e) - d)
        else:
            d = len(s.split(".")[1]) if "." in s else 0
            tol = 0.5 * 10 ** (-d) if d else 0.0
        L.append((t, float(s), tol))
    return L


def check(table, place, cell, want):
    """want: numbers in the order in which they are printed; None = do not check this token"""
    t = toks(cell)
    n = res.setdefault(table, [0, 0])
    if len(t) != len(want):
        bad.append((table, place, cell, "tokens %d, expected %d: %s" % (len(t), len(want), want)))
        n[1] += 1
        return
    for (s, v, tol), w in zip(t, want):
        if w is None:
            continue
        n[0] += 1
        if abs(v - w) > tol * (1 + 1e-6) + 1e-12:
            n[1] += 1
            bad.append((table, place, s, w))


def per(s, K):
    return [e for e in s["per_K"] if e["K"] == K][0]


def test(s, K, ns):
    return [o for o in per(s, K)["tests"] if o["noise_scale"] == ns][0]


# ---- Answers, table of point 2
for row in TB["Answers (Q-A, Q-B and the codes' part of Q-C)"][0][1:]:
    n, par = row[0].split(",")[0], "parity" in row[0]
    for K, c in zip((1, 16, 32, 64), row[1:]):
        a, b = test(S[n], K, 1), test(S[n], K, 2)
        w = "wrong_parity" if par else "wrong_plain"
        check("Answers 2", (row[0], K), c, [(1.0 if par else 0.5) / a["rms_v_minus_c"], a[w], a["reads"], b[w], b["reads"]])
# ---- Answers, table of point 4
for row in TB["Answers (Q-A, Q-B and the codes' part of Q-C)"][1][1:]:
    n, K = row[0], int(row[1])
    e = per(UC[n], K)
    o, f = e["tests"][0], e["noise_free"]
    r = [x for x in DU[n]["from_the_table_with_random_draws"] if x["K"] == K][0]
    check("Answers 4", (n, K, "reads"), row[2], [o["reads"], o["reads"] / 16])
    check("Answers 4", (n, K, "rms"), row[3], [o["rms_v_minus_c"], f["rms_v_minus_c"], o["rms_v_minus_v_of_the_table"]])
    check("Answers 4", (n, K, "plain"), row[4], [o["wrong_plain"]])
    check("Answers 4", (n, K, "parity"), row[5], [o["wrong_parity"]])
    p = r["wrong_parity_with_noise"]
    check("Answers 4", (n, K, "random"), row[6], [r["rms_noise_free"], 100 * r["wrong_plain_with_noise"]] + ([0, r["reads"]] if p == 0 else [p]))
# ---- T0
A, B = T0[0.85], T0[0.40]
D0 = {t["friction_ps"]: t for t in D["T0"]}
rows = {r[0]: r[1:] for r in TB["T0"][0][1:]}


def two(name, f):
    for t, c in zip((A, B), rows[name]):
        check("T0", name[:40], c, f(t))


two("clock", lambda t: [t["clock"]])
two("step s", lambda t: [t["step"]])
two("axis theta (deg)", lambda t: [t["theta_deg"]])
for X_ in ("PH", "PL", "NH", "NL"):
    two("held output of %s (re, im)" % X_, lambda t: t["a"][X_])
two("(a) largest \\|y_N + y_P\\|, H; L (steps)", lambda t: [t["mirror"]["H"], t["mirror"]["L"]])
two("(b) histories, bursts on or off: along, across (steps)", lambda t: [t["histories"]["on_off"]["largest_along"], t["histories"]["on_off"]["largest_across"]])
two("(b) histories, sign: along, across", lambda t: [t["histories"]["sign"]["largest_along"], t["histories"]["sign"]["largest_across"]])
two("(c) first slot after a change of weight, g = +1: along, across", lambda t: [t["weight_change"]["g_plus"]["largest_along"], t["weight_change"]["g_plus"]["largest_across"]])
two("(c) the same, g = -1", lambda t: [t["weight_change"]["g_minus"]["largest_along"], t["weight_change"]["g_minus"]["largest_across"]])
two("(d) sizes that change in every slot: largest difference (steps), planned row; 4 rows",
    lambda t: [max(t["clock_sizes"]["changing_rows"][0]["largest_along"], t["clock_sizes"]["changing_rows"][0]["largest_across"]), max(t["clock_sizes"]["changing_largest_difference"], t["clock_sizes"]["changing_largest_difference_across"])])
for i, lv in enumerate(("+0.20", "+0.60", "+1.00")):
    two("(e) weight on the inner gate alone, outer gates at %s: step / s, angle to theta (deg)" % lv, lambda t: [t["inner_only"][i]["step_fraction"], t["inner_only"][i]["angle_deg"]])
two("rows, lost", lambda t: [t["arm_rows"], t["rows_lost"]])
for r in TB["T0"][1][1:]:
    i = round(float(r[0]) / 0.05)
    check("T0 clock sizes", r[0], " ".join(r[1:]), [A["clock_sizes"]["u"][i], A["clock_sizes"]["w"][i], B["clock_sizes"]["u"][i], B["clock_sizes"]["w"][i]])
# ---- Sets: axis
for r in TB["Sets: axis"][0][1:]:
    s = S[r[0]]
    check("Sets: axis", r[0], r[2], [s["step"]])
    check("Sets: axis", r[0], r[3], [s["theta_deg"]])
    check("Sets: axis", r[0], r[4], s["zeros"]["H"] + s["zeros"]["L"])
    if r[5] != "-":
        check("Sets: axis", r[0], r[5], [s["largest_y_at_g_0"]])
    check("Sets: axis", r[0], r[6], [s["arm_rows"], s["rows_lost"]])
    check("Sets: axis", r[0], r[7], [s["seconds_per_arm_row"]])
    check("Sets: axis", r[0], r[8], [s["speed_noise_free"], s["density_min_noise_free"]])
# ---- Sets: counts
cur = None
for r in TB["Sets: counts"][0][1:]:
    if r[0]:
        cur = (r[0], int(r[1]))
        s, e = S[cur[0]], per(S[cur[0]], cur[1])
        par = cur[0][:4] in ("R-SG", "S-SG", "B2-S")
        if e["spread"] is not None:
            check("Sets: counts", cur + ("spread",), r[2], [e["spread"], e["tuning_reads"]])
            check("Sets: counts", cur + ("F",), r[3], [e["F_plain"]])
            if par:
                check("Sets: counts", cur + ("F parity",), r[4], [e["F_parity"]])
            f = e["noise_free"]
            check("Sets: counts", cur + ("noise-free",), r[5], [f["wrong_plain"]] + ([f["wrong_parity"]] if par else []) + [f["reads"], f["largest_abs_v_minus_c"]])
        if e["spread"] is not None:
            res["Sets: counts"][0] += 1
            if ("yes" in r[14]) != bool(e["works"]):
                bad.append(("Sets: counts", cur, "works", r[14], e["works"]))
    ns = int(r[6])
    o = test(S[cur[0]], cur[1], ns)
    check("Sets: counts", cur + (ns, "plain"), r[7], [o["wrong_plain"]])
    if par:
        check("Sets: counts", cur + (ns, "parity"), r[8], [o["wrong_parity"]])
    check("Sets: counts", cur + (ns, "reads"), r[9], [o["reads"], o["groups"]])
    check("Sets: counts", cur + (ns, "mean"), r[10], [o["mean_v_minus_c"]])
    check("Sets: counts", cur + (ns, "rms"), r[11], [o["rms_v_minus_c"]])
    check("Sets: counts", cur + (ns, "largest"), r[12 - 0], [o["largest_abs_v_minus_c"]] if len(r) > 14 else [o["largest_abs_v_minus_c"]])
# the last columns shift by one: lowest right and works
for r in TB["Sets: counts"][0][1:]:
    if r[0]:
        cur = (r[0], int(r[1]))
        par = cur[0][:4] in ("R-SG", "S-SG", "B2-S")
    o = test(S[cur[0]], cur[1], int(r[6]))
    check("Sets: counts", cur + (int(r[6]), "lowest right"), r[13], [o["lowest_right_plain"]] + ([o["lowest_right_parity"]] if par else []))
# ---- where a row fails
for r in TB["Where a row fails: the smallest K with a wrong read in the test rows (wrong of reads)"][0][1:]:
    n = r[0].split()[0]
    s = S.get(n) or UC[n]
    for c, ns, key in ((r[1], 1, "wrong_plain"), (r[2], 2, "wrong_plain"), (r[3], 1, "wrong_parity"), (r[4], 2, "wrong_parity")):
        L = [(e["K"], o) for e in s["per_K"] for o in e["tests"] if o["noise_scale"] == ns and key in o and not (key == "wrong_parity" and n[:4] in ("R-OO", "B2-O"))]
        if not L:
            check("Where a row fails", (n, ns, key), c, [])
            continue
        w = [(K, o) for K, o in L if o[key]]
        want = [q for K, o in w for q in (K, o[key], o["reads"])] if w else [L[-1][0], 0, L[-1][1]["reads"]]
        check("Where a row fails", (n, ns, key), c, want)
# ---- room and Gaussian estimate
g = lambda F: math.erfc(F / math.sqrt(2))
for r in TB["Sets: room and Gaussian estimate of the error rate"][0][1:]:
    n, K = r[0], int(r[1])
    par = n[:4] in ("R-SG", "S-SG", "B2-S")
    for c, ns in ((r[2], 1), (r[3], 2)):
        if c == "-":
            continue
        o = test(S[n], K, ns)
        want = [o["reads"]]
        for half in (0.5, 1.0) if par else (0.5,):
            F = half / o["rms_v_minus_c"]
            want += [F, 1e-27 if g(F) < 1e-27 else g(F)]
        check("Room and Gaussian estimate", (n, K, ns), c, want)
# ---- speed and density
for r in TB["Sets: speed and density with noise"][0][1:]:
    for c, ns in ((r[1], 1), (r[2], 2)):
        if c != "-":
            o = test(S[r[0]], 1, ns)
            check("Speed and density", (r[0], ns), c, [o["speed_with_noise"], o["density_min_with_noise"]])
# ---- B2 without the table
for r in TB["B2: what the same rows would give without the table (g = |d|/3; arithmetic, no run)"][0][1:]:
    s, K = S[r[0]], int(r[2])
    f = [x for x in s["without_table"]["test_n1"] if x["K"] == K][0]
    check("B2 without table", (r[0], K), r[1], [s["g_1"], s["g_2"]])
    check("B2 without table", (r[0], K), r[3], [f["reads"]])
    check("B2 without table", (r[0], K), r[4], [f["largest_error_thirds"], f["rms_error_thirds"]])
    check("B2 without table", (r[0], K), r[5], [f.get("wrong_parity_noise_free", f["wrong_plain_noise_free"])])
# ---- A8
for r in TB["A8: one slot per activation, read without rounding (e = v - sum of t x, in steps)"][0][1:]:
    f = per(S[r[0]], int(r[2]))
    check("A8", (r[0], r[2]), " ; ".join(r[3:]), [f["reads"], f["rms_e_noise_free"], f["rms_e_with_noise"], f["mean_e_with_noise"], f["rms_sum"], f["ratio_dB_noise_free"], f["ratio_dB_with_noise"]])
# ---- U
C = {(c["friction_ps"], round(c["eps_P"], 2), round(c["eps_N"], 2), c["trit"], c["g"]): c for c in M["U"]["cells"]}
TT = {(c["friction_ps"], c["kind"], c["level_set"], round(c["eps"], 2), c["g"]): c for c in M["U"]["table"]}
for r in TB["U: held arms with a length error (2.3 a), slot factor +1"][0][1:]:
    fr, L = float(r[0]), r[1]
    for c, e in zip(r[2:6], (-0.02, -0.01, 0.01, 0.02)):
        z = C[fr, e, 0.0, "0 zero-high" if L == "H" else "0 zero-low", 1]
        check("U held arms", (fr, L, e), c, [z["v"], z["w"]])
    ex = [f for e in (-0.02, 0.02) for f in (max(TT[fr, k, L, e, g_]["speed"] for k in "PN" for g_ in (1, -1)), min(TT[fr, k, L, e, g_]["density_min"] for k in "PN" for g_ in (1, -1)))]
    check("U held arms", (fr, L, "speed"), r[6], ex)
TR = {(t["friction_ps"], round(t["eps_P"], 2), t["zero"]): t for t in M["U"]["trim"]}
for r in TB["U: trim of the inner S gate of arm P (2.3 b), arm N nominal"][0][1:]:
    k = (float(r[0]), float(r[1]), r[2])
    t = TR[k]
    check("U trim", k, r[3], [t["v_untrimmed"], t["w_untrimmed"]])
    if t["d"] is None:
        res["U trim"][0] += 1
        if "none within" not in r[4]:
            bad.append(("U trim", k, r[4], None))
        continue
    check("U trim", k, r[4], [t["d"]])
    check("U trim", k, r[5], [t["w_left"]])
    check("U trim", k, r[6], [t["speed"], t["density_min"]])
    p, m = C[k[0], k[1], 0.0, "+1", 1]["v"], C[k[0], k[1], 0.0, "-1", 1]["v"]
    check("U trim", k, r[7], [t["v_plus_cell"], t["v_minus_cell"], p, m])
for r in TB["U: counted rows (2.3 c), no trim, noise scale 1"][0][1:]:
    n, K = r[0].split()[0], int(r[1])
    e = per(UC[n], K)
    o, f = e["tests"][0], e["noise_free"]
    q = [x for x in DU[n]["from_the_table_with_random_draws"] if x["K"] == K][0]
    check("U counted", (n, K), " ; ".join(r[2:9]).replace(" yes", ""), [o["reads"], o["wrong_plain"], o["wrong_parity"], o["rms_v_minus_c"], o["largest_abs_v_minus_c"], f["wrong_plain"], f["wrong_parity"], f["rms_v_minus_c"], f["mean_v_minus_c"], o["rms_v_minus_v_of_the_table"]])
    check("U counted", (n, K), r[9], [o["reads"] / 16])
    p = q["wrong_parity_with_noise"]
    check("U counted", (n, K, "random"), r[10], [q["rms_noise_free"], q["rms_with_noise"], q["wrong_plain_with_noise"]] + ([0, q["reads"]] if p == 0 else [p]))
# ---- additions
for r, x in zip(TB["Addition: how large a row may be (Gaussian estimate, no count; `extra8.json`)"][0][1:], X["largest_row"]["sets"]):
    check("Largest row", r[0], r[1], [x["cell"]])
    check("Largest row", r[0], r[2], list(x["plain"].values()))
    if x["parity"]:
        check("Largest row", r[0], r[3], list(x["parity"].values()))
for r, x in zip(TB["Addition: rms of v - c of the test rows over the root of K (steps; `extra8.json`)"][0][1:], X["pooled"]):
    check("Rms over root K", r[0], " ; ".join(r[1:]), [x["noise_scale"], x["groups"], x["over_root_K"]["1"], 100 * x["chance"]] + [x["over_root_K"][str(K)] for K in (2, 4, 8, 16, 32, 64)])
for r, x in zip(TB["Addition: reads of 128 cells (one weight group of the language model; groups 8m-7 to 8m joined; not in the plan)"][0][1:], X["k128"]):
    par = x["wrong_parity"] is not None
    check("Rows of 128", (r[0], r[1]), " ; ".join(r[1:]), [x["noise_scale"], x["reads"], x["wrong_plain"]] + ([x["wrong_parity"]] if par else []) + [x["rms_v_minus_c"], x["largest_abs_v_minus_c"], x["F_plain_from_rms"]] + ([x["F_parity_from_rms"]] if par else []))
for r, x in zip(TB["Addition: how Gaussian the test rows are far out (R and S sets, both noise scales; `extra8.json`)"][0][1:], X["tails"]):
    check("Tails", r[0], " ; ".join(r), [x["K"], x["reads"]] + [q for b in x["beyond"] for q in (b["found"], b["gaussian"])])
for r, x in zip(TB["Addition: unequal arms as an error of the weight (arithmetic from the table of held arms; `extra8.json`)"][0][1:], X["weight_error"]):
    for c, t in zip(r[1:5], ("+1", "-1", "0 zero-high", "0 zero-low")):
        v = x["states"][t]
        check("Error of the weight", (r[0], t), c, [v["mean"], v["rms"], v["largest"]])
    check("Error of the weight", r[0], r[5], [x["all_cells_rms"]])
rr = TB["Addition: the three read ends (test rows, scale 1; each end with its own axis and step)"][0][1:]
for r, (x, q) in zip(rr, [(x, q) for x in X["read_ends"] for q in x["ends"]]):
    a, b = q["per_K"]
    check("Read ends", (r[0], r[1]), " ; ".join(r[1:]), [q["read_end"], q["step"], q["theta_deg"], a["F_plain_from_rms"], b["F_plain_from_rms"], a["wrong_plain"], b["wrong_plain"], a["test_reads"], b["test_reads"]])
for r in TB["Addition: the noise of single arms and cells (tuning rows, scale 1, in steps, along the axis; `noise8.json`)"][0][1:]:
    x = NZ[r[0]]
    q = lambda k1, k2, f: math.sqrt((x["arm"][k1][f] ** 2 * x["arm"][k1]["reads"] + x["arm"][k2][f] ** 2 * x["arm"][k2]["reads"]) / (x["arm"][k1]["reads"] + x["arm"][k2]["reads"])) if k1 in x["arm"] else None
    for c, L in ((r[1], "H"), (r[2], "L")):
        w = [q("P%s burst" % L, "N%s burst" % L, "along"), q("P%s no burst" % L, "N%s no burst" % L, "along")]
        check("Noise of single arms", (r[0], L), c, [v for v in w if v is not None])
    check("Noise of single arms", (r[0], "linear"), r[3], [x["linear_noise_at_rest"]["H"], x["linear_noise_at_rest"]["L"]])
    for c, t in ((r[4], "weight +-1"), (r[5], "weight 0")):
        check("Noise of single arms", (r[0], t), c, [x["cell"][k]["along"] for k in (t + ", burst", t + ", no burst") if k in x["cell"]])
    check("Noise of single arms", (r[0], "corr"), r[6], [x["neighbouring_slots"], x["arms_of_a_cell"]])
    h = x["shape"]["test_n1"]
    check("Noise of single arms", (r[0], "shape"), r[7], [h["skewness"], h["excess_kurtosis"]] + h["chance"])
    h2 = x["shape"]["test_n2"]
    check("Noise of single arms", (r[0], "gain"), r[8], [100 * h["gain_less_1"], 100 * h2["gain_less_1"], 100 * h["chance_of_the_gain"], 100 * h2["chance_of_the_gain"]])
print("tables of REPORT.md: %d headings with tables" % len(TB))
tot = 0
for k, (n, b) in res.items():
    tot += n
    print("  %-30s %4d printed numbers checked, %d wrong" % (k, n, b))
print("total %d, wrong %d" % (tot, len(bad)))
for b in bad[:60]:
    print("   ", b)
json.dump(dict(what="printed numbers of the driver's REPORT.md against the recount", time=time.strftime("%Y-%m-%d %H:%M:%S"), report_written=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(os.path.join(FIRST, "REPORT.md")))),
               tables={k: dict(checked=n, wrong=b) for k, (n, b) in res.items()}, wrong=[[str(q) for q in b] for b in bad], headings=list(TB)), open(os.path.join(HERE, "check_report8.json"), "w", encoding="utf-8"), indent=1)
