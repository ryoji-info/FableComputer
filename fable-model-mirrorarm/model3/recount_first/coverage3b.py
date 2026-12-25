# -*- coding: utf-8 -*-
"""coverage3b.py - place by place: how many leaves of a kind has the driver's result file, and how many of them did compare3.py compare?
A kind is the path without numbers of list places, names of sets, tests, clocks and cases."""
import contextlib
import io
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import compare3 as C


def leaves(x, path):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, path + [str(k)])
    elif isinstance(x, list):
        if not x:
            yield path
        for v in x:
            yield from leaves(v, path + ["#"])
    else:
        yield path


def kind(p):
    out = []
    for w in p:
        if w == "#" or re.fullmatch(r"-?\d+(\.\d+)?", w):
            continue
        out.append(w)
    return "/".join(out)


have = Counter()
for s in C.D["sets"]:
    for p in leaves(s, ["sets"]):
        have[kind(p)] += 1
for part, v in C.D["analogue"].items():
    for p in leaves(v, ["analogue", part]):
        have[kind(p)] += 1
seen = Counter()
for p in C.seen:
    w = p.split("/")
    if w[0] == "sets":
        w = ["sets"] + w[2:]                                     # name of the set
        if len(w) > 2 and w[1] == "tests":
            w = w[:2] + w[3:]                                    # name of the test
        if len(w) > 2 and w[1] == "clocks":
            w = w[:2] + w[3:]
    elif w[0] == "analogue":
        if w[1] in ("Q1", "Q2", "Q3", "tables", "cases"):
            w = w[:2] + w[3:]
        if len(w) > 3 and w[2] == "misses":
            w = w[:3] + w[4:]
    seen[kind(w)] += 1
tot = sum(have.values())
less = 0
print("%d leaves in the driver's result file (sets and analogue part)" % tot)
print("%-75s %7s %9s" % ("kind of leaf that was not compared everywhere", "there", "compared"))
for k in sorted(have):
    if seen[k] < have[k]:
        less += have[k] - seen[k]
        print("%-75s %7d %9d" % (k, have[k], seen[k]))
print("not compared by compare3.py: %d of %d" % (less, tot))
