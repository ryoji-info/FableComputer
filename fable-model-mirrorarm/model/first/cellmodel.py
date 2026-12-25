# -*- coding: utf-8 -*-
"""Common set-up of lane A (Part VI's first code), Part VII model work, round 1: geometries, electrodes, forms P and V, side contact, noise strengths, random numbers, time tables, read.
Used by msim.py (processor, torch, subclass of this morning's CSim) and card.py (graphics processor).  Written 23 December 2026.

Geometries (x in model units, 1 = 576.62 nm; node 1 ... N+1 of the scheme are real, nodes 0 and N+2 are ghosts)
  quarter   0 <= x <= L, stretches S, gap, S.          S gates: S1 (source side), S2 (drain side).   Top gate: T
  mirror   -L <= x <= L, stretches S, gap, S S, gap, S.  S gates: Si (inner), SoL, SoR (outer).        Top gate: TL (x < 0), TR (x > 0)
Rest density h_s = 1 + sum over the S gates of level x W_e(x);  K = K0(x) kfac(h_s, g0(x)), m = sqrt(h_s): functions of the package (g_engine.py).
Fast voltages: h_ref = h_s + sum_e [a1_e E(t) sin(w0 t) + a2_e E(t) sin(2 w0 t)] W_e(x) f_e(x,t);
  form P  f_e = 1
  form V  f_e = [share_e(x)/(m K)(x,t)] / [0.5/(m K of an S stretch at density 1)],   share: top gate 1/2 over S, 2/3 over the gap; S gate 1/2 over its own stretch, 0 elsewhere
Side contact of the mirror: dh/dt + dq/dx = - G_c(x) m K (h - h_ref),  G_c = g_c p(x), p flat over |x| <= l_c/2 with 10-nm edges, integral 1.
Noise: see notes.md."""
import math
import os
import sys

import numpy as np
from scipy.special import ndtri

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")
FIRST2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "first2")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import contact_first as C                       # unchanged copy of contact\first2\contact_first.py (this morning's module), in this folder

G, E, L = C.G, C.E, C.L
LU, F0, W0, TP, TC = E.LU_NM, E.F0, E.W0, E.TP, E.TC
TAU, NU0, TEE = E.TAU, E.NU0, E.TAU_EE
assert (TAU, NU0, TEE, LU, F0) == (3.4359, 0.01544, 0.3356, 576.62, 0.247350)
ZU = C.ZU                                       # 169.75 ohm um
TR5 = [38.864, 42.864, 46.864, 50.864, 54.864]
TSET, SLOT = 150.0, E.SLOT
S_NM, GAP_NM = 136.056, 85.290
WE = 10.0 / (2 * math.atanh(0.8))               # nm, tanh scale of a 10-nm edge (10 to 90 %)
HOLD = 8                                        # steps for which a random number is held
NMEAN = 32                                      # steps of the time mean of the speed: 0.1617 units, 1/25 of the clock period, 40 fs

# ------------------------------------------------------------------ temperature in model units
KB, HBAR, VF, N0, TEMP = 1.380649e-23, 1.054571817e-34, 1.0e6, 1.0e16, 353.0
MSTAR = HBAR * math.sqrt(math.pi * N0) / VF
SU = LU * 1e-9 / (F0 * 1e-12)                   # m/s per unit of speed (f0 = 1 THz)
THETA1 = KB * TEMP / (N0 * LU * 1e-9 * 1e-6 * MSTAR * SU ** 2)       # cell 1 um wide


def theta(W_um):
    return THETA1 / W_um


