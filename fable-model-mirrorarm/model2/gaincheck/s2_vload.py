# -*- coding: utf-8 -*-
"""A pumped cell WITH the next gate of its own size as load at each end (57.2 ohm um), second sitting: check of a cell from s2_search.py ... load=1, numbers rounded.
usage: s2_vload.py <file:json:index | 13 numbers> <what> [key=value]
   grids   growth rate, speed, density in the fast program on N=60,84,126 cells at the voltages x 0.95, 1, 1.05
   break   (84 cells) edge 5 and 20 nm, all lengths +-2 %, friction times, load x 0.5 and x 1.5, R 40 and 150 ohm um
   grow    whole cell with its two wires in time (s2_fdw.py, N=100): pump left on, odd wave from a small input pulse: growth, where it stops, output on the next gate, speed
   slot    gain in one slot of the plan (window edges 4 units) and with the pump switched on earlier"""
import json
import os
import sys
import time

from s2_halfload import *

HERE = os.path.dirname(os.path.abspath(__file__))
src, what = sys.argv[1], sys.argv[2]
opt = dict(a.split("=") for a in sys.argv[3:])
if src.startswith("file:"):
    _, fn, i = src.split(":")
    b = json.load(open(os.path.join(HERE, fn)))["best"]
    b = [q for q in b if abs(q.get("turn", 0)) < 5]
    c = b[int(i)]["cell"]
else:
    c = [float(v) for v in src.split(",")]
c = [round(v, 1) for v in c[:6]] + [round(c[6], 3), round(c[7], 3), round(c[8]), round(c[9], 3), round(c[10]), round(c[11], 3), round(c[12])]
name = opt.get("name", "x")
print(time.strftime("%Y-%m-%d %H:%M:%S"), what, " ".join(sys.argv[3:]), "| cell", " ".join("%g" % v for v in c), flush=True)
out = dict(cell=c, what=what, runs=[])
tic = time.time()


def show(tag, r, names):
    for i, n in enumerate(names):
        out["runs"].append(dict(tag=tag, name=n, lost=bool(r["dead"][i]), **{k: (None if r[k][i] != r[k][i] else float(r[k][i])) for k in ("rate", "mean", "turn", "speed", "hmin", "speed_run")}))
    print("%-26s %s" % (tag, "  ".join("%s %+.4f (u %.4f, h %.3f, on %.3f%s%s)" % (n, r["rate"][i], r["speed"][i], r["hmin"][i], r["speed_run"][i], "" if abs(r["turn"][i]) < 1 else ", turn %.0f" % r["turn"][i], ", LOST" if r["dead"][i] else "") for i, n in enumerate(names))), flush=True)
    json.dump(out, open(os.path.join(HERE, "s2_vload_%s_%s.json" % (what, name)), "w"), indent=1)


kw = dict(ty=np.float64, ramp=12.0, nset=24)
if what == "grids":
    ss = [0, 0.9, 0.95, 1.0, 1.05, 1.1]
    for N in [int(v) for v in opt.get("N", "60,84,126").split(",")]:
        show("%d cells, with load" % N, evaluate_load([scaled(c, s) for s in ss], N=N, **kw), ["x%g" % s for s in ss])
elif what == "break":
    N = int(opt.get("N", 84))
    b = scaled(c, 1.0)
    for k in (5.0, 20.0):
        show("edge %g nm" % k, evaluate_load([b], N=N, kw=k, **kw), ["x1"])
    for f in (0.98, 1.02):
        r = list(b)
        for i in (3, 4, 5):
            r[i] *= f
        show("all lengths x%g" % f, evaluate_load([r], N=N, **kw), ["x1"])
    ps = [0.40, 0.60, 0.75, 1.0]
    show("friction times", evaluate_load([scaled(c, 1.0, t / 0.85) for t in ps], N=N, **kw), ["%.2f ps" % t for t in ps])
    for f in (0.5, 1.5):
        show("load x %g" % f, evaluate_load([b], N=N, load=f, **kw), ["x1"])
    for R in (40.0, 150.0):
        show("R %g ohm um" % R, evaluate_load([b], N=N, R=R, **kw), ["x1"])
