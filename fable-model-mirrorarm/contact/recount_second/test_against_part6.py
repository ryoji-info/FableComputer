# -*- coding: utf-8 -*-
"""My reader on the rows of the second code that Part VI's package stores, against the numbers PRINTED in Part VI's text (typed in from part6.md).
Shows that reader.py reads as Part VI reads, before it is used on the new rows.  Reads the package only."""
import json
import os
import sys

import numpy as np

import reader as R

PKG = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate"))
bad = n = 0


def load(*p):
    return json.load(open(os.path.join(PKG, *p), encoding="utf-8"))


def rows(*p):
    out = {}
    for r in load(*p)["rows"]:
        z = np.array(r["Z"], float); out[r["group"], r["kind"], r["row"], r["arm"]] = (z[..., 0] + 1j * z[..., 1], r["umax"])
    return out


def same(name, value, printed):
    """printed: the text of the number as it stands in Part VI; the value must round to it"""
    global bad, n
    dec = len(printed.split(".")[1]) if "." in printed else 0
    ok = abs(round(value, dec) - float(printed)) < 1e-9 or abs(value - float(printed)) <= 0.5 * 10 ** -dec * (1 + 1e-9)
    n += 1; bad += not ok
    if not ok:
        print("DIFFERS  %-60s mine %.6f  printed %s" % (name, value, printed))


def tune(D, g):
    """rules 3 to 8 on the noise-free pair and the 8 thermal tuning pairs of group g"""
    nf = [D[g, "nf", r, "A"] for (gg, k, r, a) in D if gg == g and k == "nf" and a == "A"][0], [D[g, "nf", r, "B"] for (gg, k, r, a) in D if gg == g and k == "nf" and a == "B"][0]
    th = sorted(r for (gg, k, r, a) in D if gg == g and k == "th" and a == "A"); assert len(th) == 8
    P = [(D[g, "th", r, "A"], D[g, "th", r, "B"]) for r in th]; ends = []
    for j in range(5):
        ax = R.axes(nf[0][0][:, j], nf[1][0][:, j]); x = R.read_level(ax, (nf[0][0][:, j], nf[1][0][:, j]), [(a[0][:, j], b[0][:, j]) for a, b in P]); ends.append(dict(x, ax=ax))
    j, f = R.choose_read_end(ends)
    return dict(j=j, ax=ends[j]["ax"], x=ends[j], nf=(nf[0][0][:, j], nf[1][0][:, j]), speed=max(q[1] for p in P for q in p), speed0=max(nf[0][1], nf[1][1]), f=f[j])


def test(D, g, kind, t):
    rr = sorted(r for (gg, k, r, a) in D if gg == g and k == kind and a == "A"); P = [(D[g, kind, r, "A"], D[g, kind, r, "B"]) for r in rr]; j = t["j"]
    x = R.read_level(t["ax"], t["nf"], [(a[0][:, j], b[0][:, j]) for a, b in P])
    return dict(x, speed=max(q[1] for p in P for q in p), rows=rr)


arm = rows("phase", "r3", "runs", "arm_A.json"); ct = rows("control", "second", "tune.json"); ct.update(rows("control", "second", "test.json"))

# ---------------------------------------------------------------- final design, both conditions (Sections 6.4 and 6.5, Table 5, Tables B4 and B5)
t = tune(arm, "G09"); ax = t["ax"]
same("final: read end", R.READ_ENDS[t["j"]], "42.864")
same("final: axis SUM", np.degrees(ax["SUM"]["theta"]), "-4.45"); same("final: c SUM", ax["SUM"]["c"], "0.1861"); same("final: axis CARRY", np.degrees(ax["CARRY"]["theta"]), "355.5"); same("final: axis OR", np.degrees(ax["OR"]["theta"]), "355.5")
same("final: c CARRY", ax["CARRY"]["c"], "0.0476"); same("final: c OR", ax["OR"]["c"], "-0.3246")
for o, p in zip(R.OUTPUTS, ("0.1861", "0.1861", "0.1858")):
    same("final: margin " + o, ax[o]["m"], p)
for o, p in zip(R.OUTPUTS, ("12.22", "10.97", "10.96")):
    same("final: F tuning " + o, t["x"]["F"][o], p)
same("final: speed tuning", t["speed"], "0.355"); same("final: speed noise-free", t["speed0"], "0.341")
w = R.waves(*t["nf"])
for k, p in (("size0", "0.415"), ("size1", "0.347"), ("angle_deg", "58"), ("wave_unequal", "0.372")):
    same("final, Table 5: " + k, w[k], p)
found = []
for kind, wrong, low, F, sp in (("th", (0, 0, 0), ("0.72", "0.77", "0.75"), ("11.82", "12.06", "12.04"), "0.357"), ("th2", (0, 0, 0), ("0.44", "0.47", "0.44"), ("5.57", "6.16", "6.15"), "0.375"),
                                ("th3", (1, 0, 0), ("0.20", "0.24", "0.11"), ("3.87", "3.65", "3.65"), "0.383"), ("th4", (2, 0, 3), ("0.01", "0.24", "0.09"), ("2.99", "2.93", "2.93"), "0.402")):
    x = test(arm, "D1_test", kind, t)
    for i, o in enumerate(R.OUTPUTS):
        same("final %s wrong %s" % (kind, o), x["wrong"][o], str(wrong[i])); same("final %s lowest %s" % (kind, o), x["lowest"][o], low[i]); same("final %s F %s" % (kind, o), x["F"][o], F[i])
    same("final %s speed" % kind, x["speed"], sp); same("final %s slots" % kind, x["slots"], {"th": "1024", "th2": "1024", "th3": "512", "th4": "512"}[kind])
    found += [(kind, x["rows"][q["row"]], q["slot"], tuple(q["inputs"]), q["output"]) for q in x["where"]]
