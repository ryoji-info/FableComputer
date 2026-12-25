# -*- coding: utf-8 -*-
"""Why do 12 F of test rows differ in the two other reads? F of the tuning rows and of the test rows at every read end, own reader, against the driver's entry."""
import json, os
from second_reading import everything, group, freeze, count, smaller, READ_ENDS, SEC, number
R = json.load(open(os.path.join(SEC, "result_second.json"), encoding="utf-8")); D = everything("rows")
for read, n, c in (("Z_plan", "MC2-G-85", 0.19), ("Z_part6", "M220-G-85", 0.14)):
    for r in D.values(): r["y"] = [[number(p) for p in s] for s in r[read]]
    s = next(s for s in R["same_rows_with_other_reads"][read] if s["name"] == n); print(read, n, c, "driver, tuning:", json.dumps(next(x for x in s["clocks"] if x["clock"] == c)))
    for t in s["tests"]: print("   driver, test:", json.dumps(t))
    free = group(D, n, "tune", 0, c)[0]
    for e in range(5):
        f = freeze(*free, e)
        if f is None: print("   ", READ_ENDS[e], "no axes"); continue
        q = count(f, group(D, n, "tune", 1, c), e); a, b = (count(f, group(D, n, "test", k, c), e) for k in (1, 2)); g = lambda q: ", ".join("%.6f" % q[o]["F"] for o in ("SUM", "CARRY", "OR"))
        print("    read end %.3f  smaller F of tuning %.6f | tuning %s | test x1 %s | x2 %s" % (READ_ENDS[e], smaller(q), g(q), g(a), g(b)))
