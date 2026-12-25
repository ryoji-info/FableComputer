# -*- coding: utf-8 -*-
"""Part VI's second code for Part VII, model work, round 1 (lane B).  Array version (PyTorch), any device; the long runs use the same scheme as one kernel (cell2_gpu.py).

Scheme: Richtmyer two-step scheme of phase/code/va_h_core.py (step_RMp) as contact_fast.py of the contact test writes it (balanced force with D = h - h_ref), without drift
(J = 0 everywhere).  New here:

GEOMETRY   "quarter": 0 <= x <= L, source end at x = 0 (ideal or series contact, contact_second.py's form "density", state at x = 0 at the start and at the middle of the
           step; for rows that ask for it the form "pressure"), closed end at x = L.   "mirror": -L <= x <= L, both ends closed: the ghost cell beyond an end holds the same density and the opposite current, so the current
           at the end itself is zero; no condition on the stress; nothing is imposed at x = 0.
ELECTRODES top gate segments ("top") and S gates ("S"), each from x = a to x = b with 10-nm edges (10 to 90 %).
           Slow level on an S gate: h_s = 1 + sum of level x W(x), K and m follow; switched with Part VI's edge.
           Fast voltage on any electrode at 1 or 2 times the carrier: h_ref = h_s + E(t) [ sin(w0 t) F1(x) + sin(2 w0 t) F2(x) ],  F = sum over electrodes of amplitude x W(x) x f(x).
           Form P: f = 1.   Form V: f = share x (m K at density 1 over an S stretch) / (m K)(x, t), share 1 (top gate over S), 4/3 (top gate over the gap), 1 (S gate over its
           stretch), 0 (S gate elsewhere).
SHUNT      dh/dt + dq/dx = - G(x) phi, phi = m K (h - h_ref), G = g_c p(x), p flat over l_c with 10-nm edges and integral 1.
NOISE      fluctuation-dissipation theorem at 353 K, cell width W: random force with the friction, random stress with the viscosity, random current with the shunt, random voltage
           with the series contact.  Strengths: notes.md.  Numbers are held for 8 steps (voltage of the series contact: 32 steps).  No random stress on the faces that are closed
           ends (there it stands for half a grid cell) and on the first 10 faces (15 nm) at a source end (while fluid flows out, the form "density" of the contact law continues the
           stress from inside to x = 0, and a random stress there would do work on the cell).  What that leaves out: lin2.py, lin2_study.json.
           Generator: xorshift64* per lane, lane f = cell f and face f, first states from numpy's default_rng(seed); Box-Muller.  Same numbers on both devices.
READ       w = density at the wall that belongs to the wave.  V = m K (h_face - h_ref) - (m/h) P is the total momentum flux at the wall (h_face = h_n + (dt/dx) q_n: the density on
           the wall face that the scheme itself uses; P: the stress on that face).  At a closed end the density h_w and the stress P_w of a wave without random stress obey
                 tau_ee dP_w/dt + P_w = - nu0 dh_w/dt,      m K (h_w - h_ref) - (m/h_w) P_w = V(t);
           h_w follows from V(t) (class Wall, every 8 steps).  Without noise w = h_w - h_ref is Part VI's y = h - h_ref in the last cell.  With noise it leaves out the density that
           the random stress of the last grid cells makes there, which grows with the number of cells and is no wave (contact/ref/REPORT.md, Section 4.4: reading "pres / wave").
RECORD     every 32 steps: y = h - h_ref in the last cell (and in the first one of a mirrored arm) at the end of the block as Part VI's read takes it, and the means of y and of w
           after 8, 16, 24, 32 steps; the density at x = 0 and at the ends; largest |q/h| of all steps and cells; largest |q/h| averaged over 33 cells; smallest density; total charge.

Subagent "second" of the model work, 23 December 2026 (Claude Opus 5.6)."""
import math
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")
CODE = os.path.join(PKG, "phase", "code")
if CODE not in sys.path:
    sys.path.insert(0, CODE)
import p6core as P                                                          # noqa: E402
from va_h_core import F0, NU0_353, TAU, TEE_353, TP, W0                     # noqa: E402

