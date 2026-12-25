# -*- coding: utf-8 -*-
"""noise_rest3.py - thermal noise of the read of an arm at rest (no clock), own linear calculation in the frequency domain.
Starting point: noise_rest.py of round 2's recount (nothing of the driver's in it). New: the width of the arm (strength theta / W, contact g_c = 0.5279 W0/W),
levels between the bits, and the strip read of plan 3, 1.4 (mean of h - h_s over the last 60 nm; no term for the stress).

  s e + q_x = - G_c m K e + I,   s q + (h_s/m) (m K e)_x - P_x = - (1/tau + Gamma) q + F,   (1 + s tau_ee) P = nu0 h_s (q/h_s)_x + tau_ee R
  strengths: F 2 theta (1/tau + Gamma) h_s/m,  R 2 theta nu0 (h_s/m)/tau_ee^2,  I 2 theta G_c;  white in x and t, smoothed in x with 15 nm, held for 8 steps in t
Result: root mean square per quadrature, for the real width."""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LU, F0, NU0, TEE, VF = 576.62, 0.247350, 0.01544, 0.3356, 0.42896
OM, TCAR = 2 * math.pi * F0, 1 / F0
WE = 10.0 / (2 * math.atanh(0.8))
G10 = 9.343570619760712
THETA1 = 8.3207e-6
DT = TCAR / 800
TH, NREC = 8 * DT, 400
B0, B1, LL = 240.0, 300.0, 385.0
TAU = {0.85: 3.4359, 0.40: 1.6169}


def s_of(g):
    return (1 + g) / np.sqrt(1 + 2 * g)


def Kc(hs, g):
    return (s_of(g * np.sqrt(hs)) / s_of(G10)) ** 2 / hs


class Rest:
    def __init__(self, lam, ratio, tau, N=770):
        self.N, self.d = N, 2 * LL / N
        self.xf, self.xc = -LL + self.d * np.arange(N + 1), -LL + self.d * (np.arange(N) + 0.5)
        self.si, self.so = -0.20 + 1.20 * lam, 1.00 - 0.80 * lam
        self.gc, self.tau, self.ratio = 0.5279 / ratio, tau, ratio
        self.f, self.c = self.at(self.xf), self.at(self.xc)

    def at(self, x):
        t, ax = (lambda v: np.tanh(v / WE)), np.abs(x)
        hs = 1 + self.si * 0.5 * (1 - t(ax - B0)) + self.so * 0.5 * (1 + t(ax - B1))
        gap = 0.5 * (t(ax - B0) - t(ax - B1))
        KS, KG = Kc(hs, G10 * 0.25), Kc(hs, G10 / 3.0)
        K, m = KS + (KG - KS) * gap, np.sqrt(hs)
        Gc = self.gc * 0.5 * (t(x + 80.0) - t(x - 80.0)) / (160.0 / LU)
        return dict(hs=hs, m=m, K=K, mK=m * K, Gc=Gc, Ga=0.45 * Gc * VF ** 2 / (2 * m))


