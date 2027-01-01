# COPY of part7\model3\physics\kin_ft.py (Part VII's kinetic program), made 2026-12-27 for lane pump; nothing changed except this line.
# -*- coding: utf-8 -*-
"""Nonlinear kinetic run of whole mirrored arms at a finite temperature, with the electrons' own heating.  Own program, 24 December 2026 (new; round 1 had zero temperature for the strong clock and linear answers for the heat).

What is solved.  Graphene's conduction electrons f_c(x, p, t) and holes f_h(x, k, t) (hole momentum k = - momentum of the missing electron), all with the speed v_F along their momentum:
     df/dt + v p_x/|p| df/dx + s F df/dp_x = C ,     F = - v dU/dx ,   s = +1 electrons, -1 holes
     U(x,t) = (G/2)(n - n_pl) + u_clock(x) a(t) ,    n = electrons - holes        (energies in E_F, momenta in p_F, densities in units of the rest density 1e12 per cm^2; G = C_q/C of the gate stack at density 1, 0 K)
     C = (f_eq - f)/t_ee                             collisions among the electrons: a drifting Fermi-Dirac gas with the density, the momentum and the ENERGY of f
       + (1/tau + X)(f_iso - f)                      friction and, under the side contact, the extra loss of momentum X (strip calculation); f_iso: gas at rest with the density of f; its energy is lower than that of f
                                                     by as much as the cooling to the lattice asks for:  de/dt = - [e - e(n, T0)]/t_c
       + g_c (f_lead - f_iso)                        side contact: exchange with a lead at rest, at its own temperature and electrochemical potential (carries charge and heat, Wiedemann and Franz included)
     Friction time, collision time: the same for electrons of every energy.  Option teeT: t_ee = 0.083 ps (T0/T_e)^2.
Ends: mirrors.  Clock on the two halves of the top gate in antiphase (form V).  Read: y = [y(+L) - y(-L)]/2, y = n - n(asked for by the gates).

Numerics.  Strang splitting: flight (x), force (p_x), collisions; both shifts are exact on the grid (Fourier series; the mirrors by unfolding x to a circle of twice the length, momentum +p_x going right, -p_x coming back).
Momentum grid: p_x, p_y > 0 at half-integer multiples of dp (never zero).  torch, processor."""
import math
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka

torch.set_grad_enabled(False)
V = ka.VF
EF = ka.HBAR * 1e6 * math.sqrt(math.pi * 1e16) / ka.E                        # eV
KB = ka.KB / ka.E                                                           # eV/K


class Gas:
    """tables of the ideal gas: density and energy density at mu/T = z in units of T^2 and T^3 (E_F = 1: n = mu^2, e = 2/3 mu^3 at T = 0)"""
    z = np.concatenate([np.linspace(0, 40, 8001), np.linspace(40.05, 200, 3200)])
    x, w = np.polynomial.legendre.leggauss(400)

    @classmethod
    def build(cls):
        # integrals 0..inf of x^m FD(x - z) by splitting at z: use the exact relation for the difference, numerically on [0, 60]
        X = 30 * (cls.x + 1)
        W = 30 * cls.w
        fd = lambda a: 1 / (np.exp(np.clip(a, -700, 700)) + 1)
        n = np.empty(len(cls.z))
        e = np.empty(len(cls.z))
        for i, z in enumerate(cls.z):
            # int_0^inf x^m FD(x - z) = z^(m+1)/(m+1) + int_0^inf [(z + y)^m FD(y) - (z - y)^m FD(y) th(y < z)] dy ;  for z < y the second term belongs to nothing
            y = X
            f = fd(y)
            a1 = z * z / 2 + (W * f * (z + y)).sum()
            a2 = z ** 3 / 3 + (W * f * (z + y) ** 2).sum()
            # subtract int_0^z (z - y)^m FD(y) dy
            ys, ws = z / 2 * (cls.x + 1), z / 2 * cls.w
            if z > 0:
                zc = min(z, 60.0)
                ys, ws = zc / 2 * (cls.x + 1), zc / 2 * cls.w
                a1 -= (ws * fd(ys) * (z - ys)).sum()
                a2 -= (ws * fd(ys) * (z - ys) ** 2).sum()
            # holes: int x^m FD(x + z)
            fh = fd(y + z)
            n[i] = 2 * (a1 - (W * fh * y).sum())
            e[i] = 2 * (a2 + (W * fh * y * y).sum())
        cls.n, cls.e = n, e
        cls.rho = n / e ** (2 / 3)
        return cls

    @classmethod
    def z_of_n(cls, n, T):
        return np.interp(n / T ** 2, cls.n, cls.z)

    @classmethod
    def mu(cls, n, T):
        return T * cls.z_of_n(n, T)

    @classmethod
    def en(cls, n, T):
        return T ** 3 * np.interp(n / T ** 2, cls.n, cls.e)

    @classmethod
    def state(cls, n, e):
        """(z, T) of a gas at rest with density n and energy density e"""
        r = np.clip(n / e ** (2 / 3), 0, cls.rho[-1])
        z = np.interp(r, cls.rho, cls.z)
        T = np.sqrt(np.maximum(n, 1e-9) / np.interp(z, cls.z, cls.n))
        return z, T