else:
    from s2_fdw import FDW
    from tdg2 import X_of, phasor, response
    N = int(opt.get("N", 100))
    X = X_of(c[1], c[5])
    cell = dict(stack=tuple(c[:3]), len=tuple(c[3:6]), lev={"T": c[6]}, form="V", load=dict(X=X, R=57.2))
    dr = [(e, 2, a, ph) for e, a, ph in (("Si", c[7], c[8]), ("So", c[9], c[10])) if a]
    g_ = stack(cell["stack"])
    fac = (1 - g_[2]) / stiff(1.0, g_[0])
    if what == "grow":
        ss = [float(v) for v in opt.get("scales", "0.95,1,1.05").split(",")]
        per, amp = int(opt.get("per", 90)), float(opt.get("seed", 0.002))
        ramp, t1 = 12.0, 24 * T0
        env = {"cw": lambda t: 1.0 if t >= ramp else 0.5 * (1 - math.cos(math.pi * max(t, 0) / ramp)), "pulse": lambda t: 0.5 * (1 - math.cos(2 * math.pi * (t - t1) / (4 * T0))) if t1 < t < t1 + 4 * T0 else 0.0}
        rows = [dict(cell, dr=[(e, k, a * s, ph, "cw") for e, k, a, ph in dr] + [("SoR", 1, amp, 60.0, "pulse"), ("SoL", 1, -amp, 60.0, "pulse")]) for s in ss]
        d = FDW(rows, N=N, envs=env, filt=0.004)
        e1 = np.exp(-1j * W0 * d.dt * np.arange(d.npp))[:, None]
        A, UM, HM = [], [], []
        for k in range(per):
            um, hm, ys = np.zeros(d.B), np.full(d.B, 9.0), []
            for i in range(d.npp):
                ys.append(0.5 * (d.y[3][1] - d.y[3][0]))
                if i % 4 == 0:
                    um, hm = np.maximum(um, d.speed().max(0)), np.minimum(hm, d.y[0].min(0))
                if i % 16 == 0:
                    d.check()
                d.step1()
            z = 2j * (np.array(ys) * e1).mean(0) * fac
            A.append(z), UM.append(um), HM.append(hm)
            if (k + 1) % 10 == 0:
                print("   period %3d: " % (k + 1) + "   ".join("x%g output %.2e at %4.0f deg, speed %.3f, density %.3f%s" % (s, abs(z[j]), np.degrees(np.angle(z[j])), um[j], hm[j], "" if np.isnan(d.dead[j]) else " LOST") for j, s in enumerate(ss)), flush=True)
        A = np.array(A)
        for j, s in enumerate(ss):
            a = np.abs(A[:, j])
            print("   x%g: growth between periods 36 and 46: %+.4f per ps; end: output %.4f, speed %.3f" % (s, math.log(max(a[45], 1e-30) / max(a[35], 1e-30)) / 10, a[-1], UM[-1][j]), flush=True)
        out["runs"] = dict(scales=ss, output=np.abs(A).tolist(), angle=np.degrees(np.angle(A)).tolist(), speed=np.array(UM).tolist(), density=np.array(HM).tolist())
        json.dump(out, open(os.path.join(HERE, "s2_vload_%s_%s.json" % (what, name)), "w"), indent=1)
    elif what == "slot":
        for s in (0.0, 0.9, 1.0):
            rows = [dict(cell, dr=[(e, k, a * s, ph, "win") for e, k, a, ph in dr] + [("SoR", 1, 0.002, ph, "win"), ("SoL", 1, -0.002, ph, "win")]) for ph in (0.0, 90.0)]
            d = FDW(rows, N=N, filt=0.004)
            um, ts, ys = np.zeros(2), [], []
            while d.t <= 42.864 + d.dt:
                ts.append(d.t), ys.append(0.5 * (d.y[3][1] - d.y[3][0]))
                if d.n % 4 == 0:
                    um = np.maximum(um, d.speed().max(0))
                if d.n % 16 == 0:
                    d.check()
                d.step1()
            g = [response(*(phasor(np.array(ts), np.array(ys), te) * fac), 0.002) for te in (38.864, 42.864)]
            print("   one slot of the plan, x%g: %.3f / %.3f at 38.864, %.3f / %.3f at 42.864, speed %.3f%s" % (s, *g[0], *g[1], um.max(), "" if np.isnan(d.dead).all() else " LOST"), flush=True)
            out["runs"].append(dict(scale=s, gain=[[float(x) for x in q] for q in g], speed=float(um.max())))
        json.dump(out, open(os.path.join(HERE, "s2_vload_%s_%s.json" % (what, name)), "w"), indent=1)
print("%.0f s" % (time.time() - tic))
