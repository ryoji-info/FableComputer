# -*- coding: utf-8 -*-
"""Q4, long contact: extra friction under a side contact from round 1's strip calculation (p1_strip.strip, copied, not changed), with the right share of entering electrons (a85.share),
against the fluid estimate of the plan, G_c v_F^2/(2 m_s) = half of the exchange rate ... see below.
Fluid estimate used by the codes: rate of the exchange, 2/(R_c W C_q), with C_q = e^2 D1 sqrt(n) at 0 K: 0.708/sqrt(n) per ps for 150 ohm um and 0.686 um; the codes take kappa times this number as extra friction.
Written: q4_strip.json, q4_strip.out"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from a85 import loss, share

D1 = 2 * math.sqrt(math.pi * 1e16) / (math.pi * ka.HBAR * 1e6)


def exch(n, W, rc=150.0, T=0.0):
    """rate of the exchange with the lead, per ps"""
    return 2 / (rc * 1e-6 * W * 1e-9 * ka.E ** 2 * D1 * math.sqrt(n) * ka.F_of(n, T)) * 1e-12


if __name__ == "__main__":
    out = []
    for tau in (0.85, 0.40):
        for T in (0.0, 353.0):
            for W in (343.0, 686.0, 1029.0):
                for n in (0.8, 1.0, 2.0):
                    X = loss(n, 150.0, W, 1.0, T, tau)
                    e0, eT = exch(n, W), exch(n, W, T=T)
                    r = dict(tau=tau, T=T, W=W, n=n, share=share(n, 150.0, T), X=[X.real, X.imag], fluid=e0, fluid_T=eT, kappa=X.real / e0, kappa_T=X.real / eT)
                    out.append(r)
                    print("friction %.2f ps, %3.0f K, W %4.0f nm, density %.1f: share %.3f ; extra friction %.4f%+.4fi per ps ; exchange of the codes (0 K) %.4f per ps -> kappa %.3f ; exchange at this temperature %.4f -> %.3f" % (
                        tau, T, W, n, r["share"], X.real, X.imag, e0, r["kappa"], eT, r["kappa_T"]), flush=True)
    json.dump(out, open(os.path.join(HERE, "q4_strip.json"), "w"), indent=1)
