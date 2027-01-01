# -*- coding: utf-8 -*-
"""seqlib.py (lane pump, Part VIII): a pair that decides again and again, one seed per decision (Part IV's circuit; engines as in pumplib).
Decision k lasts from k T to (k + 1) T.  Its supply (with the pump) rises over E, centred at k T + tr0, and falls over Eoff, centred at (k + 1) T - off + tr0, so the pair is off for 'off' ps between two decisions.
The seed S[k] stands from k T to (k + 1) T; seeds change into each other over 1.5 ps around k T, that is while the pair is off.
The phasor is taken over the carrier period that ends at (k + 1) T - off + tr0 - Eoff / 2 - 0.2 (just before the supply falls).
"""
import math

import numpy as np

import pairfast as pf
import pumplib as pl

W, FD = pf.W, pf.FD
SLOT = 14.49


def seq_case(**k):
    c = dict(V=0.94, p=0.25, th=0.25 * math.pi, E=3.0, Eoff=3.0, off=3.62, tr0=2.0, T=SLOT, m=1.0)
    c.update(k)
    return c


def window(c, t, n):
    k = math.floor(t / c["T"])
    w = 0.0
    for q in (k - 1, k, k + 1):
        if 0 <= q < n:
            a, b = q * c["T"] + c["tr0"], (q + 1) * c["T"] - c["off"] + c["tr0"]
            w += pf.edge(t, a, c["E"]) - pf.edge(t, b, c["Eoff"])
    return w


def run_seq(c, S, noise=1.0, engine="fast", seed=1, dt=None, energy=False, thskip=None, **cell):
    """S [decisions, runs] complex, mA of the strip.  returns z [decisions, runs] (V), and the energy of the supply per decision (fJ, mean over the runs) if asked"""
    S = np.asarray(S, complex)
    n, B = S.shape
    m = c["m"]
    fast = engine == "fast"
    dt = dt or (0.005 if fast else 0.0025)
    nz = np.asarray(noise, float) * m
    p = pf.Pair(B, dt=dt, noise=nz, seed=seed, **cell) if fast else pl.P4Wrap(B, dt=dt, noise=nz, seed=seed, **cell)
    A, Q = S.real * m, S.imag * m
    per = 1 / FD
    z = np.zeros((n, B), complex)
    cnt = np.zeros(n)
    en = np.zeros(n)
    ch = np.zeros(n)
    steps = int(round(n * c["T"] / dt))
    rd = [(k + 1) * c["T"] - c["off"] + c["tr0"] - c["Eoff"] / 2 - 0.2 for k in range(n)]
    for i in range(steps):
        tm = (i + 0.5) * dt if fast else (i + 1) * dt
        k = min(int(tm / c["T"]), n - 1)
        x = tm - k * c["T"]
        a, q = A[k], Q[k]
        if x < 0.75 and k > 0:
            f = 0.5 + 0.5 * math.sin(math.pi * x / 1.5)
            a, q = f * a + (1 - f) * A[k - 1], f * q + (1 - f) * Q[k - 1]
        elif x > c["T"] - 0.75 and k < n - 1:
            f = 0.5 + 0.5 * math.sin(math.pi * (c["T"] - x) / 1.5)
            a, q = f * a + (1 - f) * A[k + 1], f * q + (1 - f) * Q[k + 1]
        v = c["V"] * window(c, tm, n) * (1 + c["p"] * math.cos(2 * W * tm + c["th"]))
        s = a * math.cos(W * tm) - q * math.sin(W * tm)
        if fast:
            p.step(v, s)
        else:
            p.f.step(np.full((B, 1), v), s.reshape(B, 1, 1) * pl.HALF)
        t = (i + 1) * dt
        if energy:
            iv = p.i_supply(c["V"] * window(c, t, n) * (1 + c["p"] * math.cos(2 * W * t + c["th"])))
            en[k] += float(np.mean(iv)) * v * dt
            ch[k] += float(np.mean(iv)) * dt
        r = rd[k]
        if r - per < t <= r + 1e-9:
            z[k] += p.odd() * np.exp(-1j * W * t)
            cnt[k] += 1
    z = 2 * z / cnt[:, None]
    if energy:
        return z, en / m, ch / m
    return z


def axis_seq(c, phi0_deg, engine="fast", **cell):
    """phasors of 'plus' in each of three decisions without noise; the last one is the axis (slots are not whole carrier periods, so each decision has its own phase against exp(i w t): the demodulation takes that out)"""
    S = 0.4 / c["m"] * np.exp(1j * math.radians(phi0_deg)) * np.ones((3, 1))
    return run_seq(c, S, noise=0.0, engine=engine, **cell)[:, 0]
