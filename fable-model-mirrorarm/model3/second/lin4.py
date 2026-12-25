# -*- coding: utf-8 -*-
"""ROUND 3: made from round 2's lin3.py by make4.py (uses cell4.py; the strip read added in read_rows, answer_strip and noise).  Round 2's text:
Linear answers of the code's own time step (cell3.py): steady state under a drift, growth or decay rates of free waves, answer to a weak clock, thermal noise of the read at rest.

One step is linearised about a state with the step itself (central differences, 1e-6):
      U' = A U + sum over k (b0_k s_k(t) + b1_k s_k(t + dt/2)) + sum over sources B_j xi_j,     U = (h, W, P)     (W = q or p; s_k: the time functions of the fast voltage)
rates     log(eigenvalue of A)/dt
answer    U = (z - A)^-1 (b0 + b1 z^(1/2)),  z = exp(i w dt);  y = h(last cell) - swing
noise     sources: one number per lane and step.  B_lanes = B_cells x diag(local strength) x smoothing matrix.  One-sided density S(f) = 2 dt sum_j |c (z - A)^-1 B_j|^2;
          mean square per quadrature of a phasor over one carrier period = integral of S(f) w(f/f0) df,  w(x) = sinc^2(x - 1) + sinc^2(x + 1)  (round 1, lin2.py; there tested against rows)
The read is that of PLAN2.md, 1.5, without a clock: [m K (h_face - h_s) - (m/h_s) P] / (m K + (m/h_s) nu^ s)."""
import math
import os
import sys

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cell4 as C


def nodes(X=40.0):
    x, w = [], []
    for a, b, m in [(0, 0.1, 6), (0.1, 0.5, 10)] + [(0.5 + 0.25 * i, 0.75 + 0.25 * i, 8) for i in range(14)] + [(4 + 1.0 * i, 5 + 1.0 * i, 8) for i in range(int(X - 4))]:
        g, v = np.polynomial.legendre.leggauss(m); x.append(a + (b - a) * (g + 1) / 2); w.append(v * (b - a) / 2)
    x, w = np.concatenate(x), np.concatenate(w); return x, w, np.sinc(x - 1) ** 2 + np.sinc(x + 1) ** 2


