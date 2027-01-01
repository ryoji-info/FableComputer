# -*- coding: utf-8 -*-
"""Part VIII, model work, round 1, first code: the set-up.  Made by make8.py from cell4.py of Part VII's round 3 on 27 December 2026.  Used by sim8.py (reference) and fast8.py (fast), both on the processor.
New in Part VIII: the clock factor of a slot (row key g: one real number per slot; the fast voltages of slot k are g[k] times the nominal ones; None = 1 in every slot).  With g = None everything is as in round 3.
Round 3's head:
New in round 3: levels between the bits (row key lam), the clock that ends before the end of the arm and the strip read (Cell: strip, slit in nm; reads S, Sr, Sl of finish).  With strip = 0 and lam = None everything is as in round 2.
Taken over from round 1 (..\\..\\model\\first: cellmodel.py, cell2.py) in this file: grid, gate windows, slot, window, switching edge, generator of random numbers, the reader of phasors.
New: graphene's own law beside the model's, any stack with a 10-nm edge of K, levels and voltages on any electrode, exchange at the side contact, smoothed noise, friction time per row, the read of the plan's 1.5.

Units: length 576.62 nm, time 0.24735 ps, density of the unbiased sheet; carrier f0 = 0.247350.

A CELL   Cell(kind, lengths, stack, N, edge)
  kind "quarter": 0 <= x <= L, source end at x = 0, closed (or drain, with a drift) at x = L; lengths = (S stretch at the source, gap, S stretch at the drain) in nm; electrodes T, S1, S2
  kind "mirror": -L <= x <= L, both ends closed; lengths = (inner S stretch of one half, gap, outer S stretch); electrodes T (both halves), TL, TR, Si, So (both), SoL, SoR
  stack (d_T, d_S, d_B) in nm; edge: width in nm (10 to 90 %) of the edges of K and of the top gate's share; 0 = sharp, with the constants of Part VI (only for the stack 5/5/5): round 1's model
A JOB    Job(cell, rows, law, ...): rows that share a cell, a law ("M" or "G"), a time step and the tables in time.  A row is a dict with the keys of ROW:
  form "P" | "V"; fast: {electrode: a | [a at 1 THz, a at 2 THz]} or [{"electrode", "THz", "a", "phase_deg"}, ...]: voltage a E(t) sin(n w0 t + phase)
  lv0, lv1: {electrode: level} for bit 0 and bit 1; bits: one per slot (None: all 0);  tau: friction time;  J: drift (quarter);  R: resistance in the path at the source end (ohm um, quarter); end "density" | "pressure"
  gc, lc: side contact (mirror), lc in nm; kappa: exchange;  noise: scale (0 = none), W: width in um, seed"""
import math
import os

import numpy as np
from scipy.special import ndtri

HERE = os.path.dirname(os.path.abspath(__file__))
LU, F0 = 576.62, 0.247350
W0, TP, TC = 2 * math.pi * F0, 1 / (2 * F0), 1 / F0                  # TP half a carrier period, TC one
PS = 0.24735                                                          # ps per unit of time
NU0, TEE, ZU, VF = 0.01544, 0.3356, 169.75, 0.42896
TAU = {"85": 3.4359, "40": 1.6169}
VF2 = VF * VF
SLOT, TSET, TR5 = 58.58, 150.0, [38.864, 42.864, 46.864, 50.864, 54.864]
G10 = 9.343570619760712
WE = 10.0 / (2 * math.atanh(0.8))                                    # nm, tanh scale of a 10-nm edge
S_NM, GAP_NM = 136.056, 85.290
HOLD = 8                                                             # steps for which a random number is held (at 400 steps per half period)
CLEAR = 15.0                                                         # nm without random stress at a source end
SC = 1j * W0
_KB, _HBAR, _VF, _N0, _TEMP = 1.380649e-23, 1.054571817e-34, 1.0e6, 1.0e16, 353.0
_SU = LU * 1e-9 / (F0 * 1e-12)
THETA1 = _KB * _TEMP / (_N0 * LU * 1e-9 * 1e-6 * (_HBAR * math.sqrt(math.pi * _N0) / _VF) * _SU ** 2)      # 8.3207e-6: a cell 1 um wide

sg = lambda g: (1 + g) / np.sqrt(1 + 2 * g)
g_of = lambda d: G10 * d / 10.0


def nuh(s):
    return NU0 / (1 + s * TEE)