Gas.build()


class Arm:
    def __init__(self, rows, lengths, scale=1.0, lc=0.0, rc=150.0, W=686.0, T=353.0, tau=0.85, tee=ka.TEE, tc=2.5, teeT=False, dx=4.0, dp=0.2, P=6.0, dt=0.005, edge=10.0, dtype=torch.float32, iso=False, kc=0.2):
        """rows: list of dict(si, so, A, X[, tau, tc]).  iso=True: the electrons are held at T (perfect cooling)"""
        a, g, o = [v * scale for v in lengths]
        L = a + g + o
        N = int(round(2 * L / dx / 2)) * 2
        self.N, self.L, self.dt, self.iso = N, L, dt, iso
        self.dx = dx = 2 * L / N
        self.x = x = (np.arange(N) + 0.5) * dx - L
        self.B = B = len(rows)
        self.th0 = KB * T / EF
        we = edge / 2 / math.atanh(0.8)
        r = np.abs(x)
        in_s, in_o = 0.5 * (1 - np.tanh((r - a) / we)), 0.5 * (1 + np.tanh((r - a - g) / we))
        self.G = ka.G_G + (ka.G_S - ka.G_G) * (in_s + in_o)
        k1 = ka.F_of(1.0, T)
        self.u1 = (1 + ka.G_S * k1) / (2 * k1)                              # potential energy (E_F) of a clock of size 1
        self.topf = 4 / 3 - (in_s + in_o) / 3
        self.uclk = -self.u1 * self.topf * np.tanh(x / we)
        self.neq = np.array([1 + q["si"] * in_s + q["so"] * in_o for q in rows])
        self.A = np.array([q["A"] for q in rows], float)
        self.mu0 = float(Gas.mu(1.0, self.th0))
        self.npl = self.neq - 2 / self.G * (self.mu0 - Gas.mu(self.neq, self.th0))
        self.U0 = self.mu0 - Gas.mu(self.neq, self.th0)                      # potential energy of the rest state
        k = 2 * math.pi * np.fft.rfftfreq(2 * N, d=dx)
        self.filt = np.exp(-(k / kc) ** 2)                                   # own field and clock without the shortest waves (stability; stands for the finite distance of the plates)
        self.F0 = -V * self.slope(self.U0, False)
        self.tau = np.array([q.get("tau", tau) for q in rows], float)[:, None]
        self.tc = np.array([q.get("tc", tc) for q in rows], float)[:, None]
        self.tee, self.teeT = tee, teeT
        w = np.clip((lc * scale / 2 - r) / dx + 0.5, 0, 1)
        D1 = 2 * math.sqrt(math.pi * 1e16) / (math.pi * ka.HBAR * 1e6)
        g1 = 2 / (rc * 1e-6 * W * 1e-9 * ka.E ** 2 * D1) * 1e-12 if lc > 0 else 0.0
        F = np.array([[ka.F_of(round(float(1 + q["si"]), 9), T)] for q in rows])
        self.gc = w * g1 / (np.sqrt(self.neq) * F)
        self.Xc = w[None] * np.array([[q.get("X", 0.0)] for q in rows])
        # momentum grid
        self.dtype = dtype
        npx = int(round(2 * P / dp / 2)) * 2
        npy = npx // 2
        self.npx, self.npy, self.dp = npx, npy, dp
        px = (np.arange(npx) + 0.5 - npx / 2) * dp
        py = (np.arange(npy) + 0.5) * dp
        PX, PY = np.meshgrid(px, py, indexing="ij")
        self.t = lambda v: torch.tensor(np.ascontiguousarray(v), dtype=dtype)
        self.pab = self.t(np.hypot(PX, PY))                                   # [px, py]
        self.pxx = self.t(PX)
        self.vx = self.t(PX / np.hypot(PX, PY))
        self.mw = 2 * dp * dp / math.pi
        # flight: phases for the unfolded circle, right movers px > 0
        kx = 2 * math.pi * np.fft.rfftfreq(2 * N, d=dx)
        vh = (PX / np.hypot(PX, PY))[npx // 2:, :]
        cd = torch.complex64 if dtype == torch.float32 else torch.complex128
        ph = lambda t: torch.tensor(np.exp(-1j * kx[None, None, :] * vh[:, :, None] * V * t), dtype=cd)
        self.ph1, self.ph2 = ph(dt), ph(dt / 2)
        self.kp = torch.tensor(-1j * 2 * math.pi * np.fft.rfftfreq(npx, d=dp), dtype=cd)
        self.cd = cd
        z = Gas.z_of_n(self.neq, self.th0)
        self.f = self.fd(np.zeros_like(z), np.full_like(z, self.th0), z)     # [B, species, x, px, py]
        # quadrature offset of the energy (cone at p = 0): discrete minus exact for the rest state
        n, Pi, e, j = self.moments(self.f)
        self.eoff = float((e - Gas.en(self.neq, self.th0)).mean())
        self.noff = float(np.abs(n - self.neq).max())
        self.time = 0.0
        self.lead = None

    def fd(self, b, T, z):
        """Fermi-Dirac gas that drifts with b v_F: electrons and holes; T, z = mu/T in the frame of the gas"""
        g = 1 / np.sqrt(1 - b * b)
        gT, gb, zz = self.t(g / T)[..., None, None], self.t(g * b / T)[..., None, None], self.t(z)[..., None, None]
        a = gT * self.pab - gb * self.pxx
        return torch.stack([torch.sigmoid(zz - a), torch.sigmoid(-zz - a)], 1)

    def moments(self, f):
        s, d = f[:, 0] + f[:, 1], f[:, 0] - f[:, 1]
        n = d.sum((-1, -2)).double().numpy() * self.mw
        Pi = (s * self.pxx).sum((-1, -2)).double().numpy() * self.mw
        e = (s * self.pab).sum((-1, -2)).double().numpy() * self.mw
        j = (d * self.vx).sum((-1, -2)).double().numpy() * self.mw
        return n, Pi, e, j

    def fly(self, f, ph):
        h = self.npx // 2
        r = f[..., h:, :]                                                    # px > 0
        l = torch.flip(f[..., :h, :], dims=(-2, -3))                          # mirror partner -px, x reversed
        g = torch.cat([r, l], dim=2).movedim(2, -1)                           # [B, sp, px, py, s]
        g = torch.fft.irfft(torch.fft.rfft(g) * ph, n=2 * self.N).movedim(-1, 2)
        return torch.cat([torch.flip(g[:, :, self.N:], dims=(-2, -3)), g[:, :, :self.N]], dim=3)

    def push(self, f, dP):
        """shift of the electrons by dP(x), of the holes by - dP(x)"""
        d = self.t(np.stack([dP, -dP], 1))[..., None, None]                   # [B, sp, x, 1, 1]
        g = f.movedim(3, -1)                                                  # [B, sp, x, py, px]
        g = torch.fft.irfft(torch.fft.rfft(g) * torch.exp(self.kp * d), n=self.npx)
        return g.movedim(-1, 3)

    def drift(self, n, Pi, e):
        """b, T, z of the drifting gas with density n, momentum Pi, energy e"""
        r = np.clip(Pi / e, -0.98, 0.98)
        b = np.where(np.abs(r) > 1e-9, (1.5 - np.sqrt(2.25 - 2 * r * r)) / np.where(np.abs(r) > 1e-9, r, 1.0), 0.0)
        g2 = 1 / (1 - b * b)
        e0 = e / (g2 * (1 + b * b / 2))
        n0 = n / np.sqrt(g2)
        z, T = Gas.state(n0, e0)
        return b, T, z

    def drift_iso(self, n, Pi):
        """the same with the temperature held at T0"""
        b = np.zeros_like(n)
        for _ in range(12):
            g2 = 1 / (1 - b * b)
            b = np.clip(Pi / (1.5 * g2 * Gas.en(n / np.sqrt(g2), self.th0)), -0.95, 0.95) * 0.7 + 0.3 * b
        T = np.full_like(n, self.th0)
        return b, T, Gas.z_of_n(n * np.sqrt(1 - b * b), self.th0)

    def carrier(self, t):
        s = min(max((t - self.T_on) / self.rise, 0.0), 1.0)
        return s * s * (3 - 2 * s) * math.sin(self.om * (t - self.T_on)) if t < self.T_off else 0.0

    def potential(self, n, t):
        return self.G / 2 * (n - self.npl) + self.uclk * (self.A * self.carrier(t))[:, None]

    def force(self, n, t):
        return self.F0 - V * self.slope(self.potential(n, t) - self.U0, True)

    def slope(self, u, filt):
        """dU/dx by the Fourier series of the mirrored function"""
        g = np.concatenate([u, u[:, ::-1]], 1)
        k = 2j * math.pi * np.fft.rfftfreq(2 * self.N, d=self.dx) * (self.filt if filt else 1.0)
        return np.fft.irfft(np.fft.rfft(g, axis=1) * k, n=2 * self.N, axis=1)[:, :self.N]

    def collide(self, f, t, dt):
        n, Pi, e, j = self.moments(f)
        e = e - self.eoff
        if self.iso:
            b, T, z = self.drift_iso(n, Pi)
            Ti, zi = np.full_like(n, self.th0), Gas.z_of_n(n, self.th0)
        else:
            b, T, z = self.drift(n, Pi, e)
            zr, Tr = Gas.state(n, e)
            gf = 1 / self.tau + self.Xc
            ei = e - (e - Gas.en(n, self.th0)) / (self.tc * gf)
            zi, Ti = Gas.state(n, ei)
        ree = 1 / self.tee * ((T / self.th0) ** 2 if self.teeT else np.ones_like(T))
        gf = 1 / self.tau + self.Xc
        lam = ree + gf
        w1, w2 = self.t(ree / lam)[:, None, :, None, None], self.t((gf - self.gc) / lam)[:, None, :, None, None]
        tgt = self.fd(b, T, z).mul_(w1).add_(self.fd(np.zeros_like(b), Ti, zi).mul_(w2))
        qc = None
        if self.gc.any():
            c = np.nonzero(self.gc.any(0))[0]
            i0, i1 = c[0], c[-1] + 1
            U = self.potential(n, t)[:, i0:i1]
            zl = (self.mu0 - U) / self.th0
            lead = self.fd(np.zeros_like(zl), np.full_like(zl, self.th0), zl)
            tgt[:, :, i0:i1].add_(lead.mul_(self.t(self.gc[:, i0:i1] / lam[:, i0:i1])[:, None, :, None, None]))
        ex = self.t(np.exp(-lam * dt))[:, None, :, None, None]
        out = tgt + (f - tgt) * ex
        return out, dict(n=n, Pi=Pi, e=e, j=j, b=b, T=T)

    def ref(self, t):
        """density that the gates ask for at the two ends (at T0)"""
        out = []
        ng = np.linspace(1e-4, 6, 6000)
        mg = Gas.mu(ng, self.th0)
        for i in (0, -1):
            h = mg + self.G[i] / 2 * ng
            rhs = self.mu0 + self.G[i] / 2 * self.npl[:, i] - self.uclk[i] * self.A * self.carrier(t)
            out.append(np.interp(rhs, h, ng))
        return np.array(out)

    def run(self, T_end=11.0, T_on=0.2, rise=1.0, T_off=1e9, f=1.0, log=None, check=20):
        """returns phasors per period of the carrier, temperature and power against time"""
        self.om, self.T_on, self.rise, self.T_off = 2 * math.pi * f, T_on, rise, T_off
        dt, N = self.dt, self.N
        ns = int(round(T_end / dt))
        spp = int(round(1 / f / dt))
        B = self.B
        nper = ns // spp
        s0 = ns - nper * spp                                                  # the periods end at T_end
        Y = np.zeros((B, nper), complex)
        H1, H2, H0 = [np.zeros((B, N), complex) for _ in range(3)]
        E2 = np.zeros((B, nper), complex)
        Te, Tm, Pw, bm, nmin, nmax, um = np.zeros((B, nper)), np.zeros((B, nper)), np.zeros((B, nper)), np.zeros(B), np.full(B, 9.0), np.zeros(B), np.zeros(B)
        tic = time.time()
        fl = self.fly(self.f, self.ph2)
        for s in range(ns):
            t = s * dt                                                        # state here: half a flight ahead of t = step s - 1 .. ; force at the middle of the step
            tm = t + dt / 2
            n = (fl[:, 0] - fl[:, 1]).sum((-1, -2)).double().numpy() * self.mw
            F = self.force(n, tm)
            fl = self.push(fl, F * dt / 2)
            fl, q = self.collide(fl, tm, dt)
            n2 = (fl[:, 0] - fl[:, 1]).sum((-1, -2)).double().numpy() * self.mw
            F2 = self.force(n2, tm)
            fl = self.push(fl, F2 * dt / 2)
            fl = self.fly(fl, self.ph1)
            k = (s - s0) // spp
            if s >= s0:
                r = self.ref(tm)
                y = ((n[:, -1] - r[1]) - (n[:, 0] - r[0])) / 2
                e1 = np.exp(1j * self.om * (tm - T_on))
                Y[:, k] += -2j * y * e1 / spp
                E2[:, k] += (n[:, 0] + n[:, -1]) / 2 * 2 * e1 * e1 / spp
                et = q["e"].sum(1)                                            # mean temperature from the energy: solve sum e(n, T) = energy at rest of the drift
                Te[:, k] += (q["T"] * q["n"]).sum(1) / q["n"].sum(1) / spp * EF / KB
                Tm[:, k] = np.maximum(Tm[:, k], q["T"].max(1) * EF / KB)
                a1, a2 = self.carrier(tm + dt / 2), self.carrier(tm - dt / 2)
                Pw[:, k] += (n * self.uclk * (self.A * (a1 - a2) / dt)[:, None]).sum(1) * self.dx / spp       # E_F x density x nm / ps
                if k >= nper - 2:
                    H0 += n / (2 * spp)
                    H1 += n * (-2j * e1) / (2 * spp)
                    H2 += n * 2 * e1 * e1 / (2 * spp)
            if s % check == 0:
                u = np.abs(q["j"] / q["n"]).max(1)
                um, bm = np.maximum(um, u), np.maximum(bm, np.abs(q["b"]).max(1))
                nmin, nmax = np.minimum(nmin, n.min(1)), np.maximum(nmax, n.max(1))
                if not np.all(np.isfinite(u)):
                    raise RuntimeError("run failed at t = %.2f ps" % t)
            if log and s and s % log == 0:
                print("      %.2f ps, %.0f s" % (t, time.time() - tic), flush=True)
        self.f = fl
        W = 0.686e-6
        return dict(Y=Y, even2=np.abs(E2[:, -2:].mean(1)), T=Te, Tmax=Tm, P=Pw * EF * ka.E * 1e16 * 1e-9 * 1e12 * W, u=um, b=bm, nmin=nmin, nmax=nmax, H0=H0.real, H1=H1, H2=H2, t_end=[(s0 + (k + 1) * spp) * dt for k in range(nper)], seconds=time.time() - tic,
                    noff=self.noff, eoff=self.eoff)

    def gate(self, o):
        """voltage of the clock (peak, V) and the 1-THz current of the right half of the top gate (A) for a sheet 0.686 um wide, from the density's first harmonic"""
        C0, W = 3.32 * 8.8541878128e-12 / 5e-9, 0.686e-6
        Vg = 2 * self.u1 * EF * self.A
        gp = (self.topf - 1) * 3
        r = self.x > 0
        sig = C0 * Vg[:, None] * (1 / 2 - gp / 6) + ka.E * 1e16 * o["H1"] * (1 / 2 + gp / 6)
        return Vg, -1j * self.om * 1e12 * sig[:, r].sum(1) * self.dx * 1e-9 * W


if __name__ == "__main__":
    job = sys.argv[1] if len(sys.argv) > 1 else "rest"
    from a85 import A85, deg, linear, loss
    if job == "rest":
        for dp, P, dt, dx in ((0.2, 6.0, 0.005, 4.0), (0.25, 6.0, 0.005, 5.0)):
            a = Arm([dict(si=A85["si"][b], so=A85["so"][b], A=0.0, X=loss(1 + A85["si"][b]).real) for b in (0, 1)], A85["len"], 1.0, A85["lc"], dp=dp, P=P, dt=dt, dx=dx)
            n0 = a.neq.copy()
            o = a.run(T_end=2.0)
            n, Pi, e, j = a.moments(a.f)
            print("rest, dp %.2f dt %.4f dx %.1f: offsets n %.1e e %.1e ; after 2 ps: largest change of the density %.4f %.4f (at the edges), mean density %.6f -> %.6f, temperature %.2f %.2f K, largest flow %.1e ; %.1f s for %d steps, 2 rows" % (
                dp, dt, a.dx, o["noff"], o["eoff"], *np.abs(n - n0).max(1), n0[0].mean(), n[0].mean(), *o["T"][:, -1], np.abs(j).max(), o["seconds"], int(2.0 / dt)), flush=True)
