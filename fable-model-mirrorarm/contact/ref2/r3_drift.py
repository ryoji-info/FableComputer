# -*- coding: utf-8 -*-
"""R3, last part: the drift J = 0.123 at 20, 57.2, 65 and 100 ohm um (reference subagent, second part, 23 December 2026).

Linear solution (lin_cell.py), small clock at 1 THz through the top gate: gain in dB against no drift at the same contact, for the levels 0, -0.20, +0.40 and for the wave for unequal bits;
decay rate of the free wave of every state at J = 0.123 and without drift;  the threshold of every state (drift current at which its free wave stops decaying): for 20, 57.2 and 100 ohm um and without a contact
from this morning (ref/lin_threshold.json), for 65 ohm um here, by following the free wave upwards in J.
Without drift the reading 'half' (what the density form gives), with drift the two conditions of the model.  Writes r3_drift.json and r3_drift.md."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lin_cell as LC

S1 = 1j * LC.W0
JC = 0.123
CC = (20.0, 57.2, 65.0, 100.0)
LEV = (0.0, -0.20, 0.40)
VF = LC.VF / LC.SU
th = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ref", "lin_threshold.json")))
old = {(float(k), e["R"]): e for k, v in th["levels"].items() for e in v}
cache = {}


def cell(s, J):
    if (s, J) not in cache:
        cache[s, J] = LC.Cell(s, J)
    return cache[s, J]


def near(s, R, J):
    """start value of the free wave from this morning's paths (rate, THz), by interpolation in J and R"""
    def at(r):
        p = np.array(old[s, r]["path"])
        return np.array([np.interp(J, p[:, 0], p[:, 1]), np.interp(J, p[:, 0], p[:, 2])])
    if (s, R) in old:
        v = at(R)
    else:
        f = (R - 57.2) / (100.0 - 57.2)
        v = (1 - f) * at(57.2) + f * at(100.0)
    return complex(v[0], v[1] * LC.W0)


def follow(s, R):
    """threshold at R: the free wave followed upwards in J from 0.12; returns J, THz or None and the rate at the highest drift followed"""
    J, x, last = 0.12, cell(s, 0.12).mode(R / LC.ZU, near(s, R, 0.12)), None
    while J < 0.98 * VF:
        last = (J, x)
        J1 = min(J + 0.02, 0.98 * VF)
        if J1 - J < 1e-9:
            break
        x1 = LC.Cell(s, J1, 14).mode(R / LC.ZU, x)
        if abs(x1 - x) > 0.25:
            return None, None, "lost at J = %.3f, rate %.3f" % (J1, x1.real), J1
        if x1.real >= 0:                                              # secant between the two drifts
            a, b, fa, fb = J, J1, x.real, x1.real
            z = x1
            for _ in range(12):
                c = b - fb * (b - a) / (fb - fa)
                z = LC.Cell(s, c, 14).mode(R / LC.ZU, z)
                a, fa, b, fb = b, fb, c, z.real
                if abs(fb) < 1e-9:
                    break
            return b, z.imag / LC.W0, "", None
        J, x = J1, x1
    return None, None, "rate %.3f at 0.98 of the Fermi velocity" % x.real, J


L, out = [], dict(note="R3, drift J = 0.123; meaning: r3_drift.py", J=JC, of_fermi_velocity=JC / VF, rows=[], thresholds_65={})
P = L.append
P("Drift J = 0.123 (%.3f of the Fermi velocity at density 1). Per level: gain in dB against no drift at the same contact; J over the threshold of that state; decay rate of its free wave at this drift (without drift).\n" % (JC / VF))
P("| R (ohm um) | level 0 | level -0.20 (bit 0) | level +0.40 (bit 1) | wave for unequal bits |")
P("|---|---|---|---|---|")
for s in LEV:
    e = old[s, 0.0]
    out["rows"].append(dict(R=0.0, level=s, threshold_J=e["J"], threshold_THz=e["THz"]))
for R in CC:
    row, y = [], {}
    for s in LEV:
        a = complex(cell(s, JC).answer(S1, R / LC.ZU, "dens")[0][0, 0])
        b = complex(cell(s, 0.0).answer(S1, R / LC.ZU, "half")[0][0, 0])
        y[s] = (a, b)
        x = cell(s, JC).mode(R / LC.ZU, near(s, R, JC))
        x0 = cell(s, 0.0).mode(R / LC.ZU, near(s, R, 0.02), "half")
        if (s, R) in old:
            Jt, fr, why, hi = old[s, R]["J"], old[s, R]["THz"], "", None
        else:
            Jt, fr, why, hi = follow(s, R)
            out["thresholds_65"]["%+.2f" % s] = dict(J=Jt, THz=fr, note=why, followed_to_J=hi)
        rec = dict(R=R, level=s, J=JC, size_per_clock=abs(a), phase_deg=float(np.degrees(np.angle(a))), size_no_drift=abs(b), phase_no_drift_deg=float(np.degrees(np.angle(b))), gain_dB=20 * math.log10(abs(a) / abs(b)),
                   threshold_J=Jt, threshold_THz=fr, J_over_threshold=None if Jt is None else JC / Jt, note=why, rate=x.real, THz=x.imag / LC.W0, rate_no_drift=x0.real, THz_no_drift=x0.imag / LC.W0)
        out["rows"].append(rec)
        row.append("%+.2f dB; %s; %.3f (%.3f)" % (rec["gain_dB"], "%.2f of %.3f" % (JC / Jt, Jt) if Jt else "no threshold below the Fermi velocity", x.real, x0.real))
        print("R %g level %+.2f: %s %s" % (R, s, row[-1], why), flush=True)
    dJ, d0 = abs(y[0.40][0] - y[-0.20][0]), abs(y[0.40][1] - y[-0.20][1])
    out["rows"].append(dict(R=R, level="unequal bits", J=JC, size_per_clock=dJ, size_no_drift=d0, gain_dB=20 * math.log10(dJ / d0)))
    P("| %g | %s | %s | %s | %+.2f dB (%.4f against %.4f per unit clock) |" % (R, *row, 20 * math.log10(dJ / d0), dJ, d0))
P("\nThresholds without a contact (this morning): " + ", ".join("level %+.2f %s" % (s, "%.5f" % old[s, 0.0]["J"] if old[s, 0.0]["J"] else "none below the Fermi velocity") for s in LEV) + ".")
json.dump(out, open(os.path.join(HERE, "r3_drift.json"), "w"), indent=1)
open(os.path.join(HERE, "r3_drift.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
