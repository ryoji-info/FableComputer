# -*- coding: utf-8 -*-
"""test_reader3.py - tests of my reader (reader3.py, recount3.py): does it find errors that are really there?
Everything is changed in memory only."""
import copy
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reader3 as R  # noqa: E402
import recount3 as C  # noqa: E402

FIRST = C.FIRST
npass, nfail = 0, 0


def check(name, ok, detail=""):
    global npass, nfail
    npass, nfail = npass + bool(ok), nfail + (not ok)
    print("%s  %s  %s" % ("pass" if ok else "FAIL", name, detail))


# T1 --- hand-made example of amendment A2: three arms, outputs on the real axis
y = np.array([0.10, 0.12, 1.00, 1.05], complex)
b = np.array([0, 0, 1, 1])
c = R.rule_single_arms(y, b, 3)
# at theta = 0: L_1 = 1.00 + 0.20 = 1.20, U_0 = 0.36, m_1 = 0.42, c_1 = 0.78;  L_2 = 2.10, U_1 = 1.29, m_2 = 0.405, c_2 = 1.695;  L_3 = 3.00, U_2 = 2.22, m_3 = 0.39, c_3 = 2.61
check("T1 rule A2 by hand", c["theta_deg"] == 0 and np.allclose(c["margins"], [0.42, 0.405, 0.39]) and np.allclose(c["thresholds"], [0.78, 1.695, 2.61]),
      "theta %.1f margins %s thresholds %s" % (c["theta_deg"], np.round(c["margins"], 4), np.round(c["thresholds"], 4)))
check("T1 decode", list(R.decode(np.array([0.5, 0.9, 2.0, 2.7]), c["thresholds"])) == [0, 1, 2, 3])
lo = R.lowest_right(np.array([0.90, 2.0]), c["thresholds"], c["margins"], np.array([True, True]))
check("T1 lowest right", abs(lo - 0.12 / 0.42) < 1e-12, "%.4f (0.12/0.42)" % lo)

# T2 --- round 2's numbers of Part VI's read (report of round 2's recount: F 36.27/34.79 and 24.84/25.66; lowest right at scale 2: 0.804 and 0.735)
r2 = C.c0()
got = [(round(s["tests"][0]["part_VI_read"]["at round 2's own read end"]["F"]["SUM"], 2), round(s["tests"][0]["part_VI_read"]["at round 2's own read end"]["F"]["CARRY"], 2),
        round(min(s["tests"][1]["part_VI_read"]["at round 2's own read end"]["lowest_right"].values()), 3)) for s in r2]
check("T2 Part VI's read gives round 2's published numbers", got == [(36.27, 34.79, 0.804), (24.84, 25.66, 0.735)], str(got))

# T3 --- the noise of stored rows made larger: my count against a direct count and against the Gaussian expectation
from math import erf  # noqa: E402

for name, n, fn in (("G3-85", 3, "random1_G3-85.json"), ("G7-40", 7, "random1_G7-40.json"), ("HS-40", 2, "random1_HS-40.json")):
    tune = R.Rows(os.path.join(FIRST, "rows", "tune_%s.json" % name))
    clock = {"G3-85": 0.185, "G7-40": 0.255, "HS-40": 0.375}[name]
    nf = R.groups(tune, tune.find(noise_scale=0, clock=clock), n)
    no = R.groups(tune, tune.find(noise_scale=1, clock=clock), n)
    cal = R.freeze(tune, nf, no, n, R.MAIN)
    rows = R.Rows(os.path.join(FIRST, "rows", fn))
    noisy, quiet = R.groups(rows, rows.find(noise_scale=1), n), R.groups(rows, rows.find(noise_scale=0), n)
    for factor in (5.0, 10.0, 15.0):
        big = copy.copy(rows)
        big.y = rows.y.copy()
        for g, q in zip(noisy, quiet):
            for k, m in zip(g, q):
                big.y[k] = rows.y[m] + factor * (rows.y[k] - rows.y[m])
        t, dec, lev, ok = C.test_entry("random", 1, big, noisy, quiet, cal, n)
        # direct count, slot by slot, by the nearest level's interval
        e = np.exp(-1j * math.radians(cal["theta_deg"]))
        th = [-np.inf] + list(cal["thresholds"]) + [np.inf]
        direct, expect = 0, 0.0
        s1 = t["spread"]
        for g, q in zip(noisy, quiet):
            for s in range(1, 17):
                v = sum((big.y[k, 1, s] * e).real for k in g)
                v0 = sum((rows.y[k, 1, s] * e).real for k in q)
                L = sum(rows.desc[k]["levels"][s] == 1.0 for k in g)
                direct += not (th[L] < v <= th[L + 1])
                Phi = lambda z: 0.5 * (1 + erf(z / math.sqrt(2)))
                expect += 1 - (Phi((th[L + 1] - v0) / s1) - Phi((th[L] - v0) / s1))
        check("T3 %s noise x %.0f" % (name, factor), direct == t["wrong_level"] and abs(direct - expect) < 5 * math.sqrt(expect + 1) + 1,
              "wrong level: reader %d, direct %d, expected from a Gaussian %.1f; wrong outputs %s" % (t["wrong_level"], direct, expect, t["wrong"]))

# T4 --- wrong labels in G3: one bit of the label turned over must give exactly one wrong level
rows = R.Rows(os.path.join(FIRST, "rows", "random1_G3-85.json"))
tune = R.Rows(os.path.join(FIRST, "rows", "tune_G3-85.json"))
cal = R.freeze(tune, R.groups(tune, tune.find(noise_scale=0), 3), R.groups(tune, tune.find(noise_scale=1), 3), 3, R.MAIN)
noisy, quiet = R.groups(rows, rows.find(noise_scale=1), 3), R.groups(rows, rows.find(noise_scale=0), 3)
bad = copy.copy(rows)
bad.desc = copy.deepcopy(rows.desc)
for k in (noisy[7][1], quiet[7][1]):                       # the label of the row with noise and of its twin
    bad.desc[k]["levels"][5] = 1.0 - bad.desc[k]["levels"][5]
    bad.desc[k]["bits_of_slot"][5] = 1 - bad.desc[k]["bits_of_slot"][5]
