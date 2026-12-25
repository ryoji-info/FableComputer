# -*- coding: utf-8 -*-
"""Ranges quoted in the report, computed from the tables: what changes from the forms of Tables B9/B10 (control/source_forms.py) to every end right; how far the published values
of the second code lie below the right ones; margins expected from held states.  Subagent "gap", 23 December 2026.   -> ranges.json"""
import json, os
import analyse as A
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = {}
WAVES, SPEEDS = ("size 0", "size 1", "unequal"), ("speed 0", "speed 1")
pc = lambda a, b, q: (a[q] - b[q]) if q in ("angle", "phase 0", "phase 1") else 100 * (a[q] / b[q] - 1)
for n1, n2 in ((99, 240), (199, 480)):
    F, S = A.first(n1), A.second(n2)
    for num, name in (("one", "density"), ("pressure", "pressure")):
        for code, G, old, new in (("first", F, A.key1({"N"}, num), A.key1({"N", "Z", "M"}, num)), ("second", S, A.key2({"P", "N"}, num), A.key2(set("PNDT"), num))):
            w, u, ang = [], [], []
            for d in A.DESIGNS:
                a, b = A.Q(G.get(new), d), A.Q(G.get(old), d)
                if a and b:
                    w += [(pc(a, b, q), d, q) for q in WAVES]; u += [(pc(a, b, q), d, q) for q in SPEEDS]; ang.append((pc(a, b, "angle"), d))
            if w:
                OUT["%d/%d %s code, %s, from Tables B9/B10 to every end right" % (n1, n2, code, name)] = dict(waves=[min(w), max(w)], speeds=[min(u), max(u)], angle=[min(ang), max(ang)])
        for d in A.DESIGNS:
            a, b = A.Q(S.get(A.key2(set(), num)), d), A.Q(S.get(A.key2(set("PNDT"), num)), d)
            c, e = A.Q(F.get(A.key1(set(), num)), d), A.Q(F.get(A.key1({"N", "Z", "M"}, num)), d)
            if a and b:
                OUT["%d/%d published against every end right (%s), %s: second code, first code" % (n1, n2, name, d)] = [{q: round(pc(x, y, q), 2) for q in WAVES + SPEEDS + ("angle",)} for x, y in ((a, b), (c, e))]
                half = lambda v: None if v is None else round(v["unequal"] / 2, 4)          # not every variant of the clock 0.120 was run on the finer grid
                OUT["%d/%d half the wave for unequal bits (%s), %s: first, second; as Tables B9/B10, every end right" % (n1, n2, name, d)] = [[half(A.Q(F.get(A.key1(k, num)), d)), half(A.Q(S.get(A.key2(m, num)), d))] for k, m in (({"N"}, {"P", "N"}), ({"N", "Z", "M"}, set("PNDT")))]
for k, v in OUT.items():
    print(k, ":", v)
json.dump(OUT, open(os.path.join(HERE, "ranges.json"), "w"), indent=1)