LU, ZU, WT, SLOT, T0 = 576.62, 169.75, P.WT, P.SLOT, 1.0 / F0
RT = [38.864, 42.864, 46.864, 50.864, 54.864]                               # the five read ends
PK, BLK = 8, 32                                                             # steps per profile and per set of random numbers; steps per record
TC, TE, EDGE, SPAN = 54.0, 6.0, 4.0, 0.8 * SLOT                             # switching edge: centre, width; clock window: edge, length
NAV = 33                                                                    # cells of the averaged speed (49.1 nm)
CUT = 10                                                                    # faces next to a source end without random stress
MAIN = (136.056, 85.290, 136.056)
B0, B1, LCELL = 136.056, 221.346, 357.402
_G1 = P.G1(); CS, CG = _G1["C"][0], _G1["C"][1]
MK1 = P.Kclosed(1.0, CS)                                                    # m K over an S stretch at density 1
SHARE = dict(top=dict(S=1.0, gap=4.0 / 3.0), S=dict(S=1.0, gap=0.0))
S3 = math.sqrt(3.0)
# temperature in model units
HBAR, KB, TEMP = 1.054571817e-34, 1.380649e-23, 353.0
N0, VF = 1.0e16, 1.0e6
KF = math.sqrt(math.pi * N0); MSTAR = HBAR * KF / VF; SU = LU * 1e-9 / (F0 * 1e-12)       # unit of time F0 ps (0.24735 ps), unit of speed
THETA1 = KB * TEMP / (N0 * LU * 1e-9 * 1e-6 * MSTAR * SU ** 2)              # k_B T / (n0 LU W m* SU^2) for W = 1 um


# ------------------------------------------------------------------------------------------------ geometry
def edge(x, a, b):
    """1 from a to b (nm; None: beyond the end of the cell), 0 outside, 10-nm edges"""
    up = np.ones_like(x) if a is None else 0.5 * (1 + np.tanh((x - a / LU) / WT))
    return up - (0.0 if b is None else 0.5 * (1 + np.tanh((x - b / LU) / WT)))


class Geo:
    """One cell: stretches from left to right [(length nm, "S" | "gap")], x of its left end (nm), electrodes {name: ("top" | "S", a, b)}"""

    def __init__(self, kind, stretches, left, electrodes, ncell, name=""):
        assert kind in ("quarter", "mirror")
        self.kind, self.mirror, self.stretches, self.left, self.electrodes, self.name = kind, kind == "mirror", list(stretches), float(left), dict(electrodes), name
        self.n = n = int(ncell); self.length = sum(l for l, _ in stretches); self.dx = self.length / LU / n
        self.x = left / LU + (np.arange(n) + 0.5) * self.dx
        ed = left / LU + np.cumsum([l for l, _ in stretches])[:-1] / LU; idx = np.searchsorted(ed, self.x); self.what = [stretches[i][1] for i in idx]
        poly = {c: P.Kpoly(c)[0] for c in (CS, CG)}; self.C = np.array([CS if w == "S" else CG for w in self.what]); self.PC = np.stack([poly[c] for c in self.C])      # n x 11
        self.W = {k: edge(self.x, a, b) for k, (t, a, b) in electrodes.items()}
        self.share = {k: np.array([SHARE[t][w] for w in self.what]) for k, (t, a, b) in electrodes.items()}
        self.sgates = [k for k, (t, a, b) in electrodes.items() if t == "S"]

    def rest(self, lev):
        """rest density and stiffness (closed form) at the levels {S gate: level}"""
        hs = 1.0 + sum(lev.get(g, 0.0) * self.W[g] for g in self.sgates)
        return hs, np.array([P.Kclosed(h, c) for h, c in zip(hs, self.C)])

    def m_need(self, levels):
        """steps per half carrier period that the package's rule asks for (p6core.dt_for, no drift)"""
        c = max(math.sqrt(float((k * h).max())) for h, k in (self.rest(l) for l in levels))
        return int(math.ceil(TP / min(0.4 * self.dx / (1.2 * c), 0.5 * TEE_353)))


def quarter(ncell=240, st=MAIN):
    b0, b1 = st[0], st[0] + st[1]
    return Geo("quarter", list(zip(st, ("S", "gap", "S"))), 0.0, dict(T=("top", None, None), Ss=("S", None, b0), Sd=("S", b1, None)), ncell, "main cell")


def mirror(ncell=480, st=MAIN):
    """two cells of the stretches st (source side first) joined at x = 0"""
    b0, b1, L = st[0], st[0] + st[1], sum(st)
    return Geo("mirror", list(zip(st[::-1] + st, ("S", "gap", "S", "S", "gap", "S"))), -L,
               dict(TL=("top", None, 0.0), TR=("top", 0.0, None), Si=("S", -b0, b0), SoL=("S", None, -b1), SoR=("S", b1, None)), ncell, "two main cells")


