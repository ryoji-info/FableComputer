# -*- coding: utf-8 -*-
"""p1_compare8.py: P1, the cloud record's kinetic numbers (results 1, 7, 9) against the same programs run here with SciPy's own routines.  Every number of its result files is compared.
Cloud files are read, not copied.  written: p1_compare8.json ; printed: p1_compare8.out"""
import json
import os
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cloud", "part8-cloud-model", "model", "out")
out = dict(what=__doc__.split("\n")[0], items=[])
num = re.compile(r"[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?")


def flat(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flat(v, p + "/" + str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from flat(v, p + "/%d" % i)
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        yield p, float(x)


def compare(nm, a, b, skip=("seconds", "trace")):
    A, B = dict(flat(a)), dict(flat(b))
    keys = [k for k in A if k in B and not any(s in k for s in skip)]
    miss = [k for k in A if k not in B and not any(s in k for s in skip)]
    d = [(abs(A[k] - B[k]), abs(A[k] - B[k]) / max(abs(A[k]), 1e-9), k) for k in keys]
    w = max(d) if d else (0, 0, "")
    out["items"].append(dict(file=nm, numbers=len(keys), missing=len(miss), largest_difference=w[0], at=w[2], cloud=A.get(w[2]), here=B.get(w[2])))
    print("%-22s %5d numbers compared (%d missing) ; largest difference %.2e at %s (record %.6g, here %.6g)" % (nm, len(keys), len(miss), w[0], w[2], A.get(w[2], 0), B.get(w[2], 0)))


for t in ("85", "40"):
    for nm in ("k1_%s_read" % t, "k1_%s" % t, "k2_%s" % t):
        f, g = os.path.join(C, nm + ".json"), os.path.join(HERE, "cl_" + nm + ".json")
        if os.path.exists(g):
            compare(nm, json.load(open(f)), json.load(open(g)))
        else:
            print("%-22s not run (yet)" % nm)
# the printed text of the reading programs: numbers line by line
for t in ("85", "40"):
    f, g = os.path.join(C, "k1_read_%s.out" % t), os.path.join(HERE, "cl_k1_read_%s.log" % t)
    if os.path.exists(g):
        a, b = open(f, encoding="utf-8").read().splitlines()[1:], open(g, encoding="utf-8").read().splitlines()[1:]
        na, nb = [num.findall(l) for l in a], [num.findall(l) for l in b]
        eq = sum(x == y for p, q in zip(na, nb) for x, y in zip(p, q))
        tot = sum(len(p) for p in na)
        dif = [(p, q) for p, q in zip(a, b) if num.findall(p) != num.findall(q)]
        out["items"].append(dict(file="k1_read_%s.out" % t, printed_numbers=tot, equal_as_printed=eq))
        print("k1_read_%s.out: %d of %d printed numbers equal as printed" % (t, eq, tot))
        for p, q in dif[:4]:
            print("     record: " + p.strip()[:200])
            print("     here:   " + q.strip()[:200])
json.dump(out, open(os.path.join(HERE, "p1_compare8.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
