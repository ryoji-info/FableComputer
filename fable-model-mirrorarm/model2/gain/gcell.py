# -*- coding: utf-8 -*-
"""Lane D, round 2, FIRST program (time domain, many rows, torch, processor).  Taken over from round 1's cell.py (same lane) and extended from the text of PLAN2.md, section 1.

What is new against cell.py:
  LAW   'M' the model's law (fields h, q, P), 'G' graphene's own (fields h, p, P; p = momentum per carrier), PLAN2 1.1
  KW    width (nm, 10 to 90 %) of the edge of the stiffness and of the top gate's share ratio; 0 = the sharp step of round 1 (PLAN2 1.3)
  CONT  'new': leaving fluid takes its own velocity, entering fluid comes at rest, and the exchange Gamma = kappa G_c v_F^2/(2 m_s) (PLAN2 1.2);  'old': round 1's shunt
  levels that switch from slot to slot:  row keys lev (at lam = 0), lev1 (at lam = 1), lam (one number per slot), edge of Part VI (centre 54.0, width 6.0, raised cosine)
  thermal noise smoothed along x with a Gaussian of 15 nm (PLAN2 1.4), mirror geometry only
  the read of PLAN2 1.5 (class Slots)
  grids: m = int or (n1, n2, n3): cells in the three stretches, as before;  m = 'u126': 126 equal cells per half

Law G in this program (own discretisation, not that of dtime.py):  density and stress in the cells, p on the faces.  With Y = p^2/(v^2 H), H the density at the face:
    G^2 - 1/G^2 = Y,  G = sqrt((Y + sqrt(Y^2 + 4))/2)   (from p = sqrt(h) u (1 - b^2)^(-1/4)),   u = p/(sqrt(H) G),   q = H u
    B(cell) = v^2 sqrt(h) - m_s v^2 + E_s (h - h_s) - V  +  mean over the two faces of  v^2 sqrt(H) (G - 1)
  so that without losses the energy  sum dx [ (2/3) v^2 h^(3/2) + ... ] + sum dxf [W(H, p) - W(H, 0)]  is kept by the differences in space (equal cells).
Row keys as in cell.py: stack, len, lev, form, tau, nu0, dr [(electrode, harmonic, amplitude, phase, envelope)], gc, lc (mirror), R, src, J (quarter), seed;  new: kappa.
"""
import math
import time

import numpy as np
import torch

torch.set_grad_enabled(False)
f8 = torch.float64
F0, TAU, NU0, TEE = 0.247350, 3.4359, 0.01544, 0.3356
VF_ = 0.42896                                                                         # Fermi velocity in model units (plan)
LU, ZU, CEIL, LIM = 576.62, 169.75, 0.429, 0.386
WID = 10.0 / LU / (2 * math.atanh(0.8))
SLOT, EDGE, DUTY = 58.58, 4.0, 0.8
TC_, TW_ = 54.0, 6.0
E, EPS0, EPSZ, HBAR, VF, KB = 1.602176634e-19, 8.8541878128e-12, 3.32, 1.054571817e-34, 1.0e6, 1.380649e-23
KF = math.sqrt(math.pi * 1e16)
SU = LU * 1e-9 / (F0 * 1e-12)
THETA1 = KB * 353.0 / (1e16 * LU * 1e-9 * 1e-6 * HBAR * KF / VF * SU ** 2)          # k T in model units for a cell 1 um wide
SMOOTH, CSM = 0.2, 1.1
MAIN = (136.056, 85.290, 136.056)
PART5 = (109.967, 68.936, 109.967)
READS = (38.864, 42.864, 46.864, 50.864, 54.864)
# ---- switches of round 2 (module globals, read when a Run is made)
LAW, KW, CONT, KAPPA, SIGMA_NM, PREC, CFL = "G", 10.0, "new", 0.45, 15.0, f8, 1.30


def g_of(d_nm):
    return 2 * E * E * KF * d_nm * 1e-9 / (math.pi * EPS0 * EPSZ * HBAR * VF)


def speed(g):
    return (1 + g) / np.sqrt(1 + 2 * g)


S0 = float(speed(g_of(10.0)))


def stack_g(st):
    """g of the closed form over an S stretch and over the gap, and the top gate's share of the capacitance in both"""
    dt, ds, db = st
    return g_of(1 / (1 / dt + 1 / ds)), g_of(1 / (1 / dt + 1 / (ds + db))), (1 / dt) / (1 / dt + 1 / ds), (1 / dt) / (1 / dt + 1 / (ds + db))


def K_of(hs, g1):
    return (speed(g1 * np.sqrt(hs)) / S0) ** 2 / hs


def step(x, wid=WID):
    return 0.5 * (1 + np.tanh(x / wid))


def window(t, nslot=10 ** 9):
    if t < 0 or t >= nslot * SLOT:
        return 0.0
    t = t % SLOT
    end = DUTY * SLOT
    return 0.0 if t >= end else 0.5 * (1 - math.cos(math.pi * min(t, end - t, EDGE) / EDGE))


def cw(ramp):
    return (lambda t: 1.0) if ramp <= 0 else (lambda t: 1.0 if t >= ramp else 0.5 * (1 - math.cos(math.pi * max(t, 0.0) / ramp)))


def split_of(m):
    return m if isinstance(m, tuple) else (8 * m, 5 * m, 8 * m)


# ---- closed forms of law G (numpy or torch)
def G_of(p, h, v2=VF_ ** 2):
    y = p * p / (v2 * h)
    return ((y + (y * y + 4) ** 0.5) / 2) ** 0.5


def u_of(p, h):
    return p / (h ** 0.5 * G_of(p, h))


