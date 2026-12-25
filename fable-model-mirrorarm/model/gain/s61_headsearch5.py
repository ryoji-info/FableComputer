# -*- coding: utf-8 -*-
"""Second sitting: the strict search (s56_headsearch4.py: exact head relation, choked middle = failed, second judgement on a grid 1.45 times finer with a quarter of the artificial smoothing, the worse of the two results counts)
with contacts that physics allows:   k<R> = whole head kept, both ways, through R ohm um (28.6 = the smallest resistance of a strip that feeds both halves, 57.2 = the smallest of one edge);
s<R>  = side contact of R ohm um (one half) spread over 50 nm, entering fluid at rest, leaving fluid keeps its velocity ('real' rule);   s<R>w = the same over 100 nm.   usage: as search3.py; start=<file>, and from=<island of that file> for islands with other names"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exacthead                                                         # puts the changed half.py in place
new = ", ".join('"k%s": dict(hold=%s, head=(1.0, 1.0))' % (str(R).replace(".", "p"), R) for R in (0, 5, 10, 15, 20, 28.6, 40, 57.2))
new += ", " + ", ".join('"s%s%s": dict(gc=169.75 / %s, lc=%s, mom="real")' % (str(R).replace(".", "p"), w, R, lc) for R in (28.6, 57.2, 100) for w, lc in (("", 50.0), ("w", 100.0)))
src = open(os.path.join(HERE, "search3.py"), encoding="utf-8").read()
for a, b in (('SIDE = {"none": {},', 'SIDE = {"none": {}, %s,' % new),
             ('if r["dead"] or not np.isfinite(r["rate"]):', 'if r["dead"] or not np.isfinite(r["rate"]) or r["rate"] > 0.6:'),
             ('dt_factor=1.5', 'dt_factor=1.2, sm=sm'),
             ('def judge(rows, m, fb):', 'def judge(rows, m, fb, sm=0.2):'),
             ('judge([rows[i] for i in ii], 1.45 * m, fb)', 'judge([rows[i] for i in ii], 1.45 * m, fb, 0.05)'),
             ('if b["island"] == s["name"]]', 'if b["island"] == opt.get("from", s["name"])]')):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
for a in sys.argv[7:]:
    assert "=" in a or a.split(":")[1] in "none " + new, "unknown contact " + a
exec(compile(src, "search3.py with the exact head relation, a guard, two smoothings and real contacts", "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "search3.py")})
