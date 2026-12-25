# -*- coding: utf-8 -*-
"""compare3b.py - the driver's extra numbers of the analogue unit that compare3.py does not touch, made again from the rows:
noise_in_y, mean_shift_by_noise_in_y, expected_wrong_from_the_noise, misses (true symbol, read as), largest |u - x|; the sequence of ACC."""
import json
import math
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reader3 as R  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
D = json.load(open(os.path.join(FIRST, "c2_result3_first.json"), encoding="utf-8"))
held = {a: json.load(open(os.path.join(FIRST, f), encoding="utf-8"))["rows"] for a, f in (("A85", "c2_held_raw.json"), ("A85S", "c2_held_raw_strip.json"))}
zero = {(r["arm"], r["friction_ps"], r["W_over_W0"], "uncorrected" if r["x"] is None else "corrected"): complex(*r["y"])
        for r in json.load(open(os.path.join(FIRST, "c2_held_x.json"), encoding="utf-8"))["rows"] if r["x"] in (None, 0.0)}
Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
worst = {}
bad = 0
n = 0


def cmp(name, a, b, where):
    global bad, n
    n += 1
    if a is None or b is None or isinstance(a, (list, str, int)):
        if a != b:
            bad += 1
            print("DIFFERS", where, name, a, b)
        return
    d = abs(a - b)
    worst[name] = max(worst.get(name, 0.0), d)
    if d > 1e-9:
        bad += 1
        print("DIFFERS", where, name, a, b)


for kind in ("Q2", "Q3"):
    cases = {}
    for q in D["analogue"][kind]:
        cases.setdefault((q["arm"], q["friction_ps"], q["w"], q["sign_B"], q["grid"], q["variant"]), {})[q["noise_scale"]] = q
    for (arm, fr, w, sign, grid, variant), qs in cases.items():
        ft, vc = "85" if fr == 0.85 else "40", "cor" if variant == "corrected" else "unc"
        fn = ("c2_Q2_%s_w%.1f%s_%s.json" % (ft, w, "p" if sign == 1 else "m", vc)) if kind == "Q2" else "c2_%s_%s_w%.1f_%s.json" % (
            "Q3S" if arm == "A85S" else "Q3n" if grid == "9x9" else "Q3", ft, w, vc)
        rows = R.Rows(os.path.join(FIRST, "c2_rows", fn))
        WA, WB = {0.7: (1.2088, 0.7912), 0.5: (1.0, 1.0)}[w]
        U = R.unit(w, R.make_table(held[arm], fr, WA), R.make_table(held[arm], fr, WB))
        e = np.exp(-1j * U["theta"])
        v0 = ((WA * zero[arm, fr, WA, variant] + WB * zero[arm, fr, WB, variant]) * e).real
        reads = {}
        for scale in qs:
            for a, b in R.groups(rows, rows.find(noise_scale=scale), 2):
                for s in range(17):
                    if rows.desc[a]["counted"][s]:
                        xa, xb = rows.desc[a]["x_of_slot"][s], rows.desc[b]["x_of_slot"][s]
                        v = ((WA * rows.y[a, 1, s] + WB * rows.y[b, 1, s]) * e).real - v0
                        reads.setdefault(scale, []).append((round(xa, 6), round(xb, 6), U["a"][0] * xa + sign * U["a"][1] * xb, v))
        free = {(a, b): v for a, b, y, v in reads[0]}
        assert len(free) == len(reads[0])
        T, vu = U["T"], U["v_unit"]
        for scale, q in qs.items():
            where = "%s %s n%d" % (kind, fn, scale)
            d = np.array([v - free[a, b] for a, b, y, v in reads[scale]])
            sd = float(np.sqrt((d ** 2).mean())) if scale else 0.0
            cmp("noise_in_y", q["noise_in_y"], sd / vu, where)
            cmp("mean_shift_by_noise_in_y", q["mean_shift_by_noise_in_y"], float(d.mean()) / vu, where)
            exp = 0.0
            if scale:
                for a, b, y, v in reads[scale]:
                    f = free[a, b]
                    if kind == "Q2":
                        if abs(y) > 1e-9:
                            exp += Phi(-f / sd) if y > 0 else Phi(f / sd)
                    else:
                        lo, hi = Phi((f + T * vu) / sd), Phi((f - T * vu) / sd)         # above the lower, above the upper threshold
                        # (first form of 19:14 had 1 - lo for the lowest symbol: my mistake)
                        exp += lo if y < -T else (1 - hi) if y > T else (1 - lo) + hi
                cmp("expected_wrong_from_the_noise", q["expected_wrong_from_the_noise"], exp, where)
            else:
                cmp("expected_wrong_from_the_noise", q["expected_wrong_from_the_noise"], None, where)
            if kind == "Q3":
                sym = lambda z: 0 if z < -T else 2 if z > T else 1
                for m in q["misses"]:
                    got = sorted({sym(v / vu) for a, b, y, v in reads[scale] if (a, b) == (m["x_A"], m["x_B"])} - {sym(m["y"])})
                    cmp("true", m["true"], sym(m["y"]), where)
                    cmp("read_as", m["read_as"], got, where)
for q in D["analogue"]["Q1"]:
    rows = R.Rows(os.path.join(FIRST, "c2_rows", "c2_Q1_%s.json" % ("85" if q["friction_ps"] == 0.85 else "40")))
    t = R.make_table(held["A85"], q["friction_ps"], 1.0)
    big = 0.0
    for k in rows.find(noise_scale=q["noise_scale"]):
        u = ((rows.y[k, 1, 1:] - 0.5 * (t["P0"] + t["P1"])) * np.exp(-1j * t["theta"])).real / t["M"]
        big = max(big, float(np.abs(u - np.array(rows.desc[k]["x_of_slot"][1:])).max()))
    cmp("largest_abs_u_minus_x", q["largest_abs_u_minus_x"], big, "Q1")
    ks = rows.find(noise_scale=q["noise_scale"])
    cmp("Q1 speed", q["speed"], max(float(rows.umax[k]) for k in ks), "Q1")
    cmp("Q1 density_min", q["density_min"], min(float(rows.hmin[k]) for k in ks), "Q1")
    cmp("Q1 theta_deg", q["theta_deg"], math.degrees(t["theta"]), "Q1")
    cmp("Q1 rows_lost", q["rows_lost"], sum(rows.lost[k] for k in ks), "Q1")
    cmp("Q1 lost_rows", q["lost_rows"], [], "Q1")
# Part V's 24 bits: looked up by me in Part V's text (Appendix A.9)
text = open((os.environ.get("PART5_TEXT") or "part5.md"), encoding="utf-8").read()
print("sequence in the driver's file:", [s.get("input_sequence") for s in D["sets"] if s["name"].startswith(("ACC", "SER"))])
for m in re.finditer(r"(?:[01][ ,]+){23}[01]", text):
    line = text.count("\n", 0, m.start()) + 1
    print("Part V, line %d: 24 bits: %s" % (line, re.sub(r"[ ,]+", "", m.group(0))))
    head = text[max(0, m.start() - 300):m.start()].replace("\n", " ")
    print("   before it:", head[-300:])
print("compared %d, different %d; largest differences: %s" % (n, bad, {k: "%.1e" % v for k, v in worst.items()}))
