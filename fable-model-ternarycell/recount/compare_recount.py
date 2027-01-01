# -*- coding: utf-8 -*-
"""compare_recount.py -- sets the result of recount.py (recount.json) beside
  (a) the result files that the two codes wrote themselves:   model/first/result8_first.json, model/second/result8_second.json
  (b) the two blind recounts:                                 model/recount_first/recount8_first.json, model/recount_second/recount8_second.json
  (c) the paper as printed (paper_values.json, written from the manuscript): Tables 7, 8, 9 and B1 to B9 cell by cell, and the sentences below that hold a count or a value of the two codes.

    python recount/compare_recount.py          (after recount.py; numpy is not needed; about 2 s)

Every whole number must be equal; a decimal number of a result file may differ by 1e-6 of a step (or 1e-6 of its size, or 1e-6 dB), and the largest difference is printed; a number of the paper must be the number of the recount, rounded as the
paper prints it.  The return code is 1 if anything differs.
"""
import gzip
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.normpath(os.path.join(HERE, "..", "model"))
CODES = ("first", "second")
FT = ("85", "40")


def load(p):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else json.load(gzip.open(p + ".gz", "rt", encoding="utf-8"))


# ------------------------------------------------------------------------------------------------ (a), (b)
class Sums:
    def __init__(self):
        self.whole = self.decimal = 0
        self.largest = {}
        self.bad = []

    def one(self, kind, where, mine, theirs):
        if theirs is None or mine is None:
            if (theirs is None) != (mine is None):
                self.bad.append((where, mine, theirs))
            return
        if isinstance(theirs, bool) or isinstance(theirs, int):
            self.whole += 1
            if int(mine) != theirs:
                self.bad.append((where, mine, theirs))
            return
        self.decimal += 1
        d = abs(mine - theirs)
        self.largest[kind] = max(self.largest.get(kind, 0.0), d)
        if d > 1e-6 * max(1.0, abs(theirs)):
            self.bad.append((where, mine, theirs))


def beside(R, code, D, S):
    """every count and size that the file D of one code (its own or its recount's) shares with the recount"""
    pick = lambda d, *names: next((d[n] for n in names if n in d), None)
    for x in D["sets"]:
        name = x["name"]
        m = R[name][code]
        if name.startswith("A8"):
            for k in x["per_K"]:
                if str(k["K"]) in m:
                    q = m[str(k["K"])]
                    S.one("reads", name, q["reads"], k["reads"])
                    S.one("error of a read, steps", name, q["error_with_noise"], k["rms_e_with_noise"])
                    S.one("ratio, dB", name, q["ratio_with_noise"], k["ratio_dB_with_noise"])
                    S.one("ratio without noise, dB", name, q["ratio_without_noise"], k["ratio_dB_noise_free"])
            continue
        S.one("step", name, m["step"], x["step"])
        S.one("angle, degrees", name, m["axis_deg"], x["theta_deg"])
        for k in x["per_K"]:
            if k.get("spread") is not None and str(k["K"]) in m.get("tune1", {}):
                q = m["tune1"][str(k["K"])]
                S.one("reads", name + ", tuning rows", q["reads"], k["tuning_reads"])
                S.one("noise of the tuning rows", name, q["spread_of_the_noise"], k["spread"])
            for t in k["tests"]:
                q = m["test%d" % t["noise_scale"]].get(str(k["K"]))
                if q is None:
                    continue
                w = "%s, %d cells, noise x%d" % (name, k["K"], t["noise_scale"])
                S.one("reads", w, q["reads"], t["reads"])
                S.one("wrong", w, q["wrong_nearest"], t["wrong_plain"])
                if q["wrong_parity"] is not None:
                    S.one("wrong", w, q["wrong_parity"], t["wrong_parity"])
                S.one("spread", w, q["spread"], t["rms_v_minus_c"])
                S.one("largest distance from the count", w, q["largest"], t["largest_abs_v_minus_c"])
                a = pick(t, "rms_across", "rms_w")
                if a is not None:
                    S.one("spread across the axis", w, q["across"], a)
            if k.get("noise_free") and str(k["K"]) in m.get("tune0", {}):
                q, t = m["tune0"][str(k["K"])], k["noise_free"]
                S.one("largest distance from the count, no noise", name, q["largest"], t["largest_abs_v_minus_c"])
                S.one("wrong", name, q["wrong_nearest"], t["wrong_plain"])
    for x in D["U"]["counted"]:
        m = R[x["name"]][code]
        for k in x["per_K"]:
            q = m.get(str(k["K"]))
            if q is None or not k["tests"]:
                continue
            for a, t in ((q, k["tests"][0]), (q["without_noise"], k["noise_free"])):
                w = "%s, %d cells" % (x["name"], k["K"])
                S.one("reads", w, a["reads"], t["reads"])
                S.one("wrong", w, a["wrong_nearest"], t["wrong_plain"])
                S.one("wrong", w, a["wrong_parity"], t["wrong_parity"])
                S.one("error of unequal arms, steps", w, a["spread"], t["rms_v_minus_c"])
    for x in D["U"]["trim"]:
        k = "%02d %+d %s" % (round(100 * x["friction_ps"]), round(100 * x["eps_P"]), {"zero-high": "H", "zero-low": "L"}[x["zero"]])
        q = R["trim"][k][code]
        if x["d"] is None or q is None:
            S.one("shift", "trim " + k, None if q is None else q["shift"], x["d"])
            continue
        S.one("shift of the trim", "trim " + k, q["shift"], x["d"])
        S.one("read left across, steps", "trim " + k, q["across"], x["w_left"])
        S.one("speed", "trim " + k, q["speed"], x["speed"])
        S.one("density", "trim " + k, q["density"], x["density_min"])
    for x in D["T0"]:
        ft = "%02d" % round(100 * x["friction_ps"])
        q = R["cell"][code + " " + ft]
        S.one("step", "held arms", q["step"], x["step"])
        for i, g in enumerate(x["clock_sizes"]["g"]):
            S.one("clock size, along", "sizes " + ft, q["along"][i], x["clock_sizes"]["u"][i])
            S.one("clock size, across", "sizes " + ft, q["across"][i], x["clock_sizes"]["w"][i])
        S.one("history", "histories " + ft, q["histories_along"], max(v["largest_along"] for v in x["histories"].values()))
        S.one("changed weight", "changes " + ft, q["changed_weight_along"], max(v["largest_along"] for v in x["weight_change"].values()))
        S.one("changed weight", "changes " + ft, q["changed_weight_across"], max(v["largest_across"] for v in x["weight_change"].values()))
        S.one("density", "held arms " + ft, q["lowest_density"], x["density_min"])
        for y in x["inner_only"]:
            S.one("weight on one gate", "inner gate " + ft, q["inner_gate_alone"]["%+.2f" % y["outer_level"]], y["step_fraction"])


