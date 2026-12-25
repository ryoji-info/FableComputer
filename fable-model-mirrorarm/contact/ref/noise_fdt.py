# -*- coding: utf-8 -*-
"""R3, first method: thermal noise of the drain phasor from the fluctuation-dissipation theorem, and k_lin (reference subagent, 23 December 2026).

THE READ.  Part VI: y = Im(Z exp(i w0 t)) over the one carrier period T0 that ends at the read end t1, so
      Z = (2 i / T0) * integral of y(t) exp(-i w0 t) dt over [t1 - T0, t1].
For a stationary y with the one-sided spectral density S(f) the mean of |Z|^2 / 2 (mean square per quadrature, the same for every place of the window) is
      <|Z|^2>/2 = integral_0^inf S(f) w(f/f0) df,      w(x) = sinc^2(x - 1) + sinc^2(x + 1),   sinc(z) = sin(pi z)/(pi z).
w(1) = 1, w(0) = 0, w = 0 at the other harmonics.  Taking the mean of y off (first code) or fitting DC and the second harmonic too (second code) changes nothing, because over a
whole period these are orthogonal to the carrier.  Checked below on pure tones with the read formulas of both codes.

THERMAL NOISE.  Cell without drift, linear about rest.  Push a current I into the drain end: its power is V I with the terminal potential V = m K (h - h_ref) - (m/h) P at x = L (density
minus viscous stress).  Then S_V(f) = 4 theta Re Z_D(f), Z_D = V/I, theta = k T / (n0 LU Wd m* SU^2) the temperature in model units for a cell of width Wd.
   What is read is the density at the wall.  There h' (K + nu^ s) = V + (random stress right at the wall): the first part is the wave, the second is white in space, so its share in the
density of one point grows with the resolution (it is no property of the wave; an average over some 10 nm removes it).  Taken here:
      sigma_T  =  rms per quadrature of  y_w = V / (K + nu^ s),    the density at the wall that belongs to the wave,   nu^ = nu0/(1 + s tau_ee).
Beside it V/K ('terminal').  A source noise gives y = y_w exactly, so sigma_T and k are read in the same way.

THE STRESS AT A DENSITY STEP.  The model writes the force of the viscous stress as dP/dx.  Where m = sqrt(h_s) varies (levels -0.20, +0.40) this is not a pure loss (lin_check.py, C2): the
cell is then not an equilibrium system and the theorem does not hold for it as it stands.  sigma_T is therefore taken with the passive form (1/m) d(m P)/dx, the same at level 0; the second
method (noise_equi.py) says what the model's own form with local random forces would give.

k_lin: the same rms per unit size A of Part VI's source noise, n(t) = tones within f0 (1 +- 0.25) with a total rms of A/sqrt(2), so S_n = A^2/f0 in the band:
      k^2 = integral over the band of |y per unit n|^2 w(x) dx.       Computed with the model's own stress (that is what the codes have), in both readings of the contact law.
"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lin_cell import *          # noqa

KB, TEMP = 1.380649e-23, 353.0
MSTAR = HBAR * KF / VF
THETA1 = KB * TEMP / (1e16 * LU * 1e-9 * 1e-6 * MSTAR * SU ** 2)                    # for a cell 1 um wide
LEVELS = (0.0, -0.20, 0.40)
A_VI = 0.00384


def w_read(x):
    return np.sinc(x - 1) ** 2 + np.sinc(x + 1) ** 2


def tone_check():
    """mean of |Z|^2/2 over the phase of a pure tone, read as each code reads, against w; amplitude 1: S = delta/2"""
    rows, rng = [], np.random.default_rng(1)
    for x in (0.0, 0.1, 0.5, 0.75, 0.9, 1.0, 1.1, 1.25, 1.5, 2.0, 2.5, 3.0, 3.4):
        t1 = 267.16 + 42.864
        # first code (g_lib.ph): 400 samples per period, mean taken off;  second code (va_h_core.fitZ): 109 samples, least squares with DC and harmonics 1 and 2
        o = []
        for n, fit in ((400, False), (109, True)):
            t = t1 - T0 + np.arange(n) * T0 / n
            acc = []
            for ph in 2 * np.pi * (np.arange(24) + rng.random()) / 24:
                y = np.sin(2 * np.pi * F0 * x * t + ph)
                if not fit:
                    Z = 2j * np.mean((y - y.mean()) * np.exp(-1j * W0 * t))
                else:
                    A = np.stack([np.ones(n)] + [g(k * W0 * t) for k in (1, 2) for g in (np.sin, np.cos)], 1)
                    c = np.linalg.lstsq(A, y, rcond=None)[0]
                    Z = c[1] + 1j * c[2]                             # y = a sin + b cos = Im((a + i b) exp(i w t))
                acc.append(abs(Z) ** 2 / 2)
            o.append(float(np.mean(acc)))
        rows.append(dict(f=x, theory=float(0.5 * w_read(x)), first_code=o[0], second_code=o[1]))
    return rows


def gauss(a, b, n):
    x, w = np.polynomial.legendre.leggauss(n)
    return a + (b - a) * (x + 1) / 2, w * (b - a) / 2


def grid(X):
    xs, ws = [], []
    for a, b, n in [(0, 0.1, 12), (0.1, 0.5, 16)] + [(0.5 + 0.25 * i, 0.75 + 0.25 * i, 12) for i in range(14)] + [(4 + 0.5 * i, 4.5 + 0.5 * i, 10) for i in range(int(2 * (X - 4)))]:
        x, w = gauss(a, b, n)
        xs.append(x)
        ws.append(w)
    return np.concatenate(xs), np.concatenate(ws)


def sigma(sig, X=40.0, passive=True, M=16):
    """per contact: rms per quadrature of y_w and of V/K for a cell 1 um wide, for both readings of the contact law; and Re Z_D at the carrier"""
    c = Cell(sig, 0.0, M, 1.0, passive)
    x, w = grid(X)
    Zs = np.array(CONTACTS) / ZU
    I = {f: np.zeros((2, len(Zs))) for f in ("dens", "pres")}
    last, neg = {}, 0.0
    for xi, wi in zip(x, w):
        s = 1j * W0 * xi
        o = c.solve(s)
        cf = 1 / abs(1 + NU0 * s / (1 + s * TEE) / c.KL) ** 2
        for f in I:
            Z = c.answer(s, Zs, f, o)[1][:, 2].real                  # Re V per unit current into the drain end
            neg = min(neg, float(Z.min()))
            I[f][0] += wi * Z * w_read(xi) * cf
            I[f][1] += wi * Z * w_read(xi)
            last[f] = (Z, Z * cf)
    out = {}
    s = 1j * W0
    o = c.solve(s)
    for f in I:
        tail = 1 / (math.pi ** 2 * X)                               # the mean of w beyond X is 1/(pi x)^2; Re Z_D is flat there
        a, b = I[f][0] + last[f][1] * tail, I[f][1] + last[f][0] * tail
        k = 4 * THETA1 * F0 / c.mKL ** 2
        out[f] = dict(wave=np.sqrt(k * a).tolist(), terminal=np.sqrt(k * b).tolist(), share_of_tail=(last[f][1] * tail / a).tolist(),
                      ReZ_drain_1THz_ohm_um=(c.answer(s, Zs, f, o)[1][:, 2].real * ZU).tolist())
    out["smallest_ReZ"] = neg
    return out


def k_lin(sig, J=0.0, form="dens", n=48):
    """rms per quadrature of y per unit size A of the source noise"""
    c = Cell(sig, J)
    x, w = gauss(0.75, 1.25, n)
    acc = 0.0
    for xi, wi in zip(x, w):
        y = c.answer(1j * W0 * xi, np.array(CONTACTS) / ZU, form)[0][:, 1]
        acc = acc + wi * np.abs(y) ** 2 * w_read(xi)
    return np.sqrt(acc)


if __name__ == "__main__":
    t0 = time.time()
    out = dict(contacts_ohm_um=CONTACTS, levels=LEVELS, temperature_K=TEMP, theta_1um=THETA1, noise_size_part_vi=A_VI)
    print("theta (k T in model units, cell 1 um wide): %.6e" % THETA1)
    out["tone_check"] = tone_check()
    print("read on pure tones of amplitude 1: mean of |Z|^2/2 over the phase of the tone")
    for r in out["tone_check"]:
        print("   f/f0 %.2f: theory %.6f, first code's formula %.6f, second code's formula %.6f" % (r["f"], r["theory"], r["first_code"], r["second_code"]))
    out["sigma"], out["sigma_model_stress_formula"], out["k_lin"] = {}, {}, {}
    for sig in LEVELS:
        a = sigma(sig)
        out["sigma"]["%+.2f" % sig] = a
        print("level %+.2f, passive stress: sigma_T (wave) %s" % (sig, np.round(a["pres"]["wave"], 6)))
        print("             'dens' reading of the contact  %s" % np.round(a["dens"]["wave"], 6))
        print("             terminal V/K                   %s   smallest Re Z %.1e, tail share %.1e" % (np.round(a["pres"]["terminal"], 6), a["smallest_ReZ"], max(a["pres"]["share_of_tail"])), flush=True)
        if sig:
            b = sigma(sig, passive=False)
            out["sigma_model_stress_formula"]["%+.2f" % sig] = b
            print("             theorem put on the model's own stress (not valid there) %s" % np.round(b["pres"]["wave"], 6))
        out["k_lin"]["%+.2f" % sig] = {f: k_lin(sig, 0.0, f).tolist() for f in ("dens", "pres")}
        print("             k_lin 'dens' %s" % np.round(out["k_lin"]["%+.2f" % sig]["dens"], 4))
        print("             k_lin 'pres' %s   %.0f s" % (np.round(out["k_lin"]["%+.2f" % sig]["pres"], 4), time.time() - t0), flush=True)
    # convergence of the integral and of the pieces
    b = sigma(0.4, X=80.0, M=20)
    out["check_finer"] = dict(level=0.4, X=80, M=20, ratio=(np.array(b["pres"]["wave"]) / np.array(out["sigma"]["+0.40"]["pres"]["wave"])).tolist())
    print("level +0.40 with the integral to 80 f0 and 20 points per piece: ratio to the above %s" % np.round(out["check_finer"]["ratio"], 6))
    json.dump(out, open(os.path.join(HERE, "noise_fdt.json"), "w"), indent=1)
    print("%.0f s" % (time.time() - t0))
