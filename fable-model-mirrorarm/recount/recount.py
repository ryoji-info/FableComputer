# -*- coding: utf-8 -*-
"""recount.py -- the counts of "The Fable Computer, Part VII" once more, from the stored rows of both codes.

usage (Python 3.8 or later with numpy; nothing else is needed, and no model is run):

    python recount/recount.py                    all parts, about 15 seconds; prints the tables, writes recount/recount.json
    python recount/recount.py arms gates         only these parts: contact round1 arms old gates state analogue

It needs the rows as plain .json files, so run it in a working copy (README.md, "How the results are stored").

WHAT IT DOES.  Every number printed here is worked out from the outputs of single arms (complex numbers, one for each
slot and read end) in the row files of contact/, model/, model2/ and model3/.  No result file, no table and no other
recount is opened.  compare_recount.py, beside this file, then sets the numbers against both codes' own result files and
against the tables as the paper prints them.

WHERE IT COMES FROM.  The rules are those of the paper's Appendix C (Part VI's Appendix C for its read with two ports;
model2/PLAN2.md, 1.5 and 1.6; model3/PLAN3.md with its amendments).  The program joins the readers of the study's blind
recounts into one: contact/recount_first/reader.py, contact/recount_second/reader.py, model/recount_first/my_reader.py,
model/recount_second/reader.py, model2/recount_first/reader2.py, model2/recount_second/hread.py and rowfiles.py,
model3/recount_first/reader3.py and model3/recount_second/reader3.py.  Those were written from the texts of the plans by
AI subagents before they opened the codes' own counts (what each had seen is said in the paper's Appendix D.4).  THIS
program is not blind: the AI subagent that put the package together wrote it when all counts were known.  What it adds is
one program for both codes and all steps, with the paper's names.

WORDS (the paper's).  "First" and "second" are the two codes.  A row is one run of one arm over 17 slots (more in the
loops); the first slot of a row is not counted.  A read end is the end of the carrier period over which an output is
taken, in model time units after the start of a slot; 42.864 is 10.60 ps.  "Wave" is the wave for unequal bits.  F is the
margin divided by the spread.  "x1" is thermal noise, "x2" twice the noise, "x0.5" half the noise.
"""
import glob
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
CODES = ("first", "second")
ANGLES = np.arange(720) * 0.5                                  # axes are scanned in steps of 0.5 degrees
ENDS5 = (38.864, 42.864, 46.864, 50.864, 54.864)               # read ends of the contact test and of rounds 1 and 2
ENDS3 = ENDS5[:3]                                              # read ends of round 3; the second one, 42.864, decides
SETTLING = 150.0                                               # the first code's rows settle this long before slot 0
SPEED_LIMIT, DENSITY_LIMIT = 0.36, 0.45                        # the study's limits for the fluid without noise


# ====================================================================================================== small tools
def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def files(folder, *patterns, leave_out=()):
    """the plain .json files of a folder that fit a pattern, in the order of their names"""
    found = [f for p in patterns for f in sorted(glob.glob(os.path.join(TOP, folder, p)))]
    found = [f for f in found if not f.endswith(".job.json") and not any(os.path.basename(f).startswith(x) for x in leave_out)]
    if not found:
        packed = glob.glob(os.path.join(TOP, folder, "*.json.gz"))
        sys.exit("no plain row files in %s%s" % (folder, ": they are packed; make a working copy with unpack.py" if packed else ""))
    return found


def complex_of(re, im):
    """two nested lists -> complex array; null (not read, or not kept in the package) becomes nan"""
    return np.array(re, dtype=float) + 1j * np.array(im, dtype=float)


def complex_pairs(x):
    """nested lists of [re, im] -> complex array; null becomes nan"""
    a = np.array(x, dtype=float)
    return a[..., 0] + 1j * a[..., 1]


def turn(z, degrees):
    """Re( z exp(-i theta) ): the part of z along the axis at this angle"""
    t = np.radians(degrees)
    return z.real * np.cos(t) + z.imag * np.sin(t)


def angle(z):
    return math.degrees(np.angle(z))


def rms(x):
    return math.sqrt(float(np.mean(np.asarray(x, float) ** 2)))


def before_loss(ends, slots, slot_length, lost_at, shift=0.0):
    """[read end][slot]: True where the read period ended before the row was lost (everywhere, if it was not lost)"""
    t = shift + slot_length * np.arange(slots)[None, :] + np.array(ends)[:, None]
    return np.ones(t.shape, bool) if lost_at is None else t < lost_at


def extremes(rows):
    """largest fluid speed and lowest density of the rows that were not lost (None: all lost, or not stored); how many were lost"""
    kept = [r for r in rows if not r["lost"]]
    return dict(speed=max((r["speed"] for r in kept), default=None),
                density=min((r["density"] for r in kept if r["density"] is not None), default=None), rows_lost=len(rows) - len(kept))


# ====================================================================================================== Part VI's read with two ports
# SUM from the difference of the two arms, CARRY and OR from their sum (the paper's Appendix C.4)
OUT = ("SUM", "CARRY", "OR")
INPUTS = "00 00 01 00 10 00 11 01 01 10 01 11 10 10 11 11 00".split()     # the bits (a, b) of slots 0 to 16, the same in every row
BIT_A, BIT_B = (np.array([int(x[k]) for x in INPUTS])[1:] for k in (0, 1))
WANT = {"SUM": BIT_A != BIT_B, "CARRY": (BIT_A & BIT_B) == 1, "OR": (BIT_A | BIT_B) == 1}


def two_port_axes(ya, yb):
    """axis (degrees), threshold and margin of each output, from the 16 counted slots of a pair of rows without noise"""
    d, s = ya - yb, ya + yb
    th = angle(d[(BIT_A == 1) & (BIT_B == 0)].mean())
    v = np.abs(turn(d, th))
    low, high = v[WANT["SUM"]].min(), v[~WANT["SUM"]].max()
    axes = {"SUM": (th, (low + high) / 2, (low - high) / 2)}
    v = turn(s[None, :], ANGLES[:, None])                                 # [angle][slot]
    for o in ("CARRY", "OR"):
        low, high = v[:, WANT[o]].min(1), v[:, ~WANT[o]].max(1)
        i = int(np.argmax(low - high))
        axes[o] = (float(ANGLES[i]), (low[i] + high[i]) / 2, (low[i] - high[i]) / 2)
    return axes


def two_port_values(ya, yb, axes):
    return {o: turn(ya - yb if o == "SUM" else ya + yb, axes[o][0]) for o in OUT}


def two_port_count(ya, yb, read, axes, quiet=None):
    """counts over the slots that were read; ya, yb, read: [pair][counted slot]; quiet: the values of the pair without noise"""
    v = two_port_values(np.where(read, ya, 0), np.where(read, yb, 0), axes)
    r = dict(slots=int(read.sum()), wrong={}, F={}, lowest_right={})
    for o in OUT:
        _, threshold, margin = axes[o]
        x = np.abs(v[o]) if o == "SUM" else v[o]
        right = (x > threshold) == WANT[o]
        good = read & right
        r["wrong"][o] = int((read & ~right).sum())
        r["F"][o] = margin / rms((v[o] - quiet[o])[read]) if quiet and read.any() else None
        r["lowest_right"][o] = float((np.abs(x - threshold) / margin)[good].min()) if good.any() else None
    return r


def smaller_f(r):
    """the smaller F of SUM and CARRY, by which clocks and read ends are chosen and which the paper's tables give"""
    return min(r["F"]["SUM"], r["F"]["CARRY"])


def pairs_of(rows, **want):
    """the pairs of rows that fit: outputs of arm A and arm B and what may be read, [pair][read end][counted slot], and the rows"""
    found = {}
    for r in rows:
        if all(r[k] == v for k, v in want.items()):
            key = (r["pair"], r["arm"])
            assert key not in found, ("a row is there twice", want, key)
            found[key] = r
    pairs = sorted({p for p, _ in found})
    assert len(found) == 2 * len(pairs), ("a pair is not complete", want)
    a, b = [found[p, "A"] for p in pairs], [found[p, "B"] for p in pairs]
    return dict(a=np.array([r["y"][:, 1:] for r in a]), b=np.array([r["y"][:, 1:] for r in b]), rows=a + b,
                read=np.array([(p["read"] & q["read"])[:, 1:] for p, q in zip(a, b)]),
                whole=np.array([not (p["lost"] or q["lost"]) for p, q in zip(a, b)]))