# ------------------------------------------------------------------------------------------------ (c)
def within(x):
    """a value of which the paper says that reads lie "within" it: the printed number is x rounded up in its last digit"""
    return ("within", x)


def sentences(R):
    """key: (section of the paper when this was written, the words around the numbers, the numbers from the recount); paper_values.json holds the section in which the words stand now"""
    th = lambda n: "{:,}".format(n)
    f = lambda d: (lambda x: "%.*f" % (d, x))
    A = {c: R["added"][c] for c in CODES}

    def both(get, form=str):                                           # a value that the paper gives once for both codes
        a, b = (form(get(c)) for c in CODES)
        return a if a == b else a + " or " + b
    cell = lambda ft, k: [R["cell"]["%s %s" % (c, ft)][k] for c in CODES]
    cnt = lambda name, part, K, k: [R[name][c][part][str(K)][k] for c in CODES]
    one_bit = ("R-SG", "R-OO", "S-SG")
    sumof = lambda c, fams, part, K, k: sum(R["%s-%s" % (x, t)][c][part][str(K)][k] for x in fams for t in FT)
    twice = {c: sum(R["%s-%s" % (x, t)][c]["rows"]["test2"] for x in one_bit for t in FT) for c in CODES}
    lost = {c: sum(sum(R["%s-%s" % (x, t)][c]["lost"].values()) for x in one_bit for t in FT) for c in CODES}
    rows = {c: sum(sum(v[c]["rows"].values()) for k, v in R.items() if k[:2] in ("R-", "S-", "B2", "A8", "U-")) for c in CODES}
    u64 = lambda t: [A[c]["unequal arms, 64 cells, " + t]["wrong_parity"] for c in CODES]
    far = lambda t, s, c: A[c]["equal arms, 128 cells, %s, noise x%d" % (t, s)]
    quiet = lambda t: [100 * (A[c]["bursts on or off, one cell, noise of a slot without a burst over one with a burst, " + t] - 1) for c in CODES]
    free = lambda w, c: max(A[c]["16 cells without noise, weights that %s, largest distance from the count, %s" % (w, t)] for t in ("0.85 ps", "0.40 ps"))
    low = lambda s: [A[c]["held weights, 0.40 ps, arms at the low set, noise x%d" % s] for c in CODES]
    dif = R["added"]["second code against the first, noise of one cell, per cent"]
    P = R["predictions"]["inside_and_compared"]
    z = [x for t in FT for c in CODES for x in R["U-" + t][c]["zero_cell_with_one_arm_off_by_1_percent"]]
    a40, x40, x85 = dif["0.40 ps along"], dif["0.40 ps across"], dif["0.85 ps across"]
    S = {
        "arm rows": ("5.2", "Together these are {} arm rows per code.", [both(lambda c: rows[c], th)]),
        "beyond four spreads": ("5.3", "Of {} reads of one cell in the first code, {} lay beyond four spreads where {} were expected.",
                                [th(A["first"]["reads of one cell, one-bit sets"]), str(A["first"]["of these beyond four spreads"]), "%.0f" % A["first"]["expected beyond four spreads"]]),
        "without noise": ("6.1", "the reads without noise lie within {} steps of the count in the first code and within {} steps in the second", [within(free("stay", "first")), within(free("stay", "second"))]),
        "without noise, changing weights": ("6.1", "With weights that change in every slot they lie within {} and {} steps.", [within(free("change", "first")), within(free("change", "second"))]),
        "lost rows": ("6.2", "It lost {} of its {} arm rows at twice the noise, all with held weights at 0.40 ps", [str(lost["second"]), th(twice["second"])]),
        "rows of 16": ("6.2", "neither with held nor with swapped weights: {} of {} reads in each code.", [both(lambda c: sumof(c, one_bit, "test1", 16, "wrong_nearest")), both(lambda c: sumof(c, one_bit, "test1", 16, "reads"), th)]),
        "rows of 64, parity": ("6.2", "For rows of 64 cells that is {} of {} reads per code at thermal noise and {} of {} ; {} at twice the noise",
                               [both(lambda c: sumof(c, ("R-SG", "S-SG"), "test1", 64, "wrong_parity")), both(lambda c: sumof(c, ("R-SG", "S-SG"), "test1", 64, "reads")), both(lambda c: sumof(c, ("R-SG", "S-SG"), "test2", 64, "wrong_parity"))]
                               + [str(sumof(c, ("R-SG", "S-SG"), "test2", 64, "reads")) for c in CODES]),
        "unequal arms, 64 cells": ("6.2", "the two codes' rows joined to 64 cells give {} ; {} wrong reads of {} at 0.85 ps and {} ; {} of {} at 0.40 ps with the parity rule",
                                   [str(x) for x in u64("0.85 ps")] + [both(lambda c: A[c]["unequal arms, 64 cells, 0.85 ps"]["reads"])] + [str(x) for x in u64("0.40 ps")] + [both(lambda c: A[c]["unequal arms, 64 cells, 0.40 ps"]["reads"])]),
        "128 cells": ("6.2", "at twice the noise and 0.40 ps {} of {} reads of 128 cells was wrong in the first code", [str(far("0.40 ps", 2, "first")["wrong_parity"]), str(far("0.40 ps", 2, "first")["reads"])]),
        "slots without a burst": ("6.3", "by about {} % at 0.85 ps and {} to {} % at 0.40 ps in both codes", ["%.0f" % quiet("0.85 ps")[0] if "%.0f" % quiet("0.85 ps")[0] == "%.0f" % quiet("0.85 ps")[1] else "?"] + ["%.0f" % x for x in sorted(quiet("0.40 ps"))]),
        "one arm off by 1 %": ("6.5", "One arm that is off by 1 % moves the read of a zero cell by {} to {} steps.", ["%.2f" % min(z), "%.2f" % max(z)]),
        "weight on one gate": ("6.6", "A step then keeps {} ; {} of its size at 0.85 ps and {} ; {} at 0.40 ps", ["%.3f" % R["cell"]["%s %s" % (c, t)]["inner_gate_alone"]["+0.20"] for t in FT for c in CODES]),
        "weight on one gate, speed": ("6.6", "At 0.40 ps the fluid then runs at {} ; {}, just above Part VII's limit", ["%.3f" % x for x in cell("40", "inner_gate_alone_speed")]),
        "taps of 4": ("7.2", "The two codes gave taps of 4 cells an F of {} ; {} at 0.85 ps and {} ; {} at 0.40 ps with the parity rule, and no wrong read in {} per code and friction time",
                      ["%.1f" % x for t in FT for x in cnt("R-SG-" + t, "test1", 4, "F_parity")] + [both(lambda c: R["R-SG-85"][c]["test1"]["4"]["reads"] if not sum(R["R-SG-" + t][c]["test1"]["4"]["wrong_parity"] for t in FT) else -1, th)]),
        "half the burst": ("8.1", "a burst of half the size gives {} ; {} of a step at 0.85 ps and {} ; {} at 0.40 ps", ["%.2f" % R["cell"]["%s %s" % (c, t)]["along"][10] for t in FT for c in CODES]),
        "sizes": ("8.1", "a third of a step asks for a burst of {} of the full size at 0.85 ps and {} at 0.40 ps, two thirds for {} and {}.", [both(lambda c: R["cell"]["%s %s" % (c, t)][k], f(2)) for k in ("size_for_one_third", "size_for_two_thirds") for t in FT]),
        "without the table": ("8.1", "{} ; {} of {} reads at 0.85 ps and {} ; {} at 0.40 ps (arithmetic from the codes' tables)",
                              [str(R["B2-SG-85"][c]["without_the_table_wrong_parity_16"]) for c in CODES] + [both(lambda c: R["B2-SG-85"][c]["test1"]["16"]["reads"])] + [str(R["B2-SG-40"][c]["without_the_table_wrong_parity_16"]) for c in CODES]),
        "two bits, signed": ("8.2", "In rows of 16 cells no read was wrong with it, {} ; {} of {} at each friction time, at an F of {} ; {} at 0.85 ps and {} ; {} at 0.40 ps.",
                             [str(sum(R["B2-SG-" + t][c]["test1"]["16"]["wrong_parity"] for t in FT)) for c in CODES] + [both(lambda c: R["B2-SG-85"][c]["test1"]["16"]["reads"])] + ["%.1f" % x for t in FT for x in cnt("B2-SG-" + t, "test1", 16, "F_parity")]),
        "two bits, signed, nearest": ("8.2", "With the nearest count {} ; {} of {} were wrong at 0.85 ps and {} ; {} at 0.40 ps",
                                      [str(x) for x in cnt("B2-SG-85", "test1", 16, "wrong_nearest")] + [both(lambda c: R["B2-SG-85"][c]["test1"]["16"]["reads"])] + [str(x) for x in cnt("B2-SG-40", "test1", 16, "wrong_nearest")]),
        "two bits, from zero": ("8.2", "In rows of 16 cells {} ; {} of {} reads were wrong at 0.85 ps and {} ; {} at 0.40 ps, and a few already in rows of 8: {} ; {} of {} at 0.85 ps and {} ; {} at 0.40 ps.",
                                [str(x) for K in (16, 8) for x in cnt("B2-OO-85", "test1", K, "wrong_nearest") + [both(lambda c: R["B2-OO-85"][c]["test1"][str(K)]["reads"])] + cnt("B2-OO-40", "test1", K, "wrong_nearest")]),
        "two bits, 32 cells": ("8.2", "joined to 32 cells the same rows give {} ; {} wrong reads of {} at 0.40 ps", [str(A[c]["two bits per slot, signed, 32 cells, 0.40 ps"]["wrong_parity"]) for c in CODES] + [both(lambda c: A[c]["two bits per slot, signed, 32 cells, 0.40 ps"]["reads"])]),
        "one slot per activation": ("8.3", "the error is {} ; {} steps at 0.85 ps and {} ; {} at 0.40 ps, and the signal stands {} ; {} dB and {} ; {} dB above it",
                                    ["%.3f" % R["A8-" + t][c]["16"]["error_with_noise"] for t in FT for c in CODES] + ["%.1f" % R["A8-" + t][c]["16"]["ratio_with_noise"] for t in FT for c in CODES]),
        "one slot, expected sums": ("8.3", "With the expected size of the sums the ratios are {} ; {} dB at 0.85 ps and {} ; {} dB at 0.40 ps", ["%.1f" % R["A8-" + t][c]["16"]["ratio_with_the_expected_sum"] for t in FT for c in CODES]),
        "rows of 128": ("B.1", "At thermal noise none of {} reads per friction time was wrong; at twice the noise it was {} of {} at 0.85 ps and {} of {} at 0.40 ps (in-model, first code).",
                        [str(far("0.85 ps", 1, "first")["reads"]) if not far("0.85 ps", 1, "first")["wrong_parity"] + far("0.40 ps", 1, "first")["wrong_parity"] else "?"] + [str(far(t, 2, "first")[k]) for t in ("0.85 ps", "0.40 ps") for k in ("wrong_parity", "reads")]),
        "noise along": ("B.1", "at 0.40 ps the second code has about {} % less along the read axis ({} to {} % from set to set; {} chance errors in the largest set) and about {} % more across it",
                        ["%.0f" % -a40["mean"], "%.0f" % -a40["largest"], "%.0f" % -a40["smallest"], {4: "four"}.get(round(-R["added"]["the same in the largest set at 0.40 ps, in chance errors"]), "?"), "%.0f" % x40["mean"]]),
        "noise across": ("B.1", "At 0.85 ps the noise along the axis is the same, and across it the second code has {} % more.", ["%.0f" % x85["mean"]]),
        "low densities": ("B.1", "half of the rows fall below a density of {} ; {} of the rest density, and {} of {} ; {} of {} rows fall below 0.2",
                          ["%.2f" % x["median_of_the_lowest_density"] for x in low(2)] + [str(y) for x in low(2) for y in (x["below_0_2"], x["arms"])]),
        "low densities, thermal": ("B.1", "At thermal noise the two codes are close here too ({} ; {}).", ["%.2f" % x["median_of_the_lowest_density"] for x in low(1)]),
        "predictions": ("D.3", "{} of {} ; {} of {} with the nearest count and {} of {} in each code with the parity rule lie inside the predicted 95 % ranges",
                        [str(y) for c in CODES for y in P[c + ", nearest count"]] + [str(y) for y in P["first, parity rule"]] if P["first, parity rule"] == P["second, parity rule"] else ["?"] * 6),
        "expected at twice the noise": ("D.3", "at twice the noise fewer were wrong: {} of {} ; {} of {};",
                                        [y for c in CODES for y in (str(sum(R["%s-40" % x][c]["test2"]["16"]["wrong_nearest"] for x in one_bit)), th(sum(R["%s-40" % x][c]["test2"]["16"]["reads"] for x in one_bit)))]),
    }
    return S


