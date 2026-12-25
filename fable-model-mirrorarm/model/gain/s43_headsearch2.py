# -*- coding: utf-8 -*-
"""Second sitting: s37_headsearch.py again with a guard.  The first runs (stopped after generation 10, files stopped_gen10_search3_h2_085 and _h1_085) had run into rows with rates of +2 to +22 per ps that exist only in the
search's fast setting (single precision, time step x 1.5) or only in half.py; cell.py gives -0.5 to -1.9 for them (s42_artefact.log).
Changes: (1) a row whose rate is above +0.6 per ps counts as failed (a real growth has to come up through zero, it cannot jump there);  (2) time step x 1.2 instead of x 1.5;
(3) the start file may hold only some of the islands (the rows that both programs confirmed); the others start at random.
Contacts: k<R> = whole head kept, both ways, through R;  e<R> = head for entering, density for leaving fluid, through R.   usage: as search3.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
new = ", ".join('"%s%d": dict(hold=%.1f, head=%s)' % (k, R, R, h) for k, h in (("k", "(1.0, 1.0)"), ("e", "(1.0, 0.0)")) for R in (0, 5, 10, 15, 20, 25, 30))
src = open(os.path.join(HERE, "search3.py"), encoding="utf-8").read()
for a, b in (('SIDE = {"none": {},', 'SIDE = {"none": {}, %s,' % new),
             ('if r["dead"] or not np.isfinite(r["rate"]):', 'if r["dead"] or not np.isfinite(r["rate"]) or r["rate"] > 0.6:'),
             ('dt_factor=1.5', 'dt_factor=1.2')):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
exec(compile(src, "search3.py with a middle that keeps the head and a guard", "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "search3.py")})
