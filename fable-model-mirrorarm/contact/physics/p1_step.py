# -*- coding: utf-8 -*-
"""A by-product: the density step under a gate edge has a resistance of its own.  Follows from p1_bits_kin.py; NOT one of the cell codes.

Prediction (written before this run): the step is short against the free path between electron-electron collisions, so the number of channels on the
thinner side limits the flow:  R_step = 57.19 ohm um x (1/sqrt(n_small) - 1/sqrt(n_large)):  6.7 for 0.8 | 1.0 and 8.9 for 1.0 | 1.4.
Test: put this resistance into the fluid line 2 at the step (x = 136 nm) and compare with the kinetic answer of the cell without a contact.
RESULT OF THE FIRST RUN: the prediction FAILED; the best fits were 1.6 and 2.2 to 2.7 ohm um.  It had left out that the electrons on the dense side drift as well.
Flux balance with a drifting Fermi circle on both sides (written after the first run), sin(a) = sqrt(n_small/n_large):
   R_step = 57.19/sqrt(n_small) x (pi/2 - a - sin a cos a)/(pi/2):  2.6 for 0.8 | 1.0 and 4.1 for 1.0 | 1.4.  Both numbers are printed below.
"""
import contextlib
import io
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import p4_noise
    from p4_noise import Line, LEN
    from p1_table import F_of
from p1_bits_kin import kinetic, GB, VF, TEE


def fluid_step(n1, Rstep, R=0.0, T=0.0, kind=2, f=1e12):
    c = Line(n1)
    if kind == 2:
        n = [n1, 1.0, 1.0]
        F = [F_of(v, T) for v in n]
        c.s = [VF * math.sqrt((1 + GB[i] * math.sqrt(n[i]) * F[i]) / 2) for i in range(3)]
        c.l = [l / q for l, q in zip(c.l, F)]
    A, B, C, D = 1, 0, 0, 1
    for i in range(3):
        a, b, cc, d = c.abcd(i, f, LEN[i])
        A, B, C, D = A * a + B * cc, A * b + B * d, C * a + D * cc, C * b + D * d
        if i == 0:
            A, B, C, D = A, A * Rstep * 1e-6 + B, C, C * Rstep * 1e-6 + D
    return 1 / (A + R * 1e-6 * C) * c.mK(0) / c.mK(2)


pred = {n1: 57.19 * abs(1 / math.sqrt(n1) - 1) for n1 in (0.8, 1.4)}
print("first prediction for the step (failed): %.1f ohm um (0.8 | 1.0), %.1f ohm um (1.4 | 1.0)" % (pred[0.8], pred[1.4]))


def balance(n1):
    lo, hi = min(n1, 1.0), max(n1, 1.0)
    a = math.asin(math.sqrt(lo / hi))
    return 57.19 / math.sqrt(lo) * (math.pi / 2 - a - math.sin(a) * math.cos(a)) / (math.pi / 2)


pred = {n1: balance(n1) for n1 in (0.8, 1.4)}
print("flux balance with drift on both sides (written afterwards): %.1f and %.1f ohm um; used below" % (pred[0.8], pred[1.4]))
for tee in (0.004e-12, 0.02e-12, TEE):
    p4_noise.tee, p4_noise.nu0 = tee, VF ** 2 * tee / 4
    print("electron-electron time %.3f ps, zero temperature, no contact, 1 THz" % (tee * 1e12))
    for n1 in (0.8, 1.4):
        k = kinetic(1e12, n1, "odd", tee=tee, grade=11 if tee < 0.05e-12 else 7)
        f0_, f1_ = fluid_step(n1, 0.0), fluid_step(n1, pred[n1])
        g = np.linspace(0, 40, 801)
        best = g[np.argmin([abs(fluid_step(n1, r) - k) for r in g])]
        print("   n1 = %.1f: kinetic %.3f%+.3fi | fluid without step resistance %.3f%+.3fi (size ratio %.3f) | with the predicted one %.3f%+.3fi (size ratio %.3f, angle %+.1f deg) | best fit %.1f ohm um" % (
            n1, k.real, k.imag, f0_.real, f0_.imag, abs(k / f0_), f1_.real, f1_.imag, abs(k / f1_), math.degrees(np.angle(k / f1_)), best), flush=True)
p4_noise.tee, p4_noise.nu0 = TEE, VF ** 2 * TEE / 4
a = [fluid_step(n1, 0.0, kind=1) for n1 in (0.8, 1.4)]
b = [fluid_step(n1, pred[n1], kind=1) for n1 in (0.8, 1.4)]
print("effect on the model's own line (speeds 1.401 and 1.530 v_F), 1 THz, no contact: sizes %.2f %.2f, D %.2f  ->  with the step's resistance %.2f %.2f, D %.2f" % (abs(a[0]), abs(a[1]), abs(a[1] - a[0]), abs(b[0]), abs(b[1]), abs(b[1] - b[0])))
for R in (57.2, 150.0):
    a = [fluid_step(n1, 0.0, R=R, kind=1) for n1 in (0.8, 1.4)]
    b = [fluid_step(n1, pred[n1], R=R, kind=1) for n1 in (0.8, 1.4)]
    print("   the same with a contact of %.1f ohm um: D %.3f -> %.3f" % (R, abs(a[1] - a[0]), abs(b[1] - b[0])))
