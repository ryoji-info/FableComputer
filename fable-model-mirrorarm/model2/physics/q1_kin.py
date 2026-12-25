# -*- coding: utf-8 -*-
"""Q1: nonlinear kinetic runs (Fermi line, zero temperature, round 1's program kin_nl2.py, copied and read) of the final arm A85, of M220 and of the cell of test T4.
usage: python q1_kin.py <arm>@<length factor>@<friction ps>@<collision time ps>[@dx@angles] ...     arm: A85 | M220 | T4 | T4x (T4 with the clocks 0.01 .. 0.1)
Written: q1_kin.json (one entry per job).  Per row: the read y = n - n_asked at the ends (odd part), its share of the weak clock, the even 2-THz part of the density at the ends, largest speed, density limits,
power that the sheet takes from the clock [ <int n dU/dt dx>, both halves ], and the current of each half of the top gate at 1 THz (charge law of round 1's p6_load.py)."""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
import kin_nl2 as k2
from a85 import A85, M0, M220, deg, loss

EF, C0, W, N0 = 116.62e-3, 3.32 * 8.8541878128e-12 / 5e-9, 0.686e-6, 1e16
T0 = time.time()


def run(d, s, clocks, tau, tee, dx=4.0, M=24, T_end=11.0, lc=None):
    # collisions ten times more frequent = test of the limit against the fluid: then the same extra friction as in the fluid, kappa x exchange rate, kappa = 0.45
    g1 = 2 / (150e-6 * 686e-9 * ka.E ** 2 * 2 * math.sqrt(math.pi * 1e16) / (math.pi * ka.HBAR * 1e6)) * 1e-12
    Xb = [0.0 if not d["lc"] else (0.45 * g1 / math.sqrt(1 + d["si"][b]) if tee < 0.02 else loss(1 + d["si"][b], T=0.0, tau=tau, tee=tee).real) for b in (0, 1)]
    print("   extra friction under the contact, bits 0 and 1: %.4f %.4f per ps" % tuple(Xb))
    rows = [dict(si=d["si"][b], so=d["so"][b], A=A, X=Xb[b]) for A in clocks for b in (0, 1)]
    a = k2.Arms(rows, d["len"], scale=s, lc=d["lc"], tau=tau, tee=tee, dx=dx, M=M)
    if a.dt > 0.6 * tee:
        a.dt = 0.6 * tee
    B, N = a.neq.shape
    acc = dict(k=0, n0=np.zeros((B, N)), n1=np.zeros((B, N), complex), n2=np.zeros((B, N), complex))
    om = 2 * math.pi

    def tr(t, n):
        if t >= T_end - 2.0 - 1e-9:
            e = np.exp(1j * om * (t - 0.5))
            acc["k"] += 1
            acc["n0"] += n
            acc["n1"] += n * (-2j * e)                                       # n = Re( n1 i exp(-iwt) ), the clock is sin = Re( i exp(-iwt) )
            acc["n2"] += n * (2 * e * e)
    o = a.run(T_end=T_end, trace=tr)
    for k in ("n0", "n1", "n2"):
        acc[k] /= acc["k"]
    A = a.A[:, 0]
    # power: < int n dU/dt dx >, U = EF uclk A sin(wt): dU/dt = EF uclk A w cos(wt) = Re( EF uclk A w exp(-iwt) );  n = Re( n1 i exp(-iwt) ):  mean = (1/2) Re( n1 i ) uclk A w EF
    P = 0.5 * om * 1e12 * ((acc["n1"] * 1j).real * a.uclk).sum(1) * A * a.dx * 1e-9 * EF * ka.E * N0 * W
    # current of the right half of the top gate:  charge per area C0 V/2 + e n1/2 over S, C0 V/3 + 2 e n1/3 over the gap;  V = A (1 + GS) EF (volts, 0 K)
    V = A * (1 + ka.G_S) * EF
    top = -a.uclk / ((1 + ka.G_S) / 2) / np.tanh(a.x / (10.0 / 2 / math.atanh(0.8)))      # 1 over S, 4/3 over the gap
    gp = (top - 1) * 3                                                      # 0 over S, 1 over the gap
    r = a.x > 0
    sig = C0 * V[:, None] * (1 / 2 - gp / 6) + ka.E * N0 * acc["n1"] * (1 / 2 + gp / 6)
    I = -1j * om * 1e12 * sig[:, r].sum(1) * a.dx * 1e-9 * W                 # phasor that belongs to V (both with the factor i exp(-iwt))
    return a, o, dict(P=P, V=V, I=I, acc=acc)


