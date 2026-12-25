# -*- coding: utf-8 -*-
"""Tables of REPORT.md, written from the stored readings, so that no number of a table is typed by hand.
Input: recount_second.json, recount_second_details.json (mine), ../second2/result_second.json (driver), check_rows.json, expected.json, rerun.json (if there).
Output: report_tables.json (one text per table) and differences.csv (every number of the two readings that differs by more than 1e-12, at all clocks).
A table that prints one number for both readings asserts first that the two are equal (whole numbers exactly, others to 1e-12)."""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__)); CONTACT = os.path.dirname(HERE)
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
M, D, T = load(HERE, "recount_second.json")["sets"], load(CONTACT, "second2", "result_second.json")["sets"], load(HERE, "recount_second_details.json")["sets"]
O = ("SUM", "CARRY", "OR"); key = lambda s: (s["design"], s["R"], s["law"], s["noise_rule"]); DD = {key(s): s for s in D}; assert [key(s) for s in M] == [key(s) for s in D] and len(DD) == 14
OUT = {}


def same(a, b):
    assert type(a) is type(b) or {type(a), type(b)} == {int, float}, (a, b)
    assert (a == b) if isinstance(a, (int, bool, str, type(None))) and not isinstance(b, float) else abs(a - b) < 1e-12, (a, b); return a


def three(a, b, f):
    return " / ".join(f % same(a[o], b[o]) for o in O)


def pair():
    for m, t in zip(M, T):
        d = DD[key(m)]; i = [c["clock"] for c in m["clocks"]].index(m["chosen_clock"]); yield t["names_in_the_rows"][0], m, d, t, m["clocks"][i], d["clocks"][i], t["clocks"][i]


# ---------------------------------------------------------------- 1  confirmed or not
L = ["| set | result | chosen clock, read end | F of the tuning rows, S / C / O | wrong of 128, tuning | wrong of 1,024 at the plain noise size | wrong of 1,024 at twice | other noise sizes | works |", "|---|---|---|---|---|---|---|---|---|"]
for n, m, d, t, c, e, _ in pair():
    same(m["chosen_clock"], d["chosen_clock"]); same(c["read_end"], e["read_end"]); same(len(m["test"]), len(d["test"])); w = {}
    for x, y in zip(m["test"], d["test"]):
        same(x["noise_scale"], y["noise_scale"]); same(x["slots"], y["slots"]); w[x["noise_scale"]] = three(x["wrong"], y["wrong"], "%d") + ("" if x["slots"] == 1024 else " of %d" % x["slots"])
    note = "confirmed" + ("" if m["chosen_note"] == d["chosen_note"] else "; the note differs, see 2 c")
    L.append("| `%s` | %s | %.3f, %.3f%s | %s | %s | %s | %s | %s | %s |" % (n, note, m["chosen_clock"], c["read_end"], " (last clock of the list)" if m["chosen_note"].startswith("at the end") and len(m["clocks"]) > 1 else " (only clock)" if len(m["clocks"]) == 1 else "",
             three(c["F"], e["F"], "%.2f"), three(c["wrong_tuning"], e["wrong_tuning"], "%d"), w.get(1, "not run"), w.get(2, "not run"), "; ".join("%g x: %s" % (k, w[k]) for k in w if k not in (1, 2)) or "none", {True: "yes", False: "no", None: "no test rows"}[same(m["works"], d["works"])]))
OUT["sets"] = L

# ---------------------------------------------------------------- 2  the numbers that differ, chosen clock
L = ["| set, clock | size, bit 0: recount / driver | size, bit 1 | angle, degrees | wave for unequal bits | wave, difference |", "|---|---|---|---|---|---|"]
for n, m, d, t, c, e, _ in pair():
    L.append("| `%s`, %.3f | %.5f / %.5f | %.5f / %.5f | %.3f / %.3f | %.5f / %.5f | %+.2f %% |" % (n, c["clock"], c["size0"], e["size0"], c["size1"], e["size1"], c["angle_deg"], e["angle_deg"], c["wave_unequal"], e["wave_unequal"], 100 * (c["wave_unequal"] / e["wave_unequal"] - 1)))
OUT["means"] = L
rows = ["set,clock,field,recount,driver,difference,relative difference"]; big = {}
for n, m, d, t, *_ in pair():
    for c, e in zip(m["clocks"], d["clocks"]):
        same(c["clock"], e["clock"])
        for f in ("size0", "size1", "angle_deg", "wave_unequal", "slowest_wave", "speed_thermal", "speed_noise_free", "read_end"):
            if abs(c[f] - e[f]) > 1e-12:
                x = (abs(c[f] - e[f]), abs(c[f] / e[f] - 1), n, c["clock"], c[f], e[f]); big[f] = big.get(f, []) + [x]; rows.append("%s,%.3f,%s,%.9g,%.9g,%.3e,%.3e" % (n, c["clock"], f, c[f], e[f], c[f] - e[f], c[f] / e[f] - 1))