# ------------------------------------------------------------------ geometry
class Geo:
    """kind "quarter" or "mirror"; lengths (inner or source-side S, gap, outer or drain-side S) in nm; N grid cells (99 for the quarter cell, 198 for the mirrored arm)"""

    def __init__(self, kind="quarter", lengths=(S_NM, GAP_NM, S_NM), N=None):
        self.kind, self.lengths = kind, tuple(float(v) for v in lengths)
        self.mirror = kind == "mirror"
        assert kind in ("quarter", "mirror")
        one = sum(self.lengths)                                       # nm
        main = self.lengths == (S_NM, GAP_NM, S_NM)
        if N is None:
            n1 = 99 if main else int(round(one / ((2 * S_NM + GAP_NM) / 99)))
            N = 2 * n1 if self.mirror else n1
        self.N, self.NN, self.M = N, N + 1, N + 3
        self.L = one / LU                                            # from x = 0 to a closed end
        self.dx = (2 if self.mirror else 1) * self.L / N
        j = np.arange(self.M) - 1
        if self.mirror:
            assert N % 2 == 0
            x = np.clip((j - N // 2) * self.dx, -self.L, self.L)
        else:
            x = np.clip(j * self.dx, 0.0, self.L)
        self.x = x
        xn, ax = x * LU, np.abs(x) * LU
        b0, b1 = self.lengths[0], self.lengths[0] + self.lengths[1]
        self.b0, self.b1 = b0, b1
        gap = (ax >= b0) & (ax < b1)                                  # as searchsorted(side='right') of the package
        self.gap = gap
        self.K0 = np.where(gap, 0.430922, 0.361032)
        self.g0 = np.where(gap, G.G0STRETCH["G1"][1], G.G0STRETCH["G1"][0])
        up = lambda c: 0.5 * (1 + np.tanh((xn - c) / WE))
        dn = lambda c: 0.5 * (1 - np.tanh((xn - c) / WE))
        if self.mirror:
            self.sgates = ("Si", "SoL", "SoR")
            inner = 0.5 * (1 - np.tanh((ax - b0) / WE))
            self.W = dict(TL=dn(0.0), TR=up(0.0), Si=inner, SoL=dn(-b1), SoR=up(b1))
            own = dict(Si=ax < b0, SoL=xn <= -b1, SoR=xn >= b1)
        else:
            self.sgates = ("S1", "S2")
            self.W = dict(T=np.ones(self.M), S1=dn(b0), S2=up(b1))
            own = dict(S1=xn < b0, S2=xn >= b1)
        self.share = {k: (np.where(gap, 2 / 3, 0.5) if k[0] == "T" else np.where(own[k], 0.5, 0.0)) for k in self.W}
        self.cell = "P7_%s_%.3f_%.3f_%.3f" % ((kind,) + self.lengths)

    def register(self):
        """makes the cell known to the package's constructors (lengths only; every profile is set by this module afterwards)"""
        S, g, o = self.lengths
        lens = [o, g, 2 * S, g, o] if self.mirror else [S, g, o]
        E.CELLS[self.cell] = (lens, [0.361032, 0.430922, 0.361032, 0.430922, 0.361032][:len(lens)])
        E.PEDGE_CELL[self.cell] = 10.0
        G.G0STRETCH[self.cell] = (G.G0STRETCH["G1"][0],) if self.mirror else G.G0STRETCH["G1"]

    def contact(self, lc_nm):
        """p(x) of the side contact (integral 1 in model units)"""
        assert self.mirror
        if lc_nm <= 0:
            return np.zeros(self.M)
        xn = self.x * LU
        return 0.5 * (np.tanh((xn + lc_nm / 2) / WE) - np.tanh((xn - lc_nm / 2) / WE)) / (lc_nm / LU)


MK1 = 0.361032                                                       # m K over an S stretch at density 1


# ------------------------------------------------------------------ a job: rows on one geometry
DEFAULT = dict(form="P", fast={}, lv0={}, lv1={}, bits=None, R=0.0, end="density", gc=0.0, lc=0.0, noise=0.0, W=0.686, seed=0)


class Job:
    """rows: list of dict with keys tag and those of DEFAULT:
    form "P" | "V"; fast {electrode: a1 or [a1, a2]} (signed amplitudes at 1 and 2 THz, in units of A of the plan); lv0, lv1 {S gate: level for bit 0, 1}; bits [one per slot];
    R (ohm um, quarter) and end "density" | "pressure" (source end while fluid flows out); gc, lc (nm) side contact (mirror); noise n (0 = none), W (um), seed"""

    def __init__(self, geo, rows, npp=400, nslots=17, dec=2, Tset=TSET, hold=HOLD, wall=None, stress_at_wall=False):
        self.geo, self.B, self.npp, self.nslots, self.dec, self.Tset, self.hold = geo, len(rows), npp, nslots, dec, Tset, hold
        self.nmean = NMEAN * npp // 400                               # steps of the time mean of the speed
        self.wall = wall or ("flux" if geo.mirror else "ghost")
        self.stress_at_wall = stress_at_wall
        self.dt = TP / npp
        self.rows = rows = [dict(DEFAULT, **r) for r in rows]
        g, B, M = geo, self.B, geo.M
        for r in rows:
            assert set(r["fast"]) <= set(g.W) and set(r["lv0"]) <= set(g.sgates) and set(r["lv1"]) <= set(g.sgates), r
            assert r["form"] in "PV" and r["end"] in ("density", "pressure") and (r["gc"] == 0 or g.mirror) and (r["R"] == 0 or not g.mirror)
        col = lambda k: np.array([float(r[k]) for r in rows])
        self.R, self.gc, self.lc, self.scale, self.Wd = col("R"), col("gc"), col("lc"), col("noise"), col("W")
        self.seed = np.array([int(r["seed"]) for r in rows], dtype=np.uint64)
        self.formV = np.array([r["form"] == "V" for r in rows]); self.press = np.array([r["end"] == "pressure" for r in rows])
        # fast swings: row profiles R1 (1 THz) and R2 (2 THz); times 1 (form P) or 1/(m K) (form V)
        self.R12 = np.zeros((B, 2, M))
        for b, r in enumerate(rows):
            for e, a in r["fast"].items():
                a = [a, 0.0] if np.ndim(a) == 0 else list(a)
                s = g.share[e] * 2 * MK1 if r["form"] == "V" else 1.0
                for k in (0, 1):
                    self.R12[b, k] += a[k] * g.W[e] * s
        # slow levels: (row, slot, S gate)
        nsg = len(g.sgates)
        self.LV = np.zeros((B, nslots, 3))
        for b, r in enumerate(rows):
            bits = r["bits"] if r["bits"] is not None else [0] * nslots
            assert len(bits) == nslots
            for i, e in enumerate(g.sgates):
                v = np.array([r["lv0"].get(e, 0.0), r["lv1"].get(e, 0.0)])
                self.LV[b, :, i] = v[np.array(bits, int)]
        self.WS = np.zeros((3, M))
        for i, e in enumerate(g.sgates):
            self.WS[i] = g.W[e]
        # side contact
        self.Gc = np.array([r["gc"] * g.contact(r["lc"]) if r["gc"] else np.zeros(M) for r in rows]).reshape(B, M)
        # noise strengths without the factor sqrt(h/m) (friction, stress)
        Th = hold * self.dt
        th = THETA1 / self.Wd * self.scale ** 2
        self.th = th
        dxj = np.full(M, g.dx)
        if not g.mirror:
            dxj[1] = g.dx / 2
        self.aF = np.sqrt(2 * th[:, None] / (TAU * dxj[None] * Th))
        self.aP = np.repeat(np.sqrt(2 * th * NU0 / (TEE ** 2 * g.dx * Th))[:, None], M, 1)
        if not stress_at_wall:
            self.aP[:, [1, M - 2]] = 0.0
        else:                                                        # only to show what the wall node then holds (test 5)
            self.aP[:, [1, M - 2]] *= math.sqrt(2.0)
        self.aI = np.sqrt(2 * th[:, None] * self.Gc / (g.dx * Th))
        self.aV = np.sqrt(2 * th * (self.R / ZU) / Th)
        for a in (self.aF, self.aP, self.aI):
            a[:, [0, M - 1]] = 0.0
        self.has_noise = bool((self.scale > 0).any())
        self.nsteps = int(math.ceil((Tset + nslots * SLOT + 1.0) / self.dt))

    # -------------------------------------------------------------- time tables
    def tables(self, n0, nt):
        """for the time levels n0 ... n0 + nt - 1: c1 = E(t) sin(w0 t), c2 = E(t) sin(2 w0 t), slot index k and weight w of the levels: level = LV[k] + w (LV[k+1] - LV[k])"""
        t = (n0 + np.arange(nt)) * self.dt
        w, _ = E.window(t - self.Tset, self.nslots, S=SLOT, edge=4.0)
        c1, c2 = w * np.sin(W0 * t), w * np.sin(2 * W0 * t)
        k, sw = self.switch(t - self.Tset)
        return c1, c2, k, sw

    def switch(self, tl):
        """Part VI's edge E6: raised cosine, 6 units wide, centred 54.0 units after the start of a slot (g3_row.py, edge_w)"""
        n = self.nslots
        k = np.clip(np.floor((tl - 51.0) / SLOT), 0, max(n - 2, 0)).astype(int)
        x = np.clip((tl - (k * SLOT + 51.0)) / 6.0, 0.0, 1.0)
        return k, 0.5 * (1 - np.cos(np.pi * x)) if n > 1 else np.zeros_like(tl)

    def levels(self, n):
        """levels of the three S gates at the time level n: (B, 3)"""
        k, w = self.switch(np.array([n * self.dt - self.Tset]))
        a = self.LV[:, k[0]]
        return a + w[0] * (self.LV[:, min(k[0] + 1, self.nslots - 1)] - a)


# ------------------------------------------------------------------ random numbers: Philox 4x32-10 and a table for the normal distribution
def philox(c0, c1, c2, c3, k0, k1):
    """numpy arrays of uint32 (any shapes that fit); returns four uint32 arrays"""
    M0, M1, W0_, W1_ = np.uint64(0xD2511F53), np.uint64(0xCD9E8D57), 0x9E3779B9, 0xBB67AE85
    lo = np.uint64(0xFFFFFFFF); s32 = np.uint64(32)
    c = [np.asarray(v, dtype=np.uint64) for v in np.broadcast_arrays(c0, c1, c2, c3)]
    k0, k1 = np.asarray(k0, dtype=np.uint64), np.asarray(k1, dtype=np.uint64)
    for r in range(10):
        a, b = (k0 + np.uint64(r * W0_ & 0xFFFFFFFF)) & lo, (k1 + np.uint64(r * W1_ & 0xFFFFFFFF)) & lo
        p0, p1 = M0 * c[0], M1 * c[2]
        c = [(p1 >> s32) ^ c[1] ^ a, p1 & lo, (p0 >> s32) ^ c[3] ^ b, p0 & lo]
    return [v.astype(np.uint32) for v in c]


def normal_table():
    """1664 x 2: value at the start of a segment and slope per unit of the remainder.  v = lower 31 bits; p = (v + 1/2)/2^32; z(v) = - (inverse normal distribution at p) >= 0.
    v < 64: exact; else octave e (6 ... 30) with 64 segments"""
    z = lambda v: -ndtri((np.asarray(v, float) + 0.5) * 2.0 ** -32)
    out = np.zeros((26 * 64, 2))
    out[:64, 0] = z(np.arange(64))
    for e in range(6, 31):
        s = np.arange(65) + 64
        zz = z(s.astype(float) * 2.0 ** (e - 6))
        out[(e - 5) * 64:(e - 4) * 64, 0] = zz[:-1]
        out[(e - 5) * 64:(e - 4) * 64, 1] = (zz[1:] - zz[:-1]) / 2.0 ** (e - 6)
    return out


ZT = normal_table()


def to_normal(r):
    """uint32 -> normal random number by ZT"""
    r = r.astype(np.int64)
    v = r & 0x7FFFFFFF
    e = np.zeros(v.shape, dtype=np.int64)
    big = v >= 64
    e[big] = np.floor(np.log2(v[big].astype(float))).astype(np.int64)
    sh = np.where(big, e - 6, 0)
    idx = np.where(big, (e - 5) * 64 + ((v >> sh) & 63), v)
    rem = np.where(big, v & ((np.int64(1) << sh) - 1), 0)
    z = ZT[idx, 0] + ZT[idx, 1] * rem.astype(float)
    return np.where(r >> 31 == 1, z, -z)


def draw(seed, block, nodes):
    """(B, nodes, 4) normal numbers of the interval `block` for nodes 0 ... nodes-1 (real nodes; 0 = node 1 of the scheme): force, stress, shunt, series contact"""
    seed = np.asarray(seed, dtype=np.uint64)[:, None]
    r = philox(np.uint64(block), np.arange(nodes, dtype=np.uint64)[None], np.uint64(0), np.uint64(0), np.repeat(seed & np.uint64(0xFFFFFFFF), nodes, 1), np.repeat(seed >> np.uint64(32), nodes, 1))
    return np.stack([to_normal(v) for v in r], -1)


# ------------------------------------------------------------------ the read
class Reader:
    """phasors of a series given in pieces, exactly as g_lib.ph reads them (one period that ends at t1, mean taken off): y = Im(Z exp(i w t))"""

    def __init__(self, t1, w=None, shape=()):
        self.t1 = np.asarray(t1, float); self.w = W0 if w is None else w; self.T = 2 * math.pi / W0
        k = len(self.t1)
        self.S1 = np.zeros((k,) + shape, complex); self.S0 = np.zeros((k,) + shape); self.E1 = np.zeros(k, complex); self.n = np.zeros(k, int)

    def add(self, t, y):
        """t (nt,), y (nt, ...)"""
        for k in np.nonzero((self.t1 > t[0] - 1e-6) & (self.t1 - self.T < t[-1] + 1e-6))[0]:
            m = (t >= self.t1[k] - self.T - 1e-9) & (t < self.t1[k] - 1e-9)
            if m.any():
                e = np.exp(-1j * self.w * t[m])
                self.S1[k] += np.tensordot(e, y[m], axes=(0, 0)); self.S0[k] += y[m].sum(axis=0); self.E1[k] += e.sum(); self.n[k] += m.sum()

    def Z(self):
        n = self.n.reshape((-1,) + (1,) * (self.S1.ndim - 1)); e = self.E1.reshape(n.shape)
        return 2j * (self.S1 - self.S0 / n * e) / n


def slot_reads(nslots, Tset=TSET, tr=TR5):
    """read ends in the order (read end, slot)"""
    return np.array([Tset + j * SLOT + t for t in tr for j in range(nslots)])


if __name__ == "__main__":                                           # checks of this file alone
    r = [int(v) for v in philox(0, 0, 0, 0, 0, 0)]; f = 0xFFFFFFFF
    q = [int(v) for v in philox(f, f, f, f, f, f)]
    p = [int(v) for v in philox(0x243F6A88, 0x85A308D3, 0x13198A2E, 0x03707344, 0xA4093822, 0x299F31D0)]
    ok = r == [0x6627E8D5, 0xE169C58D, 0xBC57AC4C, 0x9B00DBD8] and q == [0x408F276D, 0x41C83B0E, 0xA20BC7C6, 0x6D5451FD] and p == [0xD16CFE09, 0x94FDCCEB, 0x5001E420, 0x24126EA1]
    print("Philox 4x32-10 against the three published test values:", "passed" if ok else "FAILED", [hex(v) for v in r + q + p])
    # moments of the table's distribution, summed over all 2^31 values
    m2 = m4 = 0.0
    cnt = np.concatenate([np.ones(64)] + [np.full(64, 2.0 ** (e - 6)) for e in range(6, 31)])
    a, b = ZT[:, 0], ZT[:, 1]
    x, w = np.polynomial.legendre.leggauss(6)
    for xi, wi in zip(x, w):
        z = a + b * (cnt * (xi + 1) / 2 - 0.5 * (cnt > 1))
        m2 += np.sum(wi / 2 * cnt * z ** 2); m4 += np.sum(wi / 2 * cnt * z ** 4)
    print("normal numbers: mean square %.6f (1), mean fourth power %.6f (3), largest %.3f" % (m2 / 2 ** 31, m4 / 2 ** 31, ZT[0, 0]))
    z = draw([700000001, 700000002], 12345, 50000)
    print("sample of 400,000: mean %.4f, mean square %.4f, fourth power %.4f; correlation of the four kinds %.4f" % (z.mean(), (z ** 2).mean(), (z ** 4).mean(), np.abs(np.corrcoef(z.reshape(-1, 4).T) - np.eye(4)).max()))
    print("theta for 1 um: %.9e (reference 8.320733548677606e-06, not used here)" % THETA1)
    for k in ("quarter", "mirror"):
        g = Geo(k)
        print(k, "N", g.N, "dx %.7f = %.4f nm" % (g.dx, g.dx * LU), "x %.6f ... %.6f" % (g.x[1], g.x[-2]), "gap nodes", int(g.gap.sum()), {e: float(np.round(v.sum() * g.dx, 5)) for e, v in g.W.items()})
    q, m = Geo("quarter"), Geo("mirror")
    h = m.N // 2 + 1
    print("right half of the mirrored arm against the quarter cell: K0 %.1e, g0 %.1e, inner gate %.1e, outer gate %.1e; left-right symmetry of K0 %s" % (
        np.abs(m.K0[h:-1] - q.K0[1:-1]).max(), np.abs(m.g0[h:-1] - q.g0[1:-1]).max(), np.abs(m.W["Si"][h:-1] - q.W["S1"][1:-1]).max(), np.abs(m.W["SoR"][h:-1] - q.W["S2"][1:-1]).max(), bool((m.K0 == m.K0[::-1]).all())))
    for lc, gc in ((50, 0.1650), (220, 0.7258)):
        p = m.contact(lc)
        print("side contact %d nm: integral on the grid %.9f; g_c from the plan's formula %.4f (plan %.4f)" % (lc, p.sum() * m.dx, 169.75 * 2 * lc * 1e-3 / (150 * 0.686), gc))
    old = [E.window(np.array([t]), 17)[0][0] for t in (0.0, 2.0, 30.0, 46.0, 47.0)]
    print("window", np.round(old, 4))