class Lin:
    """row: one row of cell3 with constant levels.  U: the state about which the step is linearised (None: rest).  branch: source end of a quarter cell held in the condition of one flow direction"""

    def __init__(self, geo, row, m=None, U=None, branch=None, eps=1e-6, sources=False, clock=False):
        self.geo, self.n = geo, geo.n; n = geo.n; self.N = N = 3 * n + 1; f8 = torch.float64; row = dict(row, levels={k: v[:1] for k, v in row["levels"].items()}); noisy = row["W"] is not None and sources
        if not noisy:
            row = dict(row, W=None, seed=None)
        self.T = tb = C.Tables(geo, [row], m); self.dt = tb.dt; self.r = tb.dt / geo.dx
        if U is None:
            U = np.concatenate([1.0 + tb.L[0, :, 0] @ tb.WG, np.zeros(2 * n + 1)])
        self.U = np.asarray(U, float); ns = dict(f=n, s=n - 1, c=n if tb.shunt else 0, v=1 if (not geo.mirror and tb.Z[0] > 0) else 0) if noisy else {}; nin = sum(ns.values()); nc = 2 * tb.NB if clock else 0
        R = N + nin + nc; e = self.engine(geo, row, tb, 2 * R, branch); base = torch.tensor(self.U).repeat(2 * R, 1); i = torch.arange(N); base[i, i] += eps; base[R + i, i] -= eps
        e.h.copy_(base[:, :n]); e.w.copy_(base[:, n:2 * n]); e.Pf.copy_(base[:, 2 * n:]); e._ghosts(); e.v = torch.zeros(2 * R, dtype=f8)
        if noisy:
            e.nf, e.ns, e.nh = torch.zeros(2 * R, n, dtype=f8), torch.zeros(2 * R, n - 1, dtype=f8), torch.zeros(2 * R, n, dtype=f8)
        a0, a1 = [torch.zeros(2 * R, 1, dtype=f8) for _ in range(tb.NB)], [torch.zeros(2 * R, 1, dtype=f8) for _ in range(tb.NB)]
        for s, sg in ((0, eps), (R, -eps)):
            if noisy:
                j = torch.arange(n); e.nf[s + N + j, j] = sg; j = torch.arange(n - 1); e.ns[s + N + n + j, j] = sg
                if ns["c"]:
                    j = torch.arange(n); e.nh[s + N + 2 * n - 1 + j, j] = sg
                if ns["v"]:
                    e.v[s + N + nin - 1] = sg
            for k in range(nc // 2):
                a0[k][s + N + nin + 2 * k] = sg; a1[k][s + N + nin + 2 * k + 1] = sg
        self.now = (a0, a1) if clock else ([0.0] * tb.NB, [0.0] * tb.NB); e.step(*self.now, noisy); V = torch.cat([e.h, e.w, e.Pf], 1); self.next = 0.5 * (V[0] + V[R]).numpy(); D = ((V[:R] - V[R:]) / (2 * eps)).T.numpy()
        self.A, self.B, self.bc = D[:, :N], D[:, N:N + nin], D[:, N + nin:]; self.c = {k: (v[0].numpy() if v[0].ndim else float(v[0])) for k, v in e.c.items() if torch.is_tensor(v)}; self.F = [f[0].numpy() for f in e.c["F"]]
        if noisy:
            self._strength(tb, ns)

    @staticmethod
    def engine(geo, row, tb, B, branch=None):
        """an engine of B copies of one row"""
        big = C.Tables.__new__(C.Tables); big.__dict__.update(tb.__dict__); big.B = B
        for k in ("L", "J", "tau", "kap", "cy", "Z", "th", "G"):
            setattr(big, k, np.repeat(getattr(tb, k)[:1], B, 0))
        big.GP, big.GV = np.repeat(tb.GP[:, :1], B, 1), np.repeat(tb.GV[:, :1], B, 1); big.lan = np.ones((B, 1), np.int64); E, big.E = tb.E, 0
        return C.Cell3(geo, [row], branch=branch, tables=big, state=np.zeros((B, 3, geo.n + 1)) + np.array([1.0, 0.0, 0.0])[None, :, None])

    def _strength(self, tb, ns):
        """variances of the increments per step and the lanes that make them"""
        n, geo, c, E = self.n, self.geo, self.c, tb.E; g = 2 * tb.th[0] * tb.dt / geo.dx; hs, m, hh = c["Hs"], c["m"], c["hh"]; G = tb.G[0]
        sf = np.sqrt(g * c["rate"] * (m / hs if tb.law == "G" else hs / m)); ss = np.sqrt(g * C.NU0 / C.TEE ** 2 * np.sqrt(hh[1:n])); ss[:tb.scut] = 0.0; w = np.concatenate([tb.w[:0:-1], tb.w]); S = np.zeros((n + 1, n + 1 + 2 * E))
        for f in range(n + 1):
            S[f, f:f + 2 * E + 1] = w
        parts = [(self.B[:, :n] * sf) @ S[:n], (self.B[:, n:2 * n - 1] * ss) @ S[1:n]]; kind = [np.zeros(S.shape[1]), np.ones(S.shape[1])]
        if ns["c"]:
            parts.append((self.B[:, 2 * n - 1:3 * n - 1] * np.sqrt(g * G)) @ S[:n]); kind.append(np.full(S.shape[1], 2.0))
        if ns["v"]:
            parts.append(self.B[:, -1:] * math.sqrt(2 * tb.th[0] * tb.Z[0] / tb.dt)); kind.append(np.array([3.0]))
        self.BL, self.kind = np.concatenate(parts, 1), np.concatenate(kind).astype(int)

    # ---- answers
    def modes(self):
        """eigenvalues s = log(lambda)/dt of the step, sorted by growth"""
        lam = np.linalg.eigvals(self.A); lam = lam[np.abs(lam) > 1e-6]; s = np.log(lam.astype(complex)) / self.dt; return s[np.argsort(-s.real)]

    def fundamental(self, f=1.0, width=0.5):
        """the least damped free wave with a frequency within width x carrier of f x carrier"""
        s = self.modes(); w = s.imag / C.W0; k = np.abs(w - f) < width; return s[k][0]

    def read_rows(self, right, s, strip=False):
        """row vector of the read at one end, for the time dependence exp(s t); strip = True: of the strip read (round 3)"""
        if strip:
            v = np.zeros(self.N, complex); k = self.geo.nstrip; assert k
            v[np.arange(self.n - 1, self.n - 1 - k, -1) if right else np.arange(k)] = self.geo.ws; return v
        n = self.n; i = n - 1 if right else 0; m, K, hs = self.c["m"][i], self.c["K"][i], self.c["Hs"][i]; nu = C.NU0 / (1 + s * C.TEE); v = np.zeros(self.N, complex); d = m * K + m / hs * nu * s; v[i] = m * K / d
        v[n + i] = (1.0 if right else -1.0) * self.r * (math.sqrt(hs) if self.T.law == "G" else 1.0) * m * K / d          # h_face = h + r q; law G: q = sqrt(h_s) p at rest
        v[2 * n + (n if right else 0)] = -m / hs / d
        return v

    def answer(self, x=1.0, k=0):
        """phasors of y = h - h_ref in the last cell (and in the first) per unit amplitude of the time function k = sin, at x times the carrier"""
        z = np.exp(1j * C.W0 * x * self.dt); U = np.linalg.solve(z * np.eye(self.N) - self.A, self.bc[:, 2 * k] + self.bc[:, 2 * k + 1] * z ** 0.5); return U[self.n - 1] - self.F[k][-1], U[0] - self.F[k][0]

    def answer_strip(self, x=1.0, k=0):
        """round 3: phasors of the strip read (right, left) per unit amplitude of the time function k = sin, at x times the carrier"""
        z = np.exp(1j * C.W0 * x * self.dt); U = np.linalg.solve(z * np.eye(self.N) - self.A, self.bc[:, 2 * k] + self.bc[:, 2 * k + 1] * z ** 0.5); return tuple(self.read_rows(r, 0.0, True) @ U for r in (True, False))

    def noise(self, X=40.0, strip=False):
        """root mean square per quadrature of the read over one carrier period: {right, left, odd, even, shares of the odd (or right) read: friction, viscosity, contact, series contact}"""
        x, w, wr = nodes(X); lam, V = np.linalg.eig(self.A.T); BV = V.T @ self.BL; mir = self.geo.mirror; acc = 0.0; Vi = np.linalg.inv(V)
        for xi, wi, ri in zip(np.append(x, X), np.append(w, 0.0), np.append(wr, 0.0)):
            s = 1j * C.W0 * xi; z = np.exp(s * self.dt); cs = np.stack([self.read_rows(True, s, strip)] + ([self.read_rows(False, s, strip)] if mir else [])); H = ((cs @ Vi.T) / (z - lam)[None]) @ BV
            if mir:
                H = np.concatenate([H, 0.5 * (H[:1] - H[1:]), 0.5 * (H[:1] + H[1:])])
            S = 2 * self.dt * np.abs(H) ** 2; S = np.stack([S[:, self.kind == k].sum(1) for k in range(4)], -1); acc = acc + wi * ri * S * C.F0; last = S
        acc = acc + last * C.F0 / (math.pi ** 2 * X); r = np.sqrt(acc.sum(1)); o = 2 if mir else 0; return dict(right=r[0], left=r[1] if mir else None, odd=r[2] if mir else None, even=r[3] if mir else None, read=r[o], shares=(acc[o] / acc[o].sum()).tolist())


def steady(geo, row, m=None, tol=1e-12, log=None, full=False):
    """state [h, W, P] that the step leaves unchanged, for a row with a drift (constant levels: the first slot's)"""
    row = dict(row, W=None, seed=None, fast=[], levels={k: v[:1] for k, v in row["levels"].items()}); tb = C.Tables(geo, [row], m); n = geo.n; hs = 1.0 + tb.L[0, :, 0] @ tb.WG; m_ = torch.tensor(np.sqrt(hs))
    J = row["J"]; W = np.full(n, J) if row["law"] == "M" else C.p_of(torch.tensor(hs), torch.tensor(J / hs)).numpy(); U = np.concatenate([hs, W, np.zeros(n + 1)]); one = lambda U: _one(geo, row, tb, U)
    for it in range(30):
        L = Lin(geo, row, tb.m, U); F = one(U) - U; dU = np.linalg.solve(np.eye(L.N) - L.A, F); U = U + dU; err = float(np.abs(one(U) - U).max())
        if log:
            log("   steady state: step %d, change %.1e, residue %.1e" % (it, np.abs(dU).max(), err))
        if np.abs(dU).max() < 1e-9 or not np.isfinite(U).all():
            break
    s = np.zeros((3, n + 1)); s[0, :n], s[1, :n], s[2] = U[:n], U[n:2 * n], U[2 * n:]; return (s, U, err) if full else s


def _one(geo, row, tb, U):
    n = geo.n; s = np.zeros((1, 3, n + 1)); s[0, 0, :n], s[0, 1, :n], s[0, 2] = U[:n], U[n:2 * n], U[2 * n:]; e = C.Cell3(geo, [row], tables=tb, state=s); e.step([0.0] * tb.NB, [0.0] * tb.NB, False); return np.concatenate([e.h[0].numpy(), e.w[0].numpy(), e.Pf[0].numpy()])
