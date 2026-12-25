# -*- coding: utf-8 -*-
"""Reads the runs of 23 December 2026 at the ends of the cell and prints what the paper takes from them: the last three rows of
Table B10, Table B11 and the table of shares under it, Table B12, and the numbers of Sections 6.11 and 8 and of the places that
repeat them, each with the first words of the sentence it belongs to.  It opens only the files of its own folder and runs no model.
README.md says what each file holds.

    python control/ends/read.py            the numbers as the paper rounds them
    python control/ends/read.py digits     the same with two more digits

Python's standard library is enough.  It reads the plain .json files of a working copy, or the packed ones as the repository holds
them."""
import cmath
import gzip
import itertools
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MORE = 2 if "digits" in sys.argv[1:] else 0
CEILING, LIMIT = 0.429, 0.386            # velocity ceiling; largest speed that the design rule allows on the tuning rows (Appendix C, rule 9)
READ_END, SLOT = 38.864, 2               # held states: read end 38.864, third slot (captions of Tables B9 and B11)
K_DRAIN, VOLT = 0.361032, 0.634          # stiffness over an S gate (Table A2); volts per unit of the model's potential (Section 8)
KEPT = ("density", "pressure")           # what the source end keeps while fluid flows out


def load(name):
    path = os.path.join(HERE, *name.split("/"))
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    with gzip.open(path + ".gz") as f:
        return json.loads(f.read().decode("utf-8"))


# ================================================================================================================ held bit states
# The designs: "final" is the final design; "0.140" and "0.120" are the control without drift at these clocks.
CASE = {"D 0.060 bit 0": ("final", 0), "D 0.060 bit 1": ("final", 1), "final design, bit 0": ("final", 0), "final design, bit 1": ("final", 1),
        "N 0.140 bit 0": ("0.140", 0), "N 0.140 bit 1": ("0.140", 1), "no drift, 0.140, bit 0": ("0.140", 0), "no drift, 0.140, bit 1": ("0.140", 1),
        "N 0.120 bit 0": ("0.120", 0), "N 0.120 bit 1": ("0.120", 1), "no drift, 0.120, bit 0": ("0.120", 0), "no drift, 0.120, bit 1": ("0.120", 1)}
DESIGNS = ("final", "0.140", "0.120")


def phasor(row, file):
    return complex(*row["Z"][SLOT][file["read_ends"].index(READ_END)])


def first_code(cells):
    """(number of conditions, stress exactly zero or not, mirror of the current) -> (design, bit) -> (drain phasor, largest speed)"""
    file, out = load("raw_first_%d.json" % cells), {}
    for r in file["rows"]:
        assert not r["dead"]
        out.setdefault((r["number"], r["zero"], r["mirror"]), {})[CASE[r["state"]]] = (phasor(r, file), r["umax"])
    return out


def second_code(cells):
    """(place of the density, number of conditions, place of the drain condition, time of the state at x = 0) -> (design, bit)
    -> (drain phasor, largest speed at the centres of the grid cells, largest speed at x = 0 where it was stored).
    A few states stand in two of the files; the first one is taken (the two agree to rounding)."""
    out = {}
    for name in ("raw_second_ghost_%d.json", "raw_second_ghostp_%d.json", "raw_second_x0_%d.json"):
        file = load(name % cells)
        for r in file["rows"]:
            assert not r["bad"]
            where = r["place"] + ("" if r.get("ghostq", "speed") == "speed" else ", waves")
            out.setdefault((where, r["number"], r["drain"], r.get("time", "-")), {}).setdefault(CASE[r["state"]], (phasor(r, file), r["umax"], r["umax_x0"]))
    file = load("t2_%d.json" % cells)
    for r in file["rows"]:
        assert not r["bad"]
        number = {"both_end": "two", "density": "one", "pressure": "pressure"}[r["form"]]
        drain = {"published": "outside", "end": "end"}[r["drain"]]
        out.setdefault(("x0", number, drain, r["face"]), {}).setdefault(CASE[r["case"]], (phasor(r, file), r["umax_all"], r["umax_x0"]))
    return out


def third_program():
    out = {}
    for r in load("raw_third_400.json")["rows"]:
        out.setdefault(r["form"], {})[CASE[r["case"]]] = (complex(*r["Z"]), r["umax"])
    return out


WAVES, SPEEDS = ("wave 0", "wave 1", "unequal"), ("speed 0", "speed 1")


def value(states, design, what):
    """what the two bit states of a design give: the sizes of their drain waves, the wave for unequal bits, the largest fluid speeds,
    the angle from bit 0 to bit 1 in degrees, the size of bit 1 over that of bit 0 in dB"""
    (z0, u0), (z1, u1) = states[design, 0][:2], states[design, 1][:2]
    if what == "angle":
        return math.degrees(cmath.phase(z1 / z0))
    if what == "dB":
        return 20 * math.log10(abs(z1 / z0))
    return {"wave 0": abs(z0), "wave 1": abs(z1), "unequal": abs(z1 - z0), "speed 0": u0, "speed 1": u1, "speed": max(u0, u1)}[what]


def percent(x, y):
    """x minus y, in percent of y"""
    return 100 * (x - y) / y


FIRST, SECOND, THIRD = first_code(99), second_code(240), third_program()
FIRST_FINE, SECOND_FINE = first_code(199), second_code(480)

