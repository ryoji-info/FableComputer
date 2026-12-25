# -*- coding: utf-8 -*-
"""R3, addition: the free wave of the level +0.40 at 65 ohm um followed in small steps of the drift (0.005), because r3_drift.py lost it at J = 0.34 with steps of 0.02 (reference subagent, second part, 23 December 2026).
Also, as a check of the method, the same state at 57.2 ohm um, for which this morning's program found no threshold, and level 0 at 65.  Light; stops itself after 70 s.  Writes r3_threshold65.json."""
import json
import os
import sys
import time

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lin_cell as LC

VF = LC.VF / LC.SU
r = json.load(open(os.path.join(HERE, "r3_drift.json")))["rows"]
out = []
for s, R in ((0.40, 65.0), (0.0, 65.0), (0.40, 57.2)):
    e = [x for x in r if x["R"] == R and x["level"] == s][0]
    J, z = 0.123, complex(e["rate"], e["THz"] * LC.W0)
    path, note = [(J, z.real, z.imag / LC.W0)], ""
    while J < 0.98 * VF - 1e-9 and time.time() - T0 < 70:
        J1 = min(J + 0.005, 0.98 * VF)
        z1 = LC.Cell(s, J1, 14).mode(R / LC.ZU, z)
        if abs(z1 - z) > 0.12:
            note = "jump at J = %.3f" % J1
            break
        if z1.real >= 0:
            note = "threshold between %.3f and %.3f" % (J, J1)
            path.append((J1, z1.real, z1.imag / LC.W0))
            break
        J, z = J1, z1
        path.append((J, z.real, z.imag / LC.W0))
    out.append(dict(level=s, R=R, path=path, note=note))
    print("level %+.2f R %g: %d steps up to J = %.4f (%.2f of the Fermi velocity): rate %.3f, %.3f THz %s | on the way: %s" % (
        s, R, len(path), path[-1][0], path[-1][0] / VF, path[-1][1], path[-1][2], note, "  ".join("J %.3f: %.3f at %.2f THz" % p for p in path[::12])), flush=True)
json.dump(out, open(os.path.join(HERE, "r3_threshold65.json"), "w"), indent=1)
print("%.0f s" % (time.time() - T0))
