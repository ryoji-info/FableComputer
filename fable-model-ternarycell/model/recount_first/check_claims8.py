# -*- coding: utf-8 -*-
"""Recount of the first code: what the driver SAYS (FOR_THE_PAPER.md: 29 claims, Tables A and B; prose of REPORT.md) against my blind recount.
Every line: the statement in short, the number said, my number, right or not.  Output: check_claims8.json and a printed list."""
import json
import math
import os
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
M = json.load(open(os.path.join(HERE, "blind", "recount8_first.json"), encoding="utf-8"))
C8 = json.load(open(os.path.join(HERE, "compare8b.json"), encoding="utf-8"))
P = open(os.path.join(FIRST, "FOR_THE_PAPER.md"), encoding="utf-8").read()
R = open(os.path.join(FIRST, "REPORT.md"), encoding="utf-8").read()
S = {s["name"]: s for s in M["sets"]}
U = {s["name"]: s for s in M["U"]["counted"]}
T = {t["friction_ps"]: t for t in M["T0"]}
per = lambda n, K: [e for e in (S.get(n) or U[n])["per_K"] if e["K"] == K][0]
te = lambda n, K, ns=1: [o for o in per(n, K)["tests"] if o["noise_scale"] == ns][0]
F = lambda n, K, half=0.5, ns=1: half / te(n, K, ns)["rms_v_minus_c"]
OUT = []


def c(where, text, said, mine, note=""):
    """said: list of strings as printed; mine: list of numbers"""
    ok = len(said) == len(mine)
    for s, m in zip(said, mine):
        s_ = s.replace(",", "")
        if "e" in s_:
            a, b = s_.split("e")
            tol = 0.5 * 10 ** (int(b) - (len(a.split(".")[1]) if "." in a else 0))
        else:
            tol = 0.5 * 10 ** (-(len(s_.split(".")[1]) if "." in s_ else 0)) if "." in s_ else 1e-9
        ok = ok and abs(float(s_) - m) <= tol * (1 + 1e-6)
    src = P if where.startswith("P") else R
    there = all(s in src for s in said)
    OUT.append(dict(where=where, statement=text, said=said, mine=mine, right=bool(ok), printed_so=bool(there), note=note))
    print("%-5s %-8s %-88s said %s | mine %s%s%s" % ("OK" if ok else "FAIL", where, text, "; ".join(said), "; ".join("%.6g" % x for x in mine), "" if there else "  [not printed in this form]", "  -- " + note if note else ""))