def save(k, v):
    p = os.path.join(HERE, "q1_kin.json")
    d = json.load(open(p)) if os.path.exists(p) else {}
    d[k] = v
    json.dump(d, open(p, "w"), indent=1)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        q = arg.split("@")
        nm, s, tau, tee = q[0], float(q[1]), float(q[2]), float(q[3])
        dx, M = (float(q[4]), int(q[5])) if len(q) > 4 else (4.0, 24)
        d = {"A85": A85, "M220": M220, "T4": M0, "T4x": M0}[nm]
        ck = {"T4": (0.005, 0.02, 0.06, 0.10), "T4x": (0.005, 0.02, 0.06, 0.10)}.get(nm) or (0.005, 0.1, d["nominal"][tau])
        a, o, e = run(d, s, ck, tau, tee, dx, M)
        z = o["z"]
        res = []
        print("%s  (dx %.2f nm, %d angles, %d steps per ps; %.0f s)" % (arg, a.dx, M, round(1 / a.dt), time.time() - T0))
        for i, A in enumerate(ck):
            j = slice(2 * i, 2 * i + 2)
            z0, z1 = z[2 * i], z[2 * i + 1]
            D = abs(z1 - z0)
            h2 = np.abs(o["h2"][j, 1])
            res.append(dict(A=A, D=D, D_over_A=D / A, z0=[z0.real, z0.imag], z1=[z1.real, z1.imag], b=o["bmax"][j].tolist(), nmin=o["nmin"][j].tolist(), nmax=o["nmax"][j].tolist(), even2=h2.tolist(), mid2=np.abs(o["h2"][j, 0]).tolist(),
                            drift=o["drift"][j].tolist(), P=e["P"][j].tolist(), V=float(e["V"][2 * i]), I=[[v.real, v.imag] for v in e["I"][j]], where=o["where"][j].tolist()))
            if nm.startswith("T4"):
                print("   clock %.3f: odd 1 THz %.5f, even 2 THz at the ends %.6f, R2 %.4f (middle %.4f) ; speed %.3f v_F, density %.2f to %.2f" % (A, abs(z0), h2[0], h2[0] / abs(z0) ** 2, abs(o["h2"][2 * i, 0]) / abs(z0) ** 2, o["bmax"][2 * i], o["nmin"][2 * i], o["nmax"][2 * i]))
            else:
                print("   clock %.3f: sizes %.4f %.4f, apart %6.1f, D %.4f, D/clock %.3f (kept %.3f) ; speed %.2f %.2f v_F ; density %.2f to %.2f, %.2f to %.2f ; even 2 THz %.4f %.4f ; power %.2f %.2f uW ; gate %.1f mV, current per half %.3f %.3f mA ; settled to %.4f %.4f" % (
                    A, abs(z0), abs(z1), deg(z1 / z0), D, D / A, D / A / res[0]["D_over_A"], *o["bmax"][j], o["nmin"][2 * i], o["nmax"][2 * i], o["nmin"][2 * i + 1], o["nmax"][2 * i + 1], *h2, *(e["P"][j] * 1e6), e["V"][2 * i] * 1e3, *(np.abs(e["I"][j]) * 1e3), *o["drift"][j]))
        save(arg, dict(rows=res, dx=a.dx, angles=M))
        print("   %.0f s" % (time.time() - T0), flush=True)
