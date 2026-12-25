# -*- coding: utf-8 -*-
"""R1, thresholds a second way: the free wave exp(s t) of the drift cell followed in small steps of the drift until its rate Re s passes zero (reference subagent, 23 December 2026).
lin_ref.py looked for them through the impedance on the axis Re s = 0; for the level +0.40 it found none, which this program checks.  Writes lin_threshold.json.
The ceiling of the fluid speed is the Fermi velocity, 0.429 in the model's unit; the speed is taken over the slowest and over the fastest stretch: u = J/h_s, the unshifted part (h_s = 1) and the
stretch under the source-side S gate (h_s = 1 + level)."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lin_cell import *          # noqa

t0 = time.time()
vf = VF / SU
out = dict(fermi_velocity=vf, contacts_ohm_um=CONTACTS, levels={})
start = {}
for sig in (0.0, -0.20, 0.40):
    Js = np.r_[0.02, np.arange(0.04, 0.4203, 0.02)]
    cells = {}
    get = lambda J: cells.setdefault(round(float(J), 9), Cell(sig, float(J), 14))
    rec = []
    s_prev_R = None
    for R in CONTACTS:
        z = R / ZU
        # at the first drift: follow the wave from contact to contact
        if s_prev_R is None:
            s = get(Js[0]).mode(0.0, complex(-0.17, 1.0 * W0))
        else:
            s, z0 = s_prev_R
            for v in np.linspace(z0, z, 9)[1:]:
                s = get(Js[0]).mode(v, s)
        s_prev_R = (s, z)
        path, J_th = [(float(Js[0]), s)], None
        for a, b in zip(Js[:-1], Js[1:]):
            g = path[-1][1] + (path[-1][1] - path[-2][1]) * (b - a) / (path[-1][0] - path[-2][0]) if len(path) > 1 else path[-1][1]
            s = get(b).mode(z, g)
            if abs(get(b).Zin(s) + z) > 1e-6 or abs(s - g) > 0.35:
                path.append((float(b), complex(np.nan, np.nan)))
                break
            path.append((float(b), s))
            if s.real >= 0:
                x0, x1, s0, s1 = path[-2][0], path[-1][0], path[-2][1], path[-1][1]
                for _ in range(8):                                   # secant steps on the rate
                    x = x1 - s1.real * (x1 - x0) / (s1.real - s0.real)
                    sx = get(x).mode(z, s0 + (s1 - s0) * (x - x0) / (x1 - x0))
                    x0, s0, x1, s1 = x1, s1, x, sx
                    if abs(s1.real) < 1e-9:
                        break
                J_th = (float(x1), float(s1.imag / W0))
                break
        last = [p for p in path if np.isfinite(p[1].real)][-1]
        rec.append(dict(R=R, J=None if J_th is None else J_th[0], of_vF_unshifted=None if J_th is None else J_th[0] / vf, of_vF_under_gate=None if J_th is None else J_th[0] / (1 + sig) / vf,
                        THz=None if J_th is None else J_th[1], followed_to_J=last[0], rate_there=float(last[1].real), THz_there=float(last[1].imag / W0), lost=bool(not np.isfinite(path[-1][1].real)),
                        path=[[p[0], float(p[1].real), float(p[1].imag / W0)] for p in path if np.isfinite(p[1].real)]))
        r = rec[-1]
        print("level %+.2f R %5.1f: %s   %.0f s" % (sig, R, "threshold J %.5f = %.4f vF (unshifted part), %.4f vF under the gate, at %.3f THz" % (r["J"], r["of_vF_unshifted"], r["of_vF_under_gate"], r["THz"]) if r["J"] else
                                              "no threshold found up to J %.3f = %.3f vF; rate there %+.4f at %.3f THz%s" % (r["followed_to_J"], r["followed_to_J"] / vf, r["rate_there"], r["THz_there"], " (wave lost after that)" if r["lost"] else ""), time.time() - t0), flush=True)
        out["levels"]["%+.2f" % sig] = rec
        json.dump(out, open(os.path.join(HERE, "lin_threshold.json"), "w"), indent=1)
