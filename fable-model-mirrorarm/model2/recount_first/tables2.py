# -*- coding: utf-8 -*-
"""tables2.py - are the tables PRINTED in the driver's reports (REPORT.md, REPORT_B.md) the numbers of my recount?
Every number of a table cell is compared with my number rounded to the digits that are printed there (one unit of the last digit is allowed for a rounding at the half)."""
import json
import os
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
RC = {s["name"]: s for s in json.load(open(os.path.join(HERE, "recount_first.json"), encoding="utf-8"))["sets"]}
SB = json.load(open(os.path.join(HERE, "stageB_recount.json"), encoding="utf-8"))
A = open(os.path.join(F, "REPORT.md"), encoding="utf-8").read().splitlines()
B = open(os.path.join(F, "REPORT_B.md"), encoding="utf-8").read().splitlines()
n = [0, 0]
bad = []


def same(txt, x, where, slack=1.01):
    """txt as printed"""
    n[0] += 1
    t = txt.replace("*", "").strip()
    d = len(t.split(".")[1]) if "." in t else 0
    if x is None or abs(float(t) - x) > (0.5 + 0.01) * 10 ** -d:
        # a half that was rounded the other way
        n[1] += 1
        bad.append((where, t, x))


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


NUM = r"[-+]?\d+\.\d+|[-+]?\d+"
nums = lambda s: re.findall(NUM, s)
O = ("SUM", "CARRY", "OR")
print("tables2.py", time.strftime("%Y-%m-%d %H:%M:%S"))

# ------------------------------------------------ REPORT.md, section 1, first table
i = [k for k, l in enumerate(A) if l.startswith("| set | arm | law |")][0]
for l in A[i + 2:i + 10]:
    c = cells(l)
    s = RC[c[0]]
    ck = nums(c[4])
    same(ck[0], s["chosen_clock"], c[0] + " chosen")
    same(ck[1], s["nominal_clock"], c[0] + " nominal")
    e = [q for q in s["clocks"] if abs(q["clock"] - s["nominal_clock"]) < 1e-9][0]
    t = {q["noise_scale"]: q for q in s["tests"] if q["variant"] == "" and abs(q["clock"] - s["nominal_clock"]) < 1e-9}
    same(c[5], e["wave_unequal"], c[0] + " wave")
    a, b = nums(c[6])
    same(a, min(e["F"]["SUM"], e["F"]["CARRY"]), c[0] + " F tuning")
    same(b, min(t[1]["F"]["SUM"], t[1]["F"]["CARRY"]), c[0] + " F test")
    a, b = nums(c[7])
    same(a, e["speed_noise_free"], c[0] + " speed")
    same(b, e["density_min_noise_free"], c[0] + " density")
    for col, sc in ((8, 1), (9, 2)):
        v = nums(c[col])
        for x, o in zip(v[:3], O):
            same(x, t[sc]["wrong"][o], "%s wrong scale %d" % (c[0], sc))
        same(v[3], t[sc]["rows_lost"], "%s lost scale %d" % (c[0], sc))
    assert (c[10] == "yes") == s["works"], c
print("REPORT.md, table of all sets: %d numbers, %d differ" % tuple(n))

# ------------------------------------------------ REPORT.md, all test rows
i = [k for k, l in enumerate(A) if l.startswith("| set | clock | why | variant |")][0]
k = i + 2
rows = 0
while A[k].startswith("|"):
    c = cells(A[k])
    s = RC[c[0]]
    t = [q for q in s["tests"] if abs(q["clock"] - float(c[1])) < 1e-9 and q["variant"] == c[3] and q["noise_scale"] == float(c[4])]
    assert len(t) == 1, c
    t = t[0]
    w = "%s %s %s %s" % (c[0], c[1], c[3], c[4])
    same(c[5], t["slots_read"], w + " slots")
    v = nums(c[6])
    same(v[0], t["rows_lost"], w + " lost")
    same(v[1], t["slots_lost"], w + " slots lost")
    for col, key in ((7, "wrong"), (8, "F"), (9, "lowest_right")):
        for x, o in zip(nums(c[col]), O):
            same(x, t[key][o], w + " " + key + " " + o)
    v = nums(c[10])
    same(v[0], t["speed_with_noise"], w + " speed")
    same(v[1], t["density_min_with_noise"], w + " density")
    k += 1
    rows += 1
print("REPORT.md, with the table of all test rows (%d rows): %d numbers, %d differ" % (rows, n[0], n[1]))