def tune(rows, **want):
    """one clock: at each read end the axes are frozen on the pair without noise and the 8 tuning pairs with thermal noise are
    counted; the read end with the largest smaller F is taken"""
    quiet, noisy = pairs_of(rows, scale=0, **want), pairs_of(rows, scale=1, **want)
    assert len(quiet["a"]) == 1 and len(noisy["a"]) == 8
    e, n = extremes(quiet["rows"]), extremes(noisy["rows"])
    out = dict(speed=e["speed"], density=e["density"], speed_with_noise=n["speed"], density_with_noise=n["density"],
               rows_lost=e["rows_lost"] + n["rows_lost"], drift=quiet["rows"][0].get("drift", 0.0))
    if not quiet["read"].all():                                           # the pair without noise was lost: no axes at this clock
        return dict(out, axes=None)
    best = None
    for j, end in enumerate(ENDS5):
        ya, yb = quiet["a"][0, j], quiet["b"][0, j]
        axes = two_port_axes(ya, yb)
        values = two_port_values(ya, yb, axes)
        count = two_port_count(noisy["a"][:, j], noisy["b"][:, j], noisy["read"][:, j], axes, values)
        if best is None or smaller_f(count) > smaller_f(best["tuning"]):
            z0, z1 = yb[BIT_B == 0].mean(), yb[BIT_B == 1].mean()         # the mean outputs of arm B for its two bits
            best = dict(j=j, read_end=end, axes=axes, values=values, tuning=count, margin={o: axes[o][2] for o in OUT},
                        wrong_without_noise=two_port_count(ya[None], yb[None], np.ones((1, 16), bool), axes)["wrong"],
                        size_bit0=float(abs(z0)), size_bit1=float(abs(z1)), angle_deg=angle(z1 / z0), wave=float(abs(z1 - z0)))
    return dict(best, **out)


def right_without_noise(t):
    return t["axes"] is not None and not any(t["wrong_without_noise"].values()) and all(m > 0 for m in t["margin"].values())


def test(rows, frozen, **want):
    """test rows, with the axes, thresholds and read end that tune() froze"""
    p, j = pairs_of(rows, **want), frozen["j"]
    if not len(p["a"]):
        return None
    ya, yb, read = p["a"][:, j], p["b"][:, j], p["read"][:, j]
    r = dict(two_port_count(ya, yb, read, frozen["axes"], frozen["values"]), **extremes(p["rows"]))
    if r["rows_lost"]:                                                    # two other ways to count lost rows (the paper's Table B2)
        zero = lambda y: np.where(np.isfinite(y), y, 0)
        r["missing_waves_read_as_zero"] = {k: v for k, v in two_port_count(zero(ya), zero(yb), np.ones(ya.shape, bool), frozen["axes"]).items()
                                           if k in ("slots", "wrong")}
        w = p["whole"]
        r["whole_pairs_only"] = {k: v for k, v in two_port_count(ya[w], yb[w], read[w], frozen["axes"]).items() if k in ("slots", "wrong")}
    return r


# ====================================================================================================== the rows of the contact test and of rounds 1 and 2
def row(set_, what, clock, scale, pair, arm, y, read, speed, density, lost, **more):
    """one row; y and read: [read end][slot]"""
    return dict(set=set_, what=what, clock=clock, scale=scale, pair=pair, arm=arm, y=y, read=read & np.isfinite(y), speed=speed,
                density=density, lost=bool(lost), **more)


def contact_rows(code):
    """the contact test; the set is (N or D: without or with drift, ohm um, exponent of the density, noise rule)"""
    out = []
    if code == "first":
        for f in files("contact/first2/rows", "*.json"):
            d = load(f)
            y = complex_of(d["Zre"], d["Zim"])
            for i, r in enumerate(d["job"]["rows"]):
                out.append(row((r["design"], r["R"], r["law"], r["rule"]), {"quarter": "less"}.get(r["kind"], r["kind"]), r["clock"], r["scale"],
                               r["pair"], r["arm"], y[i], np.ones(y[i].shape, bool), d["umax"][i], None, d["dead"][i], drift=r["J"]))
    else:
        for f in files("contact/second2/rows", "tune_*.json", "test_*.json", "less_*.json"):
            for r in load(f)["rows"]:
                y = complex_pairs(r["Z"]).T
                out.append(row((r["design"], r["R"], r["law"], r["rule"]), r["what"], r["clock"], r["scale"], r["pair"], r["arm"], y,
                               np.ones(y.shape, bool), r["umax"], r["density_min"], r["failed"], drift=r["J"]))
    return out


def odd(right, left):
    """the output of a mirrored arm: half the difference of its right and its left end"""
    return (right - left) / 2


def round1_rows(code):
    out = []
    if code == "first":
        for f in files("model/first/rows2", "*.json"):
            d = load(f)
            job = d["job"]
            y = odd(complex_of(d["Zright_re"], d["Zright_im"]), complex_of(d["Zleft_re"], d["Zleft_im"])) if job["geometry"] == "mirror" \
                else complex_of(d["Zre"], d["Zim"])
            for i, r in enumerate(job["rows"]):
                out.append(row(r["set"], {"half": "less"}.get(r["kind"], r["kind"]), r["clock"], r["noise_scale"], r["pair"], r["arm"], y[i],
                               before_loss(ENDS5, 17, job["slot"], d["dead_t"][i] if d["dead"][i] else None, SETTLING), d["umax"][i],
                               d["hmin"][i], d["dead"][i]))
    else:
        for f in files("model/second/rows", "tune_*.json", "test_*.json", "less_*.json"):
            d = load(f)
            for r in d["rows"]:
                y = odd(complex_pairs(r["Z_ends"]["right"]), complex_pairs(r["Z_ends"]["left"])) if "Z_ends" in r else complex_pairs(r["Z"])
                out.append(row(r["set"], r["what"], r["clock"], r["scale"], r["pair"], r["arm"], y.T,
                               before_loss(ENDS5, 17, d["slot"], r["failed_at"] if r["failed"] else None), r["umax"], r["density_min"], r["failed"]))
    return out


def round2_rows(code, folder):
    """round 2; folder "rows": the mirrored arms, "b_rows": Part VI's cell again.  Rows that only bridge to round 1 or test a time
    step are left out."""
    out = []
    if code == "first":
        words = {"old": "noise of round 1", "kap1": "kappa 1", "fine": "twice the cells"}
        for f in files("model2/first/" + folder, "*.json", leave_out=("bridge_", "half_", "finehalf_")):
            d = load(f)
            kind = os.path.basename(f).split("_")[0]
            y = complex_of(d["Z_re"], d["Z_im"])
            for i, r in enumerate(d["job"]["rows"]):
                what = words.get(kind, kind)
                if kind == "fine" and (r["noise_scale"] == 0 or "_ft1_" in r["tag"] or "_t1_" in r["tag"]):
                    what = "tune, twice the cells"                        # this file holds its own tuning rows
                out.append(row(r["set"], what, r["clock"], r["noise_scale"], r["pair"], r["arm"], y[i],
                               before_loss(ENDS5, 17, d["job"]["slot"], d["lost_at"][i], SETTLING), d["umax"][i], d["hmin"][i], d["lost"][i]))
    else:
        words = {"r1noise": "noise of round 1", "kappa1": "kappa 1", "finetune": "tune, twice the cells", "finetest": "twice the cells"}
        for f in files("model2/second/" + folder, "*.json", leave_out=("bridge_", "choice_")):
            d = load(f)
            for r in d["rows"]:
                right, left = complex_pairs(r["Z_ends"]["right"]), complex_pairs(r["Z_ends"]["left"])
                mirrored = d["sets"][r["set"]].get("kind", "mirror") == "mirror"
                out.append(row(r["set"], words.get(r["what"], r["what"]), r["clock"], r["scale"], r["pair"], r["arm"],
                               (odd(right, left) if mirrored else right).T, before_loss(ENDS5, 17, d["slot"], r["lost_at"]), r["umax"],
                               r["density_min"], r["lost"]))
    return out


