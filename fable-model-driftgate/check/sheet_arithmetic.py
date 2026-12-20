"""Arithmetic on the sheet and its gates for "The Fable Computer, Part VI" (Sections 3.4, 4.1, 7.7, 8 and 9).

No model run; Python and numpy only.  Written by the orchestrating session on 20 December 2026, after the third round of
checks on the manuscript.  Four items:

 1. Gate voltages with the sheet's own (quantum) capacitance.  A sheet of density n lies between two gates: the gate that is
    driven (capacitance C_g per area, voltage V) and the other one (C_o, held at 0 V); the sheet's contact is at 0 V.  Charge:
    e dn = C_g (V - phi) - C_o phi.  The sheet's electrochemical potential stays at 0, so phi = d(mu) / e.  Hence
        V = e dn / C_g + (d(mu) / e) (1 + C_o / C_g),
    and for a small shift V = (e dn / C_g) [1 + (C_g + C_o) / C_q].  The first term alone is the parallel-plate rule.
    mu(n, T) is the chemical potential of graphene (linear bands, electrons minus holes = n).  Two values of Part V's
    field-level model (Part V, Section 3.2) test the rule: 23.5 mV on 2/2/2 and 36.7 mV on 10/5/5 for 10 % of the density.
 2. The wave speed of a stretch: Part I's Eq. (1), s = v_F (1 + g) / sqrt(1 + 2 g) (no collisions between the electrons), against
    the form with frequent collisions, s = v_F sqrt((1 + g) / 2); g = C_q d_eff / (eps0 eps), 1/d_eff = 1/d_top + 1/d_below.
 3. The exponent of the wave impedance of a stretch against the density, with and without the mass factor m = sqrt(h_s):
    Z = m K / s, s = sqrt(K h_s), K(h_s) = [s(h_s n0) / s(n0)]^2 / h_s (times a constant).
 4. The tilt of the rest density along the cell by the voltage that drives the drift.

usage: python sheet_arithmetic.py"""
import math
import numpy as np

e = 1.602176634e-19; eps0 = 8.8541878128e-12; hbar = 1.054571817e-34; kB = 1.380649e-23; me = 9.1093837015e-31
vF = 1.0e6; eps = 3.32; n0 = 1.0e16; T = 353.0
kF = math.sqrt(math.pi * n0)
CQ0 = 2 * e * e * kF / (math.pi * hbar * vF)                     # quantum capacitance at T = 0, as in Part I's Eq. (1)
u = np.linspace(0, 80, 800001); du = u[1] - u[0]


def C(d_nm):
    return eps0 * eps / (d_nm * 1e-9)


def F1(a):
    y = u / (1 + np.exp(np.clip(u - a, -700, 700)))
    return float((y.sum() - 0.5 * (y[0] + y[-1])) * du)


def mu(n):
    """chemical potential in volts at net density n and temperature T"""
    lo, hi = 0.0, 12.0
    for _ in range(50):
        m = 0.5 * (lo + hi)
        if 2 * (kB * T) ** 2 / (math.pi * (hbar * vF) ** 2) * (F1(m) - F1(-m)) < n:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi) * kB * T / e


MU0 = mu(n0)
CQT = 2 * e * e * kB * T / (math.pi * (hbar * vF) ** 2) * math.log(2 * (1 + math.cosh(MU0 * e / (kB * T))))


def volt(dg, do, s):
    """(parallel plates, with the sheet) in mV for a shift s of the rest density; driven gate at dg, other gate at do (nm)"""
    pp = e * n0 * s / C(dg)
    return 1e3 * pp, 1e3 * (pp + (mu(n0 * (1 + s)) - MU0) * (1 + C(do) / C(dg)))


def small(dg, do):
    return 1 + (C(dg) + C(do)) / CQT


