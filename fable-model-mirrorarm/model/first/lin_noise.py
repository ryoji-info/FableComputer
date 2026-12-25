# -*- coding: utf-8 -*-
"""Linear value of the thermal noise of the read, own program (needed for test 5: the mirrored arm at rest; and as a check of the quarter cell against the reference's numbers).
The linear cell about its rest state on a staggered grid (h and P in the middles of the cells, q on the faces), random sources at every place of loss (strengths of notes.md), answer of the output at the
frequency f by the adjoint equations.  Mean square per quadrature of the phasor over one carrier period = integral of S_y(f) w(f/f0) df, w(x) = sinc^2(x-1) + sinc^2(x+1).
Output: the density at the wall that belongs to the wave, y_w = V/(m K + (m/h_s) nu0 s/(1 + s tau_ee)), V = m K dh - (m/h_s) P at the wall; mirrored arm (y_w(+L) - y_w(-L))/2.
stress = "model": the force of the viscous stress as the model writes it, dP/dx; "passive": (1/m) d(m P)/dx.  They differ only where the rest density has a step.
The quarter cell's source end: dh there from the contact law, stress zero (pressure kept).      Writes lin_noise.json."""
import json
import math
import os
import time

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import splu

import cellmodel as M
from cellmodel import F0, G, LU, NU0, TAU, TEE, THETA1, WE, ZU


def profile(geo, xn, lev):
    """K0, g0, rest density, side contact shape at positions xn (nm)"""
    ax = np.abs(xn); b0, b1 = geo.b0, geo.b1
    gap = (ax >= b0) & (ax < b1)
    K0, g0 = np.where(gap, 0.430922, 0.361032), np.where(gap, G.G0STRETCH["G1"][1], G.G0STRETCH["G1"][0])
    hs = 1 + lev[0] * 0.5 * (1 - np.tanh((ax - b0) / WE)) + lev[1] * 0.5 * (1 + np.tanh((ax - b1) / WE))
    return K0 * G.kfac(hs, g0), hs


def solve(geo, lev, freqs, n, gc=0.0, lc=0.0, R=0.0, stress="model"):
    """one-sided spectral density of y_w at the frequencies, per unit theta"""
    mir = geo.mirror; x0 = -geo.L if mir else 0.0
    dx = (2 if mir else 1) * geo.L / n
    xc, xf = x0 + (np.arange(n) + 0.5) * dx, x0 + np.arange(n + 1) * dx
    Kc, hc = profile(geo, xc * LU, lev); _, hf = profile(geo, xf * LU, lev)
    mc, mf = np.sqrt(hc), np.sqrt(hf); mK = mc * Kc
    Gc = gc * 0.5 * (np.tanh((xc * LU + lc / 2) / WE) - np.tanh((xc * LU - lc / 2) / WE)) / (lc / LU) if gc else np.zeros(n)
    faces = np.arange(1, n) if mir else np.arange(0, n)               # faces with a current; the end faces of closed ends have none
    nq = len(faces); ih = np.arange(n); iq = np.full(n + 1, -1); iq[faces] = n + np.arange(nq); ip = n + nq + np.arange(n); tot = 2 * n + nq
    I, J, V = [], [], []

    def put(i, j, v):
        i, j, v = np.broadcast_arrays(i, j, v); k = (np.asarray(j) >= 0) & (np.asarray(i) >= 0); I.append(i[k]); J.append(j[k]); V.append(v[k])
    put(ih, iq[1:], -1 / dx); put(ih, iq[:-1], 1 / dx); put(ih, ih, -Gc * mK)
    f = faces[faces > 0]; a = hf[f] / mf[f] / dx
    put(iq[f], f, -a * mK[f]); put(iq[f], f - 1, a * mK[f - 1])
    r, l = (mc[f] / mf[f], mc[f - 1] / mf[f]) if stress == "passive" else (1.0, 1.0)
    put(iq[f], ip[f], r / dx); put(iq[f], ip[f - 1], -l / dx)
    put(iq[faces], iq[faces], -1 / TAU)
    Q = np.zeros(tot); Q[ih] = 2 * Gc / dx; Q[iq[f]] = 2 * hf[f] / (mf[f] * TAU * dx)
    if not mir:                                                       # half cell at the source end: phi(0) = - Zs q0 + v, stress zero
        a0 = hf[0] / mf[0] / (dx / 2); Zs = R / ZU
        put(iq[0], 0, -a0 * mK[0]); put(iq[0], ip[0], (mc[0] / mf[0] if stress == "passive" else 1.0) / (dx / 2)); put(iq[0], iq[0], -a0 * Zs)
        Q[iq[0]] = 2 * hf[0] / (mf[0] * TAU * dx / 2) + 2 * Zs * a0 ** 2
    put(ip, iq[1:], NU0 * hc / hf[1:] / dx / TEE); put(ip, iq[:-1], -NU0 * hc / hf[:-1] / dx / TEE); put(ip, ip, -1 / TEE)
    Q[ip] = 2 * NU0 * hc / (mc * TEE ** 2 * dx)
    A = sp.csc_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), shape=(tot, tot))
    E = sp.identity(tot, format="csc"); out = np.zeros(len(freqs))
    for k, fr in enumerate(freqs):
        s = 2j * math.pi * fr; c = np.zeros(tot, complex)
        for e, sg in ((n - 1, 0.5 if mir else 1.0),) + (((0, -0.5),) if mir else ()):
            den = mK[e] + mc[e] / hc[e] * NU0 * s / (1 + s * TEE)
            c[e] += sg * mK[e] / den; c[ip[e]] -= sg * mc[e] / hc[e] / den
        lam = splu((s * E - A).T.tocsc()).solve(c)
        out[k] = 2 * np.sum(np.abs(lam) ** 2 * Q)
    return out


