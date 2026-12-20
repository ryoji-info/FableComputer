# Part VI study3 (gain role): the drift-gain cell with S-gate control, built on the first code (ha_engine.py, unchanged).
# GSim subclasses ha_engine.Sim and reuses its constructor (grid, profiles, ring buffers, fan-in links, noise tones, drive tables),
# and replaces ONLY run() and the MC boundary routine by a generalised MacCormack step (BRIEF3, Section 4):
#   dh/dt + dq/dx = 0
#   dq/dt + d(q^2/h - Pi)/dx + h d[K(x,t) (h - h_ref)]/dx = -(q - h J / h_s)/tau
#   tau_ee dPi/dt + Pi = nu0 h du/dx
#   h_s(x,t) = 1 + s1(t) W1(x) + s2(t) W2(x);  K = K0(x) f(h_s), f(h) = [s(h n0)/s(n0)]^2 / h  (closed form of the S stretch)
#   h_ref = h_s + g1(t) W1 + g2(t) W2 + g3(t)       (g: AC gate swings for Q7/Q8; 0 otherwise)
#   clamp h(0,t) = h_ref(0,t) + drive + noise + links;   drain q(L) = J (per row)
# With J = 0, s = g = 0 (h_s = 1, f = 1) and p = 0 the arithmetic is that of Sim.run's MC branch, operation for operation
# except that h_ref = 1 + 0 (checked in runs/passive_check).
import math, numpy as np, torch
import ha_engine as E
from ha_engine import DT, DEV

# closed form factor of the stiffness for a shifted rest density (S stretch of 2/2/2: C = cap(2 nm) + cap(2 nm))
G0_SS = 0.9343570619760714      # g of Part I Eq. (1) at n0 for C_S of 2/2/2 (ref/sbg_ref.py speed_eq1; NOTES)
# study3 (BRIEF3 4.3): the three cells with the brief's exact lengths; g0 of Eq. (1) per stretch (code/chk/kcheck.py)
E.CELLS['G0'] = ([109.967, 68.936, 109.967], [0.240009, 0.265803, 0.240009]); E.PEDGE_CELL['G0'] = 10.0
E.CELLS['G1'] = ([136.056, 85.290, 136.056], [0.361032, 0.430922, 0.361032]); E.PEDGE_CELL['G1'] = 10.0
E.CELLS['GI'] = ([576.62], [1.0]); E.PEDGE_CELL['GI'] = 25.0
G0STRETCH = {'G0': (0.9343570619760714, 1.245809415968095), 's2_2_2': (0.9343570619760714, 1.245809415968095),
             'G1': (2.335892654940178, 3.114523539920238), 'GI': (9.343570619760712,), 'rec': (9.343570619760712,)}
# C3c design variants of G1 with unequal S-gate widths (same gap, same total S length -> same one-way time, fundamental unchanged)
for _nm, _fa in (('G1w', 0.6), ('G1n', 1.4)):
    E.CELLS[_nm] = ([136.056 * _fa, 85.290, 136.056 * (2 - _fa)], [0.361032, 0.430922, 0.361032]); E.PEDGE_CELL[_nm] = 10.0
    G0STRETCH[_nm] = G0STRETCH['G1']
USE_MASS = True                # BRIEF3 4.6: force term (h/m) d[m K (h - h_ref)]/dx with m = sqrt(h_s)


def g0_profile(cell, x):
    """g0 of Part I Eq. (1) at each node, by the stretch the node lies in (sharp boundaries)."""
    lens, _ = E.CELLS[cell]
    xn = np.asarray(x) * E.LU_NM
    b = np.cumsum(lens)
    idx = np.searchsorted(b[:-1], xn, side='right')
    gs = G0STRETCH[cell]
    if len(gs) == 1:
        return np.full_like(xn, gs[0])
    return np.array([gs[0], gs[1], gs[0]])[idx]


def kfac(h, g0=G0_SS):
    sq = torch.sqrt(h) if torch.is_tensor(h) else np.sqrt(h)
    g = g0 * sq
    s = (1 + g) / (torch.sqrt(1 + 2 * g) if torch.is_tensor(g) else np.sqrt(1 + 2 * g))
    s1 = (1 + g0) / ((1 + 2 * g0) ** 0.5)
    return (s / s1) ** 2 / h


def sgate_shapes(cell, x):
    """W1 (source-side S gate) and W2 (drain-side S gate) on positions x (model units); zeros for a one-stretch cell."""
    lens, Ks = E.CELLS[cell]
    xn = np.asarray(x) * E.LU_NM
    if len(lens) != 3:
        return np.zeros_like(xn), np.zeros_like(xn)
    b = np.cumsum(lens)
    we = E.PEDGE_CELL[cell] / (2 * math.atanh(0.8))
    return 0.5 * (1 - np.tanh((xn - b[0]) / we)), 0.5 * (1 + np.tanh((xn - b[1]) / we))


