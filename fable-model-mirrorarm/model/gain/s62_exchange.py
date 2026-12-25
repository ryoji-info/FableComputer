# -*- coding: utf-8 -*-
"""Second sitting: what the exchange of electrons under a side contact costs the wave (exchange.py).
Part 1: decay of the free odd wave (no pump) of the plan's cells with contacts of R ohm um in total (both halves) over 50 or 220 nm: the plan's contact, and with the exchange.  By hand (short contact): extra rate per ps = 4.043 x 0.0920 x 169.75/R / (2 L), L = half length in units.
Part 2: the plan's pumped cells (2-THz pump) with c220 and c50 and the exchange.     usage: s62_exchange.py <n cells per half>"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exchange import half
from half import CEIL, F0, LU, MAIN, PART5, ZU, pump, rates

n, t0, out = int(sys.argv[1]), time.time(), []
CON = [("none", None, 50.0), ("c50", ZU / 0.1650, 50.0), ("c220", ZU / 0.7258, 220.0), ("400/50", 400.0, 50.0), ("234/50", 234.0, 50.0), ("150/50", 150.0, 50.0), ("100/50", 100.0, 50.0), ("57.2/50", 57.2, 50.0)]
rows, tag = [], []
for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)):
    for nm, R, lc in CON:
        for ex in (0.0, 1.0):
            if R is None and ex:
                continue
            rows.append(dict(stack=st, len=ln, form="P", dr=[], ex=ex, **({} if R is None else dict(gc=ZU / R, lc=lc, mom="real"))))
            tag.append((st, nm, R, lc, ex))
r = rates(rows, nper=16, last=4, n=n)
for (st, nm, R, lc, ex), x in zip(tag, r):
    L = sum(MAIN if st[0] == 5 else PART5) / LU
    hand = 0.0 if R is None or not ex else (1 / F0) * CEIL ** 2 / 2 * ZU / R / (2 * L)
    out.append(dict(part=1, stack=st, contact=nm, R=R, lc=lc, ex=ex, rate=x["rate"], spread=x["spread"], hand_extra=hand))
    print("%s contact %-8s exchange %d: rate %+.3f per ps (spread %.1e)%s" % ("/".join(map(str, st)), nm, ex, x["rate"], x["spread"], "   hand: exchange costs %.3f" % hand if hand else ""), flush=True)
rows, tag = [], []
for st, ln, P in (((5, 5, 5), MAIN, (0.02, 0.04, 0.08, 0.12, 0.16, 0.20)), ((2, 2, 2), PART5, (0.02, 0.05, 0.10, 0.15, 0.20, 0.25))):
    for nm, gc, lc in (("c50", 0.1650, 50.0), ("c220", 0.7258, 220.0)):
        for ex in (0.0, 1.0):
            for p in P:
                rows.append(dict(stack=st, len=ln, form="P", dr=pump(p), ex=ex, gc=gc, lc=lc, mom="real"))
                tag.append((st, nm, ex, p))
r = rates(rows, nper=16, last=4, n=n)
for (st, nm, ex, p), x in zip(tag, r):
    out.append(dict(part=2, stack=st, contact=nm, ex=ex, p=p, rate=x["rate"], speed=x["urun"]))
for i in range(0, len(tag), 6):
    print("%s %-4s exchange %d, pump: %s" % ("/".join(map(str, tag[i][0])), tag[i][1], tag[i][2], "  ".join("p %.2f %+.3f(%.2f)" % (tag[j][3], r[j]["rate"], r[j]["urun"]) for j in range(i, i + 6))), flush=True)
json.dump(out, open(os.path.join(half.HERE if hasattr(half, "HERE") else os.path.dirname(os.path.abspath(__file__)), "s62_exchange_n%d.json" % n), "w"), indent=0)
print("%.0f s" % (time.time() - t0))
