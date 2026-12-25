# -*- coding: utf-8 -*-
"""Second sitting: why do half.py and cell.py disagree on some rows with a middle that keeps the head?
The head relation  K h0 + u0^2/2 = K H  has two solutions h0 for a given current q0 as long as |q0| is below the largest current that a reservoir can deliver (there u0^2 = K h0: the flow is critical, it chokes), and none above.
half.py finds h0 by three repeated substitutions (as cell.py does), but uses for the odd wave the exact derivative  h1 = - u0 q1 / (K h0 - u0^2),  which is infinite at the critical point and has the opposite sign beyond it: there the
middle pushes the odd wave, which a passive reservoir cannot do.  cell.py's odd wave is the difference of two full states and has the derivative of the three substitutions, which stays finite.
This program records the largest M^2 = u0^2/(K h0) at the middle and the same in the whole cell, with half.py, and the rate with both programs.
usage: s47_choke.py <m> <file> [<file> ...]"""
import json
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import half
import mid
from s12_headcheck import HeadPair
from s20_verify import quarter

torch.set_num_threads(1)
mid.Pair = HeadPair


class Rec(half.Half):
    def f(self, y, t, bud=None):
        h, q = y[0], y[1]
        H0 = self.hsf0
        E = 1.0 if t >= self.ramp else 0.5 * (1 - np.cos(np.pi * t / self.ramp))
        for (k, c), (pot, end) in self.ch.items():
            H0 = H0 + E * (np.sin(k * self.w0 * t) if c == "s" else np.cos(k * self.w0 * t)) * end
        hn = h00 = H0 - self.zh * q[0]
        chi = np.where(q[0] > 0, self.ci, self.co)
        for _ in range(3):
            hn = h00 - 0.5 * chi * (q[0] / hn) ** 2 / self.K0
        if not hasattr(self, "Mm"):
            self.Mm, self.Mc, self.Er = (np.zeros(self.B) for _ in range(3))
        self.Mm = np.fmax(self.Mm, (q[0] / hn) ** 2 / (self.K0 * hn))
        H = h[:-1] * self.wl + h[1:] * self.wr
        KK = 0.5 * (self.K[1:] + self.K[:-1])
        self.Mc = np.fmax(self.Mc, ((q[1:-1] / H) ** 2 / (KK * H)).max(0))
        self.Er = np.fmax(self.Er, np.abs(hn + 0.5 * chi * (q[0] / hn) ** 2 / self.K0 - h00) / h00)     # what is left of the head relation after the three substitutions
        return super().f(y, t, bud)


if __name__ == "__main__":
    m, tic, out = int(sys.argv[1]), time.time(), []
    L = []
    for fn in sys.argv[2:]:
        for b in json.load(open(os.path.join(HERE, fn)))["best"]:
            L.append((fn.replace("search3_", "").replace(".json", "") + " " + b["island"], b["row"], b["result"]["rate"]))
    H = Rec([w for _, w, _ in L], m)
    a = H.run(14, 4)
    b = mid.grow_pair([quarter(w) for _, w, _ in L], m, nper=14, last=4)
    for i, (k, w, r) in enumerate(L):
        out.append(dict(name=k, row=w, search_rate=r, half=a[i], cell=b[i], M2_middle=float(H.Mm[i]), M2_cell=float(H.Mc[i]), head_error=float(H.Er[i])))
        print("%-46s search %+8.3f | half.py %s (speed %.2f) | cell.py %s (speed %.2f) | largest M^2 at the middle %.2f, in the cell %.2f, head relation missed by %.1e" % (
            k, r, "  fails " if a[i]["dead"] else "%+8.3f" % a[i]["rate"], a[i]["urun"], "  fails " if b[i]["dead"] else "%+8.3f" % b[i]["rate"], b[i]["urun"], H.Mm[i], H.Mc[i], H.Er[i]), flush=True)
    json.dump(out, open(os.path.join(HERE, "s47_choke_m%d_%s.json" % (m, sys.argv[2].replace(".json", ""))), "w"), indent=0)
    print("%.0f s" % (time.time() - tic))
