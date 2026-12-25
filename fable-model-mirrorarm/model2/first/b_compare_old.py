# -*- coding: utf-8 -*-
"""Stage B: are the main numbers of stageB_first.json those that the second subagent left (b_old_stageB_first_0707.json)?  Written 24 December 2026 by the third subagent.  Reads files only."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); a, b = (json.load(open(os.path.join(H, f), encoding="utf-8")) for f in ("b_old_stageB_first_0707.json", "stageB_first.json")); n = 0; big = 0.0; miss = []


def walk(x, y, k=""):
    global n, big
    if isinstance(x, dict):
        for q in x:
            if q in ("time",):
                continue
            if q not in y:
                miss.append(k + "/" + q)
            else:
                walk(x[q], y[q], k + "/" + q)
    elif isinstance(x, list):
        if len(x) != len(y):
            miss.append("%s: length %d, %d" % (k, len(x), len(y)))
        for i, (p, q) in enumerate(zip(x, y)):
            walk(p, q, "%s[%d]" % (k, i))
    elif isinstance(x, (int, float)) and not isinstance(x, bool) and isinstance(y, (int, float)):
        n += 1; big = max(big, abs(x - y))
    elif x != y:
        miss.append("%s: %s -> %s" % (k, str(x)[:60], str(y)[:60]))


for k in ("B1", "B2", "B3"):
    walk(a[k], b[k], k)
print("numbers compared in B1, B2, B3: %d; largest difference %.1e; other differences: %s" % (n, big, miss[:20]))
