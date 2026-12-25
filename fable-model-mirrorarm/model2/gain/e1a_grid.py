# -*- coding: utf-8 -*-
"""E1(a): grid check of Part V's cell under law G where the two programs differ on 63 cells (middle held through 57.2 ohm um; also 20 and 0 near the onset): 63, 105 and 168 cells per half, smoothing 0.2 and 0.05, both programs.
usage: e1a_grid.py <R> <m,m,...> <p> [<p> ...]"""
import time

from gtools import *

t0 = time.time()
R, MM, P = float(sys.argv[1]), [int(v) for v in sys.argv[2].split(",")], [float(v) for v in sys.argv[3:]]
first = lambda p: dict(stack=(2, 2, 2), len=PART5, form="P", src="both", Rm=R, dr=[("S1", 2, p, 0.0, "cw"), ("S2", 2, -p, 0.0, "cw")])
second = lambda p: dict(stack=(2, 2, 2), len=PART5, form="P", hold=R, dr=N.pump(p))
out = []
for m in MM:
    for sm in (0.2, 0.05):
        b = grow2([second(p) for p in P], m, nper=20, law="G", sm=sm)
        G.SMOOTH = sm
        a = grow_pair1([first(p) for p in P], m, nper=20, law="G")
        G.SMOOTH = 0.2
        out.append(dict(R=R, cells=21 * m, smoothing=sm, pump=P, first=a, second=b, onset_first=zero(P, [r["rate"] for r in a]), onset_second=zero(P, [r["rate"] for r in b])))
        print("R %g, %d cells, smoothing %.2f | %.0f s: first %s (onset %s), second %s (onset %s); speeds %s, %s; lowest density %s" % (R, 21 * m, sm, time.time() - t0, ["%+.4f" % r["rate"] for r in a], out[-1]["onset_first"], ["%+.4f" % r["rate"] for r in b], out[-1]["onset_second"], ["%.3f" % r["u"] for r in a], ["%.3f" % r["u"] for r in b], ["%.2f" % r["hminrun"] for r in b]), flush=True)
        dump(out, "e1a_grid_R%g.json" % R)
