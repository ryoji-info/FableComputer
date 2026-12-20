# Package HA copy of study/lg/lg_engine.py (18 Dec 2026). CHANGES (package HA), physics unchanged:
#  (1) device option: env HA_DEVICE = cpu (default) | cuda | auto (cuda if available); every tensor is created on that device,
#      and every .numpy() became .cpu().numpy(). With HA_DEVICE=cpu the arithmetic is LG's, operation for operation.
#  (2) per-cell pump depth: p may be given per batch row (B,) as before or per cell (B,C); t_p is then (B,C) instead of (B,1)
#      (broadcast identically when all cells of a row share one depth).
#  (4) optional pump-envelope multiplier penv(t) -> (nt,B,C) (default None = unchanged): used ONLY for the write enable of the latch in HA-2(b),
#      where the latch's S-gate pump is lowered for a short window so that the cell takes a new bit.
#  (3) cc_cells.json is read from study/ha (a copy of LG's with one added cell 'inf/2/2' = the 2/2/2 closed form with the T1 term dropped,
#      package HA-3; the existing entries are unchanged).
# Package LG copy of study/cc/cc_engine.py. CHANGES (package LG, 12 Dec 2026): (1) optional general links (fan-in): links=(src, dst, delay_steps(B,Lk), gain(B,Lk)),
# the link formula itself is CC's; (2) optional per-cell window offsets koff (B,C) instead of k*stagger*SLOT. With links=None and koff=None the code is CC's, line for line.
# Package CC copy of study/t2/t2_engine.py: ONLY the cells block (cells per stack from cc_cells.json) and the per-cell pump edge are changed.
# Package T2 copy of study/vv/vv_engine.py: ONLY the constants block (units, cells, lifetime, viscosity defaults; env T2_CASE,
# T2_TAU, T2_KEDGE_NM, T2_PEDGE_NM) and the optional tanh K steps in profiles() are changed. The step is VV's, line for line.
# -*- coding: utf-8 -*-
"""Package VV copy of study/vh/vh_engine.py (VH's engine), changed ONLY in the viscous branch of the
MacCormack step and in the constructor (see CHANGES below). With visc=False the step is VH's, line for line.

CHANGES made by package VV (11 Dec 2026):
  1. nu0 and tau_ee are constructor arguments (default: the 353-K values) instead of module constants.
  2. pi_bc selects the SOURCE-end treatment of the Maxwell stress in the viscous step:
       'even'   : VH's original code (Pi mirrored even at the source, u = q/h taken from the mirrored q).
                  NOT grid-converged under the pump (report section 2 and 3).
       'odd'    : Pi mirrored odd at the source = a STRESS-FREE source contact (Pi = 0 at the clamp node).
                  The only closure here that is grid-converged under the pump; it is also the reading of
                  package H's engine. EVERY viscous result of the report uses pi_bc='odd' (passed explicitly).
       'extrap' : VV's first repair (still the constructor default, so pass pi_bc='odd' explicitly!):
                  ghost values of Pi and of u in the stress equation by linear extrapolation
                  (X[0] = 2 X[1] - X[2]). First order at the source and NOT grid-converged under the pump:
                  rejected, kept only so that the stored check runs can be repeated.
       'extrap2': the same with quadratic extrapolation; gives nonsense (rejected).
     The drain end (q = J = 0: a wall, exact mirror) is unchanged: Pi even.
  3. state_dict()/load_state() for checkpoints.

Original header of VH follows.

Package VH: own engine for the blind check of package H's pumped-row claim.

Model (study/vh/DEFINITIONS.md):
  dt h + dx q = 0
  dt q + dx(q^2/h) + h dx[K(x)(h - h_ref(x,t))] = -(q - h J)/tau
  h_ref = 1 + p P(x) E(t) sin(2 w0 t)
  source x=0: h = 1 + follow*p*P(0)*E*sin(2 w0 t) + input(t);  drain x=L: q = J.

Two schemes, both written here from the equations:
  'LF' : the released Lax-Friedrichs step (study/released/solver.py::_step_LF) generalised to the
         stepped stiffness and the pumped rest density. Nodes i = 0..N, dx = L/N; node 0 is the
         source ghost (h clamp, velocity zero-gradient), node N the drain ghost (q = J,
         h zero-gradient), exactly the ghost treatment of the released step. The force term is
         0.5(h[i+1]+h[i-1]) * (phi[i+1]-phi[i-1])/(2dx), phi = K (h - h_ref), which is identical to the
         released flux difference of h^2/2 when K = 1 and h_ref = 1.
  'MC' : MacCormack predictor/corrector (second order in space and time, no numerical diffusion to
         leading order), nodes j = 0..N with x_j = j L/N: h(0) is the clamp exactly at node 0 and
         q(L) = J exactly at node N; one mirror ghost at each end (source: h - clamp odd, q even;
         drain: h even, q - J odd). Forward/backward order alternates every step.
         Optional record viscosity (Maxwell stress): tau_ee dPi/dt + Pi = nu0 h dx u, + dx Pi in the
         momentum equation.
All state is float64. Batch layout (B settings, C cells of a chain, M nodes).
"""
import math
import numpy as np
import torch

