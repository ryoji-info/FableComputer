# -*- coding: utf-8 -*-
"""Counts the runs of ends/ and rebuilds Table B10 of the paper, the list of the onsets on all grids and the numbers of the speed at the source end.
usage: ends_count.py            rebuild them and compare with ends.md
       ends_count.py --write    write ends.md again
The half-adder results are counted twice, as in the rest of this folder: with the read rules alone (the functions of recount.py; the tables are made from these) and
with Part V's own readers (the code of count_part5.py, pointed at ends/ and ends/stress/), whose counts are written to ends_count.json.  The older runs in ends/start
are counted with the read rules alone.  Onsets as in paper_tables.py.  Needs numpy, and only for Part V's reader of the first code."""
import glob
import json
import math
import os
import sys
import tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); PACK = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import recount as R


def J(*p):
    """a stored result.  An onset (cell_onset2_*) also gets the pump depths that were run in between later (ends/fine); every depth once"""
    d = json.load(open(os.path.join(HERE, *p), encoding="utf-8")); a = "/".join(p).replace("\\", "/").split("/")
    if a[-1].startswith("cell_onset2_") and a[1] != "fine":
        old = a[0] == "out" or a[1] == "grids"; a = a[2:] if a[1] == "grids" else a[1:]
        f = os.path.join(HERE, "ends", "fine", *(["as_out"] if old and a[0] != "third" else []), *a)
        if os.path.exists(f):
            have = {(x.get("form"), round(x["p"], 6)) for x in d["rows"]}; d["rows"] += [x for x in json.load(open(f, encoding="utf-8"))["rows"] if (x.get("form"), round(x["p"], 6)) not in have]
    return d


F3 = ("both_end", "density", "pressure")
CEIL = R.CEILING
WORD = ("none", "thermal", "twice")
NAME = dict(both="as published", both_end="control", density="density kept", pressure="pressure kept", both_mirror="ghost cell moved only")
out = []


# ------------------------------------------------------------------------------------------------ the two counts of the half-adder results in ends/
def rule_count(*top, forms=F3):
    """the results of recount.py for every half-adder result in this folder, as they would stand in recount.json"""
    c = []; jobs = [os.path.join(PACK, "ha", x) for x in ("jobs", "r11_jobs")]
    for f in forms:
        for fn in sorted(glob.glob(os.path.join(HERE, *top, "first", f, "*ha1*_f0*.json"))):
            c.append(dict(R.first(fn, jobs), form=f))
        files = sorted(glob.glob(os.path.join(HERE, *top, "second", f, "va_circ_A_*.json"))); ax = R.second_axis(files)
        c += [dict(R.second(fn, ax), form=f) for fn in files]
    return json.loads(json.dumps(c))


def reader_count(counted, *top):
    """count_part5.py with its folder and files changed to this folder; it compares its numbers with those of recount.py and prints one line per difference"""
    src = open(os.path.join(HERE, "count_part5.py"), encoding="utf-8").read(); res = {}; at = ", ".join('"%s"' % x for x in top)
    with tempfile.TemporaryDirectory() as tmp:
        for old, new in (('os.path.join(HERE, "out", "first", form)', 'os.path.join(HERE, %s, "first", form)' % at),
                         ('os.path.join(HERE, "out", "second", form, "va_circ_A_*.json")', 'os.path.join(HERE, %s, "second", form, "va_circ_A_*.json")' % at),
                         ('os.path.join(HERE, "count_part5.json")', 'os.path.join(TMP, "count.json")'), ('os.path.join(HERE, "recount.json")', 'os.path.join(TMP, "recount.json")'),
                         ('print("%d cases, %d numbers compared, %d differences" % (len(out), numbers, diff))', "RESULT.update(cases=len(out), numbers=numbers, diff=diff)")):
            assert src.count(old) == 1, old
            src = src.replace(old, new)
        with open(os.path.join(tmp, "recount.json"), "w") as f:
            json.dump(counted, f)
        exec(compile(src, "count_part5.py for ends/", "exec"), dict(__name__="__main__", __file__=os.path.join(HERE, "count_part5.py"), TMP=tmp, RESULT=res))
        with open(os.path.join(tmp, "count.json"), encoding="utf-8") as f:
            return json.load(f), res


def start_count():
    """the second code's runs with the state at x = 0 from the start of each time step (ends/start), by the read rules alone"""
    c = {}
    for f in F3:
        files = sorted(glob.glob(os.path.join(HERE, "ends", "start", "second", f, "va_circ_A_*.json"))); ax = R.second_axis(files)
        for fn in files:
            r = json.loads(json.dumps(R.second(fn, ax))); c[f, "second", r["job"]] = r
    return c


