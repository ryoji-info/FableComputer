# -*- coding: utf-8 -*-
"""Nonlinear kinetic run of whole mirrored arms, many rows at once.  Same equation and same numerics as kin_nl.py (its text says what is solved); 23 December 2026.
New here: every row has its own levels (the same bit in both halves, as in the plan), its own clock, and its own momentum loss under the side contact;
the output is the plan's: y = [y(+L) - y(-L)]/2 with y = n - n_asked at the end, and the 2-THz part of the density at the middle and at the ends;
an optional second drive at twice the clock on the S gates (inner +, outer -), and an optional seed.
Units: nm, ps, density in units of the rest density, speed in units of v_F.  Zero temperature."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from kin_nl import face

V, GS, GG = ka.VF, ka.G_S, ka.G_G


class Arms:
    def __init__(self, rows, lengths, scale=1.0, lc=0.0, rc=150.0, W=686.0, dx=4.0, M=24, tau=ka.TAU, tee=ka.TEE, edge=10.0):
        """rows: list of dict(si, so, A, X) : levels, clock amplitude, momentum loss under the contact (1/ps)"""
        a, g, o = [v * scale for v in lengths]
        L = a + g + o
        N = int(round(2 * L / dx / 2)) * 2
        self.dx = dx = 2 * L / N
        self.x = x = (np.arange(N) + 0.5) * dx - L
        self.M = M
        th = (np.arange(M) + 0.5) * math.pi / M
        self.c, self.dth = np.cos(th), math.pi / M
        self.sf = np.sin(np.arange(1, M) * math.pi / M)
        we = edge / 2 / math.atanh(0.8)
        r = np.abs(x)
        self.in_s = in_s = 0.5 * (1 - np.tanh((r - a) / we))
        self.in_o = in_o = 0.5 * (1 + np.tanh((r - a - g) / we))
        self.G = GG + (GS - GG) * (in_s + in_o)
        self.uclk = -(1 + GS) / 2 * (4 / 3 - (in_s + in_o) / 3) * np.tanh(x / we)
        self.upump = -(1 + GS) / 2 * (in_s - in_o)
        self.neq = np.array([1 + q["si"] * in_s + q["so"] * in_o for q in rows])
        self.A = np.array([[q["A"]] for q in rows])
        self.AP = np.array([[q.get("AP", 0.0)] for q in rows])
        self.npl = self.neq + 2 / self.G * (np.sqrt(self.neq) - 1)
        self.gee, self.gam = 1 / tee, 1 / tau
        w = np.clip((lc * scale / 2 - r) / dx + 0.5, 0, 1)                   # share of the grid cell under the contact
        D1 = 2 * math.sqrt(math.pi * 1e16) / (math.pi * ka.HBAR * 1e6)
        g1 = 2 / (rc * 1e-6 * W * 1e-9 * ka.E ** 2 * D1) * 1e-12 if lc > 0 else 0.0
        self.gc = w * g1 / np.sqrt(self.neq)
        self.Xc = w[None] * np.array([[q.get("X", 0.0)] for q in rows])
        self.w = np.repeat((self.neq / 2)[:, :, None], M, axis=2)
        self.b = np.zeros(self.neq.shape)
        self.dt = 0.45 * dx / V
        self.t = 0.0

    def drive(self, t):
        e = self.env(t)
        return self.A * e * math.sin(self.om * (t - self.T_on)), self.AP * e * math.sin(2 * self.om * (t - self.T_on) + self.php)

    def rhs(self, w, t):
        ck, pu = self.drive(t)
        n = 2 * w.mean(axis=2)
        u = self.G / 2 * (n - self.npl) + self.uclk * ck + self.upump * pu
        ue = np.concatenate([u[:, :1], u, u[:, -1:]], axis=1)
        f = -V * (ue[:, 2:] - ue[:, :-2]) / (2 * self.dx)
        B, N, M = w.shape
        E = np.empty((B, N + 4, M))
        E[:, 2:-2] = w
        E[:, 1], E[:, 0] = w[:, 0, ::-1], w[:, 1, ::-1]
        E[:, -2], E[:, -1] = w[:, -1, ::-1], w[:, -2, ::-1]
        h = M // 2
        Fl = np.empty((B, N + 1, M))
        Fl[:, :, :h] = face(E[:, 0:-3, :h], E[:, 1:-2, :h], E[:, 2:-1, :h])
        Fl[:, :, h:] = face(E[:, 3:, h:], E[:, 2:-1, h:], E[:, 1:-2, h:])
        Fl *= V * self.c
        out = -(Fl[:, 1:] - Fl[:, :-1]) / self.dx
        T = np.empty((B, N, M + 2))
        T[:, :, 1:-1] = w
        T[:, :, 0], T[:, :, -1] = w[:, :, 0], w[:, :, -1]
        up = f[:, :, None] < 0
        vl = face(T[:, :, 0:-3], T[:, :, 1:-2], T[:, :, 2:-1])
        vr = face(T[:, :, 3:], T[:, :, 2:-1], T[:, :, 1:-2])
        PF = np.sqrt(2 * np.maximum(np.where(up, vl, vr), 1e-9))
        G = np.zeros((B, N, M + 1))
        G[:, :, 1:-1] = -f[:, :, None] * self.sf * PF
        out -= (G[:, :, 1:] - G[:, :, :-1]) / self.dth
        cP = self.c * np.sqrt(2 * w)
        s1 = (cP * w).mean(axis=2)
        b = self.b
        for _ in range(2):
            d = 1 - b[:, :, None] * self.c
            we = n[:, :, None] / 2 * (1 - b[:, :, None] ** 2) ** 1.5 / d ** 2
            r = s1 - (cP * we).mean(axis=2)
            dr = (cP * we * (2 * self.c / d - 3 * b[:, :, None] / (1 - b[:, :, None] ** 2))).mean(axis=2)
            b = np.clip(b + r / dr, -0.95, 0.95)
        self.b = b
        d = 1 - b[:, :, None] * self.c
        we = n[:, :, None] / 2 * (1 - b[:, :, None] ** 2) ** 1.5 / d ** 2
        out += self.gee * (we - w)
        out += (self.gam + self.Xc)[..., None] * (n[:, :, None] / 2 - w)
        out += (self.gc * (np.maximum(1 - u, 0) ** 2 / 2 - n / 2))[:, :, None]
        return out, n

    def step(self):
        w, t, dt = self.w, self.t, self.dt
        k, n = self.rhs(w, t)
        w1 = w + dt * k
        k, _ = self.rhs(w1, t + dt)
        w2 = 0.75 * w + 0.25 * (w1 + dt * k)
        k, _ = self.rhs(w2, t + dt / 2)
        self.w = np.maximum(w / 3 + 2 / 3 * (w2 + dt * k), 1e-9)
        self.t = t + dt
        return n

    def ref(self, t):
        """density that the gates ask for at the two ends"""
        ck, pu = self.drive(t)
        out = []
        for i in (0, -1):
            g = self.G[i] / 2
            rh = 1 + g * self.npl[:, i] - self.uclk[i] * ck[:, 0] - self.upump[i] * pu[:, 0]
            out.append(((-1 + np.sqrt(1 + 4 * g * rh)) / (2 * g)) ** 2)
        return np.array(out)

    def run(self, T_on=0.5, rise=1.5, T_end=11.0, f=1.0, periods=2, php=0.0, seed=0.0, trace=None):
        self.om, self.T_on, self.php = 2 * math.pi * f, T_on, php

        def env(t):
            s = min(max((t - T_on) / rise, 0.0), 1.0)
            return s * s * (3 - 2 * s)
        self.env = env
        if seed:                                                             # small odd wave of the density
            self.w = self.w * (1 + seed * np.sin(math.pi * self.x / 2 / self.x[-1]))[None, :, None]
        per = 1 / f
        k = int(math.ceil(per / self.dt))
        self.dt = per / k
        ns, nwin = int(round((T_end - self.t) / self.dt)), periods * k
        B, N = self.neq.shape
        ys, hs, ts = [], [], []
        bm, nmn, nmx, where = np.zeros(B), np.full(B, 9.0), np.zeros(B), np.zeros(B)
        for s in range(ns):
            t = self.t
            n = self.step()
            if trace is not None:
                trace(t, n)
            if s >= ns - nwin:
                r = self.ref(t)
                ys.append(((n[:, -1] - r[1]) - (n[:, 0] - r[0])) / 2)
                hs.append(np.stack([(n[:, N // 2 - 1] + n[:, N // 2]) / 2, (n[:, 0] + n[:, -1]) / 2, (n[:, -1] - n[:, 0]) / 2], 1))
                ts.append(t)
            if s % 10 == 0:
                q = np.abs((2 * self.w * self.c).mean(axis=2) / (2 * self.w.mean(axis=2)))
                m = q.max(1)
                where = np.where(m > bm, np.abs(self.x[q.argmax(1)]), where)
                bm = np.maximum(bm, m)
                nmn, nmx = np.minimum(nmn, n.min(1)), np.maximum(nmx, n.max(1))
                if not np.all(np.isfinite(bm)):
                    raise RuntimeError("run failed at t = %.2f ps" % t)
        ys, hs, ts = np.array(ys), np.array(hs), np.array(ts)
        om = self.om
        e1 = np.exp(1j * om * (ts - T_on))
        # clock sin = Re( i exp(-i w t) ): the answer per clock z has y = Re( z A i exp(-i w t) )
        z = -2j * (ys * e1[:, None]).mean(0)
        half = len(ts) // 2
        za = -2j * (ys[:half] * e1[:half, None]).mean(0)
        z3 = 2 * (ys * (e1 ** 3)[:, None]).mean(0)
        h2 = 2 * (hs * (e1 ** 2)[:, None, None]).mean(0)                      # 2-THz part: middle, ends (even part), ends (odd part)
        h1 = -2j * (hs * e1[:, None, None]).mean(0)
        return dict(z=z, drift=np.abs(z - za), z3=z3, h1=h1, h2=h2, h0=hs.mean(0), bmax=bm, where=where, nmin=nmn, nmax=nmx)