torch.set_num_threads(1)
DT = torch.float64

import os
_dv = os.environ.get('HA_DEVICE', 'cpu')
if _dv == 'auto':
    _dv = 'cuda' if torch.cuda.is_available() else 'cpu'
DEV = torch.device(_dv)
CASE = os.environ.get('T2_CASE', '2thz')          # '2thz' (package T2 default) or '1thz' (VV's constants, for regression)
KEDGE_NM = float(os.environ.get('T2_KEDGE_NM', '0'))   # 10-90 % width of the K steps in nm (0 = sharp, as VV)
PEDGE_NM = float(os.environ.get('T2_PEDGE_NM', '25'))  # 10-90 % width of the pump-profile edges in nm (does NOT scale)
F0 = 0.247350
W0 = 2 * math.pi * F0
TC = 1.0 / F0            # carrier period
TP = 0.5 * TC            # pump period
SLOT = float(os.environ.get('T2_SLOT', '58.58'))   # slot in model units (58.58 = 7.245 ps at 2 THz; 117.16 = 14.49 ps kept)
A_ONE = 0.0197
UCEIL = 0.429
# ---- package CC: cells per stack from study/cc/cc_cells.json (cc_cells.py); pump edge per cell (25 nm x d_s / 5 nm) unless CC_PEDGE_NM is set
import json as _json
_CC = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cc_cells.json')))
PEDGE_FORCE = os.environ.get('CC_PEDGE_NM', '')
if CASE == '1thz':
    LU_NM = 576.62
    TAU = 3.4359
    NU0 = 0.01544
    TAU_EE = 0.3356
    _f = 1.0
    CELLS = {'d5': ([151.94, 95.26, 151.94], [0.43092, 0.75525, 0.43092]), 'rec': ([576.62], [1.0])}
else:
    LU_NM = 288.31
    TAU = 6.8718
    NU0 = 0.03088
    TAU_EE = 0.6712
    _f = 0.5
    CELLS = {'d5': ([75.97, 47.63, 75.97], [0.43092, 0.75525, 0.43092]), 'rec': ([288.31], [1.0])}
PEDGE_CELL = {'d5': 25.0, 'rec': 25.0}
for _k, _r in _CC.items():
    _n = 's' + _k.replace('/', '_')
    CELLS[_n] = ([l * _f for l in _r['len_1thz_nm']], [_r['K_S'], _r['K_gap'], _r['K_S']])
    PEDGE_CELL[_n] = _r['pump_edge_default_nm']
if PEDGE_FORCE:
    PEDGE_CELL = {k: float(PEDGE_FORCE) for k in PEDGE_CELL}
