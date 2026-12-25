# -*- coding: utf-8 -*-
"""Linear answer of Part VI's main cell with a contact at its source end, in the frequency domain (reference subagent, 23 December 2026).

Written from Part VI's Appendix A.1 to A.3, Tables A1 and A2, Part I's Eq. (1) and the contact law of PLAN.md.  Imports nothing from Part VI's
codes and nothing from the earlier small programs.

Equations (fields h, q, P; P is the viscous stress), time factor exp(s t), s = i w:
    dh/dt + dq/dx = 0
    dq/dt + d(q^2/h - P)/dx + (h/m) d[m K (h - h_ref)]/dx = -(q - h J/h_s)/tau
    tau_ee dP/dt + P = nu0 h d(q/h)/dx
h_s = 1 + sig W1(x), W1 = (1 - tanh((x - b0)/w))/2 with edges of 10 nm (10 to 90 %);  m = sqrt(h_s);  K from Part I's Eq. (1) at the local h_s with
the gate distances of the stretch, so K jumps at b0 and b1 while h_s is smooth.  h_ref = h_s + a exp(s t) (clock through the top gate).

Method: the cell is cut into short pieces with an edge at b0 and at b1; in every piece the fields are polynomials (Chebyshev points of the second
kind), the equations are asked for at the Chebyshev points of the first kind (one less per first-order equation), and the pieces are joined by the
conditions that the equations themselves ask for: q and h continuous, and the flux of momentum continuous, with the jump of K in it.
   with drift  (J > 0): three waves.  Linearised about the rest state, which is computed first (Newton).  Two conditions at x = 0, one at x = L.
   no drift    (J = 0): two waves.    h and P follow from q; one second-order equation for q.  One condition at x = 0, one at x = L.

Contact at x = 0, with phi = m K (h - h_ref):   phi(0) = - Zs (q(0) - J) + m K n        n: noise added to the density asked for at the source end
Drain at x = L:   q = J   (or q = J - I for a current I pushed into the cell there; used for the impedance seen from the drain end).

Stress at the source end without drift: around a cell at rest only one wave enters, so nothing may be asked of the stress there.  Two readings of
the contact law are kept side by side:
   'dens'   phi(0) = - Zs q(0) + ...                      the contact law as it stands, for the density; the stress is what comes from inside
   'pres'   phi(0) - (m/h_s) P(0) = - Zs q(0) + ...       the contact holds the whole pressure; also the limit of two conditions for J -> 0+
   'half'   phi(0) - (m/h_s) P(0)/2 = - Zs q(0) + ...     what a program does with a small wave that asks for zero stress while fluid flows in and for nothing while it
            flows out: the stress it sets is the inside stress times a square wave in step with the flow, whose part at the frequency of the wave is one half
            (the square wave's own first harmonic only makes a steady part and a second harmonic of it)
"""
SHARE = dict(dens=0.0, half=0.5, pres=1.0)
import math
import numpy as np

F0, TAU, NU0, TEE = 0.247350, 3.4359, 0.01544, 0.3356                  # Table A1
LU = 576.62                                                             # nm per unit of length
W0, T0 = 2 * math.pi * F0, 1 / F0
LS, LG = 136.056 / LU, 85.290 / LU                                      # Table A2
B0, B1, L = LS, LS + LG, 2 * LS + LG
WE = 10.0 / LU / (2 * math.atanh(0.8))
ZU = 169.75                                                             # ohm um per unit of impedance (PLAN.md, plan_values.json)
JTH = 0.1195                                                            # the threshold the brief names
CONTACTS = (0.0, 10.0, 20.0, 30.0, 45.0, 57.2, 100.0, 150.0, 200.0)
E, EPS0, EPSZ, HBAR, VF = 1.602176634e-19, 8.8541878128e-12, 3.32, 1.054571817e-34, 1.0e6
KF = math.sqrt(math.pi * 1e16)
SU = LU * 1e-9 / (F0 * 1e-12)                                           # m/s per unit of speed (time unit = F0 ps at 1 THz)
CEIL = 0.429


def g_of(d_nm):
    return 2 * E * E * KF * d_nm * 1e-9 / (math.pi * EPS0 * EPSZ * HBAR * VF)


def spd(g):
    return (1 + g) / np.sqrt(1 + 2 * g)