# ------------------------------------------------ REPORT.md, tuning tables
name = None
cnt = 0
for l in A:
    m = re.match(r"^\*\*([A-Z0-9]+-[MG]-\d\d)\*\* \(arm", l)
    if m:
        name = m.group(1)
    if l.startswith("## 6"):
        break
    if name and re.match(r"^\| 0\.\d{3}", l):
        c = cells(l)
        s = RC[name]
        e = [q for q in s["clocks"] if abs(q["clock"] - float(nums(c[0])[0])) < 1e-9][0]
        w = "%s %s" % (name, c[0])
        same(c[1], e["read_end"], w + " read end")
        v = nums(c[2])
        # sizes: the driver takes arm B alone, I take both arms (difference up to 8e-6): only looked at
        same(v[0], e["size0"], w + " size0")
        same(v[1], e["size1"], w + " size1")
        same(c[3], e["angle_deg"], w + " angle")
        same(c[4], e["wave_unequal"], w + " wave")
        for col, key in ((5, "margin"), (6, "F"), (7, "wrong_tuning")):
            for x, o in zip(nums(c[col]), O):
                same(x, e[key][o], w + " " + key + " " + o)
        v = nums(c[8])
        same(v[0], e["speed_noise_free"], w + " speed")
        same(v[1], e["density_min_noise_free"], w + " density")
        v = nums(c[9])
        same(v[0], e["speed_with_noise"], w + " speed with noise")
        same(v[1], e["density_min_with_noise"], w + " density with noise")
        n[0] += 1
        if (c[10] == "yes") != e["admissible"]:
            n[1] += 1
            bad.append((w, c[10], e["admissible"]))
        cnt += 1
print("REPORT.md, with the tuning tables (%d clocks): %d numbers, %d differ" % (cnt, n[0], n[1]))
a0 = list(n)

# ------------------------------------------------ REPORT_B.md, B1
k = [q for q, l in enumerate(B) if l.startswith("| design and source of the row |")][0] + 2
while B[k].startswith("|"):
    c = cells(B[k])
    m = re.search(r"P6[ND]-[MG]", c[0])
    if m:
        s = RC[m.group(0)]
        e = s["clocks"][0]
        t = [q for q in s["tests"] if q["variant"] == ""][0]
        w = s["name"]
        v = nums(c[1])
        same(v[0], e["size0"], w + " size0")
        same(v[1], e["size1"], w + " size1")
        same(c[2], e["angle_deg"], w + " angle")
        same(c[3], e["wave_unequal"], w + " wave")
        same(c[4], e["margin"]["SUM"], w + " margin")
        for x, o in zip(nums(c[5]), O):
            same(x, t["F"][o], w + " F " + o)
        for x, o in zip(nums(c[6])[:3], O):
            same(x, t["wrong"][o], w + " wrong " + o)
        same(nums(c[7])[0], t["rows_lost"], w + " lost")
        v = nums(c[8])
        same(v[0], e["speed_noise_free"], w + " speed")
        same(v[1], t["speed_with_noise"], w + " speed with noise")
    k += 1
k = [q for q, l in enumerate(B) if l.startswith("| set | cells, steps per half period | wave |")][0] + 2
while B[k].startswith("|"):
    c = cells(B[k])
    s = RC[c[0]]
    var = {"198, 800": "twice the cells", "99, 800, same noise as in the table": "half the time step", "198, 1600, same noise as the row above": "twice the cells, half the time step of that grid"}[c[1]]
    t = [q for q in s["tests"] if q["variant"] == var][0]
    for x, o in zip(nums(c[3]), O):
        same(x, t["F"][o], "%s %s F %s" % (c[0], var, o))
    same(nums(c[4])[0], t["rows_lost"], "%s %s lost" % (c[0], var))
    same(c[5].replace(",", ""), t["slots_read"], "%s %s slots" % (c[0], var))
    k += 1
for l in B:
    if l.startswith("- F of the 8 tuning pairs"):
        for part in l.split(":")[1].split(";"):
            m = re.search(r"P6[ND]-[MG]", part)
            for x, o in zip(nums(part.replace(m.group(0), "")), O):
                same(x.rstrip("."), RC[m.group(0)]["clocks"][0]["F"][o], m.group(0) + " tuning F " + o)
    if l.startswith("- Lowest right decision of the test rows"):
        for part, w in zip(l.split(":")[1].split(";"), ("P6N-M", "P6N-G", "P6D-M", "P6D-G")):
            for x, o in zip(nums(part), O):
                same(x, [q for q in RC[w]["tests"] if q["variant"] == ""][0]["lowest_right"][o], w + " lowest right " + o)
