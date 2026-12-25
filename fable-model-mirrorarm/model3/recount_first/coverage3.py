# -*- coding: utf-8 -*-
"""coverage3.py - which keys of the driver's result file does compare3.py touch? (runs compare3 and looks at the keys)"""
import contextlib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import compare3 as C


def keys(x, path=()):
    """names of the leaves without the numbers of list places and without the names of sets"""
    if isinstance(x, dict):
        for k, v in x.items():
            yield from keys(v, path + (str(k),))
    elif isinstance(x, list):
        if not x:
            yield path + ("(empty list)",)
        for v in x:
            yield from keys(v, path)
    else:
        yield path


have = {}
for s in C.D["sets"]:
    for k in keys(s, ("set",)):
        have[k] = have.get(k, 0) + 1
for part in ("tables", "cases", "Q1", "Q2", "Q3"):
    for k in keys(C.D["analogue"][part], (part,)):
        have[k] = have.get(k, 0) + 1
touched = {tuple(w for w in p.split("/") if not w.replace(".", "").replace("-", "").isdigit()) for p in C.seen}
names = set()
for t in touched:
    names.update(t)
print("leaves of the driver's file whose own name never appears in the comparison:")
n = 0
for k, c in sorted(have.items()):
    last = [w for w in k if w != "(empty list)"][-1]
    if last not in names:
        n += c
        print("   %-70s %d" % ("/".join(k), c))
print("together", n, "of", sum(have.values()))
