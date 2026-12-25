# -*- coding: utf-8 -*-
"""Second sitting: the search with a middle that keeps the head, third form.  As s43_headsearch2.py (guard: a rate above +0.6 per ps counts as failed; time step x 1.2), and with the exact head relation of exacthead.py:
a row whose middle chokes (M^2 above 0.8) counts as failed.   Contacts: k<R> = whole head kept, both ways, through R ohm um; e<R> = head for entering, density for leaving fluid.   usage: as search3.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exacthead                                                         # puts the changed half.py in place
new = ", ".join('"%s%d": dict(hold=%.1f, head=%s)' % (k, R, R, h) for k, h in (("k", "(1.0, 1.0)"), ("e", "(1.0, 0.0)")) for R in (0, 5, 10, 15, 20, 25, 30))
src = open(os.path.join(HERE, "search3.py"), encoding="utf-8").read()
for a, b in (('SIDE = {"none": {},', 'SIDE = {"none": {}, %s,' % new),
             ('if r["dead"] or not np.isfinite(r["rate"]):', 'if r["dead"] or not np.isfinite(r["rate"]) or r["rate"] > 0.6:'),
             ('dt_factor=1.5', 'dt_factor=1.2')):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
exec(compile(src, "search3.py with the exact head relation and a guard", "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "search3.py")})
