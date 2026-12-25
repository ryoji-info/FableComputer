# -*- coding: utf-8 -*-
"""The step of contact_second.py (form "density", drain at x = L, state at x = 0 at mid-step, any contact), written with fewer operations for the long runs on the
graphics processor.  Same scheme, same numbers: t7_gpu.py compares it with contact_second.Engine, on the processor and on the graphics processor.

What is different is only the arithmetic:
- the balanced force of step_RMp is written with D = h - h_ref.  With averages <.> and differences d(.) of two neighbouring values its terms
      - d(K h^2/2) + <K><h> d(h_ref) + dK <h h_ref - h^2/2> - <K><h> <D> d(ln m)      are       - <K><h> [dD + <D> d(ln m)] - dK <h D>      exactly;
- everything that depends on the gate levels alone is worked out when the profile is updated (every 8 steps, as in the package), not in every step;
- clock and noise are worked out for a block of 32 steps at once;
- the wave speeds at x = 0 are worked out for both states of a step, as in the reference; with ends.once = True once per step only (faster by a few percent; it changes
  rows with a strong clock and little resistance by up to 1e-3 of the density, because the moment at which the flow at the end turns round moves by a time step);
- the second state at x = 0 enters as a correction of the first cell;
- place and time of the largest fluid speed are not kept.
All rows of a batch must have the same cell, and the edges of its gates must not reach the source end.
"""
import math
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import contact_second as C

R3, P = C.R3, C.P
BLK, PK, NZK = R3.BLK, R3.PK, R3.NZK
S3 = math.sqrt(3.0)


