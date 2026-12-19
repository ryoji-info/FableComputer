# -*- coding: utf-8 -*-
"""VA: compact summary of one or more *_tab.json files (aggregated over the circuits of a kind and depth / noise).
usage: va_sum.py tab1.json [tab2.json ...]"""
import sys, json
from collections import defaultdict
OUTS = dict(HA=[("CARRY", ["AND", "c2", "c3"]), ("SUM", ["XOR", "s3", "s4"]), ("other", ["OR", "a", "b", "T", "F", "F2"])],
            PG=[("G", ["G", "f2", "f3"]), ("other", ["a", "b", "P"])],
            ACC=[("latch", ["L"]), ("XOR/next", ["XOR", "x3"]), ("other", ["AND", "OR", "b", "T", "F", "F2"])],
            LATCH=[("latch", ["L"])], ref=[("ref", ["s", "c1", "c2", "c3", "c4"])])
grp = defaultdict(list)
for f in sys.argv[1:]:
    for lab, o in json.load(open(f)).items():
        kind = o["kind"]
        key = (kind, "%.6f" % o["p"], "%.5f" % o["noise"], lab.split("_s")[0] if o["noise"] else lab)
        grp[key].append(o)
for key, L in sorted(grp.items()):
    kind = key[0]
    nrow = len(L); ns = L[0]["cells"][next(iter(L[0]["cells"]))]["n"]
    s = "%s p %s noise %s [%s] rows %d (%d slots)" % (kind, key[1], key[2], key[3], nrow, nrow * ns)
    for nm, cells in OUTS[kind]:
        parts = []
        for c in cells:
            w = sum(o["cells"][c]["wrong"] for o in L if c in o["cells"])
            mc = min(o["cells"][c]["min_correct_u"] for o in L if c in o["cells"] and o["cells"][c]["min_correct_u"] is not None)
            parts.append("%s %d (min %+.2f)" % (c, w, mc))
        s += "\n   %-8s %s" % (nm, " | ".join(parts))
    if kind == "ACC":
        s += "\n   wrong updates (from actual reads) %s" % [o["cells"]["L"]["wrong_updates"] for o in L]
    if kind in ("ACC", "LATCH"):
        s += "\n   latch held (slots read right before first wrong read) %s" % [o["cells"]["L"]["held_slots"] for o in L]
    um = max(L, key=lambda o: o["umax"])
    s += "\n   largest |u| %.4f (margin %.4f, %.1f %%) in %s cell %s lev %d slot %s; bad rows %d; per row: %s" % (
        um["umax"], um["margin"], um["margin_pct"], um["label"], um["where"]["cell"], um["where"]["level"], um["where"]["slot"],
        sum(o["bad"] for o in L), " ".join("%.4f" % o["umax"] for o in L))
    for o in L:
        for w in o["wrong_list"]:
            s += "\n   WRONG %s %s" % (o["label"], json.dumps(w))
    print(s)
