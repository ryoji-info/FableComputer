# -*- coding: utf-8 -*-
"""lost rows per set, clock and noise, counted again from the stored arrays (lane C)"""
import json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
T = {}
for stem, inp in (("nr_M", "nr_M_in"), ("nr_M2", "nr_M2_in"), ("nr_C", "nr_C_in"), ("nr_C2", "nr_C2_in"), ("nr_Q", "nr_Q2_in"), ("nr_Q3", "nr_Q3_in"), ("nr_FC", "nr_FC_in"), ("nr_FM", "nr_FM_in"), ("nr_3", "nr_3_in")):
    if not os.path.exists(os.path.join(H, stem + ".npz")):
        continue
    P = np.load(os.path.join(H, stem + ".npz"))
    for x in json.load(open(os.path.join(H, inp + ".json"), encoding="utf-8-sig")):
        dead, hm, um = np.isfinite(P[x["name"] + "_dead"]), P[x["name"] + "_hmin"], P[x["name"] + "_umax"]
        per = 2 * (1 + x["pairs"] * len(x["scales"]))
        assert len(dead) == per * len(x["clocks"]), (stem, len(dead), per)
        for c, A in enumerate(x["clocks"]):
            s = slice(c * per, (c + 1) * per)
            assert not dead[s][:2].any()
            for i, sc in enumerate(x["scales"]):
                k = slice(2 + 2 * i * x["pairs"], 2 + 2 * (i + 1) * x["pairs"])
                print("%-6s %-5s %.3f noise %g: lost %2d of %2d, lowest density without noise %.3f, speed without noise %.4f" % (stem, x["name"], A, sc, dead[s][k].sum(), dead[s][k].size, hm[s][:2].min(), um[s][:2].max()))
