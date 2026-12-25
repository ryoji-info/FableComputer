# -*- coding: utf-8 -*-
"""D1: Part V's pumped cell (quarter geometry, stack 2/2/2, lengths 109.967/68.936/109.967) with a real contact at the source end.  Pump at 2 THz on S1 (+p) and S2 (-p).
Series contact R = 0, 20, 57.2, 100, 150, 200 ohm um, source forms 'density' and (R = 0) 'pressure', 'both'; forms P and V; friction time 0.85 ps, and 0.40 ps for some.
Growth of a small wave: every state is run twice, without and with a small disturbance; after every carrier period the difference is scaled back to a fixed small size (power iteration for the leading
Floquet multiplier, the same idea as onset.grow; here there is no left-right symmetry that could be used).  rate: natural log per carrier period, mean of the last periods.
usage: d1_contact.py <m>"""
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onset import *

torch.set_num_threads(1)


def grow_q(rows, m=4, nper=22, last=4, ramp=6.0, dt_factor=1.0, size=1e-6, block=128, geom="quarter"):
    out = []
    for a in range(0, len(rows), block):
        rr = rows[a:a + block]
        B = len(rr)
        c = Run(geom, [dict(r, seed=0.0) for r in rr] + [dict(r, seed=size) for r in rr], m, dt_factor=dt_factor, envs={"cw": cw(ramp)})
        dx, mK = torch.tensor(c.g.dx[:, :B]), c.mK[:, :B]
        norm = lambda d: torch.sqrt((dx * (mK * d[0] ** 2 + (0.5 * (d[1][1:] + d[1][:-1])) ** 2)).sum(0))
        diff = lambda: [y[:, B:] - y[:, :B] for y in (c.h, c.q, c.P)]
        ref = norm(diff())
        logs, ph = [], []

        def hook(per, Z, umax):
            d = diff()
            nn = norm(d)
            logs.append(torch.log(nn / ref).numpy().copy())
            z = Z["R"][1][per]
            ph.append(np.degrees(np.angle(z[B:] - z[:B])))
            f = ref / torch.clamp(nn, min=1e-300)
            for y, dd in zip((c.h, c.q, c.P), d):
                y[:, B:] = y[:, :B] + f * dd
            return False
        r = c.go(nper, stop=hook)
        G, ph = np.array(logs), np.array(ph)
        for i in range(B):
            dead = not (np.isnan(r["dead"][i]) and np.isnan(r["dead"][B + i]))
            g = G[-last:, i]
            out.append(dict(rate=float("nan") if dead else float(g.mean()), spread=float("nan") if dead else float(np.ptp(g)), lock=float((ph[-1, i] - ph[-2, i] + 180) % 360 - 180), dead=dead,
                            u=float(r["umax"][-1, i]), urun=float(r["umax"][:, i].max()), hmin=float(r["hmin"][-1, i]), hminrun=float(r["hmin"][:, i].min()), R2=float(abs(r["Z"]["R"][2][-1, i]))))
    return out


if __name__ == "__main__":
    m = int(sys.argv[1])
    P = [0.0, 0.05, 0.08, 0.11, 0.13, 0.14, 0.15, 0.16, 0.18, 0.21, 0.25, 0.30, 0.36, 0.44]
    cases = [(0.0, "both", "P", 0.85), (0.0, "pressure", "P", 0.85), (0.0, "density", "P", 0.85), (0.0, "density", "V", 0.85), (0.0, "density", "P", 0.40)]
    cases += [(R, "density", f, 0.85) for R in (20.0, 57.2, 100.0, 150.0, 200.0) for f in ("P", "V")] + [(57.2, "density", "P", 0.40), (150.0, "density", "P", 0.40)]
    rows = [dict(stack=(2, 2, 2), len=PART5, form=f, src=s, R=R, tau=TAU * t / 0.85, dr=[("S1", 2, p, 0.0, "cw"), ("S2", 2, -p, 0.0, "cw")], p=p, case=i) for i, (R, s, f, t) in enumerate(cases) for p in P]
    res = [dict(R=cases[w["case"]][0], source=cases[w["case"]][1], form=cases[w["case"]][2], tau_ps=cases[w["case"]][3], p=w["p"], **r) for w, r in zip(rows, grow_q(rows, m))]
    json.dump(res, open(os.path.join(HERE, "d1_contact_m%d.json" % m), "w"), indent=0)
    for i, c in enumerate(cases):
        s = [r for w, r in zip(rows, res) if w["case"] == i and not r["dead"]]
        ins = [r for r in s if r["urun"] <= CEIL]
        b = max(ins, key=lambda r: r["rate"])
        x = zero([r["p"] for r in s], [r["rate"] for r in s])
        print("R %5.1f %-8s form %s %.2f ps: no pump %+.3f; best inside the ceiling %+.3f at p %.2f (speed %.3f); onset %s%s; largest spread inside %.3f" % (
            c + (s[0]["rate"], b["rate"], b["p"], b["urun"], "none" if x is None else "%.4f" % x, "" if x is None else " (speed there %.3f)" % at([r["p"] for r in s], [r["urun"] for r in s], x), max(r["spread"] for r in ins))), flush=True)
