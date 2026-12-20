# -*- coding: utf-8 -*-
"""Part VI study3, round 2, second code (phase folder). New module (no change to Part V's code or to p6core.py).
A batched time-domain engine for arm rows of BRIEF4 Section 2:
  - the clock through the TOP GATE: h_ref swings by a(t) = A_clk E(t) sin(w0 t) at every grid point and at the clamp
    (dR, dr0 at t + dt/2, as p6core.Lin.bvec('href') linearises it), and the clamp follows h_ref (H0 = hs0 + a(t) + noise);
    or the clock at the source CLAMP (H0 = hs0 + a(t) + noise; dR = 0);  E = Part V's slot window in every slot, or CW;
  - per-slot S-gate levels (source-side s1, drain-side s2) switched with a raised-cosine edge of width te centred tc after
    each slot start (edge centred at (k-1) S + tc takes the level of slot k); K and the mass factor follow the static rest
    density h_s (Kpoly, as p6core.TEngine);
  - band clamp noise of the second code (64 tones, one per bin of f0 +- 0.25 f0, random place and phase), evaluated exactly
    every 16 steps and linearly interpolated (as round 1, nzk = 16);
  - output y = h(L,t) - h_ref(L,t) = h[-1] - Hs[-1] - a_tg(t) (top-gate swing; 0 for the clamp clock);
  - device: 'cpu' or 'cuda' (float64 both); optional CUDA graph of one 32-step block.
Each step calls va_h_core.step_RMp (with the mass factor of CHANGES.md 1)."""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import torch
import p6core as P
import va_h_core as hc
from va_h_core import F0, TAU, NU0_353, TEE_353, W0, TP

BLK = 32      # steps per recorded sample
PK = 8        # profile update every PK steps
NZK = 16      # noise exact every NZK steps


def slot_env(xs, span, edge):
    e = torch.where(xs < edge, 0.5 * (1 - torch.cos(math.pi * xs / edge)),
                    torch.where(xs > span - edge, 0.5 * (1 - torch.cos(math.pi * (span - xs) / edge)), torch.ones_like(xs)))
    return torch.where((xs >= 0) & (xs < span), e, torch.zeros_like(xs))


