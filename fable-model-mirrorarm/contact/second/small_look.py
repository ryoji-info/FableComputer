# -*- coding: utf-8 -*-
"""Small clock: which states are still moving when they are read, and how far the gain read in the slot window lies from the one with the clock on all the time (from small_second.json)."""
import json, os
import numpy as np
S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "small_second.json"), encoding="utf-8")); rows = S["rows"]; C = lambda z: complex(z[0], z[1])
print("clock in the slot window, slot 5: change of the drain wave from the read end %.3f to %.3f" % tuple(S["read_ends"][:2])); x = []
for r in rows:
    if r["drive"] != "steady":
        z = [C(v) for v in r["Z"]]; x.append((abs(z[1] - z[0]) / abs(z[1]), r["contact"], r["bias_of_threshold"], r["level"], abs(z[0]), abs(z[1])))
for t in sorted(x, reverse=True)[:9]:
    print("  %.2f %%: %g ohm um, bias %.1f, level %+.2f, sizes %.6f and %.6f" % ((100 * t[0],) + t[1:]))
g = {(r["drive"] == "steady", r["contact"], r["bias_of_threshold"], r["level"]): r for r in rows}; dB = lambda s, R, f, l, j: 20 * np.log10(abs(C(g[s, R, f, l]["Z"][j])) / abs(C(g[s, R, 0, l]["Z"][j]))); x = []
for (s, R, f, l) in g:
    if s and f > 0:
        a = dB(True, R, f, l, 1); b = [dB(False, R, f, l, j) for j in (0, 1)]; x.append((max(abs(a - v) for v in b), R, f, l, a, b[0], b[1]))
print("drift gain in dB: clock on all the time, and in the slot window at %.3f and %.3f" % tuple(S["read_ends"][:2]))
for t in sorted(x, reverse=True)[:9]:
    print("  %.3f dB apart: %g ohm um, bias %.1f, level %+.2f: %.3f; %.3f and %.3f" % t)
