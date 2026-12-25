# -*- coding: utf-8 -*-
"""E1(a): Part V's pumped cell (stack 2/2/2, 109.967 / 68.936 / 109.967 nm per half, 2 THz on Si +p and So -p, form P, 0.85 ps) with the middle held through 0, 20 and 57.2 ohm um (one contact for both halves), law G, 10-nm edges, both programs:
rate of the odd wave per ps against the pump, onset (rate 0), largest fluid speed there.  R = 0 in the middle is Part V's ideal source end (the two halves do not know of each other)."""
import time

from gtools import *

t0, out = time.time(), {}
law = sys.argv[1] if len(sys.argv) > 1 else "G"
P = (0.10, 0.14, 0.18, 0.22, 0.26, 0.30, 0.34, 0.38, 0.42, 0.46, 0.50) if law == "G" else (0.10, 0.13, 0.14, 0.15, 0.16, 0.20)
first = lambda p, R: dict(stack=(2, 2, 2), len=PART5, form="P", src="both", Rm=R, dr=[("S1", 2, p, 0.0, "cw"), ("S2", 2, -p, 0.0, "cw")])
second = lambda p, R: dict(stack=(2, 2, 2), len=PART5, form="P", hold=R, dr=N.pump(p))
for R in (0.0, 20.0, 57.2):
    a = grow_pair1([first(p, R) for p in P], 3, nper=20, law=law)
    b = grow2([second(p, R) for p in P], 3, nper=20, law=law)
    ra, rb = [r["rate"] for r in a], [r["rate"] for r in b]
    za, zb = zero(P, ra), zero(P, rb)
    out["R %g" % R] = dict(R=R, pump=P, first=a, second=b, onset_first=za, onset_second=zb, speed_first=None if za is None else float(np.interp(za, P, [r["u"] for r in a])), speed_second=None if zb is None else float(np.interp(zb, P, [r["u"] for r in b])))
    print("law %s, middle held through %g ohm um | %.0f s" % (law, R, time.time() - t0))
    for p, x, y in zip(P, a, b):
        print("   pump %.2f  first %+.4f (speed %.3f, whole run %.3f, lowest density %.2f)  second %+.4f (%.3f, %.3f, %.2f)%s" % (p, x["rate"], x["u"], x["urun"], x["hminrun"], y["rate"], y["u"], y["urun"], y["hminrun"], " lost" if x["dead"] or y["dead"] else ""))
    print("   onset: first %s (speed %s), second %s (speed %s)" % (za, out["R %g" % R]["speed_first"], zb, out["R %g" % R]["speed_second"]), flush=True)
    dump(out, "e1a_part5_%s.json" % law)
