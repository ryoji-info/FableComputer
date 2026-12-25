# -*- coding: utf-8 -*-
"""Second sitting: half.py and cell.py's pair of halves with the head relation at the held middle solved to the end.
Before: three repeated substitutions in both programs (enough up to M^2 = 0.4 at the middle, see s47_choke.py), and in half.py the exact derivative, which has a pole at M^2 = 1.
Now: h0 is the larger root of  h0 + chi q0^2/(2 K h0^2) = H  (Newton's method from above, 8 steps).  A middle with M^2 = chi q0^2/(K h0^3) above 0.8 counts as choked and the row as failed:
at M^2 = 0.8 the head is within 0.5 percent of the smallest one that can deliver the current at all.
Import this module BEFORE anything that imports half: it puts the changed half.py into sys.modules under the name 'half' (half.py itself is not changed)."""
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
src = open(os.path.join(HERE, "half.py"), encoding="utf-8").read()
for a, b in (("""            for _ in range(3):
                hn = h00 - 0.5 * chi * (q[0] / hn) ** 2 / self.K0
""", """            b_ = 0.5 * chi * q[0] ** 2 / self.K0
            hl = np.cbrt(2 * b_ / 0.8)
            hn = np.maximum(h00, hl)
            for _ in range(8):
                hn = np.maximum(hn - (hn + b_ / hn ** 2 - h00) / (1 - 2 * b_ / hn ** 3), hl)
            self.choked = self.choked | (self.has & (b_ > 0) & (hn <= hl * 1.00001))
            self.M2 = np.fmax(self.M2, np.where(self.has, 2 * b_ / hn ** 3, 0.0))
"""),
             ("self.anyhold, self.dead = bool(self.has.any()), np.zeros(B, bool)", "self.anyhold, self.dead, self.choked, self.chokedever, self.M2 = bool(self.has.any()), np.zeros(B, bool), np.zeros(B, bool), np.zeros(B, bool), np.zeros(B)"),
             ("np.isfinite(y[3]).all(0))\n", "np.isfinite(y[3]).all(0)) | self.choked\n                    self.chokedever |= self.choked\n                    self.choked = np.zeros(self.B, bool)\n".replace("                    self", "                self")),
             ("dead=bool(self.dead[b]),", "dead=bool(self.dead[b]), choked=bool(self.chokedever[b]), M2=float(self.M2[b]),")):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
half = types.ModuleType("half")
half.__file__ = os.path.join(HERE, "half.py")
sys.modules["half"] = half
exec(compile(src, "half.py with the exact head relation", "exec"), half.__dict__)


def exact_pair():
    """the same for cell.py: a class for mid.Pair; the last object made is kept in .last (choke: 2 B flags, M2)"""
    import torch
    import mid
    import s12_headcheck

    base = mid.Pair if mid.Pair is not s12_headcheck.HeadPair else s12_headcheck.HeadPair.__mro__[1]

    class ExactPair(s12_headcheck.HeadPair):
        last = None

        def __init__(self, rows, *a, **k):
            super().__init__(rows, *a, **k)
            self.choke, self.M2 = torch.zeros(2 * self.nb, dtype=torch.bool), torch.zeros(2 * self.nb, dtype=torch.float64)
            ExactPair.last = self

        def source(self, h, q, P, t):
            h0, P0, H0 = base.source(self, h, q, P, t)
            b = 0.5 * torch.where(q[0] > 0, self.ci, self.co) * q[0] ** 2 / self.K0
            hl = (2 * b / 0.8) ** (1 / 3)
            x = torch.maximum(h0, hl)
            for _ in range(8):
                x = torch.maximum(x - (x + b / x ** 2 - h0) / (1 - 2 * b / x ** 3), hl)
            if hasattr(self, "choke"):
                self.choke |= (b > 0) & (x <= hl * 1.00001)
                self.M2 = torch.maximum(self.M2, torch.nan_to_num(2 * b / x ** 3))
            return x, P0, H0

    return ExactPair


def pair_rates(rows, m, **kw):
    """grow_pair with the exact relation; a row whose middle choked is marked as failed"""
    import mid
    old = mid.Pair
    cls = exact_pair()
    mid.Pair = cls
    try:
        r = mid.grow_pair(rows, m, block=10 ** 6, **kw)
    finally:
        mid.Pair = old
    B = len(rows)
    for i, o in enumerate(r):
        o["choked"], o["M2"] = bool(cls.last.choke[i] or cls.last.choke[B + i]), float(max(cls.last.M2[i], cls.last.M2[B + i]))
        o["dead"] = o["dead"] or o["choked"]
    return r
