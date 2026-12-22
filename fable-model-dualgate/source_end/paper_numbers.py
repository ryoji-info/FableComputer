# -*- coding: utf-8 -*-
"""Prints the numbers of Section 5.9 of the paper, and of the sentences elsewhere that point to it, each computed here from the stored results and written in the
paper's words.  (Tables B7 to B9: paper_tables.py; Table B10: ends_count.py.)
usage: paper_numbers.py
Reads count_part5.json and ends_count.json (the counts made with Part V's own readers), recount.json for the runs as published, sum_levels.json, results in
out/ and ends/, and the last lines of regression.log, count_part5.log and ends_count.log.  Needs numpy.  A claim that the results do not bear out stops the script."""
import json
import os
import re
import sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")                    # the paper's words hold signs that a Windows code page may lack
HERE = os.path.dirname(os.path.abspath(__file__))


def J(*p):
    """a stored result; the rows of an onset (cell_onset2_*) together with those at finer pump depths in ends/fine, if there are any"""
    d = json.load(open(os.path.join(HERE, *p), encoding="utf-8")); way = "/".join(p)
    if "cell_onset2_" in way:
        for a, b in (("out/third/", "third/"), ("ends/grids/third/", "third/"), ("out/", "as_out/"), ("ends/grids/", "as_out/"), ("ends/", "")):
            if way.startswith(a):
                f = os.path.join(HERE, "ends", "fine", b + way[len(a):]); break
        if os.path.exists(f):
            rows = {(x.get("form"), "%.4f" % x["p"]): x for x in json.load(open(f, encoding="utf-8"))["rows"]}; rows.update({(x.get("form"), "%.4f" % x["p"]): x for x in d["rows"]}); d["rows"] = list(rows.values())
    return d


last = lambda n: open(os.path.join(HERE, n), encoding="utf-8").read().strip().split("\n")[-1]
N, R, LOW = J("count_part5.json"), {(r["form"], r["code"], r["job"]): r for r in J("recount.json")}, J("sum_levels.json")
F = ("pressure", "density")                                  # both_end: the control, two conditions at all times set at x = 0
SAID = []                                                   # (place in the paper, the paper's words with the numbers of this script, what they come from)


def say(place, words, source):
    SAID.append((place, words, source))


def new(form, code, jobs, nA):
    """wrong SUMs at the gate, after one and after two followers; slots; margin in % of the ceiling 0.429.  nA: 0 no noise, 1 thermal, 2 twice thermal"""
    if form == "as stored":
        c = [R[(form, code, j)]["noise"][str(nA)] for j in jobs]
    else:
        c = [N["%s/%s/%s/%d" % (form, code, j, nA)] for j in jobs]
    assert sum(x["wrong"][k] for x in c for k in ("CARRY gate", "CARRY f1", "CARRY f2", "OR gate")) == 0 and not any(x["dead"] for x in c)
    return [sum(x["wrong"]["SUM " + k] for x in c) for k in ("gate", "f1", "f2")], sum(x["slots"] for x in c), 100 - 100 * max(x["umax"] for x in c) / 0.429


# the number of conditions
k = 0.01544 / 0.3356
for u, left, right in ((0.1, 2, 1), (-0.1, 1, 2), (0.0, 1, 1)):
    v = np.linalg.eigvals(np.array([[0, 1, 0], [0.240009 - u * u, 2 * u, -1], [k * u, -k, 0]])).real; v[abs(v) < 1e-12] = 0
    assert (v > 0).sum() == left and (v < 0).sum() == right
say("5.9", "At the source end two waves enter while fluid flows in, and one while it flows out; at the closed drain end one enters, and one condition is set there", "signs of the wave speeds; all states: count_conditions.log")
share = [x["source_out_share"] for c, f, n in (("first", "both", "states_MC99"), ("first", "density", "states_MC99"), ("first", "density", "states_MC159"), ("first", "density", "pair_MC99"), ("first", "pressure", "states_MC99"),
         ("first", "pressure", "states_MC159"), ("first", "pressure", "pair_MC99"), ("second", "both", "states_RM240"), ("second", "density", "states_RM240"), ("second", "pressure", "states_RM240"), ("second", "pressure", "pair_RM240"))
         for x in J("out", c, f, "cell_%s.json" % n)["rows"]]
assert 0.5 < min(share) and max(share) < 0.69
say("5.9", "about half to two thirds of the time", "share of the last carrier period with outflow at the source: %.0f to %.0f %% in %d runs of one cell" % (100 * min(share), 100 * max(share), len(share)))
# the half adder
new_runs = [v for q, v in N.items() if q.split("/")[0] in F]; slots = sum(v["slots"] for v in new_runs)
assert sum(v["wrong"][q] for v in new_runs for q in ("CARRY gate", "CARRY f1", "CARRY f2", "OR gate")) == 0 and not any(v["dead"] for v in new_runs)
say("5.9", "No CARRY was wrong in any of these runs, at any depth and noise level (%s slots in the two forms together)." % format(slots, ","), "count_part5.json, all %d cases" % len(new_runs))
S1, S2 = ["ha1_x0.95_f0", "ha1x_x0.95_f0_s12"], ["A_th_p0.1407_a", "A_th_p0.1407_b"]
w, m = {}, {}
for f in F + ("as stored",):
    for c, j in (("first", S1), ("second", S2)):
        w[f, c], n, m[f, c] = new(f, c, j, 1); assert n == 320
assert w["pressure", "first"] == w["pressure", "second"] == w["density", "first"] == [0, 0, 0] and w["density", "second"] == [0, 1, 1]
say("5.9", "At depth 0.1407 with thermal noise no SUM of 320 was wrong in either code with the pressure kept. With the density kept none was wrong in the first code and one in the second, in both followers but not at the gate.", "0.1407, thermal noise, jobs %s and %s" % (", ".join(S1), ", ".join(S2)))
ten = [w[f, c] for f in F for c in ("first", "second")]      # the cases of Table B7 for the abstract; those without the three errors come below
say("5.9", "stayed %.1f %% (first code) and %.1f %% (second code) below the ceiling with the pressure kept, and %.1f and %.1f %% with the density kept, against %.1f and %.1f %% in the earlier runs" % (
    m["pressure", "first"], m["pressure", "second"], m["density", "first"], m["density", "second"], m["as stored", "first"], m["as stored", "second"]), "the same runs")
