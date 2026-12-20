# -*- coding: utf-8 -*-
"""Part VI study3, phase role (second code). New module; uses va_h_core.step_RMp (Part V's second code, unchanged)
for every time step. Adds, per BRIEF3 Section 4:
  - cells from a stack (d_top, d_S, d_back) and S-gate widths, cut so that the zero-drift lossless fundamental is
    the carrier (va_c_core.fund_tm), stiffness from the closed form (sbg_ref.speed_eq1);
  - the rest density h_s(x) = 1 + s1 W1(x) + s2 W2(x) (tanh edges as Part V's pump profile, 10 nm 10-90 %), with the
    stiffness K = [s(h_s n0; C)/S0]^2 / h_s per grid point (Section 4.6); h_ref = h_s;
  - a drift current J (already in step_RMp: the drag term -(q - h J / Hs)/tau);
  - a linearisation of one full time step (h, q and the viscous stress) about the drifting steady state: threshold,
    decay rates, small-signal response to a clamp drive, to an h_ref swing (S gate or top gate);
  - a batched time-domain integrator (TEngine) with static or slot-switched S-gate shifts (raised-cosine edges, K
    moving with h_s), CW or slot-window clamp drive, band noise and one-way links as in va_h_core.PEngine.
No pump anywhere (p = 0)."""
import sys, os, math, json
import numpy as np
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sbg_ref as R
import va_c_core as cc
import va_h_core as hc
from va_h_core import F0, TAU, NU0_353, TEE_353, UCEIL, UT_PS, W0, TP

L_NM = 576.62
N0 = R.N_OP
S0 = R.speed_eq1(N0, R.cap(10e-9))
VF_U = 0.429
PEDGE_NM = 10.0
WT = hc.tanh_w(PEDGE_NM)          # tanh width (model units) of a 10-nm 10-90 % edge
SLOT = 14.49 / UT_PS


def Kclosed(h, C):
    """K of a stretch with capacitance C at relative rest density h (Section 4.6)."""
    return (R.speed_eq1(h * N0, C) / S0) ** 2 / h


def Kpoly(C, deg=10):
    # used only for time-switched profiles; relative error 1.5e-6 on h_s in [0.5, 1.5] (was deg 8 on [0.3, 1.7]: 1e-3)
    hs = np.linspace(0.5, 1.5, 201)
    ks = np.array([Kclosed(h, C) for h in hs])
    c = np.polyfit(hs - 1.0, ks, deg)
    err = float(np.max(np.abs(np.polyval(c, hs - 1.0) - ks)))
    return c, err


# ---------------- cells ----------------
def make_cell(name, d_top=2e-9, d_S=2e-9, d_back=2e-9, frac=0.76, ratio=(1.0, 1.0), single=None, gi=False, st_fixed=None):
    """frac: fraction of the cell covered by the two S gates together; ratio: source-side : drain-side widths.
    single='drain': one S gate under the drain half only. gi=True: Part I's cell (K = 1, 576.62 nm, no S gates)."""
    if gi:
        st = [(L_NM, 1.0)]; Cs = [R.cap(10e-9)]
        return dict(name=name, st_nm=[L_NM], C=Cs, K=[1.0], Sidx=[None], L_nm=L_NM, vS=None, b0=None, b1=None,
                    stack=None)
    C_S = R.cap(d_top) + R.cap(d_S)
    C_G = R.cap(d_top) + R.cap(d_S + d_back)
    K_S = Kclosed(1.0, C_S); K_G = Kclosed(1.0, C_G)
    if single == "drain":
        prop = [0.5, 0.5]; Cl = [C_G, C_S]; Sidx = [None, 2]
    else:
        a, b = ratio
        prop = [frac * a / (a + b), 1 - frac, frac * b / (a + b)]; Cl = [C_S, C_G, C_S]; Sidx = [1, None, 2]
    Kl = [Kclosed(1.0, c) for c in Cl]
    f = cc.fund_tm([(p, k, 1.0) for p, k in zip(prop, Kl)])
    lam = f / F0
    st_nm = [p * lam * L_NM for p in prop]
    if st_fixed is not None:                       # BRIEF3 4.3: the common matrix uses exactly the brief's lengths
        st_nm = list(st_fixed)
    x = np.cumsum(st_nm)
    if single == "drain":
        b0, b1 = None, x[0]
    else:
        b0, b1 = x[0], x[1]
    vS = 1.602176634e-19 * N0 / R.cap(d_S)     # volts per unit sigma, parallel plates
    return dict(name=name, st_nm=st_nm, C=Cl, K=Kl, Sidx=Sidx, L_nm=float(sum(st_nm)), vS=vS, b0=b0, b1=b1,
                stack=(d_top, d_S, d_back), K_S=K_S, K_G=K_G, fund_check=cc.fund_tm([(l / L_NM, k, 1.0) for l, k in zip(st_nm, Kl)]))


