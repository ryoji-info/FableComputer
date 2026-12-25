# -*- coding: utf-8 -*-
"""P2: decay time and quality factor of the odd wave near 1 THz as a function of the friction time (kinetic, M0 without a contact, levels 0 / 0; thermal part in or out),
and the friction times that follow from measured resistances."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from p1_thermal import X

MAIN = (136.056, 85.290, 136.056)


def odd(tau, T, thermal, scale=1.0):
    def fun(f):
        rg = ka.arm(MAIN, 0.0, 0.0, 0.0, T=T, scale=scale)
        ex = [X(r["n"], T, f, tau) if thermal else 0.0 for r in rg]
        return complex(ka.solve(rg, f, "odd", T=T, tau=tau, drives=("V",), iso=True, extra=ex, nth=10, grade=4)[0])
    return ka.pole(fun, 0.85 / scale - 0.13j)


if __name__ == "__main__":
    print("odd wave of M0, no bits, no contact; lengths scaled so that it rings at 1 THz")
    for T in (295.0, 353.0):
        for thermal in (False, True):
            for tau in (0.30, 0.44, 0.85, 1.2, 2.0, 1e6):
                z = odd(tau, T, thermal)
                z = odd(tau, T, thermal, scale=z.real)
                z = odd(tau, T, thermal, scale=z.real) if abs(z.real - 1) > 0.02 else z
                print("   T %.0f K, thermal part %-5s friction time %9.2f ps: rings at %.3f THz, decay time of the size %.2f ps, Q %.2f" % (T, thermal, tau, z.real, -1 / (2 * math.pi * z.imag), -z.real / 2 / z.imag), flush=True)
    e, n = 1.602176634e-19, 1e16
    EF = 0.11663
    print("\nfriction time from a sheet resistance at 1e12 per cm^2: tau = EF/(e v^2 n e rho)")
    for nm, rho in (("30 ohm at 300 K, grown with T to 353 K (Chen 2008)", 30 * 353 / 300), ("33 ohm at 290 K, grown with T to 353 K (Purdie 2018)", 33 * 353 / 290),
                    ("half of 33 ohm from optical phonons of 150 meV at 290 K, both parts carried to 353 K", 16.5 * 353 / 290 + 16.5 * (math.exp(0.150 / 8.617e-5 / 290) - 1) / (math.exp(0.150 / 8.617e-5 / 353) - 1)),
                    ("Purdie's whole fit at 290 K: 1/(n e 21.7) + 33 ohm", 1 / (n * e * 21.7) + 33),
                    ("the same at 353 K, phonon part 40.2 ohm", 1 / (n * e * 21.7) + 33 * 353 / 290), ("the same at 353 K, phonon part with optical phonons", 1 / (n * e * 21.7) + 16.5 * 353 / 290 + 16.5 * (math.exp(0.150 / 8.617e-5 / 290) - 1) / (math.exp(0.150 / 8.617e-5 / 353) - 1))):
        mu = 1 / (n * e * rho)
        print("   %-90s rho %.1f ohm, mobility %.0f cm^2/Vs, friction time %.2f ps" % (nm, rho, mu * 1e4, mu * EF / 1e12 * 1e12))
    print("   the plan's 0.85 ps: rho %.1f ohm, mobility %.0f cm^2/Vs" % (EF / (n * e * 0.85e-12 * 1e12), 0.85 / EF * 1e4))
    print("Q at 1 THz = pi f x decay time of the size: " + ", ".join("%.2f ps: %.1f" % (t, math.pi * t) for t in (0.38, 0.5, 0.6, 0.75, 1.0, 1.18)))