# ====================================================================================================== the parts with two ports
def choose(clocks):
    """the paper's rule: among the admissible clocks the one with the largest smaller F; if none is admissible, among all"""
    good = [c for c in clocks if clocks[c]["admissible"]]
    return max(good or [c for c in clocks if clocks[c]["axes"]], key=lambda c: smaller_f(clocks[c]["tuning"]))


def entry(rows, clocks, main_clock, tests):
    """what goes into recount.json for one set and one code; tests: {name: (what, clock, noise scale)}"""
    e = dict(main_clock=main_clock, chosen_clock=choose(clocks), clocks=[dict(clock=c, **clocks[c]) for c in clocks], tests={})
    for name, (what, clock, scale) in tests.items():
        t = test(rows, clocks[clock], what=what, clock=clock, scale=scale)
        if t:
            e["tests"][name] = t
    return e


def main_clock(e):
    """the tuning entry of the clock at which the paper gives the numbers"""
    return next(c for c in e["clocks"] if c["clock"] == e["main_clock"])


CONTACT = [("without drift, ideal end", "N", 0, 0, "B"), ("with drift, ideal end", "D", 0, 0, "B"), ("without drift, 20 ohm um", "N", 20, 0, "B"),
           ("without drift, 57.2 ohm um", "N", 57.2, 0, "B"), ("without drift, 100 ohm um", "N", 100, 0, "B"),
           ("without drift, 150 ohm um", "N", 150, 0, "B"), ("without drift, 200 ohm um", "N", 200, 0, "B"),
           ("without drift, 65 ohm um, following density^-0.5", "N", 65, 0.5, "B"),
           ("without drift, 150 ohm um, following density^-0.26", "N", 150, 0.26, "B"), ("with drift, 57.2 ohm um", "D", 57.2, 0, "B"),
           ("with drift, 150 ohm um", "D", 150, 0, "B"), ("with drift, 65 ohm um, following density^-0.5", "D", 65, 0.5, "B"),
           ("without drift, 57.2 ohm um, Part VI's noise size", "N", 57.2, 0, "A"),
           ("without drift, 100 ohm um, Part VI's noise size", "N", 100, 0, "A")]


def slowest_wave(drift, level):
    """Part VI's rule 9: the smallest value along its cell of (wave speed - drift speed), S gate at the source end at this level"""
    lengths, edge = (136.056, 85.290, 136.056), 10.0 / (2 * math.atanh(0.8))
    x = (np.arange(20000) + 0.5) / 20000 * sum(lengths)
    h = 1 + level * 0.5 * (1 - np.tanh((x - lengths[0]) / edge))
    gap = (x > lengths[0]) & (x < lengths[0] + lengths[1])
    g, k = np.where(gap, 3.11452, 2.33589), np.where(gap, 0.430922, 0.361032)
    s = lambda q: (1 + q) / np.sqrt(1 + 2 * q)
    return float((np.sqrt(k) * s(g * np.sqrt(h)) / s(g) - drift / h).min())


def part_contact(result):
    sets = [dict(name=c[0], key=list(c[1:])) for c in CONTACT]
    for code in CODES:
        rows = contact_rows(code)
        for s in sets:
            mine = [r for r in rows if r["set"] == tuple(s["key"])]
            clocks = {c: tune(mine, what="tune", clock=c) for c in sorted({r["clock"] for r in mine if r["what"] == "tune"})}
            for t in clocks.values():                                     # Part VI's rule 9: speed with noise, slowest wave
                t["admissible"] = right_without_noise(t) and not t["rows_lost"] and t["speed_with_noise"] <= 0.386 and \
                    min(slowest_wave(t["drift"], level) for level in (-0.20, 0.40)) >= 0.429
            c = choose(clocks)
            s[code] = entry(mine, clocks, c, {"x%g" % n: ("test" if n >= 1 else "less", c, n) for n in (1, 2, 3, 4, 0.5, 0.25)})
        for s in sets:                                                    # the wave without a contact at Part VI's own clock
            ideal, clock = (sets[0], 0.14) if s["key"][0] == "N" else (sets[1], 0.06)
            s[code]["wave_left_percent"] = 100 * main_clock(s[code])["wave"] / next(c["wave"] for c in ideal[code]["clocks"] if c["clock"] == clock)
    result["contact"] = sets
    heading("THE CONTACT TEST (Tables 1 and B1): Part VI's half adder with a contact resistance in the path of the wave")
    say("Model's drift law, 0.85 ps.  The noise is fed in at the source end and raised with the contact, except in the last two sets,")
    say("for which only tuning rows were run (F of 128 slots).  Per cent: of the wave without a contact at Part VI's own clock (0.140 without,")
    say("0.060 with drift).  Wrong SUM/CARRY/OR of 1,024 slots.")
    table(["version and contact", "clock", "wave", "per cent", "F", "wrong, x1", "wrong, x2", "wrong, x0.5"], [
        [s["name"], both(s, lambda e: "%.3f" % e["chosen_clock"]), both(s, lambda e: "%.3f" % main_clock(e)["wave"]),
         both(s, lambda e: "%.0f" % e["wave_left_percent"]), both(s, lambda e: "%.1f" % smaller_f(e["tests"].get("x1", main_clock(e)["tuning"])))]
        + [both(s, lambda e: strokes(e["tests"][n]["wrong"]) if n in e["tests"] else "-") for n in ("x1", "x2", "x0.5")] for s in sets])


ROUND1 = [("Part VI's cell, ideal source end", "QB0"), ("the same, 150 ohm um in the path", "QB150"),
          ("the same, clock as one gate voltage", "QV150"), ("mirrored, Part VI's lengths, contacts 50 nm", "M50"),
          ("mirrored, Part VI's lengths, contacts 220 nm", "M220"), ("first new arm", "MC2"), ("first new arm, stronger levels", "MC1")]


def part_round1(result):
    sets = [dict(name=n, key=k) for n, k in ROUND1]
    for code in CODES:
        rows = round1_rows(code)
        for s in sets:
            mine = [r for r in rows if r["set"] == s["key"]]
            clocks = {c: tune(mine, what="tune", clock=c) for c in sorted({r["clock"] for r in mine if r["what"] == "tune"})}
            for t in clocks.values():
                t["admissible"] = right_without_noise(t) and not t["rows_lost"] and t["speed"] <= SPEED_LIMIT
            c = choose(clocks)
            s[code] = entry(mine, clocks, c, {"x1": ("test", c, 1), "x2": ("test", c, 2), "x0.5": ("less", c, 0.5)})
    result["round1"] = sets

    def twice(code, t):
        """the counts at twice the noise as each code counted the slots of lost rows"""
        if t["rows_lost"] == 128:
            return "all 128 rows lost"
        if not t["rows_lost"]:
            return strokes(t["wrong"])
        q = t["missing_waves_read_as_zero" if code == "first" else "whole_pairs_only"]
        return strokes(q["wrong"]) + ("" if code == "first" else " of %d" % q["slots"]) + " (%d lost)" % t["rows_lost"]
    heading("ROUND 1 (Table B2): thermal noise of the fluid, not yet smoothed; model's drift law, 0.85 ps; side contacts of 150 ohm um")
    say("Slots of lost rows at x2 as each code counted them: first code, a missing wave read as zero; second code, whole pairs only.")
    table(["cell", "clock", "wave", "F, x1", "wrong, x1", "wrong, x2", "wrong, x0.5", "first code, x2, slots really read"], [
        [s["name"], both(s, lambda e: "%.3f" % e["chosen_clock"]), both(s, lambda e: "%.3f" % main_clock(e)["wave"]),
         both(s, lambda e: "%.1f" % smaller_f(e["tests"]["x1"])), both(s, lambda e: strokes(e["tests"]["x1"]["wrong"])),
         "; ".join(twice(c, s[c]["tests"]["x2"]) for c in CODES), both(s, lambda e: strokes(e["tests"]["x0.5"]["wrong"]) if "x0.5" in e["tests"] else "-"),
         "%s of %d" % (strokes(s["first"]["tests"]["x2"]["wrong"]), s["first"]["tests"]["x2"]["slots"])] for s in sets])