x = (m["pressure", "first"] - m["pressure", "second"], m["density", "first"] - m["density", "second"], m["as stored", "second"] - m["as stored", "first"]); assert min(x[:2]) > x[2] > 0
say("5.9", "The margins of the two codes thus lie further apart than before", "%.1f points with the pressure kept and %.1f with the density kept (first code the larger), %.1f as published (second code the larger)" % x)
H1 = [new(f, c, j, 1) for f in F for c, j in (("first", ["ha1_x1.05_f0", "ha1x_x1.05_f0_s12"]), ("second", ["A_th_p0.1555"]))]; assert all(sum(x[0]) == 0 for x in H1)
A0 = [new(f, c, j, 1)[2] for f in F for c, j in (("first", S1), ("second", S2), ("first", ["r11_ha1_x0.95_f0_s64"]), ("first", ["r11_ha1long_x0.95_f0"]), ("first", ["ha1_x0.95_f0_MC159_n2_2"]), ("first", ["r11_ha1_x0.95_f0_MC159_s16"]),
                                                 ("first", ["r11_scan_x0.950_f0"]))]
A1 = [x[2] for x in H1] + [new(f, "first", [j], 1)[2] for f in F for j in ("r11_ha1_x1.05_f0_s64", "r11_scan_x1.050_f0")]
say("5.3", "the margins with thermal noise are %.1f to %.1f %% at 0.1407 and %.1f to %.1f %% at 0.1555" % (min(A0), max(A0), min(A1), max(A1)), "all rows of Tables B7 and B8 at these depths with thermal noise; the second code's over its grid cells")
L = {f: new(f, "first", ["r11_ha1_x0.95_f0_s64"], 1) for f in F}; Q = {f: new(f, "first", ["r11_ha1long_x0.95_f0"], 1) for f in F + ("as stored",)}
assert L["pressure"][:2] == ([0, 0, 0], 1024) and L["density"][:2] == ([0, 0, 1], 1024)
say("5.9", "none of 1,024 SUMs was wrong with the pressure kept, and one with the density kept, after two followers", "r11_ha1_x0.95_f0_s64, thermal noise")
assert {Q[f][1] for f in Q} == {2048} and Q["pressure"][0][2] == Q["as stored"][0][2]
say("5.9", "In its rows of 128 slots %d of 2,048 were wrong after two followers with the pressure kept, as in the earlier runs, and %d with the density kept" % (Q["pressure"][0][2], Q["density"][0][2]), "r11_ha1long_x0.95_f0, thermal noise")
a = {f: new(f, "second", ["A_th_p0.1259"], 1) for f in F + ("as stored",)}; a1 = {f: new(f, "first", ["ha1_x0.85_f0"], 1) for f in F}
assert {a[f][1] for f in a} == {128} and sum(a["as stored"][0]) == 0 and min(a1[f][0][2] for f in F) > 0
say("5.9", "%d of 128 after two followers with the pressure kept, and %d with the density kept" % (a["pressure"][0][2], a["density"][0][2]), "A_th_p0.1259 (second code, thermal noise); as published none")
r = {(f, i): new(f, "first", S1, 2)[0][i] / 320 / (new(f, "second", ["A_2th_p0.1407_a"], 2)[0][i] / 160) for f in F for i in (1, 2)}
say("5.3", "the first code saw them %.1f to %.1f times as often as the second after the first follower, and %.1f to %.1f times after the second" % tuple(g(r[f, i] for f in F) for i in (1, 2) for g in (min, max)),
    "wrong SUMs at 0.1407 with twice thermal noise, of 320 and of 160 slots")
rc = [new("both_end", "first", S1, 2)[0][i] / 320 / (new("both_end", "second", ["A_2th_p0.1407_a"], 2)[0][i] / 160) for i in (1, 2)]
assert all(round(min(r[f, i] for f in F), 1) <= round(v, 1) <= round(max(r[f, i] for f in F), 1) for i, v in zip((1, 2), rc))
say("5.3", "lies in the same ranges, at %.1f and %.1f times" % tuple(rc), "the same for the control")
q = [new(f, "second", ["A_th_p0.1259"], 1) for f in F + ("both_end",)]; assert all(x[1] == 128 for x in q)
say("5.4", "With the conditions set at the source end itself it saw them too, %d to %d of 128 after two followers" % (min(x[0][2] for x in q), max(x[0][2] for x in q)), "second code at 0.1259, thermal noise: the two new forms and the control")
low = [LOW["lowest/0.1407/density/%s" % c]["lowest"] for c in ("first", "second")]; assert max(abs(v) for v in low) < 0.025
say("5.3", "The weakest SUM at 0.1407 then lies at the decision line in both codes if the density is kept", "thermal noise: lowest SUM after two followers %.3f and %.3f" % tuple(low))
say("5.3", "if the pressure is kept, it is %.2f in the first code and %.2f in the second" % tuple(LOW["lowest/0.1407/pressure/%s" % c]["lowest"] for c in ("first", "second")), "the same with the pressure kept")
win = {}
for f in F:
    ok = [round(0.8 + 0.025 * i, 3) for i in range(13) for x in [new(f, "first", ["r11_scan_x%.3f_f0" % (0.8 + 0.025 * i)], 1)] if sum(x[0]) == 0 and round(x[2], 1) >= 3]
    win[f] = (min(ok), max(ok)); assert len(ok) == 7
assert win["pressure"] == (0.9, 1.05)
say("5.5", "the window is the same if the pressure is kept there while fluid flows out, and %.3f to about %.3f times 0.1481 if the density is kept" % win["density"], "depth scan: no wrong SUM and at least 3 % of margin; pressure kept 0.900 to 1.050, as published")


# the onsets
def onset(code, form, name, key):
    q = sorted((x["p"], x[key]) for x in J("out", code, form, name)["rows"]); p = np.array([x for x, _ in q]); g = np.array([y for _, y in q])
    i = np.nonzero(g < -0.001)[0][-1]; i += np.argmax(g[i + 1:] >= 0); return float(np.interp(0.0, g[i:i + 2], p[i:i + 2]))