class R2Engine:
    """rows: dicts with cell, J, l1 (per-slot source-side levels), l2 (per-slot drain-side levels), clk=dict(amp, mode
    'tg'|'clamp', win True|False, ph deg), noise=None|dict(amp, seed). All rows the same number of grid cells (240)."""

    def __init__(self, rows, dev="cpu", ncell=240, slot=P.SLOT, tc=54.0, te=6.0, m=None, verbose=False):
        self.dev = dev; B = len(rows); self.B = B; self.rows = rows
        f64 = torch.float64
        T = lambda a: torch.tensor(np.asarray(a, float), dtype=f64, device=dev); self.T = T
        gs = [P.grid(r["cell"], ncell) for r in rows]; n = gs[0]["n"]; self.n = n
        ms = []
        for r, g in zip(rows, gs):
            for a, b in set(zip(r["l1"], r["l2"])):
                Hs, K, _, _ = P.profile(g, a, b)
                ms.append(P.dt_for(g, Hs, K, r["J"], True)[1])
        self.m = max(ms) if m is None else m
        self.dt = TP / self.m
        self.dtt = T([self.dt] * B); self.dxt = T([g["dx"] for g in gs])
        self.J = T([r["J"] for r in rows]); self.tau = T([TAU] * B)
        self.nu = T([NU0_353] * B); self.tee = T([TEE_353] * B)
        self.W1 = T([g["W1"] for g in gs]); self.W2 = T([g["W2"] for g in gs])
        self.W10 = T([g["W10"] for g in gs]); self.W20 = T([g["W20"] for g in gs])
        self.PC = torch.stack([T(g["PC"]) for g in gs]); self.PC0 = torch.stack([T(g["PC0"]) for g in gs])
        nl = max(len(r["l1"]) for r in rows)
        L1 = np.zeros((B, nl + 1)); L2 = np.zeros((B, nl + 1))
        for i, r in enumerate(rows):
            l1 = list(r["l1"]); l2 = list(r["l2"])
            L1[i, :len(l1)] = l1; L1[i, len(l1):] = l1[-1]; L2[i, :len(l2)] = l2; L2[i, len(l2):] = l2[-1]
        self.L1 = T(L1); self.L2 = T(L2); self.nl = nl
        self.slot = slot; self.tc = tc; self.te = te
        ck = [r["clk"] for r in rows]
        self.c_amp = T([c["amp"] for c in ck]); self.c_ph = T([math.radians(c.get("ph", 0.0)) for c in ck])
        self.c_tg = T([1.0 if c["mode"] == "tg" else 0.0 for c in ck]); self.c_win = T([1.0 if c.get("win", True) else 0.0 for c in ck])
        self.span = 0.8 * slot; self.edge = 4.0
        A = np.zeros((B, 64)); Fq = np.full((B, 64), F0); Ph = np.zeros((B, 64))
        for i, r in enumerate(rows):
            z = r.get("noise")
            if z:
                rng = np.random.default_rng(z["seed"]); k = 64; bw = 0.5 * F0
                Fq[i] = F0 + bw * (np.arange(k) + rng.random(k)) / k - 0.5 * bw
                Ph[i] = rng.random(k) * 2 * math.pi; A[i] = z["amp"] / math.sqrt(k)
        self.nzA = T(A); self.nzW = T(2 * math.pi * Fq); self.nzP = T(Ph)
        self.noise_tab = (A, Fq, Ph)
        # initial state: Newton steady state of the slot-0 levels (CPU, exact closed-form K), then moved
        h = []; q = []; Pf = []
        self.newton_res = []
        for r in rows:
            Ln = P.Lin(r["cell"], r["J"], r["l1"][0], r["l2"][0], True, ncell, m=self.m)
            U = Ln.steady()[0].numpy(); self.newton_res.append(Ln.res)
            h.append(U[:n]); q.append(U[n:2 * n]); Pf.append(U[2 * n:])
        self.h = T(h); self.q = T(q); self.Pf = T(Pf)
        self.t = torch.zeros(B, dtype=f64, device=dev)
        self.um = torch.zeros(B, dtype=f64, device=dev)
        self.zn = torch.zeros(B, n, dtype=f64, device=dev)
        self._n0 = torch.zeros(B, dtype=f64, device=dev); self._n1 = torch.zeros(B, dtype=f64, device=dev)
        self._prof = None

    # ---- time-dependent inputs
    def prof_t(self, t):
        k = torch.floor((t - self.tc) / self.slot) + 1
        u = ((t - self.tc) - (k - 1) * self.slot + 0.5 * self.te) / self.te
        e = 0.5 * (1 - torch.cos(math.pi * torch.clamp(u, 0.0, 1.0)))
        ki = torch.clamp(k, 0, self.nl).long(); kp = torch.clamp(k - 1, 0, self.nl).long()
        a1 = torch.gather(self.L1, 1, kp[:, None])[:, 0]; b1 = torch.gather(self.L1, 1, ki[:, None])[:, 0]
        a2 = torch.gather(self.L2, 1, kp[:, None])[:, 0]; b2 = torch.gather(self.L2, 1, ki[:, None])[:, 0]
        s1 = a1 + (b1 - a1) * e; s2 = a2 + (b2 - a2) * e
        early = t < self.tc - 0.5 * self.te
        s1 = torch.where(early, self.L1[:, 0], s1); s2 = torch.where(early, self.L2[:, 0], s2)
        Hs = 1.0 + s1[:, None] * self.W1 + s2[:, None] * self.W2
        hs0 = 1.0 + s1 * self.W10 + s2 * self.W20
        x = Hs - 1.0; K = torch.zeros_like(Hs)
        for j in range(self.PC.shape[2]):
            K = K * x + self.PC[:, :, j]
        x0 = hs0 - 1.0; K0 = torch.zeros_like(hs0)
        for j in range(self.PC0.shape[1]):
            K0 = K0 * x0 + self.PC0[:, j]
        return Hs, K, hs0, K0

    def clock(self, t):
        k = torch.floor(t / self.slot)
        ew = slot_env(t - k * self.slot, self.span, self.edge)
        env = torch.where(self.c_win > 0, ew, torch.ones_like(t))
        return self.c_amp * env * torch.sin(W0 * t + self.c_ph)

    def noise(self, t):
        return (self.nzA * torch.sin(self.nzW * t[:, None] + self.nzP)).sum(1)

    def step(self, j):
        """one step; j = index inside the block (static pattern: profile at j % PK == 0, noise at j % NZK == 0)."""
        t = self.t
        if j % PK == 0:
            self._prof = self.prof_t(t + 0.5 * self.dt)
        Hs, K, hs0, K0 = self._prof
        if j % NZK == 0:
            self._n0 = self.noise(t); self._n1 = self.noise(t + NZK * self.dt)
        f = (j % NZK) / NZK
        nz = (1 - f) * self._n0 + f * self._n1
        a = self.clock(t); ah = self.clock(t + 0.5 * self.dt)
        H0 = hs0 + a + nz              # the clamp follows h_ref (top gate) or carries the clock (clamp mode)
        atg = ah * self.c_tg
        dR = atg[:, None] + self.zn
        hn, qn = hc.step_RMp(self.h, self.q, Hs, hs0, dR, atg, K, K0, self.J, H0, self.dxt, self.dtt, self.tau,
                             (self.Pf, self.nu, self.tee))
        self.h.copy_(hn); self.q.copy_(qn); self.t.add_(self.dt)
        self.um.copy_(torch.maximum(self.um, (qn / hn).abs().amax(1)))
        return Hs

    def block(self):
        for j in range(BLK):
            Hs = self.step(j)
        tn = self.t
        y = self.h[:, -1] - Hs[:, -1] - self.clock(tn) * self.c_tg
        return y

    def run(self, Tend, use_graph=False, log=None):
        nb = int(math.ceil(Tend / (BLK * self.dt)))
        B = self.B; dev = self.dev
        Y = torch.zeros(nb, B, dtype=torch.float64, device=dev); TT = torch.zeros(nb, B, dtype=torch.float64, device=dev)
        UM = torch.zeros(nb, B, dtype=torch.float64, device=dev)
        t0 = time.time()
        if use_graph and dev == "cuda":
            self.ybuf = torch.zeros(B, dtype=torch.float64, device=dev)
            # warm up on a side stream (2 blocks, recorded as the first two samples), then capture one block
            s = torch.cuda.Stream(); s.wait_stream(torch.cuda.current_stream())
            with torch.cuda.stream(s):
                for kb in range(2):
                    self.um.zero_(); y = self.block()
                    Y[kb] = y; TT[kb] = self.t; UM[kb] = self.um
            torch.cuda.current_stream().wait_stream(s)
            g = torch.cuda.CUDAGraph()
            self.um.zero_()
            with torch.cuda.graph(g):
                y = self.block(); self.ybuf.copy_(y)
            # the capture does not execute the work: state unchanged since the warm-up
            for kb in range(2, nb):
                self.um.zero_(); g.replay()
                Y[kb] = self.ybuf; TT[kb] = self.t; UM[kb] = self.um
                if log and kb % max(1, nb // 10) == 0:
                    torch.cuda.synchronize(); log("   run %3.0f %%, %.0f s" % (100.0 * kb / nb, time.time() - t0))
        else:
            for kb in range(nb):
                self.um.zero_(); y = self.block()
                Y[kb] = y; TT[kb] = self.t; UM[kb] = self.um
                if log and kb % max(1, nb // 10) == 0:
                    log("   run %3.0f %%, %.0f s" % (100.0 * kb / nb, time.time() - t0))
        if dev == "cuda":
            torch.cuda.synchronize()
        fin = torch.isfinite(self.h).all(1) & (self.h.amin(1) > 1e-6)
        return dict(t=TT.T.cpu().numpy(), y=Y.T.cpu().numpy(), um=UM.T.cpu().numpy(), bad=(~fin).cpu().numpy(),
                    m=self.m, dt=self.dt, seconds=time.time() - t0, nsteps=nb * BLK)


def fitZ(t, y, t0, t1, w=W0):
    """phasor at w over [t0, t1): least squares DC + harmonics 1, 2 (as round 1)."""
    return hc.fitZ(t, y, t0, t1, 2, w)[0]


def slot_phasors(t, y, nslot, read_ends, slot=P.SLOT):
    per = 1.0 / F0
    out = np.zeros((nslot, len(read_ends)), complex)
    for k in range(nslot):
        for j, e in enumerate(read_ends):
            b = k * slot + e
            out[k, j] = fitZ(t, y, b - per, b)
    return out
