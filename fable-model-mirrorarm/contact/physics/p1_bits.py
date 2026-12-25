# -*- coding: utf-8 -*-
"""The wave for unequal bits against the contact law, in the linear fluid line of p4_noise.py (no drift, no slot, abrupt steps).  NOT one of the cell codes.

T_b = density at the drain per density that the clock asks for at the source end, bit b (density 0.8 or 1.4 under the first S gate).
D = |T_1 - T_0| = the wave that tells the two bits apart, per unit clock.
Contact laws compared:  R the same for both bits;  R as n^(-1/2) with the same value at density 1;  R = (R1 - 57.2) + 57.2 n^(-1/2): only the part that no contact can
remove follows the density (this law fits the two points read from Fig. 1D of Wang et al. 2013, see the last lines);  the kinetic values of p1_table.py (perfect contact, 353 K, form h).
"""
import contextlib
import io
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    from p4_noise import Line, f0

C0, C1 = Line(0.8), Line(1.4)


def T(c, R, f=f0):
    return c.transfer(f, R * 1e-6)[0] * c.mK(0) / c.mK(2)


def D(R0, R1, f=f0):
    a, b = T(C0, R0, f), T(C1, R1, f)
    return abs(b - a), a, b


d00 = D(0, 0)[0]
print("1 THz.  D without a contact = %.3f (sizes %.2f and %.2f, angle %.1f deg)" % (d00, abs(D(0, 0)[1]), abs(D(0, 0)[2]), abs(math.degrees(np.angle(D(0, 0)[2] / D(0, 0)[1])))))
print(" R (ohm um)  | same R for both bits: D, share of the ideal cell | R as n^(-1/2): R of bit 0 / bit 1, D, share | second / first")
for R in (10.0, 20.0, 30.0, 45.0, 57.2, 65.0, 100.0, 150.0, 200.0):
    a = D(R, R)[0]
    r0, r1 = R / math.sqrt(0.8), R / math.sqrt(1.4)
    b = D(r0, r1)[0]
    print("  %6.1f     |  %.3f   %5.1f %%                                  | %5.1f / %5.1f    %.3f   %5.1f %%             | %.2f" % (R, a, 100 * a / d00, r0, r1, b, 100 * b / d00, b / a))
k = D(74.0 - 0 + 2.7j, 54.6 + 1.7j)[0]
print("  perfect contact at 353 K, kinetic values in form h (74.0+2.7i for bit 0, 54.6+1.7i for bit 1): D = %.3f = %.1f %% of the ideal cell" % (k, 100 * k / d00))
print("\n third law, R = (R1 - 57.2) + 57.2 n^(-1/2):  R of bit 0 / bit 1, D, share of the ideal cell, D / D with the same R for both bits")
for R in (57.2, 65.0, 100.0, 150.0, 200.0):
    r0, r1 = R - 57.2 + 57.2 / math.sqrt(0.8), R - 57.2 + 57.2 / math.sqrt(1.4)
    b = D(r0, r1)[0]
    print("  %6.1f     | %5.1f / %5.1f    %.3f   %5.1f %%   %.2f" % (R, r0, r1, b, 100 * b / d00, b / D(R, R)[0]))
print("  Wang et al. 2013, Fig. 1D, electrons (own reading, uncertain by about a tenth): 195 at 1.0 and 150 at 2.75 x 10^12.  Limit at 296 K there: 61.8 and 35.5.  Rest: %.0f and %.0f ohm um.  Exponent of a plain power law: %.2f" % (195 - 61.8, 150 - 35.5, math.log(150 / 195) / math.log(2.75)))
print("\nD against the frequency (0.8, 0.9, 1.0, 1.1, 1.2 THz), same R / R as n^(-1/2)")
for R in (0.0, 57.2, 100.0, 150.0, 200.0):
    print("  %6.1f   " % R + "   ".join("%.3f / %.3f" % (D(R, R, f)[0], D(R / math.sqrt(0.8), R / math.sqrt(1.4), f)[0]) for f in (0.8e12, 0.9e12, 1.0e12, 1.1e12, 1.2e12)))
print("\nD / D with one R for both bits, when R follows the bit's density as n^(-a), 1 THz")
print("       a =      " + "  ".join("%5.2f" % a for a in (0.0, 0.05, 0.1, 0.15, 0.2, 0.26, 0.3, 0.4, 0.5, 0.57, 0.7)))
for R in (57.2, 65.0, 100.0, 114.1, 150.0, 170.0, 200.0, 225.6):
    print("  R %6.1f      " % R + "  ".join("%5.2f" % (D(R * 0.8 ** -a, R * 1.4 ** -a)[0] / D(R, R)[0]) for a in (0.0, 0.05, 0.1, 0.15, 0.2, 0.26, 0.3, 0.4, 0.5, 0.57, 0.7)))
print("  (0.57 is about the exponent of the measured value of one contact at 353 K with the same open share for both bits: 129.7 / 94.2 at 0.8 / 1.4)")

# The clock is one gate voltage for both bits.  The plan (and Part VI) turn it into the same density swing for both bits (parallel plates).  With the sheet's own
# capacitance the swing is C V G/(1 + G), G = C_q/C ~ sqrt(n):  a little more for the denser bit.
GS = 2.33562
q = lambda n: GS * math.sqrt(n) / (1 + GS * math.sqrt(n)) / (GS / (1 + GS))
print("\nThe same with the sheet's own capacitance in the clock's swing (factor %.3f for bit 0, %.3f for bit 1);  D / D of the plan's law (a = 0, no such factor)" % (q(0.8), q(1.4)))
print("       a =      " + "  ".join("%5.2f" % a for a in (0.0, 0.05, 0.1, 0.15, 0.2, 0.26, 0.3, 0.4, 0.5, 0.57, 0.7)))
for R in (0.0, 57.2, 65.0, 100.0, 150.0, 200.0):
    row = []
    for a in (0.0, 0.05, 0.1, 0.15, 0.2, 0.26, 0.3, 0.4, 0.5, 0.57, 0.7):
        t0_, t1_ = T(C0, R * 0.8 ** -a) * q(0.8), T(C1, R * 1.4 ** -a) * q(1.4)
        row.append(abs(t1_ - t0_) / D(R, R)[0])
    print("  R %6.1f      " % R + "  ".join("%5.2f" % v for v in row))
print("\nWhat D is made of, one R for both bits: size of bit 1's wave over bit 0's, angle between them, and the part of D that comes from the angle alone (equal sizes)")
for R in (0.0, 57.2, 100.0, 150.0, 200.0):
    d, x, y_ = D(R, R)
    ang = abs(np.angle(y_ / x))
    print("  R %6.1f   size ratio %.3f   angle %.1f deg   D %.3f   from the angle alone %.3f" % (R, abs(y_ / x), math.degrees(ang), d, 2 * math.sqrt(abs(x) * abs(y_)) * math.sin(ang / 2)))
