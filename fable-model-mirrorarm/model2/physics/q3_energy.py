# -*- coding: utf-8 -*-
"""Check of kin_ft.py: energy balance of the driven arm in the steady state, and where the heat goes.
Power from the clock  =  heat to the lattice  +  heat and work through the side contact  +  rest (change of the stored energy).
Heat to the lattice per length: (gf - gc)/gf (e - e(n, T0))/tc ; through the contact: - gc [(e_lead - e) + U (n_lead - n)] (U: potential energy of the electrons).
usage: python q3_energy.py <length factor> <friction> <cooling time> <end ps>      written: q3_energy.json, q3_energy.out"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_ft as kf
from a85 import A85, loss


class Arm(kf.Arm):
    rec = None

    def collide(self, f, t, dt):
        out, q = super().collide(f, t, dt)
        if self.rec is not None:
            n, e = q["n"], q["e"]
            gf = 1 / self.tau + self.Xc
            lat = (gf - self.gc) / gf * (e - kf.Gas.en(n, self.th0)) / self.tc
            U = self.potential(n, t)
            z = (self.mu0 - U) / self.th0
            nl, el = self.th0 ** 2 * np.interp(z, kf.Gas.z, kf.Gas.n), self.th0 ** 3 * np.interp(z, kf.Gas.z, kf.Gas.e)
            lead = -self.gc * ((el - e) + U * (nl - n))
            heat = -self.gc * ((el - e) - self.mu0 * (nl - n) + U * (nl - n))
            self.rec.append((t, lat.sum(1) * self.dx, lead.sum(1) * self.dx, heat.sum(1) * self.dx, (-self.gc * (nl - n)).sum(1) * self.dx))
        return out, q


if __name__ == "__main__":
    s, tau, tc, end = [float(v) for v in sys.argv[1:5]]
    rows = [dict(si=A85["si"][b], so=A85["so"][b], A=A85["nominal"][tau], tc=tc, X=loss(1 + A85["si"][b], tau=tau).real) for b in (0, 1)]
    a = Arm(rows, A85["len"], s, A85["lc"], tau=tau, dp=0.25, P=6.0, dt=0.005, dx=5.0)
    a.rec = []
    o = a.run(T_end=end, T_on=0.1, rise=1.0)
    k = kf.EF * kf.ka.E * 1e16 * 1e-9 * 1e12 * 0.686e-6
    t = np.array([r[0] for r in a.rec])
    on = t > end - 1.0
    lat, lead, heat, cur = [np.array([r[i] for r in a.rec])[on].mean(0) * k * 1e6 for i in (1, 2, 3, 4)]
    P = o["P"][:, -1] * 1e6
    res = []
    for b in (0, 1):
        res.append(dict(bit=b, clock_uW=P[b], lattice_uW=lat[b], contact_uW=lead[b], rest_uW=P[b] - lat[b] - lead[b], T=o["T"][b].tolist()))
        print("x %.2f, friction %.2f ps, cooling %.1f ps, bit %d, last period of %.1f ps: power from the clock %.2f uW ; to the lattice %.2f uW ; through the side contact %.2f uW ; rest %.2f uW (%.1f %%) ; temperature in the last two periods %.0f %.0f K" % (
            s, tau, tc, b, end, P[b], lat[b], lead[b], P[b] - lat[b] - lead[b], 100 * (P[b] - lat[b] - lead[b]) / P[b], *o["T"][b][-2:]), flush=True)
    p = os.path.join(HERE, "q3_energy.json")
    d = json.load(open(p)) if os.path.exists(p) else {}
    d[" ".join(sys.argv[1:5])] = res
    json.dump(d, open(p, "w"), indent=1)
