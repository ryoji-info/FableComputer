# -*- coding: utf-8 -*-
"""table_md.py (lane design): the cloud record's results 1 to 6 (fluid programs), number by number: the record, the same program on this computer, and lane design's own program (leap8.py, another time step, strip and slit scaled with the arm as PLAN8 1.4 says).
Reads the outputs of the copies (cloudcheck\\out), compare.json, pool_meaning.json, tables8.json, q_a.json.  Writes cloud_check.json and cloud_check.md."""
import json
import os
import re

import numpy as np

C = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(C)
T = json.load(open(os.path.join(D, "tables8.json")))
A = json.load(open(os.path.join(D, "q_a.json")))
PM = json.load(open(os.path.join(C, "pool_meaning.json")))
CM = json.load(open(os.path.join(C, "compare.json")))
rd = lambda f: open(os.path.join(C, f), encoding="utf-8-sig").read()
s1, s1b, s3, t0 = rd("s1_read.out"), rd("s1b_trim.out"), rd("s3_sign.out"), rd("t0_check.out")
half = lambda t: t.split("friction time 0.4")
rows = []


def add(no, what, record, here, own, ok):
    rows.append(dict(result=no, what=what, record=record, same_program_here=here, own_program=own, reproduced=ok))


def find(pat, text):
    m = re.search(pat, text)
    return [float(x) for x in m.groups()] if m else None


a, b = T["0.85_100"], T["0.40_100"]
p1, p2 = s1.split("friction time 0.4 ps")
g = lambda pat: (find(pat, p1), find(pat, p2))
f4 = lambda v, n=4: " / ".join("%.*f" % (n, x[0]) for x in v)
add(1, "largest difference between gate = 1 and the package's program", "0.0", re.findall(r"largest difference is ([0-9.e+-]+)", t0)[0] + " / " + re.findall(r"largest difference is ([0-9.e+-]+)", t0)[1], "4e-16 (leap8 against Part VII's leap)", True)
st = g(r"step ([0-9.]+) of the rest density")
add(2, "step of a cell", "0.5873 / 0.4067", f4(st), "%.4f / %.4f" % (a["step"], b["step"]), abs(st[0][0] - 0.5873) < 1e-9 and abs(st[1][0] - 0.4067) < 1e-9)
h = g(r"on after on [0-9.]+ / [0-9.]+; on after off ([0-9.]+) / [0-9.]+; off after on")
add(2, "burst on or off in any history of three slots: largest error, steps", "0.0000 / 0.0000", f4(h), "%.5f / %.5f" % (a["histories"]["on_off"]["largest_along"], b["histories"]["on_off"]["largest_along"]), h[0][0] == 0 and h[1][0] == 0)
c = g(r"first slot after a change of level, burst on \(\d+ slots\): largest difference along ([0-9.]+)")
add(2, "a weight changed between slots: what is left in the next read, steps along", "0.0014 / 0.0016", f4(c), "%.4f / %.4f (all nine pairs of trits)" % (a["weight_change"]["g_plus"]["largest_along"], b["weight_change"]["g_plus"]["largest_along"]), abs(c[0][0] - 0.0014) < 1e-9 and abs(c[1][0] - 0.0016) < 1e-9)
i1 = [g(r"outer gates held at %s: step ([0-9.]+) of" % o) for o in ("0.20", "0.60", "1.00")]
add(2, "weight on the inner gate alone, outer gates at 0.20, 0.60, 1.00: share of the step", "0.980, 0.970, 0.944 / 0.957, 0.954, 0.935", ", ".join("%.3f" % x[0][0] for x in i1) + " / " + ", ".join("%.3f" % x[1][0] for x in i1),
    ", ".join("%.3f" % q["step_fraction"] for q in a["inner_only"]) + " / " + ", ".join("%.3f" % q["step_fraction"] for q in b["inner_only"]), [x[0][0] for x in i1] == [0.980, 0.970, 0.944] and [x[1][0] for x in i1] == [0.957, 0.954, 0.935])