class FastEngine(C.Engine):
    def __init__(self, rows, dev="cpu", ncell=240, **kw):
        super().__init__(rows, dev=dev, ncell=ncell, **kw)
        e = self.ends
        if e.any_pres or e.any_both or e.any_start or not e.all_end or self.ext is not None:
            raise SystemExit("contact_fast.py: only the form density with both ends corrected")
        assert all(r["cell"]["st_nm"] == rows[0]["cell"]["st_nm"] and r["cell"]["C"] == rows[0]["cell"]["C"] for r in rows), "one cell for all rows"
        assert float((self.W1[:, :3] - self.W10[:, None]).abs().max()) < 1e-13 and float((self.W2[:, :3] - self.W20[:, None]).abs().max()) < 1e-13
        n, B = self.n, self.B; z = lambda *s: torch.zeros(*s, dtype=torch.float64, device=dev)
        self.dx = float(self.dxt[0]); self.r = self.dt / self.dx; self.fr = self.dt / C.TAU; self.k = C.NU0_353 / C.TEE_353
        self.Hx, self.Qx, self.Ux, self.Fh, self.Fq, self.Hsum = z(B, n + 1), z(B, n + 1), z(B, n + 1), z(B, n + 1), z(B, n + 1), z(B, n)
        self.Hx[:, :n] = self.h; self.Qx[:, :n] = self.q; self.J2 = 2 * self.J
        self.h, self.q = self.Hx[:, :n], self.Qx[:, :n]                         # the cells are views of the arrays with the ghost cell beyond the drain
        self._ghosts()
        self.half = torch.arange(2 * BLK + 1, dtype=torch.float64, device=dev)[None] * (0.5 * self.dt)
        f = (torch.arange(2 * BLK + 1, device=dev) % (2 * NZK)).double() / (2 * NZK); self.nf = f[None]
        self.ni = (torch.arange(2 * BLK + 1, device=dev) // (2 * NZK)).clamp(max=BLK // NZK - 1); self.nf = torch.where(torch.arange(2 * BLK + 1, device=dev) == 2 * BLK, torch.ones_like(f), f)[None]
        self.tn = torch.arange(BLK // NZK + 1, dtype=torch.float64, device=dev)[None] * (NZK * self.dt)

    def _ghosts(self):
        n = self.n
        self.Hx[:, n].copy_(self.Hx[:, n - 1]); torch.sub(self.J2, self.Qx[:, n - 1], out=self.Qx[:, n])
        torch.div(self.Qx, self.Hx, out=self.Ux); torch.add(self.Hx[:, 1:], self.Hx[:, :-1], out=self.Hsum)

    def _inputs(self):
        """clock and noise at the 65 half steps of a block"""
        t = self.t[:, None] + self.half; s, e, sp = self.slot[:, None], self.edge[:, None], self.span[:, None]
        x = t - torch.floor(t / s) * s
        env = torch.where(x < e, x, torch.where(x > sp - e, sp - x, e))         # distance from the nearer end of the window, at most the edge
        env = 0.5 * (1 - torch.cos(math.pi * env / e))
        env = torch.where((x >= 0) & (x < sp), env, torch.zeros_like(env)); env = torch.where(self.c_win[:, None] > 0, env, torch.ones_like(env))
        a = self.c_amp[:, None] * env * torch.sin(C.W0 * t + self.c_ph[:, None])
        tn = self.t[:, None] + self.tn
        nz = (self.nzA[:, None] * torch.sin(self.nzW[:, None] * tn[:, :, None] + self.nzP[:, None])).sum(2)       # exact every 16 steps, linear in between
        nz = nz[:, self.ni] * (1 - self.nf) + nz[:, self.ni + 1] * self.nf
        return a + nz, a * self.c_tg[:, None]

    def _coefficients(self, t):
        """everything that depends on the levels alone"""
        Hs, K, hs0, K0 = self.prof_t(t)
        Hx = torch.cat([hs0[:, None], Hs, Hs[:, -1:]], 1); Kx = torch.cat([K0[:, None], K, K[:, -1:]], 1); lm = 0.5 * torch.log(Hx)
        up, lo = slice(1, None), slice(None, -1)
        hh, kh, dK, dl = 0.5 * (Hx[:, up] + Hx[:, lo]), 0.5 * (Kx[:, up] + Kx[:, lo]), Kx[:, up] - Kx[:, lo], lm[:, up] - lm[:, lo]
        J = self.J[:, None]; mK, Z = self.ends.contact(hs0, K0)
        self.c = dict(Hs1=Hx[:, 1:], hh=hh, ck=0.5 * kh[:, 1:], cl=0.5 * dl[:, 1:], cK=0.5 * dK[:, 1:], cJ=0.25 * self.fr * J / hh[:, 1:],
                      ek=0.25 * (kh[:, up] + kh[:, lo]), el=0.25 * (dl[:, up] + dl[:, lo]), eK=0.5 * (kh[:, up] - kh[:, lo]), eJ=0.5 * self.fr * J / Hs,
                      hs0=hs0, K0=K0, mK=mK, Z=Z, e0=0.5 * self.fr * self.J / Hs[:, 0], K2=0.5 * K0, last=Hs[:, -1])

    def _waves(self, hi, qi):
        """speeds of the waves at x = 0 and what follows from them"""
        c, k = self.c, self.k; u = qi / hi; u2 = u * u
        D = torch.addcmul(k - u2, c["K0"], hi); X = torch.add(D, u2, alpha=4.0 / 3.0); sX = torch.sqrt(X)
        w = torch.acos(S3 * u * (torch.add(D, u2, alpha=8.0 / 9.0) - 1.5 * k) / (X * sX)).div_(3.0)
        co, si = torch.cos(w), torch.sin(w); m = u * (2.0 / 3.0)
        l = torch.addcmul(m, sX, co, value=2.0 / S3); lg = l * torch.addcmul(m, sX, torch.add(si, co, alpha=1.0 / S3), value=-1.0)
        ku = k * u; su = -ku / lg; Pl = ku / l - k
        A1 = torch.addcmul(c["mK"], c["Z"], l); rho = torch.addcmul(c["mK"], c["Z"], su).div_(A1)
        return l, su, Pl, A1, rho, Pl * rho + k + lg                            # the last one is - (Ps - Pl rho)

    def _end(self, H0, hi, qi, Pi, w):
        """state at x = 0 from the inside state (hi, qi, Pi) and the conditions there; w: the wave speeds and what follows from them"""
        l, su, Pl, A1, rho, den = w; c = self.c
        a = torch.addcmul(c["mK"] * (H0 - hi), c["Z"], self.J - qi).div_(A1)    # fluid flows out: the fast wave alone
        Po = torch.addcmul(Pi, Pl, a); inn = qi > 0; o = self._o
        b = torch.where(inn, Po / den, o)                                       # fluid flows in: the slow wave brings the stress to zero
        a = torch.addcmul(a, rho, b, value=-1.0)
        return hi + a + b, torch.addcmul(torch.addcmul(qi, l, a), su, b), torch.where(inn, o, Po)

    def _fast(self, j, inp, atg):
        c, r, k, n = self.c, self.r, self.k, self.n; h, q, Hx, Qx, Ux, Fh, Fq, Pf, A = self.h, self.q, self.Hx, self.Qx, self.Ux, self.Fh, self.Fq, self.Pf, self.Hsum
        up, lo = slice(1, None), slice(None, -1); a = atg[:, 2 * j + 1:2 * j + 2]
        # ---- first state at x = 0: from the start of the step
        hi, qi, Pi = torch.lerp(h[:, 1], h[:, 0], 1.5), torch.lerp(q[:, 1], q[:, 0], 1.5), torch.lerp(Pf[:, 2], Pf[:, 1], 2.0)
        w = self._waves(hi, qi)
        hb, qb, Pb = self._end(c["hs0"] + inp[:, 2 * j], hi, qi, Pi, w)
        # ---- values on the faces 1 ... n at the middle of the step
        D = torch.sub(Hx, c["Hs1"]).sub_(a)
        t = (D[:, up] - D[:, lo]).addcmul_(D[:, up] + D[:, lo], c["cl"]).mul_(A).mul_(c["ck"])
        D.mul_(Hx); t.addcmul_(D[:, up] + D[:, lo], c["cK"])
        W = Qx * Ux; t.add_(W[:, up]).sub_(W[:, lo])
        Q1, H1 = Fq[:, 1:], Fh[:, 1:]
        torch.add(Qx[:, up], Qx[:, lo], out=Q1); Q1.mul_(0.5 - 0.25 * self.fr).addcmul_(A, c["cJ"]).add_(t, alpha=-0.5 * r)
        torch.sub(Qx[:, up], Qx[:, lo], out=t); torch.add(A, t, alpha=-r, out=H1); H1.mul_(0.5)
        Fh[:, 0].copy_(hb); Fq[:, 0].copy_(qb); Fq[:, n].copy_(self.J)
        # ---- the full step
        D = torch.sub(Fh, c["hh"]).sub_(a); S = Fh[:, up] + Fh[:, lo]
        t = (D[:, up] - D[:, lo]).addcmul_(D[:, up] + D[:, lo], c["el"]).mul_(S).mul_(c["ek"])
        D.mul_(Fh); t.addcmul_(D[:, up] + D[:, lo], c["eK"])
        W = (Fq * Fq).div_(Fh); t.add_(W[:, up]).sub_(W[:, lo])
        h.add_(Fq[:, up] - Fq[:, lo], alpha=-r)
        q.add_(t, alpha=-r).add_(Fq[:, up] + Fq[:, lo], alpha=-0.5 * self.fr).addcmul_(S, c["eJ"])
        # ---- second state at x = 0: at the middle of the step; the first cell is corrected for it
        hm = torch.lerp(hi, torch.lerp(h[:, 1], h[:, 0], 1.5), 0.5); qm = torch.lerp(qi, torch.lerp(q[:, 1], q[:, 0], 1.5), 0.5)
        qm.add_(torch.add(Pf[:, 1] + 0.5 * Pi, Pb, alpha=-1.5), alpha=0.5 * r)
        h2, q2, P2 = self._end(c["hs0"] + inp[:, 2 * j + 1], hm, qm, Pi, w if self.ends.once else self._waves(hm, qm))
        dq, dh = q2 - qb, h2 - hb
        dF = (q2 * q2 / h2 - qb * qb / hb).addcmul_(dh * (h2 + hb), c["K2"])
        h[:, 0].add_(dq, alpha=r); q[:, 0].add_(torch.add(r * dF, dq, alpha=-0.5 * self.fr).addcmul_(dh, c["e0"]))
        # ---- viscous stress, ghost cell beyond the drain, largest speeds
        Pf[:, 0].copy_(P2)
        q.add_(Pf[:, up] - Pf[:, lo], alpha=r)
        self._ghosts()
        Pf[:, 1:].mul_(1.0 - self.dt / C.TEE_353).addcmul_(A, Ux[:, up] - Ux[:, lo], value=0.5 * self.dt * self.k / self.dx)
        torch.maximum(self.um, torch.linalg.vector_norm(Ux[:, :n], ord=math.inf, dim=1), out=self.um)
        torch.maximum(self.uf, (q2 / h2).abs_(), out=self.uf)

    def block(self):
        inp, atg = self._inputs(); self._o = torch.zeros_like(self.t)
        for j in range(BLK):
            if j % PK == 0:
                self._coefficients(self.t + (j + 0.5) * self.dt)
            self._fast(j, inp, atg)
        self.t.add_(BLK * self.dt)
        return self.h[:, -1] - self.c["last"] - atg[:, 2 * BLK]