FRAC0 = 439.0 / 576.6                               # Part V's proportions 219.5 : 137.6 : 219.5 (va_cell.PROP)
G0 = lambda: make_cell("G0", frac=FRAC0, st_fixed=(109.967, 68.936, 109.967))          # BRIEF3 4.3
G1 = lambda: make_cell("G1", d_top=5e-9, d_S=5e-9, d_back=5e-9, frac=FRAC0, st_fixed=(136.056, 85.290, 136.056))
GI = lambda: make_cell("GI", gi=True)


def grid(cell, ncell=240):
    n = ncell
    Lu = cell["L_nm"] / L_NM
    dx = Lu / n
    x = (np.arange(n) + 0.5) * dx
    edges = np.cumsum(cell["st_nm"])[:-1] / L_NM
    idx = np.searchsorted(edges, x)
    Cg = np.array([cell["C"][i] for i in idx])
    W1 = np.zeros(n); W2 = np.zeros(n); W10 = 0.0; W20 = 0.0
    if cell["b0"] is not None:
        b0 = cell["b0"] / L_NM
        W1 = 0.5 * (1 - np.tanh((x - b0) / WT)); W10 = 0.5 * (1 - math.tanh((0 - b0) / WT))
    if cell["b1"] is not None:
        b1 = cell["b1"] / L_NM
        W2 = 0.5 * (1 + np.tanh((x - b1) / WT)); W20 = 0.5 * (1 + math.tanh((0 - b1) / WT))
    Cu = sorted(set(cell["C"]))
    polys = {c: Kpoly(c)[0] for c in Cu}
    PC = np.stack([polys[c] for c in Cg])                        # n x (deg+1)
    PC0 = polys[cell["C"][0]]
    return dict(n=n, dx=dx, x=x, W1=W1, W2=W2, W10=W10, W20=W20, Cg=Cg, PC=PC, PC0=PC0, C0=cell["C"][0])


def profile(g, s1, s2, exact=True):
    """Hs, K (grid), hs0, K0 for shifts s1, s2."""
    Hs = 1.0 + s1 * g["W1"] + s2 * g["W2"]
    hs0 = 1.0 + s1 * g["W10"] + s2 * g["W20"]
    if exact:
        K = np.array([Kclosed(h, c) for h, c in zip(Hs, g["Cg"])])
        K0 = Kclosed(hs0, g["C0"])
    else:
        K = np.array([np.polyval(p, h - 1) for p, h in zip(g["PC"], Hs)]); K0 = np.polyval(g["PC0"], hs0 - 1)
    return Hs, K, hs0, K0


def dt_for(g, Hs, K, J, visc):
    cmax = float(np.sqrt(np.max(K * Hs))); umax = abs(J) / float(np.min(Hs))
    d0 = 0.4 * g["dx"] / (cmax * 1.2 + umax)
    if visc:
        d0 = min(d0, 0.5 * TEE_353)
    m = int(math.ceil(TP / d0))
    return TP / m, m


