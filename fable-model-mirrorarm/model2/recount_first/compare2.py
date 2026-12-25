# -*- coding: utf-8 -*-
"""compare2.py - step 3: every number of the driver's result_first.json and of part B1 of stageB_first.json against my
recount_first.json.  Counts, names, clocks must be equal; other numbers: the largest difference is given.
A key of the driver without a counterpart in my file is listed, so that nothing is passed over in silence."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
mine = {s["name"]: s for s in json.load(open(os.path.join(HERE, "recount_first.json"), encoding="utf-8"))["sets"]}
drv = json.load(open(os.path.join(FIRST, "result_first.json"), encoding="utf-8"))["sets"]
b1 = [x for x in json.load(open(os.path.join(FIRST, "stageB_first.json"), encoding="utf-8"))["B1"] if "name" in x]

# numbers that must be equal as they stand
EXACT = {"clock", "read_end", "wrong_tuning", "slots_tuning", "rows_lost_tuning", "wrong_noise_free", "admissible", "noise_scale", "W_um", "pairs",
         "slots_planned", "slots_read", "rows_lost", "slots_lost", "wrong", "variant", "why"}
CLOSE = {"size0", "size1", "angle_deg", "wave_unequal", "margin", "F", "speed_noise_free", "density_min_noise_free", "speed_with_noise",
         "density_min_with_noise", "lowest_right", "spread"}
worst, bad, extra, n_exact, n_close, notes = {}, [], {}, 0, 0, []


def leaf(where, key, x, y):
    global n_exact, n_close
    if isinstance(x, dict):
        for o in x:
            leaf(where, key + "." + o, x[o], y[o])
        return
    k0 = key.split(".")[0]
    if k0 in EXACT:
        n_exact += 1
        if x != y:
            bad.append((where, key, x, y))
    else:
        n_close += 1
        if x is None or y is None:
            if x is not y:
                bad.append((where, key, x, y))
            return
        d = abs(x - y)
        r = d / max(abs(y), 1e-30)
        if d > worst.get(k0, (-1,))[0]:
            worst[k0] = (d, r, where, x, y)


def axes(where, a, c):
    """the driver's axes, thresholds and margins"""
    for o, q in (("SUM", "S"), ("CARRY", "C"), ("OR", "O")):
        dth = abs((a["th_" + q] - c["axis_deg"][o] + 180) % 360 - 180)
        for what, d in (("axis in degrees", dth), ("threshold", abs(a["c_" + q] - c["threshold"][o])), ("margin", abs(a["m_" + q] - c["margin"][o]))):
            if d > worst.get("frozen " + what, (-1,))[0]:
                worst["frozen " + what] = (d, None, where + " " + o)


for s in drv + b1:
    m = mine[s["name"]]
    for k in ("name", "arm", "law", "friction_ps", "kappa", "noise_sigma_nm", "W_um", "nominal_clock", "chosen_clock", "works"):
        if k not in s:
            notes.append("%s: the driver has no key %s" % (s["name"], k))
            continue
        n_exact += 1
        if s[k] != m[k]:
            bad.append((s["name"], k, s[k], m[k]))
    for k in s:
        if k not in m:
            extra.setdefault("set: " + k, []).append(s["name"])
    assert len(s["clocks"]) == len(m["clocks"]), s["name"]
    for c in s["clocks"]:
        q = [x for x in m["clocks"] if x["clock"] == c["clock"]]
        assert len(q) == 1
        w = "%s tuning %.3f" % (s["name"], c["clock"])
        for k, v in c.items():
            if k in EXACT | CLOSE:
                leaf(w, k, v, q[0][k])
            elif k == "axes":
                axes(w, v, q[0])
            elif k == "why_not":
                if bool(v) != bool(q[0]["why_not"]):
                    bad.append((w, k, v, q[0]["why_not"]))
                elif v:
                    notes.append("%s: not admissible. driver: '%s' | mine: '%s'" % (w, v, q[0]["why_not"]))
            else:
                extra.setdefault("clock: " + k, []).append(w)
    if len(s["tests"]) != len(m["tests"]):
        notes.append("%s: %d test batches in the driver's file, %d in mine: driver %s | mine %s"
                     % (s["name"], len(s["tests"]), len(m["tests"]), [(t["clock"], t["noise_scale"], t["variant"]) for t in s["tests"]],
                        [(t["clock"], t["noise_scale"], t["variant"]) for t in m["tests"]]))
    for t in s["tests"]:
        q = [x for x in m["tests"] if x["clock"] == t["clock"] and x["noise_scale"] == t["noise_scale"] and x["variant"] == t["variant"]]
        w = "%s test %.3f x%g '%s'" % (s["name"], t["clock"], t["noise_scale"], t["variant"])
        if len(q) != 1:
            notes.append("%s: no counterpart by name in my file" % w)
            continue
        for k, v in t.items():
            if k in EXACT | CLOSE:
                leaf(w, k, v, q[0][k])
            else:
                extra.setdefault("test: " + k, []).append((w, v))
print("numbers and words that must be equal: %d compared, %d differ" % (n_exact, len(bad)))
for b in bad:
    print("   DIFFERS:", b)
print("other numbers: %d compared; largest differences:" % n_close)
for k, v in sorted(worst.items()):
    print("   %-28s %.3g%s  at %s %s" % (k, v[0], "" if v[1] is None else " (relative %.2g)" % v[1], v[2], v[3:] if len(v) > 3 else ""))
print("notes:")
for x in notes:
    print("   ", x)
print("keys of the driver without a counterpart in my file:")
for k, v in extra.items():
    print("   ", k, "in", len(v), "places;", "first:", str(v[0])[:300])