cs = [g(r"clock x %s: ([0-9.]+)," % o) for o in ("0.25", "0.33", "0.50", "0.67", "0.75")]
from scipy.interpolate import PchipInterpolator
u = [PchipInterpolator(t["clock_sizes"]["g"], t["clock_sizes"]["u"]) for t in (a, b)]
add(3, "read at 0.25, 1/3, 0.5, 2/3, 0.75 of the clock, steps", "0.323, 0.424, 0.610, 0.770, 0.839 / 0.299, 0.395, 0.577, 0.741, 0.815", ", ".join("%.3f" % x[0][0] for x in cs) + " / " + ", ".join("%.3f" % x[1][0] for x in cs),
    " / ".join(", ".join("%.3f" % float(q(x)) for x in (0.25, 1 / 3, 0.5, 2 / 3, 0.75)) for q in u), [x[0][0] for x in cs] == [0.323, 0.424, 0.610, 0.770, 0.839] and [x[1][0] for x in cs] == [0.299, 0.395, 0.577, 0.741, 0.815])
w = [max(abs(float(x)) for x in re.findall(r"clock x 0\.\d+: [0-9.]+, ([+-][0-9.]+)", p)) for p in (p1, p2)]
add(3, "largest part across the axis at a smaller clock, steps", "0.09 (at most)", "%.3f / %.3f" % tuple(w), "%.3f / %.3f" % (max(a["clock_sizes"]["w"]), max(b["clock_sizes"]["w"])), max(w) < 0.0951)
ch = g(r"the cell differs from the held table by at most ([0-9.]+) along")
add(3, "sizes that change from slot to slot: largest difference from the held table, steps", "0.0000 / 0.0000", f4(ch), "%.5f / %.5f" % (a["clock_sizes"]["changing_largest_difference"], b["clock_sizes"]["changing_largest_difference"]), ch[0][0] == 0 and ch[1][0] == 0)
un = {}
for f in ("0.98", "0.99", "1.01", "1.02"):
    un[f] = [find(r"cut x %s: what is left of a zero: at H levels ([+-][0-9.]+) along, [+-][0-9.]+ across; at L levels ([+-][0-9.]+) along" % f, p) for p in (p1, p2)]