ARMS = [("Part VI's lengths, mirrored; model's drift law, 0.85 ps", "M220-M-85", 0.140), ("first new arm; model's drift law, 0.85 ps", "MC2-M-85", 0.130),
        ("Part VI's lengths, mirrored; graphene's own, 0.85 ps", "M220-G-85", 0.140), ("first new arm; graphene's own, 0.85 ps", "MC2-G-85", 0.190),
        ("final arm; graphene's own, 0.85 ps", "A85-G-85", 0.185), ("first new arm; graphene's own, 0.40 ps", "MC2-G-40", 0.270),
        ("final arm; graphene's own, 0.40 ps", "A40-G-40", 0.255)]
OLD = [("Part VI without drift, model's drift law", "P6N-M", 0.120), ("Part VI without drift, graphene's own law", "P6N-G", 0.120),
       ("Part VI with drift, model's drift law", "P6D-M", 0.060), ("Part VI with drift, graphene's own law", "P6D-G", 0.060)]


def round2_set(rows, key, nominal):
    """one set of round 2: every tuned clock, the test rows at the clocks that were tested, and the variants of the model"""
    mine = [r for r in rows if r["set"] == key]
    clocks = {c: tune(mine, what="tune", clock=c) for c in sorted({r["clock"] for r in mine if r["what"] == "tune"})}
    for t in clocks.values():
        t["admissible"] = right_without_noise(t) and not t["rows_lost"] and t["speed"] <= SPEED_LIMIT and t["density"] >= DENSITY_LIMIT
    tests = {"x%d%s" % (n, "" if c == nominal else ", clock %.3f" % c): ("test", c, n)
             for c in sorted({r["clock"] for r in mine if r["what"] == "test"}) for n in (1, 2)}
    e = entry(mine, clocks, nominal, dict(tests, **{"x1, noise of round 1": ("noise of round 1", nominal, 1)}))
    if any(r["what"] == "kappa 1" for r in mine):                         # axes from the variant's own pair without noise
        j = clocks[nominal]["j"]
        q = pairs_of(mine, what="kappa 1", scale=0)
        axes = two_port_axes(q["a"][0, j], q["b"][0, j])
        e["tests"]["x1, kappa 1"] = test(mine, dict(j=j, axes=axes, values=two_port_values(q["a"][0, j], q["b"][0, j], axes)), what="kappa 1", scale=1)
    if any(r["what"] == "twice the cells" for r in mine) and key.startswith("A"):       # tuned anew on the finer grid
        e["tests"]["x1, twice the cells"] = test(mine, tune(mine, what="tune, twice the cells", clock=nominal), what="twice the cells", scale=1)
    return e


def part_arms(result):
    sets = [dict(name=n, key=k) for n, k, _ in ARMS]
    for code in CODES:
        rows = round2_rows(code, "rows")
        for s, (_, key, nominal) in zip(sets, ARMS):
            s[code] = round2_set(rows, key, nominal)
    result["arms"] = sets
    heading("THE HALF ADDER OF TWO ARMS (Table 6; round 2): wall-read arms, side contacts of 150 ohm um, Part VI's read with two ports")
    f = lambda n: lambda e: "%.1f" % smaller_f(e["tests"][n])
    table(["arm; drift law, friction time", "clock", "wave", "F, x1", "F, x2", "wrong, x1 and x2 together", "slots", "rows lost"], [
        [s["name"], "%.3f" % s["first"]["main_clock"], both(s, lambda e: "%.3f" % main_clock(e)["wave"]), both(s, f("x1")), both(s, f("x2")),
         both(s, lambda e: strokes({o: e["tests"]["x1"]["wrong"][o] + e["tests"]["x2"]["wrong"][o] for o in OUT})),
         both(s, lambda e: "%d + %d" % (e["tests"]["x1"]["slots"], e["tests"]["x2"]["slots"])),
         both(s, lambda e: "%d" % (e["tests"]["x1"]["rows_lost"] + e["tests"]["x2"]["rows_lost"]))] for s in sets])
    say("The same arms without noise (Table B3)")
    table(["arm; drift law, friction time", "output, bit 0", "output, bit 1", "angle", "largest speed", "lowest density"], [
        [s["name"]] + [both(s, lambda e: "%.*f" % (n, main_clock(e)[k]))
                       for k, n in (("size_bit0", 3), ("size_bit1", 3), ("angle_deg", 1), ("speed", 3), ("density", 3))] for s in sets])
    say("The same arms with noise (Table B4): F of SUM/CARRY/OR")
    table(["arm; drift law, friction time", "F, x1", "F, x2", "largest speed, x1", "lowest density, x1", "lowest density, x2"], [
        [s["name"]] + [both(s, lambda e: strokes(e["tests"][n]["F"], "%.1f")) for n in ("x1", "x2")]
        + [both(s, lambda e: "%.3f" % e["tests"][n][k]) for n, k in (("x1", "speed"), ("x1", "density"), ("x2", "density"))] for s in sets])
    say("Further cases (Table B5), 1,024 slots each: F of SUM/CARRY/OR (wrong SUM/CARRY/OR)")
    by = {s["key"]: s for s in sets}
    cases = [("final arm, 0.85 ps, full exchange at the contacts (kappa 1)", "A85-G-85", "x1, kappa 1"), ("final arm, 0.40 ps, kappa 1", "A40-G-40", "x1, kappa 1"),
             ("final arm, 0.85 ps, twice the grid cells", "A85-G-85", "x1, twice the cells"), ("first new arm, model's law, clock 0.150", "MC2-M-85", "x1, clock 0.150"),
             ("the same, twice the noise", "MC2-M-85", "x2, clock 0.150"), ("Part VI's lengths, model's law, noise of round 1", "M220-M-85", "x1, noise of round 1"),
             ("first new arm, model's law, noise of round 1", "MC2-M-85", "x1, noise of round 1")]
    table(["case", "first code", "second code"], [
        [n] + ["%s (%s)" % (strokes(t["F"], "%.1f"), strokes(t["wrong"])) if t else "not run" for t in (by[k][c]["tests"].get(q) for c in CODES)] for n, k, q in cases])
    say("The final arm at all clocks that were tuned (Table B13, wall-read part)")
    tuned_clocks([(ps, by[k]) for ps, k in (("0.85 ps", "A85-G-85"), ("0.40 ps", "A40-G-40"))], lambda c: smaller_f(c["tuning"]))


def tuned_clocks(sets, f):
    inside = lambda c: "yes" if c["speed"] <= SPEED_LIMIT and c["density"] >= DENSITY_LIMIT else "no"
    table(["friction time", "clock", "wave", "F, tuning rows", "largest speed", "lowest density", "inside the limits"], [
        [ps, "%.3f" % c["first"]["clock"], both(c, lambda e: "%.3f" % e["wave"]), both(c, lambda e: "%.1f" % f(e)), both(c, lambda e: "%.3f" % e["speed"]),
         both(c, lambda e: "%.3f" % e["density"]), both(c, inside)]
        for ps, s in sets for c in (dict(first=a, second=b) for a, b in zip(s["first"]["clocks"], s["second"]["clocks"]))])


def part_old(result):
    sets = [dict(name=n, key=k) for n, k, _ in OLD]
    for code in CODES:
        rows = round2_rows(code, "b_rows")
        for s, (_, key, nominal) in zip(sets, OLD):
            s[code] = round2_set(rows, key, nominal)
    result["old"] = sets
    heading("PART VI'S HALF ADDER AGAIN (Table 2, its first rows): ideal source end, this study's thermal noise, 0.85 ps")
    table(["version", "clock", "wave", "F, x1", "wrong, x1", "slots read", "rows lost", "largest speed without noise"], [
        [s["name"], "%.3f" % s["first"]["main_clock"], both(s, lambda e: "%.3f" % main_clock(e)["wave"]), both(s, lambda e: "%.1f" % smaller_f(e["tests"]["x1"])),
         both(s, lambda e: strokes(e["tests"]["x1"]["wrong"])), both(s, lambda e: "%d" % e["tests"]["x1"]["slots"]), both(s, lambda e: "%d" % e["tests"]["x1"]["rows_lost"]),
         both(s, lambda e: "%.4f" % main_clock(e)["speed"])] for s in sets])
    say("The other rows of Table 2 (150 ohm um in the path, Part V's pumped cell) come from held states and growth rates:")
    say("model2/first/stageB_first.json and model2/second/stageB_second.json.")


