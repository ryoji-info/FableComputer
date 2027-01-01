# COPY of part7\model3\physics\a85.py (Part VII's kinetic program), made 2026-12-27 for lane pump; nothing changed except this line.
# -*- coding: utf-8 -*-
"""Shared numbers of round 2's physics check: the final arm A85, the side contact (share of electrons that enter, extra friction under it), the kinetic linear answer, the fluid answers.
24 December 2026.  Uses the copies of round 1's programs kin_arm.py, p1_strip.py in this folder; the design subagent's programs core2.py / lin2.py are imported and not changed.

Contact: a side contact of R_c (ohm um) on a sheet of density n: share t of the electrons that arrive at the edge and enter.
  Two reservoirs joined by an opening of transparency 1 have R_s = (h/4e^2) (pi/k_F) = 114.4 ohm um/(sqrt(n) F(n,T)).  A contact on a sheet whose electrons collide sees R_c = R_s (1/t - 1/2)
  (t = 1: 57.2 ohm um, the number of the contact test and of round 1's run p3_contact_dc: 58.7).  So 1/t = R_c/R_s + 1/2.
  Round 1's programs p1_contact.py and p1_strong.py used t = 57.2/R_c instead, which is too small (0.38 in place of 0.55 for R_c = 150 at density 1); its REPORT.md quotes both numbers."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from p1_strip import strip

A85 = dict(len=(240.0, 60.0, 85.0), si=(-0.20, 1.00), so=(1.00, 0.20), lc=160.0, gc=0.5279, nominal={0.85: 0.185, 0.40: 0.255})
M0 = dict(len=(136.056, 85.290, 136.056), si=(0.0, 0.0), so=(0.0, 0.0), lc=0.0, gc=0.0)
M220 = dict(len=(136.056, 85.290, 136.056), si=(-0.2, 0.4), so=(0.0, 0.0), lc=220.0, gc=0.7258, nominal={0.85: 0.140})
KF = math.sqrt(math.pi * 1e16)
RS = 2 * math.pi * ka.HBAR / (4 * ka.E ** 2) * math.pi / KF * 1e6                    # ohm um
DESIGN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "part7", "model2", "design")


def share(n, rc=150.0, T=353.0):
    return min(1.0, 1 / (rc * math.sqrt(n) * ka.F_of(n, T) / RS + 0.5))


_X = {}


def loss(n, rc=150.0, W=686.0, f=1.0, T=353.0, tau=ka.TAU, tee=ka.TEE):
    """extra rate (1/ps, complex) of the momentum under the contact, uniform strip"""
    k = (round(n, 6), rc, W, f, T, tau, tee)
    if k not in _X:
        _X[k] = complex(strip(W, share(n, rc, T), f, tau, tee))
    return _X[k]


def deg(z):
    return math.degrees(np.angle(z))


def linear(d, s=1.0, T=353.0, tau=ka.TAU, tee=ka.TEE, f=1.0, extra=None, W=686.0, nth=12, grade=5, left="odd", drives=("V",), contact=True):
    """kinetic linear answers for the two bits; extra(n, T, f, tau, tee): further complex rate in every stretch (thermal part)"""
    z = []
    for b in (0, 1):
        r = ka.arm(d["len"], d["si"][b], d["so"][b], d["lc"] if contact else 0.0, W=W, T=T, scale=s)
        ex = [extra(q["n"], T, f, tau, tee) if extra else 0.0 for q in r]
        if d["lc"] and contact:
            ex[0] += loss(1 + d["si"][b], W=W, T=T, tau=tau, tee=tee, f=float(np.real(f)))
        z.append(complex(ka.solve(r, f, left, T=T, tau=tau, tee=tee, iso=True, extra=ex, nth=nth, grade=grade, drives=drives)[0]))
    return z


def fluid_linear(d, tau_ps, N=400, kappa=0.45):
    """design subagent's linear program: answer of the read per unit clock, both bits (laws M and G are the same here); conjugated to exp(-i w t)"""
    sys.path.insert(1, DESIGN)
    import lin2
    out = []
    for b in (0, 1):
        row = dict(A=1.0, form="V", len=d["len"], lc=d["lc"], gc=d["gc"], Si=d["si"][b], SoL=d["so"][b], SoR=d["so"][b])
        L = lin2.Lin(row, N, kappa=kappa, tau=tau_ps / 0.24735)
        out.append(complex(np.conj(L.answer(1j * lin2.W0)[0])))
    return out


if __name__ == "__main__":
    print("R_s = %.2f ohm um at density 1 (two reservoirs); perfect contact on a sheet %.2f" % (RS, RS / 2))
    for T in (0.0, 353.0):
        for n in (0.7, 0.8, 1.0, 1.4, 2.0):
            t = share(n, T=T)
            print("T %3.0f n %.1f: share t %.3f, strip X %.4f%+.4fi per ps" % (T, n, t, loss(n, T=T).real, loss(n, T=T).imag))
