# -*- coding: utf-8 -*-
"""Second sitting.  Hand estimate (one wave each, uniform closed cell, no higher harmonics): what a standing 2-THz wave with the peak speed U gives back to a standing 1-THz wave, and what friction and viscosity take.  Not a bound: a pump with a flattened crest, or a cell that is not uniform, can do better.
A standing pump is two running waves of peak speed U/2 each.  Each works on the part of the 1-THz wave that runs with it.  The local characteristic speed is changed by  beta u , so the growth per time is  beta k U/4 , k = w0/c.
  law M:  characteristic speeds  u +- c with c^2 = K h :   beta = 3/2
  law G:  +- c + u/2 (low speeds) with c^2 = v^2/2 + E_s sqrt(h) :   beta = 1/2 + (1/4) (1 - v^2/(2 c^2))
  friction: 1/(2 tau);   viscosity: k^2/2 Re nu(w0),  Re nu = nu0/(1 + (w0 tau_ee)^2)
writes estimate_gain.json"""
from gtools import *

w0, v2, U = 2 * math.pi * F0, VF_ ** 2, 0.36
nu = G.NU0 / (1 + (w0 * G.TEE) ** 2)
fr = 0.5 / TAU / F0
out = dict(speed=U, friction_per_ps_085=fr, note=__doc__.split("\n")[1], rows=[])
print("friction alone %.3f per ps at 0.85 ps; peak speed of the 2-THz wave %.2f" % (fr, U))
for d in (2.0, 3.0, 5.0, 6.0, 8.0, 12.0):
    for h in (0.6, 0.9, 1.3):
        g = G.stack_g((78.0, d, 78.0))[0]
        K = float(G.K_of(h, g))
        c = math.sqrt(K * h)
        b = 0.5 + 0.25 * (1 - v2 / (2 * c * c))
        k = w0 / c
        r = dict(gate_nm=d, density=h, c=c, c_m_per_s=c * LU * 1e-9 / (0.24735e-12 / (F0 / 0.24735)), beta_G=b, gain_G=b * k * U / 4 / F0, gain_M=1.5 * k * U / 4 / F0, viscosity=0.5 * nu * k * k / F0)
        r["net_G"], r["net_M"] = r["gain_G"] - r["viscosity"] - fr, r["gain_M"] - r["viscosity"] - fr
        r["tau_ps_for_an_onset_G"] = 0.5 / (r["gain_G"] - r["viscosity"]) if r["gain_G"] > r["viscosity"] else None
        out["rows"].append(r)
        print("S gate %4.0f nm, density %.1f: c %.3f, beta law G %.2f; pump gives back %.2f (law G), %.2f (law M); viscosity takes %.2f; rate at 0.85 ps %+.2f (law G), %+.2f (law M); friction time for an onset under law G %.2f ps" % (d, h, c, b, r["gain_G"], r["gain_M"], r["viscosity"], r["net_G"], r["net_M"], r["tau_ps_for_an_onset_G"]))
dump(out, "estimate_gain.json")