# ---------------- linearisation of one full step ----------------
class Lin:
    """One time step U -> F(U) of step_RMp (+ viscous stress) for one cell at fixed J, s1, s2. U = [h, q, (Pf)]."""

    def __init__(self, cell, J, s1=0.0, s2=0.0, visc=True, ncell=240, m=None):
        self.cell = cell; self.J = J; self.visc = visc
        g = grid(cell, ncell); self.g = g; n = g["n"]; self.n = n
        Hs, K, hs0, K0 = profile(g, s1, s2)
        if m is None:
            dt, m = dt_for(g, Hs, K, J, visc)
        else:
            dt = TP / m
        self.dt, self.m = dt, m
        f64 = torch.float64
        T = lambda a: torch.tensor(np.asarray(a, float), dtype=f64)
        self.Hs = T(Hs)[None]; self.K = T(K)[None]; self.hs0 = T([hs0]); self.K0 = T([K0])
        self.dxt = T([g["dx"]]); self.dtt = T([dt]); self.Jt = T([J]); self.taut = T([TAU])
        self.nu = T([NU0_353]); self.tee = T([TEE_353])
        self.N = 3 * n + 1 if visc else 2 * n
        self.U0 = None

    def phi(self, U, sC=None, dR=None, dr0=None):
        M = U.shape[0]; n = self.n
        h = U[:, :n]; q = U[:, n:2 * n]
        H0 = self.hs0.expand(M).clone()
        if sC is not None:
            H0 = H0 + sC
        z = torch.zeros(M, n, dtype=torch.float64)
        dRm = z if dR is None else dR
        dr0m = torch.zeros(M, dtype=torch.float64) if dr0 is None else dr0
        vis = None
        if self.visc:
            Pf = U[:, 2 * n:].clone()
            vis = (Pf, self.nu.expand(M), self.tee.expand(M))
        hn, qn = hc.step_RMp(h, q, self.Hs.expand(M, -1), self.hs0.expand(M), dRm, dr0m, self.K.expand(M, -1),
                             self.K0.expand(M), self.Jt.expand(M), H0, self.dxt.expand(M), self.dtt.expand(M),
                             self.taut.expand(M), vis)
        if self.visc:
            return torch.cat([hn, qn, vis[0]], 1)
        return torch.cat([hn, qn], 1)

    def jac(self, U, eps=1e-7):
        I = torch.eye(self.N, dtype=torch.float64)
        R_ = self.phi(torch.cat([U + eps * I, U - eps * I], 0))
        return ((R_[:self.N] - R_[self.N:]) / (2 * eps)).T

    def steady(self, tol=1e-13, it=30):
        n = self.n
        U = torch.cat([self.Hs[0], self.Jt.expand(n)] + ([torch.zeros(n + 1, dtype=torch.float64)] if self.visc else []))[None]
        I = torch.eye(self.N, dtype=torch.float64)
        res = None
        for _ in range(it):
            G = self.phi(U)[0] - U[0]
            res = float(G.abs().max())
            if res < tol:
                break
            A = self.jac(U)
            U = U + torch.linalg.solve(A - I, -G[:, None])[:, 0][None]
        self.U0 = U; self.res = res
        self.A = self.jac(U).numpy()
        return U

    def eig(self):
        if self.U0 is None:
            self.steady()
        mu = np.linalg.eigvals(self.A)
        lam = np.log(mu.astype(complex)) / self.dt
        ok = (np.abs(lam.imag) > 0.3) & (np.abs(lam.imag) < 30.0) & (lam.imag > 0)
        lp = lam[ok]
        o = np.argsort(-lp.real)
        lp = lp[o]
        near = np.where(np.abs(lp.imag - W0) < 0.4 * W0)[0]
        kf = int(near[0]) if len(near) else 0
        return dict(sigma=float(lp[0].real), omega=float(lp[0].imag), sigma_f=float(lp[kf].real), omega_f=float(lp[kf].imag),
                    lead=[(float(z.real), float(z.imag)) for z in lp[:4]])

    def bvec(self, kind="clamp", W=None, W0v=0.0, eps=1e-7):
        """input vector(s): 'clamp' -> drive at the source clamp; 'href' -> h_ref swing with profile W (grid) and
        W0v at x = 0, the clamp following (returns (b_R, b_C): b_R acts at t + dt/2, b_C at t)."""
        if self.U0 is None:
            self.steady()
        U = self.U0
        if kind == "clamp":
            s = torch.tensor([eps, -eps], dtype=torch.float64)
            Rr = self.phi(torch.cat([U, U], 0), sC=s)
            return ((Rr[0] - Rr[1]) / (2 * eps)).numpy()
        Wt = torch.tensor(W, dtype=torch.float64)[None]
        dR = torch.cat([eps * Wt, -eps * Wt], 0); dr0 = torch.tensor([eps * W0v, -eps * W0v], dtype=torch.float64)
        Rr = self.phi(torch.cat([U, U], 0), dR=dR, dr0=dr0)
        bR = ((Rr[0] - Rr[1]) / (2 * eps)).numpy()
        s = torch.tensor([eps * W0v, -eps * W0v], dtype=torch.float64)
        Rc = self.phi(torch.cat([U, U], 0), sC=s)
        bC = ((Rc[0] - Rc[1]) / (2 * eps)).numpy()
        return bR, bC

    def resp(self, f=F0, kind="clamp", W=None, W0v=0.0):
        """drain density phasor per unit input at frequency f (model units): y = Im(Z e^{i w t})."""
        w = 2 * math.pi * f
        z = np.exp(1j * w * self.dt)
        if kind == "clamp":
            b = self.bvec("clamp").astype(complex)
        else:
            bR, bC = self.bvec("href", W, W0v)
            b = bR * np.exp(1j * w * self.dt / 2) + bC
        X = np.linalg.solve(z * np.eye(self.N) - self.A, b)
        return complex(X[self.n - 1])

    def umax0(self):
        n = self.n; U = self.U0[0]
        return float((U[n:2 * n] / U[:n]).abs().max())


