# -*- coding: utf-8 -*-
"""The first code (Part VI, class GSim; this morning's CSim with the source end put right) for the quarter cell and the mirrored arm, on the processor.
MSim is a subclass of CSim (contact_first.py).  Inside the cell the step is that of CSim.step (which is that of GSim.run), line for line, with these additions:
  - the swing of h_ref per electrode, forms P and V (cellmodel.Job.R12);
  - the side contact: - G_c m K (h - h_ref) in the balance of h, in both stages;
  - random force, stress rate and current, held for `hold` steps, in both stages (dt f in the first, dt f/2 in the second), and the random voltage of the series contact in H0;
  - the mirrored arm: both ends closed.  q = 0 at the end node itself; beyond it h and P even, q odd, as Part VI's drain end.  No condition at x = 0.
wall = "ghost"  the density of an end node follows from the ghost values, as in Part VI's code (quarter cell: always)
       "flux"   it takes the flux through the last half cell, F = (q of the one stage + q of the other)/2, which is the flux of the scheme between the last two nodes.
                Then the sum of the charge changes by rounding only.  Used for the mirrored arm.
Records: y = h - h_ref at the right end (x = +L) and at the left end (mirror: x = -L; quarter: source end), h at the centre x = 0, every `dec` steps, at the start of the step."""
import math
import time

import numpy as np

import cellmodel as M_
from cellmodel import C, E, G, L

torch = C.torch


