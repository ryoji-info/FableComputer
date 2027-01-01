# -*- coding: utf-8 -*-
"""compare.py (lane design): every printed number of the cloud task's fluid outputs against the same program's output on this computer, line by line.
Usage: python compare.py <record folder> <my folder> <out.json>
A line is compared with the line of the same place.  Numbers of run times and steps are left out (lines that name seconds or steps)."""
import json
import os
import re
import sys

A, B = sys.argv[1], sys.argv[2]
NUM = re.compile(r"[-+]?\d+\.\d+(?:e[-+]?\d+)?|[-+]?\d+(?:e[-+]?\d+)?")
files = [("t0_check.out", "t0_check.out"), ("out/s1_read.out", "s1_read.out"), ("out/s1b_trim.out", "s1b_trim.out"), ("out/s3_sign.out", "s3_sign.out")] + [("out/s2_read_%s.out" % k, "s2_read_%s.out" % k) for k in ("85", "40", "85_x2", "40_x2")]
res = {}
for fa, fb in files:
    pa, pb = os.path.join(A, fa), os.path.join(B, fb)
    if not os.path.exists(pb):
        print("%-22s not run here" % fb)
        continue
    la = [l.rstrip() for l in open(pa, encoding="utf-8-sig") if l.strip() and not re.search(r"ms per step|^exit|steps per period|^done", l)]
    lb = [l.rstrip() for l in open(pb, encoding="utf-8-sig") if l.strip() and not re.search(r"ms per step|^exit|steps per period|^done", l)]
    n = same = 0
    worst, diff = 0.0, []
    for i, (x, y) in enumerate(zip(la, lb)):
        a, b = NUM.findall(x), NUM.findall(y)
        if len(a) != len(b):
            diff.append(dict(line=i + 1, record=x, here=y, note="another number of values"))
            continue
        for u, v in zip(a, b):
            n += 1
            if float(u) == float(v):
                same += 1
            else:
                d = abs(float(u) - float(v))
                worst = max(worst, d)
                diff.append(dict(line=i + 1, record=u, here=v, difference=d, text=x.strip()[:110]))
    res[fb] = dict(lines_record=len(la), lines_here=len(lb), numbers=n, equal_as_printed=same, largest_difference=worst, differences=diff)
    print("%-22s %d lines (record %d), %d numbers, %d equal as printed, largest difference %.4g" % (fb, len(lb), len(la), n, same, worst))
    for q in diff[:40]:
        print("      line %d: record %s here %s   %s" % (q["line"], q["record"], q["here"], q.get("text", q.get("note", ""))))
json.dump(res, open(sys.argv[3], "w"), indent=1)
