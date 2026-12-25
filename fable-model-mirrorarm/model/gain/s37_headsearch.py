# -*- coding: utf-8 -*-
"""Second sitting: an attempt to break the main statement.  The same search as search3.py (free lengths, levels, stack, phases and sizes of the even voltages), but the middle keeps the HEAD (term of the density + u^2/2) through R ohm um:
the best that a passive middle can do.  If a cell with such a middle grew, the statement "the gain needs an end that pushes" would be wrong.
Contacts: k<R> = whole head kept, both ways, through R;  e<R> = head for entering, density for leaving fluid, through R.  Everything else and the arguments: see search3.py (its text is read and run here with the new contacts put in).
usage: s37_headsearch.py <tag> <harmonics> <friction time ps> <generations> <seed> <population> <island> ..."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
new = ", ".join('"%s%d": dict(hold=%.1f, head=%s)' % (k, R, R, h) for k, h in (("k", "(1.0, 1.0)"), ("e", "(1.0, 0.0)")) for R in (0, 5, 10, 15, 20, 25, 30))
src = open(os.path.join(HERE, "search3.py"), encoding="utf-8").read()
assert src.count('SIDE = {"none": {},') == 1
src = src.replace('SIDE = {"none": {},', 'SIDE = {"none": {}, %s,' % new)
exec(compile(src, "search3.py with a middle that keeps the head", "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "search3.py")})