def fits(printed, mine):
    if isinstance(mine, tuple):
        u = 10.0 ** -len(printed.split(".")[1])
        return float(printed) - u < mine[1] <= float(printed) + 0.5 * u
    return printed == mine


NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


def main():
    rec = load(os.path.join(HERE, "recount.json"))
    R, T = rec["results"], rec["tables"]
    fault = 0
    for title, fs in (("the codes' own result files", ("first/result8_first.json", "second/result8_second.json")), ("the blind recounts", ("recount_first/recount8_first.json", "recount_second/recount8_second.json"))):
        S = Sums()
        for code, f in zip(CODES, fs):
            beside(R, code, load(os.path.join(MODEL, *f.split("/"))), S)
        print("beside %s: %d whole numbers and %d decimal numbers, %d differences; largest differences: %s" % (title, S.whole, S.decimal, len(S.bad), ", ".join("%s %.0e" % (k, v) for k, v in S.largest.items() if v > 1e-9) or "below 1e-9"))
        for x in S.bad[:20]:
            print("   DIFFERS: %s: recount %s, file %s" % x)
        fault += len(S.bad)
    V = load(os.path.join(HERE, "paper_values.json"))
    n = m = 0
    for k, t in V["tables"].items():
        mine = T[k]
        if len(mine) != len(t["rows"]):
            print("   DIFFERS: Table %s has %d rows in the paper and %d here" % (t["number"], len(t["rows"]), len(mine)))
            fault += 1
        for i, (p, q) in enumerate(zip(t["rows"], mine)):
            for j, (a, b) in enumerate(zip(p, q)):
                n += len(NUM.findall(re.sub(r"</?su[pb]>", " ", a))) if j or k not in ("7", "8") else 0
                m += 1
                if a != b and not (k == "7" and j == 0):
                    print("   DIFFERS: Table %s, row %d, column %d: paper %r, recount %r" % (t["number"], i + 1, j + 1, a, b))
                    fault += 1
    print("beside the paper: %d tables, %d cells with %d numbers" % (len(V["tables"]), m, n))
    S = sentences(R)
    q = 0
    for k, (section, words, mine) in S.items():
        p = V["sentences"].get(k)
        if p is None:
            print("   not compared (the sentence is not in the paper): " + k)
            continue
        q += len(mine)
        for a, b in zip(p["numbers"], mine):
            if not fits(a, b):
                print("   DIFFERS: Section %s, %s: paper %s, recount %s" % (p["section"], k, a, b))
                fault += 1
        if len(p["numbers"]) != len(mine):
            print("   DIFFERS: Section %s, %s: %d numbers in the paper, %d here" % (p["section"], k, len(p["numbers"]), len(mine)))
            fault += 1
    print("beside the paper: %d sentences with %d numbers" % (len(V["sentences"]), q))
    print("differences in all: %d" % fault)
    return 1 if fault else 0


if __name__ == "__main__":
    sys.exit(main())
