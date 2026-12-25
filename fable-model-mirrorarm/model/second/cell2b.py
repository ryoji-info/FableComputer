# -*- coding: utf-8 -*-
"""Second sitting.  cell2.py (first sitting, not changed) with what the added part of the plan (23 December 2026, 18:05 JST) asks for.  The time step is cell2.Cell2.step itself.

ADDED TO THE RECORD (every 32 steps)
  ar, br   means over the samples after 8, 16, 24, 32 steps of  a = h - h_ref  and of the stress  P  at the right wall itself (face density of the scheme, half a step later, as in cell2);
  al, bl   the same at the left wall of a mirrored arm.
  u40      largest speed of the flow averaged over 40 fs at each grid point: running mean of u = q/h over 35 x NSUB steps (39.98 fs), looked at every NSUB steps; NSUB = 4 with 1751
           steps per half carrier period.
READ of part A (key "plan"):   V/m = K (h - h_ref) - P / h_s  at the wall,  K and h_s of the rest state there;   Z = phasor of V/m over the read period / (K + nu^ s),
           nu^ = nu0/(1 + s tau_ee), s = i w0.
   With a clock on the gate over the wall this is not Part VI's y without noise: the stress belongs to the whole change of the density, h - h_s = y + swing, so
           Z(plan) = Z(y) + c x (phasor of the clock's swing h_ref - h_s at the wall),   c = nu^ s / (K + nu^ s) = 0.0290 + 0.0494 i at density 1.
   Key "plan_y": the same with that known term taken off.  Key "wave": the first sitting's read (stress over the density of the moment, class Wall), also without that term.
RANDOM STRESS: none on the walls and, at the source end of a quarter cell, none on the faces up to 15 nm from x = 0 on any grid (10 faces on 240 cells, 20 on 480)."""
import math
import time

import numpy as np
import torch

import cell2 as M
from cell2 import BLK, F0, LU, NU0_353, PK, SLOT, T0, TEE_353, TP, W0, Cell2, Tables, fit, row, quarter, mirror, Geo, RT, CS, MK1, THETA1, ZU, log, save, edge  # noqa: F401

NRING = 35
FS40 = 0.040 / F0                                                           # 40 fs in time units (1 unit = F0 ps)
NAMES = M.NAMES + ("ar", "br", "al", "bl", "u40")
NUS = NU0_353 * 1j * W0 / (1 + 1j * W0 * TEE_353)                           # nu^ s at the carrier


def nsub(dt):
    """steps per partial sum of the 40-fs average"""
    n = int(round(FS40 / dt / NRING)); assert BLK % n == 0, n
    return n


class TablesB(Tables):
    def __init__(self, geo, rows, m=1751, nslot=None):
        super().__init__(geo, rows, m, nslot)
        self.scut = 0 if geo.mirror else int(15.0 / (geo.dx * LU) + 1e-9)
        # rest density, stiffness and clock's swing (complex size at 1 THz; form V: at the level of the slot) at the walls: [row][slot][right, left]
        B, nl = self.B, self.nl; self.hw = np.ones((B, nl, 2)); self.kw = np.zeros((B, nl, 2)); self.sw = np.zeros((B, nl, 2)); memo = {}
        for i in range(B):
            for k in range(nl):
                v = tuple(self.L[i, :, k])
                if v not in memo:
                    memo[v] = geo.rest(dict(zip(geo.sgates, v)))
                hs, K = memo[v]
                for e, c in ((0, -1), (1, 0)):
                    self.hw[i, k, e], self.kw[i, k, e] = hs[c], K[c]; self.sw[i, k, e] = self.GP[0, i, c] + self.GV[0, i, c] / (math.sqrt(hs[c]) * K[c])


