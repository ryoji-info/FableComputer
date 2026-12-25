# -*- coding: utf-8 -*-
"""E0: under law M with the sharp step of K both programs must still give round 1's numbers: Part V's onset 0.1451 on 63 cells; run B's rate (-0.074 on 63 cells in cell.py, -0.069 on 84 cells in half.py) and one-slot gain 5.28 / 0.60 (cell.py, 63 cells), 5.56 (half.py).
Then the same with the 10-nm edge (round 1's checker: rate -0.072, gain 1.37 / 4.66 / 5.30), and the loaded cells of round 1 (0.80 -> 2.57, 0.76 -> 2.78)."""
import time

from gtools import *

G.CONT = "old"
out, t0 = {}, time.time()
say = lambda *a: print(*a, "| %.0f s" % (time.time() - t0), flush=True)
p5 = lambda p, R: dict(stack=(2, 2, 2), len=PART5, form="P", src="both", Rm=R, dr=[("S1", 2, p, 0.0, "cw"), ("S2", 2, -p, 0.0, "cw")])
P = (0.13, 0.14, 0.15, 0.16)
for kw in (0.0, 10.0):
    a = grow_pair1([p5(p, 0.0) for p in P], 3, law="M", kw=kw)
    b = grow2([dict(stack=(2, 2, 2), len=PART5, form="P", hold=0.0, dr=N.pump(p)) for p in P], 3, law="M", kw=kw)
    za, zb = zero(P, [r["rate"] for r in a]), zero(P, [r["rate"] for r in b])
    out["Part V, law M, edge %g nm" % kw] = dict(pump=P, first=a, second=b, onset_first=za, onset_second=zb)
    say("Part V's cell, law M, edge of K %g nm, middle held through 0: rates first %s, second %s; onset first %.4f, second %.4f" % (kw, np.round([r["rate"] for r in a], 4), np.round([r["rate"] for r in b], 4), za, zb))
for kw in (0.0, 10.0):
    a = grow1([row_of(RUN_B, s) for s in (0.9, 1.0)], 3, nper=22, law="M", kw=kw)
    b = [grow2([row_of(RUN_B, s) for s in (0.9, 1.0)], m, nper=22, law="M", kw=kw) for m in (3, 4)]
    out["run B rate, law M, edge %g nm" % kw] = dict(first_63=a, second_63=b[0], second_84=b[1])
    say("run B, law M, edge %g nm: rate at 0.9 and 1.0: first (63) %s, second (63) %s, (84) %s; speed %.3f, %.3f" % (kw, *[np.round([r["rate"] for r in x], 4) for x in (a, b[0], b[1])], a[1]["u"], b[1][1]["u"]))
    s1 = slot1([RUN_B], (0.0, 0.9, 1.0), v=0.01, m=3, law="M", kw=kw)[0]
    s2 = slot2([RUN_B], (0.0, 0.9, 1.0), n=63, law="M", kw=kw)[0]
    out["run B one slot, law M, edge %g nm" % kw] = dict(first=s1, second=s2)
    say("run B, one slot: first %s, second %s (best / worst phase, speed)" % (["%.2f/%.2f (%.3f)" % (r["gain"], r["worst"], r["speed"]) for r in s1], ["%.2f/%.2f (%.3f)" % (r["gain"], r["worst"], r["speed"]) for r in s2]))
s = slot1([FIXED, FREE], (0.0, 1.0), m=3, load=1.0, law="M", kw=0.0)
out["loaded cells, law M, sharp"] = s
say("round 1's loaded cells, law M, sharp step, first program: %s" % [["%.2f/%.2f (%.3f)" % (r["gain"], r["worst"], r["speed"]) for r in x] for x in s])
dump(out, "t3_round1.json")