def spectrum(r, w, read, sigma=15.0):
    """two-sided spectral density of the odd read before the division by the wall's stiffness; theta of 1 um"""
    N, dx, f, c = r.N, r.d / LU, r.f, r.c
    s = 1j * np.asarray(w)[:, None]
    pe = 1 / (1 + s * TEE)
    ce = 1 / (s + c["Gc"] * c["mK"])
    af = f["hs"] / f["m"]
    Phi = c["mK"][None] * ce
    nui = NU0 * c["hs"][None] * pe
    lo, di, up = np.zeros((len(w), N + 1), complex), np.ones((len(w), N + 1), complex), np.zeros((len(w), N + 1), complex)
    j = np.arange(1, N)
    fr = 1 / r.tau + f["Ga"]
    di[:, j] = s + fr[j] + af[j] * (Phi[:, j] + Phi[:, j - 1]) / dx ** 2 + (nui[:, j] + nui[:, j - 1]) / f["hs"][j] / dx ** 2
    up[:, j] = -af[j] * Phi[:, j] / dx ** 2 - nui[:, j] / f["hs"][j + 1] / dx ** 2
    lo[:, j] = -af[j] * Phi[:, j - 1] / dx ** 2 - nui[:, j - 1] / f["hs"][j - 1] / dx ** 2
    C, dI, dR = np.zeros((len(w), N + 1), complex), np.zeros((len(w), N), complex), np.zeros((len(w), N), complex)
    if read == "wall":
        for cell, sign in ((N - 1, 0.5), (0, -0.5)):                       # V = m K e - (m/h_s) P at the wall cell
            mh = c["m"][cell] / c["hs"][cell]
            C[:, cell] += sign * (Phi[:, cell] / dx + mh * nui[:, cell] / f["hs"][cell] / dx)
            C[:, cell + 1] += sign * (-Phi[:, cell] / dx - mh * nui[:, cell] / f["hs"][cell + 1] / dx)
            dI[:, cell] += sign * Phi[:, cell]
            dR[:, cell] += -sign * mh * TEE * pe[:, 0]
    else:                                                                  # mean of e over the last 60 nm of each end
        lo_, hi_ = r.xc - r.d / 2, r.xc + r.d / 2
        wr = np.clip(np.minimum(hi_, LL) - np.maximum(lo_, LL - 60.0), 0, None) / 60.0
        g = 0.5 * (wr - wr[::-1])
        for cell in np.nonzero(g)[0]:
            C[:, cell] += g[cell] * ce[:, cell] / dx
            C[:, cell + 1] -= g[cell] * ce[:, cell] / dx
            dI[:, cell] += g[cell] * ce[:, cell]
    C[:, 0] = C[:, N] = 0
    a_, b_, c_ = np.zeros_like(lo), di.copy(), np.zeros_like(up)
    a_[:, 1:], c_[:, :-1] = up[:, :-1], lo[:, 1:]
    y = C.copy()
    for k in range(1, N + 1):
        m_ = a_[:, k] / b_[:, k - 1]
        b_[:, k] -= m_ * c_[:, k - 1]
        y[:, k] -= m_ * y[:, k - 1]
    la = np.zeros_like(y)
    la[:, N] = y[:, N] / b_[:, N]
    for k in range(N - 1, -1, -1):
        la[:, k] = (y[:, k] - c_[:, k] * la[:, k + 1]) / b_[:, k]
    la[:, 0] = la[:, N] = 0
    l1, l2 = la * af[None] / dx, la / dx
    TI = dI + Phi * (-l1[:, :-1] + l1[:, 1:])
    TR = dR + TEE * pe * (l2[:, :-1] - l2[:, 1:])
    tot = 0
    for T, amp, x, ends in ((la, np.sqrt(2 * THETA1 * fr * f["hs"] / f["m"]), r.xf, True), (TR, np.sqrt(2 * THETA1 * NU0 * c["hs"] / c["m"]) / TEE, r.xc, False), (TI, np.sqrt(2 * THETA1 * c["Gc"]), r.xc, False)):
        v = T * amp[None]
        D = np.exp(-0.5 * ((x[:, None] - x[None]) / (math.sqrt(2) * sigma)) ** 2) / (math.sqrt(2 * math.pi) * math.sqrt(2) * sigma / LU)
        tot = tot + np.real(np.einsum("wi,wi->w", v.conj(), v @ D))
    return tot


def rms_read(r, read, wmax=30.0, dw=0.02):
    w = np.arange(-wmax, wmax + dw / 2, dw)
    pos = np.abs(w[w >= -1e-12])
    S = np.concatenate([spectrum(r, pos[k:k + 100], read) for k in range(0, len(pos), 100)]) * np.sinc(pos * TH / 2 / math.pi) ** 2
    t = (np.arange(NREC) - NREC) * 2 * DT
    Wm = np.exp(1j * np.outer(w - OM, t)).mean(1)
    zz = 4 * (np.interp(np.abs(w), pos, S) * np.abs(Wm) ** 2).sum() * dw / (2 * math.pi)
    s = 1j * OM
    e = {k: v[-1] for k, v in r.f.items()}
    d = e["mK"] + e["m"] / e["hs"] * NU0 / (1 + s * TEE) * s if read == "wall" else 1.0
    return math.sqrt(zz / 2) / abs(d) / math.sqrt(0.686 * r.ratio)


if __name__ == "__main__":
    print("noise_rest3.py", time.strftime("%H:%M:%S"), flush=True)
    out = []
    for read in ("wall", "strip"):
        for fr in (0.85, 0.40):
            for ratio in (1.0, 0.7912, 1.2088):
                row = [rms_read(Rest(lam, ratio, TAU[fr]), read) for lam in (0.0, 0.25, 0.5, 0.75, 1.0)]
                out.append(dict(read=read, friction=fr, W_over_W0=ratio, lam=[0.0, 0.25, 0.5, 0.75, 1.0], rms=row))
                std = [o for o in out if (o["read"], o["friction"], o["W_over_W0"]) == (read, fr, 1.0)][0]["rms"]
                print("%-5s %.2f ps W/W0 %.4f: rms per quadrature at lambda 0, 0.25, 0.5, 0.75, 1: %s; over the standard arm %s (sqrt(W0/W) = %.4f)  %s" % (
                    read, fr, ratio, " ".join("%.6f" % x for x in row), " ".join("%.4f" % (x / y) for x, y in zip(row, std)), 1 / math.sqrt(ratio), time.strftime("%H:%M:%S")), flush=True)
                json.dump(out, open(os.path.join(HERE, "noise_rest3.json"), "w"), indent=1)
    # grid
    for read in ("wall", "strip"):
        a, b = rms_read(Rest(0.0, 1.0, TAU[0.85], N=770), read), rms_read(Rest(0.0, 1.0, TAU[0.85], N=1540), read)
        print("%s, bit 0, 0.85 ps: 770 cells %.6f, 1540 cells %.6f" % (read, a, b), flush=True)
    print("done", time.strftime("%H:%M:%S"))
