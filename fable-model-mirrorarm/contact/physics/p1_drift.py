# -*- coding: utf-8 -*-
"""What a contact does to the drift gain: a uniform lossy line with drift, closed formula.  NOT one of the cell codes, no slot, no steps.

Wave speeds u + s (with the drift) and u - s (against it).  Source end: the plan's law, m K (n1 - A) = - Z_s q1.  Drain end: q1 = 0.
With zeta = R / (wave impedance 102.0 ohm um) and M = u/s, n1 = a exp(i kp x) + b exp(-i km x):
   a [1 + zeta (1 + M)] + b [1 - zeta (1 - M)] = A ;   b = a (1 + M)/(1 - M) exp(i kp L) exp(i km L)
   kp = (w + i g)/(u + s),  km = (w + i g)/(s - u),  g = 1/(2 tau) + nu k^2/2 (friction and viscosity, small)
   nu = nu0/(1 + (w tee)^2): the viscous stress has a memory of tee = 0.083 ps.  A first version left this out; its peak in the test was 4.95 instead of 5.32.
The gain of the drift = largest answer at the drain over the frequency with drift / without drift.
Threshold: the round trip gives back what it loses.  Limit to the drift speed in graphene: v_F, that is M = 0.714 at s = 1.401 v_F.
Test: without drift and contact the peak must agree with p4_noise.py's uniform line.
"""
import contextlib
import io
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    from p4_noise import Line, LEN, tau, tee, nu0, speed, gS

s = speed(gS, 1.0)
L = sum(LEN)
Z0 = 102.0
f = np.linspace(0.2e12, 2.0e12, 3601)
w = 2 * np.pi * f


def answer(M, R):
    ze = R / Z0
    g = 1 / (2 * tau) + nu0 / (1 + (w * tee) ** 2) * (w / s) ** 2 / 2
    kp, km = (w + 1j * g) / (s * (1 + M)), (w + 1j * g) / (s * (1 - M))
    Pp, Pm = np.exp(1j * kp * L), np.exp(1j * km * L)
    a = 1 / ((1 + ze * (1 + M)) + (1 - ze * (1 - M)) * (1 + M) / (1 - M) * Pp * Pm)
    return a * Pp * 2 / (1 - M)


def loop(M, R):
    """gain of one round trip at the quarter-wave frequency, size only (1 = threshold)"""
    ze = R / Z0
    w0 = 2 * np.pi * s * (1 - M * M) / (4 * L)
    g = 1 / (2 * tau) + nu0 / (1 + (w0 * tee) ** 2) * (w0 / s) ** 2 / 2
    return (1 - ze * (1 - M)) / (1 + ze * (1 + M)) * (1 + M) / (1 - M) * math.exp(-g * 2 * L / (s * (1 - M * M)))


u0 = Line(1.0, uniform=True)
print("TEST  no drift, no contact: peak %.3f ; uniform line of p4_noise.py %.3f" % (np.abs(answer(0, 0)).max(), max(abs(u0.transfer(x, 0.0)[0]) for x in f[::10])))
Ms = np.linspace(0, 0.95, 9501)
MF = 1.0e6 / s
print("drift equal to the Fermi velocity: M = u/s = %.3f" % MF)
MR = 1 - 1.0e6 / s
print("largest drift that keeps the wave against it at the Fermi velocity (Part VI's rule): M = %.3f, u = %.3f v_F" % (MR, MR * s / 1e6))
print("\n R (ohm um)   threshold M (u in v_F)          loop gain at u = v_F   drift gain in dB at half / 0.7 of the ideal cell's threshold / at the largest drift of the rule   |answer| at the drain without drift, with half the threshold")
lp0 = np.array([loop(M, 0.0) for M in Ms])
Mt0 = Ms[np.argmax(lp0 >= 1)]
for R in (0.0, 10.0, 20.0, 30.0, 45.0, 57.2, 65.0, 100.0, 150.0, 200.0):
    lp = np.array([loop(M, R) for M in Ms])
    ok = lp >= 1
    th = "%.3f (%.2f)" % (Ms[np.argmax(ok)], Ms[np.argmax(ok)] * s / 1e6) if ok.any() else "none up to M = 0.95"
    p = [np.abs(answer(M, R)).max() for M in (0.0, 0.5 * Mt0, 0.7 * Mt0, MR)]
    print("  %6.1f       %-28s    %+.2f                  %5.2f / %5.2f / %s                                   %.3f   %.3f" % (
        R, th, loop(MF, R), 20 * math.log10(p[1] / p[0]), 20 * math.log10(p[2] / p[0]), "%5.2f" % (20 * math.log10(p[3] / p[0])) if loop(MR, R) < 1 else "above threshold", p[0], p[1]))
print("\n the ideal cell's threshold in this line: M = %.3f, u = %.3f v_F.  A negative loop gain means that the contact returns the wave with the opposite sign." % (Mt0, Mt0 * s / 1e6))

# The rule "slowest wave against the drift at least the Fermi velocity" binds first where the density is 0.8 (bit 0): there the fluid is faster and the wave slower.
s0 = speed(gS, 0.8)
J0 = 0.8 * (s0 - 1.0e6)
print("\nwith bit 0 under the first gate the wave there runs at %.3f v_F and the fluid at J/0.8: the rule then allows a drift of %.3f v_F at the most (unshifted cell: %.3f)" % (s0 / 1e6, J0 / 1e6, MR * s / 1e6))
MB = J0 / s
print(" R (ohm um)   gain in dB of this uniform line at that drift (%.2f of the ideal cell's threshold)" % (MB / Mt0))
for R in (0.0, 10.0, 20.0, 30.0, 45.0, 57.2, 65.0, 100.0, 150.0, 200.0):
    g = 20 * math.log10(np.abs(answer(MB, R)).max() / np.abs(answer(0.0, R)).max())
    print("  %6.1f       %s" % (R, "%.2f" % g if loop(MB, R) < 1 else "above threshold"))
print(" heat of the bias against the final design (0.139 v_F): %.1f times at this drift, %.1f times at %.2f v_F" % ((J0 / 0.139e6) ** 2, (MR * s / 0.139e6) ** 2, MR * s / 1e6))