def threshold(cell, visc, s1=0.0, s2=0.0, Jlo=0.02, Jhi=0.45, tol=2e-6, ncell=240):
    """J at which the leading physical mode's growth rate crosses zero (regula falsi); returns J_th, bracket, sigmas."""
    def sg(J):
        L = Lin(cell, J, s1, s2, visc, ncell); L.steady(); return L.eig()["sigma"]
    a, b = Jlo, Jhi
    fa, fb = sg(a), sg(b)
    if not (fa < 0 < fb):
        # scan
        Js = np.linspace(Jlo, Jhi, 12); ss = [sg(J) for J in Js]
        k = [i for i in range(11) if ss[i] < 0 <= ss[i + 1]]
        if not k:
            return None, None, list(zip(Js.tolist(), ss))
        a, b, fa, fb = Js[k[0]], Js[k[0] + 1], ss[k[0]], ss[k[0] + 1]
    while b - a > tol:
        mm = a - fa * (b - a) / (fb - fa)
        if not (a + 0.05 * (b - a) < mm < b - 0.05 * (b - a)):
            mm = 0.5 * (a + b)
        fm = sg(mm)
        if fm < 0:
            a, fa = mm, fm
        else:
            b, fb = mm, fm
    Jt = a - fa * (b - a) / (fb - fa)
    return float(Jt), (float(a), float(fa), float(b), float(fb)), None


def mach(cell, J, s=0.0):
    """M over an S stretch (the S stretch of the cell; GI: the one stretch), unshifted."""
    if cell["vS"] is None:
        return J / math.sqrt(cell["K"][0])
    return J / ((1 + s) * math.sqrt(cell["K_S"]))


# ---------------- time domain ----------------
def rc_edge(u):
    u = torch.clamp(u, 0.0, 1.0)
    return 0.5 * (1 - torch.cos(math.pi * u))


