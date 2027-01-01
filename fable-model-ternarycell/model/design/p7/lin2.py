# -*- coding: utf-8 -*-
"""lin2.py (lane C, round 2): small waves about the rest state without a drift, in the frequency domain, on the staggered grid of core.py but without its numerical smoothing (so the grid can be made as fine as wanted).
Laws M and G are the same here (PLAN2, 1.1).  Contact with G_c and Gamma (1.2), edge of the stiffness (1.3), smoothed noise (1.4), read (1.5).

Unknown: q on the faces.  s = i w.
   eta_i = beta_i [ - (q_i+1 - q_i)/dx - s w_i a + r_h,i ],  beta = 1/(s + G m K);    phi = m K eta;    P_i = nu^ h_s (q_i+1/H_i+1 - q_i/H_i)/dx + f r_P,i,   f = tau_ee/(1 + s tau_ee)
   (s + 1/tau + Gamma) q_j + (H/m)_j (phi_j - phi_j-1)/dx - (P_j - P_j-1)/dx = r_q,j            (a tridiagonal system T q = R)
   mirror: q = 0 at both walls, whole arm.   quarter: half grid cell at x = 0 with  phi_0 - share (m/h) P_0 = - Zs q_0 + V_n   ('pres' share 1, stress P_0 anything; 'dens' share 0 with P_0 = 0)
Read: Y = [ m K eta - (m/h_s) P ]_wall / ( m K + (m/h_s) nu^ s ), walls by the extrapolation 1.5, -0.5;  mirror: half the difference of the two ends.
Noise: transpose system once per frequency gives the weight of every random source in Y;  variance per quadrature of the phasor over one period = 2 f0 int_0^inf S(x) [sinc^2(x-1) + sinc^2(x+1)] dx."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *            # noqa
from core import Cells, smooth_matrix, held
import lin


class Lin:
    def __init__(self, row, N=400, geom="mirror", kedge="soft", kappa=0.45, tau=TAU, end="pres"):
        c = self.c = Cells([row], N, geom, 1, kedge, kappa, tau)
        r = c.rest(c.lev[:, :, 0])
        self.r = {k: v[:, 0] for k, v in r.items()}
        self.M, self.dx, self.mir, self.end = c.M, float(c.dx[0]), c.mir, end
        hc, hf = self.r["hc"], self.r["hf"]
        self.H = np.r_[hf[0], 0.5 * (hc[1:] + hc[:-1]), hf[-1]]
        self.Hm = self.H / self.r["mf"]
        self.G, self.mK, self.it = c.G[:, 0], self.r["mK"], self.r["it"]
        self.w = self.r["V"] / self.mK                                       # swing of h_ref per unit (amplitude A of the row included)
        self.Zs = float(row.get("R", 0.0)) / ZU

    def tri(self, s):
        """bands [face, frequency] of T: lower, diagonal, upper; s [frequency]"""
        s = np.atleast_1d(np.asarray(s, complex))
        n, dx = self.M + 1, self.dx
        nuh = NUH(s)[None]
        be = 1 / (s[None] + (self.G * self.mK)[:, None])                      # [cell, frequency]
        kb = self.mK[:, None] * be / dx ** 2                                  # phi_i = - kb dx (q_i+1 - q_i)
        vi = nuh * self.r["hc"][:, None] / dx ** 2
        Hm, H = self.Hm[:, None], self.H[:, None]
        lo, di, up = np.zeros((n, len(s)), complex), np.zeros((n, len(s)), complex), np.zeros((n, len(s)), complex)
        # face j between the cells j-1 and j
        di[1:-1] = s + self.it[1:-1, None] + Hm[1:-1] * (kb[1:] + kb[:-1]) + (vi[1:] + vi[:-1]) / H[1:-1]
        up[1:-1] = -Hm[1:-1] * kb[1:] - vi[1:] / H[2:]
        lo[1:-1] = -Hm[1:-1] * kb[:-1] - vi[:-1] / H[:-2]
        di[0], di[-1] = 1.0, 1.0
        if not self.mir:
            # (H/m) [phi_1 - (m/H) P_1 + Zs q_0]/(dx/2)   ('pres' and 'dens' with P_0 = 0 are the same line in the linear answer without a clock, except for the stress kept in V)
            di[0] = s + self.it[0] + 2 * (Hm[0] * kb[0] + vi[0] / H[0]) + 2 / dx * Hm[0] * self.Zs
            up[0] = 2 * (-Hm[0] * kb[0] - vi[0] / H[1])
            # 'dens' with a stress P_0 that is free (outflow): P_0 = 1.5 P_1 - 0.5 P_2 would add a third band; not used
        return lo, di, up, be, nuh

    @staticmethod
    def solve(lo, di, up, b):
        """Thomas; everything [face, frequency]"""
        n = len(di)
        c, d = np.empty_like(di), np.empty_like(b, dtype=complex)
        c[0], d[0] = up[0] / di[0], b[0] / di[0]
        for i in range(1, n):
            m = 1 / (di[i] - lo[i] * c[i - 1])
            c[i] = up[i] * m
            d[i] = (b[i] - lo[i] * d[i - 1]) * m
        for i in range(n - 2, -1, -1):
            d[i] = d[i] - c[i] * d[i + 1]
        return d

    def read_vector(self, s, be, nuh):
        """Y = sum A eta + sum B P; returns A, B [cell, frequency] and the divisor"""
        M, ns = self.M, len(s)
        A, B = np.zeros((M, ns), complex), np.zeros((M, ns), complex)
        for e, sg, i1, i2 in (((1, 0.5, -1, -2), (0, -0.5, 0, 1)) if self.mir else ((1, 1.0, -1, -2),)):
            mK, moh = self.r["emK"][e], self.r["me"][e] / self.r["he"][e]
            den = mK + moh * nuh[0] * s
            A[i1] += 1.5 * sg * mK / den
            A[i2] -= 0.5 * sg * mK / den
            B[i1] -= 1.5 * sg * moh / den
            B[i2] += 0.5 * sg * moh / den
        return A, B

    def answer(self, s):
        """Y (PLAN2 1.5: density minus h_ref at the wall) for the row's clock as a steady drive of frequency s"""
        s = np.atleast_1d(np.asarray(s, complex))
        lo, di, up, be, nuh = self.tri(s)
        phiw = -self.mK[:, None] * be * s * self.w[:, None]                   # part of phi from the drive with q = 0
        R = np.zeros((self.M + 1, len(s)), complex)
        R[1:-1] = -self.Hm[1:-1, None] * (phiw[1:] - phiw[:-1]) / self.dx
        if not self.mir:
            R[0] = -self.Hm[0] * 2 * phiw[0] / self.dx
        q = self.solve(lo, di, up, R)
        eta = be * (-(q[1:] - q[:-1]) / self.dx - s * self.w[:, None])
        u = q / self.H[:, None]
        P = nuh * self.r["hc"][:, None] * (u[1:] - u[:-1]) / self.dx
        A, B = self.read_vector(s, be, nuh)
        y = (A * eta + B * P).sum(0)
        for e, sg in (((1, 0.5), (0, -0.5)) if self.mir else ((1, 1.0),)):   # the known part of the stress that belongs to the swing of h_ref
            mK, moh = self.r["emK"][e], self.r["me"][e] / self.r["he"][e]
            y = y - sg * moh * nuh[0] * s * self.r["we"][e] / (mK + moh * nuh[0] * s)
        return y

    def weights(self, s):
        s = np.atleast_1d(np.asarray(s, complex))
        lo, di, up, be, nuh = self.tri(s)
        A, B = self.read_vector(s, be, nuh)
        n, dx = self.M + 1, self.dx
        # Y = sum_j L_j q_j + direct parts
        Le = -A * be / dx                                                      # A eta = Le (q_i+1 - q_i)
        Lp = B * nuh * self.r["hc"][:, None] / dx
        L = np.zeros((n, len(s)), complex)
        L[1:] += Le + Lp / self.H[1:, None]
        L[:-1] -= Le + Lp / self.H[:-1, None]
        if self.mir:
            L[0], L[-1] = 0, 0
        else:
            L[-1] = 0
        # transpose system
        lt, ut = np.zeros_like(lo), np.zeros_like(up)
        lt[1:], ut[:-1] = up[:-1], lo[1:]
        # rows of closed walls (q = 0) are identity rows: cut them out
        lam_b = L.copy()
        dt = di.copy()
        if self.mir:
            lt[1] = 0
            ut[0] = 0
        lt[-1] = 0
        ut[-2] = 0
        dt[-1] = 1
        lam = self.solve(lt, dt, ut, lam_b)
        if self.mir:
            lam[0] = 0
        lam[-1] = 0
        f = (TEE / (1 + s * TEE))[None]
        fac = np.full((n, 1), 1 / dx)
        if not self.mir:
            fac[0] = 2 / dx
        gP = B * f + f * (fac[:-1] * lam[:-1] - fac[1:] * lam[1:])
        Hl = self.Hm[:, None] * fac * lam
        gh = A * be - self.mK[:, None] * be * (Hl[:-1] - Hl[1:])
        gV = 2 / dx * self.Hm[0] * lam[0] if not self.mir else None          # series contact's random voltage
        return lam, gP, gh, gV

    def noise(self, sigmas=(0.0, 15.0), X=20.0, W_um=1.0, quiet_nm=15.0, parts=False):
        """rms per quadrature of the read for each standard deviation of the smoothing (nm; 0: independent in every grid cell)"""
        x, wt = lin.fgrid(X)
        s = 1j * W0 * x
        lam, gP, gh, gV = self.weights(s)
        dx, r = self.dx, self.r
        aq = np.sqrt(2 * self.it / dx * self.Hm)
        if not self.mir:
            aq[0] *= math.sqrt(2)
        aP = np.sqrt(2 * NU0 / (TEE ** 2 * dx) * r["hc"] / r["m"])
        if not self.mir:
            aP = aP * (self.c.xc[:, 0] * LU > quiet_nm)
        aG = np.sqrt(2 * self.G / dx)
        out = []
        Lnm = float(self.c.L[0]) * LU
        for sg in sigmas:
            if sg:
                Fq, Fc = [smooth_matrix(v[:, 0] * LU, sg, Lnm, dx * LU) for v in (self.c.xf, self.c.xc)]
                if not self.mir:
                    Fq[0] /= math.sqrt(2)                                       # the half cell at x = 0: the same field, not a stronger one
                sq = lambda g, a, F: (np.abs((g * a[:, None]).T @ F) ** 2).sum(1)
            else:
                Fq = Fc = None
                sq = lambda g, a, F: (np.abs(g * a[:, None]) ** 2).sum(0)
            pa = [sq(lam, aq, Fq), sq(gP, aP, Fc), sq(gh, aG, Fc)]
            if gV is not None:
                pa.append(np.abs(gV) ** 2 * 2 * self.Zs)
            I = [2 * F0 * THETA1 / W_um * (float((wt * p * lin.w_read(x)).sum()) + float(p[-1]) / (2 * math.pi ** 2 * X) * 2) for p in pa]
            out.append((math.sqrt(sum(I)), [math.sqrt(i) for i in I]) if parts else math.sqrt(sum(I)))
        return out

    def free(self, s0=None, tol=1e-10):
        """free odd wave of a mirrored arm (or free wave of the quarter cell) next to s0: 1/answer to a test force that is odd in the density has a zero there"""
        F = np.exp(-((self.c.xf[:, 0] - 0.3 * self.c.L[0]) / (0.2 * self.c.L[0])) ** 2)
        if self.mir:
            F = F + F[::-1]                                                     # q even, density odd
            F[0] = 0
        F[-1] = 0

        def g(s):
            lo, di, up, be, nuh = self.tri(np.array([s]))
            q = self.solve(lo, di, up, F[:, None].astype(complex))
            return 1 / complex((q[:, 0] * F).sum())
        a = complex(-0.2, W0) if s0 is None else s0
        b = a * (1 + 1e-3)
        fa, fb = g(a), g(b)
        for _ in range(80):
            c = b - fb * (b - a) / (fb - fa)
            if abs(c - b) > 0.2:
                c = b + 0.2 * (c - b) / abs(c - b)
            a, fa, b = b, fb, c
            if abs(b - a) < tol:
                break
            fb = g(b)
        return b


