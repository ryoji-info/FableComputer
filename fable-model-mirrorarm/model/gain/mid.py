# -*- coding: utf-8 -*-
"""Second sitting.  The mirrored pumped cell whose middle is held by a contact, from an ideal hold to none.  Same program (cell.py, rates unchanged), same settings (power iteration of a small odd wave).

Pair: the two halves of a mirrored cell are two quarter cells of cell.py that meet at a node at x = 0.  The node is tied to the lead by Rm ohm um (one contact for both halves):
          h(0,t) = H0(t) - (Rm / (169.75 m K)) (q_right + q_left),     q_right, q_left: currents that flow from the node into the right and into the left half.
      Rm = 0    : the density in the middle follows the gates for every wave; the two halves do not know of each other: two of Part V's cells back to back.
      Rm -> inf : q_right = - q_left, one sheet without a contact.
      An odd wave has q_right = - q_left: it sends no current into the contact and never sees Rm.  Only the even, pumped state does.
      Everything else at the node is cell.py's source end: src = 'density' | 'both' | 'pressure'.
growth of a small odd wave: the difference of the two halves is scaled back to a fixed small size after every carrier period (as in onset.grow)."""
import json
import math
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cell import *


class Pair(Run):
    """rows: B mirrored cells.  Internally 2 B quarter cells: first the right halves, then the left halves (seen from the node)."""

    def __init__(self, rows, m=3, dt_factor=1.0, envs=None, size=1e-6, f0=F0):
        self.nb = len(rows)
        Rm = np.array([r.get("Rm", 0.0) for r in rows], float) / ZU
        two = [dict(r, seed=size, R=0.0) for r in rows] + [dict(r, seed=-size, R=0.0) for r in rows]
        g = Grid("quarter", two[:1] if len(two) == 0 else two, m)
        dxm = float(g.dx.min())
        npp = int(math.ceil((1 / f0) / min(dt_factor * dxm / CSM, 1.8 * dxm / (4 * max(Rm.max(), 1e-9) * 1.35))))
        super().__init__("quarter", two, m, f0=f0, dt_factor=dt_factor, envs=envs, npp=npp)
        self.zm = torch.tensor(np.r_[Rm, Rm]) / self.mK0
        self.swap = torch.tensor(np.r_[np.arange(self.nb, 2 * self.nb), np.arange(self.nb)])

    def source(self, h, q, P, t):
        H0 = self.hsf0.clone()
        for (key, _, _), e in zip(self.ch, self.ends_t):
            H0 = H0 + e[0] * self.amp(key, t)
        h0 = H0 - self.zm * (q[0] + q[0][self.swap])
        P0 = torch.where((q[0] < 0) & ~self.both, 1.5 * P[0] - 0.5 * P[1], torch.zeros_like(h0))
        h0 = torch.where(self.pres & (q[0] < 0), torch.sqrt(torch.clamp(h0 * h0 + 2 * P0 / self.K0, min=1e-12)), h0)
        return h0, P0, H0


def grow_pair(rows, m=3, nper=18, last=5, ramp=6.0, dt_factor=1.0, size=1e-6, block=128):
    out = []
    for a in range(0, len(rows), block):
        rr = rows[a:a + block]
        B = len(rr)
        c = Pair(rr, m, dt_factor=dt_factor, envs={"cw": cw(ramp)}, size=size)
        dx, mK = torch.tensor(c.g.dx[:, :B]), c.mK[:, :B]
        norm = lambda d: torch.sqrt((dx * (mK * d[0] ** 2 + (0.5 * (d[1][1:] + d[1][:-1])) ** 2)).sum(0))
        odd = lambda: [0.5 * (y[:, :B] - y[:, B:]) for y in (c.h, c.q, c.P)]
        ref = norm(odd())
        logs = []

        def hook(per, Z, umax):
            d = odd()
            nn = norm(d)
            logs.append(torch.log(nn / ref).numpy().copy())
            f = ref / torch.clamp(nn, min=1e-300)
            for y, dd in zip((c.h, c.q, c.P), d):
                e = 0.5 * (y[:, :B] + y[:, B:])
                y[:, :B], y[:, B:] = e + f * dd, e - f * dd
            return False
        r = c.go(nper, stop=hook)
        G = np.array(logs)
        z = 0.5 * (r["Z"]["R"][1][:, :B] - r["Z"]["R"][1][:, B:])
        S2 = r["Z"]["S"][2][-1]
        for i in range(B):
            dead = not (np.isnan(r["dead"][i]) and np.isnan(r["dead"][B + i]))
            g = G[-last:, i]
            p1, p2 = np.degrees(np.angle(z[-1, i])), np.degrees(np.angle(z[-2, i]))
            out.append(dict(rate=float("nan") if dead else float(g.mean()), spread=float("nan") if dead else float(np.ptp(g)), lock=float((p1 - p2 + 180) % 360 - 180), phase=float(p1), dead=dead,
                            u=float(r["umax"][-1, [i, B + i]].max()), urun=float(r["umax"][:, [i, B + i]].max()), hmin=float(r["hmin"][-1, i]), hminrun=float(r["hmin"][:, i].min()),
                            q0_2=float(abs(S2[i])), end2=float(abs(r["Z"]["R"][2][-1, i])), npp=int(c.npp)))
    return out


def zero(x, g):
    for i in range(len(x) - 1):
        if g[i] < 0 <= g[i + 1]:
            return x[i] - g[i] * (x[i + 1] - x[i]) / (g[i + 1] - g[i])
    return None