open(os.path.join(HERE, "differences.csv"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
L = ["| number | clocks at which it differs | largest difference | where; recount / driver | largest relative difference | typical (median) relative difference |", "|---|---|---|---|---|---|"]
names = dict(size0="size of the wave, bit 0", size1="size of the wave, bit 1", angle_deg="angle between the bits, degrees", wave_unequal="wave for unequal bits", slowest_wave="slowest wave against the drift")
for f, v in big.items():
    x = max(v); r = sorted(q[1] for q in v); L.append("| %s | %d of 63 | %.2g | `%s`, clock %.3f; %.7g / %.7g | %.2g %% (`%s`, %.3f) | %.2g %% |" % (names[f], len(v), x[0], x[2], x[3], x[4], x[5], 100 * r[-1], *[(q[2], q[3]) for q in v if q[1] == r[-1]][0], 100 * r[len(r) // 2]))
OUT["largest"] = L

# ---------------------------------------------------------------- 3  the numbers that are equal, chosen clock
L = ["| set | margins S / C / O | thermal tuning rows: largest speed | wrong without noise | test rows, plain noise size: F S / C / O | lowest right level S / C / O | largest speed | twice: F S / C / O | lowest right level S / C / O | largest speed |", "|" + "---|" * 10]
for n, m, d, t, c, e, _ in pair():
    q = {x["noise_scale"]: (x, y) for x, y in zip(m["test"], d["test"])}
    f = lambda k: "%s | %s | %.4f" % (three(q[k][0]["F"], q[k][1]["F"], "%.2f"), three(q[k][0]["lowest_right"], q[k][1]["lowest_right"], "%.4f"), same(q[k][0]["speed"], q[k][1]["speed"])) if k in q else "- | - | -"
    L.append("| `%s` | %s | %.4f | %s | %s | %s |" % (n, three(c["margin"], e["margin"], "%.4f"), same(c["speed_thermal"], e["speed_thermal"]), three(c["wrong_noise_free"], e["wrong_noise_free"], "%d"), f(1), f(2)))
OUT["equal"] = L
L = ["| set | noise | wrong S / C / O | F S / C / O | lowest right level S / C / O | largest speed |", "|---|---|---|---|---|---|"]
for n, m, d, t, c, e, _ in pair():
    for x, y in zip(m["test"], d["test"]):
        if x["noise_scale"] not in (1, 2):
            L.append("| `%s` | %g x | %s of %s | %s | %s | %.4f |" % (n, x["noise_scale"], three(x["wrong"], y["wrong"], "%d"), format(x["slots"], ","), three(x["F"], y["F"], "%.2f"), three(x["lowest_right"], y["lowest_right"], "%.4f"), same(x["speed"], y["speed"])))
OUT["other_sizes"] = L
L = ["| set | clock | largest speed of the thermal tuning rows | wrong of 128, S / C / O |", "|---|---|---|---|"]; adm = 0
for n, m, d, t, *_ in pair():
    for c, e in zip(m["clocks"], d["clocks"]):
        same(c["admissible"], e["admissible"]); adm += c["admissible"]
        if not c["admissible"]:
            L.append("| `%s` | %.3f | %.4f | %s |" % (n, c["clock"], same(c["speed_thermal"], e["speed_thermal"]), three(c["wrong_tuning"], e["wrong_tuning"], "%d")))
OUT["not_admissible"] = L; OUT["admissible"] = ["%d of 63 clocks admissible in both readings" % adm]

# ---------------------------------------------------------------- 4  tests of the rows
L = ["| no. | test | result | detail |", "|---|---|---|---|"]
for i, q in enumerate(load(HERE, "check_rows.json")["tests"], 1):
    L.append("| %d | %s | %s | %s |" % (i, q["name"], "passed" if q["passed"] else "FAILED", q["detail"].replace("|", "/")))
OUT["tests"] = L

# ---------------------------------------------------------------- 5  counted against expected
E = load(HERE, "expected.json"); L = ["| set | noise | counted S / C / O | expected S / C / O | expected, sum | chance that no output at all is wrong |", "|---|---|---|---|---|---|"]
for q in E:
    s = sum(q["expected"].values())
    if q["noise_scale"] in (1, 0.5) and (s >= 0.05 or sum(q["counted"].values())):
        L.append("| `%s` | %g x | %s | %s | %.2f | %s |" % (q["set"], q["noise_scale"], " / ".join("%d" % q["counted"][o] for o in O), " / ".join("%.2f" % q["expected"][o] for o in O), s, "about %.0f %%" % (100 * math.exp(-s)) if s < 5 else "under 1 %"))
OUT["expected"] = L

# ---------------------------------------------------------------- 6  rows run again
if os.path.exists(os.path.join(HERE, "rerun.json")):
    R = load(HERE, "rerun.json"); L = ["| set | clock | row | noise | pair, arm | seed | largest difference of a phasor | of a speed |", "|---|---|---|---|---|---|---|---|"]
    for q in R["rows"]:
        L.append("| `%s` | %.3f | %s | %g x | %d, %s | %d | %.1e | %.1e |" % (q["set"], q["clock"], q["what"], q["scale"], q["pair"], q["arm"], q["seed"], q["difference_phasor"], q["difference_speed"]))
    OUT["rerun"] = L
json.dump(OUT, open(os.path.join(HERE, "report_tables.json"), "w", encoding="utf-8"), indent=1)
for k, v in OUT.items():
    print("\n=====", k); print("\n".join(v))
print("\ndifferences.csv: %d lines" % (len(rows) - 1))