# The settings of the ends that the tables compare.  NUMBER: the right number of conditions, with the density or the pressure kept.
NUMBER = {"density": "one", "pressure": "pressure"}
PUBLISHED_1, PUBLISHED_2 = ("two", False, "even"), ("outside", "two", "outside", "-")
SAME_1, SAME_2 = ("two", True, "even"), ("x0", "two", "outside", "start")           # the same two conditions, exactly at x = 0
NUMBER_1 = {k: (NUMBER[k], False, "even") for k in KEPT}                             # the right number, all else as published
NUMBER_2 = {k: ("outside", NUMBER[k], "outside", "-") for k in KEPT}
PLACE_TOO_2 = {k: ("x0", NUMBER[k], "outside", "start") for k in KEPT}               # the right number and the density at x = 0
ALL_1 = {k: (NUMBER[k], True, "mass") for k in KEPT}                                 # every end put right
ALL_2 = {k: ("x0", NUMBER[k], "end", "mid") for k in KEPT}


def gap(key1, key2, design, what, fine=False):
    """first code minus second code, in percent of the second"""
    one, two = (FIRST_FINE, SECOND_FINE) if fine else (FIRST, SECOND)
    return percent(value(one[key1], design, what), value(two[key2], design, what))


def shares(design, what, kept, fine=False, at_x0=False):
    """the share of every error in the published gap, in percent of it: what goes when the error is put right, averaged over all orders of
    putting the errors right.  -> error: (average, smallest, largest), and "left".
    at_x0: count the second code's speed at x = 0 itself where it was stored."""
    one, two = (FIRST_FINE, SECOND_FINE) if fine else (FIRST, SECOND)
    number = NUMBER[kept]

    def code1(right):                                                    # right: the errors that are put right
        return value(one[number if "number" in right else "two", "stress" in right, "mass" if "mirror" in right else "even"], design, what)

    def code2(right):
        inside = "place" in right
        states = two["x0" if inside else "outside", number if "number" in right else "two", "end" if "drain" in right else "outside",
                     ("mid" if "middle" in right else "start") if inside else "-"]
        if at_x0:
            states = {k: (z, max(u, u0 or 0)) for k, (z, u, u0) in states.items()}
        return value(states, design, what)

    whole = code1(()) - code2(())
    out = {}
    for code, sign, errors in ((code1, -1, ("number", "stress", "mirror")), (code2, 1, ("place", "number", "drain", "middle"))):
        steps = {e: [] for e in errors}
        for order in itertools.permutations(errors):
            for i, e in enumerate(order):
                steps[e].append(sign * 100 * (code(order[:i + 1]) - code(order[:i])) / whole)
        for e, s in steps.items():                                       # the number is an error of both codes: its two parts add up
            a, low, high = out.get(e, (0, 0, 0))
            out[e] = (a + sum(s) / len(s), low + min(s), high + max(s))
    out["left"] = (100 * (code1(("number", "stress", "mirror")) - code2(("place", "number", "drain", "middle"))) / whole,)
    return out


THREE = (("0.140", "wave 0"), ("0.140", "speed 0"), ("final", "unequal"))    # the three gaps that Section 6.11 follows
SHARE = {(k, g): shares(*g, kept=k) for k in KEPT for g in THREE}
SHARE_FINE = {g: shares(*g, kept="density", fine=True) for g in THREE}       # on the finer grids not every setting was run with the pressure
SHARE_X0 = shares("0.140", "speed 0", kept="density", at_x0=True)

# ================================================================================================================ all 32 held states
Z0, Z1 = (-0.2, 0.0), (0.4, 0.0)                                             # levels of the two S gates for bit 0 and bit 1
GRID = ((0.7, 0.0197, (-0.1, 0.0), (0.1, 0.0)), (0.7, 0.04, (-0.1, 0.0), (0.1, 0.0)), (0.7, 0.0197, (-0.1, 0.0), (0.3, 0.0)),
        (0.7, 0.04, (-0.1, 0.0), (0.3, 0.0)), (0.7, 0.04, (-0.05, 0.0), (0.3, 0.0)), (0.7, 0.04, (0.0, 0.0), (0.4, 0.4)),
        (0.5, 0.03, Z0, (0.2, 0.0)), (0.5, 0.06, Z0, (0.2, 0.0)), (0.5, 0.06, Z0, Z1), (0.5, 0.06, (-0.1, 0.0), Z1))    # Table 2: bias, clock, levels
POINTS = GRID + tuple((0.0, clock, Z0, Z1) for clock in (0.06, 0.08, 0.1, 0.12, 0.14)) + ((0.6, 0.075, (-0.05, 0.0), Z1),)


def all_states(code, cells, held, published, right):
    """ends -> (bias, clock, levels of the two S gates) -> (drain phasor, largest speed), for all 32 states that both codes ran: the ten
    grid points of Table 2, the control at its five clocks, the other levels of Figure 4 and the alternative design"""
    out = {"published": {}, "density": {}, "pressure": {}}
    for name in ("raw_table2_%s_%d.json", "raw_fig4_%s_%d.json"):
        file = load(name % (code, cells))
        for r in file["rows"]:
            assert not r["bad"]
            out[r["ends"]][r["bias"], r["clock"], tuple(r["level"])] = (phasor(r, file), r["umax"])
    for ends in out:                                                     # the control at 0.140 and 0.120 stands in the files of Table B11
        for design, clock in (("0.140", 0.14), ("0.120", 0.12)):
            for bit, level in ((0, Z0), (1, Z1)):
                out[ends][0.0, clock, level] = held[published if ends == "published" else right[ends]][design, bit][:2]
        assert len(out[ends]) == 32
    return out


ALL_STATES_1 = all_states("first", 99, FIRST, PUBLISHED_1, ALL_1)
ALL_STATES_2 = all_states("second", 240, SECOND, PUBLISHED_2, ALL_2)


def at_point(states, point, what):
    bias, clock, level0, level1 = point
    return value({("point", 0): states[bias, clock, level0], ("point", 1): states[bias, clock, level1]}, "point", what)