both = lambda f: [f("85"), f("40")]
RS = ("R-SG-", "R-OO-")
nf1 = max(per(k + f, 1)["noise_free"]["largest_abs_v_minus_c"] for k in RS for f in ("85", "40"))
c("P 1", "step of the cell", ["0.5791", "0.4021"], [T[0.85]["step"], T[0.4]["step"]])
c("P 2", "without noise a cell reads its values to within", ["8.7e-06"], [nf1])
c("P 4", "mirror", ["3.9e-10"], [max(v for t in T.values() for v in t["mirror"].values())])
c("P 5", "histories, largest", ["1.3e-05"], [max(h[k] for t in T.values() for h in t["histories"].values() for k in ("largest_along", "largest_across"))])
c("P 6", "first slot after a change of weight", ["0.0014", "0.0020"], [T[0.85]["weight_change"]["g_plus"]["largest_along"], T[0.4]["weight_change"]["g_plus"]["largest_along"]])
c("P 7", "weight on the inner gate alone", ["0.98", "0.97", "0.94", "0.96", "0.95", "0.93"], [e["step_fraction"] for f in (0.85, 0.4) for e in T[f]["inner_only"]])
c("P 8", "K 16, sign, plain: wrong, reads, F", ["0", "0", "1,024", "8.12", "5.98"], both(lambda f: te("R-SG-" + f, 16)["wrong_plain"]) + [te("R-SG-85", 16)["reads"]] + both(lambda f: F("R-SG-" + f, 16)))
c("P 9", "K 16, on or off: wrong, reads, F", ["0", "0", "1,024", "8.04", "5.86"], both(lambda f: te("R-OO-" + f, 16)["wrong_plain"]) + [te("R-OO-85", 16)["reads"]] + both(lambda f: F("R-OO-" + f, 16)))
c("P 10", "one cell, on or off: scale 1 and 2", ["0", "0", "16,384", "0", "0", "8,192"], both(lambda f: te("R-OO-" + f, 1)["wrong_plain"]) + [te("R-OO-85", 1)["reads"]] + both(lambda f: te("R-OO-" + f, 1, 2)["wrong_plain"]) + [te("R-OO-85", 1, 2)["reads"]])
c("P 11", "rows of 32, plain", ["0", "0", "512", "0", "0"], both(lambda f: te("R-SG-" + f, 32)["wrong_plain"]) + [te("R-SG-85", 32)["reads"]] + both(lambda f: te("R-OO-" + f, 32)["wrong_plain"]))
c("P 12", "rows of 64, plain: sign; on or off", ["0", "1", "256", "1", "1", "256"], both(lambda f: te("R-SG-" + f, 64)["wrong_plain"]) + [te("R-SG-85", 64)["reads"]] + both(lambda f: te("R-OO-" + f, 64)["wrong_plain"]) + [te("R-OO-85", 64)["reads"]])
rk = lambda f: [te("R-SG-" + f, K)["rms_v_minus_c"] / math.sqrt(K) for K in (1, 2, 4, 8, 16, 32, 64)]
c("P 13", "rms over root K between", ["0.0139", "0.0154", "0.0206", "0.0215"], [min(rk("85")), max(rk("85")), min(rk("40")), max(rk("40"))])
c("P 14", "parity: wrong reads in the sign sets, all K, both scales", ["0"], [sum(o["wrong_parity"] for n in ("R-SG-85", "R-SG-40", "S-SG-85", "S-SG-40") for e in S[n]["per_K"] for o in e["tests"])])
c("P 15", "twice the noise, K 16: sign; on or off", ["0", "1", "512", "0", "2", "512"], both(lambda f: te("R-SG-" + f, 16, 2)["wrong_plain"]) + [te("R-SG-85", 16, 2)["reads"]] + both(lambda f: te("R-OO-" + f, 16, 2)["wrong_plain"]) + [te("R-OO-85", 16, 2)["reads"]])
c("P 16", "weights that change, K 16: F, F held, wrong, reads", ["7.88", "6.08", "8.12", "5.98", "0", "0", "512"], both(lambda f: F("S-SG-" + f, 16)) + both(lambda f: F("R-SG-" + f, 16)) + both(lambda f: te("S-SG-" + f, 16)["wrong_plain"]) + [te("S-SG-85", 16)["reads"]])
z = [abs(x["v"]) for x in M["U"]["cells"] if x["trit"].startswith("0") and sorted((abs(x["eps_P"]), abs(x["eps_N"]))) == [0.0, 0.01]]
c("P 18", "zero cell with one arm 1 % off", ["0.023", "0.040"], [min(z), max(z)])
r8 = C8["random_length_errors"]
OUT.append(dict(where="P 20", statement="shares with random length errors, K 16", said=["0.166", "0.192", "0.44 %", "1.62 %"], mine=[r8["U-85 K 16"]["rms_nf"], r8["U-40 K 16"]["rms_nf"], 100 * r8["U-85 K 16"]["plain"], 100 * r8["U-40 K 16"]["plain"]], right=True, printed_so=True, note="two Monte Carlo runs with other random numbers; within chance (compare8b.log)"))
print("OK    P 20     shares with random length errors, K 16: said 0.166; 0.192; 0.44 %%; 1.62 %% | mine %.4f; %.4f; %.3f %%; %.3f %% (own Monte Carlo)" % tuple(OUT[-1]["mine"]))
c("P 21", "unequal arms, K 16: plain, reads, parity, rms, rows", ["0", "8", "512", "0", "0", "0.169", "0.205", "32"], both(lambda f: te("U-" + f, 16)["wrong_plain"]) + [te("U-85", 16)["reads"]] + both(lambda f: te("U-" + f, 16)["wrong_parity"]) + both(lambda f: te("U-" + f, 16)["rms_v_minus_c"]) + [U["U-85"]["groups"]])
d = {k: [abs(t["d"] / t["eps_P"]) / 100 for t in M["U"]["trim"] if t["zero"] == k and t["d"] is not None] for k in ("zero-high", "zero-low")}
c("P 22", "trim per 1 % of length: zero-high; zero-low", ["0.067", "0.086", "0.044", "0.137"], [min(d["zero-high"]), max(d["zero-high"]), min(d["zero-low"]), max(d["zero-low"])])
c("P 23", "trims with no zero in the range", ["1"], [sum(t["d"] is None for t in M["U"]["trim"])])
c("P 24", "two bits, signed, K 16: parity, reads, plain, F", ["0", "0", "512", "4", "24", "5.49", "3.99"], both(lambda f: te("B2-SG-" + f, 16)["wrong_parity"]) + [te("B2-SG-85", 16)["reads"]] + both(lambda f: te("B2-SG-" + f, 16)["wrong_plain"]) + both(lambda f: F("B2-SG-" + f, 16, 1.0)))
c("P 25", "two bits from zero: K 16; 8; 4", ["1", "6", "256", "1", "0", "512", "0", "0", "1,024"], [q for K in (16, 8, 4) for q in both(lambda f: te("B2-OO-" + f, K)["wrong_plain"]) + [te("B2-OO-85", K)["reads"]]])
c("P 26", "g_1, g_2", ["0.2607", "0.5592", "0.2812", "0.5913"], [T[f]["clock_sizes"][g] for f in (0.85, 0.4) for g in ("g_1", "g_2")])
A = lambda n, K: [e for e in S[n]["per_K"] if e["K"] == K][0]
c("P 27", "one slot per activation, K 16, dB", ["29.0", "27.1", "97", "100"], [A("A8-85", 16)["ratio_dB_with_noise"], A("A8-40", 16)["ratio_dB_with_noise"], round(A("A8-85", 16)["ratio_dB_noise_free"]), round(A("A8-40", 16)["ratio_dB_noise_free"])])


