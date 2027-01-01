# -*- coding: utf-8 -*-
"""p4_text8.py (lane physics, Part VIII): two small sums for P4.
 1. a clock that stays on against bursts: power per slot (the burst's window squared is 10.4 of 14.49 ps)
 2. how fast a sign has to turn if one read takes N slots, and which published modulators reach it
 3. slow part that follows the bursts: the even part of the density at the strips (common to both strips) with and without a burst, from the kinetic runs k1
written: p4_text8.json ; printed: p4_text8.out"""
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f)))
out = {}
print("1. a clock that stays on takes %.2f times the clock power of Part VII's bursts at the same slot (14.49 / 10.4)" % (14.49 / 10.4))
out["stays_on_over_bursts"] = 14.49 / 10.4
R = J("p3_reader8.json")
out["rate"] = []
for t in ("0.85", "0.40"):
    for K, M in ((4, 1), (16, 1), (16, 4)):
        r = [q for q in R["wanted"] if q["reader"] == "A" and q["friction_ps"] == t and q["K"] == K and q["taps"] == M][0]
        g = 1 / r["read_time_ns"]
        out["rate"].append(dict(friction_ps=t, K=K, taps=M, slots=r["slots"], GBd=g))
        print("2. %s ps, K %d with %d tap(s): one read takes %d slots = %.2f ns: a new sign or burst at %.2f GBd ; published: 1.2 Gbit/s on 0.86 THz (31), tens of Gbit/s on 1.02 THz (32), 20 Gbit/s on 0.29 THz (5)" % (t, K, M, r["slots"], r["read_time_ns"], g))
F = J("p3_field8.json")
one = F["test_one_arm"]["mV_per_unit"]
cs = F["arm_source_fF"]
out["slow_part"] = []
for t, t2 in (("0.85", "85"), ("0.40", "40")):
    f = os.path.join(HERE, "cl_k1_%s.json" % t2)
    if not os.path.exists(f):
        print("3.", t, "k1 not run yet")
        continue
    d = json.load(open(f))
    ix = {(r["seq"], r["lam"], r["tc"]): i for i, r in enumerate(d["rows"])}
    S0 = np.array(d["S0"])[..., 0]
    for tc in (2.5, 5.0):
        on = [S0[ix["on on on", l, tc], 0] for l in (0.0, 1.0)]
        off = [S0[ix["off on on", l, tc], 0] for l in (0.0, 1.0)]
        dn = [a - b for a, b in zip(on, off)]
        # a cell with its burst on shifts both strips by the mean over the row's arms ; P and N have the same even part
        per_cell = (dn[0] + dn[1]) * one / 32                                    # mV per cell with weight +-1 in a row of 16 without load
        out["slow_part"].append(dict(friction_ps=t, cooling_ps=tc, even_density_L=dn[0], even_density_H=dn[1], mV_per_cell_row_of_16_no_load=per_cell, mV_all_16_on=16 * per_cell))
        print("3. %s ps, cooling %.1f ps: a burst changes the mean density at both ends by %+.4f (L) and %+.4f (H): a row of 16 without load moves both strips by %+.3f mV per cell with a burst, %+.2f mV with all 16 on (common to both strips, 0 Hz)" % (t, tc, dn[0], dn[1], per_cell, 16 * per_cell))
json.dump(out, open(os.path.join(HERE, "p4_text8.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