O = {(f, g): onset(c, f, "cell_onset2_%s.json" % g, q) for f in ("both", "both_end") + F for c, g, q in (("first", "MC159", "rate"), ("second", "RM240", "g_late"), ("first", "MC99", "rate"), ("second", "RM360", "g_late"))}
gap = lambda f, x, y: 200 * abs(O[f, x] - O[f, y]) / (O[f, x] + O[f, y])
assert round(gap("both", "MC159", "RM240")) == 6
say("5.9", "are %.4f and %.4f with the pressure kept, and %.4f and %.4f with the density kept" % (O["pressure", "MC159"], O["pressure", "RM240"], O["density", "MC159"], O["density", "RM240"]), "from a wave of 0.002 in one cell, MC159 and RM240")
say("5.9", "6 % apart in Section 4.2", "the same with both conditions in the codes' old way: %.2f %%" % gap("both", "MC159", "RM240"))
say("A.3", "are %.4f / %.4f with the pressure kept and %.4f / %.4f with the density kept; on MC99 and RM360 they are %.4f / %.4f and %.4f / %.4f" % tuple(O[f, g] for gs in (("MC159", "RM240"), ("MC99", "RM360")) for f in F for g in gs), "the same on both pairs of grids")
say("A.3", "With both conditions set at all times in the codes' old way it gives %.4f / %.4f, and %.4f / %.4f on MC99 and RM360" % (O["both", "MC159"], O["both", "RM240"], O["both", "MC99"], O["both", "RM360"]), "the same")
say("A.3", "in the control of Section 5.9 it gives %.4f / %.4f, and %.4f / %.4f" % (O["both_end", "MC159"], O["both_end", "RM240"], O["both_end", "MC99"], O["both_end", "RM360"]), "the same")
say("A.3", "With the pressure kept, this way gives %.4f in the first code" % onset("first", "pressure", "cell_onset_MC159.json", "rate"), "growth of a wave of a millionth, MC159")
share9 = [0.1407 / v for (f, g), v in O.items() if f != "both"]
say("5.9", "%.2f to %.2f times" % (min(share9), max(share9)), "0.1407 over the onsets of the two new forms and of the control on all four grids")
# what the number of conditions does alone: the control
G = ("MC159", "RM240", "MC99", "RM360")
for x, y in (("MC159", "RM240"), ("MC99", "RM360")):
    assert gap("both_end", x, y) < 0.5 * gap("both", x, y)
say("5.9", "Its onsets are %.4f in the first code and %.4f in the second. So most of the 6 %% between the codes came from the place where the second code had set the density" % (O["both_end", "MC159"], O["both_end", "RM240"]),
    "control: %.2f %% between the codes instead of %.2f %%; on MC99 and RM360 %.2f %% instead of %.2f %%" % (gap("both_end", "MC159", "RM240"), gap("both", "MC159", "RM240"), gap("both_end", "MC99", "RM360"), gap("both", "MC99", "RM360")))
mirror = [onset("second", "both_mirror", "cell_onset2_%s.json" % g, "g_late") for g in ("RM240", "RM360")]; assert all(abs(v / O["both_end", g] - 1) < 0.005 for v, g in zip(mirror, ("RM240", "RM360")))
say("5.9", "kept the second code's own formulas and moved only this place; its onset is %.4f" % mirror[0], "ghost cell at 2 H0 - h instead of H0, nothing else changed (both_mirror): %.4f and %.4f on RM240 and RM360; control %.4f and %.4f; as published %.4f and %.4f" % (
    mirror[0], mirror[1], O["both_end", "RM240"], O["both_end", "RM360"], O["both", "RM240"], O["both", "RM360"]))
fall = {(f, g): 100 * (1 - O[f, g] / O["both_end", g]) for f in F for g in G}; assert all(0 < fall["pressure", g] < 0.1 for g in G)
say("5.9", "In these runs the right number alone lowers the onset by less than 0.1 %% in both codes if the pressure is kept, and by %.1f %% (first code) and %.1f %% (second code) if the density is kept" % (fall["density", "MC159"], fall["density", "RM240"]),
    "from the control to the new forms; on MC99 and RM360 %.1f and %.1f %% with the density kept" % (fall["density", "MC99"], fall["density", "RM360"]))
c2, b2 = new("both_end", "second", S2, 1), new("both_end", "second", ["A_th_p0.1259"], 1); assert c2[:2] == ([0, 0, 0], 320) and b2[0] == a["pressure"][0]
say("5.9", "at 0.1407 with thermal noise the margin is %.1f %% in the earlier runs, %.1f %% in the control and %.1f %% with the pressure kept" % (
    m["as stored", "second"], c2[2], m["pressure", "second"]), "second code; the place makes %.2f of the %.2f points of margin between as published and pressure kept; at 0.1259 the control loses %d SUM of 128 after two followers, as with the pressure kept" % (
    m["as stored", "second"] - c2[2], m["as stored", "second"] - m["pressure", "second"], b2[0][2]))
assert m["as stored", "second"] - c2[2] > 0.5 * (m["as stored", "second"] - m["pressure", "second"])
c1 = new("both_end", "first", S1, 1); assert c1[1] == 320
assert c1[0] == [0, 0, 0] and abs(c1[2] - m["as stored", "first"]) < 0.3
say("5.9", "In the first code, where the density had stood at the end itself all along, the control stays close to the earlier runs (Table B9)", "0.1407, thermal noise: no wrong SUM of 320, margin %.1f %% instead of %.1f %%; pressure kept %.1f %%" % (c1[2], m["as stored", "first"], m["pressure", "first"]))
t2 = {f: new(f, "second", ["A_2th_p0.1407_a"], 2) for f in ("density", "both_end")}; assert t2["density"][1] == t2["both_end"][1] == 160
say("5.9", "the margins are about %.0f points (first code) and %.1f points (second code) larger than in the control" % (m["density", "first"] - c1[2], m["density", "second"] - c2[2]), "density kept against the control, 0.1407, thermal noise")
say("5.9", "with twice thermal noise %d of 160 after two followers instead of %d" % (t2["density"][0][2], t2["both_end"][0][2]), "wrong SUMs of the second code, density kept against the control, 0.1407")
# the second code's speed at x = 0 with the density kept (ends_count.py, *The speed at the source end itself*)
top = lambda tags, key, form="density": max(r[key] for x in tags for r in J("ends", "second", form, "speed_%s.json" % x)["rows"] if r["circ"].startswith("HA"))
here = lambda tags, key, form="density", where=("second",): max(r[key] for x in tags for r in J("ends", *where, form, "va_circ_%s.json" % x)["rows"] if r["circ"].startswith("HA"))      # the runs of Table B10
h1, h2 = top(S2, "umax_source"), top(["A_th_p0.1555"], "umax_source"); assert top(S2, "umax_run") < h1 < 0.429 < h2
x = {f: [top(t, "umax_source", f) - top(t, "umax_run", f) for t in (["A_n0_p0.1407"], S2, ["A_2th_p0.1407_a"])] for f in ("both_end", "pressure")}; assert max(x["both_end"]) > 0 > max(x["pressure"])
say("B9", "At 0.1407 the speed at the second code's source end itself is at most %.4f above the largest in its grid cells in the control, and below it with the pressure kept" % (np.ceil(1e4 * max(x["both_end"])) / 1e4), "largest speed at x = 0 less the largest in the grid cells, without, with thermal and with twice thermal noise: control %s; pressure kept %s" % tuple(
    " ".join("%+.4f" % y for y in x[f]) for f in ("both_end", "pressure")))
