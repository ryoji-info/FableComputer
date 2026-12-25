# -*- coding: utf-8 -*-
"""Second sitting: why half.py and cell.py differ in closed cells with a steep even wave.  half.py with the smoothing of cell.py at the wall (no smoothing flux in the last cell), and both programs with a
larger viscosity, where the front is resolved by the grid.  usage: s2_wall.py"""
import os
import sys
import time

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import half
from onset import *

torch.set_num_threads(1)


class HalfW(half.Half):
    """the last smoothing flux at the wall x = L left out for h and q, as in cell.py"""

    def f(self, y, t, bud=None):
        sh, sq = self.smh, self.smq
        self.smh, self.smq = 0 * sh, 0 * sq
        o = super().f(y, t, bud)
        self.smh, self.smq = sh, sq
        n = self.n
        ph = self.mK * y[0] - self.D0
        for (k, c), (pot, end) in self.ch.items():
            E = 1.0 if t >= self.ramp else 0.5 * (1 - math.cos(math.pi * t / self.ramp))
            ph = ph - E * (math.sin(k * self.w0 * t) if c == "s" else math.cos(k * self.w0 * t)) * pot
        for w, j, par in ((ph, 0, 1.0), (self.mK * y[3], 3, -1.0)):
            e = np.concatenate([par * w[1::-1], w])
            g = np.concatenate([e[2:] - 2 * e[1:-1] + e[:-2], np.zeros((2, self.B))])
            o[j] -= sh * (g[2:] - 2 * g[1:-1] + g[:-2])
        for w, j, par in ((y[1], 1, -1.0), (y[4], 4, 1.0)):
            e = np.concatenate([par * w[2:0:-1], w])
            g = np.concatenate([e[2:] - 2 * e[1:-1] + e[:-2], np.zeros((2, self.B))])
            s = sq * (g[2:] - 2 * g[1:-1] + g[:-2])
            o[j][1:-1] -= s[1:-1]
            if j == 4:
                o[j][0] -= s[0]
        return o


cases = [((2, 2, 2), PART5, 0.04), ((2, 2, 2), PART5, 0.08), ((5, 5, 5), MAIN, 0.12)]
dr = lambda p: [("Si", 2, p, 0.0, "cw"), ("So", 2, -p, 0.0, "cw")]
for nu, tee in ((1.0, None), (4.0, None)):
    rows = [dict(stack=st, len=ln, form="P", nu0=NU0 * nu, dr=dr(p)) for st, ln, p in cases]
    for m in (3, 6):
        a = grow(rows, m, nper=14, last=3)
        b = half.Half(rows, m).run(14, 3)
        w = HalfW(rows, m).run(14, 3)
        print("viscosity x %.0f, m %d: cell.py %s | half.py %s | half.py, wall smoothing of cell.py %s" % (nu, m, " ".join("%+.4f" % q["rate"] for q in a), " ".join("%+.4f" % q["rate"] for q in b), " ".join("%+.4f" % q["rate"] for q in w)), flush=True)
