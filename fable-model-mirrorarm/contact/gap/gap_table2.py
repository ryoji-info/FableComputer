# -*- coding: utf-8 -*-
"""Held states of the ten grid points of Part VI's Table 2 and of the three weaker clocks of Table 5, as published and with every end right (density or pressure kept), both codes.
Without noise, three slots, third one read.  Question: which numbers of the second code's column change, and does any grid point come over the limit of the fluid speed, 0.386?
No file of the package is changed.  Subagent "gap", 23 December 2026.
usage: gap_table2.py second [cells] | first [cells] | try         -> raw_table2_second_<cells>.json, raw_table2_first_<cells>.json"""
import json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
# number of the grid point: bias, clock, (source-side level, drain-side level) of bit 0 and bit 1
POINTS = {1: (0.7, 0.0197, (-0.10, 0.0), (0.10, 0.0)), 2: (0.7, 0.040, (-0.10, 0.0), (0.10, 0.0)), 3: (0.7, 0.0197, (-0.10, 0.0), (0.30, 0.0)), 4: (0.7, 0.040, (-0.10, 0.0), (0.30, 0.0)),
          5: (0.7, 0.040, (-0.05, 0.0), (0.30, 0.0)), 6: (0.7, 0.040, (0.0, 0.0), (0.40, 0.40)), 7: (0.5, 0.030, (-0.20, 0.0), (0.20, 0.0)), 8: (0.5, 0.060, (-0.20, 0.0), (0.20, 0.0)),
          9: (0.5, 0.060, (-0.20, 0.0), (0.40, 0.0)), 10: (0.5, 0.060, (-0.10, 0.0), (0.40, 0.0)), "N 0.060": (0.0, 0.060, (-0.20, 0.0), (0.40, 0.0)), "N 0.080": (0.0, 0.080, (-0.20, 0.0), (0.40, 0.0)),
          "N 0.100": (0.0, 0.100, (-0.20, 0.0), (0.40, 0.0))}
STATES = sorted({(f, c, l) for f, c, a, b in POINTS.values() for l in (a, b)})


def put(name, obj):
    fn = os.path.join(HERE, name); json.dump(obj, open(fn + ".tmp", "w"), indent=0); os.replace(fn + ".tmp", fn); print("stored", fn, flush=True)


def second(cells=240, steps=None):
    import torch
    import gap_second as S
    torch.set_num_threads(2); C, P = S.C, S.P; out = []; t0 = time.time(); m = None
    V = [("published", dict(place="outside", number="two", drain="outside", ghostq="speed")), ("density", dict(place="x0", number="one", drain="end", time="mid")), ("pressure", dict(place="x0", number="pressure", drain="end", time="mid"))]
    for batch in (V[:1], V[1:]):
        items = [(n, v, s) for n, v in batch for s in STATES]; rows = [dict(C.row(l[0], c, f, nslot=3), l2=[l[1]] * 3, **v) for _, v, (f, c, l) in items]
        eng = S.GhostEngine(rows, dev="cpu", ncell=cells) if batch[0][0] == "published" else S.x0_engine(rows, cells)
        C.log("table 2, second code:", len(rows), "rows,", cells, "cells, m", eng.m, "needed", eng.m_need, "Newton", max(eng.newton_res))
        if steps:
            for j in range(steps):
                eng.step(j % S.R3.BLK)
            print("tried", steps, "steps, finite:", bool(torch.isfinite(eng.h).all())); continue
        res = eng.run(3 * P.SLOT + 1.0, log=C.log); Z, um, _ = C.read_rows(eng, res, 3)
        for i, (n, v, (f, c, l)) in enumerate(items):
            out.append(dict(ends=n, bias=f, clock=c, level=list(l), Z=[[[z.real, z.imag] for z in zk] for zk in Z[i]], umax=float(res["um"][i].max()), bad=bool(res["bad"][i])))
        put("raw_table2_second_%d.json" % cells, dict(cells=cells, m=eng.m, read_ends=C.RT, seconds=time.time() - t0, rows=out))


