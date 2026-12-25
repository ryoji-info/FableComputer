# -*- coding: utf-8 -*-
"""Claim 1 (second sitting): a closed pumped cell from my search (or any other), with rounded numbers, on finer grids and in my other programs, and attempts to break it.
usage: s2_verify.py <what> <cell> [key=value ...]
   cell: file:<json of s2_search>:<index>   or   13 numbers separated by commas (order of s2_half.NAMES without ft)
   key ramp=12: switching on of the pump (time units); nset=24 periods before the reading
   what: grids   fast program on 63, 84, 126, 168 cells, filters 0.004 and 0.001, at the voltages x 0.95, 1, 1.05 and without pump
         elem    spectral elements (tdg2.py), key ne=n1-n2-n3 p=5  scales=0.95,1
         fd      fd2.py (whole cell, complex step), key N=150 filt=0.004
         tau     friction times 0.40 ... 1.2 ps (fast program, 84 cells)
         volt    voltages x 0.5 ... 1.1
         break   edge of the stiffness 5 and 20 nm, lengths and gate distances +-2 %, density, half the time step, viscosity, 60 periods
         slot    one slot from rest without and with the next gate as load (tdg2.py)"""
import json
import os
import sys
import time

from s2_half import *

HERE = os.path.dirname(os.path.abspath(__file__))
what, src = sys.argv[1], sys.argv[2]
opt = dict(a.split("=") for a in sys.argv[3:])
if src.startswith("file:"):
    _, fn, i = src.split(":")
    c = json.load(open(os.path.join(HERE, fn)))["best"][int(i)]["cell"]
else:
    c = [float(v) for v in src.split(",")]
c = list(c)[:13]
if opt.get("round", "1") == "1":
    c = [round(v, 1) for v in c[:6]] + [round(c[6], 3), round(c[7], 3), round(c[8]), round(c[9], 3), round(c[10]), round(c[11], 3), round(c[12])]
print(time.strftime("%Y-%m-%d %H:%M:%S"), what, " ".join(sys.argv[3:]), "| cell", " ".join("%g" % v for v in c), flush=True)
out = dict(what=what, cell=c, options=opt, runs=[])


def show(tag, r, names):
    for i, n in enumerate(names):
        q = {k: (None if r[k][i] != r[k][i] else float(r[k][i])) for k in ("rate", "mean", "turn", "speed", "hmin", "speed_run")}
        out["runs"].append(dict(tag=tag, name=n, lost=bool(r["dead"][i]), **q))
    print("%-34s %s" % (tag, "  ".join("%s %+.4f (u %.4f, h %.3f, on %.3f%s%s)" % (n, r["rate"][i], r["speed"][i], r["hmin"][i], r["speed_run"][i], "" if abs(r["turn"][i]) < 1 else ", turn %.0f" % r["turn"][i], ", LOST" if r["dead"][i] else "") for i, n in enumerate(names))), flush=True)
    json.dump(out, open(os.path.join(HERE, "s2_verify_%s_%s.json" % (what, opt.get("name", "x"))), "w"), indent=1)


def as_row(c):
    cell = dict(stack=tuple(c[:3]), len=tuple(c[3:6]), lev={"T": c[6]}, form="V")
    dr = [(e, 2, a, ph) for e, a, ph in (("Si", c[7], c[8]), ("So", c[9], c[10]), ("T", c[11], c[12])) if a]
    return cell, dr


RAMP = float(opt.get("ramp", 12))
_ev = evaluate


def evaluate(c, **kw):
    kw.setdefault("ramp", RAMP)
    kw.setdefault("nset", int(opt.get("nset", 24)))
    return _ev(c, **kw)


tic = time.time()
if what == "grids":
    ss = [0, 0.95, 1.0, 1.05]
    for N in [int(v) for v in opt.get("N", "63,84,126,168").split(",")]:
        for f in [float(v) for v in opt.get("filt", "0.004,0.001").split(",")]:
            show("%d cells, filter %g" % (N, f), evaluate([scaled(c, s) for s in ss], N=N, filt=f, ty=np.float64), ["x%g" % s for s in ss])
elif what == "volt":
    ss = [float(v) for v in opt.get("scales", "0.5,0.6,0.7,0.8,0.85,0.9,0.95,1,1.05,1.1").split(",")]
    show("%s cells" % opt.get("N", "84"), evaluate([scaled(c, s) for s in ss], N=int(opt.get("N", 84)), ty=np.float64), ["x%g" % s for s in ss])
