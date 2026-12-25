# -*- coding: utf-8 -*-
"""Test of reader2.py on rows whose numbers are printed in Part VI (first code): Table 5 and Table B8 (control without
drift), Table B4 and Table B5 (final design at 3 and 4 times the thermal noise: rows WITH wrong outputs).
The rows are read from Part VI's package (read only).  The printed numbers are typed from part6.md."""
import os; import json
import numpy as np
import reader2 as R

P = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate"))


def load6(path):
    d = json.load(open(path, encoding="utf-8"))
    z = np.array(d["Zre"], float) + 1j * np.array(d["Zim"], float)
    rows = []
    for k, r in enumerate(d["job"]["rows"]):
        if z.shape[1:] != (5, 17):
            raise SystemExit("shape %s" % (z.shape,))
        t = r["tag"].split("_")
        rows.append(dict(desc=dict(r, arm="A" if "_A_" in r["tag"] else "B", pair=t[-1]), Z=z[k], ok=np.ones((5, 17), bool),
                         umax=d["umax"][k], hmin=float("nan"), lost=False, lost_at=None))
    return rows


bad = 0


def say(name, got, printed, digits):
    global bad
    eq = [round(float(g), n) == p for g, p, n in zip(got, printed, digits)]
    bad += sum(not e for e in eq)
    print("%-34s %s | printed %s | equal after rounding: %s" % (name, " ".join("%.4f" % g for g in got), printed, all(eq)))


# --- Table 5
tu = load6(P + r"\control\first\tune.json")
for r in tu:
    assert r["desc"]["bits"] == (R.A_BITS if r["desc"]["arm"] == "A" else R.B_BITS)
table5 = {0.06: (0.279, 0.262, 37, 0.173, 0.086, 6.8, 6.5, 0.215), 0.08: (0.352, 0.346, 37, 0.219, 0.109, 9.1, 9.9, 0.266),
          0.10: (0.414, 0.426, 35, 0.254, 0.127, 10.9, 12.5, 0.305), 0.12: (0.468, 0.497, 33, 0.278, 0.139, 14.0, 13.9, 0.346),
          0.14: (0.514, 0.559, 31, 0.293, 0.146, 16.7, 14.6, 0.385)}
for clock, pr in table5.items():
    rows = [r for r in tu if r["desc"]["tag"].startswith("C") and abs(r["desc"]["A"] - clock) < 1e-9]
    nf = R.pairs([r for r in rows if r["desc"]["noiseA"] == 0])[0]
    prs = R.pairs([r for r in rows if r["desc"]["noiseA"] > 0])
    ends, j = R.tune(nf, prs)
    s, c, cal = ends[j]["nf"]["sizes"], ends[j]["count"], ends[j]["nf"]["cal"]
    say("Table 5, clock %.3f, end %.3f" % (clock, ends[j]["read_end"]),
        (s["size0"], s["size1"], s["angle_deg"], s["wave_unequal"], cal["SUM"][2], c["F"]["SUM"], c["F"]["CARRY"], c["speed_with_noise"]),
        pr, (3, 3, 0, 3, 3, 1, 1, 3))
    print("      wrong", c["wrong"], "slots read", c["slots_read"])
frozen = (ends[j], j)                                         # the last clock, 0.140

# --- Table B8
te = load6(P + r"\control\first\test.json")
tableB8 = {1: (320, 0.81, 0.82, 0.83, 15.33, 15.68, 15.68, 0.390), 2: (160, 0.64, 0.66, 0.60, 7.31, 7.32, 7.32, 0.404),
           3: (512, 0.40, 0.49, 0.40, 5.27, 5.22, 5.22, 0.418), 4: (512, 0.01, 0.34, 0.14, 3.75, 3.83, 3.83, 0.439)}
e, j = frozen
for n, pr in tableB8.items():
    prs = R.pairs([r for r in te if round(r["desc"]["noiseA"] / 0.0038) == n])
    c = R.count(prs, j, e["nf"]["cal"], e["nf"]["v0"])
    say("Table B8, noise %d" % n, [c["slots_read"]] + [c["lowest_right"][o] for o in R.OUT] + [c["F"][o] for o in R.OUT] + [c["speed_with_noise"]],
        pr, (0, 2, 2, 2, 2, 2, 2, 3))
    print("      wrong", c["wrong"])

# --- Tables B4 and B5: the final design, frozen numbers from round 2's tuning rows (gridC.json, G09)
gr = [r for r in load6(P + r"\gain\r2\runs\grid\gridC.json") if r["desc"]["tag"].startswith("G09")]
nf = R.pairs([r for r in gr if r["desc"]["noiseA"] == 0])[0]
ends, j = R.tune(nf, R.pairs([r for r in gr if r["desc"]["noiseA"] > 0]))
c, cal = ends[j]["count"], ends[j]["nf"]["cal"]
say("Table 5, final design (point 9)", [ends[j]["nf"]["sizes"][k] for k in ("size0", "size1", "angle_deg", "wave_unequal")] +
    [cal["SUM"][2], c["F"]["SUM"], c["F"]["CARRY"], c["speed_with_noise"]], (0.426, 0.352, 60, 0.396, 0.198, 12.0, 11.5, 0.369), (3, 3, 0, 3, 3, 1, 1, 3))
print("      axes in degrees, thresholds, margins:", {o: (round(np.degrees(t[0]), 2), round(t[1], 4), round(t[2], 4)) for o, t in cal.items()},
      "| printed in Section 6.4: -2.63, 0.1981, 0.1980; 357.5, +0.0523, 0.1980; 357.5, -0.3439, 0.1979")
a12 = load6(P + r"\gain\r3\runs\p2\p2.json")
import collections
print("      tags in p2.json:", dict(collections.Counter(r["desc"]["tag"].rsplit("_", 1)[0] for r in a12)))
tableB4 = {3: (512, 0.10, 0.12, 0.19, 4.05, 3.95, 3.94, 0.411), 4: (512, 0.003, 0.12, 0.11, 3.07, 3.05, 3.05, 0.434)}
for n, pr in tableB4.items():
    rows = [r for r in a12 if round(r["desc"]["noiseA"] / 0.0038) == n and True]
    if not rows:
        print("no rows for", n)
        continue
    prs = R.pairs(rows)
    c = R.count(prs, j, cal, ends[j]["nf"]["v0"])
    say("Table B4, final design, noise %d" % n, [c["slots_read"]] + [c["lowest_right"][o] for o in R.OUT] + [c["F"][o] for o in R.OUT] + [c["speed_with_noise"]],
        pr, (0, 2 if n == 3 else 3, 2, 2, 2, 2, 2, 3))
    print("      wrong", c["wrong"], "| printed in Table 4:", {3: "0/0/0", 4: "1/3/0"}[n], "| wrong slots", c["wrong_slots"],
          "| printed in Table B5:", {3: "none", 4: "row 23 slot 12 CARRY; row 25 slot 8 SUM; row 28 slot 7 CARRY; row 31 slot 10 CARRY"}[n])
print("numbers that differ from the printed ones after rounding:", bad)
