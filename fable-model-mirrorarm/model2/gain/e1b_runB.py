# -*- coding: utf-8 -*-
"""E1(b): run B's cell as it is, 0.85 ps, 10-nm edges, law M and law G, both programs: growth rate of a small odd wave against the pump, one-slot gain, gain with the next gate as load (its own outer S gate as a capacitor behind 57.2 ohm um)."""
import time

from gtools import *

out, t0 = {}, time.time()
say = lambda *a: print(*a, "| %.0f s" % (time.time() - t0), flush=True)
SC = (0.0, 0.5, 0.8, 0.9, 1.0, 1.15, 1.3, 1.5, 1.75, 2.0)
for law in "GM":
    a = grow1([row_of(RUN_B, s) for s in SC], 3, nper=22, law=law)
    b = grow2([row_of(RUN_B, s) for s in SC], 4, nper=22, law=law)
    out["rate " + law] = dict(scale=SC, first_63=a, second_84=b)
    say("law %s, rate per ps against the pump (x 0.3512):" % law)
    for s, x, y in zip(SC, a, b):
        print("   x %.2f  first %+.4f (speed %.3f, lowest density %.2f)   second %+.4f (%.3f, %.2f)%s" % (s, x["rate"], x["u"], x["hmin"], y["rate"], y["u"], y["hmin"], "  lost" if x["dead"] or y["dead"] else ""), flush=True)
    for load in (0.0, 1.0):
        S = (0.0, 0.8, 0.9, 1.0, 1.15, 1.3, 1.5, 2.0)
        s1 = slot1([RUN_B], S, v=0.01 if not load else 0.002, m=3, load=load, law=law)[0]
        s2 = slot2([RUN_B], S, n=63, load=load, law=law)[0] if law == "G" or not load else None
        out["one slot %s load %g" % (law, load)] = dict(scale=S, first=s1, second=s2)
        say("law %s, one slot, load %g: scale, first best/worst (speed), second best/worst (speed)" % (law, load))
        for i, s in enumerate(S):
            print("   x %.2f  %.2f/%.2f (%.3f, h %.2f)   %s" % (s, s1[i]["gain"], s1[i]["worst"], s1[i]["speed"], s1[i]["hmin"], "%.2f/%.2f (%.3f)" % (s2[i]["gain"], s2[i]["worst"], s2[i]["speed"]) if s2 else ""), flush=True)
    dump(out, "e1b_runB.json")