def sigma2(d, N=200, X=20.0, sigmas=(15.0,), **kw):
    """root mean square of the two bits, linear noise of the read, 1 um"""
    v = np.array([Lin(held(d, b), N, **kw).noise(sigmas, X) for b in (0, 1)])
    return np.sqrt((v ** 2).mean(0)), v


if __name__ == "__main__":
    import json
    import time
    t = time.time()
    ref = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "part7", "model", "mirror", "fdt_mirror.json")))
    for N in (100, 200, 400):
        a = Lin(dict(R=0.0), N, "quarter", "sharp", 0.0).noise()
        b = Lin(dict(R=150.0), N, "quarter", "sharp", 0.0).noise()
        print("quarter level 0, %d cells: R 0 %.6f (reference 0.008232) smoothed %.6f;  R 150 %.6f (0.005795) smoothed %.6f   %.1f s" % (N, a[0], a[1], b[0], b[1], time.time() - t), flush=True)
    for bit in (None, 0, 1):
        for lc, gc in ((0.0, 0.0), (220.0, 0.7258)):
            row = dict(gc=gc, lc=lc, Si=0.0 if bit is None else (-0.2, 0.4)[bit])
            o = [Lin(row, N, "mirror", "sharp", 0.0).noise() for N in (100, 200, 400)]
            print("mirror level %s contact %g nm: cells 100, 200, 400: %s smoothed %s   lin.sigma %.6f  %.1f s" % (row["Si"], lc, " ".join("%.6f" % v[0] for v in o), " ".join("%.6f" % v[1] for v in o), lin.sigma("mirror", row["Si"], 0.0, MAIN, gc, lc), time.time() - t), flush=True)
    for kap in (0.0, 0.45, 1.0):
        for ke in ("sharp", "soft"):
            print("free odd wave, c220, kappa %.2f, %s edge: %s per ps" % (kap, ke, " ".join("%.5f (f %.4f THz)" % (z.real / F0, z.imag / (2 * math.pi * F0)) for z in (Lin(dict(gc=0.7258, lc=220.0), N, "mirror", ke, kap).free() for N in (100, 200, 400)))), flush=True)
    for ke in ("sharp", "soft"):
        print("free odd wave, no contact, %s edge: %s per ps" % (ke, " ".join("%.5f (f %.4f THz)" % (z.real / F0, z.imag / (2 * math.pi * F0)) for z in (Lin(dict(), N, "mirror", ke, 0.0).free() for N in (100, 200, 400)))), flush=True)
    print("%.1f s" % (time.time() - t))
