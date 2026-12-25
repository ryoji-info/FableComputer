# -*- coding: utf-8 -*-
"""As e1_big.py, for several strengths of the 2-THz voltage in one batch: output per input of the loaded law-G cell against the size of the input, at the best input phase of the small signal, and the size at which the output is as large as the input (what a one-way row of equal cells would settle at).
usage: e1_big2.py <out name> <scale,scale,...> [tps=0.85] [m=3] [Rc=57.2] [sizes=...]"""
from gtools import *

opt = dict(a.split("=") for a in sys.argv[3:] if "=" in a)
SC = [float(v) for v in sys.argv[2].split(",")]
tps, m, Rc = float(opt.get("tps", 0.85)), int(opt.get("m", 3)), float(opt.get("Rc", 57.2))
sizes = [float(v) for v in opt.get("sizes", "0.01,0.03,0.05,0.08,0.11,0.14,0.17,0.2").split(",")]
C = json.load(open(os.path.join(HERE, "cells_final.json")))["loaded"]
C = dict(C, pump=[tuple(p) for p in C["pump"]], stack=tuple(C["stack"]), len=tuple(C["len"]))
f = shift_factor(C["stack"])
t0 = time.time()


def run(v, ph, sc):
    rows = [row_of(C, float(s), "win", tps, [("SoR", 1, float(a), float(p), "win"), ("SoL", 1, -float(a), float(p), "win")], load=1.0, Rc=Rc) for a, p, s in zip(v, ph, sc)]
    c = LoadRun("mirror", rows, m, envs={"win": lambda t: window(t, 1)}, law="G")
    r = c.go(10, keep=False)
    t, y = c.odd()
    return phasor(t, y, 38.864) / np.asarray(v) * f, r["umax"].max(0), r["hmin"].min(0), ~np.isnan(r["dead"])


n = len(SC)
z, u, h, d = run([0.002] * (2 * n), [0.0, 90.0] * n, np.repeat(SC, 2))
best, small = [], []
for i in range(n):
    A = np.array([[z[2 * i].real, z[2 * i + 1].real], [z[2 * i].imag, z[2 * i + 1].imag]])
    U, s, V = np.linalg.svd(A)
    best.append(math.degrees(math.atan2(V[0, 1], V[0, 0])))
    small.append(s.tolist())
k = len(sizes)
z, u, h, d = run(sizes * n, np.repeat(best, k), np.repeat(SC, k))
out = dict(cell=C, tps=tps, Rc=Rc, cells_per_half=21 * m, sizes=sizes, cases=[])
for i, s in enumerate(SC):
    g = np.abs(z[i * k:(i + 1) * k])
    uu, hh = u[i * k:(i + 1) * k], h[i * k:(i + 1) * k]
    fix = None
    gg, xx = np.r_[small[i][0], g], np.r_[0.002, sizes]
    for a in range(len(gg) - 1):
        if gg[a] >= 1 > gg[a + 1]:
            w = (gg[a] - 1) / (gg[a] - gg[a + 1])
            uf = np.r_[uu[0], uu]
            hf = np.r_[hh[0], hh]
            fix = dict(size=float(xx[a] + w * (xx[a + 1] - xx[a])), speed=float(uf[a] + w * (uf[a + 1] - uf[a])), density=float(hf[a] + w * (hf[a + 1] - hf[a])))
            break
    out["cases"].append(dict(scale=s, small_gain=small[i], best_phase=best[i], output_per_input=g.tolist(), speed=uu.tolist(), density=hh.tolist(), lost=[bool(x) for x in d[i * k:(i + 1) * k]], output_equals_input_at=fix))
    print("voltage x %.2f: small %.2f/%.2f | %s | output = input at %s" % (s, small[i][0], small[i][1], "  ".join("%.2f: %.2f (u %.3f, h %.2f)" % (a, b, c, e) for a, b, c, e in zip(sizes, g, uu, hh)), fix and "%.3f, speed %.3f, density %.2f" % (fix["size"], fix["speed"], fix["density"])), flush=True)
print("%.0f s" % (time.time() - t0))
dump(out, "e1_big2_%s.json" % sys.argv[1])