class MSim(C.CSim):
    def __init__(self, job):
        self.job = job; g = job.geo; g.register()
        B = job.B
        super().__init__(g.N, job.npp, [g.cell] * B, J=[0.0] * B, sig0=np.zeros((B, 1, 2)), C=1, visc=True, dec=job.dec, yref=True, R=job.R, law=0.0,
                         form=["pressure" if p else "density" for p in job.press], ends="wave", graph=False, **L.mat([True] * B, B))
        T = lambda v: torch.tensor(np.ascontiguousarray(v), dtype=G.DT, device=G.DEV)
        assert abs(self.dt - job.dt) < 1e-15 and abs(float(self.dx[0, 0, 0]) - g.dx) < 1e-15, (float(self.dx[0, 0, 0]), g.dx)
        self.mir = g.mirror; self.nn = g.N // 2 + 1 if g.mirror else 1                 # node at x = 0
        self.tK0, self.tg0, self.tW = T(g.K0)[None, None], T(g.g0)[None, None], T(job.WS)
        self.R1, self.R2 = T(job.R12[:, 0])[:, None], T(job.R12[:, 1])[:, None]
        self.fV = torch.tensor(job.formV).reshape(B, 1, 1); self.anyV = bool(job.formV.any())
        self.tGc = T(job.Gc)[:, None]; self.shunt = bool(job.gc.any())
        self.aF, self.aP, self.aI, self.aV = (T(v) for v in (job.aF, job.aP, job.aI, job.aV))
        self.qin = np.zeros(B); self.flux = job.wall == "flux"
        self.last = np.full(B, np.nan); self.umean = np.zeros(B); self.sq = self.sh = 0.0; self.hmin = np.full(B, 9.0)
        assert self.mir or not self.flux

    # ---------------------------------------------------------------- profiles at one time level
    def at(self, lev, c1, c2):
        s = torch.tensor(lev, dtype=G.DT)                                              # (B, 3)
        hs = 1.0 + (s[:, 0:1] * self.tW[0] + s[:, 1:2] * self.tW[1] + s[:, 2:3] * self.tW[2])[:, None]
        K = self.tK0 * G.kfac(hs, self.tg0); m = self._mass(hs)
        return self.swing(hs, K, m, c1, c2)

    def swing(self, hs, K, m, c1, c2):
        w = c1 * self.R1 + c2 * self.R2
        if self.anyV:
            w = torch.where(self.fV, w / (m * K), w)
        return hs, K, hs + w, m

    def walls(self, h, q, P):
        N = self.N
        for e, g_, i in ((N + 1, N + 2, N),) + (((1, 0, 2),) if self.mir else ()):
            q[..., e] = 0.0
            h[..., g_] = h[..., i]; q[..., g_] = -q[..., i]; P[..., g_] = P[..., i]
        if not self.mir:
            for f in (h, q, P):
                f[..., 0] = 2 * f[..., 1] - f[..., 2]

    # ---------------------------------------------------------------- one step
    def mstep(self, h, q, Pi, S0, S1, fwd, f):
        """f = None or (force, stress rate, current, voltage of the series contact)"""
        lam, dt, tau = self.lam, self.dt, self.tau
        hs, K, href, m = S0
        hs1, K1, href1, m1 = S1
        phi = m * K * (h - href)
        f2 = q * q / h - Pi
        hst, qst = h.clone(), q.clone()
        a, b_ = (slice(0, -1), slice(1, None)) if fwd else (slice(1, None), slice(0, -1))
        sgn = 1.0 if fwd else -1.0
        hst[..., a] = h[..., a] - sgn * lam * (q[..., b_] - q[..., a])
        qst[..., a] = (q[..., a] - sgn * lam * (f2[..., b_] - f2[..., a]) - sgn * lam * (h[..., a] / m[..., a]) * (phi[..., b_] - phi[..., a]) - dt * q[..., a] / tau)
        uu = q / h
        Pis = Pi.clone()
        Pis[..., a] = Pi[..., a] + dt / self.tau_ee * (self.nu0 * h[..., a] * sgn * (uu[..., b_] - uu[..., a]) / self.dx - Pi[..., a])
        if self.shunt:
            hst = hst - dt * self.tGc * phi
        if f is not None:
            hst = hst + dt * f[2]; qst = qst + dt * f[0]; Pis = Pis + dt * f[1]
        if not self.mir:
            l1, rt, rn, re, rx = self.r_lam, self.r_tau, self.r_nu0, self.r_tee, self.r_dx
            clamp1 = href1[..., 1] + (f[3] / (m1[..., 1] * K1[..., 1]) if f is not None else 0.0)
            f1 = f[0][..., 1] if f is not None else 0.0
            h1, q1, P1 = h[..., 1], q[..., 1], Pi[..., 1]
            hp = h1 - l1 * (q[..., 2] - q1)
            qp = (q1 - l1 * (f2[..., 2] - f2[..., 1]) - l1 * (h1 / m[..., 1]) * (phi[..., 2] - phi[..., 1]) - dt * q1 / rt) + dt * f1
            Pp = P1 + dt / re * (rn * h1 * (uu[..., 2] - uu[..., 1]) / rx - P1)
            hst[..., 1], qst[..., 1], Pis[..., 1] = self.close(hp, qp, Pp, clamp1, K1[..., 1], m1[..., 1], hs1[..., 1])
        self.walls(hst, qst, Pis)
        phis = m1 * K1 * (hst - href1)
        f2s = qst * qst / hst - Pis
        hn, qn = hst.clone(), qst.clone()
        hn[..., b_] = 0.5 * (h[..., b_] + hst[..., b_] - sgn * lam * (qst[..., b_] - qst[..., a]))
        qn[..., b_] = 0.5 * (q[..., b_] + qst[..., b_] - sgn * lam * (f2s[..., b_] - f2s[..., a]) - sgn * lam * (hst[..., b_] / m1[..., b_]) * (phis[..., b_] - phis[..., a])
                             - dt * qst[..., b_] / tau)
        us = qst / hst
        Pin = Pis.clone()
        Pin[..., b_] = 0.5 * (Pi[..., b_] + Pis[..., b_] + dt / self.tau_ee * (self.nu0 * hst[..., b_] * sgn * (us[..., b_] - us[..., a]) / self.dx - Pis[..., b_]))
        if self.shunt:
            hn = hn - 0.5 * dt * self.tGc * phis
        if f is not None:
            hn = hn + 0.5 * dt * f[2]; qn = qn + 0.5 * dt * f[0]; Pin = Pin + 0.5 * dt * f[1]
        if not self.mir:
            g1, w1, V1 = hst[..., 1], qst[..., 1], Pis[..., 1]
            hp = 0.5 * (h1 + g1 - l1 * (qst[..., 2] - w1))
            qp = 0.5 * (q1 + w1 - l1 * (f2s[..., 2] - f2s[..., 1]) - l1 * (g1 / m1[..., 1]) * (phis[..., 2] - phis[..., 1]) - dt * w1 / rt) + 0.5 * dt * f1
            Pp = 0.5 * (P1 + V1 + dt / re * (rn * g1 * (us[..., 2] - us[..., 1]) / rx - V1))
            hn[..., 1], qn[..., 1], Pin[..., 1] = self.close(hp, qp, Pp, clamp1, K1[..., 1], m1[..., 1], hs1[..., 1])
        if self.flux:                                                                  # flux between the last two nodes in this step: (q of node j + 1 at one stage + q of node j at the other)/2
            N = self.N
            fr = (qst if fwd else q)[..., N]; fl = (q if fwd else qst)[..., 2]
            hn[..., N + 1] = h[..., N + 1] + lam[..., 0] * fr
            hn[..., 1] = h[..., 1] - lam[..., 0] * fl
        self.walls(hn, qn, Pin)
        if self.shunt:                                                                 # charge that enters through the side contact in this step, in units of n0 LU per unit width
            s = -0.5 * dt * self.tGc * (phi + phis)
            if f is not None:
                s = s + dt * f[2]
            self.qin += (s[:, 0, 2:-2].sum(-1) * self.dx[:, 0, 0]).numpy()
        return hn, qn, Pin

    # ---------------------------------------------------------------- the run
    def go(self, nsteps=None, reader=None, keep=False, hook=None, chunk=800):
        """nsteps steps from the state it has; reader (cellmodel.Reader on (y right, y left, h centre)) gets the records; keep: all records in self.rec"""
        J, N = self.job, self.N
        nsteps = J.nsteps if nsteps is None else nsteps
        if self.n == 0:
            hs, K, href, m = self.at(J.levels(0), *[v[0] for v in J.tables(0, 1)[:2]])
            self.h, self.q, self.Pi = hs.expand(self.B, 1, self.M).clone(), torch.zeros((self.B, 1, self.M), dtype=G.DT), torch.zeros((self.B, 1, self.M), dtype=G.DT)
        self.rec = []; f = None; done = 0; t0 = time.time(); prof = {}
        ns = np.arange(1, N + 2)
        while done < nsteps:
            nt = min(chunk, nsteps - done); n0 = self.n
            c1, c2, k, w = J.tables(n0, nt + 1)
            lev = J.LV[:, k] + w[None, :, None] * (J.LV[:, np.minimum(k + 1, J.nslots - 1)] - J.LV[:, k])
            def at(i):
                key = (k[i], w[i]) if 0 < w[i] < 1 else (k[i] + (w[i] >= 1), 0.0)         # K and m are computed again only when a level moves
                if prof.get("key") != key:
                    prof.update(key=key, v=self.at(lev[:, i], 0.0, 0.0))
                hs, K, _, m = prof["v"]
                return self.swing(hs, K, m, float(c1[i]), float(c2[i]))
            rec = np.zeros(((nt + J.dec - 1) // J.dec, self.B, 3)); um = torch.zeros(self.B, dtype=G.DT)
            S0 = at(0)
            for i in range(nt):
                n = n0 + i
                h, q = self.h, self.q
                if J.has_noise and (n % J.hold == 0 or f is None):
                    z = torch.tensor(M_.draw(J.seed, n // J.hold, N + 1), dtype=G.DT)
                    r = torch.sqrt(h[:, 0] / S0[3][:, 0])
                    F = torch.zeros((self.B, 3, self.M), dtype=G.DT); F[:, :, 1:-1] = z[:, :, :3].transpose(1, 2)
                    f = (F[:, 0:1] * (self.aF * r)[:, None], F[:, 1:2] * (self.aP * r)[:, None], F[:, 2:3] * self.aI[:, None], (z[:, 0, 3] * self.aV)[:, None])
                self.sq, self.sh = self.sq + q[:, 0, 1:N + 2], self.sh + h[:, 0, 1:N + 2]          # mean speed over nmean steps at every node
                if (n + 1) % J.nmean == 0:
                    self.umean = np.fmax(self.umean, (self.sq / self.sh).abs().numpy().max(1)); self.sq = self.sh = 0.0
                if i % J.dec == 0:
                    rec[i // J.dec, :, 0] = (h - S0[2])[:, 0, N + 1].numpy(); rec[i // J.dec, :, 1] = (h - S0[2])[:, 0, 1].numpy(); rec[i // J.dec, :, 2] = h[:, 0, self.nn].numpy()
                S1 = at(i + 1)
                self.h, self.q, self.Pi = self.mstep(h, q, self.Pi, S0, S1, n % 2 == 0, f)
                hr = self.h[:, 0, 1:N + 2]
                um = torch.maximum(um, torch.nan_to_num((self.q[:, 0, 1:N + 2] / hr).abs().amax(-1), nan=1e9, posinf=1e9))
                low = torch.nan_to_num(hr.amin(-1), nan=-1.0).numpy(); self.hmin = np.minimum(self.hmin, low)
                bad = ~(low > 1e-6) | ~np.isfinite(self.q[:, 0].numpy()).all(-1)
                new = bad & ~self.dead
                if new.any():
                    self.dead |= new; self.dead_t[new] = (n + 1) * self.dt
                self.n += 1
                S0 = S1
                if hook is not None:
                    hook(self)
            self.umax = torch.maximum(self.umax, um[:, None])
            tt = (n0 + np.arange(0, nt, J.dec)) * self.dt
            if reader is not None:
                reader.add(tt, rec)
            if keep:
                self.rec.append((tt, rec))
            done += nt
        self.seconds = time.time() - t0
        return self

    def charge(self):
        """total charge less the rest charge of density 1, by the trapezoid rule"""
        h = self.h[:, 0].numpy(); N = self.N
        return (h[:, 2:N + 1].sum(-1) + 0.5 * (h[:, 1] + h[:, N + 1])) * float(self.dx[0, 0, 0])

    def series_kept(self):
        return np.concatenate([a for a, _ in self.rec]), np.concatenate([b for _, b in self.rec])


def output(geo, Zr, Zl):
    """the arm's output phasor from its two ends: quarter cell y(L); mirrored arm [y(+L) - y(-L)]/2"""
    return (Zr - Zl) / 2 if geo.mirror else Zr


def run(job, keep=False, nsteps=None):
    """processor run of a job; returns dict: Zr, Zl, Zc (row, read end, slot), Z (output), umax, umean, hmin, dead, dead_t, seconds"""
    s = MSim(job); R = M_.Reader(M_.slot_reads(job.nslots), shape=(job.B, 3))
    s.go(nsteps, reader=R, keep=keep)
    Z = np.moveaxis(R.Z().reshape(len(M_.TR5), job.nslots, job.B, 3), 2, 0)
    return dict(Zr=Z[..., 0], Zl=Z[..., 1], Zc=Z[..., 2], Z=output(job.geo, Z[..., 0], Z[..., 1]), umax=s.umax_np()[:, 0], umean=s.umean, hmin=s.hmin, dead=s.dead.copy(), dead_t=s.dead_t.copy(), seconds=s.seconds, sim=s)