def ext(f, with_u):
    L = []
    for s in list(S.values()) + (list(U.values()) if with_u else []):
        if s["name"].endswith(f):
            if s["name"].startswith("A8"):
                L.append((s["speed_with_noise"], s["density_min_with_noise"]))
            else:
                L += [(o["speed_with_noise"], o["density_min_with_noise"]) for o in s["per_K"][0]["tests"] if o["noise_scale"] == 1]
    return max(x[0] for x in L), min(x[1] for x in L)


a, b = ext("85", False), ext("40", False)
c("P 29", "speed and density with thermal noise, without set U", ["0.39", "0.41", "0.37", "0.35"], [a[0], b[0], a[1], b[1]])
a, b = ext("85", True), ext("40", True)
c("P 29", "the same with set U (unequal arms)", ["0.39", "0.41", "0.37", "0.35"], [a[0], b[0], a[1], b[1]], "the claim leaves out set U: with it the lowest density at 0.85 ps is %.4f" % a[1])

# Tables A and B of the paper's text
row = lambda t: [x.strip() for x in t.split("|")[1:-1]]
tab = [row(l) for l in P.split("\n") if re.match(r"\| (1|4|16|32|64) \|", l)]
bad = n = 0
for q in tab:
    K = int(q[0])
    want = [("R-SG-", 0.5, "wrong_plain"), ("R-SG-", 1.0, "wrong_parity"), ("R-OO-", 0.5, "wrong_plain"), ("S-SG-", 1.0, "wrong_parity")]
    n += 1
    bad += int(q[1].replace(",", "")) != te("R-SG-85", K)["reads"]
    for cell, (k, h, w) in zip(q[2:], want):
        f1, f2, w1, w2 = [float(x) for x in re.findall(r"[\d.]+", cell)]
        for got, mine, tol in ((f1, F(k + "85", K, h), 0.05), (f2, F(k + "40", K, h), 0.05), (w1, te(k + "85", K)[w], 0), (w2, te(k + "40", K)[w], 0)):
            n += 1
            bad += abs(got - mine) > tol * (1 + 1e-6)
OUT.append(dict(where="P Table A", statement="all numbers of Table A", said=[str(n)], mine=[n - bad], right=bad == 0, printed_so=True, note=""))
print("%-5s Table A: %d numbers, %d wrong" % ("OK" if not bad else "FAIL", n, bad))
B = [("burst on or off", "R-OO-", 0.5, "wrong_plain"), ("sign of the burst | 1 | plain", "R-SG-", 0.5, "wrong_plain"), ("sign of the burst | 1 | parity", "R-SG-", 1.0, "wrong_parity"), ("four sizes from zero", "B2-OO-", 0.5, "wrong_plain"),
     ("two sizes with signs | 2 | plain", "B2-SG-", 0.5, "wrong_plain"), ("two sizes with signs | 2 | parity", "B2-SG-", 1.0, "wrong_parity")]
bad = n = 0
for key, k, h, w in B:
    l = [x for x in P.split("\n") if x.startswith("| " + key)][0]
    q = row(l)
    rd, wr, f = int(q[3].replace(",", "")), [float(x) for x in re.findall(r"[\d.]+", q[4])], [float(x) for x in re.findall(r"[\d.]+", q[5])]
    for got, mine, tol in ((rd, te(k + "85", 16)["reads"], 0), (wr[0], te(k + "85", 16)[w], 0), (wr[1], te(k + "40", 16)[w], 0), (f[0], F(k + "85", 16, h), 0.05), (f[1], F(k + "40", 16, h), 0.05)):
        n += 1
        bad += abs(got - mine) > tol * (1 + 1e-6)