def compare_all(x, y):
    """x against y in percent over all 32 states: (sizes of the waves and waves for unequal bits, fluid speeds)"""
    waves = [percent(abs(x[s][0]), abs(y[s][0])) for s in x] + [percent(at_point(x, p, "unequal"), at_point(y, p, "unequal")) for p in POINTS]
    return waves, [percent(x[s][1], y[s][1]) for s in x]


# ================================================================================================================ rows with noise
# The read rules of the half adder (paper, Appendix C, rules 1 to 9), written out once more.
BITS = {"A": (0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0), "B": (0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0)}
COUNTED = range(1, 17)                                                       # slot 0 is not counted
RIGHT = {"SUM": [a ^ b for a, b in zip(BITS["A"], BITS["B"])], "CARRY": [a & b for a, b in zip(BITS["A"], BITS["B"])],
         "OR": [a | b for a, b in zip(BITS["A"], BITS["B"])]}


def rows_first():
    """(design, clock, tune or test, noise level) -> pair -> arm -> (phasors [slot][read end], largest speed)"""
    out = {}
    for name in ("first/tune_0.json", "first/test_0.json", "first/test_1.json"):
        file = load(name)
        for i, r in enumerate(file["job"]["rows"]):
            assert not file["dead"][i] and tuple(r["bits"]) == BITS[r["arm"]]
            z = [[complex(file["Zre"][i][e][k], file["Zim"][i][e][k]) for e in range(5)] for k in range(17)]
            out.setdefault((r["design"], r["clock"], r["kind"], r["scale"]), {}).setdefault(r["pair"], {})[r["arm"]] = (z, file["umax"][i])
    return out


def rows_second():
    out = {}
    for name in ("second/tune_01.json", "second/test_01.json", "second/test_02.json"):
        for r in load(name)["rows"]:
            assert not r["failed"]
            z = [[complex(*x) for x in slot] for slot in r["Z"]]
            out.setdefault((r["design"], r["clock"], r["what"], r["scale"]), {}).setdefault(r["pair"], {})[r["arm"]] = (z, r["umax"])
    return out


def ports(pair, e):
    """rule 2: the difference port and the sum port of a pair of arms at read end e, slot by slot"""
    a, b = [z[e] for z in pair["A"][0]], [z[e] for z in pair["B"][0]]
    return [x - y for x, y in zip(a, b)], [x + y for x, y in zip(a, b)]


def axes(pair, e):
    """rules 3 to 5: angle of the axis, threshold and margin of SUM, CARRY and OR, from the noise-free pair"""
    difference, total = ports(pair, e)

    def middle(v, output):
        low, high = min(v[k] for k in COUNTED if RIGHT[output][k]), max(v[k] for k in COUNTED if not RIGHT[output][k])
        return (low + high) / 2, (low - high) / 2

    angle = cmath.phase(sum(difference[k] for k in COUNTED if BITS["A"][k] == 1 and BITS["B"][k] == 0))
    out = {"SUM": (angle,) + middle([abs((z * cmath.exp(-1j * angle)).real) for z in difference], "SUM")}
    for output in ("CARRY", "OR"):
        tried = []
        for n in range(720):                                             # steps of 0.5 degrees
            angle = math.radians(0.5 * n)
            tried.append((angle,) + middle([(z * cmath.exp(-1j * angle)).real for z in total], output))
        out[output] = max(tried, key=lambda t: t[2])
    return out


def projections(pair, e, ax):
    difference, total = ports(pair, e)
    return {o: [(z * cmath.exp(-1j * ax[o][0])).real for z in (difference if o == "SUM" else total)] for o in ax}


def judge(pairs, clean, e, ax):
    """rule 7: wrong decisions of all three outputs together, figure of merit of each, and the number of slots, for the rows of one noise level"""
    without, wrong, square, slots = projections(clean, e, ax), 0, dict.fromkeys(ax, 0.0), 0
    for pair in pairs:
        v = projections(pair, e, ax)
        slots += len(COUNTED)
        for o in ax:
            for k in COUNTED:
                level = abs(v[o][k]) if o == "SUM" else v[o][k]
                wrong += (level > ax[o][1]) != bool(RIGHT[o][k])
                square[o] += (v[o][k] - without[o][k]) ** 2
    return wrong, {o: ax[o][2] / math.sqrt(square[o] / slots) if square[o] else math.inf for o in ax}, slots


def half_adder(rows, design, clock):
    """the tuning rows and the test rows of one design and clock in one code"""
    fastest = lambda pairs: max(arm[1] for pair in pairs for arm in pair.values())
    clean, = rows[design, clock, "tune", 0].values()
    tune = list(rows[design, clock, "tune", 1].values())
    tried = []
    for e in range(5):                                                   # rule 8: the read end with the largest smaller F of SUM and CARRY
        ax = axes(clean, e)
        wrong, merit, slots = judge(tune, clean, e, ax)
        tried.append((min(merit["SUM"], merit["CARRY"]), e, ax, wrong, slots))
    merit, e, ax, wrong, slots = max(tried, key=lambda t: t[0])
    assert wrong == 0 and judge([clean], clean, e, ax)[0] == 0           # no wrong output on the tuning rows, with noise and without
    out = dict(margin=ax["SUM"][2], merit=merit, tune_speed=fastest(tune), tune_slots=slots, wrong={}, slots={}, speed={})
    for level in (1, 2, 3, 4):                                           # the noise in units of the thermal noise
        if (design, clock, "test", level) in rows:
            pairs = list(rows[design, clock, "test", level].values())
            out["wrong"][level], _, out["slots"][level] = judge(pairs, clean, e, ax)
            out["speed"][level] = fastest(pairs)
    return out


ROWS_1, ROWS_2 = rows_first(), rows_second()
FINAL, CONTROL_140, CONTROL_120 = [(half_adder(ROWS_1, *key), half_adder(ROWS_2, *key)) for key in (("D", 0.06), ("N", 0.14), ("N", 0.12))]


