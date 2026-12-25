# -*- coding: utf-8 -*-
"""D3(a): one wave.  A strong odd 1-THz clock (TR +A, TL -A, form V) and a weak odd 1-THz input in the same wave (SoR +v, SoL -v, form V).  Continuous waves.
At every working point three runs: clock alone; clock + v at 0 degrees; clock + v at 90 degrees.  From them the 2 x 2 matrix d(Re Z, Im Z)/d(Re v, Im v) of the odd wave at the ends; its two
singular values are the response at the best and at the worst phase of the input.  Differential gain = singular value / response of the same cell without clock.
Also a large input: outputs for +v and -v with v = 0.05, their difference over 2 v against the same passive response, and whether they are opposite.
usage: d3a_wave.py <m>"""
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onset import *

torch.set_num_threads(1)
EPS = 1e-5


def response(cells, m=3, nper=18, dt_factor=1.0, clock="clock", eps=EPS):
    """cells: rows whose 'dr' is the clock.  Returns per cell: singular values, best phase, clock wave, speed, hmin"""
    rows = []
    inp = lambda v, ph: [("SoR", 1, v, ph, "cw"), ("SoL", 1, -v, ph, "cw")]
    for c in cells:
        rows += [c, dict(c, dr=c["dr"] + inp(eps, 0.0)), dict(c, dr=c["dr"] + inp(eps, 90.0))]
    out = []
    for a in range(0, len(rows), 255):
        r = Run("mirror", rows[a:a + 255], m, envs={"cw": cw(6.0)}, dt_factor=dt_factor)
        g = r.go(nper)
        z = g["odd"][1]
        for i in range(0, z.shape[1], 3):
            d0, d9 = (z[-1, i + 1] - z[-1, i]) / eps, (z[-1, i + 2] - z[-1, i]) / eps          # response to an input of phase 0 and of phase 90 degrees
            M = np.array([[d0.real, d9.real], [d0.imag, d9.imag]])
            U, s, Vt = np.linalg.svd(M)
            e0 = (z[-2, i + 1] - z[-2, i]) / eps
            out.append(dict(best=float(s[0]), worst=float(s[1]), phase=float(np.degrees(np.arctan2(Vt[0, 1], Vt[0, 0])) % 180), wave=float(abs(z[-1, i])), urun=float(g["umax"][:, i].max()), hmin=float(g["hmin"][:, i].min()),
                            settled=float(abs(d0 - e0) / max(abs(d0), 1e-12)), dead=bool((~np.isnan(g["dead"][i:i + 3])).any())))
    return out


if __name__ == "__main__":
    m = int(sys.argv[1])
    A = [0.0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40]
    F = [0.80, 0.86, 0.92, 0.97, 1.00, 1.04, 1.10, 1.20]
    cells = [dict(stack=st, len=tuple(f * v for v in ln), form="V", tau=TAU * t / 0.85, dr=[("TR", 1, a, 0.0, "cw"), ("TL", 1, -a, 0.0, "cw")], A=a, f=f, tau_ps=t)
             for st, ln, t in (((5, 5, 5), MAIN, 0.85), ((2, 2, 2), PART5, 0.85), ((5, 5, 5), MAIN, 0.40)) for f in F for a in A]
    o = response(cells, m)
    res = []
    for w, r in zip(cells, o):
        p = next(x for v, x in zip(cells, o) if v["stack"] == w["stack"] and v["f"] == w["f"] and v["tau_ps"] == w["tau_ps"] and v["A"] == 0.0)
        res.append(dict(stack="/".join(map(str, w["stack"])), tau_ps=w["tau_ps"], f=w["f"], A=w["A"], passive=p["best"], gain_best=r["best"] / p["best"], gain_worst=r["worst"] / p["best"], **r))
    json.dump(res, open(os.path.join(HERE, "d3a_wave_m%d.json" % m), "w"), indent=0)
    for st, t in (("5/5/5", 0.85), ("2/2/2", 0.85), ("5/5/5", 0.40)):
        s = [r for r in res if r["stack"] == st and r["tau_ps"] == t]
        ins = [r for r in s if r["urun"] <= CEIL and not r["dead"] and r["A"] > 0]
        b = max(ins, key=lambda r: r["gain_best"])
        print("%s %.2f ps: largest differential gain inside the ceiling %.3f (worst phase %.3f) at lengths x %.2f, clock %.2f, speed %.3f, clock wave %.3f; passive response there %.2f; largest settling error %.1e" % (
            st, t, b["gain_best"], b["gain_worst"], b["f"], b["A"], b["urun"], b["wave"], b["passive"], max(r["settled"] for r in ins)))
        for f in F:
            print("   x %.2f  %s" % (f, "  ".join("%.2f/%.2f(%.2f)" % (r["gain_best"], r["gain_worst"], r["urun"]) for r in s if r["f"] == f)))
