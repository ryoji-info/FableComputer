# -*- coding: utf-8 -*-
"""Part VI study3, round 3, second code (phase folder). New module; r2core.py (round 2) is left unchanged for the record.
R3Engine = R2Engine of round 2 with:
  - the switching edge of the S-gate levels per row: 'E6' (BRIEF5 Section 2, raised cosine 6 units wide centred t_c),
    'E3' (3 units wide), 'EH' (round 2's abrupt form: old level for t < t_c, the E6 formula for t >= t_c);
    the edge from slot j-1 to slot j is centred at t_c = (j-1) S + tc;
  - per-row slot scale x (BRIEF5 R5): slot x S, window on for 0.8 of it, window edges 4x, edge centred 54x and (6 or 3)x wide;
  - per-row clock 'tg' | 'clamp' | 'none', window or CW, as round 2;
  - an optional external clamp drive per row from a table sampled every dts (linear interpolation), for output cells fed by
    links (BRIEF5 R3);
  - the place (grid index) and time of each row's largest fluid speed per recorded block.
Each step calls va_h_core.step_RMp (with the mass factor of CHANGES.md 1), exactly as R2Engine."""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import torch
import p6core as P
import va_h_core as hc
from va_h_core import F0, TAU, NU0_353, TEE_353, W0, TP
from r2core import fitZ, slot_env

BLK = 32      # steps per recorded sample
PK = 8        # profile update every PK steps
NZK = 16      # noise exact every NZK steps
EDGE = {"E6": (6.0, 3.0), "E3": (3.0, 1.5), "EH": (6.0, 0.0)}   # (width, shift of the slot index)


def level_formula(t, Lold, Lnew, tc, w=6.0):
    """BRIEF5 Section 2, the edge as written (for tests)."""
    x = min(max((t - (tc - 0.5 * w)) / w, 0.0), 1.0)
    return Lold + (Lnew - Lold) * 0.5 * (1 - math.cos(math.pi * x))


