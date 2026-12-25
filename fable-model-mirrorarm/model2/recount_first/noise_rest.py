# -*- coding: utf-8 -*-
"""noise_rest.py - step 5: the thermal noise of the read at rest, own linear calculation in the frequency domain (nothing of the driver's is imported).

Fields of a sheet at rest: e = h - h_s, q, P with exp(s t), s = i w (PLAN2 1.1, 1.2, linear; the same for both laws):
    s e + q_x = - G_c m K e + I
    s q + (h_s/m) (m K e)_x - P_x = - (1/tau + Gamma) q + F
    (1 + s tau_ee) P = nu0 h_s (q/h_s)_x + tau_ee R
Strengths (fluctuation and dissipation at 353 K; white in x and t before the smoothing), theta = k_B T/(n0 LU W m0 SU^2):
    F: 2 theta (1/tau + Gamma) h_s/m      R: 2 theta nu0 (h_s/m)/tau_ee^2      I: 2 theta G_c
Every field: unit white noise, smoothed in x with a Gaussian of 15 nm, then times the local strength; R = 0 on the walls; held for Th in time.
Grid: staggered (e, P in the cells, q on the faces), closed ends q = 0; quarter cell: e = 0 at the source end.
Read: y = [phasor of V]/(m K + (m/h_s) nu^ s0), V = m K e - (m/h_s) P at the wall, over one carrier period (sum over the stored records), odd part of the two ends.
Mean square per quadrature = <|Z|^2>/2 = 2 int dw/2pi S_V(w) |W(w - w0)|^2."""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
M2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LU, F0, NU0, TEE, VF, ZU = 576.62, 0.247350, 0.01544, 0.3356, 0.42896, 169.75
W0 = 2 * math.pi * F0
TCAR = 1 / F0
WEDGE = 10.0 / (2 * math.atanh(0.8))
G10 = 9.343570619760712
kB, hbar, vF, n0, TK = 1.380649e-23, 1.054571817e-34, 1.0e6, 1.0e16, 353.0
SU = LU * 1e-9 / (0.24735e-12)
M0 = hbar * math.sqrt(math.pi * n0) / vF
THETA1 = kB * TK / (n0 * LU * 1e-9 * 1e-6 * M0 * SU ** 2)                         # W = 1 um
DT = TCAR / 800                                                                   # time step of the rows
TH = 8 * DT                                                                       # a random number is held for 8 steps
NREC = 400                                                                        # records per carrier period (every second step)


def s_of(g):
    return (1 + g) / np.sqrt(1 + 2 * g)


def Kc(hs, g):
    return (s_of(g * np.sqrt(hs)) / s_of(G10)) ** 2 / hs


class Rest:
    """profiles of a cell at rest at the points x (nm); lengths (S stretch near the centre or the source, gap, outer S stretch), stack 5/5/5"""

    def __init__(self, kind, lengths, level, gc=0.0, lc=0.0, kappa=0.0, tau=3.4359, N=None, edge=10.0):
        self.kind, self.lengths, self.level, self.gc, self.lc, self.kappa, self.tau, self.edge = kind, lengths, level, gc, lc, kappa, tau, edge
        self.X = sum(lengths)
        self.x0 = -self.X if kind == "mirror" else 0.0
        self.len = 2 * self.X if kind == "mirror" else self.X
        self.N = N or int(round(self.len / 1.0))                                  # cells of about 1 nm
        self.d = self.len / self.N
        self.xf = self.x0 + self.d * np.arange(self.N + 1)
        self.xc = self.x0 + self.d * (np.arange(self.N) + 0.5)
        self.f, self.c = self.at(self.xf), self.at(self.xc)

    def at(self, x):
        t = lambda v: np.tanh(v / WEDGE)
        b0, b1 = self.lengths[0], self.lengths[0] + self.lengths[1]
        ax = np.abs(x)
        hs = np.ones_like(x)
        for e, a in self.level.items():
            if e == "Si":
                hs = hs + a * 0.5 * (1 - t(ax - b0))
            elif e == "So":
                hs = hs + a * (0.5 * (1 + t(x - b1)) + 0.5 * (1 - t(x + b1)))
            elif e == "SoR":
                hs = hs + a * 0.5 * (1 + t(x - b1))
            elif e == "SoL":
                hs = hs + a * 0.5 * (1 - t(x + b1))
            elif e == "S1":
                hs = hs + a * 0.5 * (1 - t(x - b0))
            elif e == "S2":
                hs = hs + a * 0.5 * (1 + t(x - b1))
            elif e == "T":
                hs = hs + a
            else:
                raise KeyError(e)
        w = self.edge / 10.0 * WEDGE
        win = 0.5 * (np.tanh((ax - b0) / w) - np.tanh((ax - b1) / w)) if self.edge > 0 else ((ax >= b0) & (ax < b1)).astype(float)
        gS, gG = G10 / 10 * 2.5, G10 / 10 * (10.0 / 3)                            # 1/(1/5 + 1/5) = 2.5 nm; 1/(1/5 + 1/10) = 3.333 nm
        KS, KG = Kc(hs, gS), Kc(hs, gG)
        K = KS + (KG - KS) * win
        m = np.sqrt(hs)
        Gc = self.gc * 0.5 * (t(x + self.lc / 2) - t(x - self.lc / 2)) / (self.lc / LU) if self.gc else np.zeros_like(x)
        return dict(hs=hs, m=m, K=K, mK=m * K, Gc=Gc, Ga=self.kappa * Gc * VF ** 2 / (2 * m))


