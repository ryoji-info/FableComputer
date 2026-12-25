# -*- coding: utf-8 -*-
"""Linear noise of the read at rest for the arms of the sets, in both bits, with the own linear program (lin3.py), against lane C's values; and the free odd wave of each bit.  Extra, processor only.  writes lin_arms.json"""
import json
import math
import os

import cell3 as M
import rows3 as R
from arms3 import DESIGN, load
from lin3 import Lin

out = []; ref = load(DESIGN); exp = dict(ref["expected_of_the_known_arms"]); a85 = [a for a in ref["arms"] if a["name"] == "A85"][0]; exp["A85-G-85"], exp["A40-G-40"] = a85["expected"], a85["expected_at_040"]
for name in ("M220-G-85", "MC2-G-85", "MC2-G-40", "A85-G-85", "A40-G-40"):
    s = R.BY[name]; c = s.arm.cell(); v = []
    for b in (0, 1):
        L = Lin(c, 4 * c.N, lev=s.arm.lv[b], gc=s.arm.gc, lc=s.arm.lc, kappa=0.45, tau=s.tau); m = Lin(c, c.N, lev=s.arm.lv[b], gc=s.arm.gc, lc=s.arm.lc, kappa=0.45, tau=s.tau).modes(3); v.append((L.rms(), [x for x in m if x[2] == "odd"][0]))
    e = exp[name]; r = math.sqrt((v[0][0] ** 2 + v[1][0] ** 2) / 2)
    out.append(dict(set=name, rms_1um=[v[0][0], v[1][0]], rms_two_bits=r, lane_C=[e["noise_read_1um_bit0"], e["noise_read_1um_bit1"], e["noise_read_1um"]], odd_wave=[dict(rate_per_ps=x[1][0], THz=x[1][1]) for x in v], spread_of_a_port_at_0_686um=math.sqrt(2) * r / math.sqrt(0.686)))
    print("%s: rms per quadrature, 1 um: bit 0 %.6f, bit 1 %.6f, both %.6f (lane C %.6f, %.6f, %.6f); free odd wave: %.3f per ps at %.3f THz, %.3f per ps at %.3f THz; spread of a port for 0.686 um %.5f" % (name, v[0][0], v[1][0], r, *out[-1]["lane_C"], v[0][1][0], v[0][1][1], v[1][1][0], v[1][1][1], out[-1]["spread_of_a_port_at_0_686um"]), flush=True)
json.dump(out, open(os.path.join(M.HERE, "lin_arms.json"), "w"), indent=1)
