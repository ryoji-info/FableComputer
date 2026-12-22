# -*- coding: utf-8 -*-
"""Compares results that were run again with the stored ones.
usage: compare_runs.py <folder> [<largest allowed difference, default 1e-9> [ends]]
<folder> is the folder that SE_RESULTS named during the new runs.  Every result in it is compared with the stored result of the same name under out/, or under ends/
(runs of ends.py), if the word ends is given: every number, every word, every count.  Not compared: run time, device, place of the result, name of the batch and the words for the ends
(key ends), which changed between the runs.  Left out: the folders batch/ and parts/ and the copies of configurations, which the package does not hold.  Some results
lack the keys width and stress_at_turn of forms.py or the key state of front.py, which came in with those options; a missing key counts as 0, "reset" and "start of the
step", the values without the options.  Standard library only."""
import json
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
NOT = {"seconds", "device", "out", "batch", "ends"}
WITHOUT = {"width": 0.0, "stress_at_turn": "reset", "state": "start of the step"}


def walk(a, b, at, found):
    """found: [numbers compared, largest difference, where, other differences]"""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted((set(a) ^ set(b)) - NOT):
            if (not at and k in WITHOUT and dict(a, **b)[k] == WITHOUT[k]) or (k == "over_source" and dict(a, **b)[k] == 0):      # over_source came later
                continue
            found[3].append("%s/%s only in one of them" % (at, k))
        for k in (set(a) & set(b)) - NOT:
            walk(a[k], b[k], at + "/" + k, found)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            found[3].append("%s: %d and %d entries" % (at, len(a), len(b)))
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, "%s/%d" % (at, i), found)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool):
        found[0] += 1
        if not (math.isfinite(a) and math.isfinite(b)):
            if not (a == b or (math.isnan(a) and math.isnan(b))):
                found[3].append("%s: %r and %r" % (at, a, b))
        elif abs(a - b) > found[1]:
            found[1], found[2] = abs(a - b), at
    elif a != b:
        found[3].append("%s: %r and %r" % (at, a, b))


if len(sys.argv) < 2:
    sys.exit(__doc__)
root = os.path.abspath(sys.argv[1]); limit = float(sys.argv[2]) if len(sys.argv) > 2 else 1e-9
stored = sys.argv[3] if len(sys.argv) > 3 else "out"; assert stored in ("out", "ends")
n = bad = 0
for d, dirs, files in os.walk(root):
    dirs[:] = sorted(x for x in dirs if x not in ("batch", "parts"))
    for f in sorted(files):
        rel = os.path.relpath(os.path.join(d, f), root).replace("\\", "/")
        if not f.endswith(".json") or f.startswith(("cfg_va_", "va_axis_")) or f.endswith("_tab.json"):
            continue
        ref = os.path.join(HERE, stored, rel.replace("/", os.sep))
        if not os.path.exists(ref):
            print("%-60s no stored result of this name" % rel); continue
        r = [0, 0.0, "", []]
        walk(json.load(open(os.path.join(d, f))), json.load(open(ref)), "", r)
        ok = r[1] <= limit and not r[3]; n += 1; bad += not ok
        print("%-60s %7d numbers, largest difference %.1e%s  %s" % (rel, r[0], r[1], " (%s)" % r[2] if r[1] else "", "ok" if ok else "NOT EQUAL " + "; ".join(r[3][:4])))
print("%d results compared, %d not equal to within %g" % (n, bad, limit))
sys.exit(1 if bad or not n else 0)                           # nothing compared is no success