def spectrum(r, w, sigma=15.0, parts=("F", "R", "I"), wall_stress=False, power=False):
    """S_y(w): two-sided spectral density of the odd read (or of the end x = L of a quarter cell) before the division by m K + (m/h) nu^ s0; theta of 1 um.
    w: array of frequencies.  With power=True also the value per source."""
    N, dx = r.N, r.d / LU
    f, c = r.f, r.c
    s = 1j * np.asarray(w)[:, None]                                               # (frequency, 1)
    pe = 1 / (1 + s * TEE)
    ce = 1 / (s + c["Gc"] * c["mK"])                                              # e_i = ce (I - (q_{i+1} - q_i)/dx)
    # q equation on the faces 1 ... N - 1 (mirror) or 0 ... N - 1 (quarter: e = 0 on the face 0)
    # terms: a_f = h/m on faces; phi_i = mK_i e_i; P_i = pe (nu0 h_i (q_{i+1}/hf_{i+1} - q_i/hf_i)/dx + tau_ee R_i)
    af = f["hs"] / f["m"]
    Phi = c["mK"][None] * ce                                                      # phi_i = Phi_i (I_i - (Dq)_i)
    nui = NU0 * c["hs"][None] * pe
    lo = np.zeros((len(w), N + 1), complex)
    di = np.ones((len(w), N + 1), complex)
    up = np.zeros((len(w), N + 1), complex)
    j = np.arange(1, N)
    fr = 1 / r.tau + f["Ga"]
    # s q_j + af_j (phi_j - phi_{j-1})/dx - (P_j - P_{j-1})/dx + fr_j q_j = F_j ;  cell j lies right of the face j, cell j - 1 left
    di[:, j] = s + fr[j] + af[j] * (Phi[:, j] + Phi[:, j - 1]) / dx ** 2 + (nui[:, j] + nui[:, j - 1]) / f["hs"][j] / dx ** 2
    up[:, j] = -af[j] * Phi[:, j] / dx ** 2 - nui[:, j] / f["hs"][j + 1] / dx ** 2
    lo[:, j] = -af[j] * Phi[:, j - 1] / dx ** 2 - nui[:, j - 1] / f["hs"][j - 1] / dx ** 2
    if r.kind == "quarter":                                                       # half a cell at the source: e = 0 on the face, stress taken as in the first cell (P_x = 0)
        di[:, 0] = s[:, 0] + fr[0] + af[0] * Phi[:, 0] / (0.5 * dx ** 2)
        up[:, 0] = -af[0] * Phi[:, 0] / (0.5 * dx ** 2)
    # output: V at the wall = phi - (m/h) P of the last cell; coefficients on q, I, R
    def out_vec(cell, sign):
        """d V/d q_j as (face cell, face cell + 1) and direct parts"""
        mh = c["m"][cell] / c["hs"][cell]
        a_right = -Phi[:, cell] / dx - mh * nui[:, cell] / f["hs"][cell + 1] / dx
        a_left = Phi[:, cell] / dx + mh * nui[:, cell] / f["hs"][cell] / dx
        return a_left * sign, a_right * sign, Phi[:, cell] * sign, -mh * TEE * pe[:, 0] * sign
    C = np.zeros((len(w), N + 1), complex)
    dI = np.zeros((len(w), N), complex)
    dR = np.zeros((len(w), N), complex)
    for cell, sign in (((N - 1, 0.5), (0, -0.5)) if r.kind == "mirror" else ((N - 1, 1.0),)):
        l, rr, i_, r_ = out_vec(cell, sign)
        C[:, cell] += l
        C[:, cell + 1] += rr
        dI[:, cell] += i_
        dR[:, cell] += r_
    C[:, N] = 0
    if r.kind == "mirror":
        C[:, 0] = 0
    # transposed system A^T lam = C (Thomas, all frequencies at once)
    a_, b_, c_ = np.zeros_like(lo), di.copy(), np.zeros_like(up)
    a_[:, 1:] = up[:, :-1]                                                        # A^T: sub-diagonal = super-diagonal of A
    c_[:, :-1] = lo[:, 1:]
    y = C.copy()
    for k in range(1, N + 1):
        m_ = a_[:, k] / b_[:, k - 1]
        b_[:, k] -= m_ * c_[:, k - 1]
        y[:, k] -= m_ * y[:, k - 1]
    lam = np.zeros_like(y)
    lam[:, N] = y[:, N] / b_[:, N]
    for k in range(N - 1, -1, -1):
        lam[:, k] = (y[:, k] - c_[:, k] * lam[:, k + 1]) / b_[:, k]
    lam[:, N] = 0
    if r.kind == "mirror":
        lam[:, 0] = 0
    # transfer from the sources: right-hand sides of the face equations: F_j ; I: -af_j (Phi_j I_j - Phi_{j-1} I_{j-1})/dx ; R: + tau_ee pe (R_j - R_{j-1})/dx
    la = lam * af[None] / dx
    TI = dI + Phi * (-la[:, :-1] + la[:, 1:])
    lb = lam / dx
    if r.kind == "quarter":
        TI[:, 0] = dI[:, 0] - Phi[:, 0] * (2 * la[:, 0] - la[:, 1])
        lb = lb.copy(); lb[:, 0] = 0
    TR = dR + TEE * pe * (lb[:, :-1] - lb[:, 1:])
    TF = lam
    th = THETA1
    src = {"F": (TF, np.sqrt(2 * th * fr * f["hs"] / f["m"]), r.xf), "R": (TR, np.sqrt(2 * th * NU0 * c["hs"] / c["m"]) / TEE, r.xc), "I": (TI, np.sqrt(2 * th * c["Gc"]), r.xc)}
    tot = {}
    for k in parts:
        T, amp, x = src[k]
        if not amp.any():
            tot[k] = np.zeros(len(w))
            continue
        a = amp.copy()
        if k == "R" and r.kind == "quarter":
            a[x < 15.0] = 0.0                                                     # no random stress within 15 nm of a source end
        wx = np.full(len(x), dx)
        if k == "F":
            wx[0] = wx[-1] = dx / 2
        v = T * a[None]                                                           # T: answer to the value at one node (the width of the node is in it)
        if sigma > 0:                                                             # int dx' | int dx T(x) a(x) g(x - x') |^2 ; g * g = Gaussian with sqrt(2) sigma
            D = np.exp(-0.5 * ((x[:, None] - x[None]) / (math.sqrt(2) * sigma)) ** 2) / (math.sqrt(2 * math.pi) * math.sqrt(2) * sigma / LU)
            tot[k] = np.real(np.einsum("wi,wi->w", v.conj(), v @ D))
        else:
            tot[k] = (np.abs(v) ** 2 / wx[None]).sum(1)
    S = sum(tot.values())
    return (S, tot) if power else S


