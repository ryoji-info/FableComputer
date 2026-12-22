# -*- coding: utf-8 -*-
"""The growth of the wave of one pumped cell against its size, in the third program (cell_third.py): one depth, one gentle start of the pump, waves of many sizes.

Question: does the growth of a small wave come out the same for every size, as it must while the wave is small?  With the density kept the stress at x = 0 jumps
when the flow turns inward, and a wave acts on the cell also by moving that moment.  A program with a sharp switch turns only at its time steps.  It cannot follow
a wave that moves the moment by less than one step.

The pump rises within 40 time units.  After 12 carrier periods a wave a * sin(pi x / 2 L) is added to the density, with a from 0.0003 to 0.5; most of it dies out at
once, and what is left is the growing wave.  Its growth is read over the carrier periods 24 to 40, its size is the mean over them.
usage: sizes.py <depth> <k> <n> <width>     21 k grid cells (k = 5, 10); n: time steps n times shorter than in cell_third.py; width: as there (0: sharp switch)
Result: sizes_p<depth>_N<21k>_n<n>_w<width>.json, in the folder named by the environment variable SE_RESULTS; without it in ends/ beside this script, where the
stored results are, and a job whose result is there is not run again.   numpy only."""
import json
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 5:
    sys.exit(__doc__)
p, k, n, width = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
OUT = os.environ.get("SE_RESULTS") or os.path.join(HERE, "ends")
fn = os.path.join(OUT, "sizes_p%.4f_N%d_n%d_w%g.json" % (p, 21 * k, n, width))
if os.path.exists(fn):
    print("skip, done:", fn); sys.exit(0)
SIZES = (3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 0.1, 0.2, 0.3, 0.4, 0.5)
src = open(os.path.join(HERE, "cell_third.py"), encoding="utf-8").read()
for old, new in (
        ("cases = [(p, 1e-6) for p in (0.12, 0.13, 0.135, 0.14, 0.145, 0.15, 0.155, 0.16)]; nper, ramp = 70, 40.0", "cases = [(DEPTH, a) for a in ADDED]; nper, ramp = 41, 40.0"),
        ("npp = int(math.ceil(T0 / (0.6 * dxc.min() / 1.0)))", "npp = SHORTER * int(math.ceil(T0 / (0.6 * dxc.min() / 1.0)))"),
        ("h = 1 + SEED * np.sin(np.pi * xc / (2 * L))", "h = 1 + 1e-6 * np.sin(np.pi * xc / (2 * L)) + 0 * SEED"),
        ("    if k % 500 == 0:\n", "    if k == 12 * npp - 1:\n        h = h + SEED * np.sin(np.pi * xc / (2 * L))\n    if k % 500 == 0:\n"),
        ("OUT = os.path.join(os.environ.get(\"SE_RESULTS\") or os.path.join(HERE, \"out\"), \"third\"); os.makedirs(OUT, exist_ok=True)", "OUT = HERE"),
        ("if os.path.exists(fn):", "if False:"),
        ("for f in FORMS:\n    rr =", "for f in ():\n    rr ="),
        ("json.dump(res, open(fn + \".tmp\", \"w\")); os.replace(fn + \".tmp\", fn)\nprint(\"saved\", fn, \"%d steps per period, %.0f s\" % (npp, res[\"seconds\"]))", "")):
    assert src.count(old) == 1, old
    src = src.replace(old, new)
sys.argv = ["cell_third.py", "onset", str(k), "0.2", str(width)]
g = dict(__name__="__main__", __file__=os.path.join(HERE, "cell_third.py"), DEPTH=p, ADDED=SIZES, SHORTER=n)
exec(compile(src, "cell_third.py with waves of many sizes", "exec"), g)
res = dict(code="third", what="sizes", N=21 * k, npp=g["npp"], shorter=n, width=width, p=p, rows=[], seconds=g["res"]["seconds"])
for r in g["res"]["rows"]:
    z = r["Zabs_per_period"]
    res["rows"].append(dict(form=r["form"], p=p, added=r["seed"], rate=math.log(z[40] / z[24]) / 16 * g["F0"], size=math.exp(sum(math.log(x) for x in z[24:41]) / 17), dead=r["dead"], Zabs_per_period=z))
    print("%-8s depth %.4f, %d grid cells, %d steps a period, width %g, added %.4f: size %.6f, growth per time unit %+.5f" % (r["form"], p, 21 * k, g["npp"], width, r["seed"], res["rows"][-1]["size"], res["rows"][-1]["rate"]))
os.makedirs(OUT, exist_ok=True); json.dump(res, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn); print("saved", os.path.basename(fn), "%.0f s" % res["seconds"])