want = {("th3", 216, 4, (1, 0), "SUM"), ("th4", 309, 5, (0, 0), "SUM"), ("th4", 314, 2, (0, 1), "SUM"), ("th4", 304, 1, (0, 0), "OR"), ("th4", 317, 1, (0, 0), "OR"), ("th4", 331, 16, (0, 0), "OR")}
n += 1; bad += set(found) != want
print("wrong slots of the final design against Table B5:", "equal" if set(found) == want else ("DIFFERS", found))

# ---------------------------------------------------------------- the control without drift, both conditions (Table 5, Table B8)
for g, clk, s0, s1, an, un, m, F, sp in (("C1", "0.060", "0.268", "0.260", "36", "0.165", "0.082", ("7.0", "6.8"), "0.197"), ("C2", "0.080", "0.334", "0.340", "35", "0.204", "0.102", ("9.3", "8.8"), "0.238"),
                                         ("C3", "0.100", "0.390", "0.414", "34", "0.234", "0.117", ("11.5", "10.7"), "0.265"), ("C4", "0.120", "0.437", "0.480", "32", "0.254", "0.127", ("13.4", "13.0"), "0.292"),
                                         ("C5", "0.140", "0.479", "0.538", "30", "0.266", "0.133", ("15.1", "15.6"), "0.318")):
    t = tune(ct, g); w = R.waves(*t["nf"])
    for k, p in (("size0", s0), ("size1", s1), ("angle_deg", an), ("wave_unequal", un)):
        same("control %s: %s" % (clk, k), w[k], p)
    same("control %s: margin SUM" % clk, t["ax"]["SUM"]["m"], m); same("control %s: F SUM" % clk, t["x"]["F"]["SUM"], F[0]); same("control %s: F CARRY" % clk, t["x"]["F"]["CARRY"], F[1]); same("control %s: speed" % clk, t["speed"], sp)
same("control 0.140: read end", R.READ_ENDS[t["j"]], "42.864")
for kind, wrong, low, F, sp in (("th", 0, ("0.73", "0.78", "0.78"), ("14.79", "15.06", "15.04"), "0.318"), ("th2", 0, ("0.52", "0.56", "0.55"), ("7.19", "7.34", "7.33"), "0.326"),
                                ("th3", 0, ("0.46", "0.55", "0.34"), ("4.91", "4.89", "4.89"), "0.336"), ("th4", 0, ("0.26", "0.25", "0.12"), ("3.98", "3.84", "3.84"), "0.344")):
    x = test(ct, "T", kind, t)
    for i, o in enumerate(R.OUTPUTS):
        same("control %s wrong %s" % (kind, o), x["wrong"][o], "0"); same("control %s lowest %s" % (kind, o), x["lowest"][o], low[i]); same("control %s F %s" % (kind, o), x["F"][o], F[i])
    same("control %s speed" % kind, x["speed"], sp)

# ---------------------------------------------------------------- the right number of conditions at the source end (Table B10, second code)
den = rows("control", "source_rows", "second.json"); den.update(rows("control", "source_rows", "second_next.json")); pre = rows("control", "source_rows", "second_pressure.json")
for name, D, d, m, F, wrong, s1, s2, end in (("final, density", den, "D", "0.196", "10.9", (0, 0, 1, 7), "0.371", "0.374", "42.864"), ("final, pressure", pre, "D", "0.191", "10.9", (0, 0, 1, 5), "0.364", "0.368", "42.864"),
                                             ("control 0.140, density", den, "C", "0.145", "15.1", (0, 0, 0, 0), "0.405", "0.407", None), ("control 0.140, pressure", pre, "C", "0.142", "15.2", (0, 0, 0, 0), "0.376", "0.377", None),
                                             ("control 0.120, density", den, "N", "0.138", "13.3", (0, 0, 0, 1), "0.356", "0.365", "38.864")):
    t = tune(D, d + "_tune"); same(name + ": margin SUM", t["ax"]["SUM"]["m"], m); same(name + ": smaller F", t["f"], F); same(name + ": speed tuning", t["speed"], s1)
    same(name + ": wrong tuning", sum(t["x"]["wrong"].values()), "0")
    if end:
        same(name + ": read end", R.READ_ENDS[t["j"]], end)
    for i, kind in enumerate(("th", "th2", "th3", "th4")):
        x = test(D, d + "_test", kind, t); same("%s: wrong %s" % (name, kind), sum(x["wrong"].values()), str(wrong[i]))
        if not i:
            same(name + ": speed thermal test rows", x["speed"], s2)
print("%d numbers printed in Part VI compared, %d differ" % (n, bad))
sys.exit(bad > 0)