# ====================================================================================================== round 3: several arms on one read
class Round3:
    """All rows of one code in round 3 and the wall-read half adder of round 2 (sets C0-85 and C0-40)."""

    def __init__(self, code):
        self.code, self.rows, self.quiet = code, [], {}
        (self.load_first if code == "first" else self.load_second)()
        for r in self.rows:
            if r["scale"] == 0 and all(x in (0.0, 1.0) for x in r["levels"]):
                self.keep(r)

    def load_first(self):
        for f in files("model3/first/rows", "*.json") + files("model3/first/c2_rows", "*.json"):
            d, name = load(f), os.path.basename(f)
            y = complex_of(d["y_re"], d["y_im"])
            for i, r in enumerate(d["rows"]):
                kind = "twin" if "twin" in name else {"mode1": "program_mode_1", "mode2": "program_mode_2"}.get(r["kind"], r["kind"])
                q = dict(set=r["set"], kind=kind, group=r["group"], number=r["arm_number"], arm=d["job"]["arm"], width=r["W_over_W0"], friction=r["friction_ps"],
                         clock=r["clock"], scale=r["noise_scale"], levels=r["levels"], y=y[i], speed=d["umax"][i], density=d["hmin"][i], lost=bool(d["lost"][i]),
                         read=before_loss(ENDS3, d["job"]["slots"], d["job"]["slot"], d["lost_at"][i], SETTLING), is_twin=r.get("twin_of_scale") is not None,
                         stage=r.get("s_stage"), file=name)
                if "x_of_slot" in r:
                    q.update(x=r["x_of_slot"], counted=r["counted"], weight=r.get("w"), sign=r.get("sign_B"), variant=r.get("variant"))
                if "groups" in d:
                    q["stage_added"] = d["groups"][r["group"]]["stage_number"]
                self.rows.append(q)
        for name, fr, clock in (("A85-G-85", 0.85, 0.185), ("A40-G-40", 0.40, 0.255)):
            for kind, f in (("tune", "tune_%s.json" % name), ("random", "test_%s_c%.3f.json" % (name, clock))):
                d = load(files("model2/first/rows", f)[0])
                y = complex_of(d["Z_re"], d["Z_im"])[:, :3]
                for i, r in enumerate(d["job"]["rows"]):
                    if r["clock"] == clock:
                        self.of_round2(kind, fr, clock, r["pair"], r["arm"], r["noise_scale"], y[i], before_loss(ENDS3, 17, d["job"]["slot"], d["lost_at"][i], SETTLING),
                                       d["umax"][i], d["hmin"][i], d["lost"][i])

    def load_second(self):
        for f in files("model3/second/rows", "*.json", leave_out=("choice_", "c2_choice_")):
            d, name = load(f), os.path.basename(f)
            for r in d["rows"]:
                y = complex_pairs(r["y"]).T
                q = dict(set=r["set"], kind=r["kind"], group=r.get("group"), number=r.get("arm_index", 0), arm=r["arm_type"], width=r["W_over_W0"], friction=r["friction_ps"],
                         clock=r["clock"], scale=r["noise_scale"], levels=r["lam"], y=y, speed=r["umax"], density=r["density_min"], lost=bool(r["lost"]),
                         read=before_loss(ENDS3, y.shape[1], d["slot"], r["lost_at"]), is_twin=False, stage=r.get("s_stage"), file=name)
                if r.get("x") is not None:
                    q.update(x=r["x"], counted=r.get("counted"), weight=r.get("w"), sign=r.get("sign_B"), variant=r.get("variant"))
                if r.get("stage_random") is not None:
                    q["stage_added"] = r["stage_random"]
                self.rows.append(q)
        for name, fr, clock in (("A85-G-85", 0.85, 0.185), ("A40-G-40", 0.40, 0.255)):
            for f in files("model2/second/rows", "tune_%s_*.json" % name, "test_%s_*.json" % name):
                d = load(f)
                for r in d["rows"]:
                    if r["clock"] == clock:
                        y = odd(complex_pairs(r["Z_ends"]["right"]), complex_pairs(r["Z_ends"]["left"])).T[:3]
                        self.of_round2("tune" if r["what"] == "tune" else "random", fr, clock, r["pair"], r["arm"], r["scale"], y, before_loss(ENDS3, 17, d["slot"], r["lost_at"]),
                                       r["umax"], r["density_min"], r["lost"])

    def of_round2(self, kind, fr, clock, pair, arm, scale, y, read, speed, density, lost):
        k = "AB".index(arm)
        self.rows.append(dict(set="C0-%d" % round(100 * fr), kind=kind, group=pair, number=k, arm="A85, round 2", width=1.0, friction=fr, clock=clock, scale=scale,
                              levels=[float(x[k]) for x in INPUTS], y=y, read=read, speed=speed, density=density, lost=bool(lost), is_twin=False, stage=None))

    # The spread needs the same slot without noise.  The first code ran a twin without noise for every row with noise; it is found by its
    # levels.  The second code did not: its slot without noise is taken from any row without noise in which the arm has the same bits in this
    # slot and in the two slots before it (the arm keeps next to nothing for longer).
    def keep(self, r):
        name, b = (r["arm"], r["width"], r["friction"], r["clock"]), tuple(r["levels"])
        if self.code == "first":
            self.quiet.setdefault((name, b), r["y"])
        else:
            for k in range(len(b)):
                self.quiet.setdefault((name, k, b[max(0, k - 2):k + 1]), r["y"][:, k])

    def without_noise(self, r):
        name, b = (r["arm"], r["width"], r["friction"], r["clock"]), tuple(r["levels"])
        if self.code == "first":
            return self.quiet[name, b]
        return np.stack([self.quiet[name, k, b[max(0, k - 2):k + 1]] for k in range(len(b))], 1)

    def pick(self, **want):
        return [r for r in self.rows if all(r.get(k) == v for k, v in want.items())]

    def groups(self, rows, n):
        """rows -> groups: one row for every arm of the set, in the order of the arms"""
        g = {}
        for r in rows:
            key = (r["file"], r["group"]) if r["stage"] is not None else r["group"]
            assert r["number"] not in g.setdefault(key, {}), "an arm is twice in a group"
            g[key][r["number"]] = r
        assert g and all(sorted(x) == list(range(n)) for x in g.values()), "a group is not complete"
        return [[g[k][i] for i in range(n)] for k in sorted(g)]


def on_one_strip(group, y):
    """the read before it is projected: the outputs at the read end 42.864, added with the widths of the arms"""
    return sum(r["width"] * q[1] for r, q in zip(group, y))


def thresholds_from_single_arms(y, bit, n):
    """The rule for n equal arms on one read.  Along an axis a single arm gives values between a smallest and a largest one for bit 0, and
    between two others for bit 1.  From them follows the range of every read level; each threshold lies midway between two neighbouring
    ranges, and the margin is half their distance.  The axis with the largest smallest margin is taken."""
    best = None
    for deg in ANGLES:
        v = turn(y, deg)
        a0, a1 = v[bit == 0], v[bit == 1]
        low = [q * a1.min() + (n - q) * a0.min() for q in range(n + 1)]
        high = [q * a1.max() + (n - q) * a0.max() for q in range(n + 1)]
        margins = [(low[q] - high[q - 1]) / 2 for q in range(1, n + 1)]
        if best is None or min(margins) > min(best["margins"]):
            best = dict(axis=float(deg), thresholds=[(low[q] + high[q - 1]) / 2 for q in range(1, n + 1)], margins=margins)
    return best


def read_level(v, thresholds):
    """the number of thresholds below v"""
    return sum((v > c).astype(int) for c in thresholds)