# ------------------------------------------------------------------------------------------------ time
def burst(t):
    """Part VI's clock window: raised-cosine edges of 4 units, 0.8 of the slot"""
    x = t - np.floor(t / SLOT) * SLOT
    e = np.where(x < EDGE, x, np.where(x > SPAN - EDGE, SPAN - x, EDGE))
    return np.where((x >= 0) & (x < SPAN), 0.5 * (1 - np.cos(math.pi * e / EDGE)), 0.0)


def edge_of(t, nl):
    """level index before and after the last edge that has begun, and how far it is (0 to 1): edge from slot j-1 to slot j centred at (j-1) SLOT + 54, 6 wide"""
    k = np.floor((t - TC + 0.5 * TE) / SLOT) + 1
    e = 0.5 * (1 - np.cos(math.pi * np.clip(((t - TC) - (k - 1) * SLOT + 0.5 * TE) / TE, 0.0, 1.0)))
    ki, kp = np.clip(k, 0, nl).astype(np.int64), np.clip(k - 1, 0, nl).astype(np.int64)
    early = t < TC - 0.5 * TE
    return np.where(early, 0, kp), np.where(early, 0, ki), np.where(early, 0.0, e)


# ------------------------------------------------------------------------------------------------ random numbers
M12, M27, M32, MUL = (1 << 52) - 1, (1 << 37) - 1, (1 << 32) - 1, 2685821657736338717


def lanes(seed, n):
    """first states of n lanes"""
    return np.random.default_rng(int(seed)).integers(1, 2 ** 63 - 1, size=n, dtype=np.int64)


def normals(X):
    """advance the states X in place and return two independent normal numbers per lane"""
    X.bitwise_xor_((X >> 12) & M12); X.bitwise_xor_(X << 25); X.bitwise_xor_((X >> 27) & M27)
    o = X * MUL
    u1, u2 = (((o >> 32) & M32).double() + 0.5) / 4294967296.0, ((o & M32).double() + 0.5) / 4294967296.0
    r, a = torch.sqrt(-2.0 * torch.log(u1)), 2 * math.pi * u2
    return r * torch.cos(a), r * torch.sin(a)


# ------------------------------------------------------------------------------------------------ rows
def row(levels, fast=(), form="P", R=0.0, gc=0.0, lc=0.0, W=None, seed=None, end="density", **info):
    """levels {S gate: [level per slot]}; fast [(electrode, 1 or 2 times the carrier, amplitude with sign)]; R of the series contact (quarter, ohm um); gc, lc (nm) of the
    shunt (mirror); W: cell width in um for thermal noise, None without noise; end: source end of a quarter cell while fluid flows out, "density" (the contact test's main form:
    m K (h - H0) = - Z q) or "pressure" (its pressure form: K h^2/2 - P = K H^2/2 with H = H0 - Z q/(m K))"""
    assert form in ("P", "V") and (W is None) == (seed is None) and end in ("density", "pressure")
    return dict(levels={k: list(v) for k, v in levels.items()}, fast=[tuple(f) for f in fast], form=form, R=float(R), gc=float(gc), lc=float(lc), W=W, seed=seed, end=end, info=info)