counted, other = rule_count("ends"), rule_count("ends", "stress", forms=("density",)); START = start_count()
a, res = reader_count(counted, "ends"); b, r = reader_count(other, "ends", "stress"); res = {k: res[k] + r[k] for k in res}      # ends/stress: the two ways to find the stress at x = 0 exchanged
with open(os.path.join(HERE, "ends_count.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(dict(a, **{"stress/" + k: v for k, v in b.items()}), f, indent=1)
NEW = {(r["form"], r["code"], r["job"]): r for r in counted}; OTHER = {(r["form"], r["code"], r["job"]): r for r in other}; OLD = {(r["form"], r["code"], r["job"]): r for r in J("recount.json")}


def entry(c, form, code, jobs, nA):
    t = [c[form, code, j]["noise"][str(nA)] for j in jobs]
    assert not any(x["dead"] for x in t) and not any(x["wrong"][k] for x in t for k in ("CARRY gate", "CARRY f1", "CARRY f2", "OR gate"))
    return [sum(x["wrong"]["SUM " + k] for x in t) for k in ("gate", "f1", "f2")], sum(x["slots"] for x in t), max(x["umax"] for x in t)


def speeds(kind, form, tags, nA, where=("second",)):
    """second code, half adders with this noise: largest speed in the grid cells, largest speed at x = 0, longest time in all that one cell had more than the ceiling
    there, slots.  kind: speed (the runs of out/, made again) or va_circ (without the smaller errors)"""
    rows = [r for t in tags for r in J("ends", *where, form, "%s_%s.json" % (kind, t))["rows"] if r["circ"].startswith("HA") and round(r["noise"] / 0.00384) == nA]; assert rows
    return max(r["umax_run"] for r in rows), max(r["umax_source"] for r in rows), max(r.get("over_source", 0.0) for r in rows), 16 * len({r["circ"] for r in rows})


pc = lambda u: ("%.1f %%" % (100 * (1 - u / CEIL))).replace("-", "\u2212")

# ------------------------------------------------------------------------------------------------ Table B10
def onset(rows, key):
    r = sorted((x["p"], x[key]) for x in rows if x[key] == x[key])
    last = max(i for i, (p, g) in enumerate(r) if g < -0.001)
    for (p0, g0), (p1, g1) in zip(r[last:], r[last + 1:]):
        if g1 >= 0:
            return p0 - g0 * (p1 - p0) / (g1 - g0)


def on(code, form, n, right=False, what="onset2", where=()):
    name, key = {"first": ("cell_%s_MC%d.json", "rate"), "second": ("cell_%s_RM%d.json", "g_late"), "third": ("cell_%s_N%d.json", "rate")}[code]
    sub = (code,) if code == "third" else (code, form)
    for d in [("ends",) + where + sub] if right else [("out",) + sub, ("ends", "grids") + sub]:
        if os.path.exists(os.path.join(HERE, *d, name % (what, n))):
            rows = J(*d, name % (what, n))["rows"]
            return onset([r for r in rows if code != "third" or r["form"] == ("both" if form == "both_end" else form)], key)


out += ["# Both codes without the smaller errors at the ends of the cell", "",
        "Written by `ends_count.py` from the results in `ends/` (22 and 23 December 2026) and `out/` (20 December 2026). All numbers are results of the model; counts are counts, not rates. The errors, and how `ends.py` takes them out, are described there and in `README.md`.", "",
        "## Table B10. The control and the two forms without these errors", "",
        "Entries as in Table B9: the onset of one cell; wrong SUMs at the gate / after one / after two followers, and the margin.", "",
        "| depth | code; grid | noise; slots | control | density kept | pressure kept |", "|---|---|---|---|---|---|"]
for code, g, n in (("first", "MC99", 99), ("first", "MC159", 159), ("second", "RM240", 240), ("second", "RM360", 360)):
    out.append("| onset | %s; %s | \u2013 | %s |" % (code, g, " | ".join("%.4f" % on(code, f, n, True) for f in F3)))
S1 = ["ha1_x0.95_f0", "ha1x_x0.95_f0_s12"]
RUNS = (("MC99", "first", S1[:1], 0), ("MC99", "first", S1, 1), ("MC99", "first", S1, 2), ("RM240", "second", ["A_n0_p0.1407"], 0), ("RM240", "second", ["A_th_p0.1407_a", "A_th_p0.1407_b"], 1))
for g, code, jobs, nA in RUNS:
    c = []; slots = set()
    for f in F3:
        w, n, u = entry(NEW, f, code, jobs, nA); slots.add(n)
        c.append("%d / %d / %d; %s" % (*w, pc(u)))
    assert len(slots) == 1
    out.append("| 0.1407 | %s; %s | %s; %d | %s |" % (code, g, WORD[nA], slots.pop(), " | ".join(c)))
S2 = ["A_th_p0.1407_a", "A_th_p0.1407_b"]
both = lambda a, b: pc(max(a, b))
q = [entry(NEW, "density", "second", [t], n) + speeds("va_circ", "density", [t], n) for n, t in ((0, "A_n0_p0.1555"), (1, "A_th_p0.1555"))]
out += ["", "No CARRY and no OR was wrong in these runs, and no row died. The second code takes its margins over its grid cells. With the speed at x = 0 itself counted too they are %s at 0.1407 with thermal noise." % ", ".join("%s (%s)" % (both(*speeds("va_circ", f, S2, 1)[:2]), NAME[f]) for f in F3), "",
        "With the density kept the second code was also run at depth 0.1555: " + " and ".join("%d / %d / %d wrong SUMs of %d %s, margin %s" % (*w, n, k, pc(u)) for (w, n, u, *_), k in zip(q, ("without noise", "with thermal noise"))) + ". The speed at x = 0 itself still goes above the ceiling there, by %s." % " and ".join("%.1f %%" % (100 * (x[4] / CEIL - 1)) for x in q)]
assert all(x[3] < CEIL < x[4] for x in q)


# ------------------------------------------------------------------------------------------------ the grids
def line(points):
    """least squares straight line through (grid spacing, onset); returns its value at spacing 0 and the largest distance of a point from it"""
    x, y = [1 / n for n, _ in points], [v for _, v in points]; k = len(x); mx, my = sum(x) / k, sum(y) / k
    s = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x); c = my - s * mx
    return c, max(abs(c + s * a - b) for a, b in zip(x, y))


GRIDS = dict(first=(59, 99, 159, 239), second=(160, 240, 360, 480), third=(105, 210, 420))
HEAD = ["| program | form | grid cells: onset | line at spacing zero |", "|---|---|---|---|"]


def grid_rows(right):
    for code in ("first", "second") if right else ("first", "second", "third"):
        for f in F3 if right or code == "third" else ("both",) + F3 + (("both_mirror",) if code == "second" else ()):
            pts = [(n, v) for n, v in ((n, on(code, f, n, right)) for n in GRIDS[code]) if v]; c, r = line(pts)
            last = "%.4f; %.4f" % (c, r) if len(pts) > 2 else "two grids only"
            yield "| %s | %s | %s | %s |" % (code, NAME[f], ", ".join("%d: %.4f" % x for x in pts), last)


out += ["", "## The onset of one cell on all grids", "",
        "All found as in Table B9 (a wave of 0.002, the pump at full depth from the start; for the pump depths see *The pump depths* below). Last column: a straight line through all grids of the row against the grid spacing (least squares), read at spacing zero, and how far the farthest point lies from it.", "",
        "With the ends as in the runs of Table B9 (the third program sets its conditions at x = 0 and x = L in all its forms):", ""] + HEAD + list(grid_rows(False))
out += ["", "Without the smaller errors (with the density kept each code in its own way to find the stress at x = 0, see below):", ""] + HEAD + list(grid_rows(True))


def own_rate(z):
    """growth rate (per time unit) of a very small wave to which every carrier period adds a push of the same size, z(k+1) = r z(k) + b: ln r, by least squares on the
    relative errors over the periods that cell_first.py uses; nan if the wave does not follow this to 1 %"""
    k = [i for i in range(20, len(z) - 1) if 1e-12 < z[i] < 2e-3 and 1e-12 < z[i + 1] < 2e-3]
    if len(k) < 8:
        return math.nan
    s = [(z[i] / z[i + 1], 1 / z[i + 1]) for i in k]; aa, ac, cc, a1, c1 = (sum(v) for v in zip(*((a * a, a * c, c * c, a, c) for a, c in s))); d = aa * cc - ac * ac
    r, b = (a1 * cc - c1 * ac) / d, (aa * c1 - ac * a1) / d
    return math.log(r) * 0.247350 if max(abs(a * r + c * b - 1) for a, c in s) < 0.01 else math.nan      # 0.247350 carrier periods in one time unit


def kept(code, n, width, right):
    """density kept: the onset of one cell from a wave of 0.002; width "" (sharp switch) or "_w0.01"; None if not run"""
    grid = "%s%d" % (dict(first="MC", second="RM", third="N")[code], n); name = ("third", "cell_onset2_%s%s.json" % (grid, width)) if code == "third" else (code, "density" + width, "cell_onset2_%s.json" % grid)
    tops = [("out",), ("ends", "grids"), ("ends", "fine")] if code == "third" else [("ends",), ("ends", "fine")] if right else [("out",)]
    p = next((x + name for x in tops if os.path.exists(os.path.join(HERE, *x, *name))), None)
    return None if p is None or (code == "third" and not right) else onset([r for r in J(*p)["rows"] if r.get("form", "density") == "density"], "g_late" if code == "second" else "rate")


out += ["", "All onsets with the density kept, with the sharp switch at the source end and with the switch spread over a fluid speed of 0.01 (`forms.py`, `width`), from a wave of 0.002:", "",
        "| program | grid cells | switch | as in Table B9 | without the smaller errors |", "|---|---|---|---|---|"]
for code in ("first", "second", "third"):
    for w, sharp in (("", "sharp"), ("_w0.01", "0.01")):
        for n in GRIDS[code]:
            v = [kept(code, n, w, r) for r in (False, True)]
            if any(v):
                out.append("| %s | %d | %s | %s |" % (code, n, sharp, " | ".join("%.4f" % x if x else ("\u2013" if code == "third" else "not run") for x in v)))
tiny = {n: [r for r in J("out", "third", "cell_onset_N%d_w0.01.json" % n)["rows"] if r["form"] == "density"] for n in (105, 210)}
out += ["", "From a millionth, with the switch spread over 0.01, the third program gives %s (105 and 210 grid cells). These are read from the rate of the wave itself: on 210 grid cells a carrier period has an odd number of time steps, and in this form that adds a push of the same size to the wave in every period, z(k+1) = r z(k) + b; the table takes ln r. "
        "With the plain rates (key `rate`) it is %s. Why no other run from a millionth is used for this form stands below (*The size of the wave*)." % tuple(" and ".join("%.4f" % onset([dict(p=r["p"], rate=g(r)) for r in tiny[n]], "rate") for n in (105, 210)) for g in (lambda r: own_rate(r["Zabs_per_period"]), lambda r: r["rate"]))]
a, b = ({x["p"]: x for x in J("ends", "start", "second", "density_w0.01", "cell_%s_RM240.json" % w)["rows"]} for w in ("onset", "onset2")); same = max(abs(a[p]["g_late"] - b[p]["g_late"]) for p in a if p in b); assert same < 1e-4
out += ["", "In the second code the pump starts at full depth in this test too, and that makes a far larger wave by itself. Its result with a start of a millionth (`start/second/density_w0.01/cell_onset_RM240`) therefore repeats the one from 0.002; the growth rates differ by at most %.0e." % same, "",
        "Density kept, without the smaller errors, and the viscous stress at x = 0 while fluid flows out found in one or the other way (`ends.py`, `SE_STRESS`). The first code takes it from the equation of the stress at its source node, starting from zero when the flow turns outward; "
        "the second continues the stress of the inside to the end in a straight line, and so does the third program:", "", "| program | grid cells | stress from its equation | stress continued from the inside |", "|---|---|---|---|"]
for c, ns, name, key in (("first", (99, 159, 239), "cell_onset2_MC%d.json", "rate"), ("second", (240, 360, 480), "cell_onset2_RM%d.json", "g_late")):
    for n in ns:
        a, b = on(c, "density", n, True), onset(J("ends", "stress", c, "density", name % n)["rows"], key); out.append(("| %s | %d | %.4f (its own way) | %.4f |" if c == "first" else "| %s | %d | %.4f | %.4f (its own way) |") % ((c, n, a, b) if c == "first" else (c, n, b, a)))
out += ["| third | %d | \u2013 | %.4f (its own way) |" % (n, on("third", "density", n)) for n in GRIDS["third"]]
out += ["", "On finer grids the two ways come together in the first code, near the values of the third program. In the second code both onsets rise towards the control, whose onset on 480 grid cells is %.4f." % on("second", "both_end", 480, True), "",
        "The half adder at depth 0.1407 with the density kept, each code in its own way and in that of the other (`stress/`). Entries as in Table B10, and for the second code also the largest speed at x = 0:", "",
        "| code; grid | noise; slots | its own way | the way of the other code |", "|---|---|---|---|"]
for g, code, jobs, nA in RUNS:
    c = []
    for t, where in ((NEW, ("second",)), (OTHER, ("stress", "second"))):
        w, n, u = entry(t, "density", code, jobs, nA); c.append("%d / %d / %d; %s" % (*w, pc(u)) + ("; %.4f" % speeds("va_circ", "density", jobs, nA, where)[1] if code == "second" else ""))
    out.append("| %s; %s | %s; %d | %s |" % (code, g, WORD[nA], n, " | ".join(c)))
out += ["", "No CARRY and no OR was wrong in these runs, and no row died.", "",
        "The control from a millionth, the way by which the paper's 0.1481 was found: %.4f in the first code on 159 grid cells without its smaller error. Part V's own conditions give %.4f in the same way." % (on("first", "both_end", 159, True, "onset"), on("first", "both", 159, False, "onset"))]

# ------------------------------------------------------------------------------------------------ the third error
out += ["", "## The state at x = 0 from the start of a time step or at its middle (second code)", "",
        "`forms.py` finds the state at x = 0 from the grid cells and H0 at the start of each time step, although the fluxes of the step stand for its middle; `ends.py` finds it half-way through the step. The same runs in both ways, the other two errors taken out (results in `start/` and beside it). "
        "Onset of one cell; half adder at 0.1407 (wrong SUMs at the gate / after one / after two followers; margin over the grid cells; largest speed at x = 0). The older half-adder runs were counted by the read rules only.", "",
        "| what | form | from the start of the step | at its middle |", "|---|---|---|---|"]
for n in (240, 360):
    out += ["| onset, RM%d | %s | %.4f | %.4f |" % (n, NAME[f], on("second", f, n, True, where=("start",)), on("second", f, n, True)) for f in F3]
    out.append("| onset, RM%d, stress at x = 0 from its equation | density kept | %.4f | %.4f |" % (n, on("second", "density", n, True, where=("start", "stress")), on("second", "density", n, True, where=("stress",))))
out.append("| onset, RM240, switch spread over 0.01 | density kept | %.4f | %.4f |" % (on("second", "density_w0.01", 240, True, where=("start",)), on("second", "density_w0.01", 240, True)))
for tags, nA in ((["A_n0_p0.1407"], 0), (S2, 1)):
    for f in F3:
        c = ["%d / %d / %d; %s; %.4f" % (*w, pc(u), speeds("va_circ", f, tags, nA, where)[1]) for where, (w, n, u) in ((("start", "second"), entry(START, f, "second", tags, nA)), (("second",), entry(NEW, f, "second", tags, nA)))]
        out.append("| half adder, noise %s; %d slots | %s | %s | %s |" % (WORD[nA], entry(NEW, f, "second", tags, nA)[1], NAME[f], *c))

# ------------------------------------------------------------------------------------------------ smaller waves with the density kept
out += ["", "## Smaller waves, and what they do to the margin", "",
        "Mean wave of cell a, a cell at full level, in the noise-free half adder at 0.1407 (ends as in `out/`), and the margin at the start of that run with the links as they are and stronger by the ratio of the two levels, so that every gate gets inputs as strong as in the control (`links.py`):", "",
        "| code | level, control | level, density kept | margin, control | margin, density kept | margin, density kept, stronger links |", "|---|---|---|---|---|---|"]
for code in ("first", "second"):
    d = J("ends", "links_%s.json" % code); a, b = d["full_level"]["control"], d["full_level"]["density_kept"]; r = d["rows"]
    assert [x["source_end"] for x in r] == ["both_end", "density", "density"] and r[0]["links"] == r[1]["links"] == 1 and abs(r[2]["links"] - a / b) < 1e-12
    out.append("| %s; %s, %s | %.4f | %.4f (%.0f %% lower) | %s | %s | %s (links x %.4f) |" % (code, d["grid"], d["length"], a, b, 100 * (1 - b / a), pc(r[0]["umax"]), pc(r[1]["umax"]), pc(r[2]["umax"]), r[2]["links"]))

# ------------------------------------------------------------------------------------------------ the speed at the source end
inside = max(r["umax_run"] for r in J("ends", "second", "density", "speed_A_n0_p0.1407.json")["rows"] if r["circ"].startswith("HA"))
out += ["", "## The speed at the source end itself", "",
        "The second code takes the largest speed of a run over its grid cells. The first of them lies half a grid cell inside the source end. With the density kept the speed at x = 0 itself goes above all of them for a few time steps, when a steep front leaves the cell there. "
        "`front.py` followed this step by step (the OR gate without noise at 0.1407, ends as in `out/`), on three grids, with the state at x = 0 from the start of each time step as in `out/` and at its middle. The largest speed in the grid cells of the whole run in `out/` is %.4f." % inside, "",
        "| grid | state at x = 0 from | largest speed at x = 0 | at time | mean speed there 0.05 to 0.15 time units later | time steps above the middle of the two | the same in time units | time steps with more than in the cells |", "|---|---|---|---|---|---|---|---|"]
for n in (240, 360, 480):
    for x, word in (("", "the start of the step"), ("_middle", "its middle")):
        d = J("ends", "front_density_RM%d%s.json" % (n, x)); s = d["steps"]; u = [abs(y[2]) for y in s]; k = u.index(max(u)); assert abs(s[k][0] - 45.96) < 0.01
        after = [abs(y[2]) for y in s if 0.05 <= y[0] - s[k][0] <= 0.15]; after = sum(after) / len(after); i = j = k
        while u[i - 1] > 0.5 * (u[k] + after):
            i -= 1
        while u[j + 1] > 0.5 * (u[k] + after):
            j += 1
        out.append("| RM%d | %s | %.4f | %.3f | %.3f | %d | %.4f | %d |" % (n, word, u[k], s[k][0], after, j - i + 1, (j - i + 1) * d["dt"], sum(y > inside for y in u)))
out += ["", "Most of what goes above the speeds in the grid cells comes from the state at the start of the step. What is left with the state at its middle is read as an overshoot of the front on the grid: it lasts five time steps on each of the three grids, so it gets shorter with the grid spacing and the time step but hardly lower, and behind the front the speed is far lower. "
        "The first code has a grid point at x = 0 and counts the speed there. With the density kept, at 0.1407 with thermal noise, its largest speed anywhere is %s. In the same time the speed at x = 0 with the two other forms, on RM240, is at most %s." % ("%.3f (as in `out/`) and %.3f (without its smaller error)" % tuple(entry(c, "density", "first", ["ha1_x0.95_f0", "ha1x_x0.95_f0_s12"], 1)[2] for c in (OLD, NEW)), " and ".join(
            "%.3f (%s)" % (max(abs(x[2]) for x in J("ends", "front_%s_RM240.json" % f)["steps"]), NAME[f]) for f in ("both_end", "pressure"))), "",
        "The speed at x = 0 over the whole run, from results of `out/` that were computed again with this speed recorded (second code, RM240):", "",
        "| depth | noise; slots | form | largest speed in the grid cells | largest speed at x = 0 | longest time above the ceiling of %.3f there, one cell, whole run (time units) |" % CEIL, "|---|---|---|---|---|---|"]
T = [("0.1407", ["A_n0_p0.1407"], 0, F3), ("0.1407", ["A_th_p0.1407_a", "A_th_p0.1407_b"], 1, F3), ("0.1407", ["A_2th_p0.1407_a"], 2, F3), ("0.1259", ["A_n0_p0.1259"], 0, ("density",)), ("0.1259", ["A_th_p0.1259"], 1, ("density",)),
     ("0.1555", ["A_n0_p0.1555"], 0, ("density",)), ("0.1555", ["A_th_p0.1555"], 1, ("density",)), ("0.1555", ["A_2th_p0.1555"], 2, ("density",))]
again = []
for p, tags, nA, forms in T:
    for f in forms:
        a, b, late, n = speeds("speed", f, tags, nA); _, slots, u = entry(OLD, f, "second", tags, nA); assert abs(a - u) < 1e-9 and n == slots, (f, tags, a, u, n, slots)
        again += [J("ends", "second", f, "speed_%s.json" % t)["largest_difference_from_out"] for t in tags]
        out.append("| %s | %s; %d | %s | %.4f | %.4f | %s |" % (p, WORD[nA], n, NAME[f], a, b, "none" if b <= CEIL else "%.2f" % late))
x = {f: max(b - a for a, b, _, _ in (speeds("speed", f, t, k) for t, k in ((["A_n0_p0.1407"], 0), (["A_th_p0.1407_a", "A_th_p0.1407_b"], 1), (["A_2th_p0.1407_a"], 2)))) for f in ("both_end", "pressure")}; assert x["both_end"] > 0 > x["pressure"]
a, b = speeds("speed", "density", ["A_th_p0.1407_a", "A_th_p0.1407_b"], 1)[:2]
out += ["", "These are %d results. Their waves differ from the stored ones by at most %.0e and their largest speeds by at most %.0e." % (len(again), max(x["wave"] for x in again), max(x["speed"] for x in again)), "",
        "If the speed at x = 0 were counted, the margin with the density kept would be %s at 0.1407 with thermal noise instead of %s. In the control at 0.1407 the largest speed at x = 0 is at most %.4f above the largest in the grid cells, with the pressure kept it is always below it." % (
    pc(b), pc(a), x["both_end"])]
out += ["", "The same without the smaller errors, from the runs of Table B10 themselves:", "", "| depth | noise; slots | form | largest speed in the grid cells | largest speed at x = 0 | longest time above the ceiling there |", "|---|---|---|---|---|---|"]
for p, tags, nA, forms in (("0.1407", ["A_n0_p0.1407"], 0, F3), ("0.1407", S2, 1, F3), ("0.1555", ["A_n0_p0.1555"], 0, ("density",)), ("0.1555", ["A_th_p0.1555"], 1, ("density",))):
    for f in forms:
        a, b, late, n = speeds("va_circ", f, tags, nA); assert abs(a - entry(NEW, f, "second", tags, nA)[2]) < 1e-12
        out.append("| %s | %s; %d | %s | %.4f | %.4f | %s |" % (p, WORD[nA], n, NAME[f], a, b, "none" if b <= CEIL else "%.4f" % late))

# ------------------------------------------------------------------------------------------------ the size of the wave
Z = {(k, w): J("ends", "sizes_p0.1440_N105_n%d_w%s.json" % (k, w)) for k, w in ((1, "0"), (4, "0"), (1, "0.01"), (4, "0.01"), (2, "0.005"))}
G = {q: {(r["form"], r["added"]): r for r in d["rows"]} for q, d in Z.items()}; ADDED = sorted({a for _, a in G[1, "0"]})
for q, d in Z.items():                                      # the growth again, from the stored sizes in every carrier period
    assert d["p"] == 0.144 and d["width"] == float(q[1]) and all(abs(math.log(r["Zabs_per_period"][40] / r["Zabs_per_period"][24]) / 16 * 0.247350 - r["rate"]) < 1e-12 and not r["dead"] for r in d["rows"])
out += ["", "## The size of the wave", "",
        "The third program (105 grid cells) at depth 0.1440, all runs with the same slow start of the pump, and after 12 carrier periods an added wave of ten different sizes (`sizes.py`). Growth per time unit over the carrier periods 24 to 40, in brackets the mean size of the wave there as a part of the rest density:", "",
        "| added | control | pressure kept | density kept, switch spread over 0.01 | the same, time steps a quarter as long | switch spread over 0.005, time steps half as long | density kept, sharp switch | the same, time steps a quarter as long |", "|---|---|---|---|---|---|---|---|"]
for a in ADDED:
    out.append("| %g | %s |" % (a, " | ".join("%+.4f (%.1e)" % (r["rate"], r["size"]) for r in (G[1, "0"]["both", a], G[1, "0"]["pressure", a], *(G[q]["density", a] for q in ((1, "0.01"), (4, "0.01"), (2, "0.005"), (1, "0"), (4, "0")))))))
x = [(G[1, "0.01"]["density", a]["size"], G[1, "0.01"]["density", a]["rate"]) for a in ADDED]; assert [g > 0 for _, g in x] == [False] * 9 + [True] and x[-1][0] > max(z for z, _ in x[:-1])
little = {w: sorted(r["rate"] for k in (1, 4) for (f, _), r in G[k, w].items() if f == "density" and r["size"] < 0.005) for w in ("0", "0.01")}; assert len(little["0"]) == len(little["0.01"]) == 10 and little["0.01"][-1] - little["0.01"][0] < 3e-4
half = sorted(r["rate"] for (f, _), r in G[2, "0.005"].items() if f == "density" and r["size"] < 0.005); assert len(half) == 5
flat = max(max(r["rate"] for (f, _), r in v.items() if f == g) - min(r["rate"] for (f, _), r in v.items() if f == g) for v in G.values() for g in ("both", "pressure"))
out += ["", "In the control and with the pressure kept the size does not matter: in each form the rates differ by at most %.4f, whatever the switch and the time step. With the density kept, and the switch spread, waves of up to %.2f fade and that of %.2f grows, with both time steps. So with the density kept the onsets of Tables B9 and B10 are those of a wave of several hundredths, as the start of the pump leaves it; a very small wave needs a deeper pump." % (math.ceil(1e4 * flat) / 1e4, x[-2][0], x[-1][0]), "",
        "With the sharp switch the growth of the five smallest waves lies anywhere between %+.4f and %+.4f, and it changes with the time step; with the spread switch it is %+.4f to %+.4f for all of them, and with half that spread %+.4f to %+.4f. A wave acts on the cell also by moving the moment at which the flow at x = 0 turns inward and the stress there jumps to zero. "
        "The program changes the conditions only at its time steps, and a small wave moves that moment by less than a step. So it is either not followed, or it gets a push of a fixed size in every period (a reading of these runs, not tested further). "
        "Therefore no onset of this form is taken from runs that start at a millionth with the sharp switch. In the first code the spread switch jumps too, from the stress of the source node's equation to the one continued from the inside (`forms.py`), so its runs from a millionth with the density kept are not used either." % (little["0"][0], little["0"][-1], little["0.01"][-1], little["0.01"][0], half[-1], half[0])]

# ------------------------------------------------------------------------------------------------ the grid next to the source end
NEAR, WAYS, r1, late = {}, ("both", "pressure", "inside", "equation"), 0.0, []
for k, r in ((5, 1), (5, 4), (5, 10), (10, 4)):
    for v in WAYS:
        d = J("ends", "fine_end", "cell_onset2_N%d_r%d_%s.json" % (21 * k, r, v)); assert (d["N"], d["refine"], d["way"]) == (21 * k, r, v); NEAR[k, r, v] = onset(d["rows"], "rate"); first = d["first"]
        if v in ("inside", "equation"):
            late += [(k, r, x["slow"] * 576.62) for x in d["rows"] if 0.141 <= x["p"] <= 0.1435]
        if r == 1 and v != "equation":                      # the grid of cell_third.py: its stored rates again
            have = {round(x["p"], 6): x["rate"] for x in J("out", "third", "cell_onset2_N105.json")["rows"] if x["form"] == ("density" if v == "inside" else v)}; both = [abs(have[round(x["p"], 6)] - x["rate"]) for x in d["rows"] if round(x["p"], 6) in have]; assert len(both) >= 4; r1 = max(r1, *both)
    NEAR[k, r, "first"], NEAR[k, r, "cells"] = first * 576.62, d["cells"]
assert r1 < 1e-12
out += ["", "## The grid next to the source end", "",
        "In the model the two ways to find the stress at x = 0 with the density kept are the same: while fluid flows out, the stress there is the one that comes back from the inside. The slowest of the three waves carries it, and what it brings in while fluid flows in gets only a short way into the cell of 289 nm before the flow turns. "
        "`cell_fine_end.py` is the third program on grids whose cells are 4 and 10 times shorter there. Its onsets of one cell, found as in the other tables:", "",
        "| grid cells as in `cell_third.py` | first cells shorter by a factor of | length of the first cell (nm) | grid cells | way of the slowest wave (nm) | control | pressure kept | density kept, stress from the inside | density kept, stress from its equation |", "|---|---|---|---|---|---|---|---|---|"]
for k, r in ((5, 1), (5, 4), (5, 10), (10, 4)):
    x = [s for a, b, s in late if (a, b) == (k, r)]
    out.append("| %d | %d | %.2f | %d | %.1f to %.1f | %s |" % (21 * k, r, NEAR[k, r, "first"], NEAR[k, r, "cells"], min(x), max(x), " | ".join("%.4f" % NEAR[k, r, v] for v in WAYS)))
x = [100 * (1 - NEAR[k, r, v] / NEAR[k, r, "both"]) for k, r in ((5, 4), (5, 10), (10, 4)) for v in ("inside", "equation")]
out += ["", "With a factor of 1 the program gives the growth rates of `cell_third.py` again, to %.0e. On the finer grids the two ways come together, %.1f to %.1f %% below the control on the same grid. The way of the slowest wave is that at depths from 0.1410 to 0.1435 (key `slow`), from its speed at x = 0 over the last period." % (r1, min(x), max(x))]

# ------------------------------------------------------------------------------------------------ the pump depths
raw = lambda *p: json.load(open(os.path.join(HERE, *p), encoding="utf-8"))["rows"]
moved, same, FINE = [], 0.0, os.path.join(HERE, "ends", "fine")
for f in sorted(glob.glob(os.path.join(FINE, "**", "cell_onset2_*.json"), recursive=True)):
    a = os.path.relpath(f, FINE).replace(os.sep, "/").split("/"); old = a[0] in ("as_out", "third"); t = a[1:] if a[0] == "as_out" else a
    base = [p for p in ((("out", *t), ("ends", "grids", *t)) if old else (("ends", *t),)) if os.path.exists(os.path.join(HERE, *p))]
    if not base:
        continue                                                    # these grids were run at the finer depths only
    new, coarse = raw("ends", "fine", *a), raw(*base[0]); key = "rate" if "rate" in new[0] else "g_late"
    for form in sorted({r.get("form", "") for r in new}):
        x, y = ([r for r in q if r.get("form", "") == form] for q in (new, coarse)); have = {round(r["p"], 6): r[key] for r in y}; both = {round(r["p"], 6) for r in x} & set(have)
        same = max(same, max(abs(r[key] - have[round(r["p"], 6)]) for r in x if round(r["p"], 6) in both)); v = onset(y, key), onset(y + [r for r in x if round(r["p"], 6) not in both], key)
        moved.append(("first" if "first" in a else "second" if "second" in a else "third", int("".join(c for c in a[-1][12:-5].split("_")[0] if c.isdigit())), form or a[-2], a[0] == "as_out", "start" in a, "stress" in a, *v))
bent = [m for m in moved if "density" in m[2]]; flat = max(abs(m[7] - m[6]) for m in moved if "density" not in m[2])
out += ["", "## The pump depths", "",
        "At first all onsets were read from runs at pump depths 0.0025 apart. The straight line from the last depth with a clear loss to the next one without is right only if the growth rate is straight in between. With the density kept it is not: it climbs to about zero within a part of the step and hardly rises above it. "
        "So the depths in between were run as well, 0.0005 apart (`fine/`), and every onset here and in `tables.md` is read from both together. At the depths that both have the growth rates are the same%s. The onsets with the density kept, from the first runs alone and with the depths in between:" % ("" if same == 0 else " to %.0e" % same), "",
        "| program | grid cells | switch | ends | stress at x = 0 | 0.0025 apart | with the depths in between |", "|---|---|---|---|---|---|---|"]
out += ["| %s | %d | %s | %s | %s | %.4f | %.4f |" % (c, n, "0.01" if "0.01" in f else "sharp", "as in `out/`" if o else "right, state from the start of the step" if s else "right", ("its own way", "the other way")[w], u, v) for c, n, f, o, s, w, u, v in sorted(bent)]
out += ["", "In the other forms, %d onsets, the growth rate is nearly straight in between, and the depths in between move them by at most %.4f." % (len(moved) - len(bent), math.ceil(1e4 * flat - 1e-6) / 1e4)]

# ------------------------------------------------------------------------------------------------ rounding errors
BITS, shaken = os.path.join(HERE, "ends", "rounding"), {}
for f in sorted(glob.glob(os.path.join(BITS, "*", "**", "cell_onset2_*.json"), recursive=True)):
    a = os.path.relpath(f, BITS).replace(os.sep, "/").split("/"); t = a[1:]; new = raw("ends", "rounding", *a); key = "rate" if "rate" in new[0] else "g_late"
    base = next(p for p in (("ends", *t), ("out", *t), ("ends", "grids", *t)) if os.path.exists(os.path.join(HERE, *p)))
    for form in sorted({r.get("form", "") for r in new}):
        x, y = ([r for r in q if r.get("form", "") == form] for q in (new, J(*base)["rows"])); have, now = {round(r["p"], 6): r[key] for r in y}, {round(r["p"], 6) for r in x}; both = [abs(r[key] - have[round(r["p"], 6)]) for r in x if round(r["p"], 6) in have]; assert len(both) >= 2
        shaken.setdefault(("first" if "first" in t else "second" if "second" in t else "third", int("".join(c for c in a[-1][12:-5] if c.isdigit())), NAME["both_end" if form == "both" else form or t[-2]], "stress" in t), []).append(
            (float(a[0]), a[0], max(both), onset(y, key), onset([r for r in y if round(r["p"], 6) not in now] + x, key)))
out += ["", "## Rounding errors", "",
        "The wave at the start, 0.002 of the rest density, was changed by a very small part of itself, at a few pump depths around the onset (`ends.py`, `SE_SEED`; `rounding/`). In the third program these are 0.1430 to 0.1440 in all three forms, below the onsets of the control and with the pressure kept: there only the growth rates are compared. A change by 1e-14 of itself is less than the last digit with which the density is stored. The onsets are read with the changed runs in the place of the stored ones:", "",
        "| program | grid cells | form | stress at x = 0 | wave changed by | largest change of a growth rate | onset | with the change |", "|---|---|---|---|---|---|---|---|"]
wild, calm = [], []
for (c, n, f, w), v in sorted(shaken.items()):
    z = [q[4] for q in sorted(v)]; (wild if max(q[2] for q in v) > 1e-5 else calm).append((c, n, f, max(q[2] for q in v)))
    out.append("| %s | %d | %s | %s | %s | %.1e | %.4f | %s |" % (c, n, f, ("its own way", "the other way")[w] if f == NAME["density"] else "\u2013", ", ".join(q[1] for q in sorted(v)), max(q[2] for q in v), v[0][3], "%.4f" % z[0] if "%.4f" % min(z) == "%.4f" % max(z) else "%.4f to %.4f" % (min(z), max(z))))
assert wild and all(q[:3] == ("second", 480, NAME["density"]) for q in wild), wild
out += ["", "With the density kept on 480 grid cells rounding errors matter in the second code: the growth rates change by up to %.4f and the onsets by up to %.4f. In all other cases of the table no rate changes by more than %s. On another processor the results of the second code with the density kept on 480 grid cells may therefore differ from the stored ones by about as much." % (math.ceil(1e4 * max(q[3] for q in wild)) / 1e4, math.ceil(1e4 * max(abs(q[4] - q[3]) for k, v in shaken.items() if k[:3] in {x[:3] for x in wild} for q in v)) / 1e4, (lambda x, e: "%de%d" % (math.ceil(x / 10.0 ** e - 1e-9), e))(max(q[3] for q in calm), math.floor(math.log10(max(q[3] for q in calm)))))]

text = "\n".join(out) + "\n"; fn = os.path.join(HERE, "ends.md"); bad = res["diff"] != 0
if sys.argv[1:] == ["--write"]:
    open(fn, "w", encoding="utf-8", newline="\n").write(text); print("ends.md written, %d lines" % len(out))
else:
    have = open(fn, encoding="utf-8", newline="").read(); bad = bad or have != text
    print("ends.md: rebuilt from the stored results, %s (%d lines)" % ("equal" if have == text else "DIFFERENT", len(out)))
    for a, b in zip(have.split("\n"), text.split("\n")):
        if a != b:
            print("   stored :", a); print("   rebuilt:", b)
print("%d cases, %d numbers compared between the two counts, %d differences" % (res["cases"], res["numbers"], res["diff"]))
sys.exit(1 if bad else 0)
