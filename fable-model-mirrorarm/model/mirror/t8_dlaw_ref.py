# -*- coding: utf-8 -*-
"""C4, second sitting: dlaw.py under the model's law against the contact test's linear solution (contact\ref\lin_cell.py): answer at 1 THz per unit clock, form P, with drift, three contacts, three levels (lane C)."""
import os; import sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "ref"))
sys.dont_write_bytecode = True
import numpy as np
import dlaw, lin_cell
from par import W0, ZU
t = time.time()
for sig in (0.0, -0.2, 0.4):
    c = lin_cell.Cell(sig, 0.05975, 16, 1)
    y, V, q = c.answer(1j * W0, [0.0, 57.2 / ZU, 150.0 / ZU], "dens")
    d = dlaw.Drift("gal", 0.05975, sig, dx=0.0004)
    for i, R in enumerate((0.0, 57.2, 150.0)):
        a = d.answer(1j * W0, R / ZU)[0]
        print("level %+.1f R %5.1f: lin_cell %s |%.5f|  dlaw %s |%.5f|  difference %.1e   %.0f s" % (sig, R, np.round(y[i, 0], 5), abs(y[i, 0]), np.round(a, 5), abs(a), abs(a - y[i, 0]), time.time() - t), flush=True)
