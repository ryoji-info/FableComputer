# -*- coding: utf-8 -*-
"""Checker's second program, of another kind: closed mirrored cells, steady pumped state by harmonic balance and growth of the odd wave as an eigenvalue.  No time stepping, no smoothing.

Space: half cell 0 <= x <= L, a cosine / sine series in a stretched coordinate xi (0..pi) with more points at the steps of K and at the gate edges.  A closed cell is mirror-symmetric about its walls and
(for the even pumped state) about its middle, so h, P, phi are cosine series and q is a sine series; the odd wave has h1 ~ sin((n+1/2) xi), q1 ~ cos((n+1/2) xi).  All conditions at the ends are then
met by the series themselves.  The step of K must be smooth here (kw > 0).
Time: Fourier collocation on one period of the pump, Newton's method with GMRES (preconditioner: the time-averaged linear operator, solved frequency by frequency).
Odd wave: w = exp(s t) p(t),  s p = L(t) p - dp/dt,  p periodic (or antiperiodic) with the pump: eigenvalues s of largest real part by shift-invert Arnoldi.
rate = Re s x T0 (per carrier period, 1 ps);  turn = Im s x T0 in degrees, on top of the frequency that belongs to the ansatz (antiperiodic over half a period: 1 THz)."""
import math
import time

import numpy as np
import scipy.linalg as sl
from scipy.sparse.linalg import LinearOperator, eigs

from model import *

KIND = {"cc": (0.0, "c"), "ss": (1.0, "s"), "sc": (0.5, "s"), "cs": (0.5, "c")}
_D = {}


def dmat(kind, N):
    """samples of a series of the given parity (about 0, about pi) -> samples of its derivative d/dxi"""
    if (kind, N) not in _D:
        o, f = KIND[kind]
        n = np.arange(N) + o
        a = (np.arange(N) + 0.5) * np.pi / N
        c, s = np.cos(np.outer(a, n)), np.sin(np.outer(a, n))
        M, dM = (c, -s * n) if f == "c" else (s, c * n)
        _D[kind, N] = np.linalg.solve(M.T, dM.T).T
    return _D[kind, N]


def dtime(Nt, T, anti):
    """derivative matrix for functions with period T (Nt odd) or antiperiodic over T (Nt even)"""
    i = np.arange(Nt)
    d = i[:, None] - i[None]
    with np.errstate(divide="ignore", invalid="ignore"):
        D = np.pi / T * (-1.0) ** d / np.sin(np.pi * d / Nt)
    D[i, i] = 0.0
    assert Nt % 2 == (0 if anti else 1)
    return D


def freqs(Nt, T, anti):
    k = np.fft.fftfreq(Nt, 1 / Nt)
    return 2 * np.pi / T * (k + (0.5 if anti else 0.0))


def gmres(op, prec, b, tol=1e-9, maxit=160):
    """right-preconditioned GMRES without restart; returns x and the relative residual"""
    nb = np.linalg.norm(b)
    if nb == 0:
        return np.zeros_like(b), 0.0, 0
    V, Z = [b / nb], []
    H = np.zeros((maxit + 1, maxit))
    cs, sn, g = np.zeros(maxit), np.zeros(maxit), np.zeros(maxit + 1)
    g[0] = nb
    for j in range(maxit):
        z = prec(V[j])
        w = op(z)
        Z.append(z)
        Vm = np.array(V)
        for _ in range(2):
            c = Vm @ w
            w = w - c @ Vm
            H[:j + 1, j] += c
        H[j + 1, j] = np.linalg.norm(w)
        V.append(w / max(H[j + 1, j], 1e-300))
        for i in range(j):
            H[i, j], H[i + 1, j] = cs[i] * H[i, j] + sn[i] * H[i + 1, j], -sn[i] * H[i, j] + cs[i] * H[i + 1, j]
        r = math.hypot(H[j, j], H[j + 1, j])
        cs[j], sn[j] = H[j, j] / r, H[j + 1, j] / r
        H[j, j], H[j + 1, j] = r, 0.0
        g[j + 1], g[j] = -sn[j] * g[j], cs[j] * g[j]
        if abs(g[j + 1]) < tol * nb:
            break
    y = sl.solve_triangular(H[:j + 1, :j + 1], g[:j + 1])
    return y @ np.array(Z), abs(g[j + 1]) / nb, j + 1


