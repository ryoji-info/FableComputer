# -*- coding: utf-8 -*-
"""Made by make4.py from round 2's lin3.py on 24 December 2026: new are the strip read (density and rms with read="strip") and the answer to a weak clock (answer).
Linear cell at rest (both laws are the same there), own program: thermal noise of the read with the smoothing of the plan's 1.4, and the rate and frequency of the free waves.  Written 24 December 2026 from round 1's lin_noise.py.
Staggered grid (h and P in the middles of n cells, q on the faces), random sources at every place of loss, answer of the output at the frequency f by the adjoint equations.
Mean square per quadrature of the phasor over one carrier period = integral of S_y(f) w(f/f0) df, w(x) = sinc^2(x-1) + sinc^2(x+1).
Smoothing: each source field is unit white noise on the grid (4 sigma beyond each end), averaged with Gaussian weights of sum 1, times the local strength.
Output: the read of the plan's 1.5 at the wall (a = 0): y = (m K dh - (m/h_s) P)/(m K + (m/h_s) nu^ s); mirrored arm (right - left)/2.     Module only; the numbers of round 2 (lin3.json) come out of tests4.py lin."""
import json
import math
import os
import time

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import splu

import cell4 as M
from cell4 import F0, NU0, TEE, THETA1, VF2, ZU


