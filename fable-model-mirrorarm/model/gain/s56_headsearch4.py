# -*- coding: utf-8 -*-
"""Second sitting: the search with a middle that keeps the head, fourth form.  As s49_headsearch3.py (exact head relation, choked middle = failed, rate above +0.6 = failed, time step x 1.2), and new:
the second judgement of the better half of the rows is made on the grid 1.45 times finer AND with a quarter of the artificial smoothing (sm 0.05 instead of 0.2); the worse of the two results counts.
So a row that lives from steep fronts whose width is set by the artificial smoothing gets no good score (s54_which.py had shown that the best rows of the third form did).
Contacts: k<R> = whole head kept, both ways, through R ohm um; e<R> = head for entering, density for leaving fluid; none = closed.   usage: as search3.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exacthead                                                         # puts the changed half.py in place
new = ", ".join('"%s%d": dict(hold=%.1f, head=%s)' % (k, R, R, h) for k, h in (("k", "(1.0, 1.0)"), ("e", "(1.0, 0.0)")) for R in (0, 5, 10, 15, 20, 25, 30))
src = open(os.path.join(HERE, "search3.py"), encoding="utf-8").read()
for a, b in (('SIDE = {"none": {},', 'SIDE = {"none": {}, %s,' % new),
             ('if r["dead"] or not np.isfinite(r["rate"]):', 'if r["dead"] or not np.isfinite(r["rate"]) or r["rate"] > 0.6:'),
             ('dt_factor=1.5', 'dt_factor=1.2, sm=sm'),
             ('def judge(rows, m, fb):', 'def judge(rows, m, fb, sm=0.2):'),
             ('judge([rows[i] for i in ii], 1.45 * m, fb)', 'judge([rows[i] for i in ii], 1.45 * m, fb, 0.05)')):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
exec(compile(src, "search3.py with the exact head relation, a guard and two smoothings", "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "search3.py")})
