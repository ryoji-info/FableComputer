# -*- coding: utf-8 -*-
"""Second sitting: msim.py (processor) with the read of the plan's added part A and with random numbers that may belong to the nodes of a coarser grid (cell2.py).
The step (MSim.mstep) is that of the first sitting, unchanged.  Only the records and the way the random numbers are put on the nodes are new.
Records: V right, V left, y right, y left, h at the centre, every `dec` steps, at the start of the step; V = m K (h - h_ref) - (m/h_s) P with the rest state's m, K, h_s."""
import time

import numpy as np

import cell2 as M2
import cellmodel as M_
from msim import C, G, MSim, torch


class MSim2(MSim):
    def go(self, nsteps=None, reader=None, keep=False, hook=None, chunk=800):
        """as MSim.go, with five records"""
        J, N = self.job, self.N
        nsteps = J.nsteps if nsteps is None else nsteps
        if self.n == 0:
            hs, K, href, m = self.at(J.levels(0), *[v[0] for v in J.tables(0, 1)[:2]])
            self.h, self.q, self.Pi = hs.expand(self.B, 1, self.M).clone(), torch.zeros((self.B, 1, self.M), dtype=G.DT), torch.zeros((self.B, 1, self.M), dtype=G.DT)
        self.rec = []; f = None; done = 0; t0 = time.time(); prof = {}
        lo, up, w1 = J.noise_weights(); w1 = torch.tensor(w1)[None, :, None]; own = np.arange(0, N + 1, J.nint) + 1
        aF, aP, aI = (a[:, own] for a in (self.aF, self.aP, self.aI))
        while done < nsteps:
            nt = min(chunk, nsteps - done); n0 = self.n
            c1, c2, k, w = J.tables(n0, nt + 1)
            lev = J.LV[:, k] + w[None, :, None] * (J.LV[:, np.minimum(k + 1, J.nslots - 1)] - J.LV[:, k])

            def at(i):
                key = (k[i], w[i]) if 0 < w[i] < 1 else (k[i] + (w[i] >= 1), 0.0)
                if prof.get("key") != key:
                    prof.update(key=key, v=self.at(lev[:, i], 0.0, 0.0))
                hs, K, _, m = prof["v"]
                return self.swing(hs, K, m, float(c1[i]), float(c2[i]))
            rec = np.zeros(((nt + J.dec - 1) // J.dec, self.B, 5)); um = torch.zeros(self.B, dtype=G.DT)
            S0 = at(0)
            for i in range(nt):
                n = n0 + i
                h, q = self.h, self.q
                if J.has_noise and (n % J.hold == 0 or f is None):
                    z = torch.tensor(M_.draw(J.seed, n // J.hold, len(own)), dtype=G.DT)                     # (row, owner node, 4)
                    s = torch.stack([z[:, :, 0] * aF, z[:, :, 1] * aP, z[:, :, 2] * aI], 2)
                    s = (1 - w1) * s[:, lo] + w1 * s[:, up]
                    r = torch.sqrt(h[:, 0] / S0[3][:, 0])
                    F = torch.zeros((self.B, 3, self.M), dtype=G.DT); F[:, :, 1:-1] = s.transpose(1, 2)
                    f = (F[:, 0:1] * r[:, None], F[:, 1:2] * r[:, None], F[:, 2:3], (z[:, 0, 3] * self.aV)[:, None])
                self.sq, self.sh = self.sq + q[:, 0, 1:N + 2], self.sh + h[:, 0, 1:N + 2]
                if (n + 1) % J.nmean == 0:
                    self.umean = np.fmax(self.umean, (self.sq / self.sh).abs().numpy().max(1)); self.sq = self.sh = 0.0
                if i % J.dec == 0:
                    hs, K, href, m = S0; y = (h - href)[:, 0]; v = (m * K * (h - href) - m / hs * self.Pi)[:, 0]
                    for c, a in enumerate((v[:, N + 1], v[:, 1], y[:, N + 1], y[:, 1], h[:, 0, self.nn])):
                        rec[i // J.dec, :, c] = a.numpy()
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


def run(job, keep=False, nsteps=None):
    """processor run of a job (cell2.Job); the dict of cell2.finish with umax, umean, hmin, dead, dead_t, seconds, sim"""
    s = MSim2(job); R = M_.Reader(M_.slot_reads(job.nslots, job.Tset), shape=(job.B, 5))
    s.go(nsteps, reader=R, keep=keep)
    return dict(M2.finish(job, R), umax=s.umax_np()[:, 0], umean=s.umean, hmin=s.hmin, dead=s.dead.copy(), dead_t=s.dead_t.copy(), seconds=s.seconds, sim=s)