say("5.9", "In the runs of Tables B7 and B9 with thermal noise it reaches %.3f at depth 0.1407, which would leave a margin of %.1f %% instead of %.1f %%, and %.3f, above the ceiling, at 0.1555" % (h1, 100 * (1 - h1 / 0.429), 100 * (1 - top(S2, "umax_run") / 0.429), h2), "largest speed at x = 0 itself, second code, density kept, thermal noise; in the grid cells %.3f and %.3f" % (top(S2, "umax_run"), top(["A_th_p0.1555"], "umax_run")))
q = [here(j, k) for j in (S2, ["A_th_p0.1555"]) for k in ("umax_source", "umax_run")]; assert q[0] - q[1] < 0.5 * (h1 - top(S2, "umax_run")) and q[2] - q[3] < 0.5 * (h2 - top(["A_th_p0.1555"], "umax_run"))
say("5.9", "Without it, in the same runs (Table B10), the speed there reaches %.3f at 0.1407 and %.3f%s at 0.1555" % (q[0], q[2], ", still above the ceiling," if q[2] > 0.429 else ""), "second code, density kept, thermal noise, state at x = 0 at the middle of the time step; in the grid cells %.3f and %.3f" % (q[1], q[3]))
x = [100 * (1 - max(here(S2, "umax_source", f), here(S2, "umax_run", f)) / 0.429) for f in ("density", "both_end")]; assert x[0] < x[1]
say("5.9", "With the peak at the source end counted, however, the second code's margin is smaller, %.1f against %.1f %% in the runs of Table B10" % tuple(x), "density kept against the control, 0.1407, thermal noise; over the grid cells %.1f and %.1f %%" % tuple(100 * (1 - here(S2, "umax_run", f) / 0.429) for f in ("density", "both_end")))
x = [100 * top(["A_%s_p0.1555" % t], "umax_source") / 0.429 - 100 for t in ("n0", "th", "2th")]; late = max(top(["A_%s_p0.1555" % t], "over_source") for t in ("n0", "th", "2th")); assert min(x) > 0 and late < 0.1
say("5.3", "They leave out a short peak of the speed at the second code's source end, which in one of the two forms of Section 5.9 goes above the ceiling at 0.1555", "speeds at x = 0 in ends/second/density/speed_A_*_p0.1555.json")
say("B7", "With the density kept the speed at this code's source end goes above the ceiling at 0.1555, by %.0f to %.0f %%, for less than 0.1 time units in the whole run of a cell" % (min(x), max(x)), "the same, without noise, with thermal and with twice thermal noise: %s %%; at most %.3f time units" % (", ".join("%.1f" % v for v in x), late))
f3 = {(n, s): max(abs(x[2]) for x in J("ends", "front_density_RM%d%s.json" % (n, s))["steps"]) for n in (240, 360, 480) for s in ("", "_middle")}; assert all(f3[n, "_middle"] < f3[n, ""] for n in (240, 360, 480))


def lasts(steps):
    """number of time steps for which the speed at x = 0 stays above the middle between the peak of the front and the mean speed 0.05 to 0.15 time units later"""
    k = max((i for i, x in enumerate(steps) if abs(x[0] - 45.96) < 0.05), key=lambda i: abs(steps[i][2])); high = 0.5 * (abs(steps[k][2]) + np.mean([abs(x[2]) for x in steps if 0.05 <= x[0] - steps[k][0] <= 0.15]))
    return next(i for i in range(k, len(steps)) if abs(steps[i][2]) <= high) - next(i for i in range(k, 0, -1) if abs(steps[i][2]) <= high) - 1


assert {lasts(J("ends", "front_density_RM%d%s.json" % (n, s))["steps"]) for n in (240, 360, 480) for s in ("", "_middle")} == {5}
say("5.9", "in the OR gate without noise it lasts about five time steps on RM240, RM360 and RM480 (480 grid cells) alike", "ends/front_density_*: steps above the middle between the peak and the mean speed after it, in both ways")


# the size of a cell's wave at full level: cell a of the noise-free half adder at 0.1407
def level(code, form):
    if code == "first":
        r = [x for x in J("out", "first", form, "ha1_x0.95_f0.json")["runs"] if x["noiseA"] == 0][0]; return np.hypot(r["Zre"][0], r["Zim"][0]).mean()
    r = [x for x in J("out", "second", form, "va_circ_A_n0_p0.1407.json")["rows"] if x["circ"].startswith("HA") and x["name"] == "a"][0]; return np.mean([np.hypot(*s["zh"]) for s in r["slots"]])


v = {(c, f): level(c, f) for c in ("first", "second") for f in ("both_end", "density")}
say("5.9", "with the density kept the full level of a cell is %.0f %% (first code) and %.0f %% (second code) lower than in the control" % tuple(100 * (1 - v[c, "density"] / v[c, "both_end"]) for c in ("first", "second")),
    "mean wave of cell a, 0.1407, no noise: %.4f and %.4f, control %.4f and %.4f" % (v["first", "density"], v["second", "density"], v["first", "both_end"], v["second", "both_end"]))
# both codes without the smaller errors at the ends of the cell: Table B10
E = J("ends_count.json"); P = {}


def zero(d, form, key):
    q = sorted((x["p"], x[key]) for x in d["rows"] if x[key] == x[key] and x.get("form", form) == form); p, g = np.array(q).T
    i = np.nonzero(g < -0.001)[0][-1]; i += np.argmax(g[i + 1:] >= 0); return float(np.interp(0.0, g[i:i + 2], p[i:i + 2]))


for f in ("both_end",) + F:
    for c, g, q in (("first", "MC99", "rate"), ("first", "MC159", "rate"), ("second", "RM240", "g_late"), ("second", "RM360", "g_late")):
        P[f, g] = zero(J("ends", c, f, "cell_onset2_%s.json" % g), f, q)
agree = [200 * abs(P[f, x] - P[f, y]) / (P[f, x] + P[f, y]) for f in ("both_end", "pressure") for x, y in (("MC159", "RM240"), ("MC99", "RM360"))]
most = [max(200 * abs(q[f, x] - q[f, y]) / (q[f, x] + q[f, y]) for f in F + ("both_end",) for x in ("MC99", "MC159") for y in ("RM240", "RM360")) for q in (O, P)]
say("5.3, 8", "onsets differ by at most %.1f %%" % (np.ceil(10 * max(most)) / 10), "the two new forms and the control, any pair of grids: at most %.2f %% in Table B9 and %.2f %% in Table B10" % tuple(most))
say("5.9", "The onsets of the control are then %.4f in the first code and %.4f in the second, and those with the pressure kept %.4f and %.4f" % (P["both_end", "MC159"], P["both_end", "RM240"], P["pressure", "MC159"], P["pressure", "RM240"]),
    "MC159 and RM240, without the smaller errors; the two codes differ by %s %% (control, pressure kept; each on MC159 / RM240 and MC99 / RM360)" % ", ".join("%.2f" % x for x in agree))