def rms(geo, lev, n=None, X=40.0, **kw):
    """rms per quadrature for a cell 1 um wide"""
    n = n or geo.N * 4
    xs, ws = [], []
    for a, b, k in [(1e-4, 0.1, 8), (0.1, 0.5, 12)] + [(0.5 + 0.25 * i, 0.75 + 0.25 * i, 10) for i in range(14)] + [(4 + 0.5 * i, 4.5 + 0.5 * i, 6) for i in range(int(2 * (X - 4)))]:
        x, w = np.polynomial.legendre.leggauss(k); xs.append(a + (b - a) * (x + 1) / 2); ws.append(w * (b - a) / 2)
    x, w = np.concatenate(xs), np.concatenate(ws)
    S = solve(geo, lev, x * F0, n, **kw)
    read = np.sinc(x - 1) ** 2 + np.sinc(x + 1) ** 2
    return math.sqrt(THETA1 * F0 * (np.sum(w * S * read) + S[-1] / (math.pi ** 2 * X)))


if __name__ == "__main__":
    t0 = time.time(); q, m = M.Geo("quarter"), M.Geo("mirror"); out = dict(W_um=1.0, theta_1um=THETA1, quarter=[], mirror=[])
    REF = {0: 0.008232, 57.2: 0.006870, 150: 0.005795}
    for R in (0, 57.2, 150):
        for lv in (0.0, -0.20, 0.40):
            r = dict(R=R, level=lv, model=rms(q, (lv, 0), R=R), passive=rms(q, (lv, 0), R=R, stress="passive")); out["quarter"].append(r)
            print("quarter, R = %-5g level %+.2f: model's stress %.6f, passive %.6f%s" % (R, lv, r["model"], r["passive"], "   reference %.6f, ratio %.4f" % (REF[R], r["passive"] / REF[R]) if lv == 0 else ""), flush=True)
    for name, gc, lc in (("none", 0, 0), ("c50", 0.1650, 50), ("c220", 0.7258, 220)):
        for lv in (0.0, -0.20, 0.40):
            r = dict(contact=name, level=lv, model=rms(m, (lv, 0), gc=gc, lc=lc), passive=rms(m, (lv, 0), gc=gc, lc=lc, stress="passive")); out["mirror"].append(r)
            print("mirror, contact %-5s level %+.2f: model's stress %.6f, passive %.6f" % (name, lv, r["model"], r["passive"]), flush=True)
    a, b = rms(m, (0.4, 0), n=m.N * 4, gc=0.7258, lc=220), rms(m, (0.4, 0), n=m.N * 8, X=60.0, gc=0.7258, lc=220)
    print("twice as fine and up to 60 f0 (mirror, c220, +0.40): ratio %.5f     %.0f s" % (b / a, time.time() - t0))
    out["finer_ratio"] = b / a; out["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
    json.dump(out, open(os.path.join(M.HERE, "lin_noise.json"), "w"), indent=1)