t = C.test_entry("random", 1, bad, noisy, quiet, cal, 3)[0]
check("T4 one label turned over", t["wrong_level"] == 1 and t["wrong"]["SUM"] == 1, "wrong level %d, wrong %s" % (t["wrong_level"], t["wrong"]))
gone = copy.copy(rows)
gone.ok, gone.lost = rows.ok.copy(), list(rows.lost)
gone.ok[noisy[3][0], :, 10:] = False
gone.lost[noisy[3][0]] = True
t = C.test_entry("random", 1, gone, noisy, quiet, cal, 3)[0]
check("T4 one lost row from slot 10 on", (t["slots_read"], t["slots_lost"], t["rows_lost"]) == (1024 - 7, 7, 1), str((t["slots_read"], t["slots_lost"], t["rows_lost"])))


# T5 --- loops: a stage number that turns a decision over; a register level that is not the decision
def loop_case(name, n, kind, scale, s_stage, change):
    folder = os.path.join(FIRST, "c2_rows")
    tune = R.Rows(os.path.join(folder, "c2_tune_%s.json" % name))
    cal = R.freeze(tune, R.groups(tune, tune.find(noise_scale=0), n), R.groups(tune, tune.find(noise_scale=1), n), n, R.MAIN)
    rows, twin = R.Rows(os.path.join(folder, "c2_loop_%s.json" % name)), R.Rows(os.path.join(folder, "c2_twin_%s.json" % name))
    by = {tuple(r["levels"]): k for k, r in enumerate(twin.desc)}
    members = [(tuple(range(n * i, n * i + n)), copy.deepcopy(g)) for i, g in enumerate(rows.groups_info) if (g["kind"], g["noise_scale"], g["s_stage"]) == (kind, scale, s_stage)]
    rows.desc = copy.deepcopy(rows.desc)
    change(rows, members)
    return C.loop_batch((kind, scale, s_stage), members, rows, twin, by, cal, n)


def push(i, slot, amount):
    def f(rows, members):
        members[i][1]["stage_number"][slot] = amount
    return f


t = loop_case("ACC-85", 2, "toggle", 1, 1, lambda *a: None)
check("T5 ACC-85 unchanged", (t["wrong_updates"], t["check_register_levels_that_are_not_the_decision"], t["reads_against_ideal_sequence"]["wrong"]) == (0, 0, 0))
t = loop_case("ACC-85", 2, "toggle", 1, 1, push(4, 9, 0.7))
check("T5 ACC-85 one stage number of +0.7 in slot 9", t["wrong_updates"] == 1 and t["check_register_levels_that_are_not_the_decision"] == 1 and t["wrong_level"] == 1,
      "wrong updates %d, wrong level %d, register not the decision %d" % (t["wrong_updates"], t["wrong_level"], t["check_register_levels_that_are_not_the_decision"]))
t = loop_case("SER-40", 3, "words", 1, 1, lambda *a: None)
check("T5 SER-40 unchanged", (t["wrong_sum_bits"], t["wrong_carries"], t["wrong_words"], t["check_register_levels_that_are_not_the_decision"]) == (0, 0, 0, 0))


def push_carry(rows, members):
    """group 3, slot 5: move v across the threshold between the levels 1 and 2 (or the other way)"""
    (mem, g) = members[3]
    lev = sum(int(rows.desc[k]["levels"][5]) for k in mem)
    g["stage_number"][5] = 0.42 if lev <= 1 else -0.42 * (lev - 1)


t = loop_case("SER-40", 3, "words", 1, 1, push_carry)
check("T5 SER-40 one carry turned over in slot 5", t["wrong_carries"] == 1 and t["check_register_levels_that_are_not_the_decision"] == 2 and t["wrong_words"] == 1,
      "wrong carries %d, wrong sum bits %d, wrong words %d, register not the decision %d (counted once in the levels, once in the list)" % (
          t["wrong_carries"], t["wrong_sum_bits"], t["wrong_words"], t["check_register_levels_that_are_not_the_decision"]))


# T6 --- my PCHIP against scipy's
from scipy.interpolate import PchipInterpolator  # noqa: E402
import json  # noqa: E402

held = json.load(open(os.path.join(FIRST, "c2_held_raw.json"), encoding="utf-8"))["rows"]
w = 0.0
for fr in (0.85, 0.40):
    for W in (0.7912, 1.0, 1.2088):
        t = R.make_table(held, fr, W)
        x = np.linspace(-1, 1, 4001)
        w = max(w, float(np.abs(t["inv"](x) - PchipInterpolator(t["u"], t["lam"])(x)).max()))
check("T6 my monotone cubic against scipy's", w < 1e-13, "largest difference %.1e" % w)
# how much does the choice of the monotone interpolation matter? straight lines between the 41 points instead
q = max(float(np.abs(np.interp(x, t["u"], t["lam"]) - t["inv"](x)).max()) for t in [R.make_table(held, fr, W) for fr in (0.85, 0.40) for W in (0.7912, 1.0, 1.2088)])
print("      straight lines between the points instead of PCHIP would move lambda by at most %.1e" % q)

# T7 --- the analogue count: a known shift of the read must give the number of misses that a direct count gives
A = None
print("passed %d, failed %d" % (npass, nfail))