G_S, G_G, SREF = g_of(1 / (1 / 5 + 1 / 5)), g_of(1 / (1 / 5 + 1 / 10)), spd(g_of(10.0))


def hs_of(x, sig):
    return 1 + sig * 0.5 * (1 - np.tanh((x - B0) / WE))


def K_of(hs, g1):
    return (spd(g1 * np.sqrt(hs)) / SREF) ** 2 / hs


def cheb(M, a, b):
    """points of the second kind on [a, b] (ascending) and the matrix of the derivative"""
    k = np.arange(M + 1)
    x = -np.cos(np.pi * k / M)
    c = np.r_[2, np.ones(M - 1), 2] * (-1.0) ** k
    X = np.tile(x, (M + 1, 1)).T
    dX = X - X.T + np.eye(M + 1)
    D = np.outer(c, 1 / c) / dX
    D -= np.diag(D.sum(1))
    return a + (b - a) * (x + 1) / 2, D * 2 / (b - a)


def down(M, n):
    """interpolation from the M + 1 points of the second kind to n points of the first kind"""
    k = np.arange(M + 1)
    x = -np.cos(np.pi * k / M)
    w = (-1.0) ** k
    w[0] *= 0.5
    w[-1] *= 0.5
    y = -np.cos(np.pi * (np.arange(n) + 0.5) / n)
    d = y[:, None] - x[None]
    same = np.abs(d) < 1e-14                                        # a point of one kind can fall on a point of the other (the middle)
    A = w[None] / np.where(same, 1.0, d)
    A = np.where(same.any(1, keepdims=True), same.astype(float), A)
    return A / A.sum(1, keepdims=True)


def pieces(M, fine=1.0):
    f = 1 / fine
    e = [0, 0.004 * f, 0.016 * f, 0.05, 0.11, B0 - 0.06, B0 - 0.025, B0, B0 + 0.004 * f, B0 + 0.012 * f, B0 + 0.03, B0 + 0.065, B0 + 0.105,
         B1, B1 + 0.004 * f, B1 + 0.016 * f, B1 + 0.06, B1 + 0.12, B1 + 0.18, L]
    return [(a, b, G_G if B0 - 1e-12 < a < B1 - 1e-12 else G_S) for a, b in zip(e[:-1], e[1:])]