def first(N=99, steps=None):
    import gap_first as A
    A.torch.set_num_threads(2); G, L, E, H = A.G, A.C.L, A.C.E, A.H; t0 = time.time()
    V = [("published", dict(number="two", zero=False, mirror="even")), ("density", dict(number="one", zero=True, mirror="mass")), ("pressure", dict(number="pressure", zero=True, mirror="mass"))]
    items = [(n, v, s) for n, v in V for s in STATES]; A.FLAGS[:] = [v for _, v, _ in items]; B = len(items); amp = np.array([s[1] for _, _, s in items]); npp = 400 * (N + 1) // 100

    def gsw(t):                                                                 # as held.run_held
        w, _ = E.window(t - H.TSET, 3, S=E.SLOT, edge=4.0); g = np.zeros((len(t), B, 1, 3)); g[:, :, 0, 2] = amp[None] * w[:, None] * np.sin(E.W0 * t)[:, None]; return g
    sim = A.GapSim(N, npp, ["G1"] * B, J=[s[0] * A.C.JTH for _, _, s in items], sig0=np.array([[list(s[2])] for _, _, s in items]), gsw=gsw, C=1, visc=True, dec=max(1, npp // 150), yref=True, **L.mat([True] * B, B))
    if steps:
        sim.run(steps); print("tried", steps, "steps, dead:", int(sim.dead.sum())); return
    sim.run(int(math.ceil((H.TSET + 3 * E.SLOT + 1.0) / sim.dt))); t, y = sim.series(); um = sim.umax_np()[:, 0]
    Z = np.moveaxis(np.array([[L.ph(t, y[:, :, 0], E.W0, H.TSET + j * E.SLOT + tr, 1) for tr in H.TR5] for j in range(3)]), 2, 0)                       # (row, slot, read end)
    put("raw_table2_first_%d.json" % N, dict(cells=N, npp=npp, read_ends=H.TR5, seconds=time.time() - t0, rows=[dict(ends=n, bias=s[0], clock=s[1], level=list(s[2]), Z=[[[z.real, z.imag] for z in zk] for zk in Z[i]], umax=float(um[i]), bad=bool(sim.dead[i])) for i, (n, _, s) in enumerate(items)]))


def tables(c1=99, c2=240):
    """half the wave for unequal bits (the margin of SUM without noise), angle and largest speed of every point: published, every end right with the density / the pressure kept"""
    import cmath
    data = {}
    for code, fn in (("first", "raw_table2_first_%d.json" % c1), ("second", "raw_table2_second_%d.json" % c2)):
        if os.path.exists(os.path.join(HERE, fn)):
            d = json.load(open(os.path.join(HERE, fn))); e = d["read_ends"].index(38.864)
            for r in d["rows"]:
                assert not r["bad"], r
                data[code, r["ends"], r["bias"], r["clock"], tuple(r["level"])] = (complex(*r["Z"][2][e]), r["umax"])
    out = ["| point | code | half the wave for unequal bits: published; density; pressure | angle | largest speed without noise: published; density; pressure | change of the wave | change of the speed |", "|---|---|---|---|---|---|---|"]; J = {}
    for k, (f, c, a, b) in POINTS.items():
        for code in ("first", "second"):
            try:
                v = [(data[code, n, f, c, a], data[code, n, f, c, b]) for n in ("published", "density", "pressure")]
            except KeyError:
                continue
            w = [abs(y[0] - x[0]) / 2 for x, y in v]; g = [math.degrees(cmath.phase(y[0] / x[0])) for x, y in v]; u = [max(x[1], y[1]) for x, y in v]; s = [(abs(x[0]), abs(y[0])) for x, y in v]
            J["%s | %s" % (k, code)] = dict(half_wave=w, angle=g, speed=u, sizes=s)
            out.append("| %s | %s | %.4f; %.4f; %.4f | %.1f; %.1f; %.1f | %.3f; %.3f; %.3f | %+.1f; %+.1f %% | %+.1f; %+.1f %% |" % (k, code, *w, *g, *u, 100 * (w[1] / w[0] - 1), 100 * (w[2] / w[0] - 1), 100 * (u[1] / u[0] - 1), 100 * (u[2] / u[0] - 1)))
    return out, J


# largest fluid speed on the tuning rows with thermal noise, first / second code (part6.md, Table 2, lines 336 to 345; Table 5, lines 510 to 512)
TUNING = {1: (0.292, 0.284), 2: (0.365, 0.352), 3: (0.293, 0.293), 4: (0.370, 0.363), 5: (0.349, 0.337), 6: (0.322, 0.316), 7: (0.274, 0.273), 8: (0.370, 0.356), 9: (0.369, 0.355), 10: (0.343, 0.331),
          "N 0.060": (0.215, 0.197), "N 0.080": (0.266, 0.238), "N 0.100": (0.305, 0.265)}


def summary():
    """gap between the codes at the thirteen working points; change of each code; expected speed on the tuning rows = published value + change of the held state (inferred, not run)"""
    J = tables()[1]; R = {}; pct = lambda a, b: 100 * (a / b - 1); ten = [k for k in POINTS if isinstance(k, int)]; con = [k for k in POINTS if not isinstance(k, int)]
    for name, ks in (("ten grid points", ten), ("control, three weaker clocks", con)):
        for i, e in enumerate(("published", "density", "pressure")):
            f, s = [[J["%s | %s" % (k, c)] for k in ks] for c in ("first", "second")]
            R["%s, %s" % (name, e)] = dict(gap_wave=[pct(a["half_wave"][i], b["half_wave"][i]) for a, b in zip(f, s)], gap_speed=[pct(a["speed"][i], b["speed"][i]) for a, b in zip(f, s)], gap_angle=[a["angle"][i] - b["angle"][i] for a, b in zip(f, s)],
                                           change_wave_first=[pct(a["half_wave"][i], a["half_wave"][0]) for a in f], change_wave_second=[pct(b["half_wave"][i], b["half_wave"][0]) for b in s],
                                           change_speed_first=[pct(a["speed"][i], a["speed"][0]) for a in f], change_speed_second=[pct(b["speed"][i], b["speed"][0]) for b in s],
                                           expected_speed_first=[TUNING[k][0] + a["speed"][i] - a["speed"][0] for k, a in zip(ks, f)], expected_speed_second=[TUNING[k][1] + b["speed"][i] - b["speed"][0] for k, b in zip(ks, s)])
    return R


def table5():
    """the held states of Table 5 without noise: published ends; every end right with the density / the pressure kept; first / second code"""
    import analyse as A
    J = tables()[1]; F, S = A.first(99), A.second(240); out = ["| drift; clock | ends | sizes of bit 0 and bit 1 | phase between them | wave for unequal bits | half of it (margin without noise) | largest speed without noise |", "|---|---|---|---|---|---|---|"]; data = {}
    K1 = [A.key1(set(), "one"), A.key1({"N", "Z", "M"}, "one"), A.key1({"N", "Z", "M"}, "pressure")]; K2 = [A.key2(set(), "one"), A.key2(set("PNDT"), "one"), A.key2(set("PNDT"), "pressure")]
    for name, d in (("none; 0.060", "N 0.060"), ("none; 0.080", "N 0.080"), ("none; 0.100", "N 0.100"), ("none; 0.120", "N 0.120"), ("none; 0.140", "N 0.140"), ("0.5 of the threshold; 0.060", "D 0.060")):
        for i, e in enumerate(("published", "density", "pressure")):
            v = []
            for code, G, K in (("first", F, K1), ("second", S, K2)):
                if d + " | " + code in J:
                    x = J[d + " | " + code]; v.append((x["sizes"][i][0], x["sizes"][i][1], x["angle"][i], 2 * x["half_wave"][i], x["speed"][i]))
                else:
                    q = A.Q(G.get(K[i]), d); v.append((q["size 0"], q["size 1"], q["angle"], q["unequal"], max(q["speed 0"], q["speed 1"])) if q else None)
            if all(v):
                a, b = v; data[name + " | " + e] = dict(first=a, second=b)
                out.append("| %s | %s | %.3f, %.3f / %.3f, %.3f | %.1f / %.1f | %.3f / %.3f | %.4f / %.4f | %.3f / %.3f |" % (name, "as published" if e == "published" else "every end right, %s kept" % e, a[0], a[1], b[0], b[1], a[2], b[2], a[3], b[3], a[3] / 2, b[3] / 2, a[4], b[4]))
    return out, data


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("second", "first", "try", "tables"):
        sys.exit(__doc__)
    if a[0] == "try":
        second(60, 20); first(24, 20)
    elif a[0] == "tables":
        print("\n".join(tables()[0])); print("\n".join(table5()[0])); [print(k, {q: "%.4f to %.4f" % (min(v), max(v)) for q, v in x.items()}) for k, x in summary().items()]
    else:
        dict(second=second, first=first)[a[0]](*[int(x) for x in a[1:]])