say("5.9", "With the density kept the onsets are then %.4f and %.4f, %.1f %% apart" % (P["density", "MC159"], P["density", "RM240"], 200 * (P["density", "RM240"] - P["density", "MC159"]) / (P["density", "RM240"] + P["density", "MC159"])), "the same")
S = {g: zero(J("ends", "stress", c, "density", "cell_onset2_%s.json" % g), "density", q) for c, g, q in (("first", "MC99", "rate"), ("first", "MC159", "rate"), ("first", "MC239", "rate"), ("second", "RM240", "g_late"), ("second", "RM360", "g_late"), ("second", "RM480", "g_late"))}
T3 = [zero(J(*d, "cell_onset2_N%d.json" % n), "density", "rate") for d, n in ((("out", "third"), 105), (("out", "third"), 210), (("ends", "grids", "third"), 420))]; fine = zero(J("ends", "first", "density", "cell_onset2_MC239.json"), "density", "rate"); fine2 = zero(J("ends", "second", "density", "cell_onset2_RM480.json"), "density", "g_late")
near = [max(200 * abs(x - y) / (x + y) for x in q for y in r) for q, r in (([S["MC99"], S["MC159"]], [P["density", "RM240"], P["density", "RM360"]]), ([P["density", "MC99"], P["density", "MC159"]], [S["RM240"], S["RM360"]]))]
say("5.9", "if each code does it in the way of the other, the onsets are %.4f in the first code and %.4f in the second" % (S["MC159"], S["RM240"]), "ends/stress; with the same way in both codes any pair of the grids of Table B10 is at most %.2f %% (from the inside) and %.2f %% (stress equation) apart" % tuple(near))
fall10 = [100 * (1 - x / P["both_end", g]) for x, g in ((S["MC159"], "MC159"), (P["density", "RM240"], "RM240"), (P["density", "MC159"], "MC159"), (S["RM240"], "RM240"))]
say("5.9", "Without the three errors the right number alone thus lowers the onset in this form by %.1f to %.1f %% on MC159 and RM240" % (min(fall10), max(fall10)), "against the control; stress from the inside %.1f and %.1f %%, stress equation %.1f and %.1f %% (first and second code)" % tuple(fall10))
say("A.3", "With the stress continued from the inside the onsets are %.4f, %.4f and %.4f in the first code (MC99, MC159 and 239 grid cells), %.4f, %.4f and %.4f in the second (RM240, RM360 and RM480) and %.4f, %.4f and %.4f in the third program (105, 210 and 420)" % (
    *(S[g] for g in ("MC99", "MC159", "MC239")), P["density", "RM240"], P["density", "RM360"], fine2, *T3), "ends/stress/first, ends/second, out/third and ends/grids/third; cell_third.py continues the stress of the inside to x = 0")
say("A.3", "With the stress equation they are %.4f, %.4f and %.4f in the first code and %.4f, %.4f and %.4f in the second" % (P["density", "MC99"], P["density", "MC159"], fine, S["RM240"], S["RM360"], S["RM480"]), "ends/first and ends/stress/second")
x = [S["MC99"] - P["density", "MC99"], S["MC159"] - P["density", "MC159"], S["MC239"] - fine], [P["density", "RM240"] - S["RM240"], P["density", "RM360"] - S["RM360"], fine2 - S["RM480"]]; assert x[0][0] > x[0][1] > x[0][2] > 0 and min(x[1]) > 0.0004 and S["RM240"] < S["RM360"] < S["RM480"] and P["density", "RM240"] < P["density", "RM360"] < fine2
c480 = zero(J("ends", "second", "both_end", "cell_onset2_RM480.json"), "both_end", "g_late"); assert abs(c480 - fine2) < 0.0005
say("A.3", "So on finer grids the two ways come together in the first code. In the second both onsets rise towards the control, whose onset on RM480 is %.4f" % c480, "distance between the two ways: %s in the first code, %s in the second" % tuple(", ".join("%.4f" % v for v in y) for y in x))
bits, calm, jolt = {"own": [fine2], "equation": [S["RM480"]]}, 0.0, 0.0
for d, _, fs in sorted(os.walk(os.path.join(HERE, "ends", "rounding"))):      # the wave at the start changed by a rounding error (ends.py, SE_SEED)
    for f in sorted(fs):
        way = os.path.relpath(os.path.join(d, f), os.path.join(HERE, "ends", "rounding")).replace("\\", "/").split("/"); assert 0 < float(way[0]) < 1e-9; sub = way[1:]; at = next(q for q in (["ends"] + sub, ["out"] + sub, ["ends", "grids"] + sub) if os.path.exists(os.path.join(HERE, *q))); q = "g_late" if "_RM" in f else "rate"
        a, b = ({(x.get("form"), "%.4f" % x["p"]): x for x in e["rows"]} for e in (J(*at), json.load(open(os.path.join(d, f), encoding="utf-8")))); diff = max(abs(b[k][q] - a[k][q]) for k in b if k in a)
        if "480" in f and "density" in sub:
            bits["equation" if "stress" in sub else "own"].append(zero(dict(rows=list({**a, **b}.values())), None, q)); jolt = max(jolt, diff)
        else:
            calm = max(calm, diff)