def p_of(u, h):
    return h ** 0.5 * u * (1 - (u / VF_) ** 2) ** -0.25


class Grid:
    """geometry and constants of all rows; arrays [cells or faces, rows]"""

    def __init__(self, geom, rows, m=4, kw=None):
        self.geom, self.rows, self.m = geom, rows, m
        kw = KW if kw is None else kw
        self.kw = kw
        B = len(rows)
        Ls = np.array([r.get("len", MAIN) for r in rows], float) / LU                 # [rows, 3]
        self.L = Ls.sum(1)
        self.b0, self.b1 = Ls[:, 0], Ls[:, 0] + Ls[:, 1]
        self.equal = isinstance(m, str)
        if self.equal:
            nh = int(m[1:])
            half = np.repeat((self.L / nh)[None], nh, 0)
        else:
            n1, n2, n3 = split_of(m)
            half = np.concatenate([np.repeat((Ls[:, 0] / n1)[None], n1, 0), np.repeat((Ls[:, 1] / n2)[None], n2, 0), np.repeat((Ls[:, 2] / n3)[None], n3, 0)])
        self.dx = np.concatenate([half[::-1], half]) if geom == "mirror" else half
        n = self.n = len(self.dx)
        self.xf = np.concatenate([np.zeros((1, B)), np.cumsum(self.dx, 0)]) - (self.L if geom == "mirror" else 0.0)
        if geom == "mirror":                                                          # exactly antisymmetric positions, so that the scheme keeps the parity to rounding
            self.xf = 0.5 * (self.xf - self.xf[::-1])
        self.xc = 0.5 * (self.xf[1:] + self.xf[:-1])
        gS, gG, tS, tG = np.array([stack_g(r.get("stack", (5, 5, 5))) for r in rows]).T
        self.gS, self.gG = gS, gG
        ax = np.abs(self.xc)
        if kw > 0:
            w = kw / LU / (2 * math.atanh(0.8))
            self.fg = step(ax - self.b0[None], w) - step(ax - self.b1[None], w)
        else:
            self.fg = ((ax > self.b0[None]) & (ax < self.b1[None])).astype(float)
        self.ratio_top = 1 + (tG / tS - 1)[None] * self.fg                             # top gate's share against that over an S stretch
        lev = [r.get("lev", {}) for r in rows]
        prof = lambda lv, x: sum(np.array([q.get(e, 0.0) for q in lv])[None] * self.W(e, x) for e in self.names())
        self.hsA, self.hsfA = 1 + prof(lev, self.xc), 1 + prof(lev, self.xf)
        self.switching = any("lam" in r for r in rows)
        if self.switching:
            lev1 = [r.get("lev1", r.get("lev", {})) for r in rows]
            self.dH, self.dHf = 1 + prof(lev1, self.xc) - self.hsA, 1 + prof(lev1, self.xf) - self.hsfA
            ns = max(len(r["lam"]) for r in rows if "lam" in r)
            self.lam = np.array([list(r.get("lam", [0.0] * ns)) for r in rows], float).T            # [slot, rows]
        self.KS1 = K_of(np.ones(B), gS)                                               # m K over an S stretch at density 1
        self.dxf = 0.5 * (self.dx[1:] + self.dx[:-1])
        self.wl, self.wr = self.dx[1:] / (self.dx[1:] + self.dx[:-1]), self.dx[:-1] / (self.dx[1:] + self.dx[:-1])
        self.tau = np.array([r.get("tau", TAU) for r in rows], float)
        self.nu0 = np.array([r.get("nu0", NU0) for r in rows], float)
        self.J = np.array([r.get("J", 0.0) for r in rows], float)
        self.kappa = np.array([r.get("kappa", KAPPA) for r in rows], float)
        if geom == "mirror":
            gc, lc = np.array([r.get("gc", 0.0) for r in rows], float), np.array([max(r.get("lc", 0.0), 1e-6) for r in rows], float) / LU
            p = lambda x: step(x + lc / 2) - step(x - lc / 2)
            nrm = (p(self.xc) * self.dx).sum(0)[None]
            self.Gc, self.Gcf = gc[None] * p(self.xc) / nrm, gc[None] * p(self.xf) / nrm
        self.set_rest(self.lam[0] if self.switching else np.zeros(B))

    def rest(self, lam):
        """rest density, stiffness ... for the level state lam [rows]"""
        hs = self.hsA + lam[None] * self.dH if self.switching else self.hsA
        hsf = self.hsfA + lam[None] * self.dHf if self.switching else self.hsfA
        KS, KG = K_of(hs, self.gS[None]), K_of(hs, self.gG[None])
        return hs, hsf, KS + (KG - KS) * self.fg

    def set_rest(self, lam):
        self.hs, self.hsf, self.K = self.rest(lam)
        self.mc, self.mf = np.sqrt(self.hs), np.sqrt(self.hsf)
        self.mK = self.mc * self.K
        self.mKe = np.stack([self.mf[0] * K_of(self.hsf[0], self.gS), self.mf[-1] * K_of(self.hsf[-1], self.gS)])      # m K at the two ends
        self.Es = self.mK - VF_ ** 2 / (2 * self.mc)

    def names(self):
        return ("Si", "SoL", "SoR", "So", "T") if self.geom == "mirror" else ("S1", "S2", "T")

    def W(self, e, x):
        b0, b1 = self.b0[None], self.b1[None]
        if self.geom == "mirror":
            tc = np.array([r.get("tc", 0.0) for r in self.rows], float)[None] / LU
            return {"Si": lambda: step(x + b0) - step(x - b0), "SoR": lambda: step(x - b1), "SoL": lambda: step(-x - b1), "So": lambda: step(x - b1) + step(-x - b1),
                    "TR": lambda: step(x), "TL": lambda: step(-x), "T": lambda: np.ones_like(x), "TC": lambda: step(x + tc) - step(x - tc), "TO": lambda: 1 - step(x + tc) + step(x - tc)}[e]()
        return {"S1": lambda: step(b0 - x), "S2": lambda: step(x - b1), "T": lambda: np.ones_like(x)}[e]()

    def pot(self, e):
        """potential m K dh_ref per unit amplitude of the electrode's voltage: at the cells [cells, rows], and dh_ref at the two ends [2, rows]"""
        V = np.array([r.get("form", "V") == "V" for r in self.rows])[None]
        w, we = self.W(e, self.xc), self.W(e, self.xf[[0, -1]])
        ratio = self.ratio_top if e.startswith("T") else 1.0
        return np.where(V, w * ratio * self.KS1[None], w * self.mK), np.where(V, we * self.KS1[None] / self.mKe, we)


