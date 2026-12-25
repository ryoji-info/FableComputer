# -*- coding: utf-8 -*-
"""Second sitting: was the time step of the first sitting's searches (dt_factor 1.5, single precision, 42 cells) short enough?
RK4 on the staggered grid is stable for (wave speed) x dt/dx up to 1.41; the rule in ghalf.py allows dt_factor x 1.3 with an estimate of the speed that contains the pump's voltage.
Cells: the best cells of the rate searches and of the load searches, and 40 cells around them with steps of 0.05 in the search variables; each run with dt_factor 1.5 (as searched) and 1.0.
A run that went unstable shows as a speed near the Fermi velocity (0.429) that the short time step does not show."""
from gtools import *
from e1c_search2 import decode, encode, spec

np.seterr(all="ignore")
t0, out = time.time(), []
rng = np.random.default_rng(3)
for f, mode in (("e1c_R85b.json", "rate"), ("e1c_L85c.json", "load")):
    d = json.load(open(os.path.join(HERE, f)))
    cells = []
    for b in d["best"][:2]:
        s = spec(b["island"])
        x0 = encode(s, b["cell"], 1.0)
        cells += [decode(s, x0 + (0.05 * rng.standard_normal(len(x0)) if i else 0.0), TAU, 1.0) for i in range(21)]
    res = {}
    for dtf in (1.5, 1.0):
        if mode == "rate":
            r = grow2([row_of(c) for c in cells], nper=11, last=3, ramp=4.0, dt_factor=dtf, block=256, n=42, prec="f4", sm=0.2, law="G")
            res[dtf] = [(x["rate"], x["urun"], x["hminrun"], x["dead"]) for x in r]
        else:
            res[dtf] = [(x[0]["gain"], x[0]["speed"], x[0]["hmin"], x[0]["dead"]) for x in slot2(cells, (1.0,), n=42, sm=0.2, load=1.0, law="G", prec="f4", dt_factor=dtf)]
        print("%s, dt_factor %.1f: %.0f s" % (f, dtf, time.time() - t0), flush=True)
    a, b = np.array(res[1.5], float), np.array(res[1.0], float)
    bad = (abs(a[:, 1] - b[:, 1]) > 0.02) | (a[:, 3] != b[:, 3]) | ~np.isfinite(a[:, 0]) & np.isfinite(b[:, 0])
    out.append(dict(file=f, mode=mode, cells=len(cells), unstable_with_1p5=int(bad.sum()), as_searched=a.tolist(), short_step=b.tolist()))
    print("%s: %d of %d cells go wrong with the search's time step; the two best cells themselves: %s" % (f, bad.sum(), len(cells), ["ok" if not bad[i] else "WRONG" for i in (0, 21)]))
    for i in range(len(cells)):
        print("   cell %2d: step 1.5 result %+.3f speed %.3f density %.2f | step 1.0 result %+.3f speed %.3f density %.2f %s" % (i, a[i, 0], a[i, 1], a[i, 2], b[i, 0], b[i, 1], b[i, 2], "  <-- wrong" if bad[i] else ""), flush=True)
dump(out, "dt_test.json")