class GSim(E.Sim):
    """sig(t) -> (nt,B,C,2) S-gate shifts (sigma1, sigma2) [None = static, given by sig0 (B,C,2)];
    gsw(t) -> (nt,B,C,3) AC swings of h_ref with shapes W1, W2, 1 [None = 0]. J per row (B,)."""
    hook = None                     # round 3: callable(sim, h, q) after every step, or None (default: nothing changes)

    def __init__(self, N, n_p, cells, J, sig0=None, sig=None, gsw=None, g0=G0_SS, yref=False, **kw):
        kw.setdefault('pi_bc', 'odd')
        self.yref = bool(yref)          # round 2 (BRIEF4 2): drain output y = h(L) - h_ref(L) if True; False = round 1 (h(L) - h_s(L))
        super().__init__('MC', N, n_p, cells, p=np.zeros(len(cells)), J=0.0, **kw)
        B, C, M = self.B, self.C, self.M
        self.Jr = torch.tensor(np.broadcast_to(np.asarray(J, float), (B,)).copy(), dtype=DT, device=DEV).reshape(B, 1)
        self.J3 = self.Jr.unsqueeze(-1)
        W1 = np.zeros((B, 1, M)); W2 = np.zeros((B, 1, M))
        for b in range(B):
            W1[b, 0], W2[b, 0] = sgate_shapes(cells[b], np.clip(self.x[b], 0.0, self.L[b]))
        self.W1 = torch.tensor(W1, dtype=DT, device=DEV); self.W2 = torch.tensor(W2, dtype=DT, device=DEV)
        gp = np.zeros((B, 1, M))
        for b in range(B):
            gp[b, 0] = g0_profile(cells[b], np.clip(self.x[b], 0.0, self.L[b]))
        self.g0 = torch.tensor(gp, dtype=DT, device=DEV)
        self.sig = sig; self.gsw = gsw
        s0 = np.zeros((B, C, 2)) if sig0 is None else np.broadcast_to(np.asarray(sig0, float), (B, C, 2)).copy()
        self.sig0 = torch.tensor(s0, dtype=DT, device=DEV)
        self.K0 = self.K
        hs, K = self._hsK(self.sig0)
        self.hs_static, self.K_static = hs, K
        self.m_static = self._mass(hs)
        self.h = hs.clone()
        self.q = self.J3.expand(B, C, M).clone()
        self.umax = torch.zeros((B, C), dtype=DT, device=DEV)

    def _hsK(self, s):            # s: (B,C,2)
        hs = 1.0 + s[..., 0:1] * self.W1 + s[..., 1:2] * self.W2
        if self.sig is None and not bool((s != 0).any()):
            return hs, self.K0.expand_as(hs)
        return hs, self.K0 * kfac(hs, self.g0)

    def _mass(self, hs):
        return torch.sqrt(hs) if USE_MASS else torch.ones_like(hs)

    def landau(self):
        """slowest wave against the drift min_x [sqrt(K h_s) - J/h_s] over nodes 1..N+1 (static profile), per row and cell."""
        hs, K = self.hs_static, self.K_static
        v = torch.sqrt(K * hs) - self.J3 / hs
        return v[..., 1:self.N + 2].amin(dim=-1).cpu().numpy()

    def drain(self):
        if self.yref:
            return self.h[..., self.N + 1] - self._hrL
        return self.h[..., self.N + 1] - self._hsL

    def _bc(self, h, q, clamp):
        N = self.N
        h[..., 1] = clamp
        h[..., 0] = 2 * clamp - h[..., 2]
        q[..., 0] = q[..., 2]
        q[..., N + 1] = self.Jr
        h[..., N + 2] = h[..., N]
        q[..., N + 2] = 2 * self.Jr - q[..., N]

    def run(self, nsteps, record=True):
        N, lam, dt, tau = self.N, self.lam, self.dt, self.tau
        J3 = self.J3
        chunk = 2 * self.n_p
        done = 0
        while done < nsteps:
            nt = min(chunk, nsteps - done)
            _, xin = self._tables(self.n, nt + 1)
            tt = (self.n + np.arange(nt + 1)) * dt
            sg = None if self.sig is None else torch.tensor(np.asarray(self.sig(tt), float), dtype=DT, device=DEV)
            gw = None if self.gsw is None else torch.tensor(np.asarray(self.gsw(tt), float), dtype=DT, device=DEV)
            yrec = torch.zeros((nt, self.B, self.C), dtype=DT, device=DEV)
            um_c = torch.zeros((self.B, self.C), dtype=DT, device=DEV)

            def state(i):
                if sg is None:
                    hs, K, m = self.hs_static, self.K_static, self.m_static
                else:
                    hs, K = self._hsK(sg[i]); m = self._mass(hs)
                href = hs
                if gw is not None:
                    a = gw[i]
                    href = hs + a[..., 0:1] * self.W1 + a[..., 1:2] * self.W2 + a[..., 2:3]
                return hs, K, href, m
            st0 = state(0)
            for i in range(nt):
                h, q = self.h, self.q
                hs, K, href, m = st0
                self._hsL = hs[..., N + 1]
                self._hrL = href[..., N + 1]
                y = self.drain()
                yrec[i] = y
                self.cs_run = self.cs_run + y
                g = self.n % self.Lbuf
                self.Ybuf[:, :, g] = y
                self.CS[:, :, g] = self.cs_run
                clamp = href[..., 1] + xin[i] + self._link(self.n)
                st1 = state(i + 1)
                hs1, K1, href1, m1 = st1
                clamp1 = href1[..., 1] + xin[i + 1] + self._link(self.n + 1)
                self._bc(h, q, clamp)
                phi = m * K * (h - href)          # m K (h - h_ref): the potential (BRIEF3 4.6); m = 1 -> old
                f2 = q * q / h
                if self.visc:
                    f2 = f2 - self.Pi
                hst = h.clone(); qst = q.clone()
                fwd = not self.flip
                if fwd:
                    a, b_ = slice(0, -1), slice(1, None)
                else:
                    a, b_ = slice(1, None), slice(0, -1)
                sgn = 1.0 if fwd else -1.0
                Jh = J3 / hs
                hst[..., a] = h[..., a] - sgn * lam * (q[..., b_] - q[..., a])
                qst[..., a] = (q[..., a] - sgn * lam * (f2[..., b_] - f2[..., a])
                               - sgn * lam * (h[..., a] / m[..., a]) * (phi[..., b_] - phi[..., a])
                               - dt * (q[..., a] - h[..., a] * Jh[..., a]) / tau)
                if self.visc:
                    uu = self._u_visc(q, h)
                    Pis = self.Pi.clone()
                    Pis[..., a] = self.Pi[..., a] + dt / self.tau_ee * (
                        self.nu0 * h[..., a] * sgn * (uu[..., b_] - uu[..., a]) / self.dx - self.Pi[..., a])
                self._bc(hst, qst, clamp1)
                phis = m1 * K1 * (hst - href1)
                f2s = qst * qst / hst
                if self.visc:
                    self._pi_ghost(Pis)
                    f2s = f2s - Pis
                Jh1 = J3 / hs1
                hn = hst.clone(); qn = qst.clone()
                hn[..., b_] = 0.5 * (h[..., b_] + hst[..., b_] - sgn * lam * (qst[..., b_] - qst[..., a]))
                qn[..., b_] = 0.5 * (q[..., b_] + qst[..., b_] - sgn * lam * (f2s[..., b_] - f2s[..., a])
                                     - sgn * lam * (hst[..., b_] / m1[..., b_]) * (phis[..., b_] - phis[..., a])
                                     - dt * (qst[..., b_] - hst[..., b_] * Jh1[..., b_]) / tau)
                if self.visc:
                    us = self._u_visc(qst, hst)
                    Pin = Pis.clone()
                    Pin[..., b_] = 0.5 * (self.Pi[..., b_] + Pis[..., b_] + dt / self.tau_ee * (
                        self.nu0 * hst[..., b_] * sgn * (us[..., b_] - us[..., a]) / self.dx - Pis[..., b_]))
                    self._pi_ghost(Pin)
                    self.Pi = Pin
                self._bc(hn, qn, clamp1)
                self.h, self.q = hn, qn
                self.flip = not self.flip
                u = (qn[..., 1:N + 2] / hn[..., 1:N + 2]).abs().amax(dim=-1)
                um_c = torch.maximum(um_c, torch.nan_to_num(u, nan=1e9, posinf=1e9))
                self.n += 1
                if self.hook is not None:          # round 3: optional per-step observer (None = no change)
                    self.hook(self, hn, qn)
                st0 = st1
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
                self.h[b] = self.hs_static[b]; self.q[b] = self.Jr[b].unsqueeze(-1); self.Pi[b] = 0.0
                self.noiseA[b] = 0.0
                if self.links is not None:
                    self.lk_gain[b] = 0.0
