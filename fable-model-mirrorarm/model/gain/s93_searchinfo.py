# -*- coding: utf-8 -*-
"""Prints which friction times and kinds of cells the stored searches covered (reads only)."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TAU = 3.4359
for fn in ("search_try.json", "search_d2.json", "search_d3b.json", "search3_t0.json", "search3_p2_085_gen25.json", "search3_p1_085.json"):
    d = json.load(open(os.path.join(HERE, fn)))
    b = d["best"] if isinstance(d, dict) and "best" in d else d
    it = b.items() if isinstance(b, dict) else [(x.get("island", i), x) for i, x in enumerate(b)]
    print(fn, {k: v for k, v in d.items() if not isinstance(v, (list, dict))} if isinstance(d, dict) else "")
    for k, v in it:
        r, w = v.get("result", {}), v.get("row", {})
        print("    %s: rate %s speed %s tau %.2f ps gc %s" % (k, r.get("rate"), r.get("urun"), 0.85 * w.get("tau", TAU) / TAU, w.get("gc")))
