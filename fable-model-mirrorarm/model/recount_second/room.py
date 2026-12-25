# -*- coding: utf-8 -*-
"""Extra to step 5: how many wrong outputs would be expected in the 1,024 test slots at the thermal noise if the noise under the clock were larger by some per cent?  Normal distribution, the noise-free levels and
the thresholds of the tuning rows, the spread measured in the test rows; mean shift by the noise taken from the test rows (as in noise.py, part 4)."""
import json, math, os
import numpy as np
import rowsio as IO
import reader as R
H = os.path.dirname(os.path.abspath(__file__)); ROWS = IO.load_all(); m = {s["name"]: s for s in json.load(open(os.path.join(H, "recount_second.json"), encoding="utf-8"))["sets"]}; Q = lambda x: 0.5 * math.erfc(x / math.sqrt(2)); out = {}
for s in ("QB0", "QB0p", "M50", "M220", "MC1", "MC2"):
    c = m[s]["chosen_clock"]; j = IO.ENDS.index(next(x for x in m[s]["clocks"] if x["clock"] == c)["read_end"]); g = lambda what, sc, arm: np.array([IO.arm_output(r)[:, j] for r in sorted((r for r in ROWS if (r["set"], r["what"], r["scale"], r["clock"], r["arm"]) == (s, what, sc, c, arm)), key=lambda r: r["pair"])])
    FA, FB = g("tune", 0, "A")[0], g("tune", 0, "B")[0]; ax = R.axes(FA, FB); free = R.values(FA, FB, ax); v = R.values(g("test", 1, "A"), g("test", 1, "B"), ax); line = []
    for more in (0, 6, 10, 15, 25):
        e = {}
        for n in R.OUT:
            d = v[n] - free[n]; mu = d.mean(0); sd = math.sqrt(np.mean((d - mu) ** 2)) * (1 + more / 100); th = ax[n][1]; p = 0.0
            for k in range(16):
                x = free[n][k] + d.mean()                                       # one common shift, as measured
                if n == "SUM":
                    one = Q((th - x) / sd) + Q((th + x) / sd)                  # |v| above the threshold
                else:
                    one = Q((th - x) / sd)
                p += (1 - one) if R.TRUTH[n][k] else one
            e[n] = 64 * p
        tot = sum(e.values()); out["%s +%d" % (s, more)] = e; line.append("+%d %%: %s (none at all: %.0f %%)" % (more, " / ".join("%.2g" % e[n] for n in R.OUT), 100 * math.exp(-tot)))
    print("%-5s expected wrong SUM / CARRY / OR in 1,024 slots with a spread larger by  %s" % (s, ";  ".join(line)))
json.dump(out, open(os.path.join(H, "room.json"), "w"), indent=1)
