# -*- coding: utf-8 -*-
"""Ballistic limit of one metal contact to graphene, and what the bias current does at the contact.

Own short calculation for questions P1, P2 and P5 of the contact test.  No model of the cell is run.

(1) T = 0.  A sheet of width W with density n has M = 2 k_F W / (2 pi) = k_F W / pi channels per spin and valley, 4 for spin and valley.
    Two perfect contacts and no scattering:  R2 W = (h / 4 e^2) pi / k_F.   One contact is given half of it:  R1 W = pi h / (8 e^2 k_F).
    The same number from the flux through one contact: electrons that come out of the metal are in balance with it (shift 0), those that
    arrive are the drifting Fermi circle A + 2 B cos(theta):  B = -A/pi + B/2, so A = -(pi/2) B and R1 = (pi/4) m v_F / (n e^2).
(2) Temperature.  The gates fix the net density n - p.  Channels at energy E: |E| W / (pi hbar v_F).  Average over -df/dE:
    <|E|> = 2 kT ln(2 cosh(mu / 2kT)).
(3) The extrapolated ("Milne") value for a sheet with friction: R = z0 m v_F / (n e^2), z0 = 0.8183 in two dimensions (computed in p1_kinetic).
"""
import math
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import quad

h = 6.62607015e-34
hbar = h / (2 * math.pi)
e = 1.602176634e-19
kB = 1.380649e-23
vF = 1.0e6
eps0 = 8.8541878128e-12


def kF(n):
    return math.sqrt(math.pi * n)


def r_one_contact_T0(n):
    return math.pi * h / (8 * e * e * kF(n)) * 1e6          # ohm um


def net_density(mu, T):
    """n - p of graphene, 1/m^2 (numerical integration of the density of states)."""
    kT = kB * T
    f = lambda x: x / (1 + math.exp(min(700.0, x - mu / kT))) - x / (1 + math.exp(min(700.0, x + mu / kT)))
    val, _ = quad(f, 0, 60 + abs(mu / kT), limit=400)
    return 2 / math.pi * (kT / (hbar * vF)) ** 2 * val


def mu_of(n, T):
    EF = hbar * vF * kF(n)
    if T == 0:
        return EF
    # solved in units of the Fermi energy (a first version searched in joules, where the default tolerance is far above E_F)
    x = brentq(lambda s: net_density(s * EF, T) / n - 1.0, 0.0, 1.5, xtol=1e-12, rtol=1e-12)
    assert abs(net_density(x * EF, T) / n - 1) < 1e-8
    return x * EF


def mean_absE(mu, T):
    x = mu / (2 * kB * T)
    return 2 * kB * T * (abs(x) + math.log1p(math.exp(-2 * abs(x))))


print("m v_F/(n e^2) at 1e12 per cm^2 = %.3f ohm um;  x pi/4 = %.3f;  pi h/(8 e^2 k_F) = %.3f;  x 0.8183 = %.3f" % (
    hbar * kF(1e16) / (1e16 * e * e) * 1e6, math.pi / 4 * hbar * kF(1e16) / (1e16 * e * e) * 1e6, r_one_contact_T0(1e16),
    0.8183 * hbar * kF(1e16) / (1e16 * e * e) * 1e6))

print("\none perfect contact, ohm um, against the density next to it and the temperature (net density fixed by the gates)")
print("  n (1e12)   T = 0   296 K   353 K   | E_F (meV), mu(353 K) (meV)")
for n in (0.5, 0.8, 1.0, 1.4, 2.0, 3.0, 5.0, 6.2, 10.0, 33.0):
    N = n * 1e16
    r0 = r_one_contact_T0(N)
    EF = hbar * vF * kF(N)
    out = []
    for T in (296.0, 353.0):
        mu = mu_of(N, T)
        out.append(r0 * EF / mean_absE(mu, T))
    print("  %7.1f  %6.1f  %6.1f  %6.1f   | %.1f, %.1f" % (n, r0, out[0], out[1], EF / e * 1e3, mu_of(N, 353.0) / e * 1e3))

print("\nwhich density has to stand next to the contact for a published value to be possible at all (T = 0 rule, 57.19/sqrt(n)):")
for R in (10, 20, 23, 30, 45, 57.2, 69, 100, 150, 200):
    print("   %6.1f ohm um: n >= %5.2f e12 per cm^2" % (R, (r_one_contact_T0(1e16) / R) ** 2))

# corrected: a first version used R = 57.2/t, which is half of a two-terminal formula for two barriers in series and not the resistance that the
# transfer-length method gives for one contact on a long sheet.  Flux balance with a share t that goes over:
# (1 - A pi/2 ...) -> R = (pi/4) (2 - t)/t in units of m v_F/(n e^2); p1_table.py confirms it with the kinetic equation (R at 1 GHz).
print("\nhow open is a contact of resistance R?  share t of the arriving electrons that go over, R = 57.2/sqrt(n) x (2 - t)/t (one contact on a long sheet, T = 0):")
for n, R in ((1.0, 57.2), (1.0, 63.3), (1.0, 100), (1.0, 150), (1.0, 200), (2.75, 150), (3.0, 100)):
    b = r_one_contact_T0(n * 1e16)
    t = 2 / (1 + R / b)
    print("   n = %.2f, %6.1f ohm um: t = %.2f ;  the same t at n = 1.0 gives %.0f, at 0.8 %.0f, at 1.4 %.0f ohm um" % (
        n, R, t, *(r_one_contact_T0(m * 1e16) * (2 - t) / t for m in (1.0, 0.8, 1.4))))

print("\nthe steady drop of the bias current at the contact, design D: 223 A/m")
J = 223.0
Rsheet = 1.869179e-32 / (1e16 * e * e * 0.85e-12)
L = 357.402e-9
PHIU, KS = 0.634014, 0.361032
Cq_unit = hbar * vF * kF(1e16) / 2 / e              # volt of chemical potential per unit of h (delta n = n0): E_F/2
g = 2 * e * e * kF(1e16) * 2.5e-9 / (math.pi * eps0 * 3.32 * hbar * vF)
print("   sheet %.1f ohm per square, %.1f ohm um over the cell length; drift voltage over the cell %.2f mV; drift heat %.2f W/m" % (
    Rsheet, Rsheet * L * 1e6, J * Rsheet * L * 1e3, J * J * Rsheet * L))
print("   gates 5 nm above and below: C_q/C = %.3f; volt per unit density: model %.4f (m K PHIU), electrochemical %.4f, parallel plates (both gates) %.4f" % (
    g, PHIU * KS, Cq_unit * (1 + g), Cq_unit * g))
for R in (20, 57.2, 100, 150, 200):
    V = J * R * 1e-6
    print("   R %6.1f ohm um: drop %.1f mV = %.1f %% of the rest density if the gates are held against the lead; heat %.2f W/m = %.1f times the drift heat of the whole cell" % (
        R, V * 1e3, 100 * V / (Cq_unit * (1 + g)), J * V, J * V / (J * J * Rsheet * L)))