class Cell:
    """linear cell at one level of the source-side S gate and one drift current J >= 0"""

    def __init__(self, sig, J=0.0, M=16, fine=1.0, passive_stress=False):
        """passive_stress: the force of the viscous stress written as (1/m) d(m P)/dx instead of dP/dx (no drift only).  With it the stress takes energy
        out at every point, also where the density steps; as Part VI writes it, it does so only where m is uniform.  A test, not the model."""
        self.sig, self.J, self.M = sig, J, M
        self.pc = pieces(M, fine)
        self.nP = len(self.pc)
        self.x, self.D = zip(*[cheb(M, a, b) for a, b, _ in self.pc])
        self.hs = [hs_of(x, sig) for x in self.x]
        self.m = [np.sqrt(h) for h in self.hs]
        self.K = [K_of(h, p[2]) for h, p in zip(self.hs, self.pc)]
        self.mK0, self.mKL = float(self.m[0][0] * self.K[0][0]), float(self.m[-1][-1] * self.K[-1][-1])
        self.K0, self.KL = float(self.K[0][0]), float(self.K[-1][-1])
        self.passive = passive_stress
        if J > 0:
            self._rest()
            self._drift()
        else:
            self._still()

    # ---------------------------------------------------------------- no drift: one equation for q
    def _still(self):
        M, n = self.M, self.nP * (self.M + 1)
        self.n = n
        self.A1, self.Ai, self.Av = np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n))        # A(s) = (s + 1/tau) A1 + (1/s) Ai + nu^ Av + rows of the ends
        self.fix = np.zeros((n, n))
        self.b_a = np.zeros(n)                                                                    # right side per unit of the clock
        P = down(M, M - 1)
        I = np.eye(M + 1)
        self.Fi, self.Fv, self.Fa = [], [], []
        for j in range(self.nP):
            r = slice(j * (M + 1), (j + 1) * (M + 1))
            D, hs, m, K = self.D[j], self.hs[j], self.m[j], self.K[j]
            eta_s = -D                                              # eta = h' - a = (1/s) eta_s q - a
            Pq = np.diag(hs) @ D @ np.diag(1 / hs)                  # P = nu^ Pq q
            force_v = -(np.diag(1 / m) @ D @ np.diag(m) @ Pq if self.passive else D @ Pq)
            row = slice(j * (M + 1) + 1, j * (M + 1) + M)
            self.A1[row, r] = P
            self.Ai[row, r] = P @ np.diag(hs / m) @ D @ np.diag(m * K) @ eta_s
            self.Av[row, r] = P @ force_v
            self.b_a[row] = P @ ((hs / m) * (D @ (m * K)))
            self.Fi.append(np.diag(hs * K) @ eta_s)                 # flux of momentum: h_s K eta - P
            self.Fv.append(-Pq)
            self.Fa.append(-hs * K)
        for j in range(self.nP - 1):                                # joints: q continuous; h_s K eta - P continuous
            a, b = j * (M + 1), (j + 1) * (M + 1)
            r1 = a + M
            self.fix[r1, a + M], self.fix[r1, b] = 1.0, -1.0
            r2 = b
            self.Ai[r2, a:a + M + 1] = self.Fi[j][-1]
            self.Ai[r2, b:b + M + 1] = -self.Fi[j + 1][0]
            self.Av[r2, a:a + M + 1] = self.Fv[j][-1]
            self.Av[r2, b:b + M + 1] = -self.Fv[j + 1][0]
            self.b_a[r2] = -(self.Fa[j][-1] - self.Fa[j + 1][0])
        self.fix[0, 0] = 1.0                                        # q(0) = given
        self.fix[n - 1, n - 1] = 1.0                                # q(L) = given

    def _solve_still(self, s):
        nuh = NU0 / (1 + s * TEE)
        A = (s + 1 / TAU) * self.A1 + self.Ai / s + nuh * self.Av + self.fix
        n, M = self.n, self.M
        B = np.zeros((n, 3), complex)
        B[0, 0] = 1.0                                               # unit current at the source end
        B[:, 1] = self.b_a                                          # unit clock
        B[n - 1, 2] = -1.0                                          # unit current pushed into the drain end
        q = np.linalg.solve(A, B)
        q0, qL = q[:M + 1], q[-M - 1:]
        eta0 = -(self.D[0][0] @ q0) / s - np.array([0, 1.0, 0])
        etaL = -(self.D[-1][-1] @ qL) / s - np.array([0, 1.0, 0])
        P0 = nuh * self.hs[0][0] * (self.D[0][0] @ (q0 / self.hs[0][:, None]))
        PL = nuh * self.hs[-1][-1] * (self.D[-1][-1] @ (qL / self.hs[-1][:, None]))
        return dict(phi0=self.mK0 * eta0, str0=self.m[0][0] / self.hs[0][0] * P0, etaL=etaL, VL=self.mKL * etaL - self.m[-1][-1] / self.hs[-1][-1] * PL, q0=q[0], full=q)

    # ---------------------------------------------------------------- with drift: rest state and three equations
    def _rest(self):
        M, J, nP = self.M, self.J, self.nP
        n1 = M + 1
        P = down(M, M)
        h = [v.copy() for v in self.hs]
        Pi = [-NU0 * J * (D @ v) / v for D, v in zip(self.D, h)]
        n = 2 * n1 * nP
        for it in range(40):
            A, r = np.zeros((n, n)), np.zeros(n)
            for j in range(nP):
                D, hs, m, K = self.D[j], self.hs[j], self.m[j], self.K[j]
                a = 2 * n1 * j
                ih, ip = slice(a, a + n1), slice(a + n1, a + 2 * n1)
                r1, r2 = slice(a + 1, a + 1 + M), slice(a + 1 + n1, a + 1 + n1 + M)
                if j == nP - 1:
                    pass
                phi = m * K * (h[j] - hs)
                r[r1] = P @ (NU0 * J * (D @ h[j]) + Pi[j] * h[j])
                A[r1, ih] = P @ (NU0 * J * D + np.diag(Pi[j]))
                A[r1, ip] = P @ np.diag(h[j])
                r[r2] = P @ (D @ (J * J / h[j] - Pi[j]) + h[j] / m * (D @ phi) + J * (1 - h[j] / hs) / TAU)
                A[r2, ih] = P @ (D @ np.diag(-J * J / h[j] ** 2) + np.diag((D @ phi) / m - J / hs / TAU) + np.diag(h[j] / m) @ D @ np.diag(m * K))
                A[r2, ip] = -P @ D
                if j == 0:
                    A[a, a], r[a] = 1.0, h[0][0] - hs[0]
                    A[a + n1, a + n1], r[a + n1] = 1.0, Pi[0][0]
                else:
                    p = a - 2 * n1
                    A[a, a], A[a, p + M], r[a] = 1.0, -1.0, h[j][0] - h[j - 1][-1]
                    dK, hh, hb = K[0] - self.K[j - 1][-1], h[j][0], hs[0]
                    A[a + n1, a + n1], A[a + n1, p + n1 + M] = -1.0, 1.0
                    A[a + n1, a] = dK * (2 * hh - hb)
                    r[a + n1] = hh * dK * (hh - hb) - Pi[j][0] + Pi[j - 1][-1]
            d = np.linalg.solve(A, -r)
            for j in range(nP):
                a = 2 * n1 * j
                h[j] = h[j] + d[a:a + n1]
                Pi[j] = Pi[j] + d[a + n1:a + 2 * n1]
            self.res = float(np.abs(r).max())
            if np.abs(d).max() < 1e-13:
                break
        self.hb, self.Pb = h, Pi
        self.hbx = [D @ v for D, v in zip(self.D, h)]

    def _drift(self):
        """A(s) = A0 + s A1 for (h', q', P')"""
        M, J, nP = self.M, self.J, self.nP
        n1 = M + 1
        P = down(M, M)
        n = 3 * n1 * nP
        self.n = n
        A0, A1, ba = np.zeros((n, n)), np.zeros((n, n)), np.zeros(n)
        for j in range(nP):
            D, hs, m, K, h = self.D[j], self.hs[j], self.m[j], self.K[j], self.hb[j]
            u = J / h
            ux = -J * self.hbx[j] / h ** 2
            a = 3 * n1 * j
            ih, iq, ip = slice(a, a + n1), slice(a + n1, a + 2 * n1), slice(a + 2 * n1, a + 3 * n1)
            r1, r2, r3 = slice(a + 1, a + 1 + M), slice(a + n1 + 1, a + n1 + 1 + M), slice(a + 2 * n1 + 1, a + 2 * n1 + 1 + M)
            A1[r1, ih] = P
            A0[r1, iq] = P @ D
            phix = D @ (m * K * (h - hs))
            A1[r2, iq] = P
            A0[r2, iq] = P @ (2 * D @ np.diag(u)) + P / TAU
            A0[r2, ih] = P @ (-D @ np.diag(u * u) + np.diag(phix / m) + np.diag(h / m) @ D @ np.diag(m * K) - np.diag(J / hs / TAU))
            A0[r2, ip] = -P @ D
            ba[r2] = P @ (h / m * (D @ (m * K)))
            A1[r3, ip] = TEE * P
            A0[r3, ip] = P
            A0[r3, ih] = P @ (-NU0 * np.diag(ux) + NU0 * np.diag(h) @ D @ np.diag(u / h))
            A0[r3, iq] = -NU0 * P @ np.diag(h) @ D @ np.diag(1 / h)
            if j == 0:
                A0[a, a + n1] = 1.0                                 # q'(0) = given
                A0[a + n1, a + 2 * n1] = 1.0                        # P'(0) = 0
            else:
                p = a - 3 * n1
                A0[a, a], A0[a, p + M] = 1.0, -1.0
                A0[a + n1, a + n1], A0[a + n1, p + n1 + M] = 1.0, -1.0
                dK, hh, hb = K[0] - self.K[j - 1][-1], h[0], hs[0]
                A0[a + 2 * n1, a] = dK * (2 * hh - hb)
                A0[a + 2 * n1, a + 2 * n1], A0[a + 2 * n1, p + 2 * n1 + M] = -1.0, 1.0
                ba[a + 2 * n1] = hh * dK
        # one condition is left for the drain end; the row of P in the first piece is still free
        A0[2 * n1, n - 1 - n1] = 1.0                                # q'(L) = given   (row a + 2 n1 of piece 0)
        self.A0, self.A1, self.ba = A0, A1, ba

    def _solve_drift(self, s):
        n, n1 = self.n, self.M + 1
        B = np.zeros((n, 3), complex)
        B[0, 0] = 1.0
        B[:, 1] = self.ba
        B[2 * n1, 2] = -1.0
        U = np.linalg.solve(self.A0 + s * self.A1, B)
        h0, hL, PL = U[0], U[n - 2 * n1 - 1], U[n - 1]
        a = np.array([0, 1.0, 0])
        hb = self.hb[-1][-1]
        return dict(phi0=self.mK0 * (h0 - a), str0=np.zeros(3), etaL=hL - a, VL=self.mKL * (hL - a) - self.m[-1][-1] / hb * PL, q0=U[n1], full=U)

    # ---------------------------------------------------------------- answers
    def solve(self, s):
        """for unit current at the source end, unit clock and unit current into the drain end: the potential at the source end, the stress term there, h - h_ref at the
        drain end, and the terminal potential V = m K (h - h_ref) - (m/h) P there"""
        return self._solve_drift(s) if self.J > 0 else self._solve_still(s)

    def answer(self, s, Zs, form="dens", sol=None):
        """drain answers y = h(L) - h_ref(L) per unit clock through the top gate, per unit n at the source end, per unit current into the drain end, the same three for
        V, and the current at the source end; Zs may be an array"""
        o = self.solve(s) if sol is None else sol
        Zs = np.atleast_1d(np.asarray(Zs, float))[:, None]
        p = o["phi0"] - SHARE[form] * o["str0"]
        c_ex = -p[None, 1:] / (p[0] + Zs)                            # current at the source end for unit clock, unit drain current
        c_n = self.mK0 / (p[0] + Zs)
        y = np.concatenate([o["etaL"][0] * c_ex[..., :1] + o["etaL"][1], o["etaL"][0] * c_n, o["etaL"][0] * c_ex[..., 1:] + o["etaL"][2]], -1)
        V = np.concatenate([o["VL"][0] * c_ex[..., :1] + o["VL"][1], o["VL"][0] * c_n, o["VL"][0] * c_ex[..., 1:] + o["VL"][2]], -1)
        q0 = np.concatenate([c_ex[..., :1], c_n, c_ex[..., 1:]], -1)
        return y, V, q0

    def Zin(self, s, form="dens"):
        """impedance of the cell seen from the source end, phi(0)/q(0); a free wave exp(s t) exists where Zin(s) = - Zs"""
        o = self.solve(s)
        return complex((o["phi0"] - SHARE[form] * o["str0"])[0])

    def mode(self, Zs, s0, form="dens", tol=1e-11):
        """free wave next to s0 (secant steps on 1/(...) free of poles: the function Zin + Zs itself)"""
        f = lambda s: self.Zin(s, form) + Zs
        a, b = s0, s0 * (1 + 1e-4)
        fa, fb = f(a), f(b)
        for _ in range(60):
            if fb == fa:
                break
            c = b - fb * (b - a) / (fb - fa)
            if abs(c - b) > 0.4:
                c = b + 0.4 * (c - b) / abs(c - b)
            a, fa, b = b, fb, c
            fb = f(b)
            if abs(b - a) < tol * abs(b):
                break
        return b


