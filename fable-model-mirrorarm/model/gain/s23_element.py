# -*- coding: utf-8 -*-
"""Second sitting, D4: what an electrical element at the ends of a passive cell would have to do at 1 THz.  Linear, from the program's own rates (rate_matrix of cell.py).
A conductance -G (per width, negative = it feeds the wave) is put on the last grid cell at both ends of the mirrored cell (and at the drain end of the quarter cell with an ideal source end): current G x potential into the sheet, in phase with it.
G0: the G at which the 1-THz wave neither grows nor decays.  1/G0 in ohm um, G0 in mS/um.  A stage that senses the voltage at the end of one cell and drives the end of the next with the current g_m x voltage has the voltage gain g_m / G0 in
the steady state (inferred: the second cell's end behaves like the resistance 1/G0 at resonance).
usage: s23_element.py <m>"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cell
from cell import *

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(1)


class RunG(Run):
    def __init__(self, geom, rows, *a, **k):
        super().__init__(geom, rows, *a, **k)
        G = np.array([r.get("Gend", 0.0) for r in rows], float)
        if G.any():
            g = np.zeros((self.n, self.B)) if self.Gc is None else self.Gc.numpy().copy()
            g[-1] -= G / self.g.dx[-1]
            if geom == "mirror":
                g[0] -= G / self.g.dx[0]
            self.Gc = torch.tensor(g)


cell.Run = RunG
m = int(sys.argv[1])
out = []
for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)):
    for tps in (0.85, 0.40):
        for con, ck in (("none", {}), ("c220", dict(gc=0.7258, lc=220.0))):
            row = dict(stack=st, len=ln, tau=TAU * tps / 0.85, **ck)

            def wave(G):
                w = cell.free_waves("mirror", dict(row, Gend=G), m, top=1.6)
                w = [x for x in w if x["parity"] == "-" and 0.6 < x["f"] < 1.4]
                return min(w, key=lambda x: abs(x["f"] - 1)) if w else None
            a, b = 0.0, 1.0
            w0 = wave(0.0)
            for _ in range(9):
                c = 0.5 * (a + b)
                w = wave(c)
                if w is None or w["decay"] < 0:
                    b = c
                else:
                    a = c
            G0 = 0.5 * (a + b)
            w = wave(G0)
            K = K_of(1.0, stack_g(st)[0])
            est = w0["decay"] * sum(ln) / LU / K
            out.append(dict(stack=st, tau_ps=tps, contact=con, decay=w0["decay"], f=w0["f"], G0=G0, ohm_um=ZU / G0, mS_per_um=1e3 * G0 / ZU, f_there=w["f"], estimate=float(est)))
            print("%s %.2f ps contact %-4s: odd wave %.3f THz, decay %.3f per unit; needed -G at each end %.3f = 1/(%.0f ohm um) = %.2f mS/um (wave then at %.3f THz); hand estimate decay x L/K = %.3f" % (st, tps, con, w0["f"], w0["decay"], G0, ZU / G0, 1e3 * G0 / ZU, w["f"], est), flush=True)
json.dump(out, open(os.path.join(HERE, "s23_element_m%d.json" % m), "w"), indent=0)