class Cell:
    def __init__(self, kind="mirror", lengths=(S_NM, GAP_NM, S_NM), stack=(5.0, 5.0, 5.0), N=None, edge=10.0, strip=0.0, slit=0.0):
        assert kind in ("mirror", "quarter")
        self.kind, self.mirror, self.lengths, self.stack, self.edge = kind, kind == "mirror", tuple(float(v) for v in lengths), tuple(float(v) for v in stack), float(edge)
        one = sum(self.lengths); self.strip, self.slit = float(strip), float(slit); assert self.mirror or not strip
        if N is None:
            n1 = 99 if self.lengths == (S_NM, GAP_NM, S_NM) else int(round(one / ((2 * S_NM + GAP_NM) / 99)))
            N = 2 * n1 if self.mirror else n1
        assert not self.mirror or N % 2 == 0
        self.N, self.NN = N, N + 1
        self.L = one / LU
        self.dx = (2 if self.mirror else 1) * self.L / N
        j = np.arange(self.NN)
        x = self.x = np.clip((j - N // 2) * self.dx, -self.L, self.L) if self.mirror else np.clip(j * self.dx, 0.0, self.L)
        xn = x * LU; ax = np.abs(xn)
        b0, b1 = self.b0, self.b1 = self.lengths[0], self.lengths[0] + self.lengths[1]
        up, dn = (lambda c: 0.5 * (1 + np.tanh((xn - c) / WE))), (lambda c: 0.5 * (1 - np.tanh((xn - c) / WE)))
        one_ = np.ones(self.NN)
        if self.mirror:
            self.W = dict(T=one_, TL=dn(0.0), TR=up(0.0), Si=0.5 * (1 - np.tanh((ax - b0) / WE)), SoL=dn(-b1), SoR=up(b1)); self.W["So"] = self.W["SoL"] + self.W["SoR"]
            self.gates = ("Si", "SoL", "SoR", "T")                   # the four profiles of the slow levels
            if self.strip > 0:                                       # plan 3, 1.4: the clock on each half ends strip + slit before the end of the arm (same 10-nm edge); K and the levels are unchanged
                xe = one - self.strip - self.slit; self.W["TR"] = up(0.0) - up(xe); self.W["TL"] = dn(0.0) - dn(-xe)
        else:
            self.W = dict(T=one_, S1=dn(b0), S2=up(b1)); self.gates = ("S1", "S2", None, "T")
        dT, dS, dB = self.stack
        self.gS, self.gG = g_of(1 / (1 / dT + 1 / dS)), g_of(1 / (1 / dT + 1 / (dS + dB)))
        self.tS, self.tG = (1 / dT) / (1 / dT + 1 / dS), (1 / dT) / (1 / dT + 1 / (dS + dB))
        if self.edge > 0:
            w = self.edge / 10.0 * WE
            self.f = 0.5 * (np.tanh((ax - b0) / w) - np.tanh((ax - b1) / w))
            self.cS = self.cG = 1 / sg(G10) ** 2; self.KS1 = float(self.K1(1.0, self.gS, self.cS))
        else:                                                         # round 1: sharp, constants with six digits, as in Part VI's code
            assert self.stack == (5.0, 5.0, 5.0)
            self.gS, self.gG = 2.335892654940178, 3.114523539920238
            self.f = ((ax >= b0) & (ax < b1)).astype(float); self.KS1 = 0.361032
            self.cS, self.cG = 0.361032 / sg(self.gS) ** 2, 0.430922 / sg(self.gG) ** 2
        self.rT = 1 + (self.tG / self.tS - 1) * self.f
        self.sw = self.strip_weights()                               # weights of the nodes 0, 1, 2 ... counted from an end, for the mean over the strip

    def strip_weights(self):
        """mean over the last `strip` nm of a function that is straight between the nodes: weights of the nodes counted from the end, sum 1"""
        if self.strip <= 0:
            return np.zeros(0)
        s = self.strip / (self.dx * LU); n = int(math.floor(s + 1e-9)); r = max(s - n, 0.0); w = np.zeros(n + 2); w[:n] += 0.5; w[1:n + 1] += 0.5; w[n] += r - r * r / 2; w[n + 1] += r * r / 2
        return w / s

    @staticmethod
    def K1(hs, g, c):
        return c * sg(g * np.sqrt(hs)) ** 2 / hs

    def K(self, hs):
        a = self.K1(hs, self.gS, self.cS)
        return a + (self.K1(hs, self.gG, self.cG) - a) * self.f

    def share(self, e):
        return self.rT if e[0] == "T" else np.ones(self.NN)

    def contact(self, lc):
        """p(x) of the side contact: flat over |x| <= lc/2 with 10-nm edges, integral 1"""
        assert self.mirror
        xn = self.x * LU
        return np.zeros(self.NN) if lc <= 0 else 0.5 * (np.tanh((xn + lc / 2) / WE) - np.tanh((xn - lc / 2) / WE)) / (lc / LU)

    def weights(self, sigma):
        """Gaussian weights 0 ... NX of the smoothing on this grid, cut at 4 sigma, sum over -NX ... NX = 1"""
        if sigma <= 0:
            return np.ones(1)
        d = self.dx * LU; n = int(math.ceil(4 * sigma / d - 1e-9)); k = np.arange(n + 1); w = np.exp(-0.5 * (k * d / sigma) ** 2)
        return w / (w[0] + 2 * w[1:].sum())


ROW = dict(form="V", fast={}, lv0={}, lv1={}, bits=None, lam=None, g=None, tau=TAU["85"], J=0.0, R=0.0, end="density", gc=0.0, lc=0.0, kappa=0.0, noise=0.0, W=0.686, seed=0)


def p_of(u, h):
    """momentum per carrier for the speed u at the density h (law G)"""
    return np.sqrt(h) * u * (1 - (u / VF) ** 2) ** -0.25


class Job:
    """law "M" | "G";  npp steps per half carrier period; dec: a record every dec steps; hold: steps for which random numbers are held; sigma: smoothing of the noise in nm (0 = round 1's);
    carry: leaving fluid takes its velocity, entering fluid comes at rest (False = round 1's rule);  env "slots" (Part VI's window in every slot) | "steady" (raised cosine of `ramp` units from t = 0, then constant);
    reads: ends of the read periods (absolute times); default the five read ends of every slot;  tend: end of the run"""

    def __init__(self, cell, rows, law="M", npp=400, nslots=17, dec=2, Tset=TSET, hold=None, sigma=15.0, carry=True, env="slots", ramp=6.0, reads=None, tend=None, wall=None, parts=(1, 1, 1, 1), wall_stress=False):
        assert law in "MG" and env in ("slots", "steady")
        self.NY = 7 if cell.strip > 0 else 5                          # columns of a record: V right, V left, y right, y left, h at the centre; with a strip its two means
        self.cell, self.law, self.npp, self.nslots, self.dec, self.Tset, self.sigma, self.carry, self.env, self.ramp = cell, law, npp, nslots, dec, Tset, float(sigma), carry, env, ramp
        self.hold = HOLD * npp // 400 if hold is None else hold
        self.dt = TP / npp; self.B = B = len(rows); g = cell; NN = g.NN
        self.wall = wall or ("flux" if g.mirror else "ghost")
        self.rows = rows = [dict(ROW, **r) for r in rows]
        col = lambda k: np.array([float(r[k]) for r in rows])
        self.tau, self.J, self.R, self.gc, self.kappa, self.scale, self.Wd = col("tau"), col("J"), col("R"), col("gc"), col("kappa"), col("noise"), col("W")
        self.seed = np.array([int(r["seed"]) for r in rows], dtype=np.uint64)
        self.formV = np.array([r["form"] == "V" for r in rows]); self.press = np.array([r["end"] == "pressure" for r in rows])
        for r in rows:
            assert r["form"] in "PV" and r["end"] in ("density", "pressure") and (g.mirror or r["gc"] == 0) and (not g.mirror or (r["R"] == 0 and r["J"] == 0))
        assert law == "M" or not self.press.any(), "the pressure form of the source end exists for law M only"
        # fast voltages: V = [sum_k T_k(t) RV[b, k, x]] (x m K in form P), T = E sin 1, E cos 1, E sin 2, E cos 2
        self.RV = np.zeros((B, 4, NN))
        for b, r in enumerate(rows):
            for e, n, a, ph in voltages(r["fast"]):
                assert not (g.strip > 0 and e == "T"), "with a strip the clock acts on TL and TR"
                s = a * g.W[e] * (g.share(e) * g.KS1 if r["form"] == "V" else 1.0)
                self.RV[b, 2 * (n - 1)] += s * math.cos(ph); self.RV[b, 2 * (n - 1) + 1] += s * math.sin(ph)
        self.harm = bool(self.RV[:, 1:].any())
        # slow levels (row, slot, 4)
        self.LV = np.zeros((B, nslots, 4)); self.WL = np.array([g.W[e] if e else np.zeros(NN) for e in g.gates])
        for b, r in enumerate(rows):
            if r["lam"] is not None:                                  # plan 3, 1.3: a level lambda per slot; lambda 0 and 1 give the bits' levels to the last digit
                lam = np.array(r["lam"], float); assert lam.shape == (nslots,) and (lam >= 0).all() and (lam <= 1).all()
                for f, lv in ((1 - lam, r["lv0"]), (lam, r["lv1"])):
                    for e, a in lv.items():
                        for i in ((1, 2) if e == "So" and g.mirror else (g.gates.index(e),)):
                            self.LV[b, :, i] += f * a
                continue
            bits = np.array(r["bits"] if r["bits"] is not None else [0] * nslots, int); assert len(bits) == nslots
            for v, lv in ((0, r["lv0"]), (1, r["lv1"])):
                for e, a in lv.items():
                    for i in ((1, 2) if e == "So" and g.mirror else (g.gates.index(e),)):
                        self.LV[b, bits == v, i] += a
        # clock factor of every slot (PLAN8, 1.1)
        self.GF = np.ones((B, nslots))
        for b, r in enumerate(rows):
            if r["g"] is not None:
                v = np.array(r["g"], float); assert v.shape == (nslots,) and np.isfinite(v).all(); self.GF[b] = v
        # side contact, noise
        self.Gc = np.array([r["gc"] * g.contact(r["lc"]) if r["gc"] else np.zeros(NN) for r in rows]).reshape(B, NN)
        self.Th = Th = self.hold * self.dt; self.th = th = THETA1 / self.Wd * self.scale ** 2
        self.gw = g.weights(self.sigma); self.NX = len(self.gw) - 1; assert 2 * self.NX <= NN
        dxj = np.full(NN, g.dx)
        if not g.mirror and self.sigma <= 0:
            dxj[0] = g.dx / 2                                         # round 1: the source node stands for half a cell
        self.aF = np.sqrt(2 * th[:, None] / (dxj[None] * Th)) * parts[0]                    # x sqrt((1/tau + Gamma) h/m); law G: x m/h
        self.aP = np.repeat(np.sqrt(2 * th * NU0 / (TEE ** 2 * g.dx * Th))[:, None], NN, 1) * parts[1]          # x sqrt(h/m)
        self.aI = np.sqrt(2 * th[:, None] * self.Gc / (g.dx * Th)) * parts[2]
        self.aV = np.sqrt(2 * th * (self.R / ZU) / Th) * parts[3]
        if not wall_stress:
            self.aP[:, -1] = 0.0
            if g.mirror:
                self.aP[:, 0] = 0.0
            else:
                self.aP[:, g.x * LU < CLEAR - 1e-9] = 0.0
        self.has_noise = bool((self.scale > 0).any())
        self.reads = slot_reads(nslots, Tset) if reads is None else np.asarray(reads, float); self.slot_shape = reads is None
        self.nsteps = int(math.ceil(((Tset + nslots * SLOT + 1.0) if tend is None else tend) / self.dt))

    # -------------------------------------------------------------- tables in time
    def envelope(self, t):
        if self.env == "slots":
            return window(t - self.Tset, self.nslots)
        return np.where(t <= 0, 0.0, np.where(t < self.ramp, 0.5 * (1 - np.cos(np.pi * np.clip(t, 0, self.ramp) / self.ramp)), 1.0))

    def tables(self, n0, nt):
        """for the time levels n0 ... n0 + nt - 1: the four fast tables (nt, 4), slot index k and weight w of the levels"""
        t = (n0 + np.arange(nt)) * self.dt; E = self.envelope(t)
        T = np.stack([E * np.sin(W0 * t), E * np.cos(W0 * t), E * np.sin(2 * W0 * t), E * np.cos(2 * W0 * t)], 1)
        return (T,) + self.switch(t - self.Tset)

    def slot_of(self, n0, nt):
        """index of the slot (0 ... nslots - 1) in which the time levels n0 ... n0 + nt - 1 lie; the window is closed at every change of slot and outside the slots"""
        return np.clip(np.floor(((n0 + np.arange(nt)) * self.dt - self.Tset) / SLOT), 0, self.nslots - 1).astype(int)

    def switch(self, tl):
        """Part VI's edge E6: raised cosine, 6 units wide, centred 54.0 units after the start of a slot"""
        n = self.nslots; k = np.clip(np.floor((tl - 51.0) / SLOT), 0, max(n - 2, 0)).astype(int); x = np.clip((tl - (k * SLOT + 51.0)) / 6.0, 0.0, 1.0)
        return k, 0.5 * (1 - np.cos(np.pi * x)) if n > 1 else np.zeros_like(tl)

    def levels(self, n):
        k, w = self.switch(np.array([n * self.dt - self.Tset])); a = self.LV[:, k[0]]
        return a + w[0] * (self.LV[:, min(k[0] + 1, self.nslots - 1)] - a)

    def start(self, n=0):
        """state at rest (B, 3, NN): h = h_s, flow J, no stress"""
        hs = 1.0 + self.levels(n) @ self.WL; J = self.J[:, None]
        return np.stack([hs, np.repeat(J, self.cell.NN, 1) if self.law == "M" else p_of(J / hs, hs), np.zeros_like(hs)], 1)

    # -------------------------------------------------------------- the read
    def wall_state(self, end):
        """(m, K, h_s) of the rest state per (row, slot) at the end "right" (x = L) or "left" (x = -L, or the source end)"""
        k = -1 if end == "right" else 0; g = self.cell; hs = 1.0 + self.LV @ self.WL[:, k]
        a = g.K1(hs, g.gS, g.cS); K = a + (g.K1(hs, g.gG, g.cG) - a) * g.f[k]
        return np.sqrt(hs), K, hs


def voltages(fast):
    """list of (electrode, 1 or 2 THz, amplitude, phase in rad)"""
    out = []
    if isinstance(fast, dict):
        for e, a in fast.items():
            out += [(e, n, float(v), 0.0) for n, v in enumerate([a] if np.ndim(a) == 0 else a, 1) if v]
    else:
        out = [(v["electrode"], int(v.get("THz", 1)), float(v["a"]), math.radians(v.get("phase_deg", 0.0))) for v in fast if v["a"]]
    return out


def window(t, nslots, on=0.8, edge=4.0):
    """Part VI's window: on for 0.8 of a slot with raised-cosine edges of 4 units (ha_engine.py)"""
    j = np.floor(t / SLOT); p = t - j * SLOT; T = on * SLOT
    w = np.where(p < edge, 0.5 * (1 - np.cos(np.pi * p / edge)), np.where(p < T - edge, 1.0, np.where(p < T, 0.5 * (1 + np.cos(np.pi * (p - (T - edge)) / edge)), 0.0)))
    return np.where((t < 0) | (j >= nslots), 0.0, w)


def slot_reads(nslots, Tset=TSET):
    """read ends in the order (read end, slot)"""
    return np.array([Tset + j * SLOT + t for t in TR5 for j in range(nslots)])


class Reader:
    """phasors of a series given in pieces, exactly as g_lib.ph of the package reads them (one carrier period that ends at t1, mean taken off): y = Im(Z exp(i w t))"""

    def __init__(self, t1, w=W0, shape=()):
        self.t1, self.w, self.T = np.asarray(t1, float), w, 2 * math.pi / W0; k = len(self.t1)
        self.S1, self.S0, self.E1, self.n = np.zeros((k,) + shape, complex), np.zeros((k,) + shape), np.zeros(k, complex), np.zeros(k, int)

    def wants(self, a, b):
        return bool(((self.t1 > a - 1e-6) & (self.t1 - self.T < b + 1e-6)).any())

    def add(self, t, y):
        for k in np.nonzero((self.t1 > t[0] - 1e-6) & (self.t1 - self.T < t[-1] + 1e-6))[0]:
            m = (t >= self.t1[k] - self.T - 1e-9) & (t < self.t1[k] - 1e-9)
            if m.any():
                e = np.exp(-1j * self.w * t[m]); self.S1[k] += np.tensordot(e, y[m], axes=(0, 0)); self.S0[k] += y[m].sum(axis=0); self.E1[k] += e.sum(); self.n[k] += m.sum()

    def Z(self):
        n = np.maximum(self.n, 1).reshape((-1,) + (1,) * (self.S1.ndim - 1)); e = self.E1.reshape(n.shape)
        return 2j * (self.S1 - self.S0 / n * e) / n


def clock_phasors(job, w=W0):
    """phasors, read as the records are, of the four fast tables: (read, 4)"""
    R = Reader(job.reads, w, (4,)); n = np.arange(0, job.nsteps, job.dec)
    for a in range(0, len(n), 200000):
        m = n[a:a + 200000]; R.add(m * job.dt, job.tables(m[0], m[-1] - m[0] + 1)[0][::job.dec])
    return R.Z()


def finish(job, R, w=W0):
    """phasors from a reader (frequency w) whose records are V right, V left, y right, y left, h at the centre (V = m K (h - h_ref) - (m/h_s) P):
    Z the arm's output by the read of the plan's 1.5; Z1 by round 1's read; Y Part VI's y; each with the ends right (r) and left (l); E the even part of the two ends (Z), EY (Y).  Shape (row, read end, slot) or (row, read)"""
    g = job.cell; s = 1j * w; nh = nuh(s) * s; A = R.Z(); c = clock_phasors(job, w); out = {}
    sh = (lambda a: a.reshape(len(TR5), job.nslots, *a.shape[1:])) if job.slot_shape else (lambda a: a[:, None])
    A, c = np.moveaxis(sh(A), 2, 0), sh(c)                            # A (row, read end, slot, 5); c (read end, slot, 4)
    for e, k, i in (("r", -1, 0), ("l", 0, 1)):
        m, K, hs = job.wall_state("right" if e == "r" else "left")
        if not job.slot_shape:
            m, K, hs = m[:, :1], K[:, :1], hs[:, :1]
        mK = m * K; V = np.einsum("bk,rsk->brs", job.RV[:, :, k], c) * np.where(job.formV[:, None], 1.0, mK)[:, None] * (job.GF if job.slot_shape else job.GF[:, :1])[:, None]
        a = V / mK[:, None]                                           # phasor of the swing of h_ref at this wall
        with np.errstate(all="ignore"):
            out["Z" + e] = (A[..., i] - (m / hs * nh)[:, None] * a) / (mK + m / hs * nh)[:, None]
            out["Z1" + e] = A[..., i] / (m * (K + nh))[:, None]
        out["Y" + e] = A[..., 2 + i]
    for k in ("Z", "Z1", "Y"):
        out[k] = (out[k + "r"] - out[k + "l"]) / 2 if g.mirror else out[k + "r"]
    out["E"], out["EY"], out["Zc"] = (out["Zr"] + out["Zl"]) / 2, (out["Yr"] + out["Yl"]) / 2, A[..., 4]
    if job.NY == 7:                                                   # the strip read: phasor of the mean of h - h_s over the last 60 nm of each end; S = odd part
        out["Sr"], out["Sl"] = A[..., 5], A[..., 6]; out["S"], out["SE"] = (out["Sr"] - out["Sl"]) / 2, (out["Sr"] + out["Sl"]) / 2
    return out if job.slot_shape else {k: v[:, :, 0] for k, v in out.items()}


# ------------------------------------------------------------------ random numbers (unchanged from round 1): Philox 4x32-10 and a table for the normal distribution
def philox(c0, c1, c2, c3, k0, k1):
    M0, M1, a_, b_ = np.uint64(0xD2511F53), np.uint64(0xCD9E8D57), 0x9E3779B9, 0xBB67AE85
    lo = np.uint64(0xFFFFFFFF); s32 = np.uint64(32)
    c = [np.asarray(v, dtype=np.uint64) for v in np.broadcast_arrays(c0, c1, c2, c3)]
    k0, k1 = np.asarray(k0, dtype=np.uint64), np.asarray(k1, dtype=np.uint64)
    for r in range(10):
        a, b = (k0 + np.uint64(r * a_ & 0xFFFFFFFF)) & lo, (k1 + np.uint64(r * b_ & 0xFFFFFFFF)) & lo
        p0, p1 = M0 * c[0], M1 * c[2]
        c = [(p1 >> s32) ^ c[1] ^ a, p1 & lo, (p0 >> s32) ^ c[3] ^ b, p0 & lo]
    return [v.astype(np.uint32) for v in c]


def normal_table():
    z = lambda v: -ndtri((np.asarray(v, float) + 0.5) * 2.0 ** -32)
    out = np.zeros((26 * 64, 2)); out[:64, 0] = z(np.arange(64))
    for e in range(6, 31):
        zz = z((np.arange(65) + 64).astype(float) * 2.0 ** (e - 6))
        out[(e - 5) * 64:(e - 4) * 64, 0] = zz[:-1]; out[(e - 5) * 64:(e - 4) * 64, 1] = (zz[1:] - zz[:-1]) / 2.0 ** (e - 6)
    return out


ZT = normal_table()


def to_normal(r):
    r = r.astype(np.int64); v = r & 0x7FFFFFFF; e = np.zeros(v.shape, dtype=np.int64); big = v >= 64
    e[big] = np.floor(np.log2(v[big].astype(float))).astype(np.int64)
    sh = np.where(big, e - 6, 0); idx = np.where(big, (e - 5) * 64 + ((v >> sh) & 63), v); rem = np.where(big, v & ((np.int64(1) << sh) - 1), 0)
    z = ZT[idx, 0] + ZT[idx, 1] * rem.astype(float)
    return np.where(r >> 31 == 1, z, -z)


def draw(seed, block, n):
    """(B, n, 4) normal numbers of the interval `block`: force, stress, side contact, series contact"""
    seed = np.asarray(seed, dtype=np.uint64)[:, None]
    r = philox(np.uint64(block), np.arange(n, dtype=np.uint64)[None], np.uint64(0), np.uint64(0), np.repeat(seed & np.uint64(0xFFFFFFFF), n, 1), np.repeat(seed >> np.uint64(32), n, 1))
    return np.stack([to_normal(v) for v in r], -1)


if __name__ == "__main__":                                           # checks of this file alone
    f = 0xFFFFFFFF
    print("Philox against two published test values:", [int(v) for v in philox(0, 0, 0, 0, 0, 0)] == [0x6627E8D5, 0xE169C58D, 0xBC57AC4C, 0x9B00DBD8], [int(v) for v in philox(f, f, f, f, f, f)] == [0x408F276D, 0x41C83B0E, 0xA20BC7C6, 0x6D5451FD])
    print("theta for 1 um %.9e;  dt at 400 steps %.18f" % (THETA1, TP / 400))
    for kind, ln in (("mirror", (S_NM, GAP_NM, S_NM)), ("quarter", (S_NM, GAP_NM, S_NM)), ("mirror", (255.0, 50.0, 110.0))):
        a, b = Cell(kind, ln), Cell(kind, ln, edge=0)
        print(kind, ln, "cells", a.N, "dx %.7f = %.4f nm; g %.15f %.15f; K at rest density 1: %.7f %.7f (constants 0.361032, 0.430922); shares %.6f %.6f; nodes with f between 0.01 and 0.99: %d" % (
            a.dx, a.dx * LU, a.gS, a.gG, a.K1(1.0, a.gS, a.cS), a.K1(1.0, a.gG, a.cG), a.tS, a.tG, int(((a.f > 0.01) & (a.f < 0.99)).sum())), "integral of f: %.6f, of the sharp one %.6f (gap %.6f)" % (a.f.sum() * a.dx, b.f.sum() * b.dx, (2 if a.mirror else 1) * ln[1] / LU))
        w = a.weights(15.0); k = np.arange(-len(w) + 1, len(w)); full = np.concatenate([w[:0:-1], w])
        print("   smoothing: %d numbers beyond each end; sum of the weights %.15f; standard deviation %.4f nm; sum of squares x dx = %.5f, that of a Gaussian 1/(2 sqrt(pi) sigma) = %.5f per nm" % (
            len(w) - 1, full.sum(), math.sqrt((full * k ** 2).sum()) * a.dx * LU, (full ** 2).sum() / (a.dx * LU), 1 / (2 * math.sqrt(math.pi) * 15.0)))
    for st in ((28, 6, 50), (51.22692208262582, 2.1779020149833768, 93.54516551237595), (2, 2, 2)):
        c = Cell("mirror", (250, 200, 50), st); print("stack", st, "g %.5f %.5f, K(1) %.6f %.6f, top gate's share %.5f %.5f" % (c.gS, c.gG, c.K1(1.0, c.gS, c.cS), c.K1(1.0, c.gG, c.cG), c.tS, c.tG))
    c = Cell("mirror"); p = c.contact(220.0); print("contact 220 nm: integral on the grid %.12f; g_c %.4f" % (p.sum() * c.dx, 169.75 * 2 * 0.220 / (150 * 0.686)))
