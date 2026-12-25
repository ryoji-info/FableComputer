# -*- coding: utf-8 -*-
"""In which bit did the rows fail?  All failed rows of the second version (test rows, other clocks, checks).  Processor."""
import collections, json, os
import cellmodel as M, rows2 as R

print("| rows | failed | while bit 0 was held | bit 1 | before slot 0 (bit of slot 0 is held) |\n|---|---|---|---|---|")
for k in ("tune", "test", "half", "more", "step", "same", "own", "fine"):
    for s in R.SETS:
        D = R.results(k, s.name); c = collections.Counter(); tot = 0
        for t, v in D.items():
            if v["dead"]:
                a = v["dead_t"]; q = (v["row"]["clock"], v["row"]["noise_scale"]); n = int((a - M.TSET) // M.SLOT); b = v["row"]["bits"][max(n, 0)]; c[q, "before" if n < 0 else b] += 1; c[q, "all"] += 1
        for q in sorted({x[0] for x in c}):
            print("| %s %s, clock %.3f, scale %g | %d | %d | %d | %d |" % (k, s.name, *q, c[q, "all"], c[q, 0], c[q, 1], c[q, "before"]))