elif what == "tau":
    ps = [0.40, 0.50, 0.60, 0.70, 0.75, 0.80, 0.85, 0.90, 1.0, 1.2]
    for s in [float(v) for v in opt.get("scales", "1").split(",")]:
        show("x %g, %s cells" % (s, opt.get("N", "84")), evaluate([scaled(c, s, t / 0.85) for t in ps], N=int(opt.get("N", 84)), ty=np.float64), ["%.2f ps" % t for t in ps])
elif what == "break":
    N = int(opt.get("N", 84))
    s = float(opt.get("scale", 1.0))
    b = scaled(c, s)
    for k in (5.0, 10.0, 15.0, 20.0):
        show("edge %g nm" % k, evaluate([b], N=N, ty=np.float64, kw=k), ["x%g" % s])
    rows, names = [], []
    for n, idx in (("dT", (0,)), ("dS", (1,)), ("dB", (2,)), ("l1", (3,)), ("l2", (4,)), ("l3", (5,)), ("all lengths", (3, 4, 5))):
        for f in (0.98, 1.02):
            r = list(b)
            for i in idx:
                r[i] *= f
            rows.append(r), names.append("%s x%g" % (n, f))
    for d in (-0.02, 0.02):
        r = list(b)
        r[6] += d * (1 + r[6])
        rows.append(r), names.append("density %+g %%" % (100 * d))
    show("2 percent, %d cells" % N, evaluate(rows, N=N, ty=np.float64), names)
    show("half the time step", evaluate([b], N=N, ty=np.float64, cfl=0.5), ["x%g" % s])
    show("60 periods", evaluate([b], N=N, ty=np.float64, nset=60), ["x%g" % s])
    for f in (0.5, 2.0):
        show("viscosity x %g" % f, evaluate([b], N=N, ty=np.float64, nu0=NU0 * f), ["x%g" % s])
elif what == "elem":
    from tdg2 import driven, floquet
    ne, p = tuple(int(v) for v in opt.get("ne", "8-8-2").split("-")), int(opt.get("p", 5))
    ss = [float(v) for v in opt.get("scales", "0,0.95,1").split(",")]
    cell, dr = as_row(c)
    env = {"cw": lambda t: 1.0 if t >= RAMP else 0.5 * (1 - math.cos(math.pi * max(t, 0) / RAMP))}
    r, d = floquet([driven(cell, dr, s, tau=TAU * float(opt.get("ft", 1))) for s in ss], nset=int(opt.get("nset", 24)), nkry=6, ne=ne, p=p, envs=env)
    q = {k: np.array([v.get(k2, np.nan) for v in r], float) for k, k2 in (("rate", "rate"), ("mean", "rate"), ("turn", "turn"), ("speed", "speed"), ("hmin", "hmin"), ("speed_run", "speed_run"))}
    q["dead"] = np.array([v["dead"] for v in r])
    show("elements %s, degree %d (%d steps)" % ("-".join(str(v) for v in ne), p, d.npp), q, ["x%g" % s for s in ss])
elif what == "fd":
    from fd2 import fd_rates
    from tdg2 import driven
    N, f = int(opt.get("N", 150)), float(opt.get("filt", 0.004))
    ss = [float(v) for v in opt.get("scales", "0.95,1").split(",")]
    cell, dr = as_row(c)
    r, info = fd_rates([driven(cell, dr, s) for s in ss], N=N, nper=int(opt.get("nper", 36)), last=12, filt=f)
    q = {k: np.array([v.get(k, np.nan) for v in r], float) for k in ("rate", "mean", "turn", "speed", "hmin", "speed_run")}
    q["dead"] = np.array([v["dead"] for v in r])
    show("fd2, %d cells, filter %g (%d steps)" % (N, f, info["npp"]), q, ["x%g" % s for s in ss])
elif what == "slot":
    from tdg2 import X_of, driven, slot_gain
    ne, p = tuple(int(v) for v in opt.get("ne", "6-6-2").split("-")), int(opt.get("p", 5))
    cell, dr = as_row(c)
    jobs = [("closed x %g" % s, driven(cell, dr, s, "win")) for s in (0, 0.9, 1.0)]
    o, d = slot_gain(jobs, p=p, ne=ne)
    out["runs"] += o
    ld = dict(cell, load=dict(X=X_of(c[1], c[5]), R=57.2))
    o, d = slot_gain([("loaded x %g" % s, driven(ld, dr, s, "win")) for s in (0, 0.9, 1.0)], p=p, ne=ne)
    out["runs"] += o
    json.dump(out, open(os.path.join(HERE, "s2_verify_%s_%s.json" % (what, opt.get("name", "x"))), "w"), indent=1)
print("%.0f s" % (time.time() - tic))
