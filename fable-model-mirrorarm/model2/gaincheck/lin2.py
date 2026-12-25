# -*- coding: utf-8 -*-
"""Exact small waves of a closed or loaded mirrored cell in the frequency domain (uniform level, 10-nm edges), by integration of two complex equations on the right half with a fine step.
Phi = (h_s/m)(m K dh - V) + nu^ s dh,  dh = (Phi + (h_s/m) V)/(K h_s + nu^ s),  Phi_x = -(s + 1/tau) q,  q_x = -s dh   (both laws)
wall: q(L) = 0;  wire: Phi(L) = (h_s/m)(1/(s X) + z) q(L).   odd wave: Phi(0) = 0 (density odd);  even wave: q(0) = 0.
test: the 2-THz even answer to a small voltage on Si and the 1-THz odd answer to +-v on So, against my two programs."""
import sys

from model2 import *


def answer(cell, gate_, harm, odd, tau=TAU, nu0=NU0, load=None, n=8000, amp=1.0, f0=F0):
    """per unit amplitude (sine) of the gate's shift (form V): dict of complex amplitudes dh(0), dh(L), q(L), U"""
    s = 1j * harm * 2 * math.pi * f0
    L = sum(cell["len"]) / LU
    x = np.linspace(0, L, 2 * n + 1)
    r = dict(cell, gates=[gate_])
    hs, m, K, pots = coefficients(r, x, np.zeros(len(x)))
    V = pots[gate_] * amp
    nh = nu0 / (1 + s * TEE)
    al = hs / m
    den = K * hs + nh * s
    dx = L / n

    def f(i, y, drive):
        Phi, q = y
        dh = (Phi + (al[i] * V[i] if drive else 0.0)) / den[i]
        return np.array([-(s + 1 / tau) * q, -s * dh])

    def run(y, drive):
        for k in range(n):
            i = 2 * k
            k1 = f(i, y, drive)
            k2 = f(i + 1, y + 0.5 * dx * k1, drive)
            k3 = f(i + 1, y + 0.5 * dx * k2, drive)
            k4 = f(i + 2, y + dx * k3, drive)
            y = y + dx / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        return y
    start = (np.array([0.0, 1.0], complex) if odd else np.array([1.0, 0.0], complex))
    # the odd wave: density and potential odd -> Phi + al V odd; V of the odd gate pair is odd, zero at x = 0
    a = run(start, False)
    b = run(np.array([0.0, 0.0], complex), True)
    if load is None:
        c = -b[1] / a[1]
    else:
        zz = al[-1] * (1 / (s * load["X"]) + load["R"] / ZU)
        c = -(b[0] - zz * b[1]) / (a[0] - zz * a[1])
    y0, yL = c * start, c * a + b
    return dict(dh0=(y0[0] + al[0] * V[0]) / den[0], dhL=(yL[0] + al[-1] * V[-1]) / den[-1], qL=yL[1], U=yL[1] / (s * load["X"]) if load else 0.0)


if __name__ == "__main__":
    from tdg2 import DG, LOADED, X_of, phasor, stack
    from fd2 import FD
    LD = dict(X=X_of(7.9, 94.3), R=57.2)
    gS, gG, tS, tG = stack(LOADED["stack"])
    f = (1 - tS) / stiff(1.0, gS)
    r = answer(LOADED, "SoR", 1, True, load=LD)
    print("odd 1-THz wave, +-v on So: wire / input %.5f (exact, steady);  without load: density at the wall minus the asked %.5f" % (abs(r["U"]) * f, abs(answer(LOADED, "SoR", 1, True)["dhL"] - 1 * stiff(1.0, gS) / stiff(1.309, gS) / math.sqrt(1.309))))
    e = answer(LOADED, "Si", 2, False, load=LD)
    e1 = answer(LOADED, "Si", 2, False)
    print("even 2-THz wave, voltage on Si, per unit: density at the middle %.5f, at the wall %.5f, wire %.5f, current %.5f;   without load %.5f, %.5f" % (abs(e["dh0"]), abs(e["dhL"]), abs(e["U"]), abs(e["qL"]), abs(e1["dh0"]), abs(e1["dhL"])))
    a = 1e-4
    rows = [dict(LOADED, load=LD, dr=[("Si", 2, a, 0.0, "cw")], law="G"), dict(LOADED, load=LD, dr=[("SoR", 1, a, 0.0, "cw"), ("SoL", 1, -a, 0.0, "cw")], law="G")]
    te = 14 * T0
    for name, d in (("elements 4-4-2 p5", DG(rows, ne=(4, 4, 2), p=5)), ("differences 100", FD(rows, N=100)), ("differences 200", FD(rows, N=200))):
        ts, ys = [], []
        while d.t < te + d.dt:
            if d.t > te - T0 - 3 * d.dt:
                ts.append(d.t)
                if isinstance(d, DG):
                    k = d.Ne // 2
                    ys.append([d.h[0, k, 0] - 1.309, d.h[-1, -1, 0] - 1.309, d.Uw[1, 0], d.Uw[1, 1], d.h[-1, -1, 1] - 1.309])
                else:
                    h = d.y[0]
                    ex = lambda q, w: (9 * q[0] - q[1]) / 8
                    ys.append([(9 * h[d.N, 0] - h[d.N + 1, 0]) / 8 - 1.309, 1.875 * h[-1, 0] - 1.25 * h[-2, 0] + 0.375 * h[-3, 0] - 1.309, d.y[3][1, 0], d.y[3][1, 1], 1.875 * h[-1, 1] - 1.25 * h[-2, 1] + 0.375 * h[-3, 1] - 1.309])
            d.step1()
        ts, ys = np.array(ts), np.array(ys)
        z2 = [abs(phasor(ts, ys[:, i:i + 1], te, harm=2)[0]) / a for i in (0, 1, 2)]
        z1 = [abs(phasor(ts, ys[:, i:i + 1], te)[0]) / a for i in (3,)]
        print("%-20s even 2-THz: middle %.5f, wall %.5f, wire %.5f;   odd 1-THz: wire / input %.5f" % (name, *z2, z1[0] * f), flush=True)
