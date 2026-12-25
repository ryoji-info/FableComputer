# -*- coding: utf-8 -*-
"""Noise sizes of rule B for the second part of the contact test (orchestrating session, 23 December 2026).

Uses the reference subagent's own functions (ref/noise_fdt.py: sigma, k_lin) without changing them, with more contact values:
65 ohm um, and the contacts whose resistance follows the density under them, R(bit) = R x (rest density of the bit)^(-a).
sigma_T: fluctuation-dissipation theorem, 353 K, reading 'pres', passive stress, wave part (as in ref/noise_ref.py).
k_lin: linear answer to Part VI's source noise, reading 'half' (the one the density form follows without drift).
Both as the mean square over the two bit states.  Rule B:  A_n(set)/A_n(0) = [sigma_T(set)/sigma_T(0)] x [k(0)/k(set)].
Run:  python -B -X utf8 noise_sizes.py        (writes noise_sizes.json beside itself)
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(os.path.dirname(HERE), "ref")
sys.path.insert(0, REF)
sys.dont_write_bytecode = True
import noise_fdt as nf          # noqa: E402

LEV = {0: -0.20, 1: 0.40}
DENS = {0: 0.80, 1: 1.40}
# sets: name -> (R of bit 0, R of bit 1)
SETS = {"0": (0.0, 0.0)}
for R in (10, 20, 30, 45, 57.2, 65, 100, 150, 200):
    SETS["%g" % R] = (float(R), float(R))
for R, a in ((57.2, 0.5), (65, 0.5), (100, 0.5), (150, 0.5), (200, 0.5), (57.2, 0.26), (65, 0.26), (100, 0.26), (150, 0.26), (200, 0.26)):
    SETS["%g law %.2f" % (R, a)] = (R * DENS[0] ** -a, R * DENS[1] ** -a)

allR = sorted(set(r for pair in SETS.values() for r in pair))
nf.CONTACTS = list(allR)        # the functions read this module global
sig, k = {}, {}
for b in (0, 1):
    s = nf.sigma(LEV[b])
    sig[b] = dict(zip(allR, s["pres"]["wave"]))
    k[b] = dict(zip(allR, np.asarray(nf.k_lin(LEV[b], 0.0, "half")).tolist()))

out = dict(note="Rule B for the second part of the contact test; functions of ref/noise_fdt.py, more contacts. Mean square over both bit states.",
           temperature_K=nf.TEMP, sets={})
s0 = math.sqrt((sig[0][0.0] ** 2 + sig[1][0.0] ** 2) / 2)
k0 = math.sqrt((k[0][0.0] ** 2 + k[1][0.0] ** 2) / 2)
print("set                 R bit 0  R bit 1 | sigma_T 1 um  ratio  | k_lin   k(0)/k | A_n/A_n(0)")
for name, (r0, r1) in SETS.items():
    s = math.sqrt((sig[0][r0] ** 2 + sig[1][r1] ** 2) / 2)
    kk = math.sqrt((k[0][r0] ** 2 + k[1][r1] ** 2) / 2)
    out["sets"][name] = dict(R_bit0=r0, R_bit1=r1, sigma_T_1um=s, sigma_ratio=s / s0, k_lin=kk, k0_over_k=k0 / kk, rule_B_ratio=s / s0 * k0 / kk,
                             sigma_bit0=sig[0][r0], sigma_bit1=sig[1][r1], k_bit0=k[0][r0], k_bit1=k[1][r1])
    print("%-18s %7.2f  %7.2f | %.5f      %.4f | %.4f  %.4f | %.4f" % (name, r0, r1, s, s / s0, kk, k0 / kk, s / s0 * k0 / kk))
json.dump(out, open(os.path.join(HERE, "noise_sizes.json"), "w"), indent=1)
