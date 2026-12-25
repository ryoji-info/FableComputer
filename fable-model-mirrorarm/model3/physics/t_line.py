# -*- coding: utf-8 -*-
"""Test (physics check of round 3, second subagent): p4_line.py's network solver against the closed line formula of p2_line.py for the same strip (n arms, no space, no load, resistance 54 and 22 ohm per um, c = 0.271 fF per um).
Compared: phase of the arms' weights and their size along the read's axis, relative to the mean weight (p2_line.json).  usage: python t_line.py"""
import json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "p4_line.py"), encoding="utf-8").read().split("\nout = []\n")[0].replace("os.path.abspath(__file__)", "os.path.join(r'%s', 'p4_line.py')" % HERE)
g = {}
exec(compile(src, "p4_line_part", "exec"), g)
g["GAP"], g["YG"], g["NS"] = 1e-9, 0.0, 60
old = json.load(open(os.path.join(HERE, "p2_line.json")))
c = 0.186 / 0.686
w = 2 * math.pi * 1e12
worst = 0
for tap in ("middle", "end"):
    for n in (2, 3, 7):
        for r in (54.0, 22.0):
            Y = -1j * w * c * 1e-15 * 0.686
            v, _ = g["line"]((0,) * n, [Y, Y], 0.0, r, tap)
            m = v.mean()
            ph = np.degrees(np.angle(v / m))
            al = (v / m).real
            o = [q for q in old if abs(q["c"] - c) < 1e-9 and q["tap"] == tap and q["load_fF"] == 0.0 and q["n"] == n and q["r_ohm_per_um"] == r][0]
            # the two programs use opposite signs of the time factor: phases have opposite signs
            a = (-ph.max(), -ph.min(), al.min(), al.max())
            b = (*o["phase_deg"], *o["along"])
            worst = max(worst, abs(a[2] - b[2]), abs(a[3] - b[3]), abs(a[0] - b[0]) / 57.3, abs(a[1] - b[1]) / 57.3)
            print("%-6s n %d, %2.0f ohm/um: phases %.2f to %.2f deg (closed form %.2f to %.2f), along the axis %.4f to %.4f (%.4f to %.4f)" % (tap, n, r, a[0], a[1], b[0], b[1], a[2], a[3], b[2], b[3]))
print("largest difference %.4f (of the mean weight, or radian)" % worst)