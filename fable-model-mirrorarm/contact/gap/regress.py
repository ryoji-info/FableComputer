# -*- coding: utf-8 -*-
"""Compares my raw files with the stored rows of the package and of this morning: same variant, same state, same grid.  Subagent "gap", 23 December 2026.
Prints the largest difference of the phasors (read end 38.864, third slot) and of the largest speeds, for every variant that is stored somewhere else.   -> regress.json"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "..")
CON = os.path.join((os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), "control")
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
LONG = {"no drift, 0.140, bit 0": "N 0.140 bit 0", "no drift, 0.140, bit 1": "N 0.140 bit 1", "no drift, 0.120, bit 0": "N 0.120 bit 0", "no drift, 0.120, bit 1": "N 0.120 bit 1", "final design, bit 0": "D 0.060 bit 0", "final design, bit 1": "D 0.060 bit 1"}
OUT = []


def show(title, pairs):
    """pairs: ((Z, speed) of mine, (Z, speed) stored)"""
    if pairs:
        dz = max(abs(a[0] - b[0]) for a, b in pairs); du = max(abs(a[1] - b[1]) for a, b in pairs); ok = max(dz, du) < 1e-9
        print("%-108s %3d rows   phasor %.1e   speed %.1e   %s" % (title, len(pairs), dz, du, "PASS" if ok else "NOT EQUAL")); OUT.append(dict(test=title, rows=len(pairs), phasor=dz, speed=du, passed=ok))


def group(title, mine, stored):
    P = {}
    for (k, s), v in mine.items():
        if (k, s) in stored:
            P.setdefault(k, []).append((v, stored[k, s]))
    for k, p in P.items():
        show("%s: %s" % (title, " ".join(map(str, k))), p)


def second(cells):
    mine = {}
    for what in ("ghost", "x0"):
        fn = os.path.join(HERE, "raw_second_%s_%d.json" % (what, cells))
        if os.path.exists(fn):
            d = load(fn); e = d["read_ends"].index(38.864)
            for r in d["rows"]:
                if r.get("ghostq") != "waves":
                    mine[(r["place"], r["number"], r["drain"], r["time"] if r["place"] == "x0" else "-"), r["state"]] = (complex(*r["Z"][2][e]), r["umax"])
    FORM = {"density": "one", "pressure": "pressure", "both_end": "two"}; DR = {"published": "outside", "end": "end"}; old = {}
    fn = os.path.join(M, "second", "raw", "t2_%d.json" % cells)
    if os.path.exists(fn):
        d = load(fn); e = d["read_ends"].index(38.864)
        for r in d["rows"]:
            v = (complex(*r["Z"][2][e]), r["umax_all"]); k = ("x0", FORM[r["form"]], DR[r["drain"]], r["face"]); old[k, LONG[r["case"]]] = v
            if k[1] != "two":                                                       # the share 1 must be the pressure form, the share 0 the density form
                old[(k[0], 1.0 if k[1] == "pressure" else 0.0) + k[2:], LONG[r["case"]]] = v
    group("second code, %d cells, second/raw/t2" % cells, mine, old)
    if cells == 240:
        d = load(M, "second", "raw", "t1_held.json"); e = d["read_ends"].index(38.864)
        group("second code, 240 cells, second/raw/t1_held", mine, {(("outside", "two", "outside", "-"), LONG[r["case"]]): (complex(*r["Z"][2][e]), r["umax_all"]) for r in d["rows"]})
    pack = {}
    for r in load(CON, "source_closure_second.json"):
        if r["cells"] == cells and r["case"] in LONG:
            pack[("outside", "two", "outside", "-") if r["form"] == "both" else ("x0", FORM[r["form"]], "outside", "start"), LONG[r["case"]]] = (complex(*r["Z"]), r["umax"])
    group("second code, %d cells, package control/source_closure_second" % cells, mine, pack)
    group("second code, %d cells, package control/speed_place_second" % cells, mine, {(("outside", "two", "outside", "-"), LONG[r["case"]]): (complex(*r["Z"]), r["umax"]) for r in load(CON, "speed_place_second.json") if r["cells"] == cells and r["case"] in LONG})


def first(N):
    fn = os.path.join(HERE, "raw_first_%d.json" % N)
    if not os.path.exists(fn):
        return
    d = load(fn); e = d["read_ends"].index(38.864); mine = {((r["number"], r["zero"], r["mirror"]), r["state"]): (complex(*r["Z"][2][e]), r["umax"]) for r in d["rows"]}
    KEY = {"stored form": ("one", False, "even"), "+ zero": ("one", True, "even"), "+ mirror": ("one", False, "mass"), "+ both": ("one", True, "mass"), "this test": ("one", True, "wave")}
    group("first code, %d cells, first/t2_no_contact" % N, mine, {(KEY[r["form"]], LONG[r["case"]]): (complex(*r["Z"]), r["umax"]) for r in load(M, "first", "t2_no_contact.json") if r["cells"] == N and r["case"] in LONG})
    FORM = {"both": "two", "density": "one", "pressure": "pressure"}
    group("first code, %d cells, package control/source_closure_first" % N, mine, {((FORM[r["form"]], False, "even"), LONG[r["case"]]): (complex(*r["Z"]), r["umax"]) for r in load(CON, "source_closure_first.json") if r["cells"] == N and r["case"] in LONG})
    group("first code, %d cells, package control/speed_place_first" % N, mine, {(("two", False, "even"), LONG[r["case"]]): (complex(*r["Z"]), r["umax"]) for r in load(CON, "speed_place_first.json") if r["cells"] == N and r["case"] in LONG})


def third(N):
    fn = os.path.join(HERE, "raw_third_%d.json" % N)
    if not os.path.exists(fn):
        return
    f = lambda rows: {((r["form"],), LONG[r["case"]]): (complex(*r["Z"]), r["umax"]) for r in rows if r["cells"] == N and r["case"] in LONG}
    d = load(fn); mine = f(d["rows"] if isinstance(d, dict) else d); group("third program, %d cells, package control/source_third" % N, mine, f(load(CON, "source_third.json")))


if __name__ == "__main__":
    for n in (240, 480):
        second(n)
    for n in (99, 199, 399):
        first(n)
    for n in (100, 200, 400):
        third(n)
    json.dump(OUT, open(os.path.join(HERE, "regress.json"), "w"), indent=1)
    print("%d comparisons, not equal: %d" % (len(OUT), sum(not o["passed"] for o in OUT)))