def denom(r):
    s = 1j * W0
    e = {k: v[-1] for k, v in r.f.items()}
    return e["mK"] + e["m"] / e["hs"] * NU0 / (1 + s * TEE) * s


def rms_read(r, sigma=15.0, wmax=40.0, dw=0.02, **kw):
    """rms per quadrature for W = 1 um, scale 1 and the second moment <Z^2>/<|Z|^2> at read phase 0"""
    w = np.arange(-wmax, wmax + dw / 2, dw)
    pos = w[w >= -1e-12]
    pos = np.abs(pos)
    S = np.concatenate([spectrum(r, pos[k:k + 100], sigma, **kw) for k in range(0, len(pos), 100)])
    S = S * np.sinc(pos * TH / 2 / math.pi) ** 2
    Sf = lambda v: np.interp(np.abs(v), pos, S)
    t = (np.arange(NREC) - NREC) * 2 * DT
    win = lambda v: np.exp(1j * np.outer(v, t)).mean(1)
    Wm = win(w - W0)
    zz = 4 * (Sf(w) * np.abs(Wm) ** 2).sum() * dw / (2 * math.pi)
    # <Z Z> = (2i)^2 int S W(w - w0) W(-w - w0)
    z2 = -4 * (Sf(w) * Wm * win(-w - W0)).sum() * dw / (2 * math.pi)
    d = denom(r)
    return math.sqrt(zz / 2) / abs(d), z2 / d ** 2 / (zz / abs(d) ** 2), S, pos