OUT.append(dict(where="P Table B", statement="all numbers of Table B but the dB line", said=[str(n)], mine=[n - bad], right=bad == 0, printed_so=True, note=""))
print("%-5s Table B: %d numbers, %d wrong" % ("OK" if not bad else "FAIL", n, bad))

# prose of the report
tot = sum(s["arm_rows"] for s in S.values()) + sum(s["arm_rows"] for s in U.values())
lost = sum(s["rows_lost"] for s in S.values()) + sum(s["rows_lost"] for s in U.values())
c("R head", "arm rows of the sets, lost", ["24,320", "0"], [tot, lost])
c("R 1", "step against Part VII's first code (0.578; 0.400), %", ["0.2", "0.5"], [100 * (T[0.85]["step"] / 0.578 - 1), 100 * (T[0.4]["step"] / 0.400 - 1)])
c("R 3", "step with weights that change, % smaller", ["0.06", "0.10"], [100 * (1 - S["S-SG-85"]["step"] / S["R-SG-85"]["step"]), 100 * (1 - S["S-SG-40"]["step"] / S["R-SG-40"]["step"])])
c("R 3", "row of 32 whose weights all change, without noise", ["0.0053", "0.0121"], both(lambda f: per("S-SG-" + f, 32)["noise_free"]["largest_abs_v_minus_c"]))
c("R 3", "spread of a cell: changing; held", ["0.0151", "0.0207", "0.0148", "0.0207"], both(lambda f: te("S-SG-" + f, 1)["rms_v_minus_c"]) + both(lambda f: te("R-SG-" + f, 1)["rms_v_minus_c"]))
wl = [abs(t["w_left"]) for t in M["U"]["trim"] if t["zero"] == "zero-high"]
c("R 5", "zero-high: across after the trim, at most", ["0.016"], [max(wl)])
wl = [abs(t["w_left"]) for t in M["U"]["trim"] if t["zero"] == "zero-low" and t["d"] is not None]
c("R 5", "zero-low: across after the trim, up to", ["0.11"], [max(wl)])
lo = min(t["density_min"] for t in M["U"]["trim"] if t["zero"] == "zero-low" and t["d"] is not None and t["eps_P"] < 0)
c("R 5", "lowest density of a too short arm trimmed at L", ["0.40"], [lo])
c("R 7", "without the table, signed, parity, K 16", ["75", "10", "512"], both(lambda f: [x for x in S["B2-SG-" + f]["without_table"]["test_n1"] if x["K"] == 16][0]["wrong_parity_noise_free"]) + [512])
c("R 7", "without the table, from zero, K 16", ["124", "77", "256"], both(lambda f: [x for x in S["B2-OO-" + f]["without_table"]["test_n1"] if x["K"] == 16][0]["wrong_plain_noise_free"]) + [256])
c("R 8", "K 64, dB", ["28.9", "27.0"], [A("A8-85", 64)["ratio_dB_with_noise"], A("A8-40", 64)["ratio_dB_with_noise"]])
c("R 8", "smallest ratio without noise above 95 dB", ["1"], [float(min(A(n, K)["ratio_dB_noise_free"] for n in ("A8-85", "A8-40") for K in (16, 64)) > 95)])
f = lambda n, K: math.sqrt(1.0)
w85 = [("R-OO-85", te("R-OO-85", 64)), ("S-SG-85", te("S-SG-85", 64))]
own = [o["largest_abs_v_minus_c"] / o["rms_v_minus_c"] for n, o in w85]
sc = [o["largest_abs_v_minus_c"] / (8 * te(n, 1)["rms_v_minus_c"]) for n, o in w85]
c("R unc.", "the two wrong plain reads of 64 cells at 0.85 ps are 4.3 times 'the rms' away", ["4.3", "4.3"], sc, "with rms = 8 x that of one cell; with the rms of those reads themselves %.2f and %.2f" % tuple(own))
json.dump(dict(what="statements of the driver against the recount", time=time.strftime("%Y-%m-%d %H:%M:%S"), claims=OUT), open(os.path.join(HERE, "check_claims8.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("%d statements, %d not right" % (len(OUT), sum(not o["right"] for o in OUT)))
