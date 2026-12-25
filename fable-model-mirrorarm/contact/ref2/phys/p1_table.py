# -*- coding: utf-8 -*-
"""Tables for question P1, made with the two solvers of p1_kinetic.py.

A  Is the contact a resistance that does not depend on the frequency?  (0.1 to 3 THz)
B  A measured (zero-frequency, transfer-length) contact resistance R_dc: which number has to go into the plan's law at 1 THz?
C  Density under the contact (the two bit states) and temperature.
D  Electron-electron time, and a diffuse instead of a mirror-like reflection of the electrons that do not go over.

"Z in the model" = the value of Z_s in the plan's law  m K (h - H0) = - Z_s (q - J)  that gives the kinetic reflection of a small wave in the
fluid model of Part VI (its own wave, with friction and viscosity).  Two forms: 'h' = the law as in the plan (potential m K (h - H0) alone),
'p' = the same with the viscous stress added to the potential (m K (h - H0) - m Pi / h_s).
"""
import math
import sys
import os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p1_kinetic import wiener_hopf, collocation, mode, mode_g, UNIT, G0, lobatto

TAU, TEE = 0.85, 0.083009                                              # ps
PHIU_OVER = 169.75                                                      # ohm um per model unit of impedance


def F_of(n, T):
    """<|E|>/E_F at net density n (1e12 per cm^2) and temperature T"""
    if T == 0:
        return 1.0
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        import p2_ballistic as b
    EF = b.hbar * b.vF * b.kF(n * 1e16)
    return b.mean_absE(b.mu_of(n * 1e16, T), T) / EF


def model_Z(z, f, n=1.0):
    """Z_s (ohm um) in the plan's law that reproduces the ratio z = (1+r)/(1-r) for a small wave of Part VI's fluid model at density n, no drift.
    Model units: K h_s = (s/SU)^2, m = sqrt(h_s); time unit 0.24735 ps, SU = 2.3312e6 m/s."""
    g = G0 * math.sqrt(n)
    s2 = ((1 + g) / math.sqrt(1 + 2 * g) / 2.3312) ** 2
    K, m = s2 / n, math.sqrt(n)
    w = 2 * math.pi * f * 0.24735
    tau, tee, nu0 = 3.4359, 0.3356, 0.01544
    visc = -1j * w * nu0 / (1 - 1j * w * tee)                           # adds to s^2;  Pi = -visc h1 (h_s in units of the density divides out)
    q = np.sqrt(w * (w + 1j / tau) / (s2 + visc))
    # right-going wave h1 = 1: q1 = w/q ;  potential m K h1 ;  stress part of the potential m visc h1 / h_s
    Zh = m * K * q / w                                                   # potential 'h' over current
    Zp = m * (K + visc / n) * q / w
    return z * Zh * PHIU_OVER, z * Zp * PHIU_OVER, Zp * PHIU_OVER


def kin(f, trans=1.0, n=1.0, T=0.0, tee=TEE, tau=TAU, X=6.0, **kw):
    F = F_of(n, T)
    w = 2 * math.pi * f
    G = G0 * math.sqrt(n) * F
    lam = 1 / (1 / (w * tee) + 1 / (w * tau)) if tee else w * tau         # mean free path in units vF/omega
    X = max(X, 14 * lam) if f < 0.7 else X
    r, q = collocation(w * tau, w * tee if tee else None, G, trans=trans, X=X, **kw)
    z = (1 + r) / (1 - r)
    Zw = (1 + 1j / (w * tau)) / q
    unit = UNIT / math.sqrt(n) / F
    return dict(r=r, z=z, Zabs=z * Zw * unit, Zwave=Zw * unit, s=1 / q.real)


def t_of_R(R, n=1.0):
    """share t of the electrons that go over, for a contact whose zero-frequency resistance is R (first-order formula (2-t)/t x 57.19/sqrt n)"""
    x = R / (57.19 / math.sqrt(n))
    return 2 / (1 + x)


def fmt(v):
    return "%6.1f%+5.1fi" % (v.real, v.imag)


if __name__ == "__main__":
    print("A  perfect contact (t = 1), 1e12 per cm^2, zero temperature, against the frequency")
    print("   f (THz)   speed/vF   contact, ohm um     wave impedance      |r|^2    Z in the model, form h   form p")
    for f in (0.001, 0.01, 0.1, 0.3, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0):
        kw = {}
        if f < 0.2:
            kw = dict(X=0.4 * math.sqrt(f), nel=16)
        d = kin(f, **kw)
        a, b, _ = model_Z(d["z"], f)
        print("   %6.3f     %.3f     %s     %s     %.3f     %s        %s" % (f, d["s"], fmt(d["Zabs"]), fmt(d["Zwave"]), abs(d["r"]) ** 2, fmt(a), fmt(b)), flush=True)

    print("\nB  partly open contacts at 1e12: zero-frequency value (computed at 1 GHz) against the value at 1 THz")
    print("   nominal R   share t   R at 1 GHz   |  1 THz: contact (kinetic)   Z in the model, form h   form p   |r|^2")
    for R in (57.19, 70, 100, 150, 200, 300, 500):
        t = t_of_R(R)
        d0 = kin(0.001, trans=t, X=0.4 * math.sqrt(0.001), nel=16)
        d = kin(1.0, trans=t)
        a, b, _ = model_Z(d["z"], 1.0)
        print("   %7.1f     %.3f     %s |  %s            %s       %s    %.3f" % (R, t, fmt(d0["Zabs"]), fmt(d["Zabs"]), fmt(a), fmt(b), abs(d["r"]) ** 2), flush=True)

    print("\nC  perfect contact, density next to it (bit 0: 0.8, rest: 1.0, bit 1: 1.4) and temperature, 1 THz")
    print("   n      T (K)   F       speed/vF   contact at 1 THz    wave impedance     ratio |z|   |r|^2   Z in the model (T = 0 sheet) form h / p")
    for n in (0.8, 1.0, 1.4):
        for T in (0.0, 296.0, 353.0):
            d = kin(1.0, n=n, T=T)
            a, b, _ = model_Z(d["z"], 1.0, n)
            print("   %.1f    %5.0f   %.4f  %.3f     %s     %s     %.3f      %.3f    %s / %s" % (n, T, F_of(n, T), d["s"], fmt(d["Zabs"]), fmt(d["Zwave"]), abs(d["z"]), abs(d["r"]) ** 2, fmt(a), fmt(b)), flush=True)

    print("\nD  electron-electron time (ps), t = 1 and t = 0.55 (nominal 150 ohm um), 1 THz, zero temperature")
    for tee in (0.01, 0.03, 0.083009, 0.16, 0.3, 1.0):
        d1, d2 = kin(1.0, tee=tee, X=6.0 if tee < 0.2 else 16.0), kin(1.0, tee=tee, trans=t_of_R(150), X=6.0 if tee < 0.2 else 16.0)
        print("   tee %.3f: speed %.3f vF; contact %s and %s ohm um" % (tee, d1["s"], fmt(d1["Zabs"]), fmt(d2["Zabs"])), flush=True)
    print("   transmission that falls with the angle, t = t0 cos(theta), t0 = 1: 1 GHz %s, 1 THz %s" % (
        fmt(kin(0.001, trans=lambda c: c, X=0.4 * math.sqrt(0.001), nel=16)["Zabs"]), fmt(kin(1.0, trans=lambda c: c)["Zabs"])))