def arms():
    V = json.load(open(os.path.join(M2, "common", "plan2_values.json"), encoding="utf-8"))
    D = json.load(open(os.path.join(M2, "design", "design_choice2.json"), encoding="utf-8"))
    a = {k: v for k, v in V["arms"].items() if isinstance(v, dict)}
    for q in D["arms"]:
        a[q["name"]] = q
    tau = {k: v["tau"] for k, v in V["friction_times"].items()}
    return a, tau


if __name__ == "__main__":
    print("noise_rest.py", time.strftime("%Y-%m-%d %H:%M:%S"), " theta (1 um) %.6e" % THETA1, flush=True)
    A, TAU = arms()
    out = {}
    q = Rest("quarter", (136.056, 85.290, 136.056), {}, N=358)
    for sg, name in ((0.0, "not smoothed"), (15.0, "smoothed")):
        v = rms_read(q, sg)
        print("quarter cell, level 0, R = 0, W = 1 um, %-13s rms per quadrature %.6f (plan, not smoothed: 0.008232)" % (name, v[0]), flush=True)
        out["quarter_0_%s" % name] = v[0]
    q2 = Rest("quarter", (136.056, 85.290, 136.056), {}, N=716)
    print("   the same on twice the cells, smoothed: %.6f" % rms_read(q2, 15.0)[0], flush=True)
    for n, tk, sets in (("M220", "85", "M220"), ("MC2", "85", "MC2"), ("MC2", "40", "MC2"), ("A85", "85", "A85"), ("A85", "40", "A85 (= A40)")):
        a = A[n]
        ln = [a["lengths_nm"][k] for k in ("inner_S", "gap", "outer_S")]
        c = a["contact"]
        for b in ("bit0", "bit1"):
            r = Rest("mirror", ln, a["levels"][b], c["g_c"], c["l_c_nm"], 0.45, TAU[tk])
            v = rms_read(r)
            out["%s_%s_%s" % (n, tk, b)] = dict(rms_1um=v[0], rms_scale1=v[0] / math.sqrt(0.686), z2=[v[1].real, v[1].imag])
            print("%-5s %s ps/100, %s levels %s: rms per quadrature %.6f for W = 1 um, %.6f for 0.686 um; <ZZ>/<|Z|^2> = %+.3f %+.3fi" % (n, tk, b, a["levels"][b], v[0], v[0] / math.sqrt(0.686), v[1].real, v[1].imag), flush=True)
    a = A["M220"]
    json.dump(out, open(os.path.join(HERE, "noise_rest.json"), "w"), indent=1)
    print("done", time.strftime("%H:%M:%S"))