# ================================================================================================================ Section 8
def section8():
    """(code, own or next cell, ends, bias, amplitude) -> (steady shift of the density at the drain, largest speed); None: the run broke down"""
    out = {}
    for name, code in (("section8_first.json", "first"), ("section8_second.json", "second"), ("section8_more.json", "second"),
                       ("section8_small.json", "second")):
        for r in load(name)["rows"]:
            good = r["finite"] if "finite" in r else not r["dead"]
            out[code, r["kind"], r["ends"], r["bias"], r["amp"]] = (r["drain"], r["umax"]) if good else None
    return out


SHIFT = section8()


def usable(kept):
    """the largest steady shift in a following cell whose fluid stays below the ceiling: (shift, speed, amplitude, bias)"""
    return max((v[0], v[1], key[4], key[3]) for key, v in SHIFT.items() if key[1:3] == ("next cell", kept) and v and v[1] <= CEILING)


# ================================================================================================================ printing
def num(x, digits):
    s = "%.*f" % (digits + MORE, x)
    return s[1:] if s[0] == "-" and float(s) == 0 else s                 # no "-0"


def nums(values, digits, between=" / ", unit=""):
    return between.join(num(v, digits) for v in values) + unit


def span(values, digits, unit=""):
    low, high = num(min(values), digits), num(max(values), digits)
    return (low if low == high else "%s to %s" % (low, high)) + unit


def most(values, digits, unit=" %"):
    return num(max(abs(v) for v in values), digits) + unit


def table(title, head, rows):
    print("\n%s\n\n| %s |\n|%s" % (title, " | ".join(head), "---|" * len(head)))
    for r in rows:
        print("| %s |" % " | ".join(r))


def place(title):
    print("\n\n%s" % title)


numbered = itertools.count(1)


def sentence(words, *lines):
    """a sentence of the paper by its first words ("..." stands for a number or for the rest), and the numbers that these runs give for it"""
    n = next(numbered)
    print('\n  (%d) "%s ..."' % (n, words))
    for letter, (what, result) in zip("abcdefghij", lines):
        print("      %-4s%-86s  %s" % ("%d%s" % (n, letter), what, result))


def print_tables():
    level = lambda h: next(("%d x" % n for n in sorted(h["speed"]) if h["speed"][n] > CEILING), "-")
    rows = []
    for name, h in (("final design; 0.060", FINAL), ("control; 0.140", CONTROL_140), ("control; 0.120", CONTROL_120)):
        ran = bool(h[0]["wrong"])
        rows.append([name, "density, every end put right", nums([x["margin"] for x in h], 3), nums([x["merit"] for x in h], 1)]
                    + [", ".join(str(x["wrong"][n]) for n in sorted(x["wrong"])) if ran else "not run" for x in h]
                    + [nums([x["tune_speed"] for x in h], 3), nums([x["speed"][1] for x in h], 3) if ran else "not run",
                       " / ".join(level(x) for x in h) if ran else "not run"])
    slots = sorted({tuple(x["slots"].values()) for h in (FINAL, CONTROL_120) for x in h})
    table("TABLE B10, the last three rows (%d tuning slots; test slots at thermal noise, twice, 3 x and 4 x: %s in each code)" % (
          FINAL[0]["tune_slots"], " or ".join(", ".join(map(str, s)) for s in slots)),
          ["design; clock", "source end", "margin of SUM", "smaller F of SUM and CARRY", "wrong, first code", "wrong, second code",
           "fluid speed, tuning rows", "fluid speed, thermal test rows", "over the ceiling from"], rows)

    head = ["control at 0.140: wave of bit 0", "control: largest fluid speed", "control: wave for unequal bits", "final design: wave of bit 0",
            "final design: wave for unequal bits", "final design: largest fluid speed"]
    columns = (("0.140", "wave 0"), ("0.140", "speed"), ("0.140", "unequal"), ("final", "wave 0"), ("final", "unequal"), ("final", "speed"))
    cells = lambda pairs, fine=False: [nums([gap(a, b, *c, fine=fine) for a, b in pairs], 1) for c in columns]
    published, everything = [(PUBLISHED_1, PUBLISHED_2)], [(ALL_1[k], ALL_2[k]) for k in KEPT]
    table("TABLE B11 (first code minus second code, in percent of the second; density kept / pressure kept)", ["ends put right"] + head, [
        ["none (as published)"] + cells(published),
        ["place alone"] + cells([(PUBLISHED_1, SAME_2)]),
        ["stress alone"] + cells([(SAME_1, PUBLISHED_2)]),
        ["place and stress: the same two conditions at x = 0 in both codes"] + cells([(SAME_1, SAME_2)]),
        ["number alone"] + cells([(NUMBER_1[k], NUMBER_2[k]) for k in KEPT]),
        ["number and place"] + cells([(NUMBER_1[k], PLACE_TOO_2[k]) for k in KEPT]),
        ["drain alone"] + cells([(PUBLISHED_1, ("outside", "two", "end", "-"))]),
        ["mirror alone"] + cells([(("two", False, "mass"), PUBLISHED_2)]),
        ["all"] + cells(everything),
        ["all, on 199 and 480 grid cells (as published there: %s)" % ", ".join(cells(published, True))] + cells(everything, True)])

    table("THE SHARES under Table B11 (percent of the published gap, averaged over all orders; density kept / pressure kept)",
          ["error put right", head[0], head[1], head[4]],
          [[name] + [nums([SHARE[k, g][error][0] for k in KEPT], 0) for g in THREE] for name, error in (
              ("number", "number"), ("place", "place"), ("stress", "stress"), ("drain", "drain"), ("mirror", "mirror"),
              ("middle of the time step", "middle"), ("left with every end put right", "left"))])

    rows = []
    for design, name in (("final", "final design"), ("0.140", "control at 0.140"), ("0.120", "control at 0.120")):
        for bit in (0, 1):
            for what in ("wave", "speed"):
                q = (design, "%s %d" % (what, bit))
                rows.append(["%s, bit %d" % (name, bit), what] + [nums([value(FIRST[a], *q), value(SECOND[b], *q)], 3) for a, b in (
                    (PUBLISHED_1, PUBLISHED_2), (SAME_1, SAME_2), (ALL_1["density"], ALL_2["density"]), (ALL_1["pressure"], ALL_2["pressure"]))]
                    + [nums([value(THIRD[k], *q) for k in KEPT], 3, "; ")])
    table("TABLE B12 (first code / second code; third program: density kept; pressure kept)",
          ["state", "quantity", "both, as published", "both, at x = 0", "density kept", "pressure kept", "third program"], rows)