if __name__ == "__main__":
    import time
    print("units: speed %.5e m/s, Fermi velocity %.5f, impedance %.3f ohm um (used: %.2f)" % (SU, VF / SU, HBAR * KF / VF * SU / (E * E * 1e16) * 1e6, ZU))
    print("K over the S stretch %.6f, over the gap %.6f (Part VI: 0.361032, 0.430922)" % (K_of(1.0, G_S), K_of(1.0, G_G)))
    for M, fine in ((12, 1), (16, 1), (22, 1), (16, 2)):
        for sig in (0.0, -0.2, 0.4):
            for J in (0.0, 0.05975):
                t = time.time()
                c = Cell(sig, J, M, fine)
                o = c.solve(1j * W0)
                y, V, q = c.answer(1j * W0, [0.0, 57.2 / ZU], "dens", o)
                yp, _, _ = c.answer(1j * W0, [0.0, 57.2 / ZU], "pres", o)
                print("M %d fine %g level %+.1f J %.5f: clock answer R 0 %s, R 57.2 %s | pres %s %s | fed at the source end %s   %.2f s"
                      % (M, fine, sig, J, np.round(y[0, 0], 8), np.round(y[1, 0], 8), np.round(yp[0, 0], 6), np.round(yp[1, 0], 6), np.round(y[0, 1], 6), time.time() - t), flush=True)