print("REPORT_B.md, tables of B1: %d numbers, %d differ" % (n[0] - a0[0], n[1] - a0[1]))
a0 = list(n)

# ------------------------------------------------ REPORT_B.md, tables of the rates (section 8)
R = {}
for e in SB["B2"]:
    for r in e["rows"]:
        R[(e["law"], "%.2f" % e["friction_ps"], "%g" % e["R_ohm_um"], e["source_end"], round(r["p"], 2))] = r
P = [0.0, 0.10, 0.13, 0.16, 0.20, 0.24, 0.28, 0.32, 0.36]
heads = [q for q, l in enumerate(B) if l.startswith("| law, ps, R | p 0 |")]
off = []
for k, end in zip(heads, ("density", "both")):
    for l in B[k + 2:k + 12]:
        c = cells(l)
        law, rest = c[0].split(" ")[0], c[0].split(" ", 1)[1]
        ps, Rr = [q.strip() for q in rest.split(",")]
        for p, cell in zip(P, c[1:]):
            v = nums(cell)
            r = R[(law, ps, Rr, end, p)]
            # the driver prints the matrix rate; mine: slope, or two / three powers where the wave is not in step
            best = min((r["rate_per_ps"], r["rate_two_powers"], r["rate_three_powers_sine_start"]), key=lambda q: abs(q - float(v[0])))
            n[0] += 1
            d = abs(best - float(v[0]))
            off.append((d, law, ps, Rr, end, p, float(v[0]), r["rate_counted"]))
            if d > 0.00055:
                n[1] += 1
                bad.append((" ".join((law, ps, Rr, end, "p %.2f" % p)), v[0], best))
            if len(v) > 1 and p > 0:
                same(v[1], r["umax"], " ".join((law, ps, Rr, end, "p %.2f speed" % p)))
print("REPORT_B.md, the two tables of the rates of B2: %d numbers, %d differ" % (n[0] - a0[0], n[1] - a0[1]))
a0 = list(n)
# table of the onsets: main numbers against my own onset from the nine pumps
k = [q for q, l in enumerate(B) if l.startswith("| law | friction | R | **onset p, density kept**")][0] + 2
print("onsets: printed (driver, refined) | mine from the nine pumps of the table")
while B[k].startswith("|"):
    c = cells(B[k])
    q = [[e for e in SB["B2"] if (e["law"], "%.2f ps" % e["friction_ps"], "%g" % e["R_ohm_um"], e["source_end"]) == (c[0], c[1], c[2], end)][0]["onset_p"] for end in ("density", "both")]
    print("   %s %s %5s | %-60s | %-20s || %s | %s" % (c[0], c[1], c[2], c[3], c[5], q[0] and round(q[0], 4), q[1] and round(q[1], 4)))
    k += 1
# ------------------------------------------------ REPORT_B.md, B3
M3 = {(e["cell"], e["law"]): e for e in SB["B3"]}
k = [q for q, l in enumerate(B) if l.startswith("| cell | quantity | scale of the voltages |")][0] + 2
while B[k].startswith("|"):
    c = cells(B[k])
    cell = {"run B": "run_B", "cell W": "cell_W"}[c[0]]
    for col, law in ((3, "M"), (6, "G")):
        v = nums(c[col])
        e = M3[(cell, law)]
        w = "%s %s %s x %s" % (cell, law, c[1], c[2])
        if c[1] == "rate":
            r = [q for q in e["rates"] if abs(q["scale"] - float(c[2])) < 1e-9][0]
            same(v[0], r["rate_counted"], w)
            if len(v) > 1:
                same(v[1], r["umax"], w + " speed")
        else:
            r = [q for q in e["one_slot"] if abs(q["scale"] - float(c[2])) < 1e-9][0]
            same(v[0], r["gain_largest"], w)
            same(v[1], r["gain_smallest"], w)
    k += 1
print("REPORT_B.md, table of run B and cell W: %d numbers, %d differ" % (n[0] - a0[0], n[1] - a0[1]))
print("\nall together: %d numbers of the printed tables compared, %d differ:" % tuple(n))
for b in bad:
    print("   ", b)
off.sort(reverse=True)
print("largest distances of a printed rate of B2 from the nearest of my three estimates:", [(round(o[0], 5),) + o[1:] for o in off[:4]])
