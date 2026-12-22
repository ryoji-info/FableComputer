# -*- coding: utf-8 -*-
"""Rebuilds Tables B7, B8 and B9 of the paper and the tables of the single pumped cell from the stored counts and results.
usage: paper_tables.py            rebuild them and compare with tables.md
       paper_tables.py --write    write tables.md again
Reads recount.json (recount.py), sum_levels.json (sum_levels.py) and the results of the single cell in out/, with
more pump depths near the onset from ends/fine/.  Standard library only.

Onset of one cell = the pump depth at which the growth rate passes zero, taken between the last depth that clearly decays (rate below -0.001) and the next one
that grows.  With the density kept very small waves can give a stray positive rate at a low depth (README.md, "Problems on the way"); this rule passes over it."""
import json
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))


def J(*p):
    """a stored result.  An onset (cell_onset2_*) also gets the pump depths that were run in between later (ends/fine); every depth once"""
    d = json.load(open(os.path.join(HERE, *p), encoding="utf-8")); a = "/".join(p).replace("\\", "/").split("/")
    if a[-1].startswith("cell_onset2_") and a[1] != "fine":
        old = a[0] == "out" or a[1] == "grids"; a = a[2:] if a[1] == "grids" else a[1:]
        f = os.path.join(HERE, "ends", "fine", *(["as_out"] if old and a[0] != "third" else []), *a)
        if os.path.exists(f):
            have = {(x.get("form"), round(x["p"], 6)) for x in d["rows"]}; d["rows"] += [x for x in json.load(open(f, encoding="utf-8"))["rows"] if (x.get("form"), round(x["p"], 6)) not in have]
    return d


FORMS = ("as stored", "density", "pressure")
C = {(r["form"], r["code"], r["job"]): r for r in J("recount.json")}
SL = J("sum_levels.json")
out = []


# ------------------------------------------------------------------------------------------------ Tables B7 and B8
def entry(form, code, jobs, nA):
    t = [C[(form, code, j)]["noise"][str(nA)] for j in jobs]
    assert not any(x["dead"] for x in t) and not any(x["wrong"][k] for x in t for k in ("CARRY gate", "CARRY f1", "CARRY f2", "OR gate"))
    w = [sum(x["wrong"]["SUM " + k] for x in t) for k in ("gate", "f1", "f2")]
    return "%d / %d / %d; %.1f %%" % (*w, 100 * (1 - max(x["umax"] for x in t) / 0.429)), sum(x["slots"] for x in t)


ROWS = [  # depth, code; grid, job files, noise levels (0 none, 1 thermal, 2 twice thermal)
    ("0.1259", "first; MC99", ["ha1_x0.85_f0"], (0, 1, 2)), ("0.1259", "first; MC99", ["r11_ha1_x0.85_f0_s64"], (1, 2)),
    ("0.1259", "second; RM240", ["A_n0_p0.1259"], (0,)), ("0.1259", "second; RM240", ["A_th_p0.1259"], (1,)),
    ("0.1407", "first; MC99", ["ha1_x0.95_f0"], (0,)), ("0.1407", "first; MC99", ["ha1_x0.95_f0", "ha1x_x0.95_f0_s12"], (1, 2)),
    ("0.1407", "first; MC99", ["r11_ha1_x0.95_f0_s64"], (1, 2)), ("0.1407", "first; MC99", ["r11_ha1long_x0.95_f0"], (1, 2)),
    ("0.1407", "first; MC159", ["ha1_x0.95_f0_MC159_n2_2"], (0, 1, 2)), ("0.1407", "first; MC159", ["r11_ha1_x0.95_f0_MC159_s16"], (1, 2)),
    ("0.1407", "second; RM240", ["A_n0_p0.1407"], (0,)), ("0.1407", "second; RM240", ["A_th_p0.1407_a", "A_th_p0.1407_b"], (1,)),
    ("0.1407", "second; RM240", ["A_2th_p0.1407_a"], (2,)), ("0.1407", "second; RM360", ["A_n0_p0.1407_RM360"], (0,)),
    ("0.1555", "first; MC99", ["ha1_x1.05_f0"], (0,)), ("0.1555", "first; MC99", ["ha1_x1.05_f0", "ha1x_x1.05_f0_s12"], (1, 2)),
    ("0.1555", "first; MC99", ["r11_ha1_x1.05_f0_s64"], (1, 2)),
    ("0.1555", "second; RM240", ["A_n0_p0.1555"], (0,)), ("0.1555", "second; RM240", ["A_th_p0.1555"], (1,)), ("0.1555", "second; RM240", ["A_2th_p0.1555"], (2,))]
