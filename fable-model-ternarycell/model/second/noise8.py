# -*- coding: utf-8 -*-
"""cell8.Tile with the same noise law from fewer random numbers.

cell4.py draws, for every set of 8 steps, 601 independent normal numbers (one per lane) and smooths them with a Gaussian of 15 nm cut at 4 sigma: n = S z.  All that the model sees is the covariance S S^T of the 519 smoothed
numbers, and this matrix has only about 70 eigenvalues that are not zero: with S S^T = U diag(e) U^T the field F x with F = U[:, :r] sqrt(e[:r]) and r independent normal numbers x has the same law.  r = 72 for the force and
for the stress (519 faces) and r = 32 for the current of the contact (the cells under it); the largest error of any variance or covariance is below 1e-6 of a variance (checked when a tile is made).  Nothing else changes: strengths, times
at which a set is drawn, and the generator (xorshift64* with one state per number and row, first states from numpy.random.default_rng(seed); Box and Muller) are those of cell4.py.  The rows are other draws of the same noise, so rows of
Part VII do not come out again digit by digit with this class; they do with cell8.Tile.

    Tile(geo, rows, g, nslot, dtype, m, ext)      as cell8.Tile
Subagent "second" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import numpy as np
import torch

import cell4 as C
import cell8 as E

RANK, RANK_C = 72, 32; LANES = RANK + RANK_C // 2                              # numbers per set: force and stress; current of the contact (both normal numbers of 16 more lanes)
_F = {}


def factor(sigma, dx, m, r):
    """F [face][number] with F F^T = S S^T; the sign of every column is fixed by its first entry of at least half its largest size"""
    key = (sigma, round(dx, 15), m, r)
    if key not in _F:
        w = C.weights(sigma, dx); L = len(w) - 1; wt = np.concatenate([w[:0:-1], w]); S = np.zeros((m, m + 2 * L))
        for i in range(m):
            S[i, i:i + 2 * L + 1] = wt
        A = S @ S.T; e, U = np.linalg.eigh(A); e, U = e[::-1][:r], U[:, ::-1][:, :r]; j = (np.abs(U) >= 0.5 * np.abs(U).max(0)).argmax(0); F = U * np.sign(U[j, np.arange(r)]) * np.sqrt(e); err = np.abs(F @ F.T - A).max() / A.diagonal().max(); assert err < 1e-6, err; _F[key] = F, float(err)
    return _F[key]


class Tile(E.Tile):
    def __init__(self, geo, rows, g, nslot, dtype="f4", m=None, ext=E.PK):
        super().__init__(geo, rows, g, nslot, dtype, m, ext)
        if self.noise:
            B, n, D, T = self.B, self.n, self.D, torch.from_numpy; first = np.stack([C.lanes(r["seed"], LANES) if r["W"] is not None else np.ones(LANES, np.int64) for r in rows], 1); self.gen = E.Lanes(first, D, 0, LANES); k = self.i1 - self.i0
            F, e1 = factor(self.T.sigma, geo.dx, n + 1, RANK); G, e2 = factor(self.T.sigma, geo.dx, k, RANK_C); self.law_error = max(e1, e2); F, G = F.astype(D), G.astype(D); c, s = self.gen.t[2], self.gen.t[3]; h = RANK_C // 2; o = [T(x) for x in self.zo]
            self.mm = [(T(np.ascontiguousarray(F)), c[:RANK], o[0]), (T(np.ascontiguousarray(F)), s[:RANK], o[1])]; self.mc = (T(np.ascontiguousarray(G[:, :h])), c[RANK:], T(np.ascontiguousarray(G[:, h:])), s[RANK:], o[2])

    def draw(self):
        self.gen.pair(); zc, zs, zn = self.zc, self.zf[1], self.zf[2]
        for a, x, o in self.mm:
            torch.mm(a, x, out=o)
        a, x, b, y, o = self.mc; torch.mm(a, x, out=o); o.addmm_(b, y)
        np.sqrt(self.h[self.B:-self.B], self.rtc); np.divide(zc, self.rtc, zc); np.multiply(zc, self.cnf, zc); np.add(self.w0, zc, self.nw)
        np.sqrt(self.H2, self.rt); np.multiply(zs, self.rt, zs); np.multiply(zs, self.cns, self.ns); np.multiply(zn, self.cnh, self.nh)