print('1. gate voltages at %.0f K: mu(n0) = %.4f eV, C_q = %.5f F/m2 (%.5f at T = 0); C(2 nm) %.5f, C(5 nm) %.5f, C(10 nm) %.5f F/m2' % (T, MU0, CQT, CQ0, C(2), C(5), C(10)))
for name, dt, ds, ref in (('2/2/2', 2, 2, 23.5), ('10/5/5', 10, 5, 36.7), ('5/5/5', 5, 5, None), ('10/2/2', 10, 2, None)):
    pp = 1e3 * e * n0 * 0.1 / C(ds); f = small(ds, dt)
    print('   S gate on %-7s 10 %% of the density: parallel plates %6.2f mV, with the sheet %6.2f mV (factor %.3f)%s' % (
        name + ',', pp, pp * f, f, '' if ref is None else '; Part V, field level: %.1f mV (%+.1f %%)' % (ref, 100 * (pp * f / ref - 1))))
for name, dt, ds, levels in (('5/5/5', 5, 5, (-0.20, 0.40, -0.05, 0.029, 0.105)), ('10/2/2', 10, 2, (-0.20, 0.40))):
    for s in levels:
        a, b = volt(ds, dt, s)
        print('   S gate on %-7s shift %+.3f: parallel plates %+7.1f mV, with the sheet %+7.1f mV (factor %.3f)' % (name + ',', s, a, b, b / a))
    a0, b0 = volt(ds, dt, -0.20); a1, b1 = volt(ds, dt, 0.40)
    print('   S gate on %-7s step from -0.20 to +0.40: %.1f and %.1f mV (factor %.3f)' % (name + ',', a1 - a0, b1 - b0, (b1 - b0) / (a1 - a0)))
for A in (0.060, 0.075):
    print('   top gate of 5/5/5, clock %.3f: parallel plates %.1f mV, with the sheet %.1f mV' % (A, 1e3 * e * n0 * A / C(5), 1e3 * e * n0 * A / C(5) * small(5, 5)))


def g_of(dt, db):
    return CQ0 / (eps0 * eps) * 1e-9 / (1 / dt + 1 / db)


def s1(g):
    return (1 + g) / math.sqrt(1 + 2 * g)


print('2. wave speed over the Fermi velocity: Part I, Eq. (1) | form with frequent collisions | difference')
for name, dt, db in (('S stretch, 5/5/5', 5, 5), ('gap, 5/5/5', 5, 10), ('S stretch, 2/2/2', 2, 2), ('gap, 2/2/2', 2, 4)):
    g = g_of(dt, db); h = math.sqrt((1 + g) / 2)
    print('   %-17s g = %.3f: %.3f | %.3f | %+.1f %%' % (name, g, s1(g), h, 100 * (h / s1(g) - 1)))

print('3. exponent of the wave impedance against the density at h_s = 1: without the mass factor | with it')
for name, dt, db in (('S stretch, 5/5/5', 5, 5), ('S stretch, 2/2/2', 2, 2)):
    g = g_of(dt, db); d = 1e-3
    lnK = [math.log(s1(g * math.sqrt(h)) ** 2 / h) for h in (1 - d, 1 + d)]
    eK = (lnK[1] - lnK[0]) / math.log((1 + d) / (1 - d)); es = 0.5 * (1 + eK)
    print('   %-17s %.3f | %.3f' % (name, eK - es, eK - es + 0.5))

mstar = hbar * kF / vF; v = 1.39e5; tau = 0.85e-12; L = 357.4e-9
dV = mstar * v / (e * tau) * L
print('4. drift %.3g m/s, mass %.4f m_e, lifetime 0.85 ps: voltage along the cell %.2f mV; tilt of the rest density between two gates 5 nm away:' % (v, mstar / me, 1e3 * dV))
print('   parallel plates %.2f %%, with the sheet %.2f %%' % (100 * dV / (e * n0 / (2 * C(5))), 100 * dV / (e * n0 / (2 * C(5)) + e * n0 / CQT)))