out += ["# Tables B7, B8 and B9 of Part V, and the single pumped cell", "", "Written by `paper_tables.py` from the stored results. All numbers are results of the model; counts are counts, not rates.", "",
        "## Table B7. The half adder with the right number of conditions at the source end", "",
        "Wrong SUMs at the gate / after one / after two followers, and the margin: how far the largest fluid speed stays below the ceiling 0.429. No CARRY and no OR was wrong. \"Earlier runs\": the runs as published, with both conditions at all times.", "",
        "| depth | code; grid | noise; slots | earlier runs | density kept | pressure kept |", "|---|---|---|---|---|---|"]
for p, g, jobs, levels in ROWS:
    for nA in levels:
        e = [entry(f, g.split(";")[0], jobs, nA) for f in FORMS]
        assert len({n for _, n in e}) == 1
        out.append("| %s | %s | %s; %d | %s |" % (p, g, ("none", "thermal", "twice")[nA], e[0][1], " | ".join(x for x, _ in e)))
for p in ("0.1259", "0.1407", "0.1555"):
    for code, g in (("first", "first; MC99"), ("second", "second; RM240")):
        v = [SL["lowest/%s/%s/%s" % (p, f, code)] for f in FORMS]; assert len({x["slots"] for x in v}) == 1
        out.append("| %s | %s | lowest SUM; %d | %s |" % (p, g, v[0]["slots"], " | ".join(("%.2f" % x["lowest"]).replace("-", "\u2212") for x in v)))
out += ["", "## Table B8. The depth scan with the right number of conditions at the source end", "", "First code, MC99, 16 rows with thermal noise (256 slots) per depth. Entries as in Table B7. Without noise no output was wrong.", "",
        "| depth × onset | depth | earlier runs (Table B5) | density kept | pressure kept |", "|---|---|---|---|---|"]
for i in range(13):
    x = 0.8 + 0.025 * i; j = "r11_scan_x%.3f_f0" % x
    e = [entry(f, "first", [j], 1) for f in FORMS]; assert {n for _, n in e} == {256}
    assert all(sum(C[(f, "first", j)]["noise"]["0"]["wrong"].values()) == 0 for f in FORMS)
    out.append("| %.3f | %.4f | %s |" % (x, C[("as stored", "first", j)]["p"], " | ".join(v for v, _ in e)))


# ------------------------------------------------------------------------------------------------ onset of one cell, also for Table B9
def onset(rows, key):
    r = sorted((x["p"], x[key]) for x in rows if x[key] == x[key])
    last = max(i for i, (p, g) in enumerate(r) if g < -0.001)
    for (p0, g0), (p1, g1) in zip(r[last:], r[last + 1:]):
        if g1 >= 0:
            return p0 - g0 * (p1 - p0) / (g1 - g0)


def cell(code, form, name, key):
    if code == "third":
        return "%.4f" % onset([r for r in J("out", code, name)["rows"] if r["form"] == form], key)
    f = os.path.join("out", code, form, name)
    return "%.4f" % onset(J(f)["rows"], key) if os.path.exists(os.path.join(HERE, f)) else "not run"


BOTH = ("both", "density", "pressure")
FOUR, WAY = ("both", "both_end", "density", "pressure"), {"both": "as stored"}
CONTROL = [  # the rows of Table B7 that were also run as a control (form both_end)
    ("0.1259", "first; MC99", ["ha1_x0.85_f0"], (0, 1, 2)), ("0.1259", "second; RM240", ["A_n0_p0.1259"], (0,)), ("0.1259", "second; RM240", ["A_th_p0.1259"], (1,)),
    ("0.1407", "first; MC99", ["ha1_x0.95_f0"], (0,)), ("0.1407", "first; MC99", ["ha1_x0.95_f0", "ha1x_x0.95_f0_s12"], (1, 2)),
    ("0.1407", "second; RM240", ["A_n0_p0.1407"], (0,)), ("0.1407", "second; RM240", ["A_th_p0.1407_a", "A_th_p0.1407_b"], (1,)),
    ("0.1407", "second; RM240", ["A_2th_p0.1407_a"], (2,)), ("0.1407", "second; RM360", ["A_n0_p0.1407_RM360"], (0,)),
    ("0.1555", "first; MC99", ["ha1_x1.05_f0"], (0,)), ("0.1555", "first; MC99", ["ha1_x1.05_f0", "ha1x_x1.05_f0_s12"], (1, 2)),
    ("0.1555", "second; RM240", ["A_n0_p0.1555"], (0,)), ("0.1555", "second; RM240", ["A_th_p0.1555"], (1,)), ("0.1555", "second; RM240", ["A_2th_p0.1555"], (2,))]