class TEngine:
    """rows: dicts with keys
       cell, J, visc (bool), s1, s2 (static shifts) or sched=dict(l1=[...], l2=[...], slot, tc, te): per-slot levels,
         switching from level k-1 to level k centred at k*slot + tc with raised-cosine width te;
       drive: None | dict(kind='cw', amp, ph=deg, f=F0) | dict(kind='bits', amp, ph, bits=[...], slot, duty, edge, off)
       noise: None | dict(amp, seed, ntone=64, bw=0.5 F0)
       links: [(src_row, gain, delay_steps)]  (drain dh of src, running mean of 2 carrier periods removed)
       init: 'steady' (Newton steady state at the initial shifts) or None (h = Hs, q = J)."""

    def __init__(self, rows, ncell=240, sample=0.04, m=None):
        self.rows = rows; B = len(rows); self.B = B
        gs = [grid(r["cell"], ncell) for r in rows]; n = gs[0]["n"]; self.n = n; self.gs = gs
        f64 = torch.float64; T = lambda a: torch.tensor(np.asarray(a, float), dtype=f64); self.T = T
        ms = []
        for r, g in zip(rows, gs):
            lv = [(r.get("s1", 0.0), r.get("s2", 0.0))]
            if r.get("sched"):
                lv += list(zip(r["sched"]["l1"], r["sched"]["l2"]))
            for (a, b) in lv:
                Hs, K, _, _ = profile(g, a, b)
                ms.append(dt_for(g, Hs, K, r["J"], r.get("visc", True))[1])
        self.m = max(ms) if m is None else m
        self.dt = TP / self.m
        self.dxt = T([g["dx"] for g in gs]); self.dtt = T([self.dt] * B)
        self.J = T([r["J"] for r in rows]); self.tau = T([TAU] * B)
        self.nu = T([NU0_353 if r.get("visc", True) else 0.0 for r in rows]); self.tee = T([TEE_353] * B)
        self.has_vis = any(r.get("visc", True) for r in rows)
        self.W1 = T([g["W1"] for g in gs]); self.W2 = T([g["W2"] for g in gs])
        self.W10 = T([g["W10"] for g in gs]); self.W20 = T([g["W20"] for g in gs])
        self.PC = torch.stack([T(g["PC"]) for g in gs]); self.PC0 = torch.stack([T(g["PC0"]) for g in gs])
        self.sw = any(r.get("sched") for r in rows)
        # static profiles (exact closed form)
        Hs_l, K_l, h0_l, K0_l = [], [], [], []
        for r, g in zip(rows, gs):
            Hs, K, h0, K0 = profile(g, r.get("s1", 0.0), r.get("s2", 0.0))
            Hs_l.append(Hs); K_l.append(K); h0_l.append(h0); K0_l.append(K0)
        self.Hs = T(Hs_l); self.K = T(K_l); self.hs0 = T(h0_l); self.K0 = T(K0_l)
        if self.sw:
            nl = max(len(r["sched"]["l1"]) for r in rows if r.get("sched"))
            L1 = np.zeros((B, nl + 1)); L2 = np.zeros((B, nl + 1)); self.has_sched = T([1.0 if r.get("sched") else 0.0 for r in rows])
            sl = np.ones(B); tc = np.zeros(B); te = np.ones(B)
            for i, r in enumerate(rows):
                sc = r.get("sched")
                if sc:
                    l1 = list(sc["l1"]); l2 = list(sc["l2"])
                    L1[i, :len(l1)] = l1; L2[i, :len(l2)] = l2; L1[i, len(l1):] = l1[-1]; L2[i, len(l2):] = l2[-1]
                    sl[i] = sc["slot"]; tc[i] = sc["tc"]; te[i] = sc["te"]
                else:
                    L1[i] = r.get("s1", 0.0); L2[i] = r.get("s2", 0.0)
            self.L1 = T(L1); self.L2 = T(L2); self.sl = T(sl); self.tc = T(tc); self.te = T(te); self.nl = nl
        # drive
        dv = [r.get("drive") for r in rows]
        self.d_amp = T([d["amp"] if d else 0.0 for d in dv]); self.d_ph = T([math.radians(d.get("ph", 0.0)) if d else 0.0 for d in dv])
        self.d_w = T([2 * math.pi * d.get("f", F0) if d else W0 for d in dv])
        self.d_cw = T([1.0 if (d and d["kind"] == "cw") else 0.0 for d in dv])
        nb = max([len(d["bits"]) for d in dv if d and d["kind"] == "bits"] + [1])
        bits = np.zeros((B, nb + 1))
        for i, d in enumerate(dv):
            if d and d["kind"] == "bits":
                bits[i, :len(d["bits"])] = d["bits"]
        self.bits = T(bits); self.nb = nb
        self.d_slot = T([d.get("slot", SLOT) if d else SLOT for d in dv]); self.d_span = T([d.get("duty", 0.8) * d.get("slot", SLOT) if d else 1.0 for d in dv])
        self.d_edge = T([d.get("edge", 4.0) if d else 4.0 for d in dv]); self.d_off = T([d.get("off", 0.0) if d else 0.0 for d in dv])
        # noise (as PEngine)
        nz = [r.get("noise") for r in rows]
        A = np.zeros((B, 64)); Fq = np.zeros((B, 64)); Ph = np.zeros((B, 64))
        for i, z in enumerate(nz):
            if z:
                rng = np.random.default_rng(z.get("seed", 1)); k = z.get("ntone", 64)
                f = F0 + z.get("bw", 0.5 * F0) * (np.arange(k) + rng.random(k)) / k - 0.5 * z.get("bw", 0.5 * F0)
                Fq[i, :k] = f; Ph[i, :k] = rng.random(k) * 2 * math.pi; A[i, :k] = z["amp"] / math.sqrt(k)
        self.has_noise = bool(np.any(A != 0)); self.nz_A = T(A); self.nz_W = T(2 * math.pi * Fq); self.nz_P = T(Ph)
        # links
        lk = [r.get("links", []) for r in rows]
        self.has_links = any(len(l) for l in lk)
        if self.has_links:
            L = max(len(l) for l in lk)
            src = np.zeros((B, L), int); gn = np.zeros((B, L)); dl = np.zeros((B, L), int)
            for i, l in enumerate(lk):
                for j, (s, g_, d) in enumerate(l):
                    src[i, j] = s; gn[i, j] = g_; dl[i, j] = d
            self.l_src = torch.tensor(src); self.l_g = T(gn); self.l_d = torch.tensor(dl)
            self.Kmean = int(round(2.0 / F0 / self.dt)); self.Lbuf = int(dl.max()) + self.Kmean + 2
        self.sample = sample
        # initial state
        h = []; q = []; P = []
        for r, g in zip(rows, gs):
            if r.get("init", "steady") == "steady":
                Ln = Lin(r["cell"], r["J"], r.get("s1", 0.0), r.get("s2", 0.0), True, ncell, m=self.m)
                if not r.get("visc", True):
                    Ln = Lin(r["cell"], r["J"], r.get("s1", 0.0), r.get("s2", 0.0), False, ncell, m=self.m)
                U = Ln.steady()[0].numpy()
                h.append(U[:n]); q.append(U[n:2 * n]); P.append(U[2 * n:] if r.get("visc", True) else np.zeros(n + 1))
            else:
                Hs, K, _, _ = profile(g, r.get("s1", 0.0), r.get("s2", 0.0))
                h.append(Hs); q.append(np.full(n, r["J"])); P.append(np.zeros(n + 1))
        self.h = T(h); self.q = T(q); self.Pf = T(P)

    def prof_t(self, t):
        """Hs, K, hs0, K0 at time t (switching rows only)."""
        k = torch.floor((t - self.tc) / self.sl) + 1           # level index in force after the edge centred at k*slot+tc
        u = ((t - self.tc) - (k - 1) * self.sl + 0.5 * self.te) / self.te   # progress through the latest edge
        e = rc_edge(u)
        ki = torch.clamp(k, 0, self.nl).long(); kp = torch.clamp(k - 1, 0, self.nl).long()
        a1 = torch.gather(self.L1, 1, kp[:, None])[:, 0]; b1 = torch.gather(self.L1, 1, ki[:, None])[:, 0]
        a2 = torch.gather(self.L2, 1, kp[:, None])[:, 0]; b2 = torch.gather(self.L2, 1, ki[:, None])[:, 0]
        s1 = a1 + (b1 - a1) * e; s2 = a2 + (b2 - a2) * e
        s1 = torch.where(t < self.tc - 0.5 * self.te, self.L1[:, 0], s1); s2 = torch.where(t < self.tc - 0.5 * self.te, self.L2[:, 0], s2)
        Hs = 1.0 + s1[:, None] * self.W1 + s2[:, None] * self.W2
        hs0 = 1.0 + s1 * self.W10 + s2 * self.W20
        x = Hs - 1.0
        K = torch.zeros_like(Hs)
        for j in range(self.PC.shape[2]):
            K = K * x + self.PC[:, :, j]
        x0 = hs0 - 1.0; K0 = torch.zeros_like(hs0)
        for j in range(self.PC0.shape[1]):
            K0 = K0 * x0 + self.PC0[:, j]
        return Hs, K, hs0, K0, s1, s2

    def drive(self, t):
        s = torch.zeros_like(t)
        car = self.d_amp * torch.sin(self.d_w * t + self.d_ph)
        xs = t - self.d_off
        k = torch.clamp(torch.floor(xs / self.d_slot), 0, self.nb).long()
        b = torch.gather(self.bits, 1, k[:, None])[:, 0]
        b = torch.where(xs < 0, torch.zeros_like(b), b)
        ew = hc.slot_env(xs - k.to(t.dtype) * self.d_slot, self.d_span, self.d_edge)
        env = torch.where(self.d_cw > 0, torch.ones_like(t), b * ew)
        s = car * env
        if self.has_noise:
            # band noise (sum of tones, as PEngine), evaluated exactly every NZK steps and linearly interpolated in between
            # (highest tone 1.25 f0: interpolation error < 2e-4 of the noise for NZK = 16 at dt ~ 1.2e-3)
            NZK = getattr(self, "nzk", 1)
            if NZK == 1:
                s = s + (self.nz_A * torch.sin(self.nz_W * t[:, None] + self.nz_P)).sum(1)
            else:
                kk = getattr(self, "_nk", 0)
                if kk % NZK == 0:
                    self._n0 = (self.nz_A * torch.sin(self.nz_W * t[:, None] + self.nz_P)).sum(1)
                    self._n1 = (self.nz_A * torch.sin(self.nz_W * (t + NZK * self.dt)[:, None] + self.nz_P)).sum(1)
                f = (kk % NZK) / NZK
                s = s + (1 - f) * self._n0 + f * self._n1
                self._nk = kk + 1
        return s

    def _one(self):
        t = self.t
        if self.sw:
            # the switched profile is re-evaluated every `pk` steps (default 1); the S-gate edges last several time
            # units, dt ~ 1e-3, so pk = 8 changes the profile by < 1e-3 of an edge per update.
            self._kk = getattr(self, "_kk", 0)
            if self._kk % getattr(self, "pk", 1) == 0 or not hasattr(self, "_prof"):
                Hs, K, hs0, K0, _, _ = self.prof_t(t + 0.5 * self.dt)
                sel = self.has_sched[:, None] > 0
                Hs = torch.where(sel, Hs, self.Hs); K = torch.where(sel, K, self.K)
                hs0 = torch.where(self.has_sched > 0, hs0, self.hs0); K0 = torch.where(self.has_sched > 0, K0, self.K0)
                self._prof = (Hs, K, hs0, K0)
            self._kk += 1
            Hs, K, hs0, K0 = self._prof
            self.Hs_now = Hs
        else:
            Hs, K, hs0, K0 = self.Hs, self.K, self.hs0, self.K0
        s = self.drive(t)
        if self.has_links:
            idx = (self.ptr - 1 - self.l_d) % self.Lbuf
            xv = self.xh[self.l_src, idx]
            s = s + (self.l_g * xv).sum(1)
        H0 = hs0 + s
        z = torch.zeros_like(self.h); z0 = torch.zeros_like(t)
        vis = (self.Pf, self.nu, self.tee) if self.has_vis else None
        hn, qn = hc.step_RMp(self.h, self.q, Hs, hs0, z, z0, K, K0, self.J, H0, self.dxt, self.dtt, self.tau, vis)
        self.h = hn; self.q = qn; self.t = self.t + self.dt
        u = (qn / hn).abs().amax(1)
        self.blk_um = torch.maximum(self.blk_um, u)
        if self.has_links:
            dh = hn[:, -1] - Hs[:, -1]
            io = (self.ptr - self.Kmean) % self.Lbuf
            old = self.hh[:, io]
            self.rsum = self.rsum + dh - old
            pi = self.ptr % self.Lbuf
            self.hh[:, pi] = dh
            self.xh[:, pi] = dh - self.rsum / self.Kmean
            self.ptr = self.ptr + 1

    def run(self, Tend, log=None):
        B = self.B
        self.dec = dec = max(1, int(round(self.sample / self.dt)))
        self.t = torch.zeros(B, dtype=torch.float64)
        self.blk_um = torch.zeros(B, dtype=torch.float64)
        if self.has_links:
            self.hh = torch.zeros(B, self.Lbuf, dtype=torch.float64); self.xh = torch.zeros_like(self.hh)
            self.rsum = torch.zeros(B, dtype=torch.float64); self.ptr = 0
        nsteps = int(math.ceil(Tend / self.dt)); nblk = int(math.ceil(nsteps / dec))
        Tt = np.zeros((B, nblk)); D = np.zeros((B, nblk)); UM = np.zeros((B, nblk)); S1 = None
        if self.sw:
            S1 = np.zeros((B, nblk, 2))
        import time as _t
        t0 = _t.time(); np10 = max(1, nblk // 10)
        bad = np.zeros(B, bool)
        for kb in range(nblk):
            for _ in range(dec):
                self._one()
            Hs_ = self.Hs_now if self.sw else self.Hs
            fin = torch.isfinite(self.h).all(1) & (self.h.amin(1) > 1e-6)
            bad |= ~fin.numpy()
            Tt[:, kb] = self.t.numpy(); D[:, kb] = (self.h[:, -1] - Hs_[:, -1]).numpy(); UM[:, kb] = self.blk_um.numpy()
            if self.sw:
                _, _, _, _, a, b = self.prof_t(self.t); S1[:, kb, 0] = a.numpy(); S1[:, kb, 1] = b.numpy()
            self.blk_um = torch.zeros(B, dtype=torch.float64)
            if log and kb % np10 == np10 - 1:
                log("   run %3.0f %%, %.0f s" % (100.0 * (kb + 1) / nblk, _t.time() - t0))
        return dict(t=Tt, dh=D, um=UM, bad=bad, sig=S1, m=self.m, dt=self.dt, nsteps=nsteps)


def fitZ(t, y, t0, t1, w=W0):
    return hc.fitZ(t, y, t0, t1, 2, w)[0]


def settle_read(t, y, w=W0, nper=4):
    """phasor over the last nper carrier periods and over the nper before them (settling check)."""
    P = 2 * math.pi / w
    t1 = t[-1] + 1e-9
    z1 = fitZ(t, y, t1 - nper * P, t1, w); z0 = fitZ(t, y, t1 - 2 * nper * P, t1 - nper * P, w)
    return z1, z0


def log(*a):
    import time
    print(time.strftime("[%H:%M:%S]"), *a, flush=True)


def save_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    os.replace(tmp, path)

