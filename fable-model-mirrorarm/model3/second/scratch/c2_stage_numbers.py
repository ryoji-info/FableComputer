# -*- coding: utf-8 -*-
"""The stage's random numbers in the stored loop rows: number, mean, standard deviation in units of the set's spread, largest; correlation with the noise of the read in the same slot.  Reads stored rows only.   -> logs\\c2_stage_numbers.md"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
import c2_state as S, c2_count as K

D = S.stored(); out = ["| set | s_stage | rows | numbers | mean, standard deviation, largest abs of the numbers, in units of s_stage x spread | correlation with the noise of the read of the same slot |", "|---|---|---|---|---|---|"]
for name, s in S.SETS.items():
    if not os.path.exists(os.path.join(S.OUT, "c2_choice_%s.json" % name)):
        continue
    t = S.frozen(name); NF = K.noise_free_v(D, name, t)
    for st in (0, 1):
        r = []; e = []; e2 = []
        for k, x in D.items():
            if k[0] == name and k[3] == st and k[5] == s["arms"][0] and not k[1].startswith(("plain", "replay")) and k[2]:
                B = [D[k[:5] + (a,)]["bits"] for a in s["arms"]]; nf = NF(k[1], B); r += list(x["stage_random"])
                if nf is not None:
                    e += list(np.array(x["stage_random"])[1:]); e2 += list((np.array(x["stage_v"]) - nf)[1:])
        if r:
            z = np.array(r) / t["spread"]; out.append("| %s | %d | %d | %d | %s | %s |" % (name, st, sum(1 for k in D if k[0] == name and k[3] == st and k[5] == s["arms"][0] and not k[1].startswith(("plain", "replay")) and k[2]), len(z), "all 0" if st == 0 and not z.any() else "%+.4f, %.4f, %.2f" % (z.mean(), z.std(), np.abs(z).max()), "%+.4f (%d slots)" % (np.corrcoef(e, e2)[0, 1], len(e)) if st and len(e) > 9 else "-"))
open(os.path.join(S.HERE, "logs", "c2_stage_numbers.md"), "w", encoding="utf-8").write("\n".join(out) + "\n"); print("\n".join(out))