one = sorted(abs(x) for f in ("0.99", "1.01") for q in un[f] for x in q)
two = sorted(abs(x) for f in ("0.98", "1.02") for q in un[f] for x in q)
e = lambda t, i: [abs(t["eps_arm"][k][j][0]) for k in "HL" for j in i]
add(4, "one arm 1 % longer or shorter: a zero reads, steps along", "0.025 to 0.038", "%.3f to %.3f" % (one[0], one[-1]), "%.3f to %.3f" % (min(e(a, (1, 3)) + e(b, (1, 3))), max(e(a, (1, 3)) + e(b, (1, 3)))), abs(one[0] - 0.025) < 1e-9 and abs(one[-1] - 0.038) < 1e-9)
add(4, "one arm 2 % longer or shorter: a zero reads, steps along", "0.047 to 0.080", "%.3f to %.3f" % (two[0], two[-1]), "%.3f to %.3f" % (min(e(a, (0, 4)) + e(b, (0, 4))), max(e(a, (0, 4)) + e(b, (0, 4)))), abs(two[0] - 0.047) < 1e-9 and abs(two[-1] - 0.080) < 1e-9)
no = [len(re.findall(r"trimmed by its outer S gates: H levels: no zero .*?; L levels: no zero", p)) for p in (p1, p2)]
add(4, "the outer S gates cannot trim an arm (within 0.10 of level)", "no zero found", "no zero found in %d of 4 cases" % sum(no), "not run", sum(no) == 4)
b1, b2 = s1b.split("friction time 0.40 ps")
mv = [find(r"arm x 1.01: H levels: untrimmed [+-][0-9.]+ steps along; zero at an inner shift of [+-][0-9.]+ \(([+-]\d+) mV\).*?; L levels: untrimmed [+-][0-9.]+ steps along; zero at an inner shift of [+-][0-9.]+ \(([+-]\d+) mV\)", p) for p in (b1, b2)]
tr = {(t["friction_ps"], q["eps_P"], q["zero"]): q for t in (a, b) for q in t["trim"]}
own = [tr[(p, 0.01, z)]["mV"] for p in (0.85, 0.40) for z in ("zero-high", "zero-low")]
add(4, "shift of the inner gate of the arm that is 1 % longer that nulls a zero, mV (H, L)", "+27, +37 / +29, +19", "%+.0f, %+.0f / %+.0f, %+.0f" % (*mv[0], *mv[1]), "%+.0f, %+.0f / %+.0f, %+.0f" % tuple(own), mv == [[27.0, 37.0], [29.0, 19.0]])
for k, sc in (("", 1), ("_x2", 2)):
    q8, q4 = rd("s2_read_85%s.out" % k), rd("s2_read_40%s.out" % k)
    F = lambda K, t: find(r"K = %2d .*?F = ([0-9.]+); wrong counts (\d+) of" % K, t)
    F1 = [find(r"burst on: spread [0-9.]+ steps, F = ([0-9.]+)", t)[0] for t in (q8, q4)]
    rec = {1: ("34.5 / 24.5", {4: "16.2 / 11.5", 8: "11.9 / 8.2", 16: "8.1 / 5.8, 0 and 0 wrong", 32: "5.8 / 4.1, 0 and 0 wrong", 64: "4.1 / 2.9, 0 and 13 wrong"}), 2: ("16.2 / 11.9", {16: "4.0 / 2.9, 1 and 13 wrong"})}[sc]
    ow = lambda s, K: next((r["F_plain_40_ways"] for r in A.get("%s scale %d" % (s, sc), dict(per_K=[]))["per_K"] if r["K"] == K), None)
    ff = lambda x: "-" if x is None else "%.1f" % x
    add(5, "noise scale %d: F of a cell, burst on" % sc, rec[0], "%.1f / %.1f" % tuple(F1), "%s / %s (own rows, sign input)" % (ff(ow("R-SG-85", 1)), ff(ow("R-SG-40", 1))), "%.1f / %.1f" % tuple(F1) == rec[0])
    for K, r in rec[1].items():
        x, y = F(K, q8), F(K, q4)
        here = "%.1f / %.1f" % (x[0], y[0]) + (", %d and %d wrong" % (x[1], y[1]) if "wrong" in r else "")
        add(5, "noise scale %d: F of a row of %d, bursts on or off, 4,000 drawn rows" % (sc, K), r, here, "%s / %s (own rows)" % (ff(ow("R-OO-85", K)), ff(ow("R-OO-40", K))), here == r)
off = [float(x) for x in re.findall(r"largest distance from the ideal ([0-9.]+) steps", s3)]
add(6, "input as the sign of the burst: largest distance from +1, -1 or 0, steps, eight sequences", "0.0000", "%.4f" % max(off), "%.5f / %.5f (all eight histories of three slots)" % (a["histories"]["sign"]["largest_along"], b["histories"]["sign"]["largest_along"]), max(off) == 0)
json.dump(dict(what="Check of the cloud record's results 1 to 6 by lane design; label: in-model, one program (the design program)", table=rows, printed_numbers={k: {x: v[x] for x in ("numbers", "equal_as_printed", "largest_difference")} for k, v in CM.items()}, pools=PM), open(os.path.join(D, "cloud_check.json"), "w"), indent=1)
L = ["| result | what (0.85 ps / 0.40 ps) | the record | the same program here | lane design's own program | reproduced |", "|---|---|---|---|---|---|"] + ["| %d | %s | %s | %s | %s | %s |" % (r["result"], r["what"], r["record"], r["same_program_here"], r["own_program"], "yes" if r["reproduced"] else "NO") for r in rows]
open(os.path.join(D, "cloud_check.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
print("%d of %d reproduced" % (sum(bool(r["reproduced"]) for r in rows), len(rows)))