assert calm < 1e-6 and [len(v) for v in bits.values()] == [6, 6] and {float(q) for q in os.listdir(os.path.join(HERE, "ends", "rounding"))} == {1e-14, 3e-14, 1e-13, 1e-12, 1e-11}
up = lambda x: np.ceil(1e4 * x) / 1e4
say("A.3", "On RM480 rounding errors matter in this form: with the disturbance of 0.002 at the start changed by 10<sup>−14</sup> to 10<sup>−11</sup> of itself the growth rates near these two onsets change by up to %.4f per time unit, and the onsets by up to %.4f" % (up(jolt), up(max(abs(x - v[0]) for v in bits.values() for x in v))), "ends/rounding, five changed starts each; onsets %.5f to %.5f with its own way, %.5f to %.5f with the stress equation" % tuple(g(bits[w]) for w in ("own", "equation") for g in (min, max)))
say("A.3", "In the control there, and on the coarser grids, such a change does nothing", "ends/rounding: no other growth rate changes by more than %.0e" % 10 ** np.ceil(np.log10(calm)))
low480 = [100 * (1 - v / c480) for v in (min(bits["equation"]), min(bits["own"]))]; say("5.9", "on RM480 its onsets lie at most %.1f %% below the control" % max(low480), "stress equation %.2f %%, its own way %.2f %%" % tuple(low480))
N = {(k, r, v): J("ends", "fine_end", "cell_onset2_N%d_r%d_%s.json" % (21 * k, r, v)) for k, r in ((5, 1), (5, 4), (5, 10), (10, 4)) for v in ("both", "inside", "equation")}; nz = {q: zero(d, None, "rate") for q, d in N.items()}; near = ((5, 4), (5, 10), (10, 4))
assert max(abs(nz[(*q, "inside")] - nz[(*q, "equation")]) for q in near) < 0.5 * abs(nz[5, 1, "inside"] - nz[5, 1, "equation"])
say("A.3", "With the first grid cells 4 and 10 times shorter than on the grid of 105 the onsets are %.4f and %.4f with the stress from the inside and %.4f and %.4f with the stress equation, against %.4f and %.4f in the control; with the first grid cells 4 times shorter than on the grid of 210 they are %.4f (from the inside) and %.4f (stress equation), against %.4f" % (
    *(nz[5, r, v] for v in ("inside", "equation", "both") for r in (4, 10)), *(nz[10, 4, v] for v in ("inside", "equation", "both"))), "cell_fine_end.py; on 105 grid cells themselves %.4f, %.4f and %.4f" % tuple(nz[5, 1, v] for v in ("inside", "equation", "both")))
x = [576.62 * r["slow"] for q in near for v in ("inside", "equation") for r in N[(*q, v)]["rows"] if 0.1409 < r["p"] < 0.1436]; y = 576.62 * N[5, 1, "both"]["first"]
say("A.3", "gets only %.0f to %.0f nm into the cell of 289 nm, or %.0f to %.0f of 105 grid cells" % (min(x), max(x), min(x) / y, max(x) / y), "key slow, depths 0.1410 to 0.1435 on the finer grids")
cells = (2 * 109.967 + 68.936) / 480, 576.62 * N[5, 4, "inside"]["first"]; assert cells[0] < cells[1]
say("A.3", "On RM480 its grid cells are %.2f nm long, shorter than the first cells of %.2f nm in the third program, and still its onsets lie at most %.1f %% below the control there" % (*cells, max(low480)), "the cell is 288.87 nm long; the grid of 105 cells made 4 times finer next to the source end")
x = [100 * (1 - nz[(*q, v)] / nz[(*q, "both")]) for q in near for v in ("inside", "equation")]
say("A.3", "lowers the onset by %.1f to %.1f %% when the grid is fine enough" % (min(x), max(x)), "the same onsets, each against the control on its grid"); say("5.9", "next to the source end the two ways come together, at %.1f to %.1f %%" % (min(x), max(x)), "the same")
moved = {(f, g): zero(J("ends", "start", "second", f, "cell_onset2_%s.json" % g), f, "g_late") - P[f, g] for f in ("both_end",) + F for g in ("RM240", "RM360")}
say("A.3", "had raised the second code's onset with the density kept by %.4f on RM240 and %.4f on RM360. In the control and with the pressure kept it had changed the onset by at most %.4f" % (
    moved["density", "RM240"], moved["density", "RM360"], np.ceil(1e4 * max(abs(v) for (f, g), v in moved.items() if f != "density")) / 1e4), "ends/start against ends/second: the state at x = 0 from the start of each time step, and at its middle")
share9 += [0.1407 / x for x in P.values()]; assert all(min(share9) <= 0.1407 / x <= max(share9) for x in S.values())
say("2.2", "at %.2f to %.2f times its value" % (min(share9), max(share9)), "0.1407 over all onsets of Tables B9 (without the earlier runs) and B10")
w, m = {}, {}
for f in ("both_end",) + F:
    for c, j in (("first", S1), ("second", S2)):
        x = [E["%s/%s/%s/1" % (f, c, y)] for y in j]; assert sum(y["slots"] for y in x) == 320 and not any(y["dead"] or y["wrong"][k] for y in x for k in ("CARRY gate", "CARRY f1", "CARRY f2", "OR gate"))
        w[f, c] = [sum(y["wrong"]["SUM " + k] for y in x) for k in ("gate", "f1", "f2")]; m[f, c] = 100 - 100 * max(y["umax"] for y in x) / 0.429
# density kept, the two ways to find the stress exchanged between the codes
xw, xm = {}, {}
for c, j in (("first", S1), ("second", S2)):
    x = [E["stress/density/%s/%s/1" % (c, y)] for y in j]; assert sum(y["slots"] for y in x) == 320 and not any(y["dead"] or y["wrong"][k] for y in x for k in ("CARRY gate", "CARRY f1", "CARRY f2", "OR gate"))
    xw[c] = [sum(y["wrong"]["SUM " + k] for y in x) for k in ("gate", "f1", "f2")]; xm[c] = 100 - 100 * max([y["umax"] for y in x] + ([here(S2, "umax_source", where=("stress", "second"))] if c == "second" else [])) / 0.429
row = lambda c, jobs, k: (lambda y: "%d / %d / %d, %.1f %%" % (*(sum(v["wrong"]["SUM " + s] for v in y) for s in ("gate", "f1", "f2")), 100 - 100 * max(v["umax"] for v in y) / 0.429))([E["stress/density/%s/%s/%d" % (c, j, k)] for j in jobs])
say("B10", "With the density kept and the two ways to find the stress exchanged between the codes (Section 5.9) the five rows at 0.1407 give, in their order: %s" % "; ".join(row(*x) for x in (("first", S1[:1], 0), ("first", S1, 1), ("first", S1, 2), ("second", ["A_n0_p0.1407"], 0), ("second", S2, 1))), "ends/stress; keys stress/... in ends_count.json")
say("B10", "With the speed at the source end counted the last two margins are %.1f and %.1f %%" % tuple(100 - 100 * max(here(j, k, where=("stress", "second")) for k in ("umax_source", "umax_run")) / 0.429 for j in (["A_n0_p0.1407"], S2)), "keys umax_source and umax_run, ends/stress/second")
def weak(*p):
    """first code, no noise: the lowest SUM at the gate, in units of its copy of input A"""
    r = next(x for x in J("ends", *p, "ha1_x0.95_f0.json")["runs"] if x["noiseA"] == 0); z = np.array(r["Zre"]) + 1j * np.array(r["Zim"]); s = np.array([y[:2] for y in r["sets"]], float); want = np.where(s[:, 0] * s[:, 1] < 0, 1, -1)
    return ((z[7] / (z[0] * s[:, 0]).mean()).real * want).min()


