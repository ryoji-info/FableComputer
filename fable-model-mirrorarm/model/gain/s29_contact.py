# -*- coding: utf-8 -*-
"""Second sitting: what does a real metal contact keep, the density or the head?  A small kinetic estimate (arithmetic only, no run of the cell).
Picture: T = 0, graphene, perfect transmission.  Electrons that enter the sheet come from a lead at rest (half a Fermi disk of radius k_L); electrons that leave have the distribution of the moving fluid, a Fermi line k(theta) = k0/(1 - b cos theta),
b = u/v_F.  The particle flow must match:  k_L^2 = 1/2 int_{-pi/2}^{pi/2} cos(theta) k(theta)^2 dtheta.   Density of the fluid: n = k0^2 pi/(1 - b^2)^(3/2) (same units).
drop(b) = E_F(lead side, k_L) - E_F(n): what the lead must put on top of a density that stays; linear part = the known resistance of an ideal contact (57.2 ohm um), quadratic part: 0 = the density is kept, +1/2 m u^2 = the head is kept (Galilean fluid
of the model), +1/4 m u^2 for graphene's own fluid.
Passive or not: small-signal resistance of the end measured against the head, r = d(drop - head)/du.  r >= 0 at every instant: the end cannot feed a wave.
In the model's units E_F = v_F^2 = 0.429^2, a resistance R (ohm um) is R/169.75."""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VF, ZU = 0.429, 169.75
th = np.linspace(-np.pi / 2, np.pi / 2, 200001)


def drop(b):
    f = np.cos(th) / (1 - b * np.cos(th)) ** 2
    kL2 = 0.5 * np.sum(0.5 * (f[1:] + f[:-1])) * (th[1] - th[0])          # with k0 = 1
    n = np.pi / (1 - b * b) ** 1.5
    return np.sqrt(kL2 / (n / np.pi)) - 1                                 # (E_F of the lead side)/(E_F of the sheet's density) - 1


b = np.linspace(-0.9, 0.9, 181)
D = np.array([drop(x) for x in b])
g = lambda y: np.gradient(y, b)
i0 = len(b) // 2
c1 = (D[i0 + 1] - D[i0 - 1]) / (b[i0 + 1] - b[i0 - 1])
c2 = (D[i0 + 1] + D[i0 - 1] - 2 * D[i0]) / (b[i0 + 1] - b[i0]) ** 2 / 2
print("drop / E_F = %.4f b %+.4f b^2 + ...   (pi/4 = %.4f)" % (c1, c2, np.pi / 4))
print("linear part as a resistance: %.1f ohm um (known limit of an ideal contact at this density: 57.2)" % (c1 * VF * ZU))
print("quadratic part %.3f, against 0 (density kept) and 0.500 (head kept, the model's fluid) or 0.250 (head kept, graphene's own fluid)" % c2)
heads = dict(model=0.5 * b ** 2, graphene=(1 - b ** 2) ** -0.25 - 1)
out = dict(linear=float(c1), ohm_um=float(c1 * VF * ZU), quadratic=float(c2), table=[])
for k, H in heads.items():
    r = g(D - H) * VF * ZU                                                # ohm um at the rest density: d(potential)/d(flow), flow = b v_F
    neg = b[(r < 0) & (b > 0)]
    print("small-signal resistance of this contact against the head (%s fluid), ohm um: %s; first negative at b = %s" % (k, "  ".join("b %+.1f: %.0f" % (x, np.interp(x, b, r)) for x in (-0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6, 0.8)), "%.2f (speed %.3f in the model's units)" % (neg[0], neg[0] * VF) if len(neg) else "none"))
    out["table"].append(dict(fluid=k, b=[float(x) for x in b], r_ohm_um=[float(x) for x in r]))
print("the ideal end of Part V (density kept, no resistance), against the head: r = -u/h x 169.75 ohm um: %s" % "  ".join("speed %.2f: %.0f" % (u, -u * ZU) for u in (0.10, 0.124, 0.2, 0.3, 0.386)))
out["ideal_end"] = {str(u): -u * ZU for u in (0.10, 0.124, 0.2, 0.3, 0.386)}
json.dump(out, open(os.path.join(HERE, "s29_contact.json"), "w"), indent=0)