assert {j for *_, jobs, _ in CONTROL for j in jobs} == {j for f, _, j in C if f == "both_end"}
out += ["", "## Table B9. What the number of conditions does alone", "",
        "\"Earlier runs\": as published, both conditions at all times, as in all other runs of the paper. \"Control\" (form `both_end`): both conditions at all times too, but set at x = 0 with the formulas of the new forms. "
        "From the first to the second only the place and the way of setting them change; from the control to the last two columns only their number. Onset: the pump depth from which one cell rings by itself (table below, start 0.002). Other entries as in Table B7.", "",
        "| depth | code; grid | noise; slots | earlier runs | control | density kept | pressure kept |", "|---|---|---|---|---|---|---|"]
for c, n, key in (("first", "MC99", "rate"), ("first", "MC159", "rate"), ("second", "RM240", "g_late"), ("second", "RM360", "g_late")):
    out.append("| onset | %s; %s | – | %s |" % (c, n, " | ".join(cell(c, f, "cell_onset2_%s.json" % n, key) for f in FOUR)))
for p, g, jobs, levels in CONTROL:
    for nA in levels:
        e = [entry(WAY.get(f, f), g.split(";")[0], jobs, nA) for f in FOUR]; assert len({n for _, n in e}) == 1
        out.append("| %s | %s | %s; %d | %s |" % (p, g, ("none", "thermal", "twice")[nA], e[0][1], " | ".join(x for x, _ in e)))
for p in ("0.1259", "0.1407", "0.1555"):
    for code, g in (("first", "first; MC99"), ("second", "second; RM240")):
        v = [SL["lowest/%s/%s/%s" % (p, WAY.get(f, f), code)] for f in FOUR]; assert len({x["slots"] for x in v}) == 1
        out.append("| %s | %s | lowest SUM; %d | %s |" % (p, g, v[0]["slots"], " | ".join(("%.2f" % x["lowest"]).replace("-", "\u2212") for x in v)))

# ------------------------------------------------------------------------------------------------ the single pumped cell
out += ["", "## Onsets of one pumped cell", "",
        "Pump depth from which a cell rings by itself. \"0.000001\": a wave of a millionth, the pump rising over 40 time units, growth per carrier period from the 20th period on; with the density kept only the third program's, with the switch at the source end spread over a fluid speed of 0.01 (`forms.py`, `width`), because no other run of this form follows so small a wave (`ends.md`, *The size of the wave*). "
        "\"0.002\": a wave of 0.002, the pump at full depth from the start, growth from 200 to 315 time units; from pump depths 0.0025 apart and, around the onset, 0.0005 apart. With the density kept the onset depends on the size of the wave (`ends.md`).", "",
        "| program; grid cells | start | both at all times | density kept | pressure kept | control |", "|---|---|---|---|---|---|"]
for n in (99, 159, 239):
    out.append("| first; %d | 0.000001 | " % n + " | ".join(cell("first", f, "cell_onset_MC%d.json" % n, "rate") if f != "density" else "–" for f in BOTH) + " | – |")
for n in (105, 210):
    out.append("| third; %d | 0.000001 | " % n + " | ".join(cell("third", f, "cell_onset_N%d%s.json" % (n, "_w0.01" if f == "density" else ""), "rate") for f in BOTH) + " | – |")
for n in (99, 159):
    out.append("| first; %d | 0.002 | " % n + " | ".join(cell("first", f, "cell_onset2_MC%d.json" % n, "rate") for f in BOTH + ("both_end",)) + " |")
for n in (240, 360):
    out.append("| second; %d | 0.002 | " % n + " | ".join(cell("second", f, "cell_onset2_RM%d.json" % n, "g_late") for f in BOTH + ("both_end",)) + " |")
for n in (105, 210):
    out.append("| third; %d | 0.002 | " % n + " | ".join(cell("third", f, "cell_onset2_N%d.json" % n, "rate") for f in BOTH) + " | – |")
out += ["", "The third program sets its conditions at x = 0 in all its forms, so it needs no control. One more test of the place, in the second code alone (form `both_mirror`): Part V's own step, both conditions at all times, with "
        "one change: the ghost cell holds 2 H0 − h instead of H0, h being the density of the first cell, so that the density half-way between them, at x = 0, is H0. Its onset is %s on 240 and %s on 360 grid cells." % tuple(
            cell("second", "both_mirror", "cell_onset2_RM%d.json" % n, "g_late") for n in (240, 360))]