class R3Engine:
    """rows: dicts with cell, J, l1, l2 (per-slot levels), clk=dict(amp, mode 'tg'|'clamp'|'none', win, ph),
    noise=None|dict(amp, seed), edge 'E6'|'E3'|'EH' (default E6), x (slot scale, default 1), ext (index into ext_tab or None)."""

    def __init__(self, rows, dev="cpu", ncell=240, slot=P.SLOT, tc=54.0, m=None, ext_tab=None, ext_dt=None):
        self.dev = dev; B = len(rows); self.B = B; self.rows = rows
        f64 = torch.float64
        T = lambda a: torch.tensor(np.asarray(a, float), dtype=f64, device=dev); self.T = T
        gs = [P.grid(r["cell"], ncell) for r in rows]; n = gs[0]["n"]; self.n = n
        ms = []
        for r, g in zip(rows, gs):
            for a, b in set(zip(r["l1"], r["l2"])):
                Hs, K, _, _ = P.profile(g, a, b)
                ms.append(P.dt_for(g, Hs, K, r["J"], True)[1])
        self.m_need = max(ms)
        self.m = self.m_need if m is None else m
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
        xs = [r.get("x", 1.0) for r in rows]
        self.xs = xs
        self.slot = T([x * slot for x in xs]); self.tc = T([x * tc for x in xs])
        self.te = T([x * EDGE[r.get("edge", "E6")][0] for x, r in zip(xs, rows)])
        self.sh = T([x * EDGE[r.get("edge", "E6")][1] for x, r in zip(xs, rows)])
        self.span = 0.8 * self.slot; self.edge = T([4.0 * x for x in xs])
        ck = [r["clk"] for r in rows]
        self.c_amp = T([0.0 if c["mode"] == "none" else c["amp"] for c in ck]); self.c_ph = T([math.radians(c.get("ph", 0.0)) for c in ck])
        self.c_tg = T([1.0 if c["mode"] == "tg" else 0.0 for c in ck]); self.c_win = T([1.0 if c.get("win", True) else 0.0 for c in ck])
        A = np.zeros((B, 64)); Fq = np.full((B, 64), F0); Ph = np.zeros((B, 64))
        for i, r in enumerate(rows):
            z = r.get("noise")
            if z:
                rng = np.random.default_rng(z["seed"]); k = 64; bw = 0.5 * F0
                Fq[i] = F0 + bw * (np.arange(k) + rng.random(k)) / k - 0.5 * bw
                Ph[i] = rng.random(k) * 2 * math.pi; A[i] = z["amp"] / math.sqrt(k)
        self.nzA = T(A); self.nzW = T(2 * math.pi * Fq); self.nzP = T(Ph)
        # external clamp drive (links)
        if ext_tab is not None:
            et = np.zeros((B, ext_tab.shape[1]))
            for i, r in enumerate(rows):
                if r.get("ext") is not None:
                    et[i] = ext_tab[r["ext"]]
            self.ext = T(et); self.ext_dt = float(ext_dt); self.ext_n = et.shape[1]
        else:
            self.ext = None
        h = []; q = []; Pf = []
        self.newton_res = []
        cache = {}                       # rows with the same cell, J and slot-0 levels share one Newton steady state
        for r in rows:
            key = (tuple(r["cell"]["st_nm"]), tuple(r["cell"]["C"]), r["J"], r["l1"][0], r["l2"][0])
            if key not in cache:
                Ln = P.Lin(r["cell"], r["J"], r["l1"][0], r["l2"][0], True, ncell, m=self.m)
                cache[key] = (Ln.steady()[0].numpy(), Ln.res)
            U, res = cache[key]; self.newton_res.append(res)
            h.append(U[:n]); q.append(U[n:2 * n]); Pf.append(U[2 * n:])
        self.h = T(h); self.q = T(q); self.Pf = T(Pf)
        self.t = torch.zeros(B, dtype=f64, device=dev)
        self.um = torch.zeros(B, dtype=f64, device=dev)
        self.uloc = torch.zeros(B, dtype=torch.long, device=dev)
        self.utim = torch.zeros(B, dtype=f64, device=dev)
        self.zn = torch.zeros(B, n, dtype=f64, device=dev)
        self._n0 = torch.zeros(B, dtype=f64, device=dev); self._n1 = torch.zeros(B, dtype=f64, device=dev)
        self._prof = None

    # ---- time-dependent inputs
    def levels_t(self, t):
        """S-gate levels at time t (per row). Edge j (slot j-1 -> j) centred at (j-1) S + tc."""
        k = torch.floor((t - self.tc + self.sh) / self.slot) + 1
        u = ((t - self.tc) - (k - 1) * self.slot + 0.5 * self.te) / self.te
        e = 0.5 * (1 - torch.cos(math.pi * torch.clamp(u, 0.0, 1.0)))
        ki = torch.clamp(k, 0, self.nl).long(); kp = torch.clamp(k - 1, 0, self.nl).long()
        a1 = torch.gather(self.L1, 1, kp[:, None])[:, 0]; b1 = torch.gather(self.L1, 1, ki[:, None])[:, 0]
        a2 = torch.gather(self.L2, 1, kp[:, None])[:, 0]; b2 = torch.gather(self.L2, 1, ki[:, None])[:, 0]
        s1 = a1 + (b1 - a1) * e; s2 = a2 + (b2 - a2) * e
        early = t < self.tc - 0.5 * self.te
        s1 = torch.where(early, self.L1[:, 0], s1); s2 = torch.where(early, self.L2[:, 0], s2)
        return s1, s2

    def prof_t(self, t):
        s1, s2 = self.levels_t(t)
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
        xs = t - k * self.slot
        e = torch.where(xs < self.edge, 0.5 * (1 - torch.cos(math.pi * xs / self.edge)),
                        torch.where(xs > self.span - self.edge, 0.5 * (1 - torch.cos(math.pi * (self.span - xs) / self.edge)),
                                    torch.ones_like(xs)))
        ew = torch.where((xs >= 0) & (xs < self.span), e, torch.zeros_like(xs))
        env = torch.where(self.c_win > 0, ew, torch.ones_like(t))
        return self.c_amp * env * torch.sin(W0 * t + self.c_ph)

    def noise(self, t):
        return (self.nzA * torch.sin(self.nzW * t[:, None] + self.nzP)).sum(1)

    def extdrive(self, t):
        pos = t / self.ext_dt
        i = torch.clamp(torch.floor(pos), 0, self.ext_n - 2)
        f = pos - i; il = i.long()
        a = torch.gather(self.ext, 1, il[:, None])[:, 0]; b = torch.gather(self.ext, 1, (il + 1)[:, None])[:, 0]
        return a + (b - a) * f

    def step(self, j):
        t = self.t
        if j % PK == 0:
            self._prof = self.prof_t(t + 0.5 * self.dt)
        Hs, K, hs0, K0 = self._prof
        if j % NZK == 0:
            self._n0 = self.noise(t); self._n1 = self.noise(t + NZK * self.dt)
        f = (j % NZK) / NZK
        nz = (1 - f) * self._n0 + f * self._n1
        a = self.clock(t); ah = self.clock(t + 0.5 * self.dt)
        H0 = hs0 + a + nz
        if self.ext is not None:
            H0 = H0 + self.extdrive(t)
        atg = ah * self.c_tg
        dR = atg[:, None] + self.zn
        hn, qn = hc.step_RMp(self.h, self.q, Hs, hs0, dR, atg, K, K0, self.J, H0, self.dxt, self.dtt, self.tau,
                             (self.Pf, self.nu, self.tee))
        self.h.copy_(hn); self.q.copy_(qn); self.t.add_(self.dt)
        u = (qn / hn).abs(); us = u.amax(1); ul = u.argmax(1)
        big = us > self.um
        self.uloc.copy_(torch.where(big, ul, self.uloc)); self.utim.copy_(torch.where(big, self.t, self.utim))
        self.um.copy_(torch.maximum(self.um, us))
        return Hs

    def block(self):
        for j in range(BLK):
            Hs = self.step(j)
        y = self.h[:, -1] - Hs[:, -1] - self.clock(self.t) * self.c_tg
        return y

    def run(self, Tend, use_graph=False, log=None, keep_state=False):
        nb = int(math.ceil(Tend / (BLK * self.dt)))
        B = self.B; dev = self.dev; f64 = torch.float64
        Y = torch.zeros(nb, B, dtype=f64, device=dev); TT = torch.zeros(nb, B, dtype=f64, device=dev)
        UM = torch.zeros(nb, B, dtype=f64, device=dev); UL = torch.zeros(nb, B, dtype=torch.long, device=dev)
        UT = torch.zeros(nb, B, dtype=f64, device=dev)
        t0 = time.time()

        def rec(kb, y):
            Y[kb] = y; TT[kb] = self.t; UM[kb] = self.um; UL[kb] = self.uloc; UT[kb] = self.utim
        if use_graph and dev == "cuda":
            self.ybuf = torch.zeros(B, dtype=f64, device=dev)
            s = torch.cuda.Stream(); s.wait_stream(torch.cuda.current_stream())
            with torch.cuda.stream(s):
                for kb in range(2):
                    self.um.zero_(); y = self.block(); rec(kb, y)
            torch.cuda.current_stream().wait_stream(s)
            g = torch.cuda.CUDAGraph()
            self.um.zero_()
            with torch.cuda.graph(g):
                y = self.block(); self.ybuf.copy_(y)
            for kb in range(2, nb):
                self.um.zero_(); g.replay(); rec(kb, self.ybuf)
                if log and kb % max(1, nb // 10) == 0:
                    torch.cuda.synchronize(); log("   run %3.0f %%, %.0f s" % (100.0 * kb / nb, time.time() - t0))
        else:
            for kb in range(nb):
                self.um.zero_(); y = self.block(); rec(kb, y)
                if log and kb % max(1, nb // 10) == 0:
                    log("   run %3.0f %%, %.0f s" % (100.0 * kb / nb, time.time() - t0))
        if dev == "cuda":
            torch.cuda.synchronize()
        fin = torch.isfinite(self.h).all(1) & (self.h.amin(1) > 1e-6)
        return dict(t=TT.T.cpu().numpy(), y=Y.T.cpu().numpy(), um=UM.T.cpu().numpy(), uloc=UL.T.cpu().numpy(),
                    utim=UT.T.cpu().numpy(), bad=(~fin).cpu().numpy(), m=self.m, dt=self.dt,
                    seconds=time.time() - t0, nsteps=nb * BLK)


def slot_phasors(t, y, nslot, read_ends, slot):
    per = 1.0 / F0
    out = np.zeros((nslot, len(read_ends)), complex)
    for k in range(nslot):
        for j, e in enumerate(read_ends):
            b = k * slot + e
            out[k, j] = fitZ(t, y, b - per, b)
    return out
