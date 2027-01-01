# -*- coding: utf-8 -*-
"""The trits, inputs, clock factors, levels and seeds that drive8.group_rows makes with the Python that runs this file, against every stored group (made with numpy 1.26.4 or 2.4.6): are they the same?"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); sys.path.insert(0, TOP)
import numpy as np
import drive8 as D
import cell4 as C
n = bad = 0; by = {}
for f in sorted(glob.glob(os.path.join(TOP, "rows", "*_g[0-9][0-9].json"))):
    d = json.load(open(f, encoding="utf-8")); by[d["engine"]["numpy"]] = by.get(d["engine"]["numpy"], 0) + 1
    if d["set"] not in D.SETS:
        continue
    for a, b in zip(D.group_rows(d["set"], d["part"], d["group"]), d["rows"]):
        n += 1; bad += any(json.loads(json.dumps(v)) != b[k] for k, v in a.items())
print("numpy", np.__version__, ":", n, "stored arm rows compared,", bad, "different; files by numpy version:", by)
x = C.lanes(7040100000, 601); print("first states of the generator, seed 7040100000: first", int(x[0]), "last", int(x[-1]), "sum mod 2^63", int(sum(int(v) for v in x) % 2 ** 63))
