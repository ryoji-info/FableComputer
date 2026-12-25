# -*- coding: utf-8 -*-
"""Second sitting: chain.py with two changes (chain.py itself stays as it is, earlier results used it).
(1) The input gate has a fixed length in nm on every grid.  In chain.py it leaves out the last grid cell (the place of the cell's own contact), so its length changes with the grid (13 nm left out on 7 cells, 8 nm on 11).
    Here it covers the outer stretch from L - zeta L_So to L - lcon (row key lcon of the cell that has the gate, nm, default 13), both edges with the program's smooth step (10 nm); the wire's own plate capacitance tS X counts the covered length only.
(2) Row key cross = True: the right wire of this cell drives the LEFT gate of the next one and the left wire the right gate.  The even state does not notice it, the odd wave changes its sign.
    A ring of two cells with one crossed link holds exactly the waves of an endless chain that step by +90 or -90 degrees from cell to cell; a ring of one with a crossed link those that step by 180 degrees."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chain import *


class Chain2(ChainRun):
    def __init__(self, geom, rows, *a, **k):
        super().__init__(geom, rows, *a, **k)
        if not self.link:
            return
        g, T = self.g, self.T
        s, d = [b for b, _ in self.link], [j for _, j in self.link]
        tS = np.array([stack_g(r.get("stack", (5, 5, 5)))[2] for r in rows])
        inner = np.array([g.L[j] - rows[j].get("zeta", 1.0) * (g.L[j] - g.b1[j]) for j in d])[None]
        outer = np.array([g.L[j] - rows[j].get("lcon", 13.0) / LU for j in d])[None]
        x = g.xc[:, d]
        WR, WL = step(x - inner) - step(x - outer), step(-x - inner) - step(-x - outer)
        WR[-1], WL[0] = 0.0, 0.0
        WR[: self.n // 2], WL[self.n // 2:] = 0.0, 0.0
        cov = (WR * g.dx[:, d]).sum(0) * LU
        self.covered = cov
        X = self.X.numpy().copy()
        for i, (b, j) in enumerate(self.link):
            X[b] = tS[j] * X_of(rows[j]["stack"][1], cov[i])
            if rows[b].get("cross"):
                WR[:, i], WL[:, i] = WL[:, i].copy(), WR[:, i].copy()
        self.X, self.on = T(X), torch.tensor(X > 0)
        self.ff = self.X * self.mKl / (self.dxl + self.X * self.mKl)
        c = (1 - tS[d])[None]
        self.cR, self.cL = T(c * WR / g.mK[:, d]), T(c * WL / g.mK[:, d])
        self.bR, self.bL = T(c * WR * g.dx[:, d]), T(c * WL * g.dx[:, d])


def ring_rows(c, N=4, twist=False, seeds=None, scale=1.0, seed0=3):
    """rows of one ring: N cells in step; twist: the last link is crossed"""
    rng = np.random.default_rng(seed0)
    sd = seeds or [1.0] if N == 1 else seeds or list(rng.normal(size=N))
    return [dict(stack=tuple(c["stack"]), len=tuple(c["len"]), lev=c["lev"], form="V", tau=c["tau"], Rc=c["Rc"], zeta=c["zeta"], lcon=c.get("lcon", 13.0), seed=1e-4 * sd[i], to=i, cross=bool(twist and i == N - 1), dr=[(p[0], 2, p[1] * scale, p[2], "cw") for p in c["pump"]]) for i in range(N)]


def ring_rates(cand, N=2, twist=True, m=(20, 13, 7), nper=24, last=8, sm=0.2, scale=1.0, seeds=None, ramp=4.0):
    """growth of the whole odd wave per period in a ring of N cells per candidate (last periods), with the spread over these periods, the highest speed of all and of the last period"""
    cell.SMOOTH = sm
    R = []
    for c in cand:
        base = len(R)
        rr = ring_rows(c, N, twist, seeds, scale)
        for i, r in enumerate(rr):
            r["to"] = base + (i + 1) % N
        R += rr
    k = Chain2("mirror", R, m, envs={"cw": cw(ramp)})
    cell.SMOOTH = 0.2
    dx, logs = torch.tensor(k.g.dx), []

    def hook(per, Z, umax):
        ho, qo = 0.5 * (k.h - k.h.flip(0)), 0.5 * (k.q + k.q.flip(0))
        logs.append(0.5 * np.log((dx * (k.mK * ho ** 2 + (0.5 * (qo[1:] + qo[:-1])) ** 2)).sum(0).numpy().reshape(-1, N).sum(1)))
        return False

    r = k.go(nper, stop=hook)
    G = np.array(logs)
    um, dead = r["umax"].reshape(len(G), -1, N).max(2), (~np.isnan(r["dead"])).reshape(-1, N).any(1)
    out = []
    for i in range(len(cand)):
        g = np.diff(G[-last - 1:, i])
        out.append(dict(rate=float(g.mean()) if not dead[i] else -9.0, spread=float(np.ptp(g)), speed=float(um[:, i].max()), last_speed=float(um[-1, i]), dead=bool(dead[i]), covered=float(k.covered[i * N])))
    return out
