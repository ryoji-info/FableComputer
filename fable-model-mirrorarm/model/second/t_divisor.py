# -*- coding: utf-8 -*-
"""How far is the divisor of part A's read, K + nu^ s, from the exact one, K + nu^ s/h_s, at the closed ends of each arm and bit?  And the factor c of the clock's own swing.  No run.
Writes logs\\t_divisor.md"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cell2 as M, cell2b as B, kwide as KW
DES = json.load(open(os.path.join(HERE, "designs_C.json"))); S = B.NUS
P = ["| arm, bit | rest density at the closed ends | K there | exact divisor over the plan's: size, angle (deg) | c = (nu^ s/h_s)/(K + nu^ s/h_s), size |", "|---|---|---|---|---|"]
st = [("M0 (M50, M220) bit %d" % b, M.MAIN, dict(Si=v)) for b, v in ((0, -0.2), (1, 0.4))] + [("%s bit %d" % (d["name"], b), tuple(d["lengths"]), {g: v[b] for g, v in d["bit"].items()}) for d in DES for b in (0, 1)]
for name, lens, lev in st:
    g = M.mirror(480, lens); KW.widen(g, [lev]); hs, K = g.rest(lev); h, k = float(hs[-1]), float(K[-1]); q = (k + S / h) / (k + S); c = (S / h) / (k + S / h)
    P.append("| %s | %.2f | %.6f | %.4f, %+.2f | %.4f %+.4f i, %.4f |" % (name, h, k, abs(q), np.degrees(np.angle(q)), c.real, c.imag, abs(c)))
t = "\n".join(P); print("nu^ s =", S); print(t); open(os.path.join(HERE, "logs", "t_divisor.md"), "w", encoding="utf-8").write(t + "\n")
