# -*- coding: utf-8 -*-
"""Second sitting: the strict search with a REAL side contact: net flow through R ohm um in total (both halves) over 50 nm, entering fluid at rest, leaving fluid with its own velocity, and the exchange of electrons in both directions (exchange.py).
R is a free number of the search, 40 to 1500 ohm um (a small R lets much charge in and out, but the exchange then slows the wave).  Island  <stack>:x:lev ;  x0 = the same without the exchange.
Judge as in s56 / s61: the better half of the rows again on a grid 1.45 times finer with a quarter of the artificial smoothing, the worse result counts; exact head relation not needed (no held middle).
usage: as search3.py, but start=<file> from=<island> needed (x of an island <stack>:<contact>:lev; R starts at rx=<value between 0 and 1>, 0.35 if not given)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exchange                                                          # puts the changed half.py in place
src = open(os.path.join(HERE, "search3.py"), encoding="utf-8").read()
for a, b in (('SIDE = {"none": {},', 'SIDE = {"x": dict(ex=1.0), "x0": dict(ex=0.0), "none": {},'),
             ('lev="lev" in opt, cut="cut" in opt, n=n)', 'lev="lev" in opt, cut="cut" in opt, n=n + (con[0] == "x"), rx=con[0] == "x")'),
             ('    i = 3\n    ln =', '    if s["rx"]:\n        R, x = float(np.exp(np.log(40.0) + (np.log(1500.0) - np.log(40.0)) * fold(x[-1]))), x[:-1]\n    i = 3\n    ln ='),
             ('form="V", tau=tau, **s["con"])', 'form="V", tau=tau, **s["con"])\n    if s["rx"]:\n        w.update(gc=ZU / R, lc=50.0, mom="real")'),
             ('if r["dead"] or not np.isfinite(r["rate"]):', 'if r["dead"] or not np.isfinite(r["rate"]) or r["rate"] > 0.6:'),
             ('dt_factor=1.5', 'dt_factor=1.2, sm=sm'),
             ('def judge(rows, m, fb):', 'def judge(rows, m, fb, sm=0.2):'),
             ('judge([rows[i] for i in ii], 1.45 * m, fb)', 'judge([rows[i] for i in ii], 1.45 * m, fb, 0.05)'),
             ('if b["island"] == s["name"]]', 'if b["island"] == opt.get("from", s["name"])]'),
             ('x0, sig = np.array(o[0]["x"]), 0.05', 'x0, sig = np.array(o[0]["x"]), 0.05\n                if len(x0) == s["n"] - 1:\n                    x0 = np.append(x0, float(opt.get("rx", 0.35)))')):
    assert src.count(a) == 1, (src.count(a), a)
    src = src.replace(a, b)
exec(compile(src, "search3.py with a real side contact", "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "search3.py")})
