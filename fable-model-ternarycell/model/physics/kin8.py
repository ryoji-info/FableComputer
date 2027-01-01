# -*- coding: utf-8 -*-
"""kin8.py (lane physics, Part VIII, 27 December 2026): Part VII's kinetic arm (copies of kin_ft.py and kin3.py in p7, not changed) in a faster form and with what the ternary cell needs.
Same equations, same grid, same splitting (flight, force, collisions, force, flight) as kin3.Arm3; only the arithmetic is arranged in another way (test: t_kin8.py):
  - the moments are one matrix product; the Fermi functions of electrons and holes share one exponential; arrays are changed in place.
New:
  - levels per row: "lam" may be a pair (inner level, outer level); 0 and 1 stay Part VII's bits 0 and 1;
  - a clock programme per row: env(t) -> size of the clock of every row at time t (any slots, signs, sizes); the carrier sin(2 pi f (t - 0.1)) runs on;
  - strips that are not held, with clocks of either sign (as in the cloud task's kin_gate.ArmG.vstrip);
  - thermal noise of the collisions (off by default):  fluctuation-dissipation form of the same collision terms.
      The occupation of a cell of phase space that holds M states fluctuates with f (1 - f) / M (f: the local drifting Fermi gas).  In a step every part of a fluctuation that a collision term damps at a rate r gets
      the noise that keeps this variance: 2 r x (its share of the variance) per unit of time; the random numbers are smoothed over 15 nm as in the two codes.  Rates: everything but density, energy and momentum: 1/t_ee + 1/tau + X ; momentum: 1/tau + X ; energy: 1/t_c (+ contact) ;
      density: only the contact's exchange g_c.  M = mw n0 dx W (sheet 686 nm wide).  At rest this is exact (test t_noise_rest.py); in a driven arm it uses the LOCAL temperature and drift of the electrons.
torch on the processor, one thread per process."""
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P7 = os.path.join(HERE, "p7")
sys.path.insert(0, P7)
import torch
import kin3
import kin_ft as kf

torch.set_grad_enabled(False)
EF, KB, ka = kin3.EF, kin3.KB, kin3.ka
Gas = kf.Gas
NOMS = kin3.NOMS
_lev = kin3.lev
kin3.lev = lambda lam: lam if isinstance(lam, tuple) else _lev(lam)            # explicit pairs (inner, outer) allowed
deg = kin3.deg
SLOT, T_ON, RISE, FALL0, FALL1 = 14.49, 0.1, 1.0, 10.60, 11.59                # as in the cloud task's kin_gate.py and Part VII


def smooth(s):
    s = min(max(s, 0.0), 1.0)
    return s * s * (3 - 2 * s)