say("B10", "In the first code the lowest SUM at the gate without noise is then %.2f in that code's unit, against %.2f with its own way" % (weak("stress", "first", "density"), weak("first", "density")), "job ha1_x0.95_f0; in the control %.2f" % weak("first", "both_end"))
ten += [w[f, c] for f in F for c in ("first", "second")] + list(xw.values()); top = max(map(max, ten)); assert len(ten) == 10 and top > 0 and not any(x[0] for x in ten)      # none at the gate
say("Abstract", "at depth 0.1407 with thermal noise no CARRY and at most %s in each code, %s" % (("1 SUM of 320 was wrong", "that one behind the gate") if top == 1 else ("%d SUMs of 320 were wrong" % top, "all behind the gate")), "the two forms in both codes in Tables B7 and B10, and the density kept with the two ways to find the stress exchanged: %s" % ", ".join("%d / %d / %d" % tuple(x) for x in ten))
over_cells = dict(m); m.update({(f, "second"): min(m[f, "second"], 100 - 100 * here(S2, "umax_source", f) / 0.429) for f in ("both_end",) + F})      # with the speed at x = 0 counted
x = [m[f, c] for f in F for c in ("first", "second")] + list(xm.values()); say("Abstract", "the largest fluid speed stayed %.1f to %.1f %% below the ceiling" % (min(x), max(x)), "the runs without the three errors: the two forms in both codes, the density kept in both ways to find the stress, with the speed at x = 0 counted")
say("B10", "With the speed at the source end itself counted too they are %.1f %% (control), %.1f %% (density kept) and %.1f %% (pressure kept) at 0.1407 with thermal noise" % tuple(m[f, "second"] for f in ("both_end", "density", "pressure")), "over the grid cells only: %s" % ", ".join("%.1f" % over_cells[f, "second"] for f in ("both_end", "density", "pressure")))
x = [E["density/second/%s/%d" % (j, n)] for n, j in ((0, "A_n0_p0.1555"), (1, "A_th_p0.1555"))]; assert not any(y["dead"] or y["wrong"][k] for y in x for k in ("CARRY gate", "CARRY f1", "CARRY f2", "OR gate"))
say("B10", "this code was also run at depth 0.1555: %d / %d / %d wrong SUMs of %d without noise and %d / %d / %d of %d with thermal noise, with margins of %.1f and %.1f %%. The speed at the source end itself still goes above the ceiling there, by %.1f and %.1f %%, for about %.2f time units at most in the run of a cell" % (
    *(v for y in x for v in [y["wrong"]["SUM " + k] for k in ("gate", "f1", "f2")] + [y["slots"]]), *(100 - 100 * y["umax"] / 0.429 for y in x), *(100 * here([j], "umax_source") / 0.429 - 100 for j in ("A_n0_p0.1555", "A_th_p0.1555")), here(["A_n0_p0.1555", "A_th_p0.1555"], "over_source")), "ends_count.json and the keys umax_source and over_source, density kept")
eight = [(c, f, w[f, c], m[f, c]) for c in ("first", "second") for f in ("both_end", "density", "pressure")] + [(c, "other", xw[c], xm[c]) for c in ("first", "second")]; bad = [x for x in eight if sum(x[2])]
kept = {"both_end": "in the control", "density": "with the density kept", "pressure": "with the pressure kept", "other": "with the density kept and the stress found in the other way"}
say("5.9", "With thermal noise no CARRY and no SUM of 320 was wrong in these eight cases" if not bad else "With thermal noise no CARRY was wrong in these eight cases, and no SUM of 320 in %s of them; %s" % (
    ("none", "one", "two", "three", "four", "five", "six", "seven")[8 - len(bad)], ", and ".join("in the %s code %s %d / %d / %d%s" % (c, kept[f], *a, "" if i else " were wrong at the gate / after one / after two followers") for i, (c, f, a, _) in enumerate(bad))), "ends_count.json, 0.1407, the jobs of Table B9")
least = min(eight, key=lambda x: x[3]); say("5.9", "With the speed at the source end counted, the largest fluid speed stayed %.1f to %.1f %% below the ceiling; the smallest margin is that of the %s code %s" % (least[3], max(x[3] for x in eight), least[0], kept[least[1]]), "the same runs: %s" % ", ".join("%s code %s %.1f" % (c, kept[f], v) for c, f, _, v in eight))


def spaced(code, form, n):
    """onset with the ends as in out/; the added grids stand in ends/grids"""
    name, key = {"first": ("cell_onset2_MC%d.json", "rate"), "second": ("cell_onset2_RM%d.json", "g_late"), "third": ("cell_onset2_N%d.json", "rate")}[code]; sub = (code,) if code == "third" else (code, form)
    d = ("out",) + sub if os.path.exists(os.path.join(HERE, "out", *sub, name % n)) else ("ends", "grids") + sub
    return zero(J(*d, name % n), ("both" if form == "both_end" else form) if code == "third" else form, key)


z = []
for c, ns in (("first", (59, 99, 159, 239)), ("second", (160, 240, 360, 480)), ("third", (105, 210, 420))):
    v = [spaced(c, "both_end", n) for n in ns]; z.append((np.polyfit([1 / n for n in ns], v, 1)[1], ", ".join("%d: %.4f" % x for x in zip(ns, v))))
assert all(0.146 < x[0] < 0.148 for x in z)
say("A.3", "a straight line through the values on several grids, read at grid spacing zero, gives %.4f in the first code (59 to 239 grid cells), %.4f in the second (160 to 480) and %.4f in the third program (105 to 420" % tuple(x[0] for x in z), "control, ends as in Table B9: " + "; ".join(x[1] for x in z))


def alone(z):
    """growth rate per time unit of a very small wave without the push of the same size that every carrier period adds: z(k+1) = r z(k) + b, relative least squares; nan if this fails by 1 %"""
    z = np.array(z); k = np.arange(20, len(z) - 1); k = k[(z[k] < 2e-3) & (z[k + 1] < 2e-3) & (z[k] > 1e-12)]
    if len(k) < 8:
        return float("nan")
    A = np.c_[z[k], np.ones(len(k))] / z[k + 1][:, None]; c = np.linalg.lstsq(A, np.ones(len(k)), rcond=None)[0]; return float(np.log(c[0]) * 0.247350) if np.abs(A @ c - 1).max() < 0.01 else float("nan")


