# -*- coding: utf-8 -*-
"""Nonlinear kinetic run of the whole mirrored arm (both halves) in time.  Own program, 23 December 2026.

Electrons of graphene at zero temperature: at every point x the Fermi line p = P(theta) (in units of the rest Fermi momentum) says everything.  All electrons move with v_F.
w = P^2/2 obeys   dw/dt + v cos(th) dw/dx - f d(sin(th) P)/dth = C ,   f = - v du/dx  (u = potential energy over E_F at rest density)
   density n = mean over angle of 2 w ;  flow q = mean of 2 w cos(th) (units n0 v_F)
   C = - gee (w - w_drift) - (w - <w>)/tau - contact
   w_drift: Fermi line of a gas that drifts, w0/(1 - b cos)^2, with the density and the MOMENTUM of w (momentum: mean of cos P^3/3)
   contact (|x| < lc/2): - gam_c (<w> - w_lead) - X (w - <w>) ;  w_lead = (1 - u)^2/2 : the lead's electrochemical potential is the rest value
   u = (G/2)(n - n_pl(x)) + clock ;  G = C_q/C as in kin_arm.py ;  n_pl: density that the gates ask for by plates, so that the rest density is the wanted level
Clock on the top gates: -1 on the left half, +1 on the right (form V).  Ends: mirrors (closed).  Nothing is linearised.
Zero temperature: the 353-K part of the linear program is not in here.
Numerics: finite volumes in x and theta, third-order upwind with Koren's limiter, SSP Runge-Kutta of third order."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka

V, GS, GG = ka.VF, ka.G_S, ka.G_G


def face(m, c, p):
    """value at the face between c and p seen from c (m: the cell before c), limited"""
    a, b = c - m, p - c
    s = (a + 2 * b) / 3
    lim = np.minimum(np.abs(s), 2 * np.minimum(np.abs(a), np.abs(b)))
    return c + 0.5 * np.where(a * b > 0, np.copysign(lim, s), 0.0)


class Arm:
    def __init__(self, lengths, bits, si, so, lc=0.0, rc=150.0, W=686.0, X=0.25, dx=3.0, M=32, tau=ka.TAU, tee=ka.TEE, edge=10.0, scale=1.0, full=False):
        """bits: list of (A, B) for (left, right) half; si, so: levels for bit 0 and 1"""
        a, g, o = [v * scale for v in lengths]
        L = a + g + o
        N = int(round(2 * L / dx / 2)) * 2
        self.dx = dx = 2 * L / N
        self.x = x = (np.arange(N) + 0.5) * dx - L
        self.M = M
        self.th = th = (np.arange(M) + 0.5) * math.pi / M
        self.c, self.dth = np.cos(th), math.pi / M
        self.sf = np.sin(np.arange(1, M) * math.pi / M)                     # inner faces in theta
        we = edge / 2 / math.atanh(0.8)
        r = np.abs(x)
        in_s = 0.5 * (1 - np.tanh((r - a) / we))
        in_o = 0.5 * (1 + np.tanh((r - a - g) / we))
        self.G = GG + (GS - GG) * (in_s + in_o)
        top = 4 / 3 - (in_s + in_o) / 3
        self.uclk = -(1 + GS) / 2 * top * np.tanh(x / we)                   # potential of a clock of size 1 (asks for a swing 1 over an S stretch at density 1)
        neq = []
        for A, B in bits:
            lv = np.where(x < 0, si[A], si[B]) * in_s + np.where(x < 0, so[A], so[B]) * in_o
            # the two inner stretches meet at x = 0
            if A != B:
                s0 = 0.5 * (1 + np.tanh(x / we))
                lv = (si[A] * (1 - s0) + si[B] * s0) * in_s + np.where(x < 0, so[A], so[B]) * in_o
            neq.append(1 + lv)
        self.neq = np.array(neq)
        self.npl = self.neq + 2 / self.G * (np.sqrt(self.neq) - 1)
        self.gee, self.gam = 1 / tee, 1 / tau
        w = (r < lc * scale / 2).astype(float)
        D1 = 2 * math.sqrt(math.pi * 1e16) / (math.pi * ka.HBAR * 1e6)
        g1 = 2 / (rc * 1e-6 * W * 1e-9 * ka.E ** 2 * D1) * 1e-12 if lc > 0 else 0.0
        self.gc = w * g1 / np.sqrt(self.neq)
        self.Xc = self.gc if full else w * X
        P = np.sqrt(self.neq)                                               # rest state: P = sqrt(n) = 1 - u
        self.w = np.repeat((P ** 2 / 2)[:, :, None], M, axis=2)
        self.b = np.zeros(self.neq.shape)
        self.dt = 0.45 * dx / V
        self.t = 0.0

    def fields(self, w, clk):
        n = 2 * w.mean(axis=2)
        return n, self.G / 2 * (n - self.npl) + self.uclk * clk

    def rhs(self, w, t):
        clk = self.clock(t)
        n, u = self.fields(w, clk)
        ue = np.concatenate([u[:, :1], u, u[:, -1:]], axis=1)
        f = -V * (ue[:, 2:] - ue[:, :-2]) / (2 * self.dx)
        # x
        B, N, M = w.shape
        E = np.empty((B, N + 4, M))
        E[:, 2:-2] = w
        E[:, 1], E[:, 0] = w[:, 0, ::-1], w[:, 1, ::-1]
        E[:, -2], E[:, -1] = w[:, -1, ::-1], w[:, -2, ::-1]
        h = M // 2                                                          # cos > 0 for j < h
        Fl = np.empty((B, N + 1, M))
        Fl[:, :, :h] = face(E[:, 0:-3, :h], E[:, 1:-2, :h], E[:, 2:-1, :h])
        Fl[:, :, h:] = face(E[:, 3:, h:], E[:, 2:-1, h:], E[:, 1:-2, h:])
        Fl *= V * self.c
        out = -(Fl[:, 1:] - Fl[:, :-1]) / self.dx
        # theta: flux - f sin P, velocity - f sin/P
        T = np.empty((B, N, M + 2))
        T[:, :, 1:-1] = w
        T[:, :, 0], T[:, :, -1] = w[:, :, 0], w[:, :, -1]
        up = f[:, :, None] < 0                                              # velocity > 0: take the value from the left
        vl = face(T[:, :, 0:-3], T[:, :, 1:-2], T[:, :, 2:-1])
        vr = face(T[:, :, 3:], T[:, :, 2:-1], T[:, :, 1:-2])
        PF = np.sqrt(2 * np.maximum(np.where(up, vl, vr), 1e-9))
        G = np.zeros((B, N, M + 1))
        G[:, :, 1:-1] = -f[:, :, None] * self.sf * PF
        out -= (G[:, :, 1:] - G[:, :, :-1]) / self.dth
        # collisions
        P = np.sqrt(2 * w)
        cP = self.c * P
        s1 = (cP * w).mean(axis=2)
        b = self.b
        for _ in range(2):
            d = 1 - b[:, :, None] * self.c
            w0 = n[:, :, None] / 2 * (1 - b[:, :, None] ** 2) ** 1.5
            we = w0 / d ** 2
            r = s1 - (cP * we).mean(axis=2)
            dr = (cP * we * (2 * self.c / d - 3 * b[:, :, None] / (1 - b[:, :, None] ** 2))).mean(axis=2)
            b = np.clip(b + r / dr, -0.95, 0.95)
        self.b = b
        d = 1 - b[:, :, None] * self.c
        we = n[:, :, None] / 2 * (1 - b[:, :, None] ** 2) ** 1.5 / d ** 2
        iso = n[:, :, None] / 2
        out += self.gee * (we - w) + (self.gam + self.Xc)[..., None] * (iso - w) if np.ndim(self.Xc) else 0
        lead = np.maximum(1 - u, 0) ** 2 / 2
        out += (self.gc * (lead - n / 2))[:, :, None]
        return out, n, u

    def step(self):
        w, t, dt = self.w, self.t, self.dt
        k, n, u = self.rhs(w, t)
        w1 = w + dt * k
        k, _, _ = self.rhs(w1, t + dt)
        w2 = 0.75 * w + 0.25 * (w1 + dt * k)
        k, _, _ = self.rhs(w2, t + dt / 2)
        self.w = np.maximum(w / 3 + 2 / 3 * (w2 + dt * k), 1e-9)
        self.t = t + dt
        return n, u

    def ref(self, clk):
        """density that the gates ask for at the two ends (left, right) with the clock on: sqrt(n) + (G/2)(n - npl) + uclk = 1"""
        out = []
        for i in (0, -1):
            g = self.G[i] / 2
            rhsv = 1 + g * self.npl[:, i] - self.uclk[i] * clk
            s = (-1 + np.sqrt(1 + 4 * g * rhsv)) / (2 * g)
            out.append(s ** 2)
        return np.array(out)

    def run(self, amp, T_on=1.0, rise=1.5, T_end=11.0, f=1.0, periods=2, verbose=False):
        om = 2 * math.pi * f

        def clock(t):
            s = min(max((t - T_on) / rise, 0.0), 1.0)
            return amp * s * s * (3 - 2 * s) * math.sin(om * (t - T_on))
        self.clock = clock
        # whole number of steps per period
        per = 1 / f
        k = int(math.ceil(per / self.dt))
        self.dt = per / k
        ns = int(round((T_end - self.t) / self.dt))
        nwin = periods * k
        ys, ts, bm, nmn, nmx, heat = [], [], 0.0, 9.0, 0.0, 0.0
        for s in range(ns):
            t = self.t
            n, u = self.step()
            if s >= ns - nwin:
                r = self.ref(clock(t))
                ys.append(np.array([n[:, 0] - r[0], n[:, -1] - r[1]]))
                ts.append(t)
            if s % 20 == 0:
                q = (2 * self.w * self.c).mean(axis=2) / n
                bm = max(bm, float(np.abs(q).max()))
                nmn, nmx = min(nmn, float(n.min())), max(nmx, float(n.max()))
                if not np.isfinite(bm):
                    raise RuntimeError("run failed at t = %.2f ps" % t)
        ys, ts = np.array(ys), np.array(ts)
        ph = np.exp(1j * om * (ts - T_on))[:, None, None]
        z = 2 * (ys * ph).mean(axis=0) * 1j                                 # y = Re( z exp(-i w t) ) for a clock sin = Re( i exp(-i w t) ): divide by i -> answer per clock with exp(-iwt)
        z = z / 1j / 1j
        z2 = 2 * (ys * np.exp(2j * om * (ts - T_on))[:, None, None]).mean(axis=0)
        # z[0]: left end, z[1]: right end, per bit pair (complex size of the density wave)
        return dict(left=z[0], right=z[1], left2=z2[0], right2=z2[1], bmax=bm, nmin=nmn, nmax=nmx, mean=ys.mean(axis=0))


if __name__ == "__main__":
    import time
    t0 = time.time()
    C = (255.0, 50.0, 110.0)
    for dx, M in ((4.0, 24), (3.0, 32), (2.0, 48)):
        a = Arm(C, [(0, 0), (1, 1), (0, 1)], (-0.5, 1.0), (1.0, 0.1), lc=250.0, dx=dx, M=M)
        r = a.run(0.01)
        y0, y1, s = r["right"][0] / 0.01, r["right"][1] / 0.01, (r["right"][2] + r["left"][2]) / 0.01
        print("dx %.1f M %d: bit 0 %.4f at %.1f, bit 1 %.4f at %.1f ; unequal bits, sum of both ends %.4f at %.1f ; |y1 - y0| %.4f   %.0f s" % (
            dx, M, abs(y0), math.degrees(np.angle(y0)), abs(y1), math.degrees(np.angle(y1)), abs(s), math.degrees(np.angle(s)), abs(y1 - y0), time.time() - t0), flush=True)
    # the linear program at T = 0 with the same contact (density exchange, momentum loss 0.25 per ps)
    z = []
    for si, so in ((-0.5, 1.0), (1.0, 0.1)):
        rg = ka.arm(C, si, so, 250.0, T=0.0)
        z.append(complex(ka.solve(rg, 1.0, "odd", T=0.0, iso=True, extra=[0.25] + [0.0] * (len(rg) - 1))[0]))
    print("linear program (abrupt edges): bit 0 %.4f at %.1f, bit 1 %.4f at %.1f ; D %.4f" % (abs(z[0]), math.degrees(np.angle(z[0])), abs(z[1]), math.degrees(np.angle(z[1])), abs(z[1] - z[0])))