class Lin:
    def __init__(self, cell, n, lev=None, gc=0.0, lc=0.0, kappa=0.0, R=0.0, tau=M.TAU["85"], sigma=15.0):
        mir = self.mir = cell.mirror; c = M.Cell(cell.kind, cell.lengths, cell.stack, N=2 * n, edge=cell.edge, strip=cell.strip, slit=cell.slit); self.c, self.tauv = c, tau          # its nodes are the faces (even) and the middles (odd) of n cells
        dx = self.dx = 2 * c.dx; self.n = n
        hs = np.ones(c.NN)
        for e, a in (lev or {}).items():
            hs = hs + a * c.W[e]
        m = np.sqrt(hs); K = c.K(hs); Gc = gc * c.contact(lc) if gc else np.zeros(c.NN); fc = lambda a: (a[1::2], a[::2])
        (hc, hf), (mc, mf), (Kc, _), (Gm, Gf) = fc(hs), fc(m), fc(K), fc(Gc); mK = mc * Kc; loss = 1 / tau + kappa * Gf * VF2 / (2 * mf)
        faces = np.arange(1, n) if mir else np.arange(0, n); nq = len(faces); ih = np.arange(n); iq = np.full(n + 1, -1); iq[faces] = n + np.arange(nq); ip = n + nq + np.arange(n); tot = 2 * n + nq
        I, J, V = [], [], []

        def put(i, j, v):
            i, j, v = np.broadcast_arrays(i, j, v); k = (np.asarray(j) >= 0) & (np.asarray(i) >= 0); I.append(i[k]); J.append(j[k]); V.append(v[k])
        put(ih, iq[1:], -1 / dx); put(ih, iq[:-1], 1 / dx); put(ih, ih, -Gm * mK)
        f = faces[faces > 0]; a = hf[f] / mf[f] / dx
        put(iq[f], f, -a * mK[f]); put(iq[f], f - 1, a * mK[f - 1]); put(iq[f], ip[f], 1 / dx); put(iq[f], ip[f - 1], -1 / dx); put(iq[faces], iq[faces], -loss[faces])
        strength = np.zeros(tot); strength[ih] = np.sqrt(Gm); strength[iq[faces]] = np.sqrt(hf[faces] / mf[faces] * loss[faces]); self.extra = np.zeros(tot)
        half = np.ones(tot)
        if not mir:                                                   # half cell at the source end: phi(0) = - Zs q0 + v, stress zero
            a0 = hf[0] / mf[0] / (dx / 2); Zs = R / ZU; put(iq[0], 0, -a0 * mK[0]); put(iq[0], ip[0], 1 / (dx / 2)); put(iq[0], iq[0], -a0 * Zs); self.extra[iq[0]] = 2 * Zs * a0 ** 2
            if sigma <= 0:
                half[iq[0]] = 2.0
        put(ip, iq[1:], NU0 * hc / hf[1:] / dx / TEE); put(ip, iq[:-1], -NU0 * hc / hf[:-1] / dx / TEE); put(ip, ip, -1 / TEE)
        sP = np.sqrt(NU0 * hc / mc) / TEE; xc = c.x[1::2] * M.LU
        if not mir:
            sP = np.where(xc < M.CLEAR, 0.0, sP)
        strength[ip] = sP
        self.A = sp.csc_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), shape=(tot, tot)); self.tot = tot
        self.groups = [(ih, strength[ih]), (iq[faces], strength[iq[faces]]), (ip, strength[ip])]; self.half = half
        w = np.ones(1) if sigma <= 0 else None
        if sigma > 0:
            k = np.arange(int(math.ceil(4 * sigma / (dx * M.LU))) + 1); w = np.exp(-0.5 * (k * dx * M.LU / sigma) ** 2); w = np.concatenate([w[:0:-1], w]); w = w / w.sum()
        self.w = w; self.ends = [(n - 1, 0.5 if mir else 1.0)] + ([(0, -0.5)] if mir else []); self.mK, self.mc, self.hc, self.ip, self.ih, self.iq, self.faces = mK, mc, hc, ip, ih, iq, faces
        self.Gm, self.af, self.f = Gm, a, f                           # for the answer to a voltage
        self.over = np.clip((np.abs(c.x[1::2]) + dx / 2 - (c.L - c.strip / M.LU)) / dx, 0, 1) if c.strip > 0 else None          # share of each cell under a strip

    def out(self, s, read="wall"):
        """the read as a row vector on the state (dh in the cells, q on the faces, P in the cells), without the part of the voltage"""
        c = np.zeros(self.tot, complex)
        if read == "strip":                                           # mean of h - h_s over the last 60 nm, odd part of the two ends
            w = self.over * np.where(self.c.x[1::2] > 0, 0.5, -0.5) * self.dx / (self.c.strip / M.LU); c[self.ih] = w
            return c
        for e, g in self.ends:
            b = self.mc[e] / self.hc[e]; den = self.mK[e] + b * M.nuh(s) * s; c[e] += g * self.mK[e] / den; c[self.ip[e]] -= g * b / den
        return c

    def answer(self, fast, read="wall", f=F0):
        """phasor of the read (y = Im(Z exp(i w t))) under a steady weak clock: fast {electrode: a}, form V"""
        s = 2j * math.pi * f; V = sum(a * self.c.W[e][1::2] * self.c.share(e)[1::2] * self.c.KS1 for e, a in fast.items()); b = np.zeros(self.tot, complex)
        b[self.ih] = self.Gm * V; b[self.iq[self.f]] = self.af * (V[self.f] - V[self.f - 1]); x = splu((s * sp.identity(self.tot, format="csc") - self.A).tocsc()).solve(b); y = self.out(s, read) @ x
        if read == "wall":                                            # the voltage at the wall: V(t) = m K dh - V - (m/h_s) P and a = V/(m K) in the read of plan 2, 1.5
            for e, g in self.ends:
                k = self.mc[e] / self.hc[e] * M.nuh(s) * s; y -= g * V[e] * (1 + k / self.mK[e]) / (self.mK[e] + k)
        return complex(y)

    def density(self, freqs, read="wall"):
        """one-sided spectral density of the read, per unit theta"""
        E = sp.identity(self.tot, format="csc"); out = np.zeros(len(freqs))
        for k, fr in enumerate(freqs):
            s = 2j * math.pi * fr; c = self.out(s, read)
            lam = splu((s * E - self.A).T.tocsc()).solve(c); q = 0.0
            for i, st in self.groups:
                v = lam[i] * st
                q += np.sum(np.abs(v) ** 2 * self.half[i]) if len(self.w) == 1 else np.sum(np.abs(np.convolve(v, self.w)) ** 2)
            out[k] = 2 * (2 * q / self.dx + np.sum(np.abs(lam) ** 2 * self.extra))
        return out

    def rms(self, X=40.0, W=1.0, read="wall"):
        """rms per quadrature of the read, for a cell W um wide at noise scale 1"""
        xs, ws = [], []
        for a, b, k in [(1e-4, 0.1, 8), (0.1, 0.5, 12)] + [(0.5 + 0.25 * i, 0.75 + 0.25 * i, 10) for i in range(14)] + [(4 + 0.5 * i, 4.5 + 0.5 * i, 6) for i in range(int(2 * (X - 4)))]:
            x, w = np.polynomial.legendre.leggauss(k); xs.append(a + (b - a) * (x + 1) / 2); ws.append(w * (b - a) / 2)
        x, w = np.concatenate(xs), np.concatenate(ws); S = self.density(x * F0, read)
        return math.sqrt(THETA1 / W * F0 * (np.sum(w * S * (np.sinc(x - 1) ** 2 + np.sinc(x + 1) ** 2)) + S[-1] / (math.pi ** 2 * X)))

    def modes(self, k=4):
        """free waves with a frequency, least damped first: list of (rate per ps, THz, "odd" | "even" of h about the middle)"""
        l, v = np.linalg.eig(self.A.toarray()); o = np.argsort(-l.real); out = []
        for i in o:
            if l[i].imag > 1e-6:
                h = v[:self.n, i]; out.append((float(l[i].real / M.PS), float(l[i].imag / (2 * math.pi) / M.F0), "odd" if np.abs(h + h[::-1]).max() < 1e-6 * np.abs(h).max() else "even" if np.abs(h - h[::-1]).max() < 1e-6 * np.abs(h).max() else "-"))
                if len(out) == k:
                    break
        return out