class Cell2B(Cell2):
    """The array version with the longer record"""

    def __init__(self, geo, rows, dev="cpu", m=1751, nslot=None, branch=None):
        keep = M.Tables; M.Tables = TablesB
        try:
            super().__init__(geo, rows, dev, m, nslot, branch)
        finally:
            M.Tables = keep
        self.ns_ = nsub(self.dt)

    def run(self, tend, log=None):
        nb = int(math.ceil(tend / (BLK * self.dt))); s1, s2, (kp, ki, ee) = self.T.times(nb); np_ = BLK // PK; n = self.n; r = self.r; two = self.T.any2
        o = {k: np.zeros((nb, self.B)) for k in NAMES}; self.noise = noise = self.T.noise; tic = time.time(); last = None
        ring = torch.zeros(NRING, self.B, n, dtype=torch.float64, device=self.dev); S40 = torch.zeros(self.B, n, dtype=torch.float64, device=self.dev); us = torch.zeros_like(S40); nu = ri = 0
        for ib in range(nb):
            self.um.zero_(); self.low.fill_(math.inf); Y = [0.0] * 8; u40 = torch.zeros(self.B, dtype=torch.float64, device=self.dev)
            for j in range(np_):
                i = ib * np_ + j; now = (int(kp[i]), int(ki[i]), float(ee[i]))
                if now != last:
                    self._coef(*now); last = now
                if noise:
                    self._draw(j == 0)
                for s in range(i * PK, (i + 1) * PK):
                    self.step(float(s1[2 * s]), float(s1[2 * s + 1]), noise, float(s2[2 * s]), float(s2[2 * s + 1]))
                    us.add_(self.Ux[:, 1:n + 1]); nu += 1
                    if nu == self.ns_:
                        S40.add_(us).sub_(ring[ri]); ring[ri].copy_(us); us.zero_(); nu = 0; ri = (ri + 1) % NRING; torch.maximum(u40, S40.abs().amax(1), out=u40)
                am, bm = float(s1[2 * s + 3]), float(s2[2 * s + 3]); y = self.sample(float(s1[2 * s + 2]), float(s2[2 * s + 2]), am, bm); c = self.c; q = []
                for e, sg in ((-1, 1.0), (0, -1.0)):
                    q += [self.h[:, e] + sg * r * self.q[:, e] - c["Hs"][:, e] - am * c["Fx"][0][:, e] - (bm * c["Fx"][1][:, e] if two else 0.0), self.Pf[:, e].clone()]
                Y = [p + v / np_ for p, v in zip(Y, y + q)]
            uav, mid, hr, hl, ch = self.record()
            for k, v in zip(NAMES, (y[0], Y[0], y[1], Y[1], Y[2], Y[3], mid, hr, hl, self.um, uav, self.low, ch, Y[4], Y[5], Y[6], Y[7], u40 / (NRING * self.ns_))):
                o[k][ib] = v.cpu().numpy()
            if log and ib % max(1, nb // 10) == 0:
                log("   %3.0f %%, %.0f s" % (100.0 * ib / nb, time.time() - tic))
        fin = (torch.isfinite(self.h).all(1) & torch.isfinite(self.q).all(1)).cpu().numpy()
        return dict(o, t=(np.arange(nb) + 1) * BLK * self.dt, dt=self.dt, finite=fin, x0speed=self.uf.cpu().numpy(), seconds=time.time() - tic, nsteps=nb * BLK, through_contact=self.shq.cpu().numpy())


# ------------------------------------------------------------------------------------------------ reading
def mean_read(kind, t, dt, j=1):
    """kind "part6": samples at the end of a block; "cell": means of the density of the last cell; "wall": means of values at the wall (half a step later).  Times, and the factor of the mean"""
    if kind == "part6":
        return t, 1.0
    d = 0.5 * PK * dt * j * W0; q = BLK // PK
    return t - 0.5 * (BLK - PK) * dt + (0.5 * dt if kind == "wall" else 0.0), math.sin(q * d) / (q * math.sin(d))


KIND = dict(plan="wall", plan_y="wall", wave="wall", cell="cell", part6="part6")
SER = dict(wave=("wr_mean", "wl_mean"), cell=("yr_mean", "yl_mean"), part6=("yr", "yl"))


def phasor(res, tab, read, t0, t1, k):
    """phasors [row][right, left] over t0 <= t < t1 with one of the reads of KIND; k: the slot whose rest state is taken"""
    kind = KIND[read]; t, f = mean_read(kind, res["t"], res["dt"]); k = min(k, tab.nl - 1); out = []
    for e, (a, b) in enumerate((("ar", "br"), ("al", "bl"))):
        if read in SER:
            z = fit(t, res[SER[read][e]], t0, t1)[0] / f
        else:
            K, hs = tab.kw[:, k, e], tab.hw[:, k, e]; z = (K * fit(t, res[a], t0, t1)[0] - fit(t, res[b], t0, t1)[0] / hs) / f
            z = z / (K + NUS) if read == "plan" else (z - NUS / hs * swing(tab, k, e, t0, t1)) / (K + NUS / hs)      # plan_y: exact for any rest density h_s at the wall (19:15 JST; at h_s = 1 as before)
        out.append(z)
    return np.stack(out, 1)


def swing(tab, k, e, t0, t1):
    """phasor over the same window of the clock's swing h_ref - h_s at the wall (window function included)"""
    tt = np.linspace(t0, t1, 1201)[:-1]; E = M.burst(tt) * np.sin(W0 * tt); return fit(tt, E[:, None], t0, t1)[0][0] * tab.sw[:, k, e]


def reads(res, tab, nslot, names=("plan", "plan_y", "wave", "cell", "part6"), ends=RT, slots=None):
    """{read: [row][slot][read end][right, left]}"""
    B = res["ar"].shape[1]; out = {n: np.full((B, nslot, len(ends), 2), np.nan, complex) for n in names}
    for s in (range(nslot) if slots is None else slots):
        for j, e in enumerate(ends):
            b = s * SLOT + e
            for n in names:
                out[n][:, s, j] = phasor(res, tab, n, b - T0, b, s)
    return out


def output(Z, geo):
    """the arm's output from the two ends: quarter cell the right end, mirrored arm the odd part"""
    return 0.5 * (Z[..., 0] - Z[..., 1]) if geo.mirror else Z[..., 0]


def harmonic2(res, t0, t1):
    """size of the 2-THz part of the density over t0 <= t < t1: middle (x = 0 of a mirrored arm), right end, left end; [row]"""
    return [np.abs(fit(res["t"], res[k], t0, t1)[1]) for k in ("mid", "hr", "hl")]


def speeds(res, nslot):
    """per row: largest |q/h| of all steps and cells per slot [row][slot], the same for the 40-fs average, the smallest density of the whole run"""
    s = np.minimum(((res["t"] - 0.5 * BLK * res["dt"]) // SLOT).astype(int), nslot); pick = lambda k, f: np.stack([f(res[k][s == i]) for i in range(nslot)], 1)
    return pick("umax", lambda v: v.max(0)), pick("u40", lambda v: v.max(0)), res["low"][s < nslot].min(0)
