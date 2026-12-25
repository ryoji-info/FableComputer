# -*- coding: utf-8 -*-
"""Second sitting.  What the 2-THz pump of a cell costs: friction power of the steady pumped state, mean over one carrier period (gfast.py, law G; the wire or load at the end is left out).
Power per carrier = p u / tau;  units: n0 = 1e16 per m2, mass of the Fermi level at n0 (hbar k_F / v_F with v_F = 1e6 m/s), speed unit 576.62 nm / 0.24735 ps.
usage: pump_power.py <out> <file>:<key or best> [<file>:<key or best> ...] [n=63] [scale=1] [load=0]     load=1: with a gate of the cell's own size as load behind 57.2 ohm um, inside the plan's window (last period before 38.8)"""
from gfast import *

opt = dict(a.split("=") for a in sys.argv[2:] if "=" in a)
pos = [a for a in sys.argv[2:] if "=" not in a]
n, sc = int(opt.get("n", 63)), float(opt.get("scale", 1))
TU = F0 / 1e12                                                                         # 0.24735 per unit <-> 1 THz
V_ = LU * 1e-9 / TU
mstar = 1.054571817e-34 * math.sqrt(math.pi * 1e16) / 1e6
unit = 1e16 * mstar * V_ ** 2 / TU                                                     # W per m2 for h p u = 1 per unit of time
out = []
for a in pos:
    f, k = a.rsplit(":", 1)
    d = json.load(open(os.path.join(HERE, f), encoding="utf-8"))
    c = d["best"][0]["cell"] if k == "best" else d[k].get("cell", d[k])
    c = dict({q: v for q, v in c.items() if q not in ("zeta", "theta", "Rc")}, pump=[(p[0], 2, p[2] * sc, p[3]) for p in c["pump"]])
    c.setdefault("tau", TAU)
    if int(opt.get("load", 0)):
        from e1c_slope_load import Slot
        x = Slot([c], [counts_of(c["len"], n)], sm=0.05, Rc=57.2)
        x.D = 0 * x.D
    else:
        x = Fast([c], [counts_of(c["len"], n)], sm=0.05)
    for _ in range(8 if int(opt.get("load", 0)) else 14):
        um, hm = x.period()
    s, y = 0.0, x.y
    dxf = 1 / x.idxf[:, 0]
    for i in range(x.npp):
        H = (y[0][:-1] * x.wl + y[0][1:] * x.wr)[:, 0]
        p = y[1][1:-1, 0]
        s += float((H * p * u_of(p, H) * dxf).sum()) / x.npp
        y = x.step(y, x.t + i * x.dt)
    w = 2 * s / float(c["tau"]) * unit * LU * 1e-9                                     # W per m of width, both halves
    L = 2 * sum(c["len"])
    out.append(dict(source=a, cell=c, speed=float(um[0]), density=float(hm[0]), microwatt_per_micrometre_of_width=w, length_nm=L, kW_per_cm2=w / (L * 1e-9) / 1e7))
    print("%s: speed %.3f, density %.2f; friction power %.0f uW per um of width (%.0f nm long: %.1f kW per cm2)" % (a, um[0], hm[0], w, L, w / (L * 1e-9) / 1e7), flush=True)
dump(out, "check_best_power_%s.json" % sys.argv[1])