def print_sentences():
    wave, speed, unequal = THREE
    first, second = FIRST[PUBLISHED_1], SECOND[PUBLISHED_2]                     # held states with the published ends ...
    first_right, second_right = [{k: code[key[k]] for k in KEPT} for code, key in ((FIRST, ALL_1), (SECOND, ALL_2))]    # ... and every end put right

    pct = lambda x, digits: num(x, digits) + " %"
    pair = lambda values, digits, unit="": nums(values, digits, " and ", unit)
    each = lambda f: [v for k in KEPT for v in f(k)]                            # f for the density kept, then for the pressure kept
    codes = lambda key1, key2, q, digits: nums([value(FIRST[key1], *q), value(SECOND[key2], *q)], digits)
    # how far a setting of the ends lies from another one of the same code, in percent, for the three designs
    moved = lambda a, b, whats, code=SECOND: [percent(value(code[a], d, w), value(code[b], d, w)) for d in DESIGNS for w in whats]
    # second code, bit 0, the same two conditions at x = 0: the largest speed at x = 0 itself and at the first centre
    end_and_centre = lambda design: SECOND[SAME_2][design, 0][:0:-1]
    gap_at_x0 = lambda key1: percent(value(FIRST[key1], *speed), max(end_and_centre("0.140")))
    # the control with the published ends is fastest in the first grid cell, so this is the place of that cell's centre
    half_cell = min(r["umax_x_nm"] for r in load("raw_second_ghost_240.json")["rows"])

    place("TEXT OF TABLE B11 (caption and the lines under the table)")
    sentence("The largest fluid speed is read at the grid points in the first code",
             ("place of the first centre in the second code", num(half_cell, 1) + " nm"))
    others = [(a, b) for k in KEPT for a, b in ((NUMBER_1[k], PLACE_TOO_2[k]), (ALL_1[k], ALL_2[k]))]
    change = [gap(a, b, "0.140", "speed") - percent(value(FIRST[a], "0.140", "speed"), max(SECOND[b]["0.140", 0][1:])) for a, b in others]
    sentence('In the rows "place alone" and "place and stress" the fluid of the second code\'s control is faster at x = 0 itself',
             ("largest speed at x = 0 itself; at the first centre", nums(end_and_centre("0.140"), 3, "; ")),
             ("the two entries of the second column with the speed at x = 0", nums([gap_at_x0(PUBLISHED_1), gap_at_x0(SAME_1)], 1, "; ")),
             ("change of the other entries with the density at x = 0: at most", most(change, 1, "")))
    other_number, other_place = ("outside, waves", "one", "outside", "-"), ("mirror", "two", "outside", "-")
    sentence("The number alone was set in two ways in the second code",
             ("number alone, the two ways: waves, at most", most(moved(other_number, NUMBER_2["density"], WAVES), 1)),
             ("place alone, the two ways: waves, at most", most(moved(SAME_2, other_place, WAVES), 1)),
             ("place alone, the two ways: speeds, at most", most(moved(SAME_2, other_place, SPEEDS), 1)))

    place("TEXT OF TABLE B12 (caption and the lines under the table)")
    sentence("In this column the fluid of the second code's control with bit 0 is faster at x = 0 itself",
             ("clock 0.140: at x = 0 itself; at the first centre", nums(end_and_centre("0.140"), 3, "; ")),
             ("clock 0.120: at x = 0 itself; at the first centre", nums(end_and_centre("0.120"), 3, "; ")))
    settings = (("density kept", ALL_1["density"], ALL_2["density"]), ("pressure kept", ALL_1["pressure"], ALL_2["pressure"]),
                ("published ends", PUBLISHED_1, PUBLISHED_2))
    designs = (("final", "final design"), ("0.140", "control at 0.140"))
    sentence("With every end put right the wave for unequal bits of the final design is",
             *[("%s, %s: first code / second code" % (name, s), codes(a, b, (d, "unequal"), 3)) for d, name in designs for s, a, b in settings])
    sentence("The angles between the two bit states are",
             *[("%s, %s, in degrees" % (name, s), codes(a, b, (d, "angle"), 1)) for s, a, b in settings[::2] for d, name in designs])

    place('SECTION 6.11, paragraph "After the study the orchestrating session looked for the cause"')
    drain, drain_fine = [SHARE[k, unequal]["drain"][0] for k in KEPT], SHARE_FINE[unequal]["drain"][0]
    sentence("Most of it comes from the source end of the model; in the final design",
             ("share of the drain end in the wave for unequal bits, on both pairs of grids", span(drain + [drain_fine], 0, " %")))

    place('SECTION 6.11, paragraph "There both codes impose two conditions at all times"')
    sentence("The second code sets the density in a grid cell whose centre lies half a cell",
             ("half a cell of the second code, on 240 cells", num(half_cell, 1) + " nm"))
    published = lambda q, digits: pct(gap(PUBLISHED_1, PUBLISHED_2, *q), digits)
    sentence("It shows most in the control of Section 7.9, for bit 0",
             ("drain wave", published(wave, 1)),
             ("largest fluid speed", published(speed, 0)))
    sentence("In the final design the same quantities differ by at most",
             ("drain waves and largest speeds of both bits",
              most([gap(PUBLISHED_1, PUBLISHED_2, "final", w) for w in ("wave 0", "wave 1", "speed 0", "speed 1")], 1)))

    place('SECTION 6.11, paragraph "The test is to run both codes with the right number of conditions at every moment"')
    sentence("With either choice the two codes agree to about",
             ("wave for unequal bits, final design and control at 0.140: at most",
              most([gap(NUMBER_1[k], PLACE_TOO_2[k], d, "unequal") for k in KEPT for d in ("final", "0.140")], 1)))

    place('SECTION 6.11, paragraph "The test thus changes two things"')
    same = lambda q, digits: pct(gap(SAME_1, SAME_2, *q), digits)
    number_alone = lambda k, *q: gap(NUMBER_1[k], NUMBER_2[k], *q)
    all_right = lambda k, *q: gap(ALL_1[k], ALL_2[k], *q)
    sentence("In the control the published codes differ by",
             ("wave of bit 0", published(wave, 1)),
             ("largest fluid speed", published(speed, 0)))
    sentence("If both set the same two conditions exactly at x = 0, still one too many",
             ("wave of bit 0", same(wave, 1)))
    sentence("In the speed ... are left if the second code is read at the centres of its grid cells",
             ("largest fluid speed, read at the centres", same(speed, 1)),
             ("place of the first centre", num(half_cell, 1) + " nm"))
    sentence("At x = 0 itself, where the first code has a grid point, the fluid of the second code is then faster",
             ("largest speed at x = 0 itself; at the first centre", nums(end_and_centre("0.140"), 3, "; ")),
             ("first code minus second code, with the speed at x = 0", pct(gap_at_x0(SAME_1), 1)))
    sentence("If both set the right number, and the second code's density stays half a cell outside",
             *[("%s kept: wave of bit 0; largest fluid speed" % k, nums([number_alone(k, *q) for q in (wave, speed)], 1, "; ", " %")) for k in KEPT])
    sentence("With both changes, and with the smaller errors named below put right",
             *[("%s kept: wave of bit 0; largest fluid speed" % k, nums([all_right(k, *q) for q in (wave, speed)], 1, "; ", " %")) for k in KEPT])
    sentence("In the final design's wave for unequal bits the same four numbers are",
             ("published ends", published(unequal, 1)),
             ("the same two conditions at x = 0", same(unequal, 1)),
             *[("%s kept: right number, density half a cell outside; every end put right" % k,
                nums([number_alone(k, *unequal), all_right(k, *unequal)], 1, "; ", " %")) for k in KEPT])
    sentence("So in the control either change alone closes most of the gap, and the two are not independent",
             ("one condition too many: the place moves the wave of bit 0 by", pct(percent(value(SECOND[SAME_2], *wave), value(second, *wave)), 1)),
             ("the speed at the centres by", pct(percent(value(SECOND[SAME_2], *speed), value(second, *speed)), 0)),
             ("the speed, with that at x = 0 itself counted, by", pct(percent(max(end_and_centre("0.140")), value(second, *speed)), 0)),
             ("right number, all three designs: the place moves a wave by at most", most(each(lambda k: moved(PLACE_TOO_2[k], NUMBER_2[k], WAVES)), 1)),
             ("right number, all three designs: a speed by at most", most(each(lambda k: moved(PLACE_TOO_2[k], NUMBER_2[k], SPEEDS)), 1)))
    number_and_place = lambda shares_: pair([shares_["number"][0], shares_["place"][0]], 0, " %")
    sentence("Averaged over the orders in which the errors can be put right, the number of conditions accounts for",
             ("control's wave of bit 0: number", span([SHARE[k, wave]["number"][0] for k in KEPT], 0, " %")),
             ("control's wave of bit 0: place", span([SHARE[k, wave]["place"][0] for k in KEPT], 0, " %")))
    sentence("In the final design's wave for unequal bits it is",
             *[("%s kept: number and place" % k, number_and_place(SHARE[k, unequal])) for k in KEPT])
    sentence("In the control's fluid speed the shares depend on where the second code is read",
             ("density kept, read at the centres: number and place", number_and_place(SHARE["density", speed])),
             ("density kept, with the speed at x = 0 where it was stored: number and place", number_and_place(SHARE_X0)))
    sentence("Such a share also depends strongly on the order",
             ("control's wave of bit 0, density kept: number", span(SHARE["density", wave]["number"][1:], 0, " %")))

    place('SECTION 6.11, paragraph "The smaller errors are these"')
    sentence("The first code keeps the stress at x = 0 small but not at zero",
             ("share in the three gaps, density kept", nums([SHARE["density", g]["stress"][0] for g in THREE], 0, ", ", " %")),
             ("the same on 199 and 480 cells", nums([SHARE_FINE[g]["stress"][0] for g in THREE], 0, ", ", " %")))
    sentence("The second code sets the drift current half a grid cell outside the drain end",
             ("share in the final design's wave for unequal bits", span(drain, 0, " %")),
             ("the same on 199 and 480 cells, density kept", pct(drain_fine, 0)))
    sentence("The first code mirrors the current evenly about x = 0, which the mass balance there does not allow",
             ("share in the three gaps: at most", most([SHARE[k, g]["mirror"][0] for k in KEPT for g in THREE], 0)))
    both_grids = lambda error: nums([SHARE["density", unequal][error][0], SHARE_FINE[unequal][error][0]], 0, "; ", " %")
    sentence("These last two shrink with the grid",
             ("drain end, final design's wave for unequal bits: these grids; the finer ones", both_grids("drain")),
             ("mirror, the same", both_grids("mirror")))
    start = most(each(lambda k: moved(("x0", NUMBER[k], "outside", "mid"), PLACE_TOO_2[k], WAVES)), 1)
    sentence("In the runs of Tables B9 and B10 the second code also takes its state at x = 0 at the start of a time step",
             ("waves, at most", start))
    near = lambda whats: each(lambda k: [all_right(k, d, w) for d in DESIGNS for w in whats])
    waves32, speeds32 = [each(lambda k: compare_all(ALL_STATES_1[k], ALL_STATES_2[k])[i]) for i in (0, 1)]
    sentence("With every end put right the two codes agree within",
             ("final design and control: waves", most(near(WAVES), 1)),
             ("final design and control: fluid speeds", most(near(SPEEDS), 1)),
             ("all 32 held states: waves", most(waves32, 1)),
             ("all 32 held states: fluid speeds", most(speeds32, 1)))
    fine = [gap(PUBLISHED_1, PUBLISHED_2, *g, fine=True) for g in THREE]
    sentence("On 199 and 480 grid cells the same three gaps are",
             ("published ends", "%s, %s, %s" % (num(fine[0], 1), num(fine[1], 0), pct(fine[2], 1))),
             *[("every end put right, %s kept" % k, nums([gap(ALL_1[k], ALL_2[k], *g, fine=True) for g in THREE], 1, ", ", " %")) for k in KEPT])

    place('SECTION 6.11, paragraph "For the published numbers this means the following"')
    against = lambda ends, right, d, whats: each(lambda k: [percent(value(ends, d, w), value(right[k], d, w)) for w in whats])
    first32 = [each(lambda k: compare_all(ALL_STATES_1["published"], ALL_STATES_1[k])[i]) for i in (0, 1)]
    sentence("The first code's values lie within",
             ("all 32 held states: waves", most(first32[0], 1)),
             ("all 32 held states: fluid speeds", most(first32[1], 1)),
             ("final design: waves", most(against(first, first_right, "final", WAVES), 1)),
             ("final design: fluid speeds", most(against(first, first_right, "final", SPEEDS), 1)))
    low = lambda values: span([-v for v in values], 0, " %")                    # how far below the value with every end put right
    grid = lambda what: each(lambda k: [percent(at_point(ALL_STATES_2["published"], p, what), at_point(ALL_STATES_2[k], p, what)) for p in GRID])
    sentence("The second code's values are too low",
             ("final design, sizes of the waves: by up to", pct(-min(against(second, second_right, "final", ("wave 0", "wave 1"))), 0)),
             ("final design, wave for unequal bits", low(against(second, second_right, "final", ("unequal",)))),
             ("final design, largest fluid speed", low(against(second, second_right, "final", ("speed",)))),
             ("control at 0.140, waves", low(against(second, second_right, "0.140", WAVES))),
             ("control at 0.140, largest fluid speed", low(against(second, second_right, "0.140", ("speed",)))),
             ("ten grid points of Table 2, margin without noise", low(grid("unequal"))),
             ("ten grid points of Table 2, largest fluid speed", low(grid("speed"))))

    place('SECTION 6.11, paragraph "On 23 December 2026 both codes ran the rows of the final design and of the control once more"')
    noise = ((1, "thermal noise"), (2, "twice"), (3, "three times"), (4, "four times"))
    wrong = lambda h, level: "%d and %d of %d" % (h[0]["wrong"][level], h[1]["wrong"][level], h[0]["slots"][level])
    speeds = lambda h, level: pair([code["speed"][level] for code in h], 3)
    tuning = lambda h: pair([code["tune_speed"] for code in h], 3)
    margins = lambda h: pair([code["margin"] for code in h], 3)
    room = pair([100 * (1 - code["speed"][1] / CEILING) for code in FINAL], 0, " %")
    sentence("On 23 December 2026 both codes ran the rows of the final design and of the control once more",
             ("pairs of rows at thermal noise; at twice", "%d; %d" % tuple(FINAL[0]["slots"][n] // 16 for n in (1, 2))))
    sentence("The margin of SUM of the final design is then",
             ("first and second code", margins(FINAL)),
             ("their difference", most([percent(FINAL[0]["margin"], FINAL[1]["margin"])], 0)))
    sentence("No output was wrong up to twice thermal noise",
             *[("final design, wrong at %s" % name, wrong(FINAL, level)) for level, name in noise],
             ("largest fluid speed at four times", speeds(FINAL, 4)))
    sentence("The largest fluid speed at thermal noise is",
             ("final design", speeds(FINAL, 1)),
             ("room under the ceiling", room))
    sentence("In the control the tuning rows at the clock 0.140 are over the rule's limit",
             ("clock 0.140", tuning(CONTROL_140)),
             ("clock 0.120", tuning(CONTROL_120)))
    allowed = [[c for c, h in (("0.120", CONTROL_120), ("0.140", CONTROL_140)) if h[i]["tune_speed"] <= LIMIT] for i in (0, 1)]
    sentence("Only these two clocks were run in this form",
             ("clocks under the limit: first code; second code", "; ".join(", ".join(c) or "none" for c in allowed)))
    sentence("There the margin of SUM is",
             ("control at 0.120: first and second code", margins(CONTROL_120)),
             *[("wrong at %s" % name, wrong(CONTROL_120, level)) for level, name in noise],
             ("largest fluid speed at four times", speeds(CONTROL_120, 4)))

    place('SECTION 8, "What a wave leaves in its own cell", and the caption of Figure 12')
    clocks = (0.0197, 0.04)
    own = {a: [SHIFT[code, "own cell", k, 0.7, a][0] for code in ("first", "second") for k in KEPT] for a in clocks}
    again = {a: SHIFT["second", "own cell", "published", 0.7, a][0] for a in clocks}
    sentence("With every end of the cell put right (Section 6.11) the two codes agree",
             ("clock 0.0197: steady shift, both codes and both choices", span(own[0.0197], 4)),
             ("clock 0.040: the same", span(own[0.04], 4)),
             ("steady shift over the clock", span([shift / a for a in clocks for shift in own[a]], 2)))
    below = [-percent(again[a], SHIFT["second", "own cell", k, 0.7, a][0]) for a in clocks for k in KEPT]
    sentence("the second code's published values were",
             ("published ends run again, clock 0.0197; 0.040: steady shift", nums(again.values(), 4, "; ")),
             ("these lie below the second code's values with every end put right by", span(below, 1, " %")))

    place('SECTION 8, "What a wave of port size leaves in a following cell", and the caption of Figure 12')
    follow = lambda ends, bias, amplitude: SHIFT["second", "next cell", ends, bias, amplitude]
    best = {k: usable(k) for k in KEPT}                                         # (shift, speed, amplitude, bias)
    sentence("In the published runs, with both conditions at the source end at all times, the largest steady shift",
             ("this case run again (amplitude 0.20 at 0.3 of the threshold): shift; speed", nums(follow("published", 0.3, 0.2), 3, "; ")))
    sentence("If the source end keeps the pressure while fluid flows out, the largest usable shift is still",
             ("shift; speed", nums(best["pressure"][:2], 3, "; ")),
             ("amplitude; bias in units of the threshold", "%.2f; %.1f" % best["pressure"][2:]))
    sentence("If it keeps the density, the amplitude 0.20 passes the ceiling",
             ("speed at 0, 0.3 and 0.5 of the threshold", nums([follow("density", bias, 0.2)[1] for bias in (0.0, 0.3, 0.5)], 3, ", ")),
             ("largest usable shift", num(best["density"][0], 3)),
             ("amplitude; bias in units of the threshold", "%.2f; %.1f" % best["density"][2:]))
    sentence("At 0.7 of the threshold the run with the amplitude 0.20",
             ("the run broke down, density kept; pressure kept", "; ".join("yes" if follow(k, 0.7, 0.2) is None else "no" for k in KEPT)))
    short = lambda swing: nums([swing / best[k][0] for k in ("pressure", "density")], 1, " and ")
    sentence("The final design's swing is 0.60, so the wave falls",
             ("0.60 over the largest usable shift, pressure and density kept", short(0.60)),
             ("0.45, the swing of the alternative design, over it", short(0.45)))
    sentence("In volts, the largest usable steady potential at the drain is",
             ("shift x %g x %g V" % (K_DRAIN, VOLT), span([1000 * best[k][0] * K_DRAIN * VOLT for k in KEPT], 0, " mV")))

    place("OTHER PLACES THAT REPEAT THESE NUMBERS")
    wrong_low = lambda h: sum(code["wrong"][level] for code in h for level in (1, 2))
    sentence("With the right number, and with every condition set at the end itself, the waves and the fluid speeds of the two codes agree",
             ("abstract: all 32 held states, waves and fluid speeds: at most", most(waves32 + speeds32, 0)),
             ("abstract: wrong outputs up to twice thermal noise: final design; control at 0.120", "%d; %d" % (wrong_low(FINAL), wrong_low(CONTROL_120))))
    sentence("The largest steady density shift that a wave left in a following cell",
             ("abstract", span([best[k][0] for k in KEPT], 2)))
    sentence("With every end of the cell put right and the density kept, the speed on the tuning rows at 0.140 is",
             ("Section 7.9", tuning(CONTROL_140)))
    right = [code[k] for code in (first_right, second_right) for k in KEPT]
    sentence("At its clock the drain waves reach about half the rest density",
             ("Section 7.9: control at 0.140, every end put right", span([value(s, "0.140", w) for s in right for w in ("wave 0", "wave 1")], 2)))
    sentence("The half adder runs in compression",
             ("Section 9: room under the ceiling, every end put right, density kept", room))
    sentence("This makes a few percent in the final design",
             ("Section 9: control, published ends, sizes of the waves: up to",
              most([gap(PUBLISHED_1, PUBLISHED_2, "0.140", w) for w in ("wave 0", "wave 1")], 0)),
             ("Section 9: control, published ends, largest fluid speed", published(speed, 0)))
    sentence("With the right number of conditions, set at the ends themselves, they agree to about",
             ("Section 9: all 32 held states", most(waves32 + speeds32, 0)),
             ("Section 9: final design and control", most(near(WAVES + SPEEDS), 0)))
    sentence("The model's target: a shift of the source-side density",
             ("Section 11: control at 0.140, angle in degrees", span([value(s, "0.140", "angle") for s in right], 0)),
             ("Section 11: change of the size in dB", span([value(s, "0.140", "dB") for s in right], 2)))
    sentence("The second code sets h and q in grid cells whose centres lie half a cell",
             ("Appendix A.1", num(half_cell, 2) + " nm"))
    sentence("In these runs the second code takes its state at x = 0 at the start of a time step",
             ("Appendix A.1: waves, at most", start))
    two_ways = each(lambda k: moved((NUMBER[k], True, "wave"), ALL_1[k], WAVES + SPEEDS, FIRST))
    sentence("Held states of these two ways differ by at most",
             ("Appendix A.1: first code, waves and fluid speeds", most(two_ways, 1)))


if __name__ == "__main__":
    print("The runs of 23 December 2026 at the ends of the cell, read from the files of this folder.")
    print("First code / second code, unless a line says otherwise.  \"Density kept\" and \"pressure kept\": what the source end keeps while fluid flows out.")
    print_tables()
    print_sentences()
    print('\n\nREADME.md, "What this folder alone does not give", names the numbers of these places that need other stored results as well.')