TAU = float(os.environ.get('T2_TAU', TAU))
NU0 = float(os.environ.get('P6_NU0', NU0))          # Part VI device study: viscosity and stress relaxation set by env (default Part V's)
TAU_EE = float(os.environ.get('P6_TAU_EE', TAU_EE))
EDGE = float(os.environ.get('P6_EDGE', '4.0'))       # Part VI: rise/fall of the slot window in units (default Part V's 4.0)
W_EDGE_NM = PEDGE_NM / (2 * math.atanh(0.8))   # tanh scale for the 10-90 % width of the pump edges
WK_NM = KEDGE_NM / (2 * math.atanh(0.8)) if KEDGE_NM > 0 else 0.0


def cell_length(cell):
    return sum(CELLS[cell][0]) / LU_NM


def profiles(cell, x):
    """K(x) (sharp) and electrode profile P(x) (tanh edges) at positions x (model units)."""
    lens, Ks = CELLS[cell]
    xn = np.asarray(x) * LU_NM
    b = np.cumsum(lens)
    idx = np.searchsorted(b[:-1], xn, side='right')
    K = np.array(Ks)[idx]
    if WK_NM > 0 and len(lens) == 3:
        K = (Ks[0] + (Ks[1] - Ks[0]) * 0.5 * (1 + np.tanh((xn - b[0]) / WK_NM))
             + (Ks[2] - Ks[1]) * 0.5 * (1 + np.tanh((xn - b[1]) / WK_NM)))
    if len(lens) == 3:
        _we = PEDGE_CELL[cell] / (2 * math.atanh(0.8))
        P = 0.5 * (1 - np.tanh((xn - b[0]) / _we)) - 0.5 * (1 + np.tanh((xn - b[1]) / _we))
    else:
        P = np.zeros_like(xn)
    return K, P


def window(tloc, nslots, S=SLOT, on=0.8, edge=EDGE):
    """Slot window: on for 0.8 S with raised-cosine edges of 4 units at start and end."""
    tloc = np.asarray(tloc, dtype=float)
    j = np.floor(tloc / S)
    ph = tloc - j * S
    Ton = on * S
    w = np.where(ph < edge, 0.5 * (1 - np.cos(np.pi * ph / edge)),
                 np.where(ph < Ton - edge, 1.0,
                          np.where(ph < Ton, 0.5 * (1 + np.cos(np.pi * (ph - (Ton - edge)) / edge)), 0.0)))
    w = np.where((tloc < 0) | (j >= nslots), 0.0, w)
    return w, j.astype(int)


