# -*- coding: utf-8 -*-
"""The two engines of this morning (contact_second.py, contact_fast.py: copies, byte for byte the same as in ..\\second) with one thing added:
the smallest density in the grid cells of every row, looked at after every single step (hlow).  Nothing in the step itself is changed.

A row counts as FAILED if a density was ever 1e-6 or less, or if any number of it is not finite.  This morning's test looked at the density
at the end of the run only.

Subagent "second2" of the contact test, 23 December 2026 (Claude Opus 5.6)."""
import math
import os
import sys

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import contact_second as C          # noqa: E402
import contact_fast as CF           # noqa: E402

LOW = 1e-6                          # the package's own limit for "the density reaches zero" (r3core.py, run)


class Fast2(CF.FastEngine):
    """contact_fast.FastEngine + smallest density.  Used for all rows of 17 slots."""

    def __init__(self, rows, **kw):
        super().__init__(rows, **kw)
        self.hlow = torch.full((self.B,), math.inf, dtype=torch.float64, device=self.dev)

    def _fast(self, j, inp, atg):
        super()._fast(j, inp, atg)
        torch.minimum(self.hlow, torch.amin(self.h, 1), out=self.hlow)


class Ref2(C.Engine):
    """contact_second.Engine + smallest density.  Used for the held states and the small clock, as this morning."""

    def __init__(self, rows, **kw):
        super().__init__(rows, **kw)
        self.hlow = torch.full((self.B,), math.inf, dtype=torch.float64, device=self.dev)

    def step(self, j):
        Hs = super().step(j)
        torch.minimum(self.hlow, torch.amin(self.h, 1), out=self.hlow)
        return Hs


def read(eng, res, nslot):
    """per row: drain phasors [slot][read end], largest fluid speed per slot and in the whole run, the same at x = 0, smallest density, failed or not"""
    Z, um, uf = C.read_rows(eng, res, nslot)
    lo = eng.hlow.cpu().numpy(); S = C.P.SLOT; out = []
    for i in range(eng.B):
        t = res["t"][i]
        per = [float(res["um"][i][(t > k * S + 1e-9) & (t <= (k + 1) * S + 1e-9)].max()) for k in range(nslot)]
        bad = bool(res["bad"][i]) or not (lo[i] > LOW) or not np.isfinite(Z[i]).all() or not math.isfinite(um[i])
        out.append(dict(Z=[[[z.real, z.imag] for z in zk] for zk in Z[i]], umax=float(um[i]), umax_x0=float(uf[i]), umax_run=float(res["um"][i].max()),
                        umax_slot=per, density_min=float(lo[i]), failed=bool(bad)))
    return out
