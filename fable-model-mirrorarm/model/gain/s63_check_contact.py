# -*- coding: utf-8 -*-
"""Second sitting: best rows of the searches with a passive open middle or a real side contact (s61_headsearch5.py, s64_contactsearch.py), checked with half.py (exact head relation; exchange.py):
grids 84, 126, 168 cells per half, normal and a quarter of the artificial smoothing; then with the exchange of electrons under the contact (ex = 1; for a held middle a strip of 50 nm with the same total resistance);
friction times 0.40 to 3 ps without and with the exchange; for side contacts the plan's momentum rule beside 'real'.    usage: s63_check_contact.py <out name> <search3 file> [only=<island>]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exchange import half
from half import TAU, rates

HERE = os.path.dirname(os.path.abspath(__file__))
name, fn, tic, out = sys.argv[1], sys.argv[2], time.time(), []
only = [a[5:] for a in sys.argv if a.startswith("only=")]
f = lambda r: ("chokes" if r.get("choked") else "fails") if r["dead"] else "%+.3f(%.2f)" % (r["rate"], r["urun"])
for b in json.load(open(os.path.join(HERE, fn)))["best"]:
    if only and b["island"] not in only:
        continue
    w = b["row"]
    held = w.get("hold") is not None
    ex0, ex1 = dict(ex=0.0), dict(ex=1.0, **(dict(exR=max(w["hold"], 28.6), lc=50.0) if held else {}))
    o = dict(file=fn, island=b["island"], generation=b["gen"], row=w, search=b["result"], runs={})
    out.append(o)
    l = w["lev"]
    print("%s generation %d: search %+.3f speed %.2f | stack %s, lengths %s nm, rest density Si %.2f gap %.2f So %.2f, %s | %s" % (b["island"], b["gen"], b["result"]["rate"], b["result"]["urun"], "/".join("%.1f" % v for v in w["stack"]), "/".join("%.0f" % v for v in w["len"]), 1 + l["T"] + l["Si"], 1 + l["T"], 1 + l["T"] + l["So"],
          " ".join("%s:%d %.3f@%.0f" % tuple(d[:4]) for d in w["dr"]), {k: (round(v, 3) if isinstance(v, float) else v) for k, v in w.items() if k in ("hold", "gc", "lc", "mom", "head", "ex")}), flush=True)
    for n in (84, 126, 168):
        for sm in (0.2, 0.05):
            r = rates([w], nper=18, last=4, n=n, sm=sm)[0]
            o["runs"]["n %d sm %.2f" % (n, sm)] = r
            print("   n %d sm %.2f: %s spread %.3f M2 %.2f lock %.0f" % (n, sm, f(r), r["spread"], r["M2"], r["lock"]), end=" |", flush=True)
        print(" %.0f s" % (time.time() - tic), flush=True)
    V = [("%s %.2f ps" % (nm, t), dict(e, tau=TAU * t / 0.85)) for nm, e in (("no exchange", ex0), ("exchange", ex1)) for t in (0.40, 0.85, 1.2, 1.5, 2.0, 3.0)]
    V += [("plan's momentum rule", dict(mom="plan"))] if not held else [("density kept", dict(head=(0.0, 0.0))), ("closed", dict(hold=None))]
    V += [("voltages x %.2f" % s, dict(ex0, dr=[(d[0], d[1], d[2] * s, d[3], d[4]) for d in w["dr"]])) for s in (0.0, 0.5, 0.8, 0.9, 1.05)]
    for sm in (0.2, 0.05):
        r = rates([dict(w, **v) for _, v in V], nper=22, last=5, n=84, sm=sm)
        for (k, _), x in zip(V, r):
            o["runs"]["84 cells sm %.2f %s" % (sm, k)] = x
        print("   84 cells, sm %.2f: %s | %.0f s" % (sm, "  ".join("%s %s" % (k, f(x)) for (k, _), x in zip(V, r)), time.time() - tic), flush=True)
    json.dump(out, open(os.path.join(HERE, "s63_%s.json" % name), "w"), indent=0)