class Closed:
    def __init__(self, row, N=72, near=2.5, wm=14.0, Nt=13, kpump=2, f0=F0):
        """row as in tdg.py (geom mirror, closed); kpump: the pump's period is T0/kpump (2: 2-THz pump, 1: 1-THz clock); near: spacing at the steps in nm (roughly)"""
        self.row, self.N, self.Nt = row, N, Nt
        l1, l2, l3 = [v / LU for v in row["len"]]
        b0, b1, L = l1, l1 + l2, l1 + l2 + l3
        self.L, w = L, wm / LU
        ks = [b0, b1, -b0, -b1, 2 * L - b0, 2 * L - b1]
        G0 = lambda x: sum(np.tanh((x - b) / w) for b in ks)
        lam = lambda A: (lambda x: x + A * w * (G0(x) - G0(0.0)))
        # spacing at a step = (length measure / N) / (1 + A)   ->  A from the wanted spacing
        Sg = float(w * (G0(L) - G0(0.0)))
        A = max((L / N - near / LU) / max(near / LU - Sg / N, 1e-3 / LU), 0.0) if near / LU > Sg / N else 8.0
        A = min(A, 12.0)
        tot = lam(A)(L)
        xi = (np.arange(N) + 0.5) * np.pi / N
        x = np.interp(xi, lam(A)(np.linspace(0, L, 4001)) / tot * np.pi, np.linspace(0, L, 4001))
        for _ in range(4):                                                     # Newton to full accuracy
            f = lam(A)(x) / tot * np.pi - xi
            d = (1 + A * sum(1 / np.cosh((x - b) / w) ** 2 for b in ks)) / tot * np.pi
            x = x - f / d
        self.x, self.gx = x, (1 + A * sum(1 / np.cosh((x - b) / w) ** 2 for b in ks)) / tot * np.pi      # d xi / d x
        self.f0, self.w0, self.T0, self.kp, self.Tp = f0, 2 * math.pi * f0, 1 / f0, kpump, 1 / (kpump * f0)
        names = sorted({d[0] for d in row.get("dr", [])})
        assert row.get("kw", 0) > 0, "smooth step of K needed"
        self.hs, self.m, self.K, pots = coefficients(dict(row, gates=names), x, np.zeros_like(x))
        self.mK, self.im = self.m * self.K, 1 / self.m
        self.it, self.nup = 1 / row.get("tau", TAU), row.get("nu0", NU0) / TEE
        self.G = None
        if row.get("gc", 0.0):
            lc = row["lc"] / LU
            p = step(x + lc / 2) - step(x - lc / 2)
            self.G = row["gc"] * p / (2 * (p / self.gx * np.pi / N).sum())
        self.t = np.arange(Nt) * self.Tp / Nt
        self.pots = pots
        self.De = [self.gx[:, None] * dmat("cc", N), self.gx[:, None] * dmat("ss", N)]              # even state: derivative of h-like, q-like fields
        self.Do = [self.gx[:, None] * dmat("sc", N), self.gx[:, None] * dmat("cs", N)]              # odd wave
        self.Y = None

    def V(self, t, scale=1.0):
        v = np.zeros((self.N, len(t)))
        for e, k, a, ph, *_ in self.row.get("dr", []):
            v += scale * a * np.outer(self.pots[e], np.sin(k * self.w0 * t + math.radians(ph)))
        return v

    def coef(self, Y, V):
        h, q, P = Y
        Dh, Dq = self.De
        u = q / h
        return dict(h=h, u=u, ux=Dq @ u, phix=Dh @ (self.mK[:, None] * (h - self.hs[:, None]) - V))

    def F(self, Y, V):
        h, q, P = Y
        Dh, Dq = self.De
        u = q / h
        phi = self.mK[:, None] * (h - self.hs[:, None]) - V
        dh = -(Dq @ q)
        if self.G is not None:
            dh -= self.G[:, None] * phi
        dq = -(Dh @ (q * u - P)) - self.im[:, None] * h * (Dh @ phi) - q * self.it
        return np.stack([dh, dq, self.nup * h * (Dq @ u) - P / TEE])

    def lin(self, v, c, D):
        h1, q1, P1 = v
        Dh, Dq = D
        h, u = c["h"], c["u"]
        u1 = (q1 - u * h1) / h
        phi1 = self.mK[:, None] * h1
        dh = -(Dq @ q1)
        if self.G is not None:
            dh -= self.G[:, None] * phi1
        dq = -(Dh @ (2 * u * q1 - u * u * h1 - P1)) - self.im[:, None] * (h * (Dh @ phi1) + h1 * c["phix"]) - q1 * self.it
        return np.stack([dh, dq, self.nup * (h * (Dq @ u1) + h1 * c["ux"]) - P1 / TEE])

    def mean_matrix(self, c, D):
        """time average of the linear operator, 3N x 3N"""
        N = self.N
        Dh, Dq = D
        h, u = c["h"], c["u"]
        nt = h.shape[1]
        I = np.eye(N)
        M = np.zeros((3 * N, 3 * N))
        a, b, d = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
        if self.G is not None:
            M[a, a] = -np.diag(self.G * self.mK)
        M[a, b] = -Dq
        M[b, a] = Dh * (u * u).mean(1)[None] - (self.im * h.mean(1))[:, None] * Dh * self.mK[None] - np.diag(self.im * c["phix"].mean(1))
        M[b, b] = -2 * Dh * u.mean(1)[None] - self.it * I
        M[b, d] = Dh
        M[d, a] = self.nup * (-Dq * (h @ (u / h).T) / nt + np.diag(c["ux"].mean(1)))
        M[d, b] = self.nup * Dq * (h @ (1 / h).T) / nt
        M[d, d] = -I / TEE
        return M

    def prec(self, M, om, shift=0.0):
        """inverse of (d/dt + shift - M) in the frequency domain, frequencies om (all of them; the vectors are real in time)"""
        n = 3 * self.N
        inv = np.linalg.inv((1j * om + shift)[:, None, None] * np.eye(n) - M)
        return inv

    def solve(self, scale=1.0, Y0=None, tol=1e-9, maxnew=14, log=False):
        """periodic pumped state; Y [3, N, Nt]"""
        N, Nt = self.N, self.Nt
        Dt = dtime(Nt, self.Tp, False)
        om = freqs(Nt, self.Tp, False)
        V = self.V(self.t, scale)
        Y = Y0 if Y0 is not None else np.stack([np.repeat(self.hs[:, None], Nt, 1), np.zeros((N, Nt)), np.zeros((N, Nt))])
        nm = np.linalg.norm(self.hs) * math.sqrt(Nt)
        inv = None
        for it in range(maxnew):
            R = Y @ Dt.T - self.F(Y, V)
            r = np.linalg.norm(R) / nm
            if log:
                print("      newton %d: residual %.2e" % (it, r), flush=True)
            if not np.isfinite(r) or r > 1e4:
                return None
            if r < tol:
                self.Y = Y
                return Y
            c = self.coef(Y, V)
            if inv is None or it % 2 == 0:
                M = self.mean_matrix(c, self.De)
                M[:N, :N] -= 1e-10 * np.eye(N)
                pin = self._charge_fix()
                inv = self.prec(M - pin, om)
            op = lambda v: (lambda W: (W @ Dt.T - self.lin(W, c, self.De) + self._pin(W)).ravel())(v.reshape(3, N, Nt))
            pr = lambda v: self._apply(inv, v.reshape(3, N, Nt)).ravel()
            d, res, k = gmres(op, pr, -R.ravel(), tol=max(1e-3 * min(1.0, r / 1e-3), 1e-7))
            d = d.reshape(3, N, Nt)
            f = 1.0
            while (Y[0] + f * d[0]).min() < 0.05 and f > 0.02:
                f *= 0.5
            best = None
            for _ in range(6):                                                 # line search: the residual must fall
                Y1 = Y + f * d
                with np.errstate(all="ignore"):
                    r1 = np.linalg.norm(Y1 @ Dt.T - self.F(Y1, V)) / nm
                if np.isfinite(r1) and (best is None or r1 < best[0]):
                    best = (r1, Y1, f)
                if np.isfinite(r1) and r1 < (1 - 0.3 * f) * r:
                    break
                f *= 0.5
            if best is None:
                return None
            Y = best[1]
        return None

    def _charge_fix(self):
        """a closed cell keeps its charge: the mean density has no equation of its own; the condition 'change of the charge = 0' is added to the equation of h"""
        N = self.N
        if self.G is not None:
            return np.zeros((3 * N, 3 * N))
        w = np.pi / N / self.gx
        self.wq = w / w.sum()
        M = np.zeros((3 * N, 3 * N))
        M[:N, :N] = np.outer(np.ones(N), self.wq)
        return M

    def _pin(self, W):
        if self.G is not None:
            return 0.0
        o = np.zeros_like(W)
        o[0] = (self.wq @ W[0]).mean()                                         # mean over space and time
        return o

    def _apply(self, inv, W):
        X = np.fft.fft(W.reshape(3 * self.N, -1), axis=1)
        Y = np.einsum("kij,jk->ik", inv, X, optimize=True) if X.shape[1] < 4 else np.stack([inv[k] @ X[:, k] for k in range(X.shape[1])], 1)
        return np.fft.ifft(Y, axis=1).real.reshape(W.shape)

    def at(self, Y, Nt2):
        """state on another time grid (trigonometric interpolation)"""
        Nt = Y.shape[2]
        C = np.fft.fft(Y, axis=2) / Nt
        k = np.fft.fftfreq(Nt, 1 / Nt)
        t = np.arange(Nt2) / Nt2
        return (C @ np.exp(2j * np.pi * np.outer(k, t))).real

    def odd_rate(self, Y=None, scale=1.0, anti=True, Nt=None, nev=4, guess=0.05, tol=1e-7):
        """growth of the odd wave; anti: ansatz antiperiodic over the pump's period.  list of (rate per T0, turn per T0 in degrees), largest rate first"""
        Y = self.Y if Y is None else Y
        N = self.N
        Nt = Nt or (self.Nt + 1 if anti else self.Nt)
        t = np.arange(Nt) * self.Tp / Nt
        Y2 = self.at(Y, Nt)
        c = self.coef(Y2, self.V(t, scale))
        Dt = dtime(Nt, self.Tp, anti)
        om = freqs(Nt, self.Tp, anti)
        M = self.mean_matrix(c, self.Do)
        inv = self.prec(M, om, guess)
        n = 3 * N * Nt
        # antiperiodic functions: multiply by exp(-i pi t/T) before the FFT
        tw = np.exp(-1j * np.pi * np.arange(Nt) / Nt) if anti else np.ones(Nt)

        def pr(v):
            X = np.fft.fft(v.reshape(3 * N, Nt) * tw, axis=1)
            Z = np.stack([inv[k] @ X[:, k] for k in range(Nt)], 1)
            return (np.fft.ifft(Z, axis=1) * tw.conj()).real.ravel()
        op = lambda v: (lambda W: (W @ Dt.T + guess * W - self.lin(W, c, self.Do)).ravel())(v.reshape(3, N, Nt))
        self.its = []

        def solve(v):
            x, r, k = gmres(op, pr, np.asarray(v, float).ravel(), tol=tol)
            self.its.append((k, r))
            return x
        rng = np.random.default_rng(1)
        v0 = np.zeros((3, N, Nt))
        xi = self.x / self.L * np.pi / 2
        v0[0] = np.sin(xi)[:, None] * np.cos(self.w0 * t + 0.4)
        v0[1] = 0.6 * np.cos(xi)[:, None] * np.sin(self.w0 * t + 0.4)
        w, v = eigs(LinearOperator((n, n), matvec=solve, dtype=float), k=nev, which="LM", v0=v0.ravel(), ncv=max(3 * nev, 14), tol=1e-7)
        s = guess - 1 / w                                                      # (d/dt + guess - L)^-1 has the eigenvalue 1/(guess - s)
        k = np.argsort(-s.real)
        self.vec = v[:, k[0]].reshape(3, N, Nt)
        return [(float(s[i].real * self.T0), float(np.degrees(s[i].imag * self.T0))) for i in k]

    def speed(self, Y=None, fine=8):
        """largest |q/h| over space and time (finer in time by interpolation), place in nm"""
        Y = self.Y if Y is None else Y
        Z = self.at(Y, self.Nt * fine)
        u = np.abs(Z[1] / Z[0])
        i = np.unravel_index(u.argmax(), u.shape)
        return float(u[i]), float(self.x[i[0]] * LU), float(Z[0].min())

    def tail(self, Y=None):
        """how well the series are resolved: share of the highest quarter of the harmonics in space and in time in the density"""
        Y = self.Y if Y is None else Y
        d = Y[0] - self.hs[:, None]
        a = (np.arange(self.N) + 0.5) * np.pi / self.N
        c = np.linalg.solve(np.cos(np.outer(a, np.arange(self.N))), d)
        f = np.abs(np.fft.fft(d, axis=1))
        k = np.abs(np.fft.fftfreq(self.Nt, 1 / self.Nt))
        return float(np.abs(c[3 * self.N // 4:]).max() / np.abs(c).max()), float(f[:, k > 0.75 * k.max()].max() / f.max())


def pumped(row, scale=1.0, steps=(0.25, 0.5, 0.7, 0.85, 1.0), log=False, cell=None, **kw):
    """steady state at the full voltages by continuation (secant prediction, smaller steps where Newton fails); None if no state is found"""
    c = cell or Closed(row, **kw)
    s0, Y0, s1, Y1 = None, None, 0.0, None
    todo = [scale * s for s in steps]
    dmin = 0.02 * scale
    while todo:
        s = todo[0]
        G = Y1 if (Y0 is None or Y1 is None) else Y1 + (Y1 - Y0) * ((s - s1) / (s1 - s0))
        if G is not None and G[0].min() < 0.05:
            G = Y1
        Y = c.solve(s, G, log=log)
        if Y is None and G is not None and G is not Y1:
            Y = c.solve(s, Y1, log=log)
        if Y is None:
            if s - s1 < dmin:
                return c, None
            todo.insert(0, 0.5 * (s + s1))
            continue
        s0, Y0, s1, Y1 = s1, Y1, s, Y
        todo.pop(0)
    return c, Y1
