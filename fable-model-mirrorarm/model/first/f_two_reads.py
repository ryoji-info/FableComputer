# -*- coding: utf-8 -*-
"""F and counts of the test rows (scale 1) with both reads: part A (Z) and Part VI's y (Y); for each read the whole procedure: axes, thresholds and read end from its own tuning rows, at the chosen clock."""
import json, os
import rows2 as R

ch = json.load(open(os.path.join(R.HERE, "choice2.json"), encoding="utf-8"))["sets"]
print("| set | clock | read end, part A / Part VI | F of the test rows, part A | F, Part VI's read | wrong, part A | wrong, Part VI's read |\n|---|---|---|---|---|---|---|")
for c in ch:
    s = R.BY[c["name"]]; clk = c["chosen_clock"]; T, N = R.results("tune", s.name), R.results("test", s.name); out = []
    for k in ("Z", "Y"):
        sw = lambda D: {t: dict(v, Z=v[k]) for t, v in D.items()}; b = R.one_clock(s, clk, sw(T)); x = R.count(dict(c, clocks=[b]), sw(N), "n", 1.0, 64, b=b, nf=sw(T)); out.append((b["read_end"], x))
    print("| %s | %.3f | %.3f / %.3f | %s | %s | %s | %s |" % (s.name, clk, out[0][0], out[1][0], *[R.t3(o[1]["F"]) for o in out], *[R.t3(o[1]["wrong"], "%d") for o in out]))
