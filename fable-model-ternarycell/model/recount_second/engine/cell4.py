# -*- coding: utf-8 -*-
"""ROUND 3 (made from round 2's cell3.py by make4.py, which lists every change): the strip read and the shortened clock of PLAN3.md, 1.4.  mirror(n, st, strip=60, slit=10) is the arm A85S for A85's lengths:
K, rest state and S gates unchanged; TL and TR end strip + slit before the ends of the arm (10-nm edge); records sr, sl = mean of h - h_s over the last `strip` nm at the right and at the left end;
read "strip" in phasor() and reads() = the phasor of that mean, with no term for the clock; records ium, ilow = number of the cell with the largest speed and with the lowest density of the block
(place(o, geo): where and when a row has them).  Everything else is round 2's text:

Part VI's second code for Part VII, model work, round 2 (lane B, stage A).  Array version (PyTorch); the long runs use the same scheme as one kernel (cell3_gpu.py).

Built from round 1's cell2.py / cell2b.py (copied, not imported) with the model of PLAN2.md, section 1.

TWO LAWS (1.1), per batch
  "M"  h_t + q_x = S,   q_t + (q^2/h - P)_x + (h/m_s) phi_x = - (1/tau + Gamma)(q - h J/h_s) + u min(S, 0),    phi = m_s K (h - h_s) - V
  "G"  h_t + (h u)_x = S,   p_t + B_x = - (1/tau + Gamma)(p - p_s) + (m_s/h) P_x - p max(S, 0)/h,    B = v_F^2 (R - m_s) + E_s (h - h_s) - V,   E_s = m_s K - v_F^2/(2 m_s)
       with  z = (p/v_F)^2,  R = sqrt( (z + sqrt(z^2 + 4 h^2))/2 ):   u = p/R,   sqrt(h) G(u/v_F) = R      (the same as the plan's formula with X; no special case at p = 0)
  both tau_ee P_t + P = nu0 h u_x.
  W below is the stepped second variable: q under law M, p under law G.

SCHEME  Richtmyer's two steps.  Faces at the middle of the step:
      h* = (h_l + h_r)/2 - (dt/2dx)(q_r - q_l)
      M: q* = (q_l + q_r)/2 - (dt/2dx)[balanced force + (q^2/h)_r - (q^2/h)_l] - (dt/4)(1/tau + Gamma)_f [q_l + q_r - (h_l + h_r) J/h_sf]        (round 1's form)
      G: p* = (p_l + p_r)/2 - (dt/2dx)(B_r - B_l) - (dt/4)(1/tau + Gamma)_f [p_l + p_r - 2 p_sf]
  Full step of a cell with the face values:
      h  <- h - (dt/dx)(q*_{f+1} - q*_f) + dt S
      M: q <- q - (dt/dx)[the same force from the face values] - (dt/2)(1/tau + Gamma)[q*_f + q*_{f+1} - (h*_f + h*_{f+1}) J/h_s] + u* min(dt S, 0)
      G: p <- p - (dt/dx)(B*_{f+1} - B*_f) - (dt/2)(1/tau + Gamma)[p*_f + p*_{f+1} - 2 p_s] - (p/h)* max(dt S, 0)
      S = - G_c phi_c with phi_c from the mean of the two face values;  u* = (q*_f + q*_{f+1})/(h*_f + h*_{f+1}), (p/h)* = (p*_f + p*_{f+1})/(h*_f + h*_{f+1})
  then the stress of the step before:  M: q <- q + (dt/dx)(P_{f+1} - P_f);   G: p <- p + (dt/dx) m_s/h* (P_{f+1} - P_f);   then P on the faces with the new speeds.
  B on a face: h_s, K, V, 1/tau + Gamma = means of the two cells, m_s = sqrt(h_sf), E_s from them; so a sheet at rest stays at rest exactly.
ENDS  closed end: no current (or the drift J) at the end itself; the ghost cell holds the same density and the current 2J - q.  Under law G p* = 0 there (or p of the drift).
      source end of a quarter cell (contact_second.py, form "density"): state at x = 0 at the start and at the middle of the step from the inside state plus the waves that enter:
      m K (h - H0) = - Z (q - J) + v at all times, and no stress while fluid flows in.  Wave speeds l from  l^3 - 2 c l^2 - (A + k' - c^2) l + k' u = 0:
      law M  c = u, A = K h, k' = k = nu0/tau_ee;     law G  c = (dq/dh at fixed p) = u/(2 - b^2), A = q_p B_h, k' = q_p m_s k/h,
      q_p = 2 sqrt(h)(1 - b^2)/(G (2 - b^2)), B_h = v_F^2/(sqrt(h) G^3 (2 - b^2)) + E_s.  A wave has dq = l dh, dP = k (u/l - 1) dh.  p at x = 0 follows from h and q there.
EDGES (1.3)  K = K_S + (K_gap - K_S) f(x), top gate's share ratio r_T = 1 + (t_gap/t_S - 1) f(x), f with 10-nm tanh edges (k_edge = 10) or a step (k_edge = 0: round 1).
STACK        (d_T, d_S, d_B) in nm.   LEVELS on S gates, and "T" = shift of the rest density under the whole top gate.
FAST VOLTAGE (electrode, 1 or 2 times the carrier, amplitude, phase in degrees):  E(t) a sin(k w0 t + phase) W_e(x), form P or V.
CONTACT (1.2) g_c p(x), kappa: Gamma = kappa G_c v_F^2/(2 m_s); carry: what leaving and entering fluid carries.
NOISE (1.4)  white numbers smoothed with a Gaussian of sigma nm (0: round 1's noise), raw numbers 4 sigma beyond each end, times the local strength; held for 8 steps
             (series contact: 32 steps).  The rule of 1.2 for what S carries uses the systematic current - G_c phi_c only, not the random current: its effect on the momentum is in Gamma.
READ (1.5)   from the means of h_face - h_ref and of P on the wall face; see phasor().
Subagent "second" of round 2, 24 December 2026 (Claude Opus 5.6)."""
import math
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "fable-model-driftgate")
CODE = os.path.join(PKG, "phase", "code")
if CODE not in sys.path:
    sys.path.insert(0, CODE)
import p6core as P                                                          # noqa: E402
from va_h_core import F0, NU0_353 as NU0, TAU, TEE_353 as TEE, TP, W0       # noqa: E402

