# -*- coding: utf-8 -*-
"""Not in the plan, no run: how much noise the stage of 2.3 may add.  From the stored reads v of the loop rows (their own noise is in them) and the frozen thresholds: a stage that adds a normal number of s times the set's spread decides
a wrong level with the chance  P = 1 - [Phi((c_up - v)/(s spread)) - Phi((c_low - v)/(s spread))],  c_low, c_up the thresholds on both sides of the true level.  The mean of P over the stored slots times 1,000 is the expected number of
wrong decisions in 1,000 slots as long as every decision before was right (after a wrong one the register holds another bit, but the next decision is as easy or as hard as before).  The values s = 0 and 1 were run; all others are inferred.
   -> logs\\c2_stage_noise.md
Subagent of part 2 that took the folder over at 17:46 (Claude Opus 5.6)."""
import json
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from scipy.special import ndtr
import c2_state as S

D = S.stored(); SS = (1, 2, 3, 4, 5, 6, 8, 10, 12); out = ["| set | noise scale | slots | " + " | ".join("s = %d" % s for s in SS) + " | largest s with less than 1 wrong decision expected in 1,000 slots | in 1,000,000 slots |", "|---" * (len(SS) + 5) + "|"]
for name in S.SETS:
    if not os.path.exists(os.path.join(S.OUT, "c2_choice_%s.json" % name)):
        continue
    t = S.frozen(name); c = np.r_[-np.inf, t["thresholds"], np.inf]
    for sc in (1, 2):
        v = []; lev = []
        for k, r in D.items():
            if k[0] == name and k[1] in ("toggle", "hold", "hold_96", "words") and k[2] == sc and k[5] == S.SETS[name]["arms"][0] and not r["lost"]:
                held = np.sum([D[k[:5] + (a,)]["bits"] for a in S.SETS[name]["arms"]], 0); v += r["stage_v"][1:]; lev += list(held[1:])
        if not v:
            continue
        v, lev = np.array(v), np.array(lev, int); P = lambda s: float(np.mean(1 - (ndtr((c[lev + 1] - v) / (s * t["spread"])) - ndtr((c[lev] - v) / (s * t["spread"])))))

        def largest(p):
            a, b = 0.01, 60.0
            for _ in range(60):
                m = 0.5 * (a + b); a, b = (m, b) if P(m) < p else (a, m)
            return a
        out.append("| %s | %d | %d | %s | %.1f | %.1f |" % (name, sc, len(v), " | ".join("%.2g" % (1000 * P(s)) if P(s) > 1e-12 else "< 1e-9" for s in SS), largest(1e-3), largest(1e-6)))
open(os.path.join(S.HERE, "logs", "c2_stage_noise.md"), "w", encoding="utf-8").write("\n".join(out) + "\n"); print("\n".join(out))