def bursts(gate):
    """Part VII's burst in every slot of 14.49 ps, times gate[row, slot]"""
    gate = np.asarray(gate, float)

    def env(t):
        s = min(max(int(t // SLOT), 0), gate.shape[1] - 1)
        loc = t - s * SLOT
        return gate[:, s] * (smooth((loc - T_ON) / RISE) * (1 - smooth((loc - FALL0) / (FALL1 - FALL0))))
    return env


def stays_on(gate, slot, edge=1.0):
    """a clock that never closes: its size goes from gate[row, slot - 1] to gate[row, slot] within the first `edge` ps of a slot (first slot: from zero)"""
    gate = np.asarray(gate, float)

    def env(t):
        s = min(max(int((t - T_ON) // slot), 0), gate.shape[1] - 1)
        x = smooth((t - T_ON - s * slot) / edge)
        a = gate[:, s - 1] if s else np.zeros(gate.shape[0])
        return a + (gate[:, s] - a) * x
    return env


class Arm8(kin3.Arm3):
    def __init__(self, rows, scale=0.76, tau=0.85, noise=0.0, seed=0, dx=4.9, smooth_nm=15.0, mnoise="old", **kw):
        self.mnoise = mnoise
        kw = dict(dict(power=1.0, strip=[60.0 * scale, 10.0 * scale], dp=0.25, dt=0.005, tc=2.5), **kw)
        super().__init__(rows, scale=scale, tau=tau, dx=dx, **kw)
        n = self.npx
        w = torch.stack([torch.ones_like(self.pab), self.pxx, self.pab, self.vx], -1).reshape(-1, 4)
        self.wm = w
        B, N, h, m = self.B, self.N, n // 2, self.npy
        self.b1, self.b2, self.b3 = [torch.empty((B, N, n, m)) for _ in range(3)]
        self.amp = np.broadcast_to(np.asarray(noise, float), (B,)).copy()       # noise scale of every row (1: thermal, 0: none)
        self.noise = bool(np.any(self.amp))
        self.M = self.mw * 1e16 * self.dx * 1e-9 * self.W * 1e-9               # states that a cell of the momentum grid holds over one cell of length
        if self.noise:
            # random numbers smoothed over sigma = 15 nm along the arm (as in the two codes: a piece of a few nm holds only a handful of electrons), with the mirrors at the ends:
            # Gaussian bumps on the unfolded circle of 4 L, spacing about sigma, height so that long waves keep the full strength
            self.rng = torch.Generator().manual_seed(int(seed))
            C = 2 * N * self.dx
            nc = max(8, int(math.ceil(C / smooth_nm)))
            hc = C / nc
            xi, xm = (np.arange(2 * N) + 0.5) * self.dx, (np.arange(nc) + 0.5) * hc
            d = (xi[:, None] - xm[None] + C / 2) % C - C / 2
            K = np.exp(-d * d / (2 * smooth_nm ** 2)) / (math.sqrt(2 * math.pi) * smooth_nm) * math.sqrt(hc * self.dx)
            self.Ks = self.t(K)
            self.nc = nc
            self.eta = torch.empty((B, 2, nc, h * m))
            self.et2 = torch.empty((B, 2, N, n, m))

    # --- clock
    def carrier(self, t):
        return self.env(t) * math.sin(self.om * (t - T_ON))

    def vstrip(self, n, t):
        l, r = self.ends(n)
        pick = self.Gm @ (self.kc * 2 * self.u1 * self.A * self.carrier(t))
        return -self.gam * (self.Gm @ l) - pick, -self.gam * (self.Gm @ r) + pick

    # --- faster forms of kin_ft's steps
    def dens(self, f):
        s = (f.reshape(self.B, 2, self.N, -1).sum(-1)).double().numpy()
        return (s[:, 0] - s[:, 1]) * self.mw

    def moments(self, f):
        s = (f.reshape(self.B, 2, self.N, -1) @ self.wm.to(f.dtype)).double().numpy() * self.mw if hasattr(self, "wm") else None
        if s is None:
            return super().moments(f)
        return s[:, 0, :, 0] - s[:, 1, :, 0], s[:, 0, :, 1] + s[:, 1, :, 1], s[:, 0, :, 2] + s[:, 1, :, 2], s[:, 0, :, 3] - s[:, 1, :, 3]

    def push(self, f, dP):
        d = self.t(np.stack([dP, -dP], 1))[..., None, None]                    # [B, sp, x, 1, 1]
        return torch.fft.irfft(torch.fft.rfft(f, dim=3).mul_(torch.exp(self.kp[:, None] * d)), n=self.npx, dim=3)

    def fly(self, f, ph):
        h, N = self.npx // 2, self.N
        g = torch.cat([f[..., h:, :], torch.flip(f[..., :h, :], dims=(-2, -3))], dim=2).movedim(2, -1)
        g = torch.fft.irfft(torch.fft.rfft(g).mul_(ph), n=2 * N).movedim(-1, 2)
        return torch.cat([torch.flip(g[:, :, N:], dims=(-2, -3)), g[:, :, :N]], dim=3)

    def fermi(self, b, T, z, i0=0, i1=None):
        """electrons and holes of a gas drifting with b (T, z in its frame), as [B, x, px, py] each"""
        i1 = self.N if i1 is None else i1
        g = 1 / np.sqrt(1 - b * b)
        gT, gb = self.t(g / T)[..., None, None], self.t(g * b / T)[..., None, None]
        E = torch.mul(self.pab, gT, out=self.b1[:, i0:i1])
        if np.any(b):
            E.addcmul_(self.pxx, gb, value=-1.0)
        E.exp_()
        ez = np.exp(np.clip(z, -60, 60))
        fe = torch.mul(E, self.t(1 / ez)[..., None, None], out=self.b2[:, i0:i1]).add_(1.0).reciprocal_()
        fh = torch.mul(E, self.t(ez)[..., None, None], out=self.b3[:, i0:i1]).add_(1.0).reciprocal_()
        return fe, fh

    def collide(self, f, t, dt):
        """as kin_ft.Arm.collide; f is changed in place"""
        n, Pi, e, j = self.moments(f)
        e = e - self.eoff
        if self.iso:
            b, T, z = self.drift_iso(n, Pi)
            Ti, zi = np.full_like(n, self.th0), Gas.z_of_n(n, self.th0)
        else:
            b, T, z = self.drift(n, Pi, e)
            gf = 1 / self.tau + self.Xc
            ei = e - (e - Gas.en(n, self.th0)) / (self.tc * gf)
            zi, Ti = Gas.state(n, ei)
        ree = 1 / self.tee * np.ones_like(T)
        gf = 1 / self.tau + self.Xc
        lam = ree + gf
        ex = np.exp(-lam * dt)
        c = lambda a: self.t(a)[..., None, None]
        f.mul_(self.t(ex)[:, None, :, None, None])
        fi = None
        if self.noise and self.mnoise == "events" and not self.iso:
            fi = torch.stack(self.fermi(np.zeros_like(b), Ti, zi), 1)          # the resting distribution that the friction leads to (a copy)
        fe, fh = self.fermi(b, T, z)
        nz = None
        if self.noise:
            nz = self.kick(fe, fh, ree, gf, lam, dt, fi)
        k1 = c(ree / lam * (1 - ex))
        f[:, 0].addcmul_(fe, k1)
        f[:, 1].addcmul_(fh, k1)
        fe, fh = self.fermi(np.zeros_like(b), Ti, zi)
        k2 = c((gf - self.gc) / lam * (1 - ex))
        f[:, 0].addcmul_(fe, k2)
        f[:, 1].addcmul_(fh, k2)
        if self.gc.any():
            q = np.nonzero(self.gc.any(0))[0]
            i0, i1 = q[0], q[-1] + 1
            U = self.potential(n, t)[:, i0:i1]
            zl = (self.mu0 - U) / self.th0
            fe, fh = self.fermi(np.zeros_like(zl), np.full_like(zl, self.th0), zl, i0, i1)
            k3 = c((self.gc / lam * (1 - ex))[:, i0:i1])
            f[:, 0, i0:i1].addcmul_(fe, k3)
            f[:, 1, i0:i1].addcmul_(fh, k3)
        if nz is not None:
            f.add_(nz)
        return f, dict(n=n, Pi=Pi, e=e, j=j, b=b, T=T)

    def kick(self, fe, fh, ree, gf, lam, dt, fi=None):
        """noise of one step, [B, 2, x, px, py]"""
        B, N = self.B, self.N
        h, m = self.npx // 2, self.npy
        g = torch.matmul(self.Ks, self.eta.normal_(generator=self.rng)).reshape(B, 2, 2 * N, h, m)
        eta = self.et2
        eta[..., h:, :] = g[:, :, :N]
        eta[..., :h, :] = torch.flip(g[:, :, N:], dims=(-2, -3))
        c = torch.stack([fe * (1 - fe), fh * (1 - fh)], 1).mul_(1 / self.M)                      # variance of the occupation numbers
        xi = eta.mul_(torch.sqrt(c))
        ph = self.wm[:, :3].clone()                                            # 1, px, |p|
        X = (xi.reshape(B, 2, N, -1) @ ph).double().numpy()                     # [B, sp, x, 3]
        r = [X[:, 0, :, 0] - X[:, 1, :, 0], X[:, 0, :, 2] + X[:, 1, :, 2], X[:, 0, :, 1] + X[:, 1, :, 1]]          # n, energy, momentum of the raw noise
        if not hasattr(self, "w2"):
            a = self.wm[:, :3]
            self.w2 = torch.stack([torch.ones_like(a[:, 0]), a[:, 2], a[:, 1], a[:, 2] ** 2, a[:, 1] * a[:, 2], a[:, 1] ** 2], -1)
        g = (c.reshape(B, 2, N, -1) @ self.w2).double().numpy()
        s, d = g[:, 0] + g[:, 1], g[:, 0] - g[:, 1]                             # the function "density" is +1 for electrons, -1 for holes
        nn, ne, np_, ee, ep, pp = s[..., 0], d[..., 1], d[..., 2], s[..., 3], s[..., 4], s[..., 5]
        # Gram-Schmidt with the weight c:  u0 = phi_n ;  u1 = |p| - a1 u0 ;  u2 = px - a2 u0 - a3 u1
        a1 = ne / nn
        g1 = ee - a1 * ne
        a2, a3 = np_ / nn, (ep - a1 * np_) / g1
        g2 = pp - a2 * np_ - a3 * (ep - a1 * np_)
        x0, x1 = r[0] / nn, (r[1] - a1 * r[0]) / g1
        x2 = (r[2] - a2 * r[0] - a3 * (r[1] - a1 * r[0])) / g2                   # projections: xi_par = c (x0 u0 + x1 u1 + x2 u2)
        # a part that the collision step damps at the rate r keeps the share a = 1 - (r / lam)(1 - exp(-lam dt)) in one step, so its noise has the variance 1 - a^2
        w = (1 - np.exp(-lam * dt)) / lam
        st = lambda r: np.sqrt(np.maximum(1 - (1 - r * w) ** 2, 0.0))
        all_, mom, en, de = st(lam), st(gf), st(1 / self.tc + self.gc if not self.iso else lam), st(self.gc * np.ones_like(lam))
        y0, y1, y2 = (de - all_) * x0, (en - all_) * x1, (mom - all_) * x2
        # coefficients on phi_n (+1/-1), |p|, px
        cn, cp, cq = y0 - a1 * y1 - (a2 - a3 * a1) * y2, y1 - a3 * y2, y2
        if self.iso:                                                          # held temperature: kept are density and momentum; the energy belongs to the rest
            g2 = pp - a2 * np_
            y2 = (mom - all_) * (r[2] - a2 * r[0]) / g2
            cn, cp, cq = y0 - a2 * y2, np.zeros_like(y0), y2
        elif self.mnoise == "events":
            f0 = torch.stack([fe, fh], 1)
            ev = ((f0 + fi - 2 * f0 * fi).reshape(B, 2, N, -1) @ self.w2[:, 5:6]).double().numpy()[:, :, :, 0].sum(1) / self.M      # sum of px^2 over the events, out and in
            g2 = pp - a2 * np_
            k = np.sqrt(np.maximum(ev / (2 * g2), 0.0))
            v1 = (r[2] - a2 * r[0]) / g2
            b3 = (ep - a2 * ne) / g2
            g3 = ee - a1 * ne - b3 * (ep - a2 * ne)
            v2 = (r[1] - a1 * r[0] - b3 * (r[2] - a2 * r[0])) / g3
            y1, y2 = (mom * k - all_) * v1, (en - all_) * v2
            cn, cp, cq = y0 - a2 * y1 - (a1 - b3 * a2) * y2, y2, y1 - b3 * y2
            self.kmean = (k * 1.0).mean(1)
        t4 = lambda a: self.t(a)[..., None, None]
        base = self.pab * t4(cp) + self.pxx * t4(cq)
        xi.mul_(self.t(all_)[:, None, :, None, None])
        xi[:, 0].addcmul_(c[:, 0], base + t4(cn))
        xi[:, 1].addcmul_(c[:, 1], base - t4(cn))
        return xi.mul_(self.t(self.amp)[:, None, None, None, None])

    # --- run
    def go(self, env, T_end, reads=(), f=1.0, check=20, log=None, trace=True, start=0):
        """env: clock programme; reads: list of times at which a read period (one period of the carrier) ENDS.  Returns phasors [row, read] of the strip read S, the wall read Y, the strips' voltage Vs (V), even parts S0 (0 THz), S2 (2 THz), T, power"""
        self.env, self.om = env, 2 * math.pi * f
        dt, N, B = self.dt, self.N, self.B
        spp = int(round(1 / f / dt))
        ends = [int(round(v / dt)) for v in reads]
        nr = len(ends)
        Z = lambda: np.zeros((B, nr), complex)
        Y, S, Vs, S2 = Z(), Z(), Z(), Z()
        S0, Te, Tm, Pw = [np.zeros((B, nr)) for _ in range(4)]
        um, nmin, nmax = np.zeros(B), np.full(B, 9.0), np.zeros(B)
        tt, tT, td = [], [], []
        Pav = np.zeros(B)
        tic = time.time()
        ns = int(round(T_end / dt))
        fl = self.fly(self.f, self.ph2) if start == 0 else self.f
        for s in range(start, ns):
            t = s * dt
            tm = t + dt / 2
            n = self.dens(fl)
            fl = self.push(fl, self.force(n, tm) * dt / 2)
            fl, q = self.collide(fl, tm, dt)
            n2 = self.dens(fl)
            fl = self.push(fl, self.force(n2, tm) * dt / 2)
            fl = self.fly(fl, self.ph1)
            a1, a2 = self.carrier(tm + dt / 2), self.carrier(tm - dt / 2)
            pw = (n * self.uclk * (self.A * (a1 - a2) / dt)[:, None]).sum(1) * self.dx
            Pav += pw / (ns - start)
            Tmean = None
            for k, e in enumerate(ends):
                if e - spp <= s < e:
                    e1 = np.exp(1j * self.om * (tm - T_ON))
                    l_, r_ = self.ends(n)
                    S[:, k] += -2j * (r_ - l_) / 2 * e1 / spp
                    S0[:, k] += (r_ + l_) / 2 / spp
                    S2[:, k] += (r_ + l_) / 2 * 2 * e1 * e1 / spp
                    rf = self.ref(tm) if not self.noise else None                 # (the wall read is left out in runs with noise)
                    if rf is not None:
                        Y[:, k] += -2j * (((n[:, -1] - rf[1]) - (n[:, 0] - rf[0])) / 2) * e1 / spp
                    if self.fl:
                        vl, vr = self.vstrip(n, tm)
                        Vs[:, k] += -2j * (vr - vl) / 2 * e1 / spp * EF
                    Tmean = (q["T"] * q["n"]).sum(1) / q["n"].sum(1) * EF / KB
                    Te[:, k] += Tmean / spp
                    Tm[:, k] = np.maximum(Tm[:, k], q["T"].max(1) * EF / KB)
                    Pw[:, k] += pw / spp
            if s % check == 0:
                u = np.abs(q["j"] / q["n"]).max(1)
                um, nmin, nmax = np.maximum(um, u), np.minimum(nmin, n.min(1)), np.maximum(nmax, n.max(1))
                if not np.all(np.isfinite(u)):
                    raise RuntimeError("run failed at t = %.2f ps" % t)
                if trace:
                    l_, r_ = self.ends(n)
                    tt.append(tm); tT.append((q["T"] * q["n"]).sum(1) / q["n"].sum(1) * EF / KB); td.append((r_ - l_) / 2)
            if log and s % 1000 == 0:
                print("      step %d of %d, %.0f s" % (s, ns, time.time() - tic), flush=True)
        self.f = fl
        c = EF * ka.E * 1e16 * 1e-9 * 1e12 * self.W * 1e-9                        # to W
        return dict(S=S, Y=Y, Vs=Vs, S0=S0, S2=S2, T=Te, Tmax=Tm, P=Pw * c, Pmean=Pav * c, u=um, nmin=nmin, nmax=nmax, tt=np.array(tt), tT=np.array(tT).T, td=np.array(td).T, seconds=time.time() - tic, steps=ns - start)


def cx(a):
    a = np.asarray(a)
    return [cx(v) for v in a] if a.ndim > 1 else [[float(v.real), float(v.imag)] for v in a]