LU, ZU, WT, SLOT, T0 = 576.62, 169.75, P.WT, P.SLOT, 1.0 / F0
VF = 0.42896                                                                # Fermi velocity in model units (plan2_values.json)
VF2 = VF * VF
TAUS = {"85": TAU, "40": 1.6169}
RT = [38.864, 42.864, 46.864, 50.864, 54.864]                               # the five read ends
PK, BLK = 8, 32                                                             # steps per profile and per set of random numbers; steps per record
TC, TE, EDGE, SPAN = 54.0, 6.0, 4.0, 0.8 * SLOT                             # switching edge: centre, width; clock window: edge, length
RAMP = 6.0                                                                  # switching-on of a steady voltage
MAIN = (136.056, 85.290, 136.056)
G10 = 9.343570619760712
S3 = math.sqrt(3.0)
KV = NU0 / TEE
HBAR, KB, TEMP = 1.054571817e-34, 1.380649e-23, 353.0
N0, VFSI = 1.0e16, 1.0e6
KF = math.sqrt(math.pi * N0); MSTAR = HBAR * KF / VFSI; SU = LU * 1e-9 / (F0 * 1e-12)
THETA1 = KB * TEMP / (N0 * LU * 1e-9 * 1e-6 * MSTAR * SU ** 2)              # k_B T / (n0 LU W m* SU^2) for W = 1 um
NUS = NU0 * 1j * W0 / (1 + 1j * W0 * TEE)                                   # nu^ s at the carrier


# ------------------------------------------------------------------------------------------------ stiffness and stack
def g_of(d):
    return G10 * d / 10.0


_S10 = (1 + G10) / math.sqrt(1 + 2 * G10)


def K_of(h, g):
    """K(h_s, g) = [ s(g sqrt(h_s)) / s(9.3436) ]^2 / h_s,  s(g) = (1 + g)/sqrt(1 + 2 g)"""
    x = g * h ** 0.5
    return (1 + x) ** 2 / ((1 + 2 * x) * _S10 ** 2 * h)


class Stack:
    def __init__(self, dT=5.0, dS=5.0, dB=5.0):
        self.d = (float(dT), float(dS), float(dB)); a, b, c = 1.0 / dT, 1.0 / dS, 1.0 / (dS + dB)
        self.gS, self.gG = g_of(1 / (a + b)), g_of(1 / (a + c)); self.tS, self.tG = a / (a + b), a / (a + c); self.KS1 = K_of(1.0, self.gS)


# ------------------------------------------------------------------------------------------------ geometry
def edge(x, a, b):
    """1 from a to b (nm; None: beyond the end of the cell), 0 outside, 10-nm edges (10 to 90 %)"""
    up = np.ones_like(x) if a is None else 0.5 * (1 + np.tanh((x - a / LU) / WT))
    return up - (0.0 if b is None else 0.5 * (1 + np.tanh((x - b / LU) / WT)))


class Geo:
    """One cell: stretches from left to right [(length nm, "S" | "gap")], x of its left end (nm), electrodes {name: ("top" | "S", a, b)}, stack, width of the edge of K (10 or 0 nm)"""

    def __init__(self, kind, stretches, left, electrodes, ncell, stack=(5.0, 5.0, 5.0), k_edge=10.0, name="", strip=0.0):
        assert kind in ("quarter", "mirror") and k_edge in (0, 0.0, 10, 10.0)
        self.kind, self.mirror, self.stretches, self.left, self.electrodes, self.name, self.k_edge = kind, kind == "mirror", list(stretches), float(left), dict(electrodes), name, float(k_edge)
        self.stack = stack if isinstance(stack, Stack) else Stack(*stack)
        self.n = n = int(ncell); self.length = sum(l for l, _ in stretches); self.dx = self.length / LU / n; self.x = left / LU + (np.arange(n) + 0.5) * self.dx
        e = left + np.concatenate([[0.0], np.cumsum([l for l, _ in stretches])]); self.f = np.zeros(n)
        for i, (_, w) in enumerate(stretches):
            if w == "gap":
                self.f += edge(self.x, e[i], e[i + 1]) if k_edge else ((self.x >= e[i] / LU) & (self.x < e[i + 1] / LU)).astype(float)
        self.W = {k: edge(self.x, a, b) for k, (t, a, b) in electrodes.items()}
        # the same on the faces (law G): the profiles themselves where they are smooth, the mean of the two cells where K is a step
        xf = left / LU + np.arange(n + 1) * self.dx; ends = lambda v: np.concatenate([v[:1], 0.5 * (v[1:] + v[:-1]), v[-1:]]); self.Wf = {k: edge(xf, a, b) for k, (t, a, b) in electrodes.items()}
        self.ff = sum(edge(xf, e[i], e[i + 1]) for i, (_, w) in enumerate(stretches) if w == "gap") if k_edge else ends(self.f)
        rT = 1 + (self.stack.tG / self.stack.tS - 1) * self.f; rTf = 1 + (self.stack.tG / self.stack.tS - 1) * self.ff
        self.share = {k: (rT if t == "top" else (np.ones(n) if k_edge else 1.0 - self.f)) for k, (t, a, b) in electrodes.items()}      # round 1 cut the voltage of an S gate at the gate edge
        self.sharef = {k: (rTf if t == "top" else (np.ones(n + 1) if k_edge else 1.0 - self.ff)) for k, (t, a, b) in electrodes.items()}; self.sgates = [k for k, (t, a, b) in electrodes.items() if t == "S"]
        self.alias = {"So": ("SoL", "SoR"), "T": ("TL", "TR")} if self.mirror else {}
        self.gates = self.sgates + ["T*"]; self.WL = dict({g: self.W[g] for g in self.sgates}, **{"T*": np.ones(n)})                   # slow levels: S gates, and the whole top gate
        self.WLf = dict({g: self.Wf[g] for g in self.sgates}, **{"T*": np.ones(n + 1)})
        # round 3: strip over the last `strip` nm at each end; ws[k] = share of the k-th cell from the end in the mean over the strip (the last one counts with the part that lies under it)
        self.strip = float(strip); c = self.strip / LU / self.dx; self.nstrip = int(math.ceil(c - 1e-9)); self.ws = np.clip(c - np.arange(self.nstrip), 0.0, 1.0) / c if self.nstrip else np.zeros(0); assert self.mirror or not self.nstrip

    def names(self):
        """the records of this cell: round 2's, and with a strip the two means over it and the cells of the largest speed and of the lowest density"""
        return NAMES + (("sr", "sl", "ium", "ilow") if self.nstrip else ())

    def spread(self, lev):
        """{gate: level}, with the names So and T resolved"""
        o = {}
        for k, v in lev.items():
            for g in (("T*",) if k in ("T", "T*") else self.alias.get(k, (k,))):
                assert g in self.gates, k
                o[g] = o.get(g, 0.0) + v
        return o

    def rest(self, lev):
        """rest density and stiffness at the levels {gate: level}"""
        hs = 1.0 + sum(v * self.WL[g] for g, v in self.spread(lev).items()) + np.zeros(self.n); a, b = K_of(hs, self.stack.gS), K_of(hs, self.stack.gG)
        return hs, a + (b - a) * self.f

    def m_need(self, levels):
        """steps per half carrier period that the package's rule asks for (p6core.dt_for, no drift)"""
        c = max(math.sqrt(float((k * h).max())) for h, k in (self.rest(l) for l in levels))
        return int(math.ceil(TP / min(0.4 * self.dx / (1.2 * c), 0.5 * TEE)))


