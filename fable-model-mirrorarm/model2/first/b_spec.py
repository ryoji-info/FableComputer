# -*- coding: utf-8 -*-
"""Stage B, part B3: run B's cell with a third scheme, Fourier series in x, to decide between this lane's program and the second one (b_indep.py) at pumps where the pumped state is smooth.  Written 24 December 2026.  Processor only.
The closed cell -L ... L is continued evenly (h, P) and oddly (flow) about its walls: a periodic problem of the length 4 L with smooth coefficients (10-nm edges).  All x derivatives by FFT, the upper third of the wave numbers cut in every step's
rates, Runge-Kutta of fourth order.  Small odd wave: two runs with +-1e-6 beside the base run.     writes b_spec.json
usage: b_spec.py <law> <points> <steps per carrier period> <scale> [scale ...]"""
import json
import math
import os
import sys
import time

import numpy as np

import b_indep as I

LAW, N, PER, SC = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), [float(a) for a in sys.argv[4:]]
HERE = os.path.dirname(os.path.abspath(__file__)); p0 = I.Prog("run_B", (1.0,), "M", 332, 2400, 0.0); L = p0.L; X = -L + 4 * L * np.arange(N) / N; xx = np.where(X <= L, X, 2 * L - X)          # place in the cell
import b_closed as Q                                                                                                                                                                      # the numbers of the cell only

d = Q.block("run_B"); ln, (dT, dS, dB) = d["half_lengths_nm"], d["stack_nm"]; b0, b1 = ln["Si"], ln["Si"] + ln["gap"]; w = 10.0 / (2 * math.atanh(0.8)); st = lambda z: 0.5 * (1 + np.tanh(z / w)); a = np.abs(xx) * I.LU
win = dict(T=np.ones(N), Si=1 - st(a - b0), So=st(a - b1)); hs = 1 + sum(v * win[e] for e, v in d["levels"].items()); gS, gG = [I.G10 / 10 / (1 / dT + 1 / x) for x in (dS, dS + dB)]; tS, tG = [(1 / dT) / (1 / dT + 1 / x) for x in (dS, dS + dB)]; f = st(a - b0) - st(a - b1)
k = lambda g: I.SC2 * I.sg(g * np.sqrt(hs)) ** 2 / hs; K = k(gS) + (k(gG) - k(gS)) * f; m = np.sqrt(hs); mK = m * K; E = mK - I.VF2 / (2 * m); K1 = I.SC2 * I.sg(gS) ** 2; V = np.zeros((2, N))
for v in d["voltages_at_scale_1"]:
    s = v["a"] * K1 * win[v["electrode"]] * (1 + (tG / tS - 1) * f if v["electrode"] == "T" else 1.0); ph = math.radians(v["phase_deg"]); V += s * np.array([math.cos(ph), math.sin(ph)])[:, None]
kx = 2 * math.pi * np.fft.rfftfreq(N, 4 * L / N); cut = kx <= 2 / 3 * kx.max(); D = lambda y: np.fft.irfft(1j * kx * cut * np.fft.rfft(y, axis=1), N, axis=1); S = np.repeat(np.array(SC), 3)[:, None]; dt = I.TC / PER; B = len(S)


def rhs(t, h, q, P):
    env = 1.0 if t >= 6.0 else 0.5 * (1 - math.cos(math.pi * t / 6.0)); v = env * S * (V[0] * math.sin(2 * I.W0 * t) + V[1] * math.cos(2 * I.W0 * t))
    if LAW == "M":
        u = q / h; return -D(q), -D(q * u - P) - h / m * D(mK * (h - hs) - v) - q / I.TAU, (-P + I.NU0 * h * D(u)) / I.TEE
    Y = q * q / (I.VF2 * h); G2 = 0.5 * (Y + np.sqrt(Y * Y + 4)); u = q / np.sqrt(h * G2); return -D(h * u), -D(np.sqrt(h * G2) * I.VF2 - m * I.VF2 + E * (h - hs) - v) - q / I.TAU + m / h * D(P), (-P + I.NU0 * h * D(u)) / I.TEE


def go(y, n0, n, look=None):
    um = np.zeros(B)
    for i in range(n0, n0 + n):
        t = i * dt
        if look is not None and i % (PER // 40) == 0:
            look.append(0.5 * (y[0][:, N // 2] - y[0][:, 0]))
        a = rhs(t, *y); b = rhs(t + dt / 2, *[p + dt / 2 * r for p, r in zip(y, a)]); c = rhs(t + dt / 2, *[p + dt / 2 * r for p, r in zip(y, b)]); e = rhs(t + dt, *[p + dt * r for p, r in zip(y, c)]); y = [p + dt / 6 * (r1 + 2 * r2 + 2 * r3 + r4) for p, r1, r2, r3, r4 in zip(y, a, b, c, e)]
        if i % 8 == 0:
            um = np.maximum(um, np.abs(y[1] / y[0] if LAW == "M" else y[1] / np.sqrt(y[0] * 0.5 * (y[1] ** 2 / (I.VF2 * y[0]) + np.sqrt((y[1] ** 2 / (I.VF2 * y[0])) ** 2 + 4)))).max(1))
    return y, um


t0 = time.time(); y = [np.tile(hs, (B, 1)), np.zeros((B, N)), np.zeros((B, N))]; y, _ = go(y, 0, 40 * PER); shape = 1e-6 * hs * np.sin(math.pi / 2 * xx / L); y[0][1::3] += shape; y[0][2::3] -= shape; rec = []; y1, um = go(y, 40 * PER, PER)
y, _ = go(y, 40 * PER, 40 * PER, rec); r = np.array(rec).reshape(40, 40, B); t = (40 * PER + np.arange(1600) * (PER // 40)).reshape(40, 40) * dt; Z = np.array([2 / 40 * (np.exp(-1j * I.W0 * a)[:, None] * (b - b.mean(0))).sum(0) for a, b in zip(t, r)]); o = os.path.join(HERE, "b_spec.json"); out = json.load(open(o))["rows"] if os.path.exists(o) else []
sp = np.abs(np.fft.rfft(y[0][::3], axis=1))
for i, s in enumerate(SC):
    z = (Z[:, 3 * i + 1] - Z[:, 3 * i + 2]) / 2e-6; g = np.diff(np.log(np.abs(z))) / (I.TC * I.PS); rate = float(np.polyfit(np.arange(20, 40), np.log(np.abs(z[20:])), 1)[0] / (I.TC * I.PS)); tail = float(sp[i][int(0.6 * len(kx)):int(0.66 * len(kx))].max() / sp[i][1:].max()); out.append(dict(law=LAW, points=N, steps_per_period=PER, scale=s, rate_per_ps=rate, umax=float(um[3 * i]), last_kept_waves_over_largest=tail, Z=[z.real.tolist(), z.imag.tolist()]))
    print("Fourier, run B law %s x %.2f, %d points on 4 L (%.2f nm), %d steps per period: rate %.4f per ps (slope over the periods 20 to 39; per period at 10, 20, 30, 38: %s), speed %.4f, last kept waves / largest %.1e; %.0f s" % (LAW, s, N, 4 * L * I.LU / N, PER, rate, " ".join("%.4f" % g[j] for j in (10, 20, 30, 38)), um[3 * i], tail, time.time() - t0), flush=True)
json.dump(dict(what="third scheme (Fourier) for run B's cell", rows=out), open(o, "w"))