def smooth_into(v, Z, out, sm):
    """out += sm x fourth difference of v (its sum over the cells is zero)"""
    d = Z[2:-2]
    torch.add(v[2:], v[:-2], out=d)
    d.add_(v[1:-1], alpha=-2)
    o = Z[2:] + Z[:-2]
    o.add_(Z[1:-1], alpha=-2)
    out.addcmul_(o, sm) if isinstance(sm, torch.Tensor) else out.add_(o, alpha=sm)


class Run:
    def __init__(self, geom, rows, m=4, f0=F0, dt_factor=1.0, envs=None, theta=None, seed=0, npp=None, common=None, law=None, kw=None):
        """envs: {name: function of t}; theta: k T in model units (thermal noise at every place of loss); common: rows per block that get the same noise"""
        self.law = law or LAW
        self.prec = PREC
        self.g = g = Grid(geom, rows, m, kw)
        self.geom, self.rows, self.B, self.n = geom, rows, len(rows), g.n
        self.f0, self.w0, self.T0 = f0, 2 * math.pi * f0, 1 / f0
        self.envs = envs or {"cw": cw(0.0)}
        T = self.T = lambda a: torch.tensor(np.asarray(a, float), dtype=self.prec)
        dxm = float(g.dx.min())
        R = np.array([r.get("R", 0.0) for r in rows], float) / ZU
        stiff = max(1e-9, float((2 * R * 2.2).max())) if geom == "quarter" else max(1e-9, float((g.Gc * g.mK).max() * dxm))
        big = np.maximum(g.hs, g.hsA + g.dH) if g.switching else g.hs
        amp = max([0.0] + [sum(abs(d[2]) for d in r.get("dr", []) if d[1] > 0) for r in rows])
        cm = np.sqrt(g.K * (big + min(0.6, 1.5 * amp)) + NU0 / TEE) + min(0.35, amp)                    # fastest wave on a strongly pumped state (own estimate)
        npp = npp or int(math.ceil(self.T0 / min(dt_factor * dxm / CSM, 2.0 * dxm / stiff, dt_factor * CFL * float((g.dx / cm).min()))))
        self.npp, self.dt = npp + (npp % 2), self.T0 / (npp + (npp % 2))
        n, B = self.n, self.B
        self.idx, self.idxf, self.nux = T(1 / g.dx), T(1 / g.dxf), T(g.nu0[None] / (g.dx * TEE))
        self.wl, self.wr = T(g.wl), T(g.wr)
        self.uniform = bool(np.allclose(g.wl, 0.5))
        self.Gc = T(g.Gc) if geom == "mirror" and np.any(g.Gc) else None
        self.new_contact = CONT == "new" and self.Gc is not None
        self.smh = T(np.repeat((-SMOOTH * CSM / 16 / g.KS1)[None], n, 0))             # times 1/dx afterwards
        self.smq = T(np.repeat((-SMOOTH * CSM / (16 * g.dx.mean(0)))[None], n + 1, 0))
        self.load_rest()
        self.chan()
        if geom == "quarter":
            src = np.array([r.get("src", "density") for r in rows])
            self.both, self.pres = torch.tensor(src == "both"), torch.tensor(src == "pressure")
            self.R, self.mK0, self.K0, self.J = T(R), T(g.mKe[0]), T(g.mKe[0] / g.mf[0]), T(g.J)
            self.zk = self.R / self.mK0
        self.Zb, self.Zq = torch.zeros((n + 2, B), dtype=self.prec), torch.zeros((n + 3, B), dtype=self.prec)
        e = lambda k: torch.empty((k, B), dtype=self.prec)
        z = lambda k: torch.zeros((k, B), dtype=self.prec)
        self.phi, self.Hi, self.u, self.qs, self.mF, self.tmp, self.qf, self.kin, self.Bc = e(n), e(n - 1), z(n + 1), e(n), e(n), e(n - 1), z(n + 1), z(n + 1), e(n)
        self.k = [(e(n), z(n + 1), e(n)) for _ in range(2)]
        self.st = (e(n), z(n + 1), e(n))
        self.h, self.P = self.hs.clone(), z(n)
        self.q = self.start_flow()                                                    # law M: the current q;  law G: the momentum per carrier p
        s = T(np.array([r.get("seed", 0.0) for r in rows], float))[None]
        self.h.add_(s * T(np.sin(np.pi * g.xc / (2 * g.L[None]))))
        self.t0, self.step_no = 0.0, 0
        self.theta = None
        if theta is not None:
            self.prepare_noise(theta, seed, common)
        self.fn = None

    def start_flow(self):
        g = self.g
        q = np.repeat(g.J[None], self.n + 1, 0)
        return self.T(q) if self.law == "M" else self.T(p_of(q / g.hsf, g.hsf))

    def load_rest(self):
        """tensors of the rest state (again after every change of the levels)"""
        g, T = self.g, self.T
        self.hs, self.mK, self.imf, self.mfi = T(g.hs), T(g.mK), T(-1 / g.mf[1:-1]), T(g.mf[1:-1])
        self.hsf0, self.mf0 = T(g.hsf[0]), T(g.mf[0])
        fr = np.repeat((1 / g.tau)[None], self.n + 1, 0)
        if self.new_contact:
            fr = fr + g.kappa[None] * g.Gcf * VF_ ** 2 / (2 * g.mf)
        self.gef = T(fr)
        self.fr_np = fr
        self.JH = T(g.J[None] / g.hsf / g.tau[None]) if np.any(g.J) else None
        self.ps = T(p_of(g.J[None] / g.hsf, g.hsf)) if np.any(g.J) else None
        self.Es, self.c0 = T(g.Es), T(-g.mc * VF_ ** 2 - g.Es * g.hs)
        self.Es0 = T(g.mKe[0] - VF_ ** 2 / (2 * g.mf[0]))
        if getattr(self, "theta", None) is not None:
            self.noise_strength()

    def levels_at(self, t):
        """switching levels: rest state at the time t (only when it has changed)"""
        g = self.g
        s = min(max(int(t // SLOT), 0), len(g.lam) - 1)
        loc = t - s * SLOT
        x = min(max((loc - (TC_ - TW_ / 2)) / TW_, 0.0), 1.0) if s + 1 < len(g.lam) else 0.0
        if x <= 0:
            key, lam = ("slot", s), g.lam[s]
        elif x >= 1:
            key, lam = ("slot", s + 1), g.lam[s + 1]
        else:
            key, lam = ("edge", t), g.lam[s] + (g.lam[s + 1] - g.lam[s]) * 0.5 * (1 - math.cos(math.pi * x))
        if key != self.lev_key:
            self.lev_key = key
            g.set_rest(lam)
            self.load_rest()

    lev_key = ("slot", 0)

    def chan(self):
        """the voltages as sums over (harmonic, sine or cosine, envelope): potential at the cells and dh_ref at the ends"""
        g, ch = self.g, {}
        for b, r in enumerate(self.rows):
            for e, k, a, ph, env in r.get("dr", []):
                if a == 0:
                    continue
                if (e, "pot") not in ch:
                    ch[e, "pot"] = g.pot(e)
                w, we = ch[e, "pot"]
                for quad, c in (("s", math.cos(math.radians(ph))), ("c", math.sin(math.radians(ph)))):
                    if abs(c) < 1e-14:
                        continue
                    if (k, quad, env) not in ch:
                        ch[k, quad, env] = [np.zeros((g.n, self.B)), np.zeros((2, self.B))]
                    ch[k, quad, env][0][:, b] += a * c * w[:, b]
                    ch[k, quad, env][1][:, b] += a * c * we[:, b]
        self.ch = [(key, self.T(v[0]), v[1]) for key, v in ch.items() if key[1] in ("s", "c")]
        self.end_swing = [(key, v) for key, _, v in self.ch]
        self.ends_t = [self.T(v) for _, _, v in self.ch]

    def amp(self, key, t):
        k, quad, env = key
        a = k * self.w0 * t
        return self.envs[env](t) * (math.sin(a) if quad == "s" else math.cos(a))

    def face_h(self, h, Hi):
        if self.uniform:
            torch.add(h[1:], h[:-1], out=Hi)
            Hi.mul_(0.5)
        else:
            torch.mul(h[:-1], self.wl, out=Hi)
            Hi.addcmul_(h[1:], self.wr)

    def rates(self, h, q, P, t, out):
        if self.g.switching:
            self.levels_at(t)
        return (self.rates_M if self.law == "M" else self.rates_G)(h, q, P, t, out)

    # ------------------------------------------------------------------ law M, as in cell.py
    def rates_M(self, h, q, P, t, out):
        dh, dq, dP = out
        phi, Hi, u, qs, mF = self.phi, self.Hi, self.u, self.qs, self.mF
        torch.sub(h, self.hs, out=phi)
        phi.mul_(self.mK)
        for key, D, _ in self.ch:
            s = self.amp(key, t)
            if s:
                phi.sub_(D, alpha=s)
        self.face_h(h, Hi)
        torch.div(q[1:-1], Hi, out=u[1:-1])
        if self.geom == "quarter":
            h0, P0, H0 = self.source(h, q, P, t)
            u[0] = q[0] / h0
            u[-1] = q[-1] / (1.5 * h[-1] - 0.5 * h[-2])
        torch.sub(u[1:], u[:-1], out=dP)
        dP.mul_(h).mul_(self.nux).sub_(P, alpha=1 / TEE)
        torch.sub(q[:-1], q[1:], out=dh)
        smooth_into(phi, self.Zb, dh, self.smh)
        dh.mul_(self.idx)
        S = None
        if self.Gc is not None:
            S = -self.Gc * phi
            dh.add_(S)
        torch.add(q[1:], q[:-1], out=qs)
        qs.mul_(qs)
        torch.addcdiv(P, qs, h, value=-0.25, out=mF)                                  # - (q^2/h - P)
        d = dq[1:-1]
        torch.sub(phi[1:], phi[:-1], out=d)
        d.mul_(Hi).mul_(self.imf)
        d.add_(mF[1:]).sub_(mF[:-1])
        d.mul_(self.idxf)
        if self.geom == "quarter":
            phi0 = self.mK0 * (h0 - H0)
            dq[0] = 2 * self.idx[0] * ((mF[0] + q[0] * q[0] / h0 - P0) - h0 / self.mf0 * (phi[0] - phi0))
            dq.addcmul_(q, self.gef, value=-1.0)
            if self.JH is not None:
                dq[1:-1].addcmul_(Hi, self.JH[1:-1])
                dq[0].add_(h0 * self.JH[0])
        else:
            d.addcmul_(q[1:-1], self.gef[1:-1], value=-1.0)
            dq[0] = 0.0
        if self.new_contact:                                                          # leaving fluid takes its own velocity
            Sf = 0.5 * (S[1:] + S[:-1])
            d.addcmul_(u[1:-1], torch.clamp(Sf, max=0.0))
        smooth_into(q, self.Zq, dq, self.smq)
        if self.fn is not None:
            d.addcmul_(self.fn[0][1:-1], torch.sqrt(Hi / self.mfi))
            dP.addcmul_(self.fn[1], torch.sqrt(h))
            if self.fn[2] is not None:
                dh.add_(self.fn[2])
        if self.geom == "mirror":
            dq[0] = 0.0
        dq[-1] = 0.0

    # ------------------------------------------------------------------ law G, PLAN2 1.1
    def rates_G(self, h, p, P, t, out):
        dh, dp, dP = out
        phi, Hi, u, q, kin, Bc, tmp = self.phi, self.Hi, self.u, self.qf, self.kin, self.Bc, self.tmp
        v2 = VF_ ** 2
        torch.sqrt(h, out=phi)
        phi.mul_(v2).addcmul_(h, self.Es).add_(self.c0)                               # v^2 sqrt(h) + E_s h - m v^2 - E_s h_s
        for key, D, _ in self.ch:
            s = self.amp(key, t)
            if s:
                phi.sub_(D, alpha=s)
        self.face_h(h, Hi)
        pin = p[1:-1]
        torch.div(pin * pin, Hi, out=tmp)                                             # Y v^2
        tmp.mul_(1 / v2)
        Gg = torch.sqrt(tmp * tmp + 4.0)
        Gg.add_(tmp).mul_(0.5).sqrt_()                                                # G
        sH = torch.sqrt(Hi)
        torch.div(pin, sH * Gg, out=u[1:-1])
        torch.mul(u[1:-1], Hi, out=q[1:-1])
        torch.mul(sH, Gg.sub_(1.0), out=kin[1:-1])
        kin[1:-1].mul_(v2)
        if self.geom == "quarter":
            h0, P0, H0 = self.source(h, p, P, t)
            g0 = G_of(p[0], h0)
            u[0] = p[0] / (torch.sqrt(h0) * g0)
            q[0] = h0 * u[0]
            kin[0] = v2 * torch.sqrt(h0) * (g0 - 1)
            hL = 1.5 * h[-1] - 0.5 * h[-2]
            u[-1] = self.J / hL
            q[-1] = self.J
            kin[-1] = v2 * torch.sqrt(hL) * ((1 - (u[-1] / VF_) ** 2) ** -0.25 - 1)
        self.wall_flow(q, kin)
        torch.add(kin[1:], kin[:-1], out=Bc)
        Bc.mul_(0.5).add_(phi)
        torch.sub(u[1:], u[:-1], out=dP)
        dP.mul_(h).mul_(self.nux).sub_(P, alpha=1 / TEE)
        torch.sub(q[:-1], q[1:], out=dh)
        smooth_into(phi, self.Zb, dh, self.smh)
        dh.mul_(self.idx)
        S = None
        if self.Gc is not None:
            S = -self.Gc * Bc
            dh.add_(S)
        d = dp[1:-1]
        torch.sub(P[1:], P[:-1], out=d)
        d.mul_(self.mfi).div_(Hi)
        d.sub_(Bc[1:]).add_(Bc[:-1])
        d.mul_(self.idxf)
        if self.geom == "quarter":
            B0 = v2 * torch.sqrt(h0) + kin[0] - self.mf0 * v2 + self.Es0 * (h0 - self.hsf0) - self.mK0 * (H0 - self.hsf0)
            dp[0] = 2 * self.idx[0] * (B0 - Bc[0] + self.mf0 / h0 * (P[0] - P0))
        dp.addcmul_(p, self.gef, value=-1.0)
        if self.ps is not None:
            dp.addcmul_(self.ps, self.gef)
        if self.new_contact:                                                          # entering fluid comes at rest: - max(S, 0) p / h
            Sf = 0.5 * (S[1:] + S[:-1])
            d.addcdiv_(pin * torch.clamp(Sf, min=0.0), Hi, value=-1.0)
        smooth_into(p if self.ps is None else p - self.ps, self.Zq, dp, self.smq)
        if self.fn is not None:
            d.addcmul_(self.fn[0][1:-1], torch.sqrt(self.mfi / Hi))                   # law M's force times m_s/h
            dP.addcmul_(self.fn[1], torch.sqrt(h))
            if self.fn[2] is not None:
                dh.add_(self.fn[2])
        if self.geom == "mirror":
            dp[0] = 0.0
        dp[-1] = 0.0

    def wall_flow(self, q, kin):
        """hook for a cell with a load at its ends (chain)"""

    def source(self, h, q, P, t):
        """source end of a quarter cell: density h0, stress P0 there, and the density H0 that the gates ask for.  (law G: the current is h0 u(p, h0); with a resistance solved by substitution)"""
        H0 = self.hsf0.clone()
        for (key, _, _), e in zip(self.ch, self.ends_t):
            H0 = H0 + e[0] * self.amp(key, t)
        if self.law == "M":
            h0 = H0 - self.zk * (q[0] - self.J)
        else:
            h0 = H0
            if bool((self.zk > 0).any()):
                for _ in range(8):
                    h0 = H0 - self.zk * (h0 * u_of(q[0], h0) - self.J)
        P0 = torch.where((q[0] < 0) & ~self.both, 1.5 * P[0] - 0.5 * P[1], torch.zeros_like(h0))
        if self.law == "M":
            h0 = torch.where(self.pres & (q[0] < 0), torch.sqrt(torch.clamp(h0 * h0 + 2 * P0 / self.K0, min=1e-12)), h0)
        return h0, P0, H0

    # ------------------------------------------------------------------ thermal noise (mirror), PLAN2 1.4
    def prepare_noise(self, theta, seed, common):
        g, n = self.g, self.n
        if self.geom != "mirror":
            raise ValueError("noise: mirror geometry only")
        self.theta = np.array([r.get("theta", theta) for r in self.rows], float)
        self.gen = torch.Generator()
        self.gen.manual_seed(int(seed))
        self.common = common
        self.FM = None
        if SIGMA_NM > 0:
            if np.ptp(g.L) > 1e-12:
                raise ValueError("smoothed noise needs the same lengths in all rows")
            L, sg = float(g.L[0]), SIGMA_NM / LU
            nr = int(math.ceil((2 * L + 8 * sg) / (sg / 2)))                          # raw white numbers every half sigma, 4 sigma beyond each end (a finer raw grid gives the same field: the filter is e^-19 at its limit)
            hr = (2 * L + 8 * sg) / nr
            xr = -L - 4 * sg + (np.arange(nr) + 0.5) * hr
            f = lambda x: np.exp(-0.5 * ((x[:, None] - xr[None]) / sg) ** 2) / (sg * math.sqrt(2 * math.pi)) * math.sqrt(hr)
            self.FM = (self.T(f(g.xf[:, 0])), self.T(f(g.xc[:, 0])))
            self.nraw = nr
        self.noise_strength()

    def noise_strength(self):
        g, th, dt = self.g, self.theta[None], self.dt
        one = SIGMA_NM > 0
        dxf = np.concatenate([g.dx[:1] / 2, g.dxf, g.dx[-1:] / 2])
        self.aq = self.T(np.sqrt(2 * th * self.fr_np / ((1.0 if one else dxf) * dt)))
        self.aP = self.T(np.sqrt(2 * th * g.nu0[None] / (TEE ** 2 * (1.0 if one else g.dx) * dt * g.mc)))
        self.aG = self.T(np.sqrt(2 * th * g.Gc / ((1.0 if one else g.dx) * dt))) if self.Gc is not None else None

    def noise(self):
        nb = self.common or self.B
        raw = lambda k: torch.randn((k, nb), dtype=self.prec, generator=self.gen)
        if self.FM is None:
            r = [raw(self.n + 1), raw(self.n), raw(self.n) if self.aG is not None else None]
        else:
            r = [self.FM[0] @ raw(self.nraw), self.FM[1] @ raw(self.nraw), self.FM[1] @ raw(self.nraw) if self.aG is not None else None]
        if nb != self.B:
            r = [None if a is None else a.repeat(1, self.B // nb) for a in r]
        self.fn = (self.aq * r[0], self.aP * r[1], self.aG * r[2] if self.aG is not None else None)

    # ------------------------------------------------------------------ one step of Runge-Kutta 4
    def one_step(self, t):
        h, q, P, st, dt = self.h, self.q, self.P, self.st, self.dt
        k, a = self.k
        self.rates(h, q, P, t, k)
        self.finish_step(t)

    def finish_step(self, t):
        h, q, P, st, dt = self.h, self.q, self.P, self.st, self.dt
        k, a = self.k
        src = k
        for f, w in ((0.5, 2.0), (0.5, 2.0), (1.0, 1.0)):
            torch.add(h, src[0], alpha=f * dt, out=st[0]), torch.add(q, src[1], alpha=f * dt, out=st[1]), torch.add(P, src[2], alpha=f * dt, out=st[2])
            self.rates(st[0], st[1], st[2], t + f * dt, a)
            k[0].add_(a[0], alpha=w), k[1].add_(a[1], alpha=w), k[2].add_(a[2], alpha=w)
            src = a
        h.add_(k[0], alpha=dt / 6), q.add_(k[1], alpha=dt / 6), P.add_(k[2], alpha=dt / 6)
        self.fn = None

    def look(self, t, um, hm, ua):
        """largest speed and lowest density of the state just handed to rates(); lost rows are set to rest"""
        h, q, P, k = self.h, self.q, self.P, self.k[0]
        v, j = self.u.abs().max(0)
        lo = h.min(0).values
        ua = torch.where(v > um, j, ua)
        um, hm = torch.maximum(um, v), torch.minimum(hm, lo)
        bad = ~((v < 2.0) & (lo > 1e-3) & torch.isfinite(q).all(0))
        if bool(bad.any()):
            w = bad.numpy() & np.isnan(self.dead)
            self.dead[w] = t
            h[:, bad], q[:, bad], P[:, bad] = self.hs[:, bad], self.start_flow()[:, bad], 0.0
            for _, D, _ in self.ch:
                D[:, bad] = 0.0
            um = torch.nan_to_num(um, nan=9.0)
            self.rates(h, q, P, t, k)
        return um, hm, ua

    def go(self, nper, every=8, harm=(0, 1, 2, 3), keep=False, stop=None, log=None):
        """advance by nper carrier periods.  Returns a dict as cell.py's go: Z[quantity][harmonic][period, row] with y = Im(Z exp(i k w0 t)) (harmonic 0: the mean); quantities L, R (density minus
        what the gates ask for at the two ends), C (density at x = 0 minus the rest density there), S (current at a source end); umax, hmin, charge [period, row]; dead [row]"""
        g, dt, npp, B = self.g, self.dt, self.npp, self.B
        mid = self.n // 2
        quant = ("L", "R", "C") if self.geom == "mirror" else ("R", "S")
        Z = {a: {k: np.zeros((nper, B), complex) for k in harm} for a in quant}
        umax, hmin, uat = np.zeros((nper, B)), np.zeros((nper, B)), np.zeros((nper, B))
        charge = np.zeros((nper, B))
        if not hasattr(self, "dead"):
            self.dead = np.full(B, np.nan)
        raw = {a: [] for a in quant}
        times = []
        tic = time.time()
        h, q, P = self.h, self.q, self.P
        for per in range(nper):
            ts = self.t0 + (self.step_no + np.arange(npp)) * dt
            ends = {key: np.array([self.amp(key, t) for t in ts])[:, None] * v[:, None, :] for key, v in self.end_swing}       # [2, npp, rows]
            rec = {a: torch.empty((npp, B), dtype=self.prec) for a in quant}
            um, hm, ua = torch.zeros(B, dtype=self.prec), torch.full((B,), 9.0, dtype=self.prec), torch.zeros(B, dtype=torch.long)
            for i in range(npp):
                t = float(ts[i])
                if self.theta is not None:
                    self.noise()
                rec["R"][i] = 1.5 * h[-1] - 0.5 * h[-2]
                if self.geom == "mirror":
                    rec["L"][i] = 1.5 * h[0] - 0.5 * h[1]
                    rec["C"][i] = 0.5 * (h[mid - 1] + h[mid])
                self.rates(h, q, P, t, self.k[0])
                if self.geom == "quarter":
                    rec["S"][i] = q[0] if self.law == "M" else self.qf[0]
                if i % every == 0:
                    um, hm, ua = self.look(t, um, hm, ua)
                self.finish_step(t)
            self.step_no += npp
            for a in quant:
                y = rec[a].numpy().astype(float)
                if a in ("L", "R"):
                    y = y - g.hsf[0 if a == "L" else -1][None] - sum(v[0 if a == "L" else 1] for v in ends.values())
                elif a == "C":
                    y = y - g.hsf[mid][None]
                for kk in harm:
                    Z[a][kk][per] = y.mean(0) if kk == 0 else 2j * (y * np.exp(-1j * kk * self.w0 * ts)[:, None]).mean(0)
                if keep:
                    raw[a].append(y)
            times.append(float(ts[0]))
            umax[per], hmin[per], uat[per] = um.numpy(), hm.numpy(), g.xf[ua.numpy(), np.arange(B)] * LU
            charge[per] = ((h.numpy() - g.hs) * g.dx).sum(0)
            if log and (per + 1) % log == 0:
                print("      period %d of %d, %.0f s" % (per + 1, nper, time.time() - tic), flush=True)
            if stop and stop(per, Z, umax):
                nper = per + 1
                break
        cut = lambda a: a[:nper]
        res = dict(Z={a: {k: cut(v) for k, v in d.items()} for a, d in Z.items()}, umax=cut(umax), hmin=cut(hmin), uat=cut(uat), charge=cut(charge), t=np.array(times), dead=self.dead.copy(),
                   npp=npp, seconds=time.time() - tic)
        if self.geom == "mirror":
            res["odd"] = {k: 0.5 * (res["Z"]["R"][k] - res["Z"]["L"][k]) for k in harm}
            res["even"] = {k: 0.5 * (res["Z"]["R"][k] + res["Z"]["L"][k]) for k in harm}
        if keep:
            res["raw"] = {a: np.concatenate(v) for a, v in raw.items()}
            res["ts"] = self.t0 + np.arange(len(res["raw"]["R"])) * dt
        return res


class Slots(Run):
    """rows of slots with the read of PLAN2 1.5.  run(nslot) returns
       y[slot, read, rows]     the arm's output phasor, odd part of the two ends (mirror)
       yR, yL                  the two ends
       old[slot, read, rows]   Part VI's y (density at the wall minus h_ref), odd part
       even2[slot, rows]       size of the even 2-THz part of the density read at the walls over the period of the second read end
       umax, hmin, dead, umax_slot, hmin_slot"""

    def run(self, nslot, reads=READS, every=4, log=None, t_end=None, tail=True):
        g, dt, npp, B, w0 = self.g, self.dt, self.npp, self.B, self.w0
        self.dead = np.full(B, np.nan)
        nr = len(reads)
        Vp = np.zeros((nslot, nr, 2, B), complex)
        ap = np.zeros((nslot, nr, 2, B), complex)
        od = np.zeros((nslot, nr, 2, B), complex)
        h2 = np.zeros((nslot, 2, B), complex)
        um, hm, ua = torch.zeros(B, dtype=self.prec), torch.full((B,), 9.0, dtype=self.prec), torch.zeros(B, dtype=torch.long)
        us, hsl = np.zeros((nslot, B)), np.full((nslot, B), 9.0)
        win = [(s, j, int(round((s * SLOT + r) / dt))) for s in range(nslot) for j, r in enumerate(reads)]
        kend = max(w[2] for w in win)
        if t_end is not None:
            kend = int(round(t_end / dt))
        h, q, P = self.h, self.q, self.P
        coef = np.zeros((nslot, 2, 3, B))                                             # m K, m/h_s at the walls in the slot;  factor of the read
        tic, first = time.time(), 0
        for k in range(kend):
            t = k * dt
            if self.theta is not None:
                self.noise()
            self.rates(h, q, P, t, self.k[0])
            while first < len(win) and win[first][2] <= k:
                first += 1
            hit = [w for w in win[first:first + nr + 1] if w[2] - npp <= k < w[2]]
            if hit:
                e1 = 2j / npp * complex(math.cos(w0 * t), -math.sin(w0 * t))
                hw = torch.stack([1.5 * h[0] - 0.5 * h[1], 1.5 * h[-1] - 0.5 * h[-2]]).numpy().astype(float)
                Pw = torch.stack([1.5 * P[0] - 0.5 * P[1], 1.5 * P[-1] - 0.5 * P[-2]]).numpy().astype(float)
                sw = sum((self.amp(key, t) * v for key, v in self.end_potential), np.zeros((2, B)))      # potential of the fast voltages at the walls (m K dh_ref)
                hsw, mKe, mw = g.hsf[[0, -1]], g.mKe, g.mf[[0, -1]]
                V = mKe * (hw - hsw) - sw - mw / hsw * Pw
                for s, j, _ in hit:
                    Vp[s, j] += V * e1
                    ap[s, j] += sw / mKe * e1
                    od[s, j] += (hw - hsw - sw / mKe) * e1
                    if j == min(1, nr - 1):
                        h2[s] += (hw - sw / mKe) * (2j / npp * np.exp(-2j * w0 * t))
            if k % every == 0:
                um, hm, ua = self.look(t, um, hm, ua)
                s = min(int(t // SLOT), nslot - 1)
                us[s], hsl[s] = np.maximum(us[s], self.u.abs().max(0).values.numpy()), np.minimum(hsl[s], h.min(0).values.numpy())
            self.finish_step(t)
            if log and (k + 1) % log == 0:
                print("      step %d of %d, %.0f s" % (k + 1, kend, time.time() - tic), flush=True)
        self.step_no += kend
        s = 1j * w0
        nuh = NU0 / (1 + s * TEE)
        y = np.zeros((nslot, nr, 2, B), complex)
        for sl in range(nslot):
            if g.switching:
                hs, hsf, K = g.rest(g.lam[sl])
                hw = hsf[[0, -1]]
            else:
                hw = g.hsfA[[0, -1]]
            mw = np.sqrt(hw)
            mKe = mw * np.stack([K_of(hw[0], g.gS), K_of(hw[1], g.gS)])
            f = mw / hw * nuh * s
            y[sl] = (Vp[sl] - f[None] * ap[sl]) / (mKe + f)[None]
        return dict(y=0.5 * (y[:, :, 1] - y[:, :, 0]), yR=y[:, :, 1], yL=y[:, :, 0], old=0.5 * (od[:, :, 1] - od[:, :, 0]), even2=np.abs(0.5 * (h2[:, 1] + h2[:, 0])), umax=um.numpy().copy(), hmin=hm.numpy().copy(),
                    umax_slot=us, hmin_slot=hsl, dead=self.dead.copy(), npp=npp, seconds=time.time() - tic)

    def chan(self):
        super().chan()
        self.end_potential = [(key, v * self.g.mKe) for key, _, v in self.ch]          # form V: does not depend on the levels


def rate_matrix(geom, row, m=4, f0=F0, eps=1e-7, law=None, kw=None):
    """matrix of the linearised program around rest (or around the drift of a uniform channel), from the program itself; fields (h, q or p on the faces that move, P)"""
    r = {k: v for k, v in row.items() if k not in ("dr", "seed")}
    n = Grid(geom, [r], m, kw).n
    lo = 1 if geom == "mirror" else 0
    nq = n - 1 if geom == "mirror" else n
    N = 2 * n + nq
    c = Run(geom, [r] * N, m, f0, law=law, kw=kw)
    M = np.zeros((N, N))
    base = (c.h.clone(), c.q.clone(), c.P.clone())
    for sgn in (1, -1):
        h, q, P = base[0].clone(), base[1].clone(), base[2].clone()
        for j in range(n):
            h[j, j] += sgn * eps
            P[j, n + nq + j] += sgn * eps
        for j in range(nq):
            q[lo + j, n + j] += sgn * eps
        c.rates(h, q, P, 0.0, c.k[0])
        dh, dq, dP = [a.numpy().copy() for a in c.k[0]]
        M += sgn * np.concatenate([dh, dq[lo:lo + nq], dP]) / (2 * eps)
    return M, c.g, (n, nq, lo)


def free_waves(geom, row, m=4, f0=F0, top=4.5, law=None, kw=None):
    """free waves exp(s t) with 0.3 f0 < f < top f0, sorted by frequency: list of dict(f in units of f0, decay per time unit, parity '+' even / '-' odd / '' (quarter))"""
    M, g, (n, nq, lo) = rate_matrix(geom, row, m, f0, law=law, kw=kw)
    s, V = np.linalg.eig(M)
    out = []
    for i in np.argsort(s.imag):
        f = s[i].imag / (2 * math.pi * f0)
        if 0.3 < f < top and s[i].real > -1.2:
            v = V[:n, i]
            par = ""
            if geom == "mirror":
                a = np.vdot(v[::-1], v).real / np.vdot(v, v).real
                par = "+" if a > 0 else "-"
            out.append(dict(f=float(f), decay=float(-s[i].real), parity=par, s=complex(s[i])))
    return out