class Sim:
    """Batched chain simulator.

    scheme 'LF' or 'MC'; N grid intervals; n_p time steps per pump period (dt = TP/n_p).
    cells: list (len B) of cell names.  C cells per chain.
    Per-batch arrays (len B): p (pump depth), follow (1 clamp follows the gate / 0 fixed),
      gain (link amplitude factor 10^(-l/20)), P0 (passive response used by the link),
      stagger (fraction of a slot), noiseA.
    gated: (B,C) bool array: pump envelope is the slot window (True) or 1 (False).
    delay_steps: (B,C-1) int array, link delay in time steps for the link k -> k+1.
    inp: callable(t array (nt,)) -> array (nt,B,C): extra clamp input of every cell.
    nslots: number of slots in which the window is on.
    """

    def __init__(self, scheme, N, n_p, cells, C=1, p=0.0, follow=1.0, J=0.0, gain=0.0, P0=1.0,
                 stagger=1.0 / 3.0, noiseA=0.0, gated=False, delay_steps=None, inp=None, nslots=0,
                 seed=0.0, visc=False, noise_rng=1234, dec=12, tau=TAU, pump_local_clock=False,
                 nu0=NU0, tau_ee=TAU_EE, pi_bc='extrap', links=None, koff=None, penv=None):
        B = len(cells)
        self.scheme, self.N, self.n_p, self.B, self.C = scheme, N, n_p, B, C
        self.dt = TP / n_p
        self.tau = tau
        self.visc = visc
        self.nu0 = float(nu0) if np.ndim(nu0) == 0 else None; self.tau_ee = float(tau_ee) if np.ndim(tau_ee) == 0 else None; self.pi_bc = pi_bc
        if np.ndim(tau) > 0 or np.ndim(nu0) > 0 or np.ndim(tau_ee) > 0:     # Part VI map study: material values per row (B,1,1); scalars = unchanged
            rowv = lambda v: torch.tensor(np.broadcast_to(np.asarray(v, dtype=float), (B,)).copy(), dtype=DT, device=DEV).reshape(B, 1, 1)
            self.tau, self.nu0, self.tau_ee = rowv(tau), rowv(nu0), rowv(tau_ee)
        self.cells = cells
        Ls = np.array([cell_length(c) for c in cells])
        self.L = Ls
        dx = Ls / N
        if scheme == 'LF':
            M = N + 1
            xs = [np.arange(M) * d for d in dx]
        else:
            M = N + 3
            xs = [(np.arange(M) - 1) * d for d in dx]
        self.M = M
        Kb = np.zeros((B, 1, M)); Pb = np.zeros((B, 1, M)); xb = np.zeros((B, M))
        for b in range(B):
            Kb[b, 0], Pb[b, 0] = profiles(cells[b], np.clip(xs[b], 0.0, Ls[b]))
            xb[b] = xs[b]
        self.x = xb
        self.K = torch.tensor(Kb, dtype=DT, device=DEV)
        self.P = torch.tensor(Pb, dtype=DT, device=DEV)
        self.lam = torch.tensor(self.dt / dx, dtype=DT, device=DEV).reshape(B, 1, 1)
        self.dx = torch.tensor(dx, dtype=DT, device=DEV).reshape(B, 1, 1)
        bc = lambda v: np.broadcast_to(np.asarray(v, dtype=float), (B,)).copy()
        self.p = np.broadcast_to(np.asarray(p, dtype=float).reshape(B, -1), (B, C)).copy(); self.follow = bc(follow); self.gain = bc(gain); self.P0 = bc(P0)
        self.stagger = bc(stagger); self.noiseA = bc(noiseA); self.J = float(J)
        self.gated = np.broadcast_to(np.asarray(gated, dtype=bool), (B, C)).copy()
        self.nslots = nslots
        self.inp = inp
        self.pump_local_clock = pump_local_clock
        if delay_steps is None:
            delay_steps = np.zeros((B, max(C - 1, 1)), dtype=int)
        self.delay = np.asarray(delay_steps, dtype=int).reshape(B, -1)
        self.W = 4 * n_p                       # two carrier periods in steps
        self.Lbuf = int(self.delay.max()) + self.W + 8
        self.links = links
        self.penv = penv
        self.koff = None if koff is None else np.asarray(koff, dtype=float).reshape(B, C)
        if links is not None:
            src, dst, dly, gn = links
            self.lk_src = torch.tensor(np.asarray(src), dtype=torch.long, device=DEV)
            self.lk_dst = torch.tensor(np.asarray(dst), dtype=torch.long, device=DEV)
            self.lk_delay = torch.tensor(np.asarray(dly, dtype=int).reshape(B, -1), dtype=torch.long, device=DEV)
            self.lk_gain = torch.tensor(np.asarray(gn, dtype=float).reshape(B, -1), dtype=DT, device=DEV)
            self.Lbuf = int(self.lk_delay.max()) + self.W + 8
        self.Ybuf = torch.zeros((B, C, self.Lbuf), dtype=DT, device=DEV)
        self.CS = torch.zeros((B, C, self.Lbuf), dtype=DT, device=DEV)
        self.cs_run = torch.zeros((B, C), dtype=DT, device=DEV)
        # state
        seedb = bc(seed)
        h = np.ones((B, C, M)); q = np.full((B, C, M), self.J)
        for b in range(B):
            h[b, :, :] += seedb[b] * np.sin(np.pi * np.clip(xs[b], 0, Ls[b]) / (2 * Ls[b]))
        self.h = torch.tensor(h, dtype=DT, device=DEV); self.q = torch.tensor(q, dtype=DT, device=DEV)
        self.Pi = torch.zeros((B, C, M), dtype=DT, device=DEV)
        self.n = 0
        self.dec = dec
        self.umax = torch.zeros((B, C), dtype=DT, device=DEV)
        self.dead = np.zeros(B, dtype=bool); self.dead_t = np.full(B, np.nan)
        self.ys = []; self.ts = []; self.um_chunks = []
        # noise tones
        rng = np.random.default_rng(noise_rng)
        self.nf = F0 * (1 + 0.25 * np.linspace(-1, 1, 64))
        self.nph = rng.uniform(0, 2 * np.pi, size=(B, C, 64))
        self.tp_gain = torch.tensor(self.gain / self.P0, dtype=DT, device=DEV).reshape(B, 1)
        self.t_p = torch.tensor(self.p, dtype=DT, device=DEV).reshape(B, C)
        self.t_follow = torch.tensor(self.follow, dtype=DT, device=DEV).reshape(B, 1)
        self.t_delay = torch.tensor(self.delay, dtype=torch.long, device=DEV)
        self.flip = False

    # ---------------------------------------------------------------- per-chunk drive tables
    def _tables(self, n0, nt):
        """Envelope E (nt,B,C), pump carrier sin(2 w0 t) (nt,B,C), extra clamp input (nt,B,C)."""
        B, C = self.B, self.C
        t = (n0 + np.arange(nt)) * self.dt
        koff = np.arange(C)[None, :] * self.stagger[:, None] * SLOT          # (B,C)
        if self.koff is not None:
            koff = self.koff
        tloc = t[:, None, None] - koff[None]
        if self.nslots > 0:
            w, _ = window(tloc, self.nslots)
        else:
            w = np.zeros((nt, B, C))
        E = np.where(self.gated[None], w, 1.0)
        if self.penv is not None:
            E = E * self.penv(t)
        if self.pump_local_clock:
            s2 = np.sin(2 * W0 * tloc)
        else:
            s2 = np.broadcast_to(np.sin(2 * W0 * t)[:, None, None], (nt, B, C))
        if self.inp is not None:
            x = np.array(self.inp(t), dtype=float)
            x = np.broadcast_to(x, (nt, B, C)).copy()
        else:
            x = np.zeros((nt, B, C))
        if np.any(self.noiseA > 0):
            for b in np.nonzero(self.noiseA > 0)[0]:
                arg = 2 * np.pi * self.nf[None, None, :] * t[:, None, None] + self.nph[b][None]
                x[:, b, :] += (self.noiseA[b] / 8.0) * np.sin(arg).sum(axis=2)
        return (torch.tensor(E * s2, dtype=DT, device=DEV), torch.tensor(x, dtype=DT, device=DEV))

    def _link(self, m):
        """Link input (B,C) at step index m (cell 0 gets 0)."""
        B, C = self.B, self.C
        out = torch.zeros((B, C), dtype=DT, device=DEV)
        if self.links is not None:
            idx = torch.clamp(m - self.lk_delay, max=self.n)
            valid = idx >= 0
            idc = torch.clamp(idx, min=0)
            base = (self.lk_src * self.Lbuf).unsqueeze(0)
            Yf = self.Ybuf.reshape(B, -1); Cf = self.CS.reshape(B, -1)
            yd = torch.gather(Yf, 1, base + idc % self.Lbuf)
            cs1 = torch.gather(Cf, 1, base + idc % self.Lbuf)
            i0 = idc - self.W
            cs0 = torch.gather(Cf, 1, base + torch.clamp(i0, min=0) % self.Lbuf)
            full = i0 >= 0
            mean = torch.where(full, (cs1 - cs0) / self.W, cs1 / (idc + 1).to(DT))
            s = torch.where(valid, self.lk_gain * (yd - mean), torch.zeros_like(yd))
            out.index_add_(1, self.lk_dst, s)
            return out
        if C == 1:
            return out
        idx = m - self.t_delay                                    # (B,C-1)
        idx = torch.clamp(idx, max=self.n)
        valid = idx >= 0
        idc = torch.clamp(idx, min=0)
        g = idc % self.Lbuf
        yd = torch.gather(self.Ybuf[:, :-1, :], 2, g.unsqueeze(-1)).squeeze(-1)
        cs1 = torch.gather(self.CS[:, :-1, :], 2, g.unsqueeze(-1)).squeeze(-1)
        i0 = idc - self.W
        g0 = torch.clamp(i0, min=0) % self.Lbuf
        cs0 = torch.gather(self.CS[:, :-1, :], 2, g0.unsqueeze(-1)).squeeze(-1)
        full = i0 >= 0
        mean = torch.where(full, (cs1 - cs0) / self.W, cs1 / (idc + 1).to(DT))
        s = self.tp_gain * (yd - mean)
        out[:, 1:] = torch.where(valid, s, torch.zeros_like(s))
        return out

    def drain(self):
        if self.scheme == 'LF':
            return self.h[..., self.N - 1] - 1.0
        return self.h[..., self.N + 1] - 1.0

    def _bc_mc(self, h, q, clamp):
        N = self.N
        h[..., 1] = clamp
        h[..., 0] = 2 * clamp - h[..., 2]
        q[..., 0] = q[..., 2]
        q[..., N + 1] = self.J
        h[..., N + 2] = h[..., N]
        q[..., N + 2] = 2 * self.J - q[..., N]

    def _pi_ghost(self, Pi):
        N = self.N
        if self.pi_bc == 'even':
            Pi[..., 0] = Pi[..., 2]
        elif self.pi_bc == 'odd':
            Pi[..., 0] = -Pi[..., 2]
        elif self.pi_bc == 'extrap2':
            Pi[..., 0] = 3 * Pi[..., 1] - 3 * Pi[..., 2] + Pi[..., 3]
        else:
            Pi[..., 0] = 2 * Pi[..., 1] - Pi[..., 2]
        Pi[..., N + 2] = Pi[..., N]

    def _u_visc(self, q, h):
        uu = q / h
        if self.pi_bc == 'extrap':
            uu[..., 0] = 2 * uu[..., 1] - uu[..., 2]
        elif self.pi_bc == 'extrap2':
            uu[..., 0] = 3 * uu[..., 1] - 3 * uu[..., 2] + uu[..., 3]
        return uu

    KEYS = ('h', 'q', 'Pi', 'Ybuf', 'CS', 'cs_run', 'umax', 't_p', 'tp_gain')

    def state_dict(self):
        d = {k: getattr(self, k) for k in self.KEYS}
        d.update(n=self.n, flip=self.flip, dead=self.dead, dead_t=self.dead_t, noiseA=self.noiseA,
                 ys=self.ys, ts=self.ts, um_chunks=self.um_chunks)
        return d

    def load_state(self, s):
        for k in self.KEYS:
            setattr(self, k, s[k])
        self.n, self.flip, self.dead, self.dead_t, self.noiseA = s['n'], s['flip'], s['dead'], s['dead_t'], s['noiseA']
        self.ys, self.ts, self.um_chunks = s['ys'], s['ts'], s['um_chunks']

    def run(self, nsteps, record=True):
        N, lam, K, P, dt, tau, J = self.N, self.lam, self.K, self.P, self.dt, self.tau, self.J
        chunk = 2 * self.n_p
        done = 0
        mc = self.scheme == 'MC'
        while done < nsteps:
            nt = min(chunk, nsteps - done)
            pumpc, xin = self._tables(self.n, nt + 1)
            pump = self.t_p.unsqueeze(0) * pumpc                 # (nt+1,B,C)
            yrec = torch.zeros((nt, self.B, self.C), dtype=DT, device=DEV)
            um_c = torch.zeros((self.B, self.C), dtype=DT, device=DEV)
            for i in range(nt):
                h, q = self.h, self.q
                y = self.drain()
                yrec[i] = y
                self.cs_run = self.cs_run + y
                g = self.n % self.Lbuf
                self.Ybuf[:, :, g] = y
                self.CS[:, :, g] = self.cs_run
                pm = pump[i]
                clampin = xin[i] + self._link(self.n)
                Pc = P[..., 0] if not mc else P[..., 1]
                clamp = 1.0 + self.t_follow * pm * Pc + clampin
                href = 1.0 + pm.unsqueeze(-1) * P
                if not mc:
                    H = h.clone(); Q = q.clone()
                    H[..., 0] = clamp
                    Q[..., 0] = clamp * (q[..., 1] / h[..., 1])
                    H[..., N] = h[..., N - 1]
                    Q[..., N] = J
                    f2 = Q * Q / H
                    phi = K * (H - href)
                    hn = H.clone(); qn = Q.clone()
                    hav = 0.5 * (H[..., 2:] + H[..., :-2])
                    hnew = hav - 0.5 * lam * (Q[..., 2:] - Q[..., :-2])
                    qnew = (0.5 * (Q[..., 2:] + Q[..., :-2]) - 0.5 * lam * (f2[..., 2:] - f2[..., :-2])
                            - 0.5 * lam * hav * (phi[..., 2:] - phi[..., :-2]))
                    qnew = qnew + dt * (-(qnew - hnew * J) / tau)
                    hn[..., 1:N] = hnew; qn[..., 1:N] = qnew
                    self.h, self.q = hn, qn
                    u = (qnew / hnew).abs().amax(dim=-1)
                else:
                    pm1 = pump[i + 1]
                    clamp1 = 1.0 + self.t_follow * pm1 * Pc + xin[i + 1] + self._link(self.n + 1)
                    href1 = 1.0 + pm1.unsqueeze(-1) * P
                    self._bc_mc(h, q, clamp)
                    phi = K * (h - href)
                    f2 = q * q / h
                    if self.visc:
                        f2 = f2 - self.Pi
                    hs = h.clone(); qs = q.clone()
                    fwd = not self.flip
                    if fwd:
                        a, b_ = slice(0, -1), slice(1, None)      # update nodes a using (b_ - a)
                    else:
                        a, b_ = slice(1, None), slice(0, -1)
                    sg = 1.0 if fwd else -1.0
                    hs[..., a] = h[..., a] - sg * lam * (q[..., b_] - q[..., a])
                    qs[..., a] = (q[..., a] - sg * lam * (f2[..., b_] - f2[..., a])
                                  - sg * lam * h[..., a] * (phi[..., b_] - phi[..., a])
                                  - dt * (q[..., a] - h[..., a] * J) / tau)
                    if self.visc:
                        uu = self._u_visc(q, h)
                        Pis = self.Pi.clone()
                        Pis[..., a] = self.Pi[..., a] + dt / self.tau_ee * (
                            self.nu0 * h[..., a] * sg * (uu[..., b_] - uu[..., a]) / self.dx - self.Pi[..., a])
                    self._bc_mc(hs, qs, clamp1)
                    phis = K * (hs - href1)
                    f2s = qs * qs / hs
                    if self.visc:
                        self._pi_ghost(Pis)
                        f2s = f2s - Pis
                    hn = hs.clone(); qn = qs.clone()
                    # corrector uses the opposite one-sided difference
                    hn[..., b_] = 0.5 * (h[..., b_] + hs[..., b_] - sg * lam * (qs[..., b_] - qs[..., a]))
                    qn[..., b_] = 0.5 * (q[..., b_] + qs[..., b_] - sg * lam * (f2s[..., b_] - f2s[..., a])
                                         - sg * lam * hs[..., b_] * (phis[..., b_] - phis[..., a])
                                         - dt * (qs[..., b_] - hs[..., b_] * J) / tau)
                    if self.visc:
                        us = self._u_visc(qs, hs)
                        Pin = Pis.clone()
                        Pin[..., b_] = 0.5 * (self.Pi[..., b_] + Pis[..., b_] + dt / self.tau_ee * (
                            self.nu0 * hs[..., b_] * sg * (us[..., b_] - us[..., a]) / self.dx - Pis[..., b_]))
                        self._pi_ghost(Pin)
                        self.Pi = Pin
                    self._bc_mc(hn, qn, clamp1)
                    self.h, self.q = hn, qn
                    self.flip = not self.flip
                    u = (qn[..., 1:N + 2] / hn[..., 1:N + 2]).abs().amax(dim=-1)
                um_c = torch.maximum(um_c, torch.nan_to_num(u, nan=1e9, posinf=1e9))
                self.n += 1
                if (self.n % 25) == 0:
                    self._check_dead()
            self._check_dead()
            self.umax = torch.maximum(self.umax, um_c)
            if record:
                self.ys.append(yrec[::self.dec].cpu().numpy().astype(np.float64))
                self.ts.append((self.n - nt + np.arange(0, nt, self.dec)) * self.dt)
                self.um_chunks.append(um_c.cpu().numpy().copy())
            done += nt
        return self

    def _check_dead(self):
        hh = self.h
        bad = (~torch.isfinite(hh).all(dim=2).all(dim=1)) | (hh.amin(dim=2).amin(dim=1) < 1e-6) \
            | (~torch.isfinite(self.q).all(dim=2).all(dim=1))
        if bool(bad.any()):
            for b in np.nonzero(bad.cpu().numpy())[0]:
                if not self.dead[b]:
                    self.dead[b] = True
                    self.dead_t[b] = self.n * self.dt
                self.h[b] = 1.0; self.q[b] = self.J; self.Pi[b] = 0.0
                self.t_p[b] = 0.0; self.tp_gain[b] = 0.0
                if self.links is not None:
                    self.lk_gain[b] = 0.0
                self.Ybuf[b] = 0.0; self.CS[b] = 0.0; self.cs_run[b] = 0.0
                self.noiseA[b] = 0.0
                self.killed_inp = True
            if self.inp is not None and not hasattr(self, '_inp_orig'):
                self._inp_orig = self.inp
                dead = self.dead

                def masked(t, f=self._inp_orig):
                    x = np.array(f(t), dtype=float)
                    x = np.broadcast_to(x, (len(t), self.B, self.C)).copy()
                    x[:, dead, :] = 0.0
                    return x
                self.inp = masked

    def series(self):
        return np.concatenate(self.ts), np.concatenate(self.ys, axis=0)

    def umax_np(self):
        return self.umax.cpu().numpy().copy()


