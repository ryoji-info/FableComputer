# -*- coding: utf-8 -*-
"""Step 3: every value of recount_second.json against second2/result_second.json, matched by set, clock and noise scale.
Whole numbers, truth values and texts must be equal.  Other numbers: the difference is listed, the largest one per field is reported.
usage: python -B -X utf8 compare.py [file of the other reading, default second2/result_second.json]"""
import collections
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)); CONTACT = os.path.dirname(HERE)
OTHER = sys.argv[1] if len(sys.argv) > 1 else os.path.join(CONTACT, "second2", "result_second.json")
raw = open(OTHER, "rb").read(); D = json.loads(raw.decode("utf-8")); M = json.load(open(os.path.join(HERE, "recount_second.json"), encoding="utf-8"))
print("other reading:", OTHER, "SHA-256", hashlib.sha256(raw).hexdigest(), "read", time.strftime("%Y-%m-%d %H:%M:%S"))
print("top keys, other:", {k: (v if not isinstance(v, (list, dict)) else type(v).__name__ + " of %d" % len(v)) for k, v in D.items()})

name = lambda s: "%s_%g%s%s" % (s["design"], s["R"], "_law%g" % s["law"] if s["law"] else "", "_ruleA" if s["noise_rule"] == "A" else "")
KEYS = {"sets": name, "clocks": lambda c: "clock %.3f" % c["clock"], "test": lambda t: "noise %g x" % t["noise_scale"]}
only_mine, only_other, texts, whole, real = [], collections.Counter(), [], [], []; n = collections.Counter()


def walk(path, field, a, b):
    """a: mine, b: the other"""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in a:
            if k in b:
                walk(path + [k], field + [k], a[k], b[k])
            else:
                only_mine.append("/".join(path + [k]))
        for k in b:
            if k not in a:
                only_other["/".join(field + [k])] += 1
    elif isinstance(a, list) and isinstance(b, list) and field and field[-1] in KEYS:
        f = KEYS[field[-1]]; x, y = {f(q): q for q in a}, {f(q): q for q in b}
        assert len(x) == len(a) and len(y) == len(b), path
        if list(x) != list(y):
            print("order or members differ at", "/".join(path) or "top", "\n   mine ", list(x), "\n   other", list(y))
        for k in x:
            if k in y:
                walk(path + [k], field, x[k], y[k])
            else:
                only_mine.append("/".join(path + [k]))
        for k in y:
            if k not in x:
                only_other["MEMBER " + "/".join(path + [k])] += 1
    elif isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        n["truth values or null"] += 1
        if a is not b:
            whole.append(("/".join(path), a, b))
    elif isinstance(a, str) or isinstance(b, str):
        n["texts"] += 1
        if a != b:
            texts.append(("/".join(path), a, b))
    elif isinstance(a, int) and isinstance(b, int):
        n["whole numbers"] += 1
        if a != b:
            whole.append(("/".join(path), a, b))
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
        n["other numbers"] += 1; real.append(("/".join(path), "/".join(field), float(a), float(b)))
    else:
        whole.append(("/".join(path), a, b))


walk([], [], M, D)
print("\ncompared:", dict(n))
print("\nwhole numbers, truth values, null that differ:", len(whole))
for p, a, b in whole:
    print("   %-60s mine %r   other %r" % (p, a, b))
print("texts that differ:", len(texts))
for p, a, b in texts:
    print("   %-60s\n        mine  %r\n        other %r" % (p, a, b))
print("in mine only:", len(only_mine)); [print("  ", p) for p in only_mine]
print("in the other only (field, how often):"); [print("   %-50s %d" % kv) for kv in only_other.items()]
print("\nother numbers, per field: how many, how many differ by more than 1e-12, largest difference (place, mine, other), largest relative difference")
by = collections.defaultdict(list)
for p, f, a, b in real:
    by[f].append((abs(a - b), p, a, b))
for f, v in by.items():
    d, p, a, b = max(v); rel = max((x[0] / max(abs(x[2]), 1e-300)) if x[0] else 0.0 for x in v)
    print("   %-28s %4d %4d   %.3e  at %-46s %.8g  %.8g   relative %.2e" % (f, len(v), sum(x[0] > 1e-12 for x in v), d, p, a, b, rel))
json.dump(dict(other=OTHER, other_sha256=hashlib.sha256(raw).hexdigest(), compared=dict(n), whole=whole, texts=texts, only_mine=only_mine, only_other=dict(only_other),
               largest={f: dict(difference=max(v)[0], place=max(v)[1], mine=max(v)[2], other=max(v)[3], number=len(v), over_1e_12=sum(x[0] > 1e-12 for x in v)) for f, v in by.items()}),
          open(os.path.join(HERE, "compare_%s.json" % os.path.splitext(os.path.basename(OTHER))[0]), "w", encoding="utf-8"), indent=1)
