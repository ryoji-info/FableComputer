# -*- coding: utf-8 -*-
"""Is the choice of the read end by 8 tuning pairs more than chance?  Smaller F of SUM and CARRY at the read ends 38.864 and 42.864: tuning rows (128 slots) and test rows (1,024 slots, noise x 1)."""
import json, os
from second_reading import everything, group, freeze, count, smaller, READ_ENDS, HERE
D = everything("rows"); D.update(everything("b_rows")); ME = json.load(open(os.path.join(HERE, "recount_second.json"), encoding="utf-8")); d = []; n = 0
for S in ME["sets"] + ME["B1"]:
    if S["name"] == "A85-G-40": continue
    for C in S["clocks"]:
        if C["read_end"] is None: continue
        c = C["clock"]; free = group(D, S["name"], "tune", 0, c)[0]; noisy = group(D, S["name"], "tune", 1, c); v = [smaller(count(freeze(*free, e), noisy, e)) for e in (0, 1)]; T = (S["name"], "test", 1.0, c, 0, "A") in D; w = [smaller(count(freeze(*free, e), group(D, S["name"], "test", 1, c), e)) for e in (0, 1)] if T else None; d.append(v[1] / v[0] - 1); n += 1
        print("%-10s %.3f  tuning: F %.2f at 38.864, %.2f at 42.864 (%+.0f %%), chosen %.3f%s" % (S["name"], c, *v, 100 * d[-1], C["read_end"], "" if not T else "; test rows: %.2f, %.2f (%+.1f %%)%s" % (*w, 100 * (w[1] / w[0] - 1), "" if (w[1] > w[0]) == (C["read_end"] > 40) else "  the other one is larger there")))
print("%d clocks; rms of the difference %.1f %%; chance error of one F from 128 slots 6.2 %%, of a ratio of two independent ones 8.8 %%" % (n, 100 * (sum(x * x for x in d) / n) ** 0.5))