def quarter(ncell=240, st=MAIN, **kw):
    b0, b1 = st[0], st[0] + st[1]
    return Geo("quarter", list(zip(st, ("S", "gap", "S"))), 0.0, dict(T=("top", None, None), Ss=("S", None, b0), Sd=("S", b1, None)), ncell, name="quarter", **kw)


def mirror(ncell=480, st=MAIN, strip=0.0, slit=0.0, **kw):
    """two cells of the stretches st (inner side first) joined at x = 0; strip, slit (nm): a read strip over each end, and the clock ends strip + slit before the end (round 3)"""
    st = tuple(st); b0, b1, L = st[0], st[0] + st[1], sum(st); e = L - strip - slit if strip else None; kw = dict(kw, strip=strip)
    return Geo("mirror", list(zip(st[::-1] + st, ("S", "gap", "S", "S", "gap", "S"))), -L, dict(TL=("top", None if e is None else -e, 0.0), TR=("top", 0.0, e), Si=("S", -b0, b0), SoL=("S", None, -b1), SoR=("S", b1, None)), ncell, name="mirror", **kw)


def cells_for(st, kind="mirror", dx=714.804 / 480):
    """number of cells of the size of round 1's grid (1.489 nm), even"""
    return 2 * int(round(sum(st) / dx)) if kind == "mirror" else int(round(sum(st) / dx))


# ------------------------------------------------------------------------------------------------ time
def burst(t):
    """Part VI's clock window: raised-cosine edges of 4 units, 0.8 of the slot"""
    x = t - np.floor(t / SLOT) * SLOT; e = np.where(x < EDGE, x, np.where(x > SPAN - EDGE, SPAN - x, EDGE))
    return np.where((x >= 0) & (x < SPAN), 0.5 * (1 - np.cos(math.pi * e / EDGE)), 0.0)


ENV = dict(slot=burst, steady=lambda t: 0.5 * (1 - np.cos(math.pi * np.clip(t / RAMP, 0.0, 1.0))), on=lambda t: np.ones_like(t))


def basis(t, env):
    """the four time functions: envelope of the harmonic k times sin(k w0 t) and cos(k w0 t), k = 1, 2"""
    E = [ENV[e](t) for e in env]
    return np.stack([E[0] * np.sin(W0 * t), E[0] * np.cos(W0 * t), E[1] * np.sin(2 * W0 * t), E[1] * np.cos(2 * W0 * t)])


def edge_of(t, nl):
    """level index before and after the last edge that has begun, and how far it is (0 to 1): edge from slot j-1 to slot j centred at (j-1) SLOT + 54, 6 wide"""
    k = np.floor((t - TC + 0.5 * TE) / SLOT) + 1
    e = 0.5 * (1 - np.cos(math.pi * np.clip(((t - TC) - (k - 1) * SLOT + 0.5 * TE) / TE, 0.0, 1.0)))
    ki, kp = np.clip(k, 0, nl).astype(np.int64), np.clip(k - 1, 0, nl).astype(np.int64); early = t < TC - 0.5 * TE
    return np.where(early, 0, kp), np.where(early, 0, ki), np.where(early, 0.0, e)


# ------------------------------------------------------------------------------------------------ random numbers
M12, M27, M32, MUL = (1 << 52) - 1, (1 << 37) - 1, (1 << 32) - 1, 2685821657736338717


def lanes(seed, n):
    """first states of n lanes"""
    return np.random.default_rng(int(seed)).integers(1, 2 ** 63 - 1, size=n, dtype=np.int64)


def normals(X):
    """advance the states X in place and return two independent normal numbers per lane"""
    X.bitwise_xor_((X >> 12) & M12); X.bitwise_xor_(X << 25); X.bitwise_xor_((X >> 27) & M27); o = X * MUL
    u1, u2 = (((o >> 32) & M32).double() + 0.5) / 4294967296.0, ((o & M32).double() + 0.5) / 4294967296.0
    r, a = torch.sqrt(-2.0 * torch.log(u1)), 2 * math.pi * u2
    return r * torch.cos(a), r * torch.sin(a)


def weights(sigma, dx):
    """Gaussian weights w[0 ... E] (w[k] for the lanes k to the left and to the right), cut at 4 sigma, sum over all lanes 1"""
    if not sigma:
        return np.ones(1)
    s = sigma / LU / dx; k = np.arange(int(math.ceil(4 * s - 1e-9)) + 1); w = np.exp(-0.5 * (k / s) ** 2); return w / (w[0] + 2 * w[1:].sum())


# ------------------------------------------------------------------------------------------------ rows
def row(levels, fast=(), form="V", law="G", tau=TAU, J=0.0, R=0.0, gc=0.0, lc=0.0, kappa=0.45, carry=True, W=None, seed=None, sigma=15.0, env=("slot", "slot"), **info):
    """levels {gate: [level per slot]} (Si, SoL, SoR, So = both outer ones, Ss, Sd, T = whole top gate); fast [(electrode, 1 or 2 times the carrier, amplitude, phase in degrees = 0)];
    law "M" | "G"; tau friction time; J drift (quarter); R series contact (quarter, ohm um); gc, lc (nm), kappa, carry: side contact (mirror); W cell width in um for thermal noise
    (None: no noise); sigma: length over which the noise is smoothed (nm; 0: round 1's noise); env: envelopes of the 1-THz and of the 2-THz voltages, "slot" | "steady" | "on".
    law, sigma and env must be the same for all rows of a batch."""
    assert form in ("P", "V") and law in ("M", "G") and (W is None) == (seed is None)
    return dict(levels={k: list(v) for k, v in levels.items()}, fast=[tuple(f) + (0.0,) * (4 - len(f)) for f in fast], form=form, law=law, tau=float(tau), J=float(J), R=float(R), gc=float(gc), lc=float(lc), kappa=float(kappa),
                carry=bool(carry), W=W, seed=seed, sigma=float(sigma), env=tuple(env), info=info)


