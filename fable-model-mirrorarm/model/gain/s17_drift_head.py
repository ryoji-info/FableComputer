# -*- coding: utf-8 -*-
"""Second sitting: does the drift gain (Part VI) also live on the density that the ideal source end keeps?
Quarter cell of cell.py, no voltages, steady drift J from the source end to the drain end (current kept at the drain).  Two runs with a small wave of opposite sign; their difference is the wave.  Rate per carrier period of the slowest wave
(size of the difference over the cell, periods 8 to 14) and its frequency.
Source end: keeps m K (h - H) + chi u^2/2 with chi = 0 (the density: Parts V and VI) or chi = 1 (the whole head: a large reservoir at rest that loses nothing).  usage: s17_drift_head.py <m>"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cell import *
import json

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))


class HeadRun(Run):
    def __init__(self, geom, rows, *a, **k):
        super().__init__(geom, rows, *a, **k)
        self.chi = torch.tensor(np.array([r.get("chi", 0.0) for r in rows], float))

    def source(self, h, q, P, t):
        h0, P0, H0 = Run.source(self, h, q, P, t)
        a = h0
        for _ in range(4):
            h0 = a - 0.5 * self.chi * (q[0] / h0) ** 2 / self.K0
        return h0, P0, H0


if __name__ == "__main__":
    m = int(sys.argv[1])
    J = [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30]
    cases = [(st, ln, chi, R, j) for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)) for chi, R in ((0.0, 0.0), (1.0, 0.0), (0.0, 20.0), (1.0, 20.0), (0.0, 57.2), (1.0, 57.2)) for j in J]
    rows = [dict(stack=st, len=ln, form="P", src="both", J=j, chi=chi, R=R, seed=s) for s in (1e-5, -1e-5) for st, ln, chi, R, j in cases]
    c = HeadRun("quarter", rows, m)
    B = len(cases)
    logs, ph = [], []

    def hook(per, Z, umax):
        d = [0.5 * (y[:, :B] - y[:, B:]) for y in (c.h, c.q, c.P)]
        dx = torch.tensor(c.g.dx[:, :B])
        logs.append(torch.log(torch.sqrt((dx * (c.mK[:, :B] * d[0] ** 2 + (0.5 * (d[1][1:] + d[1][:-1])) ** 2)).sum(0))).numpy().copy())
        return False
    r = c.go(14, stop=hook)
    G = np.array(logs)
    rate = (G[-1] - G[-7]) / 6
    z = 0.5 * (r["Z"]["R"][1][:, :B] - r["Z"]["R"][1][:, B:])
    df = np.degrees(np.angle(z[-1] / z[-2])) / 360
    out = []
    for i in range(0, B, len(J)):
        st, ln, chi, R, _ = cases[i]
        print("%s source end keeps %s, %4.1f ohm um: rate per period (frequency in THz) %s" % (st, "the head   " if chi else "the density", R, "  ".join("J %.2f: %+.3f (%.2f)" % (J[k], rate[i + k], 1 + df[i + k]) for k in range(len(J)))))
        out.append(dict(stack=st, chi=chi, R=R, J=J, rate=[float(v) for v in rate[i:i + len(J)]], f=[float(1 + v) for v in df[i:i + len(J)]]))
    json.dump(out, open(os.path.join(HERE, "s17_drift_head_m%d.json" % m), "w"), indent=0)