def phasor(t, y, t0, t1):
    """Drain phasor Z with y = Im(Z e^{i w0 t}) fitted over [t0,t1) (whole carrier periods).
    y: (nt, ...) ; returns complex array (...)."""
    m = (t >= t0 - 1e-9) & (t < t1 - 1e-9)
    tt = t[m]
    e = np.exp(-1j * W0 * tt)
    yy = y[m]
    return 2j * np.tensordot(e, yy, axes=(0, 0)) / len(tt)


def passive_P0_analytic(cell='d5', f=F0, tau=TAU):
    """Continuum linear response: |h(L)| per unit source-clamp amplitude, J = 0, unpumped."""
    lens, Ks = CELLS[cell]
    w = 2 * np.pi * f
    # state vector (phi = K h, q); in a stretch: K h'' + w(w + i/tau) h = 0, q = -K h_x/( -i w + 1/tau)
    Mtot = np.eye(2, dtype=complex)
    for l_nm, Kk in zip(lens, Ks):
        l = l_nm / LU_NM
        k = np.sqrt(w * (w + 1j / tau) / Kk)
        g = 1.0 / (-1j * w + 1.0 / tau)
        # h = A cos kx + B sin kx ; phi = K h ; q = -g K h_x = -g K k(-A sin + B cos)
        # at x=0: phi0 = K A ; q0 = -g K k B
        c, s = np.cos(k * l), np.sin(k * l)
        # phi(l) = K(A c + B s) = phi0 c + (-q0/(g k)) s
        # q(l) = -g K k(-A s + B c) = g k phi0 s + q0 c
        Ms = np.array([[c, -s / (g * k)], [g * k * s, c]])
        Mtot = Ms @ Mtot
    # source: phi0 = K0 * a, q0 unknown; drain: q(L) = 0
    K0, KL = Ks[0], Ks[-1]
    phi0 = K0 * 1.0
    q0 = -Mtot[1, 0] * phi0 / Mtot[1, 1]
    phiL = Mtot[0, 0] * phi0 + Mtot[0, 1] * q0
    return phiL / KL      # complex h(L)/a  (time dependence e^{-i w t})