class Tables:
    """What both versions of the code need of a batch, as numpy arrays"""

    def __init__(self, geo, rows, m=None, nslot=None):
        self.geo, self.rows = geo, rows; B, n = len(rows), geo.n; self.B, self.n = B, n; one = lambda k: rows[0][k] if len({r[k] for r in rows}) == 1 else sys.exit("rows of one batch must agree in " + k)
        self.law, self.env = one("law"), one("env"); noisy = [r for r in rows if r["W"] is not None]; self.noise = bool(noisy)
        self.sigma = one("sigma") if self.noise else 0.0; self.w = weights(self.sigma, geo.dx); self.E = len(self.w) - 1
        self.nl = nl = nslot or max(len(v) for r in rows for v in r["levels"].values()); G = len(geo.gates); self.L = np.zeros((B, G, nl + 1))
        for i, r in enumerate(rows):
            for k in range(nl):
                for g, v in geo.spread({g: (v[min(k, len(v) - 1)]) for g, v in r["levels"].items()}).items():
                    self.L[i, geo.gates.index(g), k] = v
            self.L[i, :, nl] = self.L[i, :, nl - 1]
        every = {tuple(self.L[i, :, k]) for i in range(B) for k in range(nl)}; self.m_need = geo.m_need([dict(zip(geo.gates, v)) for v in every]); self.m = int(m or max(1751, self.m_need)); self.dt = TP / self.m
        if self.m < self.m_need:
            raise SystemExit("time step too long: m %d, needed %d" % (self.m, self.m_need))
        self.WG, self.WGf = np.stack([geo.WL[g] for g in geo.gates]), np.stack([geo.WLf[g] for g in geo.gates]); GP, GV, GPf, GVf = np.zeros((4, B, n)), np.zeros((4, B, n)), np.zeros((4, B, n + 1)), np.zeros((4, B, n + 1))      # [time function][row][cell or face]
        for i, r in enumerate(rows):
            for name, k, amp, ph in r["fast"]:
                assert k in (1, 2); c = (math.cos(math.radians(ph)), math.sin(math.radians(ph)))
                for e in geo.alias.get(name, (name,)):
                    for j in (0, 1):
                        if r["form"] == "P":
                            GP[2 * (k - 1) + j, i] += amp * c[j] * geo.W[e]; GPf[2 * (k - 1) + j, i] += amp * c[j] * geo.Wf[e]
                        else:
                            GV[2 * (k - 1) + j, i] += amp * c[j] * geo.W[e] * geo.share[e] * geo.stack.KS1; GVf[2 * (k - 1) + j, i] += amp * c[j] * geo.Wf[e] * geo.sharef[e] * geo.stack.KS1
        use = [b for b in range(4) if np.any(GP[b]) or np.any(GV[b])] or [0]; self.use, self.GP, self.GV, self.GPf, self.GVf = use, GP[use], GV[use], GPf[use], GVf[use]; self.NB = len(use)
        col = lambda k: np.array([float(r[k]) for r in rows]); self.J, self.tau, self.kap, self.cy = col("J"), col("tau"), col("kappa"), col("carry"); self.Z = col("R") / ZU
        self.th = np.array([0.0 if r["W"] is None else THETA1 / r["W"] for r in rows]); self.G = np.zeros((B, n)); self.i0, self.i1 = 0, 0
        assert geo.mirror or not any(r["gc"] for r in rows); assert not geo.mirror or not any(r["R"] or r["J"] for r in rows)
        for i, r in enumerate(rows):
            if r["gc"]:
                l = r["lc"] / LU; p = 0.5 * (np.tanh((geo.x + l / 2) / WT) - np.tanh((geo.x - l / 2) / WT)) / l; p[p * l < 1e-12] = 0.0; self.G[i] = r["gc"] * p
        self.shunt = bool(np.any(self.G))
        if self.shunt:
            on = np.where(self.G.any(0))[0]; self.i0, self.i1 = int(on[0]), int(on[-1]) + 1
        nl_ = n + 1 + 2 * self.E; self.lan = np.stack([lanes(r["seed"], nl_) if r["W"] is not None else np.ones(nl_, np.int64) for r in rows])
        self.scut = 0 if geo.mirror else (int(15.0 / (geo.dx * LU) + 1e-9)); self.start = None
        for w in list(geo.W.values()) + list(geo.share.values()) + [geo.f]:                             # near an end nothing of the gates may change (the end is computed with the last cell's values)
            assert abs(w[0] - w[2]) < 1e-6 and abs(w[-1] - w[-3]) < 1e-6, "a gate edge lies closer than about 35 nm to an end of the cell"
        # at the walls, for the read: rest density, stiffness, and the swing of h_ref per unit of each time function: [row][slot][right, left]
        self.hw, self.kw, self.sw = np.ones((B, nl, 2)), np.zeros((B, nl, 2)), np.zeros((B, nl, 2, self.NB)); memo = {}
        for i in range(B):
            for k in range(nl):
                v = tuple(self.L[i, :, k])
                if v not in memo:
                    memo[v] = geo.rest(dict(zip(geo.gates, v)))
                hs, K = memo[v]
                for e, c in ((0, -1), (1, 0)):
                    self.hw[i, k, e], self.kw[i, k, e] = hs[c], K[c]; self.sw[i, k, e] = self.GP[:, i, c] + self.GV[:, i, c] / (math.sqrt(hs[c]) * K[c])

    def times(self, nblock):
        """the time functions at the half steps, and the state of the switching edge per 8 steps"""
        t = np.arange(2 * nblock * BLK + 2) * (0.5 * self.dt); tc = (np.arange(nblock * (BLK // PK)) * PK + 0.5) * self.dt
        return basis(t, self.env)[self.use], edge_of(tc, self.nl)

    def first(self):
        """state at t = 0 [row][h, W, P][cell or face]: rest at the first slot's levels, or self.start"""
        if self.start is not None:
            return np.array(self.start, float)
        st = np.zeros((self.B, 3, self.n + 1)); memo = {}
        for i, r in enumerate(self.rows):
            if r["J"]:
                k = (tuple(self.L[i, :, 0]), r["J"], r["tau"], r["law"])
                if k not in memo:
                    import lin4
                    memo[k] = lin4.steady(self.geo, r, self.m)
                st[i] = memo[k]
            else:
                st[i, 0, :self.n] = 1.0 + self.L[i, :, 0] @ self.WG
        return st


# ------------------------------------------------------------------------------------------------ law G: speed from the momentum per carrier and back
def closure(h, p):
    """R = sqrt(h) G(b) and u = p/R for a density h and a momentum per carrier p (tensors)"""
    z = (p / VF) ** 2; R = torch.sqrt(0.5 * (z + torch.sqrt(z * z + 4 * h * h))); return R, p / R


def p_of(h, u):
    b = (u / VF).clamp(-0.99999, 0.99999); return torch.sqrt(h) * b * VF * (1 - b * b) ** -0.25


def _at0(a):
    """value of a time function for the source end: a number, or one per row (lin3.py gives a column)"""
    return a[:, 0] if torch.is_tensor(a) else a


class Cell3:
    """The array version.  branch: None, or "in" | "out" to hold the condition of one flow direction at the source end (for the linear analysis at rest only)"""

    def __init__(self, geo, rows, dev="cpu", m=None, nslot=None, branch=None, tables=None, state=None):
        self.T = tb = tables or Tables(geo, rows, m, nslot); self.geo, self.dev, self.branch, self.G_ = geo, dev, branch, tb.law == "G"; f8 = torch.float64; T = lambda a: torch.tensor(np.asarray(a, float), dtype=f8, device=dev)
        B, n = tb.B, tb.n; self.B, self.n, self.dt = B, n, tb.dt; self.r = tb.dt / geo.dx; self.cm, self.kk = 1.0 - tb.dt / TEE, 0.5 * tb.dt * KV / geo.dx
        self.L, self.WG, self.fg, self.GP, self.GV, self.G, self.Z, self.J, self.th = T(tb.L), T(tb.WG), T(geo.f), T(tb.GP), T(tb.GV), T(tb.G), T(tb.Z), T(tb.J), T(tb.th); self.WGf, self.ff, self.GPf, self.GVf = T(tb.WGf), T(geo.ff), T(tb.GPf), T(tb.GVf)
        self.tau, self.kap, self.cy = T(tb.tau)[:, None], T(tb.kap)[:, None], T(tb.cy)[:, None]; z = lambda *s: torch.zeros(*s, dtype=f8, device=dev)
        self.Hx, self.Wx, self.Qx, self.Ux, self.Bx, self.Pf = z(B, n + 2), z(B, n + 2), z(B, n + 2), z(B, n + 2), z(B, n + 2), z(B, n + 1); self._views()
        self.zero, self.v, self.X = z(B), z(B), torch.tensor(tb.lan, device=dev); self.um, self.uf, self.low, self.shq = z(B), z(B), torch.full((B,), math.inf, dtype=f8, device=dev), z(B)
        if tb.E:                                                                # smoothing matrices: lanes -> cells, lanes -> faces
            w = np.concatenate([tb.w[:0:-1], tb.w]); A = np.zeros((n + 1 + 2 * tb.E, n + 1))
            for f in range(n + 1):
                A[f:f + 2 * tb.E + 1, f] = w
            self.Sm = T(A)
        self.ws = T(geo.ws); self.ium = self.ilow = torch.zeros(B, dtype=torch.int64, device=dev)
        self.nf = self.ns = self.nh = None; self._coef(0, 0, 0.0); s = T(tb.first() if state is None else state); self.h.copy_(s[:, 0, :n]); self.w.copy_(s[:, 1, :n]); self.Pf.copy_(s[:, 2]); self._ghosts()

    def _views(self):
        n = self.n; self.h, self.w = self.Hx[:, 1:n + 1], self.Wx[:, 1:n + 1]

    def state(self):
        s = torch.zeros(self.B, 3, self.n + 1, dtype=torch.float64); s[:, 0, :-1], s[:, 1, :-1], s[:, 2] = self.h.cpu(), self.w.cpu(), self.Pf.cpu(); return s.numpy()

    def _ghosts(self):
        """speeds, currents and (law G) B - without the fast voltage - of the cells, and the ghost cells"""
        n, c, J = self.n, self.c, self.J; H, W, Q, U = self.Hx, self.Wx, self.Qx, self.Ux; H[:, 0] = H[:, 1]; H[:, n + 1] = H[:, n]
        if self.G_:
            R, u = closure(self.h, self.w); U[:, 1:n + 1] = u; Q[:, 1:n + 1] = self.h * u; self.Bx[:, 1:n + 1] = VF2 * R + c["Es"] * self.h + c["B0"]
        else:
            Q[:, 1:n + 1] = self.w; U[:, 1:n + 1] = self.w / self.h
        Q[:, 0] = -Q[:, 1]; Q[:, n + 1] = 2 * J - Q[:, n]; U[:, 0] = Q[:, 0] / H[:, 0]; U[:, n + 1] = Q[:, n + 1] / H[:, n + 1]; self.Hsum = H[:, 1:] + H[:, :-1]

    def _coef(self, kp, ki, e):
        """everything that depends on the slow levels alone (every 8 steps)"""
        S = self.geo.stack; lev = self.L[:, :, kp] + (self.L[:, :, ki] - self.L[:, :, kp]) * e; Hs = 1.0 + lev @ self.WG; a, b = K_of(Hs, S.gS), K_of(Hs, S.gG); K = a + (b - a) * self.fg; dt = self.dt
        ext = lambda x: torch.cat([x[:, :1], x, x[:, -1:]], 1); up, lo = slice(1, None), slice(None, -1); av = lambda x: 0.5 * (x[:, up] + x[:, lo]); m = torch.sqrt(Hs); mK = m * K; J = self.J[:, None]
        rate = 1.0 / self.tau + self.kap * self.G * VF2 / (2 * m); fr = dt * rate; Hx, Kx = ext(Hs), ext(K); hh, kh, frf = av(Hx), av(Kx), av(ext(fr))
        c = self.c = dict(Hs=Hs, K=K, m=m, mK=mK, hh=hh, fr=fr, frf=frf, rate=rate, F=[self.GP[k] + self.GV[k] / mK for k in range(self.T.NB)], hs0=Hs[:, 0], K0=K[:, 0], m0=m[:, 0], mK0=mK[:, 0], fr0=fr[:, 0])
        if self.G_:
            hf = 1.0 + lev @ self.WGf; a, b = K_of(hf, S.gS), K_of(hf, S.gG); kf = a + (b - a) * self.ff; mf = torch.sqrt(hf); mKf = mf * kf; V = [ext(self.GP[k] * mK + self.GV[k]) for k in range(self.T.NB)]; Es = mK - VF2 / (2 * m); Ef = mKf - VF2 / (2 * mf)
            c["ch"] = hf - hh; hh = c["hh"] = hf                          # ch: rest density on the face less the mean of the two cells; the face value h* takes the mean of h - h_s
            c.update(Es=Es, B0=-VF2 * m - Es * Hs, Ef=Ef, Bf=-VF2 * mf - Ef * hh, Vx=V, Vf=[self.GPf[k] * mKf + self.GVf[k] for k in range(self.T.NB)], cG=-0.5 * dt * self.G, psf=p_of(hh, J / hh), ps=p_of(Hs, J / Hs), E0=Es[:, 0])
            c.update(cps=0.5 * frf * c["psf"], eps=fr * c["ps"])
        else:
            lm = 0.5 * torch.log(Hx); dK, dl = Kx[:, up] - Kx[:, lo], lm[:, up] - lm[:, lo]; F = [ext(f) for f in c["F"]]
            c.update(Hsx=Hx, ck=0.5 * kh, cl=0.5 * dl, cK=0.5 * dK, cJ=0.25 * frf * J / hh, ek=0.25 * (kh[:, up] + kh[:, lo]), el=0.25 * (dl[:, up] + dl[:, lo]), eK=0.5 * (kh[:, up] - kh[:, lo]), eJ=0.5 * fr * J / Hs,
                     Fx=F, Ff=[av(f) for f in F], cG=-0.5 * dt * self.G * mK, e0=0.5 * fr[:, 0] * self.J / Hs[:, 0])

    def _draw(self, first):
        """random increments per step, for the next 8 steps"""
        n, c, dt, dx, th, tb = self.n, self.c, self.dt, self.geo.dx, self.th[:, None], self.T; z1, z2 = normals(self.X); g = 2 * th * dt / (dx * PK); y1 = None
        if tb.shunt:                                                        # a second number: all lanes of a row with a contact (sigma = 0, as in round 1: the lanes under the contact)
            Y = self.X.clone(); y1, _ = normals(Y); on = (self.G.amax(1, keepdim=True) > 0) if tb.E else torch.cat([self.G > 0, torch.zeros_like(self.G[:, :1], dtype=torch.bool)], 1); self.X = torch.where(on, Y, self.X)
        if not self.geo.mirror and first:
            self.v = torch.sqrt(2 * self.th * self.Z / (BLK * dt)) * z1[:, -1]
        if tb.E:
            z1, z2 = z1 @ self.Sm, z2 @ self.Sm; y1 = None if y1 is None else y1 @ self.Sm
        self.nf = torch.sqrt(g * c["rate"] * (c["m"] / self.h if self.G_ else self.h / c["m"])) * z1[:, :n]
        self.ns = torch.sqrt(g * NU0 / TEE ** 2 * 0.5 * self.Hsum[:, 1:n] / torch.sqrt(c["hh"][:, 1:n])) * z2[:, 1:n]; self.ns[:, :tb.scut] = 0.0
        if tb.shunt:
            self.nh = torch.sqrt(g * self.G) * y1[:, :n]

    # ---- source end of a quarter cell
    def _waves(self, hi, qi):
        """speeds of the waves at x = 0 and what follows from them (head of this file)"""
        c, k = self.c, KV; u = qi / hi
        if self.G_:
            b2 = (u / VF) ** 2; g2 = torch.sqrt((1 - b2).clamp(min=1e-10)); G = 1 / torch.sqrt(g2); s = torch.sqrt(hi); d = 2 - b2; cc = u / d; qp = 2 * s * g2 * g2 / (G * d); A = qp * (VF2 / (s * G ** 3 * d) + c["E0"]); kp = qp * c["m0"] * k / hi
        else:
            cc, A, kp = u, c["K0"] * hi, torch.full_like(u, k)
        D = A + kp - cc * cc; X = D + 4.0 / 3.0 * cc * cc; sX = torch.sqrt(X); w = torch.acos((S3 * (cc * (D + 8.0 / 9.0 * cc * cc) - 1.5 * kp * u) / (X * sX)).clamp(-1, 1)) / 3.0
        co, si = torch.cos(w), torch.sin(w); m = cc * (2.0 / 3.0); l = m + 2.0 / S3 * sX * co; lg = l * (m - sX * (si + co / S3)); su = -kp * u / lg; Pl = k * u / l - k
        A1 = c["mK0"] + self.Z * l; rho = (c["mK0"] + self.Z * su) / A1
        return l, su, Pl, A1, rho, Pl * rho + k + k * lg / kp, kp / k

    def _end(self, H0, hi, qi, Pi, w):
        """state (h, q, P) at x = 0 from the inside state and the contact law; v: the random voltage of the contact"""
        l, su, Pl, A1, rho, den, _ = w; a = (self.c["mK0"] * (H0 - hi) + self.Z * (self.J - qi) + self.v) / A1; Po = Pi + Pl * a; o = self.zero
        inn = qi > 0 if self.branch is None else torch.full_like(qi, self.branch == "in", dtype=torch.bool); b = torch.where(inn, Po / den, o); a = a - rho * b
        return hi + a + b, qi + l * a + su * b, torch.where(inn, o, Po)

    # ---- one time step
    def step(self, a0, a1, noise):
        """a0, a1: the time functions at the start and at the middle of the step"""
        c, r, n = self.c, self.r, self.n; h, w, Hx, Wx, Qx, Ux, Pf, A = self.h, self.w, self.Hx, self.Wx, self.Qx, self.Ux, self.Pf, self.Hsum; up, lo = slice(1, None), slice(None, -1); src = not self.geo.mirror; NB = range(self.T.NB)
        if src:                                                             # first state at x = 0: from the start of the step
            q = Qx[:, 1:n + 1]; hi, qi, Pi = 1.5 * h[:, 0] - 0.5 * h[:, 1], 1.5 * q[:, 0] - 0.5 * q[:, 1], 2 * Pf[:, 1] - Pf[:, 2]; wv = self._waves(hi, qi)
            hb, qb, Pb = self._end(c["hs0"] + sum(_at0(a0[k]) * c["F"][k][:, 0] for k in NB), hi, qi, Pi, wv)
        Fh = 0.5 * (A - r * (Qx[:, up] - Qx[:, lo]))
        if src:
            Fh[:, 0] = hb
        if self.G_:                                                         # ---- law G
            Fh.add_(c["ch"])
            if src:
                Fh[:, 0] = hb
            Bx = self.Bx - sum(a1[k] * c["Vx"][k] for k in NB); Fp = (0.5 - 0.25 * c["frf"]) * (Wx[:, up] + Wx[:, lo]) - 0.5 * r * (Bx[:, up] - Bx[:, lo]) + c["cps"]
            Fp[:, 0] = p_of(hb, qb / hb) if src else 0.0; Fp[:, n] = p_of(Fh[:, n], self.J / Fh[:, n]); R, u = closure(Fh, Fp); Fq = Fh * u; Fq[:, n] = self.J
            if src:
                Fq[:, 0] = qb
            FB = VF2 * R + c["Ef"] * Fh + c["Bf"] - sum(a1[k] * c["Vf"][k] for k in NB); S, sp = Fh[:, up] + Fh[:, lo], Fp[:, up] + Fp[:, lo]
            w.add_(-r * (FB[:, up] - FB[:, lo]) - 0.5 * c["fr"] * sp + c["eps"]); fac = 2 * c["m"] / S
            if self.T.shunt:
                g = c["cG"] * (FB[:, up] + FB[:, lo]); w.sub_(self.cy * g.clamp(min=0) * sp / S)
        else:                                                               # ---- law M
            D = Hx - c["Hsx"] - sum(a1[k] * c["Fx"][k] for k in NB); t = ((D[:, up] - D[:, lo]) + (D[:, up] + D[:, lo]) * c["cl"]) * A * c["ck"]; D = D * Hx; t += (D[:, up] + D[:, lo]) * c["cK"]; V = Qx * Ux; t += V[:, up] - V[:, lo]
            Fq = (0.5 - 0.25 * c["frf"]) * (Qx[:, up] + Qx[:, lo]) + A * c["cJ"] - 0.5 * r * t; Fq[:, 0] = qb if src else 0.0; Fq[:, n] = self.J
            D = Fh - c["hh"] - sum(a1[k] * c["Ff"][k] for k in NB); S = Fh[:, up] + Fh[:, lo]; sD = D[:, up] + D[:, lo]; t = ((D[:, up] - D[:, lo]) + sD * c["el"]) * S * c["ek"]; D = D * Fh; t += (D[:, up] + D[:, lo]) * c["eK"]; V = Fq * Fq / Fh; t += V[:, up] - V[:, lo]
            sQ = Fq[:, up] + Fq[:, lo]; w.add_(-r * t - 0.5 * c["fr"] * sQ + S * c["eJ"]); fac = 1.0
            if self.T.shunt:
                g = c["cG"] * sD; w.add_(self.cy * g.clamp(max=0) * sQ / S)
        h.sub_(r * (Fq[:, up] - Fq[:, lo]))
        if self.T.shunt:
            if noise:
                g = g + self.nh
            h.add_(g); self.shq.add_(g.sum(1), alpha=self.geo.dx)           # charge that has come in through the side contact
        if noise:
            w.add_(self.nf)
        if src:                                                             # second state at x = 0: at the middle of the step; the first cell is corrected for it
            h2, w2 = h[:, :2], w[:, :2]; q2 = h2 * closure(h2, w2)[1] if self.G_ else w2; hm = 0.5 * (hi + 1.5 * h2[:, 0] - 0.5 * h2[:, 1]); qm = 0.5 * (qi + 1.5 * q2[:, 0] - 0.5 * q2[:, 1]) + 0.5 * r * wv[6] * (Pf[:, 1] + 0.5 * Pi - 1.5 * Pb)
            h2, q2, P2 = self._end(c["hs0"] + sum(_at0(a1[k]) * c["F"][k][:, 0] for k in NB), hm, qm, Pi, self._waves(hm, qm)); dq, dh = q2 - qb, h2 - hb; h[:, 0].add_(dq, alpha=r)
            if self.G_:
                p2 = p_of(h2, q2 / h2); w[:, 0].add_(r * (VF2 * (closure(h2, p2)[0] - R[:, 0]) + c["E0"] * dh) - 0.5 * c["fr0"] * (p2 - Fp[:, 0]))
            else:
                w[:, 0].add_(r * (q2 * q2 / h2 - qb * qb / hb + 0.5 * c["K0"] * dh * (h2 + hb)) - 0.5 * c["fr0"] * dq + c["e0"] * dh)
            Pf[:, 0] = P2; self.uf = torch.maximum(self.uf, (q2 / h2).abs())
        w.add_(r * fac * (Pf[:, up] - Pf[:, lo])); self._ghosts(); Pf.mul_(self.cm).add_(self.kk * self.Hsum * (Ux[:, up] - Ux[:, lo]))
        if noise:
            Pf[:, 1:n].add_(self.ns)
        if self.geo.nstrip:                                                 # round 3: where the extremes of the block are
            v, i = Ux[:, 1:n + 1].abs().max(1); self.ium = torch.where(v > self.um, i, self.ium); v, i = h.min(1); self.ilow = torch.where(v < self.low, i, self.ilow)
        self.um = torch.maximum(self.um, Ux[:, 1:n + 1].abs().amax(1)); self.low = torch.minimum(self.low, h.amin(1))

    def sample(self, a, am):
        """y = h - h_ref in the last and in the first cell (a: time functions now); and at the wall faces, half a step later (am): h_face - h_ref and the stress"""
        c, r, NB = self.c, self.r, range(self.T.NB); q = self.Qx[:, 1:self.n + 1]; swing = lambda i, s: sum(s[k] * c["F"][k][:, i] for k in NB)
        y = [self.h[:, i] - c["Hs"][:, i] - swing(i, a) for i in (-1, 0)]
        for i, s, j in ((-1, 1.0, self.J), (0, -1.0, 0.0)):
            y += [self.h[:, i] + s * r * (q[:, i] - j) - c["Hs"][:, i] - swing(i, am), self.Pf[:, i].clone()]
        if self.geo.nstrip:                                                 # round 3: mean of h - h_s over the strip at the right and at the left end
            k = self.geo.nstrip; d = self.h - c["Hs"]; y += [(d[:, -k:].flip(1) * self.ws).sum(1), (d[:, :k] * self.ws).sum(1)]
        return y

    def run(self, tend, log=None):
        nb = int(math.ceil(tend / (BLK * self.dt))); s, (kp, ki, ee) = self.T.times(nb); np_ = BLK // PK; names = self.geo.names(); o = {k: np.zeros((nb, self.B)) for k in names}; noise = self.T.noise; tic = time.time(); last = None
        for ib in range(nb):
            self.um = torch.zeros_like(self.um); self.low = torch.full_like(self.low, math.inf); Y = [0.0] * (8 if self.geo.nstrip else 6)
            for j in range(np_):
                i = ib * np_ + j; now = (int(kp[i]), int(ki[i]), float(ee[i]))
                if now != last:
                    self._coef(*now); last = now; self._ghosts()
                if noise:
                    self._draw(j == 0)
                for k in range(i * PK, (i + 1) * PK):
                    self.step(s[:, 2 * k], s[:, 2 * k + 1], noise)
                y = self.sample(s[:, 2 * k + 2], s[:, 2 * k + 3]); Y = [p + v / np_ for p, v in zip(Y, y)]
            n = self.n; mid = 0.5 * (self.h[:, n // 2 - 1] + self.h[:, n // 2]) if self.geo.mirror else 1.5 * self.h[:, 0] - 0.5 * self.h[:, 1]
            for k, v in zip(names, [y[0], Y[0], y[1], Y[1], mid, self.h[:, -1], self.h[:, 0], self.um, self.low, self.h.sum(1) * self.geo.dx] + Y[2:] + ([self.ium, self.ilow] if self.geo.nstrip else [])):
                o[k][ib] = v.cpu().numpy()
            if log and ib % max(1, nb // 10) == 0:
                log("   %3.0f %%, %.0f s" % (100.0 * ib / nb, time.time() - tic))
        return dict(o, t=(np.arange(nb) + 1) * BLK * self.dt, dt=self.dt, x0speed=self.uf.cpu().numpy(), seconds=time.time() - tic, nsteps=nb * BLK, through_contact=self.shq.cpu().numpy(), state=self.state())


# record, every 32 steps: y in the last / first cell at the end of the block, the means of y after 8, 16, 24, 32 steps, the density at x = 0 (mirror: middle; quarter: source end), at the right
# and at the left end, the largest speed and the lowest density of all steps and cells of the block, the charge, and the means of a = h_face - h_ref and b = P at the right and at the left wall
NAMES = ("yr", "yr_mean", "yl", "yl_mean", "mid", "hr", "hl", "umax", "low", "charge", "ar", "br", "al", "bl")


# ------------------------------------------------------------------------------------------------ reading
def fit(t, Y, t0, t1):
    """least squares (constant, 1 THz, 2 THz) on t0 <= t < t1; Y [time][row]; phasors at 1 THz and at 2 THz, y = Im(Z exp(i w t))"""
    k = (t >= t0) & (t < t1); tt = t[k]; A = np.stack([np.ones_like(tt)] + [f(j * W0 * tt) for j in (1, 2) for f in (np.sin, np.cos)], 1)
    y = Y[k]; bad = ~np.isfinite(y).all(0); c = np.linalg.lstsq(A, np.where(bad, 0.0, y), rcond=None)[0]; c[:, bad] = np.nan
    return c[1] + 1j * c[2], c[3] + 1j * c[4]


def mean_time(t, dt, wall, j=1):
    """times that belong to the means over the samples after 8, 16, 24, 32 steps (wall: half a step later), and the factor by which such a mean is too small at j times the carrier"""
    d = 0.5 * PK * dt * j * W0; q = BLK // PK; return t - 0.5 * (BLK - PK) * dt + (0.5 * dt if wall else 0.0), math.sin(q * d) / (q * math.sin(d))


def swing(tab, k, e, t0, t1, j=1):
    """phasor over the same window of the fast swing of h_ref at the wall e (0 right, 1 left), at j times the carrier; envelope included; [row]"""
    tt = np.linspace(t0, t1, 1201)[:-1]; b = basis(tt, tab.env)[tab.use]; f = np.array([fit(tt, x[:, None], t0, t1)[j - 1][0] for x in b]); return tab.sw[:, k, e] @ f


def phasor(res, tab, read, t0, t1, k, j=1):
    """phasors [row][right, left] at j times the carrier over t0 <= t < t1; k: the slot whose rest state is taken.
    "y"      the read of PLAN2.md, 1.5:  [phasor of V - (m/h_s) nu^ s a] / (m K + (m/h_s) nu^ s),  V = m K (h - h_ref) - (m/h_s) P at the wall
    "plan"   round 1's main read: the phasor of V/m over (K + nu^ s)
    "part6"  Part VI's y: density of the last cell minus h_ref, one sample per 32 steps;   "cell": the same from the means
    "strip"  round 3 (PLAN3.md, 1.4): the phasor of the mean of h - h_s over the strip"""
    k = min(k, tab.nl - 1); out = []; nus = NU0 * 1j * j * W0 / (1 + 1j * j * W0 * TEE)
    for e, (a, b, c, d) in enumerate((("ar", "br", "yr", "yr_mean"), ("al", "bl", "yl", "yl_mean"))):
        if read == "part6":
            z = fit(res["t"], res[c], t0, t1)[j - 1]
        elif read == "strip":
            t, f = mean_time(res["t"], res["dt"], False, j); z = fit(t, res[("sr", "sl")[e]], t0, t1)[j - 1] / f
        elif read == "cell":
            t, f = mean_time(res["t"], res["dt"], False, j); z = fit(t, res[d], t0, t1)[j - 1] / f
        else:
            t, f = mean_time(res["t"], res["dt"], True, j); K, hs = tab.kw[:, k, e], tab.hw[:, k, e]; z = (K * fit(t, res[a], t0, t1)[j - 1] - fit(t, res[b], t0, t1)[j - 1] / hs) / f
            z = z / (K + nus) if read == "plan" else (z - nus / hs * swing(tab, k, e, t0, t1, j)) / (K + nus / hs)
        out.append(z)
    return np.stack(out, 1)


READS = ("y", "plan", "part6")


def reads(res, tab, nslot, names=READS, ends=RT, slots=None):
    """{read: [row][slot][read end][right, left]}"""
    B = res["ar"].shape[1]; out = {n: np.full((B, nslot, len(ends), 2), np.nan, complex) for n in names}
    for s in (range(nslot) if slots is None else slots):
        for j, e in enumerate(ends):
            b = s * SLOT + e
            for n in names:
                out[n][:, s, j] = phasor(res, tab, n, b - T0, b, s)
    return out


def output(Z, geo):
    """the output from the two ends: quarter cell the right end, mirrored arm the odd part"""
    return 0.5 * (Z[..., 0] - Z[..., 1]) if geo.mirror else Z[..., 0]


def lost_at(res):
    """[row]: time of the end of the first block in which the density of a cell reached zero or a number was not finite; inf if there is none"""
    bad = ~(res["low"] > 0)
    for k in ("yr", "ar", "br", "umax", "charge"):
        bad |= ~np.isfinite(res[k])
    return np.where(bad.any(0), res["t"][np.argmax(bad, 0)], np.inf)


def extremes(res, tl=None):
    """largest speed and lowest density per row, over the blocks before the loss"""
    tl = lost_at(res) if tl is None else tl; ok = res["t"][:, None] < tl[None]
    return np.where(ok, res["umax"], 0.0).max(0), np.where(ok, res["low"], np.inf).min(0)


def place(res, geo, tl=None):
    """round 3, cells with a strip: per row (x in nm from the middle, time) of the largest speed and of the lowest density, over the blocks before the loss"""
    tl = lost_at(res) if tl is None else tl; ok = res["t"][:, None] < tl[None]; out = []; B = np.arange(res["umax"].shape[1])
    for v, i in ((np.where(ok, res["umax"], -1.0), "ium"), (-np.where(ok, res["low"], np.inf), "ilow")):
        b = v.argmax(0); out.append((geo.x[res[i][b, B].astype(int)] * LU, res["t"][b]))
    return out


def save(path, obj):
    P.save_json(path, obj)


log = P.log
