# -*- coding: utf-8 -*-
"""Part VI's first code (gain/code/ha/g_engine.py, class GSim) with a real contact at the source end.
Copy of first/contact_first.py (23 December 2026, morning) for the second part of the contact test.  The only change: a contact whose resistance follows the
rest density under it, with any exponent, per row (LAW below).  Rows with law = 0 have the factor 1.0 exactly and stay bit for bit those of the morning.

No file of the package is changed.  This module makes a subclass of GSim with an own time step and puts it in the place of GSim in memory
(install()), so that the package's own drivers (g3_row.py, g_lib.py) use it.  Inside the cell and at the drain end the step is that of GSim.run,
line for line.  Only the source end x = 0 (node 1 of the scheme) is new.

ends = "wave"       the source end of this test, for every resistance, zero included (below)
       "copy"       the step of this module with the conditions of Part VI: h = H0 and an odd mirror of the stress at all times, even mirror of
                    the current.  It tests that the copied lines are those of GSim.run
       "published"  GSim.run of the package itself, called unchanged

The source end "wave".  H0(t) = h_ref(0,t) + n(t); z = Z_s / (m K) with m, K of node 1 at the same time level; J the bias.
  contact law       h + z (q - J) = H0                         at all times
  viscous stress    P = 0                                      while fluid flows in  (q > 0): two waves enter, two conditions
                    no condition                               while fluid flows out (q < 0): one wave enters, one condition
Node 1 stands at x = 0 and both stages of a step end at time level n + 1, where H0 is taken, so place and time are right.
How it is solved.  In both stages of the step the differences at node 1 are taken from inside the cell (nodes 1 and 2) for h, q and P alike; no ghost
value beyond x = 0 is used.  This gives a provisional state (hp, qp, Pp) that is right for the wave that leaves the cell.  Then the waves that enter
are added.  A wave of speed l that changes the density by d changes q by l d and P by [K h - (l - u)^2] d.  With lf the fast wave into the cell
(about u + sqrt(K h + nu0/tau_ee)) and ls the slow wave (speed s u, about u k / (K h + k - u^2), k = nu0/tau_ee):
  flowing out   h = hp + a,       q = qp + lf a,          P = Pp + Pl a ;       a from the contact law
  flowing in    h = hp + a + b,   q = qp + lf a + ls b,   P = Pp + Pl a + Ps b = 0 ;   a, b from the contact law and P = 0
so for one wave  a = [H0 - hp - z (qp - J)] / (1 + z lf).  The denominator is positive for every Z_s >= 0 as long as the flow is slower than the wave,
so the two relations always have a solution, and the feedback of the current on the density is divided by 1 + z lf.  With Z_s = 0, h = H0 exactly.
The mass balance of the end node is kept by this too: hp contains dq/dx from inside, and the difference between dh/dt and -dq/dx enters as a wave.

form (per row) "density"   as above
               "pressure"  while fluid flows out: K h^2/2 - P = K Hc^2/2 with Hc = H0 - z (q - J), in place of h = Hc
R (per row)    resistance in ohm um, Z_s = R / 169.75
law (per row)  LAW: Z_s(t) = R / 169.75 x h_s(0,t)^(-law), with h_s(0,t) the rest density of node 1 (1 + the level of the gate over it) at the same new time level from
               which K and m of node 1 are made.  So R belongs to the rest density 1, and when a level switches, Z_s moves with K and m.  0 = one R for both bits
"""
import math
import os
import sys

import numpy as np

PACK = os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")
HA = os.path.join(PACK, "gain", "code", "ha")
os.environ.setdefault("T2_CASE", "1thz")
if HA not in sys.path:
    sys.path.insert(0, HA)
import torch
import g_lib as L
import g_engine as G
import ha_engine as E