GATES = {2: {"SUM": lambda q: q == 1, "CARRY": lambda q: q == 2, "OR": lambda q: q >= 1},
         3: {"majority": lambda q: q >= 2, "SUM": lambda q: q % 2 == 1, "CARRY": lambda q: q >= 2},
         7: {"bit 0": lambda q: q % 2 == 1, "bit 1": lambda q: q // 2 % 2 == 1, "bit 2": lambda q: q // 4 == 1}}


def one_read(store, groups, frozen, n, added=None):
    """Counts of a list of groups with frozen axis and thresholds; added [group][slot]: what a stage added to the read before it decided.
    Returns the counts, the bits that the arms held [group][arm][slot], the decoded levels and the counted slots."""
    held = np.array([[r["levels"] for r in g] for g in groups]).astype(int)
    level = held.sum(1)
    v = np.array([turn(on_one_strip(g, [r["y"] for r in g]), frozen["axis"]) for g in groups])
    quiet = np.array([turn(on_one_strip(g, [store.without_noise(r) for r in g]), frozen["axis"]) for g in groups])
    use = np.array([np.logical_and.reduce([r["read"][1] for r in g]) for g in groups])
    use[:, 0] = False
    judged = v if added is None else v + added
    got = read_level(judged, frozen["thresholds"])
    f = lambda e: min(frozen["margins"]) / rms(e[use]) if groups[0][0]["scale"] else None
    r = dict(groups=len(groups), slots=int(use.sum()), wrong_levels=int((got != level)[use].sum()),
             wrong={o: int((g(got) != g(level))[use].sum()) for o, g in GATES[n].items()}, F=f(v - quiet), **extremes([r for g in groups for r in g]))
    if added is not None and np.any(added):
        r["F_with_the_noise_of_the_stage"] = f(judged - quiet)
    return r, held, got, use


NOMINAL = {("A85", 0.85): 0.185, ("A85", 0.40): 0.255, ("A85S", 0.85): 0.260, ("A85S", 0.40): 0.375}         # clocks of the wall-read and the strip-read arm


def freeze(store, name, n, clock):
    """axis, thresholds and margins from the tuning groups without noise, and F from the same groups with thermal noise"""
    quiet, noisy = (store.groups(store.pick(set=name, kind="tune", scale=s, clock=clock), n) for s in (0, 1))
    y = np.concatenate([r["y"][1, 1:] for g in quiet for r in g])
    bit = np.concatenate([r["levels"][1:] for g in quiet for r in g])
    frozen = thresholds_from_single_arms(y, bit, n)
    q, t = one_read(store, quiet, frozen, n)[0], one_read(store, noisy, frozen, n)[0]
    return dict(frozen, clock=clock, smallest_margin=min(frozen["margins"]), wrong_levels_without_noise=q["wrong_levels"], F_tuning=t["F"], speed=q["speed"], density=q["density"],
                rows_lost=q["rows_lost"] + t["rows_lost"], wave=float(abs(y[bit == 1].mean() - y[bit == 0].mean())))


ON_ONE_READ = [("2 wall-read arms", "C0", "A85", 2), ("2 strip-read arms", "HS", "A85S", 2), ("3 wall-read arms", "G3", "A85", 3), ("7 wall-read arms", "G7", "A85", 7)]
KINDS = [("random", "random bits"), ("program_mode_1", "program bit changes every slot"), ("program_mode_2", "program bit changes every 4 slots")]


def part_gates(result, stores):
    sets = []
    for label, short, arm, n in ON_ONE_READ:
        for fr in (0.85, 0.40):
            s = dict(name="%s, %.2f ps" % (label, fr), key="%s-%d" % (short, round(100 * fr)))
            for code in CODES:
                store, name = stores[code], s["key"]
                e = dict(main_clock=NOMINAL[arm, fr], clocks=[freeze(store, name, n, c) for c in sorted({r["clock"] for r in store.pick(set=name, kind="tune")})], tests={})
                for kind, words in KINDS:
                    for scale in (1, 2):
                        rows = store.pick(set=name, kind=kind, scale=scale, clock=e["main_clock"], is_twin=False)
                        if not rows:
                            continue
                        t, held, got, use = one_read(store, store.groups(rows, n), main_clock(e), n)
                        if kind != "random":                              # the majority gate as AND while p = 0 and as OR while p = 1
                            a, b, p = held[:, 0], held[:, 1], held[:, 2]
                            wrong = ((got >= 2) != (np.where(p == 1, a | b, a & b) == 1)) & use
                            new = np.zeros_like(use)
                            new[:, 1:] = p[:, 1:] != p[:, :-1]
                            t.update(wrong_AND=int((wrong & (p == 0)).sum()), wrong_OR=int((wrong & (p == 1)).sum()),
                                     first_slots_after_a_change=int((use & new).sum()), wrong_in_them=int((wrong & new).sum()))
                        e["tests"]["%s, x%d" % (words, scale)] = t
                s[code] = e
            sets.append(s)
    result["gates"] = sets
    at = lambda e, n: [t for k, t in e["tests"].items() if k.endswith(", x%d" % n)]
    f = lambda n: lambda e: "%.1f" % min(t["F"] for t in at(e, n))
    all_wrong = lambda t: t["wrong_levels"] + sum(t["wrong"].values()) + t.get("wrong_AND", 0) + t.get("wrong_OR", 0)
    of = lambda k, form: lambda e: form % main_clock(e)[k]
    heading("SEVERAL ARMS ON ONE READ (Tables 8 and 9): graphene's own drift law; the outputs follow from the read level")
    say("The rows of the two wall-read arms are those of round 2, read here with thresholds.  F: the smallest of all tests of a set.")
    table(["arms, friction time", "clock", "smallest margin", "F, x1", "F, x2", "wrong levels and outputs", "slots per noise level", "rows lost"], [
        [s["name"], "%.3f" % s["first"]["main_clock"], both(s, of("smallest_margin", "%.3f")), both(s, f(1)), both(s, f(2)),
         both(s, lambda e: "%d" % sum(all_wrong(t) for t in e["tests"].values())), both(s, lambda e: "%d" % sum(t["slots"] for t in at(e, 1))),
         both(s, lambda e: "%d" % sum(t["rows_lost"] for t in e["tests"].values()))] for s in sets])
    three = [s for s in sets if s["key"].startswith("G3")]
    say("Slots right after a change of the program bit, per friction time and noise level: %s; wrong in them: %s" % (
        "; ".join("%d" % sum(t.get("first_slots_after_a_change", 0) for t in at(three[0][c], 1)) for c in CODES),
        "; ".join("%d" % sum(t.get("wrong_in_them", 0) for s in three for t in s[c]["tests"].values()) for c in CODES)))
    say()
    say("Axes and thresholds (Table B8)")
    line = lambda e: ", ".join("%+.3f" % c for c in main_clock(e)["thresholds"])
    table(["arms, friction time", "axis", "thresholds, first code", "thresholds, second code", "smallest margin", "largest speed", "lowest density"], [
        [s["name"], both(s, of("axis", "%.1f")), line(s["first"]), line(s["second"]), both(s, of("smallest_margin", "%.4f")), both(s, of("speed", "%.3f")), both(s, of("density", "%.3f"))]
        for s in sets])
    say("Every test (Table B9, first part)")
    table(["arms, friction time", "test", "slots", "F, x1", "F, x2", "wrong levels, x1 and x2"], every_test(sets))
    say("The strip-read arm at all clocks that were tuned (Table B13, strip-read part)")
    tuned_clocks([(s["name"].split(", ")[1], s) for s in sets if s["key"].startswith("HS")], lambda c: c["F_tuning"])


def every_test(sets):
    rows = []
    for s in sets:
        for k in s["first"]["tests"]:
            if k.endswith(", x1"):
                k2 = k[:-1] + "2"
                rows.append([s["name"], k[:-4] if not s["key"].startswith("C0") else "Part VI's 16 input changes", "%d" % s["first"]["tests"][k]["slots"],
                             both(s, lambda e: "%.1f" % e["tests"][k]["F"]), both(s, lambda e: "%.1f" % e["tests"][k2]["F"]),
                             both(s, lambda e: "%d" % (e["tests"][k]["wrong_levels"] + e["tests"][k2]["wrong_levels"]))])
    return rows


# ====================================================================================================== round 3: stored state
LOOPS = [("accumulator", "ACC", 2), ("serial adder", "SER", 3)]
LOOP_KINDS = [("toggle", "Part V's sequence"), ("hold", "hold"), ("hold_96", "hold over 96 slots"), ("words", "words")]


def part_state(result, stores):
    sets = []
    for label, short, n in LOOPS:
        for fr in (0.85, 0.40):
            s = dict(name="%s, %.2f ps" % (label, fr), key="%s-%d" % (short, round(100 * fr)))
            for code in CODES:
                store = stores[code]
                e = dict(main_clock=NOMINAL["A85", fr], clocks=[freeze(store, s["key"], n, NOMINAL["A85", fr])], tests={})
                for stage in (0, 1):
                    for kind, words in LOOP_KINDS:
                        for scale in (1, 2):
                            rows = [r for r in store.pick(set=s["key"], kind=kind, stage=stage, scale=scale) if "stage_added" in r]
                            if rows:
                                g = store.groups(rows, n)
                                t, held, got, use = one_read(store, g, main_clock(e), n, added=np.array([x[0]["stage_added"] for x in g], float))
                                t.update((accumulator if n == 2 else serial_adder)(held, got, use))
                                e["tests"]["%s, noise of the stage: %s, x%d" % (words, ("none", "as the read's")[stage], scale)] = t
                s[code] = e
            sets.append(s)
    result["state"] = sets
    at = lambda e, n: [t for k, t in e["tests"].items() if k.endswith(", x%d" % n)]
    f = lambda n: lambda e: "%.1f" % min(t["F"] for t in at(e, n))
    keys = ("wrong_levels", "wrong_updates", "reads_off_the_ideal_sequence", "wrong_sum_bits", "wrong_carries", "wrong_words")
    wrong = lambda n: lambda e: "%d" % sum(t.get(k, 0) for t in at(e, n) for k in keys)
    heading("STORED STATE (Table 11): wall-read arms, graphene's own drift law, ideal stage; per noise level, with and without noise of the stage")
    say("Wrong: read levels, updates, sum bits, carries and words together.  F: of the read alone, the smallest of all tests.")
    table(["set", "slots per noise level", "wrong, x1", "wrong, x2", "F, x1", "F, x2", "F at x1 with the stage's noise, first code", "rows lost", "bits written that are not the decision"], [
        [s["name"], "%d" % sum(t["slots"] for t in at(s["first"], 1)), both(s, wrong(1)), both(s, wrong(2)), both(s, f(1)), both(s, f(2)),
         "%.0f" % min(t["F_with_the_noise_of_the_stage"] for t in at(s["first"], 1) if "F_with_the_noise_of_the_stage" in t),
         both(s, lambda e: "%d" % sum(t["rows_lost"] for t in e["tests"].values())), both(s, lambda e: "%d" % sum(t["written_not_as_decided"] for t in e["tests"].values()))] for s in sets])
    say("Every test (Table B9, second part)")
    table(["set", "test", "slots", "F, x1", "F, x2", "wrong levels, x1 and x2"], every_test(sets))
    say("Lowest density of a grid cell in any row at x2: " + ", ".join("%s: %s" % (s["name"], both(s, lambda e: "%.3f" % min(t["density"] for t in at(e, 2)))) for s in sets))


def accumulator(held, got, use):
    """a <- a XOR b: the stage writes 1 if the read level is 1.  held [group][arm a, arm b][slot], got: the decoded level"""
    a, b, decided = held[:, 0], held[:, 1], (got == 1).astype(int)
    ideal, x = np.zeros_like(a), a[:, 0]
    for k in range(a.shape[1]):                                           # what the register should hold after each slot
        x = x ^ b[:, k]
        ideal[:, k] = x
    return dict(updates=int(use.sum()), wrong_updates=int((decided != a ^ b)[use].sum()), reads_off_the_ideal_sequence=int((decided != ideal)[use].sum()),
                written_not_as_decided=int((a[:, 1:] != decided[:, :-1]).sum()))


def serial_adder(held, got, use):
    """two words of 8 bits, lowest bit first, in the slots 1 to 8 and 9 to 16; arm c holds the carry and gets 0 before each word"""
    a, b, c = held[:, 0], held[:, 1], held[:, 2]
    r = dict(sum_bits=int(use.sum()), wrong_sum_bits=0, carries=int(use.sum()), wrong_carries=int(((got >= 2) != (a + b + c >= 2))[use].sum()), words=2 * len(a), wrong_words=0)
    for first in (1, 9):
        slots = np.arange(first, first + 8)
        total = ((a + b)[:, slots] << np.arange(8)).sum(1)
        wrong_bit = got[:, slots] % 2 != (total[:, None] >> np.arange(8)) & 1
        r["wrong_sum_bits"] += int(wrong_bit.sum())
        r["wrong_words"] += int((wrong_bit.any(1) | ((got[:, first + 7] >= 2) != (total >> 8 == 1))).sum())
    written = (got[:, :-1] >= 2).astype(int)
    written[:, [0, 8]] = 0
    return dict(r, written_not_as_decided=int((c[:, 1:] != written).sum()))


# ====================================================================================================== round 3: Part II's analogue unit
WIDTHS = {0.7: (1.2088, 0.7912), 0.5: (1.0, 1.0)}                          # widths of the arms A and B for the weight w, in standard widths


class Arm:
    """one arm with held gate levels: 41 levels from bit 0 to bit 1"""

    def __init__(self, levels, y):
        assert len(levels) == 41 and levels[0] == 0 and levels[-1] == 1
        self.p0, self.p1 = y[0], y[-1]
        self.axis, self.half = angle(self.p1 - self.p0), abs(self.p1 - self.p0) / 2
        self.bend = float(np.abs(self.u(y) - (2 * levels - 1)).max())

    def u(self, y):
        """the output along the arm's own axis, from -1 (bit 0) to +1 (bit 1)"""
        return turn(y - (self.p0 + self.p1) / 2, self.axis) / self.half


def held_rows(code, store):
    """the arms by (kind of arm, width, friction time), and the held outputs for inputs of zero by (kind, width, friction time, variant)"""
    levels, zero = {}, {}
    if code == "first":
        for f, kind in (("c2_held_raw.json", "A85"), ("c2_held_raw_strip.json", "A85S")):
            for r in load(os.path.join(TOP, "model3", "first", f))["rows"]:
                levels.setdefault((kind, r["W_over_W0"], r["friction_ps"]), []).append((r["lam"], complex(*r["y"][1])))
        for r in load(os.path.join(TOP, "model3", "first", "c2_held_x.json"))["rows"]:
            if not r["x"]:                                                # null: uncorrected inputs, both arms halfway between the bits
                zero[r["arm"], r["W_over_W0"], r["friction_ps"], "uncorrected" if r["x"] is None else "corrected"] = complex(*r["y"])
    else:
        for r in store.rows:                                              # held levels: the third slot counts
            if r["set"] is not None and r.get("file", "").startswith("c2_table_"):
                levels.setdefault((r["arm"], r["width"], r["friction"]), []).append((r["levels"][0], r["y"][1, 2]))
            elif r.get("file", "").startswith("c2_zero_"):
                zero[r["arm"], r["width"], r["friction"], r["variant"]] = r["y"][1, 2]
    return {k: Arm(*(np.array(x) for x in zip(*sorted(v, key=lambda q: q[0])))) for k, v in levels.items()}, zero


class Unit:
    """Two arms on one read as y = sqrt(w) x_A + sign sqrt(1-w) x_B"""

    def __init__(self, arms, zero, kind, fr, w, sign, variant):
        a = [arms[kind, width, fr] for width in WIDTHS[w]]
        self.a = (math.sqrt(w), sign * math.sqrt(1 - w))
        self.axis = angle(sum(width * (q.p1 - q.p0) for width, q in zip(WIDTHS[w], a)))
        # the read moves by "step" for one unit of y; the inputs were scaled down to the arm that moves it least
        self.step = min(width * q.half * math.cos(math.radians(q.axis - self.axis)) / abs(s) for width, q, s in zip(WIDTHS[w], a, self.a))
        self.zero = turn(sum(width * zero[kind, width, fr, variant] for width in WIDTHS[w]), self.axis)
        self.threshold = sum(abs(s) for s in self.a) / 3

    def reads(self, groups):
        """y as it should be and as it was read, for every counted slot"""
        want, got = [], []
        for g in groups:
            v = (turn(on_one_strip(g, [r["y"] for r in g]), self.axis) - self.zero) / self.step
            use = np.array(g[0]["counted"], bool) & g[0]["read"][1] & g[1]["read"][1]
            want.append((self.a[0] * np.array(g[0]["x"], float) + self.a[1] * np.array(g[1]["x"], float))[use])
            got.append(v[use])
        return np.concatenate(want), np.concatenate(got)

    def symbol(self, y):
        return (y > -self.threshold).astype(int) + (y > self.threshold).astype(int)


def find(entries, **key):
    """the entry with this key; it is added if it is not there yet"""
    for e in entries:
        if all(e[k] == v for k, v in key.items()):
            return e
    entries.append(dict(key))
    return entries[-1]


def part_analogue(result, stores):
    out = dict(arms=[], comparator=[], sign=[], ladder=[])
    for code in CODES:
        store = stores[code]
        arms, zero = held_rows(code, store)
        rows = lambda name, kind, fr, scale, **more: [r for r in store.pick(arm=kind, friction=fr, scale=scale, clock=NOMINAL[kind, fr], is_twin=False, **more)
                                                      if r["set"].split("-")[0] == name]
        for (kind, width, fr), q in arms.items():
            find(out["arms"], arm=kind, width=width, friction=fr)[code] = dict(
                size_bit0=abs(q.p0), angle_bit0=angle(q.p0), size_bit1=abs(q.p1), angle_bit1=angle(q.p1), largest_distance_from_a_straight_line=q.bend)
        for fr in (0.85, 0.40):
            for scale in (1, 2):                                          # one arm as a comparator: the read against the input
                d = np.concatenate([(arms["A85", 1.0, fr].u(r["y"][1]) - np.array(r["x"], float))[np.array(r["counted"], bool) & r["read"][1]] for r in rows("Q1", "A85", fr, scale)])
                find(out["comparator"], friction=fr, noise=scale)[code] = dict(reads=len(d), width=float(d.std()), shift=float(d.mean()))
            for variant in ("corrected", "uncorrected"):                  # the sign of the weighted sum; points with y = 0 are not counted
                for scale in (0, 1, 2):
                    e = dict(reads=0, wrong=0)
                    for w, sign in ((0.7, 1), (0.7, -1), (0.5, 1)):
                        want, got = Unit(arms, zero, "A85", fr, w, sign, variant).reads(store.groups(rows("Q2", "A85", fr, scale, weight=w, sign=sign, variant=variant), 2))
                        use = np.abs(want) > 1e-9
                        e["reads"] += int(use.sum())
                        e["wrong"] += int(((want > 0) != (got > 0))[use].sum())
                    find(out["sign"], friction=fr, variant=variant, noise=scale)[code] = e
            for name, kind, pairs, w, variant in [("Q3", "A85", 25, w, v) for w in (0.5, 0.7) for v in ("corrected", "uncorrected")] + [
                    ({"first": "Q3n", "second": "Q3G"}[code], "A85", 81, 0.7, "corrected"), ("Q3S", "A85S", 25, 0.7, "corrected")]:
                unit = Unit(arms, zero, kind, fr, w, 1, variant)
                for scale in (0, 1, 2) if pairs == 25 else (0, 1):        # the 2-bit ladder: below -T, between, above +T
                    want, got = unit.reads(store.groups(rows(name, kind, fr, scale, weight=w, variant=variant), 2))
                    find(out["ladder"], friction=fr, arm=kind, pairs=pairs, weight=w, variant=variant, noise=scale)[code] = dict(
                        reads=len(want), wrong=int((unit.symbol(want) != unit.symbol(got)).sum()))
    result["analogue"] = out
    heading("PART II'S ANALOGUE UNIT ON THE ARM (Tables 14 and B10)")
    say("The arms with held levels (Sections 4.2 and 10.2): outputs for the two bits, size at angle; bend: largest distance of u(lambda) from a straight line")
    table(["arm", "width", "friction time", "output, bit 0", "output, bit 1", "bend"], [
        ["strip-read" if q["arm"] == "A85S" else "wall-read", "%.4f" % q["width"], "%.2f ps" % q["friction"]]
        + [both(q, lambda e: "%.3f at %.1f" % (e["size_bit%d" % b], e["angle_bit%d" % b])) for b in (0, 1)] + [both(q, lambda e: "%.2f" % e["largest_distance_from_a_straight_line"])]
        for q in sorted(out["arms"], key=lambda q: (q["arm"], -q["friction"], -q["width"]))])
    say("One arm as a comparator: standard deviation of (output - input), in units of the input")
    table(["friction time", "noise", "reads", "width", "mean shift"], [
        ["%.2f ps" % q["friction"], "x%d" % q["noise"], both(q, lambda e: "%d" % e["reads"]), both(q, lambda e: "%.4f" % e["width"]), both(q, lambda e: "%+.4f" % e["shift"])] for q in out["comparator"]])
    of = lambda q: "%s of %d" % (both(q, lambda e: "%d" % e["wrong"]), q["first"]["reads"])
    say("Wrong signs of the weighted sum, three cases of weights together")
    table(["friction time", "inputs", "no noise", "x1", "x2"], [
        ["%.2f ps" % fr, v] + [of(find(out["sign"], friction=fr, variant=v, noise=n)) for n in (0, 1, 2)] for fr in (0.85, 0.40) for v in ("corrected", "uncorrected")])
    say("Wrong symbols of the 2-bit ladder")
    case = lambda q: (-q["friction"], q["arm"], q["pairs"], q["weight"], q["variant"])
    cell = lambda c, n: next((of(q) for q in out["ladder"] if case(q) == c and q["noise"] == n), "-")
    table(["friction time", "arms", "pairs", "weight", "inputs", "no noise", "x1", "x2"], [
        ["%.2f ps" % -c[0], "strip-read" if c[1] == "A85S" else "wall-read", "%d" % c[2], "%.1f" % c[3], c[4]] + [cell(c, n) for n in (0, 1, 2)] for c in sorted({case(q) for q in out["ladder"]})])


# ====================================================================================================== printing
def say(text=""):
    print(text, flush=True)


def heading(text):
    say("\n" + text)


def both(s, form):
    """a value of both codes, in the paper's order: first; second"""
    return "%s; %s" % (form(s["first"]), form(s["second"]))


def strokes(d, form="%d"):
    return "/".join(form % d[o] for o in OUT)


def table(head, rows):
    width = [max(len(r[i]) for r in [head] + rows) for i in range(len(head))]
    for r in [head, ["-" * w for w in width]] + rows:
        say("  " + " | ".join(c.ljust(w) for c, w in zip(r, width)).rstrip())
    say()


def plain(x):
    """what goes into recount.json: numbers with 12 digits, no arrays"""
    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items() if k not in ("axes", "values", "j", "drift")}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (int, np.integer)):
        return int(x)
    return float("%.12g" % x) if isinstance(x, (float, np.floating)) else x


def main():
    two_ports = {"contact": part_contact, "round1": part_round1, "arms": part_arms, "old": part_old}
    one = {"gates": part_gates, "state": part_state, "analogue": part_analogue}
    parts = sys.argv[1:] or list(two_ports) + list(one)
    if any(p not in two_ports and p not in one for p in parts):
        sys.exit(__doc__)
    start, result = time.time(), {}
    say("The Fable Computer, Part VII: a recount from the stored rows.  Two values with a semicolon: first code; second code.")
    for p in two_ports:
        if p in parts:
            two_ports[p](result)
    if any(p in one for p in parts):
        stores = {c: Round3(c) for c in CODES}
        for p in one:
            if p in parts:
                one[p](result, stores)
    if len(sys.argv) == 1:
        with open(os.path.join(HERE, "recount.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(plain(result), f, indent=1, allow_nan=False)
        say("\nwritten: recount/recount.json")
    print("%.0f s" % (time.time() - start), file=sys.stderr)


if __name__ == "__main__":
    main()