NAME = dict(both="both at all times", density="density kept", pressure="pressure kept", both_end="control: both at all times, set at x = 0")
DEPTHS = (0.1407, 0.1481, 0.156, 0.1635, 0.1783)
out += ["", "## The state of one pumped cell under a steady pump", "",
        "From a start of +0.002. Each entry: size of the wave at the drain, as a part of the rest density (mean of the last 20 carrier periods); its phase in degrees at the end; largest fluid speed of the run. "
        "Last column: the share of the last carrier period in which fluid flows out of the source end, smallest to largest over these depths. A size below 0.01 has no phase here: the cell does not ring.", "",
        "| program; grid cells | form | " + " | ".join("%.4f" % p for p in DEPTHS) + " | outflow |", "|---|---|" + "---|" * (len(DEPTHS) + 1)]
same, turns = [], []


def pairs(rows, turn):
    """runs at the same depth that differ only by the sign of the start wave or of the input bit: difference of the two sizes, and of the two phases from turn"""
    return [(abs(x["Zabs"] - y["Zabs"]), abs((x["phase_deg"] - y["phase_deg"] - turn + 180) % 360 - 180))
            for x in rows for y in rows if x["seed"] > 0 and y["seed"] == -x["seed"] and x["p"] == y["p"] and x["Zabs"] > 0.01]


def state(label, form, rows, um):
    c = []
    for p in DEPTHS:
        r = [x for x in rows if abs(x["p"] - p) < 1e-9 and x["seed"] > 0]
        if not r:
            c.append("–"); continue
        z = sum(r[0]["Zabs_per_period"][-20:]) / 20
        c.append("%.3f; %s; %.3f" % (z, "%.1f°" % r[0]["phase_deg"] if z > 0.01 else "–", r[0][um]))
    o = [100 * x["source_out_share"] for x in rows]
    out.append("| %s | %s | %s | %.0f to %.0f %% |" % (label, form, " | ".join(c), min(o), max(o)))
    same.extend(pairs(rows, 0))


for n, forms in ((99, ("both", "density", "pressure", "both_end")), (159, ("density", "pressure", "both_end"))):
    for f in forms:
        state("first; %d" % n, NAME[f], J("out", "first", f, "cell_states_MC%d.json" % n)["rows"], "umax_whole_run")
for f in BOTH + ("both_end",):
    state("second; 240", NAME[f], J("out", "second", f, "cell_states_RM240.json")["rows"], "umax_whole_run")
for n in (105, 210, 420):
    for f in BOTH:
        state("third; %d" % n, NAME[f], [r for r in J("out", "third", "cell_states_N%d.json" % n)["rows"] if r["form"] == f], "umax")
for f in ("density", "pressure"):
    state("first; 99", NAME[f] + ", stress left to decay", J("out", "first", f + "_memory", "cell_states_MC99.json")["rows"], "umax_whole_run")
for code, f, n in (("first", "density", "MC99"), ("first", "pressure", "MC99"), ("second", "pressure", "RM240")):
    turns.extend(pairs(J("out", code, f, "cell_pair_%s.json" % n)["rows"], 180))
out += ["", "The third program overshoots by about 10 % in speed where a steep front leaves through the source end; its largest speeds are not used in the paper. \"Stress left to decay\" is the way of Part VI's wrapper (README.md).",
        "", "One input bit (0.0197, the first slot) chooses the state: a bit of the other sign gives the other state. In the %d pairs of runs in which the cell rings (first code, both new forms; second code, pressure kept) the two sizes differ by at most %.4f and the two phases by 180° to within %.2f°." % (
            len(turns), max(a for a, _ in turns), max(b for _, b in turns)),
        "The sign of the small start wave does not choose it: from +0.002 and -0.002 the cell reaches the same state at 0.1560 (%d pairs; sizes equal to %.0e, phases to %.0e degrees)." % (
            len(same), max(a for a, _ in same), max(b for _, b in same))]
ax = {f: J("out", "first", f, "cell_axis_MC99.json") for f in BOTH}
out += ["", "Best input phase of one gated cell (first code, 99 grid cells, depth 0.1337): %s." % "; ".join("%s %.1f°" % (NAME[f], ax[f]["axis_deg"]) for f in BOTH)]

text = "\n".join(out) + "\n"
fn = os.path.join(HERE, "tables.md")
if sys.argv[1:] == ["--write"]:
    open(fn, "w", encoding="utf-8", newline="\n").write(text); print("tables.md written, %d lines" % len(out))
else:
    have = open(fn, encoding="utf-8", newline="").read()
    print("tables.md: rebuilt from the stored results, %s (%d lines)" % ("equal" if have == text else "DIFFERENT", len(out)))
    if have != text:
        for a, b in zip(have.split("\n"), text.split("\n")):
            if a != b:
                print("   stored :", a); print("   rebuilt:", b)
        sys.exit(1)