class Tables:
    """What both versions of the code need of a batch, as numpy arrays"""

    def __init__(self, geo, rows, m=1751, nslot=None):
        self.geo, self.rows, self.m, self.dt = geo, rows, int(m), TP / m
        B, n = len(rows), geo.n; self.B, self.n = B, n
        self.nl = nl = nslot or max(len(v) for r in rows for v in r["levels"].values()); G = len(geo.sgates)
        self.L = np.zeros((B, G, nl + 1))
        for i, r in enumerate(rows):
            assert set(r["levels"]) <= set(geo.sgates), r["levels"]
            for g, name in enumerate(geo.sgates):
                v = (r["levels"].get(name) or [0.0])[:nl]; self.L[i, g, :len(v)] = v; self.L[i, g, len(v):] = v[-1]
        every = {tuple(self.L[i, :, k]) for i in range(B) for k in range(nl + 1)}
        self.m_need = geo.m_need([dict(zip(geo.sgates, v)) for v in every])
        if self.m < self.m_need:
            raise SystemExit("time step too long: m %d, needed %d" % (self.m, self.m_need))
        self.WG = np.stack([geo.W[g] for g in geo.sgates])
        self.GP, self.GV = np.zeros((2, B, n)), np.zeros((2, B, n))                                       # [harmonic][row][cell]
        for i, r in enumerate(rows):
            for name, k, amp in r["fast"]:
                assert k in (1, 2) and name in geo.electrodes, r["fast"]
                if r["form"] == "P":
                    self.GP[k - 1, i] += amp * geo.W[name]
                else:
                    self.GV[k - 1, i] += amp * geo.W[name] * geo.share[name] * MK1
        self.any2 = bool(np.any(self.GP[1]) or np.any(self.GV[1]))
        self.Z = np.array([r["R"] / ZU for r in rows]); self.th = np.array([0.0 if r["W"] is None else THETA1 / r["W"] for r in rows]); self.noise = bool(np.any(self.th > 0))
        self.G = np.zeros((B, n)); self.i0, self.i1 = 0, 0
        assert geo.mirror or not any(r["gc"] for r in rows); assert not geo.mirror or not any(r["R"] for r in rows)
        for i, r in enumerate(rows):
            if r["gc"]:
                l = r["lc"] / LU; p = 0.5 * (np.tanh((geo.x + l / 2) / WT) - np.tanh((geo.x - l / 2) / WT)) / l; p[p * l < 1e-12] = 0.0
                self.G[i] = r["gc"] * p
        if np.any(self.G):
            on = np.where(self.G.any(0))[0]; self.i0, self.i1 = int(on[0]), int(on[-1]) + 1
        self.lan = np.stack([lanes(r["seed"], n + 1) if r["W"] is not None else np.ones(n + 1, np.int64) for r in rows])
        self.scut = 0 if geo.mirror else CUT; self.pres = np.array([r["end"] == "pressure" for r in rows]); assert not (geo.mirror and self.pres.any())
        # near an end of the cell nothing of the gates may change (the end is computed with the values of the last cell)
        for w in list(geo.W.values()) + [geo.share[k] for k in geo.share]:
            assert abs(w[0] - w[2]) < 1e-12 and abs(w[-1] - w[-3]) < 1e-12

    def times(self, nblock):
        """clock at the half steps, second harmonic, and the state of the switching edge per 8 steps"""
        t = np.arange(2 * nblock * BLK + 2) * (0.5 * self.dt); E = burst(t)
        s1 = E * np.sin(W0 * t); s2 = E * np.sin(2 * W0 * t)
        tc = (np.arange(nblock * (BLK // PK)) * PK + 0.5) * self.dt
        return s1, s2, edge_of(tc, self.nl)


class Wall:
    """Density of the wave at a closed end from the total momentum flux there (READ above), trapezoidal rule with the time step 8 dt.  G = tau_ee P_w + nu0 h_w, dG/dt = - P_w."""

    def __init__(self, h, dt):
        self.D = PK * dt; self.k = self.D / (2 * TEE_353); self.P, self.G = torch.zeros_like(h), NU0_353 * h.clone()

    def read(self, h, dh, P_, href, K):
        """h, P_: density of the last cell and stress on the wall face; dh = +-(dt/dx) q; returns h_w - h_ref"""
        nu = NU0_353 / (1 + self.k); al = (self.G - 0.5 * self.D * self.P) / (1 + self.k)
        b = K * (h + dh) - P_ / h - nu / TEE_353                                                           # K h_ref + V/m - nu/tau_ee
        w = (b + torch.sqrt(b * b + 4 * K * al / TEE_353)) / (2 * K)
        self.P = (al - nu * w) / TEE_353; self.G = al + nu * self.k * w
        return w - href


class Cell2:
    """The array version.  branch: None, or "in" | "out" to hold the condition of one flow direction at the source end (for the linear analysis at rest only)"""

    def __init__(self, geo, rows, dev="cpu", m=1751, nslot=None, branch=None):
        self.T = tb = Tables(geo, rows, m, nslot); self.geo, self.dev, self.branch = geo, dev, branch
        f8 = torch.float64; T = lambda a: torch.tensor(np.asarray(a, float), dtype=f8, device=dev)
        B, n = tb.B, tb.n; self.B, self.n, self.dt = B, n, tb.dt
        self.r, self.fr, self.k = tb.dt / geo.dx, tb.dt / TAU, NU0_353 / TEE_353; self.cm, self.kk = 1.0 - tb.dt / TEE_353, 0.5 * tb.dt * self.k / geo.dx
        self.L, self.WG, self.PC, self.GP, self.GV, self.G, self.Z = T(tb.L), T(tb.WG), T(geo.PC), T(tb.GP), T(tb.GV), T(tb.G), T(tb.Z)
        z = lambda *s: torch.zeros(*s, dtype=f8, device=dev)
        self.Hx, self.Qx, self.Ux, self.Fh, self.Fq, self.Pf, self.Hsum = z(B, n + 2), z(B, n + 2), z(B, n + 2), z(B, n + 1), z(B, n + 1), z(B, n + 1), z(B, n + 1)
        self.h, self.q = self.Hx[:, 1:n + 1], self.Qx[:, 1:n + 1]
        self.pres = torch.tensor(tb.pres, device=dev); self.any_pres = bool(tb.pres.any()); self.zero = z(B); self.v = z(B); self.th = T(tb.th); self.X = torch.tensor(tb.lan, device=dev)
        self.shunt = bool(np.any(tb.G)); self.i0, self.i1 = tb.i0, tb.i1
        self.um, self.uf, self.low, self.shq = z(B), z(B), torch.full((B,), math.inf, dtype=f8, device=dev), z(B)
        self._coef(0, 0, 0.0); self.h.copy_(self.c["Hs"]); self._ghosts()
        self.wr, self.wl = Wall(self.h[:, -1], self.dt), Wall(self.h[:, 0], self.dt)

    def _ghosts(self):
        n = self.n
        self.Hx[:, 0].copy_(self.Hx[:, 1]); self.Hx[:, n + 1].copy_(self.Hx[:, n]); torch.neg(self.Qx[:, 1], out=self.Qx[:, 0]); torch.neg(self.Qx[:, n], out=self.Qx[:, n + 1])
        torch.div(self.Qx, self.Hx, out=self.Ux); torch.add(self.Hx[:, 1:], self.Hx[:, :-1], out=self.Hsum)

    def _coef(self, kp, ki, e):
        """everything that depends on the slow levels alone (every 8 steps)"""
        lev = self.L[:, :, kp] + (self.L[:, :, ki] - self.L[:, :, kp]) * e
        Hs = 1.0 + lev @ self.WG; x = Hs - 1.0; K = torch.zeros_like(Hs)
        for j in range(self.PC.shape[1]):
            K = K * x + self.PC[:, j]
        ext = lambda a: torch.cat([a[:, :1], a, a[:, -1:]], 1); up, lo = slice(1, None), slice(None, -1)
        Hx, Kx = ext(Hs), ext(K); lm = 0.5 * torch.log(Hx); m = torch.sqrt(Hs); mK = m * K
        hh, kh, dK, dl = 0.5 * (Hx[:, up] + Hx[:, lo]), 0.5 * (Kx[:, up] + Kx[:, lo]), Kx[:, up] - Kx[:, lo], lm[:, up] - lm[:, lo]
        F = [ext(self.GP[i] + self.GV[i] / mK) for i in range(2 if self.T.any2 else 1)]
        self.c = dict(Hs=Hs, K=K, m=m, Hsx=Hx, hh=hh, ck=0.5 * kh, cl=0.5 * dl, cK=0.5 * dK, ek=0.25 * (kh[:, up] + kh[:, lo]), el=0.25 * (dl[:, up] + dl[:, lo]), eK=0.5 * (kh[:, up] - kh[:, lo]),
                      Fx=F, Ff=[0.5 * (f[:, up] + f[:, lo]) for f in F], hs0=Hs[:, 0], K0=K[:, 0], mK=mK[:, 0], K2=0.5 * K[:, 0], cG=-0.5 * self.dt * self.G * mK)

    def _draw(self, first):
        """random increments per step, for the next 8 steps"""
        n, c, dt, dx, th = self.n, self.c, self.dt, self.geo.dx, self.th[:, None]
        z1, z2 = normals(self.X); g = 2 * th * dt / (dx * PK)
        self.nf = torch.sqrt(g * self.h / (c["m"] * TAU)) * z1[:, :n]
        self.ns = torch.sqrt(g * NU0_353 / TEE_353 ** 2 * 0.5 * self.Hsum[:, 1:n] / torch.sqrt(c["hh"][:, 1:n])) * z2[:, 1:n]
        self.ns[:, :self.T.scut] = 0.0
        if self.shunt:                                                      # a second number from the lanes under the contact of the row
            on = self.G[:, self.i0:self.i1] > 0; X = self.X[:, self.i0:self.i1]; Y = X.clone(); y1, _ = normals(Y); self.X[:, self.i0:self.i1] = torch.where(on, Y, X)
            self.nh = torch.sqrt(g * self.G[:, self.i0:self.i1]) * y1
        if first and not self.geo.mirror:
            self.v = torch.sqrt(2 * self.th * self.Z / (BLK * dt)) * z1[:, n]

    def _waves(self, hi, qi):
        """speeds of the waves at x = 0 and what follows from them (contact_fast.py)"""
        c, k = self.c, self.k; u = qi / hi; u2 = u * u
        D = torch.addcmul(k - u2, c["K0"], hi); X = torch.add(D, u2, alpha=4.0 / 3.0); sX = torch.sqrt(X)
        w = torch.acos(S3 * u * (torch.add(D, u2, alpha=8.0 / 9.0) - 1.5 * k) / (X * sX)).div_(3.0)
        co, si = torch.cos(w), torch.sin(w); m = u * (2.0 / 3.0)
        l = torch.addcmul(m, sX, co, value=2.0 / S3); lg = l * torch.addcmul(m, sX, torch.add(si, co, alpha=1.0 / S3), value=-1.0)
        ku = k * u; su = -ku / lg; Pl = ku / l - k
        A1 = torch.addcmul(c["mK"], self.Z, l); rho = torch.addcmul(c["mK"], self.Z, su).div_(A1)
        return l, su, Pl, A1, rho, Pl * rho + k + lg

    def _end(self, H0, hi, qi, Pi, w):
        """state at x = 0 from the inside state and the contact law; v: the random voltage of the contact"""
        l, su, Pl, A1, rho, den = w; c = self.c
        a = (c["mK"] * (H0 - hi) - self.Z * qi + self.v).div_(A1); d = a
        if self.any_pres:                                                   # Newton's search, as contact_second.py has it, with the random voltage
            K0, mK = c["K0"], c["mK"]
            for _ in range(4):
                hh = hi + d; H = H0 - (self.Z * (qi + l * d) - self.v) / mK; d = d - (0.5 * K0 * (hh * hh - H * H) - Pi - Pl * d) / (K0 * hh - Pl + K0 * H * self.Z * l / mK)
            d = torch.where(self.pres, d, a)
        Po = torch.addcmul(Pi, Pl, a); inn = qi > 0 if self.branch is None else torch.full_like(qi, self.branch == "in", dtype=torch.bool); o = self.zero
        b = torch.where(inn, Po / den, o); a = torch.addcmul(a, rho, b, value=-1.0)
        if self.any_pres:
            a = torch.where(inn, a, d); Po = Pi + Pl * d
        return hi + a + b, torch.addcmul(torch.addcmul(qi, l, a), su, b), torch.where(inn, o, Po)

    def step(self, a0, a1, noise, b0=0.0, b1=0.0):
        """one time step; a0, a1: clock (1 THz) at its start and its middle, b0, b1: the same at 2 THz"""
        c, r, n = self.c, self.r, self.n; h, q, Hx, Qx, Ux, Fh, Fq, Pf, A = self.h, self.q, self.Hx, self.Qx, self.Ux, self.Fh, self.Fq, self.Pf, self.Hsum
        up, lo = slice(1, None), slice(None, -1); two = self.T.any2; q4 = not self.geo.mirror
        if q4:                                                              # first state at x = 0: from the start of the step
            hi, qi, Pi = torch.lerp(h[:, 1], h[:, 0], 1.5), torch.lerp(q[:, 1], q[:, 0], 1.5), torch.lerp(Pf[:, 2], Pf[:, 1], 2.0)
            w = self._waves(hi, qi); H0 = c["hs0"] + a0 * c["Fx"][0][:, 0]
            if two:
                H0 = H0 + b0 * c["Fx"][1][:, 0]
            hb, qb, Pb = self._end(H0, hi, qi, Pi, w)
        # ---- values on the faces at the middle of the step
        D = torch.sub(Hx, c["Hsx"]).sub_(c["Fx"][0], alpha=a1)
        if two:
            D.sub_(c["Fx"][1], alpha=b1)
        t = (D[:, up] - D[:, lo]).addcmul_(D[:, up] + D[:, lo], c["cl"]).mul_(A).mul_(c["ck"])
        D.mul_(Hx); t.addcmul_(D[:, up] + D[:, lo], c["cK"])
        W = Qx * Ux; t.add_(W[:, up]).sub_(W[:, lo])
        torch.add(Qx[:, up], Qx[:, lo], out=Fq); Fq.mul_(0.5 - 0.25 * self.fr).add_(t, alpha=-0.5 * r)
        torch.sub(Qx[:, up], Qx[:, lo], out=t); torch.add(A, t, alpha=-r, out=Fh); Fh.mul_(0.5)
        if q4:
            Fh[:, 0].copy_(hb); Fq[:, 0].copy_(qb)
        else:
            Fq[:, 0].zero_()
        Fq[:, n].zero_()
        # ---- the full step
        D = torch.sub(Fh, c["hh"]).sub_(c["Ff"][0], alpha=a1)
        if two:
            D.sub_(c["Ff"][1], alpha=b1)
        S = Fh[:, up] + Fh[:, lo]; sD = D[:, up] + D[:, lo]
        t = (D[:, up] - D[:, lo]).addcmul_(sD, c["el"]).mul_(S).mul_(c["ek"])
        D.mul_(Fh); t.addcmul_(D[:, up] + D[:, lo], c["eK"])
        W = (Fq * Fq).div_(Fh); t.add_(W[:, up]).sub_(W[:, lo])
        h.add_(Fq[:, up] - Fq[:, lo], alpha=-r); q.add_(t, alpha=-r).add_(Fq[:, up] + Fq[:, lo], alpha=-0.5 * self.fr)
        if self.shunt:
            t = sD.mul_(c["cG"])
            if noise:
                t[:, self.i0:self.i1].add_(self.nh)
            h.add_(t); self.shq.add_(t.sum(1), alpha=self.geo.dx)           # charge that has come in through the side contact
        if noise:
            q.add_(self.nf)
        if q4:                                                              # second state at x = 0: at the middle of the step; the first cell is corrected for it
            hm = torch.lerp(hi, torch.lerp(h[:, 1], h[:, 0], 1.5), 0.5); qm = torch.lerp(qi, torch.lerp(q[:, 1], q[:, 0], 1.5), 0.5)
            qm.add_(torch.add(Pf[:, 1] + 0.5 * Pi, Pb, alpha=-1.5), alpha=0.5 * r); H0 = c["hs0"] + a1 * c["Fx"][0][:, 0]
            if two:
                H0 = H0 + b1 * c["Fx"][1][:, 0]
            h2, q2, P2 = self._end(H0, hm, qm, Pi, self._waves(hm, qm))
            dq, dh = q2 - qb, h2 - hb; dF = (q2 * q2 / h2 - qb * qb / hb).addcmul_(dh * (h2 + hb), c["K2"])
            h[:, 0].add_(dq, alpha=r); q[:, 0].add_(dF, alpha=r).add_(dq, alpha=-0.5 * self.fr); Pf[:, 0].copy_(P2)
            torch.maximum(self.uf, (q2 / h2).abs_(), out=self.uf)
        # ---- viscous stress, ghost cells, extremes
        q.add_(Pf[:, up] - Pf[:, lo], alpha=r); self._ghosts()
        Pf.mul_(self.cm).addcmul_(A, Ux[:, up] - Ux[:, lo], value=self.kk)
        if noise:
            Pf[:, 1:n].add_(self.ns)
        torch.maximum(self.um, Ux[:, 1:n + 1].abs().amax(1), out=self.um); torch.minimum(self.low, h.amin(1), out=self.low)

    def sample(self, a, b, am, bm):
        """y = h - h_ref in the last and in the first cell (a, b: clock now), and the density of the wave at the two ends (am, bm: clock half a step later, the time of h_face)"""
        c = self.c; two = self.T.any2
        swing = lambda i, u, v: u * c["Fx"][0][:, i] + (v * c["Fx"][1][:, i] if two else 0.0)
        y = [self.h[:, i] - c["Hs"][:, i] - swing(i, a, b) for i in (-1, 0)]
        w = [x.read(self.h[:, i], s * self.r * self.q[:, i], self.Pf[:, i], c["Hs"][:, i] + swing(i, am, bm), c["K"][:, i]) for x, i, s in ((self.wr, -1, 1.0), (self.wl, 0, -1.0))]
        return y + w

    def record(self):
        n, u = self.n, self.Ux[:, 1:self.n + 1]; S = torch.cat([self.zero[:, None], torch.cumsum(u, 1)], 1); us = ((S[:, NAV:] - S[:, :-NAV]) / NAV).abs().amax(1)
        mid = 0.5 * (self.h[:, n // 2 - 1] + self.h[:, n // 2]) if self.geo.mirror else 1.5 * self.h[:, 0] - 0.5 * self.h[:, 1]
        return us, mid, self.h[:, -1].clone(), self.h[:, 0].clone(), self.h.sum(1) * self.geo.dx

    def run(self, tend, log=None):
        nb = int(math.ceil(tend / (BLK * self.dt))); s1, s2, (kp, ki, ee) = self.T.times(nb); np_ = BLK // PK
        o = {k: np.zeros((nb, self.B)) for k in NAMES}; self.noise = noise = self.T.noise; tic = time.time(); last = None
        for ib in range(nb):
            self.um.zero_(); self.low.fill_(math.inf); Y = [0.0] * 4
            for j in range(np_):
                i = ib * np_ + j; now = (int(kp[i]), int(ki[i]), float(ee[i]))
                if now != last:
                    self._coef(*now); last = now
                if noise:
                    self._draw(j == 0)
                for s in range(i * PK, (i + 1) * PK):
                    self.step(float(s1[2 * s]), float(s1[2 * s + 1]), noise, float(s2[2 * s]), float(s2[2 * s + 1]))
                y = self.sample(float(s1[2 * s + 2]), float(s2[2 * s + 2]), float(s1[2 * s + 3]), float(s2[2 * s + 3])); Y = [p + v / np_ for p, v in zip(Y, y)]
            us, mid, hr, hl, ch = self.record()
            for k, v in zip(NAMES, (y[0], Y[0], y[1], Y[1], Y[2], Y[3], mid, hr, hl, self.um, us, self.low, ch)):
                o[k][ib] = v.cpu().numpy()
            if log and ib % max(1, nb // 10) == 0:
                log("   %3.0f %%, %.0f s" % (100.0 * ib / nb, time.time() - tic))
        fin = (torch.isfinite(self.h).all(1) & torch.isfinite(self.q).all(1)).cpu().numpy()
        return dict(o, t=(np.arange(nb) + 1) * BLK * self.dt, dt=self.dt, finite=fin, x0speed=self.uf.cpu().numpy(), seconds=time.time() - tic, nsteps=nb * BLK, through_contact=self.shq.cpu().numpy())


NAMES = ("yr", "yr_mean", "yl", "yl_mean", "wr_mean", "wl_mean", "mid", "hr", "hl", "umax", "uav", "low", "charge")
KEY = dict(cell=("yr_mean", "yl_mean"), wave=("wr_mean", "wl_mean"), part6=("yr", "yl"))      # the three reads: (right end, left end)


# ------------------------------------------------------------------------------------------------ reading
def fit(t, Y, t0, t1):
    """least squares (constant, 1 THz, 2 THz) on t0 <= t < t1, as va_h_core.fitZ with two harmonics; Y [time][row]; phasors at 1 THz and at 2 THz, y = Im(Z exp(i w t))"""
    k = (t >= t0) & (t < t1); tt = t[k]; A = np.stack([np.ones_like(tt)] + [f(j * W0 * tt) for j in (1, 2) for f in (np.sin, np.cos)], 1)
    y = Y[k]; bad = ~np.isfinite(y).all(0); c = np.linalg.lstsq(A, np.where(bad, 0.0, y), rcond=None)[0]; c[:, bad] = np.nan
    return c[1] + 1j * c[2], c[3] + 1j * c[4]


def mean_read(key, t, dt, j=1):
    """times that belong to the recorded values of res[key], and the factor by which a mean over the samples after 8, 16, 24, 32 steps is too small at j times the carrier"""
    if not key.endswith("_mean"):
        return t, 1.0
    d = 0.5 * PK * dt * j * W0; q = BLK // PK
    return t - 0.5 * (BLK - PK) * dt + (0.5 * dt if key.startswith("w") else 0.0), math.sin(q * d) / (q * math.sin(d))


def phasors(res, key, nslot, slots=None):
    """[row][slot][read end], phasor at 1 THz of res[key]"""
    t, f = mean_read(key, res["t"], res["dt"]); Y = res[key]; out = np.full((Y.shape[1], nslot, len(RT)), np.nan, complex)
    for s in (range(nslot) if slots is None else slots):
        for j, e in enumerate(RT):
            b = s * SLOT + e; out[:, s, j] = fit(t, Y, b - T0, b)[0] / f
    return out


def save(path, obj):
    P.save_json(path, obj)


log = P.log