def spread(g):
    """density kept, ends right, the switch spread over 0.01: onset from a wave of 0.002; the finer grids stand in ends/fine only"""
    name = "cell_onset2_%s%s.json" % (g, "_w0.01" if g[0] == "N" else ""); p = ("third", name) if g[0] == "N" else ("first" if g[0] == "M" else "second", "density_w0.01", name)
    return zero(J(*(("ends",) if os.path.exists(os.path.join(HERE, "ends", *p)) else ("ends", "fine")), *p), "density" if g[0] == "N" else "density_w0.01", "g_late" if g[0] == "R" else "rate")


W = [spread(g) for g in ("MC99", "MC159", "MC239", "RM240", "RM360", "RM480", "N105", "N210", "N420")]
x = [v - s for v, s in zip(W, (P["density", "MC99"], P["density", "MC159"], fine, P["density", "RM240"], P["density", "RM360"], fine2, *T3))]; assert min(x[:3]) > 0
say("A.3", "Without the smaller errors, and with the change at the source end spread over a range of 0.01 in fluid speed, the first code's onsets are up to %.4f higher, and the others change by at most %.4f" % tuple(np.ceil(1e4 * v - 1e-6) / 1e4 for v in (max(x[:3]), max(map(abs, x[3:] + [W[5] - v for v in bits["own"]])))), "ends/first/density_w0.01, ends/second/density_w0.01, out/third, ends/fine: %s; against the sharp switch %s; on RM480 the onsets of the changed starts count too" % (", ".join("%.4f" % v for v in W), ", ".join("%+.4f" % v for v in x)))
x = [v - S[g] for v, g in zip(W, ("MC99", "MC159", "MC239"))]; say("A.3", "So its onsets become those with the stress from the inside, to within %.4f" % (np.ceil(1e4 * max(map(abs, x)) - 1e-6) / 1e4), "first code, the switch spread, less ends/stress: %s" % ", ".join("%+.5f" % v for v in x))
tiny = [zero(dict(rows=[dict(p=r["p"], rate=alone(r["Zabs_per_period"])) for r in J("out", "third", "cell_onset_N%d_w0.01.json" % k)["rows"] if r["form"] == "density"]), "density", "rate") for k in (105, 210)]; assert tiny[0] > W[6] + 0.0008 and tiny[1] > W[7] + 0.0008
say("A.3", "from a disturbance of a millionth this program, with the same spread, gives %.4f and %.4f on 105 and 210 grid cells, against %.4f and %.4f from the larger wave" % (*tiny, *W[6:8]), "the switch spread; the waves' own rates")
D = {(k, w): {f: sorted((r["size"], r["rate"]) for r in J("ends", "sizes_p0.1440_N105_n%d_w%s.json" % (k, w))["rows"] if r["form"] == f) for f in ("both", "density", "pressure")} for k, w in ((1, "0"), (4, "0"), (1, "0.01"), (4, "0.01"), (2, "0.005"))}
x = D[1, "0.01"]["density"]; far = max(max(g for _, g in v[f]) - min(g for _, g in v[f]) for v in D.values() for f in ("both", "pressure"))
size = max(z for z, g in x if g < 0), min(z for z, g in x if g > 0); assert size[0] < size[1]
say("A.3", "waves of up to %.2f fade, while one of %.2f grows; in the control all of them fade at one rate, to within %.4f per time unit, and so they do with the pressure kept" % (*size, np.ceil(1e4 * far) / 1e4), "sizes.py, 105 grid cells, the switch spread: %s; table in ends.md" % ", ".join("%.4f %+.4f" % y for y in x))
x = {w: sorted(g for k in (1, 4) for z, g in D[k, w]["density"] if z < 0.005) for w in ("0", "0.01")}; assert len(x["0"]) == len(x["0.01"]) == 10 and x["0.01"][-1] - x["0.01"][0] < 3e-4; m = lambda v: ("%+.3f" % v).replace("-", "\u2212")
half = [g for z, g in D[2, "0.005"]["density"] if z < 0.005]; y = {round(r["p"], 6): alone(r["Zabs_per_period"]) for r in J("out", "third", "cell_onset_N105_w0.01.json")["rows"] if r["form"] == "density"}; steep = (y[0.145] - y[0.14]) / 0.005; assert len(half) == 5
say("A.3", "Without the spread the growth of waves below 0.005 comes out anywhere between about %s and %s per time unit in the third program at depth 0.1440, depending on their size and on the length of the time steps; with the spread it is about %s for all of them, and with half the spread about %s, which is worth about %.4f in pump depth" % (
    m(x["0"][0]), m(x["0"][-1]), "/".join(sorted({m(v) for v in x["0.01"]})), ("%.4f" % np.mean(half)).replace("-", "\u2212"), (np.mean(half) - np.mean(x["0.01"])) / steep), "sizes.py: five waves, each with the time steps of cell_third.py and with steps a quarter as long; half the spread with steps half as long; the growth of a wave of a millionth rises by %.4f per 0.001 of depth" % (steep / 1000))
say("A.3", "Found from a disturbance of a millionth, as the 0.1481 of Table A2 was, the first code's onset in the control is then %.4f" % zero(J("ends", "first", "both_end", "cell_onset_MC159.json"), "both_end", "rate"), "without the smaller error, MC159")
x = {c: [100 * (1 - r["umax"] / 0.429) for r in J("ends", "links_%s.json" % c)["rows"]] for c in ("first", "second")}
say("5.9", "a margin of %.1f %% instead of %.1f %% in the first code and %.1f %% instead of %.1f %% in the second, against %.1f and %.1f %% in the control" % (x["first"][2], x["first"][1], x["second"][2], x["second"][1], x["first"][0], x["second"][0]),
    "links.py: the start of the noise-free run at 0.1407 with the density kept and the links stronger by the ratio of the levels")
# the checks
c = re.fullmatch(r"(\d+) comparisons, largest difference of any wave or speed: (\S+)", last("regression.log")).groups(); assert 1.5e-13 < float(c[1]) < 2.0e-13
say("D", "in %s comparisons, to 2 × 10<sup>−13</sup>" % c[0], "regression.log: %s" % c[1])
c = re.fullmatch(r"(\d+) cases, (\d+) numbers compared, 0 differences", last("count_part5.log")).groups()
c10 = re.fullmatch(r"(\d+) cases, (\d+) numbers compared between the two counts, 0 differences", last("ends_count.log")).groups()
say("D", "%s numbers were compared for Tables B7 to B9 and %s for the runs without the three errors, and none differed" % (format(int(c[1]), ","), c10[1]), "count_part5.log and ends_count.log")

if __name__ == "__main__":
    for place, words, source in SAID:
        print("%-9s %s\n          <- %s" % (place, words, source))
    print("%d statements, each borne out by the stored results" % len(SAID))