ZU = 169.75                     # ohm um per unit of impedance (PLAN.md)
JTH = 0.11950                   # this code's own threshold of the main cell
BASE = G.GSim                   # the class of the package, unchanged
ENDS = ("wave", "copy", "published")
FORMS = ("density", "pressure")
SET = dict(ends="wave", R=0.0, law=0.0, form="density", graph=False, block=16)     # used by drivers that build a GSim without naming these (g3_row.py)


class CSim(BASE):
    def __init__(self, *a, R=None, law=None, form=None, ends=None, graph=None, block=None, **kw):
        super().__init__(*a, **kw)
        B = self.B
        self.ends = SET["ends"] if ends is None else ends
        assert self.ends in ENDS and self.pi_bc == "odd" and self.visc and self.links is None and self.C == 1
        rows = lambda v, t: np.broadcast_to(np.asarray(v), (B,)).astype(t)
        self.R = rows(SET["R"] if R is None else R, float)
        self.law = rows(SET["law"] if law is None else law, float)
        self.form = rows(SET["form"] if form is None else form, object)
        assert set(self.form) <= set(FORMS) and (self.R >= 0).all()
        assert self.ends == "wave" or (not self.R.any() and not self.law.any() and set(self.form) == {"density"}), "a contact needs ends = wave"
        T = lambda v: torch.tensor(np.asarray(v, float).copy(), dtype=G.DT, device=G.DEV).reshape(B, 1)
        self.Zs = T(self.R / ZU)
        self.has_law = bool(self.law.any()); self.expo = T(-self.law)
        self.has_p = bool((self.form == "pressure").any())
        self.is_p = torch.tensor(self.form == "pressure", device=G.DEV).reshape(B, 1)
        row = lambda v: v[..., 0] if torch.is_tensor(v) else torch.full((B, 1), float(v), dtype=G.DT, device=G.DEV)
        self.r_tau, self.r_nu0, self.r_tee = row(self.tau), row(self.nu0), row(self.tau_ee)
        self.r_k = self.r_nu0 / self.r_tee
        self.r_lam, self.r_dx = self.lam[..., 0], self.dx[..., 0]
        self.graph = bool(SET["graph"] if graph is None else graph) and G.DEV.type == "cuda"
        self.block = int(SET["block"] if block is None else block)

    # ------------------------------------------------------------------ the source end
    def waves(self, h, q, K):
        """speeds of the two waves that can enter at x = 0, and the stress that a unit of density carries in each"""
        k = self.r_k
        u = q / h
        c2 = K * h
        v0 = torch.sqrt(c2 + k)
        lf = u + v0 - u * k / (2 * v0 * (v0 + u).clamp(min=0.05))        # one Newton step from u + v0 on the cubic of Appendix A.1
        D = c2 + k - u * u
        s = k / D
        s = (k - 2 * s * s * u * u + s * s * s * u * u) / D              # the slow wave has the speed s u
        return u, c2, lf, s * u, c2 - (lf - u) ** 2, c2 - (u - s * u) ** 2

    def contact(self, K, m, hs):
        """z = Z_s / (m K) of node 1 at one time level; hs the rest density of node 1 at this level (LAW of the header)"""
        return (self.Zs * hs ** self.expo if self.has_law else self.Zs) / (m * K)

    def close(self, hp, qp, Pp, H0, K, m, hs):
        """(h, q, P) of node 1 from the provisional state and the conditions of the header; all of shape (B, 1)"""
        J = self.Jr
        u, c2, lf, ls, Pl, Ps = self.waves(hp, qp, K)
        z = self.contact(K, m, hs)
        r = H0 - hp - z * (qp - J)
        out = r / (1 + z * lf)
        if self.has_p:
            x = out
            for _ in range(4):
                Hc = H0 - z * (qp + lf * x - J)
                x = x - (0.5 * K * (hp + x) ** 2 - Pp - Pl * x - 0.5 * K * Hc ** 2) / (K * (hp + x) - Pl + K * Hc * z * lf)
            out = torch.where(self.is_p, x, out)
        pr = Pl / Ps
        a2 = (r + Pp / Ps * (1 + z * ls)) / (1 - pr + z * (lf - ls * pr))
        b2 = -(Pp + Pl * a2) / Ps
        inn = qp > 0
        a = torch.where(inn, a2, out)
        b = torch.where(inn, b2, torch.zeros_like(b2))
        q = qp + lf * a + ls * b
        P = torch.where(inn, torch.zeros_like(Pp), Pp + Pl * a)
        h = H0 - z * (q - J)                                             # = hp + a + b; written so that a contact of zero gives H0 to the last bit
        if self.has_p:
            h = torch.where(self.is_p & ~inn, hp + a, h)
        return h, q, P

    def ends_after(self, h, q, P):
        """ghost values: the drain end as in GSim._bc and _pi_ghost (q = J at x = L); beyond x = 0 a straight line, which nothing uses"""
        N, J = self.N, self.Jr
        q[..., N + 1] = J
        h[..., N + 2] = h[..., N]
        q[..., N + 2] = 2 * J - q[..., N]
        P[..., N + 2] = P[..., N]
        for f in (h, q, P):
            f[..., 0] = 2 * f[..., 1] - f[..., 2]

    # ------------------------------------------------------------------ one step (GSim.run, with the source end changed)
    def level(self, sg, gw):
        if sg is None:
            hs, K, m = self.hs_static, self.K_static, self.m_static
        else:
            hs, K = self._hsK(sg)
            m = self._mass(hs)
        href = hs
        if gw is not None:
            href = hs + gw[..., 0:1] * self.W1 + gw[..., 1:2] * self.W2 + gw[..., 2:3]
        return hs, K, href, m

    def step(self, h, q, Pi, S0, S1, xa, xb, fwd):
        lam, dt, tau, J3 = self.lam, self.dt, self.tau, self.J3
        hs, K, href, m = S0
        hs1, K1, href1, m1 = S1
        wave = self.ends == "wave"
        clamp1 = href1[..., 1] + xb
        if not wave:
            self._bc(h, q, href[..., 1] + xa)
        phi = m * K * (h - href)
        f2 = q * q / h
        f2 = f2 - Pi
        hst = h.clone(); qst = q.clone()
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
        uu = self._u_visc(q, h)
        Pis = Pi.clone()
        Pis[..., a] = Pi[..., a] + dt / self.tau_ee * (
            self.nu0 * h[..., a] * sgn * (uu[..., b_] - uu[..., a]) / self.dx - Pi[..., a])
        if wave:
            l1, rt, rn, re, rx = self.r_lam, self.r_tau, self.r_nu0, self.r_tee, self.r_dx
            h1, q1, P1 = h[..., 1], q[..., 1], Pi[..., 1]
            hp = h1 - l1 * (q[..., 2] - q1)
            qp = (q1 - l1 * (f2[..., 2] - f2[..., 1]) - l1 * (h1 / m[..., 1]) * (phi[..., 2] - phi[..., 1])
                  - dt * (q1 - h1 * Jh[..., 1]) / rt)
            Pp = P1 + dt / re * (rn * h1 * (uu[..., 2] - uu[..., 1]) / rx - P1)
            hst[..., 1], qst[..., 1], Pis[..., 1] = self.close(hp, qp, Pp, clamp1, K1[..., 1], m1[..., 1], hs1[..., 1])
            self.ends_after(hst, qst, Pis)
        else:
            self._bc(hst, qst, clamp1)
        phis = m1 * K1 * (hst - href1)
        f2s = qst * qst / hst
        if not wave:
            self._pi_ghost(Pis)
        f2s = f2s - Pis
        Jh1 = J3 / hs1
        hn = hst.clone(); qn = qst.clone()
        hn[..., b_] = 0.5 * (h[..., b_] + hst[..., b_] - sgn * lam * (qst[..., b_] - qst[..., a]))
        qn[..., b_] = 0.5 * (q[..., b_] + qst[..., b_] - sgn * lam * (f2s[..., b_] - f2s[..., a])
                             - sgn * lam * (hst[..., b_] / m1[..., b_]) * (phis[..., b_] - phis[..., a])
                             - dt * (qst[..., b_] - hst[..., b_] * Jh1[..., b_]) / tau)
        us = self._u_visc(qst, hst)
        Pin = Pis.clone()
        Pin[..., b_] = 0.5 * (Pi[..., b_] + Pis[..., b_] + dt / self.tau_ee * (
            self.nu0 * hst[..., b_] * sgn * (us[..., b_] - us[..., a]) / self.dx - Pis[..., b_]))
        if wave:
            g1, w1, V1 = hst[..., 1], qst[..., 1], Pis[..., 1]
            hp = 0.5 * (h1 + g1 - l1 * (qst[..., 2] - w1))
            qp = 0.5 * (q1 + w1 - l1 * (f2s[..., 2] - f2s[..., 1]) - l1 * (g1 / m1[..., 1]) * (phis[..., 2] - phis[..., 1])
                        - dt * (w1 - g1 * Jh1[..., 1]) / rt)
            Pp = 0.5 * (P1 + V1 + dt / re * (rn * g1 * (us[..., 2] - us[..., 1]) / rx - V1))
            hn[..., 1], qn[..., 1], Pin[..., 1] = self.close(hp, qp, Pp, clamp1, K1[..., 1], m1[..., 1], hs1[..., 1])
            self.ends_after(hn, qn, Pin)
        else:
            self._pi_ghost(Pin)
            self._bc(hn, qn, clamp1)
        return hn, qn, Pin

    def start(self, S0, x0):
        """the source node and the ghosts at t = 0 (the row starts from rest with q = J, so the contact law gives h = H0)"""
        self.h[..., 1] = S0[2][..., 1] + x0 - self.contact(S0[1][..., 1], S0[3][..., 1], S0[0][..., 1]) * (self.q[..., 1] - self.Jr)
        self.ends_after(self.h, self.q, self.Pi)

    # ------------------------------------------------------------------ the run
    def run(self, nsteps, record=True):
        if self.ends == "published":
            return super().run(nsteps, record)
        N, dt = self.N, self.dt
        chunk = 2 * self.n_p
        if self.graph:
            assert self.hook is None and not self.flip and chunk % self.block == 0 and self.block % 2 == 0
            nsteps = self.block * int(math.ceil(nsteps / self.block))
        done = 0
        while done < nsteps:
            nt = min(chunk, nsteps - done)
            _, xin = self._tables(self.n, nt + 1)
            tt = (self.n + np.arange(nt + 1)) * dt
            on = lambda f: None if f is None else torch.tensor(np.asarray(f(tt), float), dtype=G.DT, device=G.DEV)
            sg, gw = on(self.sig), on(self.gsw)
            if self.n == 0 and self.ends == "wave":
                self.start(self.level(None if sg is None else sg[0], None if gw is None else gw[0]), xin[0])
            if self.graph:
                yrec, um_c = self.replay(nt, xin, sg, gw)
            else:
                yrec = torch.zeros((nt, self.B, self.C), dtype=G.DT, device=G.DEV)
                um_c = torch.zeros((self.B, self.C), dtype=G.DT, device=G.DEV)
                at = lambda i: self.level(None if sg is None else sg[i], None if gw is None else gw[i])
                S0 = at(0)
                for i in range(nt):
                    S1 = at(i + 1)
                    yrec[i] = self.h[..., N + 1] - (S0[2] if self.yref else S0[0])[..., N + 1]
                    self.h, self.q, self.Pi = self.step(self.h, self.q, self.Pi, S0, S1, xin[i], xin[i + 1], not self.flip)
                    self.flip = not self.flip
                    um_c = torch.maximum(um_c, torch.nan_to_num(self.speed(self.h, self.q), nan=1e9, posinf=1e9))
                    self.n += 1
                    if self.hook is not None:
                        self.hook(self, self.h, self.q)
                    S0 = S1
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

    def speed(self, h, q):
        return (q[..., 1:self.N + 2] / h[..., 1:self.N + 2]).abs().amax(dim=-1)

    def replay(self, nt, xin, sg, gw):
        """the same steps on the graphics processor, recorded once as a CUDA graph of `block` steps and played again (no work for the host in between).
        Rows that fail are looked for at the end of every chunk only."""
        nb = self.block
        if not hasattr(self, "_g"):
            c1 = 2 * self.n_p + 1
            st = self._st = dict(x=torch.zeros((c1,) + tuple(xin.shape[1:]), dtype=G.DT, device=G.DEV),
                                 sg=None if sg is None else torch.zeros((c1,) + tuple(sg.shape[1:]), dtype=G.DT, device=G.DEV),
                                 gw=None if gw is None else torch.zeros((c1,) + tuple(gw.shape[1:]), dtype=G.DT, device=G.DEV),
                                 y=torch.zeros((c1 - 1, self.B, self.C), dtype=G.DT, device=G.DEV), um=torch.zeros((self.B, self.C), dtype=G.DT, device=G.DEV),
                                 ix=torch.arange(nb + 1, device=G.DEV))
            self.h, self.q, self.Pi = self.h.clone(), self.q.clone(), self.Pi.clone()
            N = self.N

            def body():
                pick = lambda t: None if t is None else t.index_select(0, st["ix"])
                x, s, w = pick(st["x"]), pick(st["sg"]), pick(st["gw"])
                at = lambda i: self.level(None if s is None else s[i], None if w is None else w[i])
                h, q, P = self.h, self.q, self.Pi
                S0 = at(0); ys, us = [], []
                for i in range(nb):
                    S1 = at(i + 1)
                    ys.append(h[..., N + 1] - (S0[2] if self.yref else S0[0])[..., N + 1])
                    h, q, P = self.step(h, q, P, S0, S1, x[i], x[i + 1], i % 2 == 0)
                    us.append(self.speed(h, q))
                    S0 = S1
                self.h.copy_(h); self.q.copy_(q); self.Pi.copy_(P)
                st["y"].index_copy_(0, st["ix"][:nb], torch.stack(ys))
                torch.maximum(st["um"], torch.nan_to_num(torch.stack(us), nan=1e9, posinf=1e9).amax(dim=0), out=st["um"])
                st["ix"].add_(nb)
            keep = [t.clone() for t in (self.h, self.q, self.Pi)]
            s_ = torch.cuda.Stream(); s_.wait_stream(torch.cuda.current_stream())
            with torch.cuda.stream(s_):
                for _ in range(2):
                    body()
                for t, k in zip((self.h, self.q, self.Pi), keep):
                    t.copy_(k)
            torch.cuda.current_stream().wait_stream(s_)
            self._g = torch.cuda.CUDAGraph()
            with torch.cuda.graph(self._g):
                body()
            for t, k in zip((self.h, self.q, self.Pi), keep):
                t.copy_(k)
        st = self._st
        st["x"][:nt + 1].copy_(xin)
        if sg is not None:
            st["sg"][:nt + 1].copy_(sg)
        if gw is not None:
            st["gw"][:nt + 1].copy_(gw)
        st["um"].zero_(); st["ix"].copy_(torch.arange(nb + 1, device=G.DEV))
        for _ in range(nt // nb):
            self._g.replay()
        self.n += nt
        return st["y"][:nt].clone(), st["um"].clone()


def install(**kw):
    """puts CSim in the place of GSim for the drivers of the package; kw goes into SET"""
    assert set(kw) <= set(SET), kw
    SET.update(kw)
    G.GSim = CSim
    return CSim
