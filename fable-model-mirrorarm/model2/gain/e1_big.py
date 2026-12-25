# -*- coding: utf-8 -*-
"""The loaded cell made for law G with inputs of a useful size: first program, one slot from rest, input at the best and at the worst phase (found with the small input), sizes 0.002 to 0.2 (shift asked for by the outer S gates).
Also the same cell under law M and at other friction times (small input).
usage: e1_big.py <out name> [tps=0.85] [m=3]"""
from gtools import *

opt = dict(a.split("=") for a in sys.argv[2:] if "=" in a)
tps, m = float(opt.get("tps", 0.85)), int(opt.get("m", 3))
C = json.load(open(os.path.join(HERE, "cells_final.json")))["loaded"]
C = dict(C, pump=[tuple(p) for p in C["pump"]], stack=tuple(C["stack"]), len=tuple(C["len"]))
f = shift_factor(C["stack"])
t0 = time.time()


def run(v, ph, scale=1.0, tps=tps, law="G"):
    """v, ph: arrays;  returns odd output phasor per input, speed, density"""
    rows = [row_of(C, scale, "win", tps, [("SoR", 1, float(a), float(p), "win"), ("SoL", 1, -float(a), float(p), "win")], load=1.0, Rc=57.2) for a, p in zip(v, ph)]
    c = LoadRun("mirror", rows, m, envs={"win": lambda t: window(t, 1)}, law=law)
    r = c.go(10, keep=False)
    t, y = c.odd()
    return phasor(t, y, 38.864) / np.asarray(v) * f, r["umax"].max(0), r["hmin"].min(0), ~np.isnan(r["dead"])


z, u, h, d = run([0.002, 0.002], [0.0, 90.0])
A = np.array([[z[0].real, z[1].real], [z[0].imag, z[1].imag]])
U, s, V = np.linalg.svd(A)
best, worst = [math.degrees(math.atan2(V[k, 1], V[k, 0])) for k in (0, 1)]
print("small input: gain %.3f / %.3f, best input phase %.1f deg, worst %.1f deg" % (s[0], s[1], best, worst), flush=True)
sizes = [0.002, 0.01, 0.03, 0.06, 0.1, 0.15, 0.2]
v = np.array(sizes * 2 + [-x for x in sizes])
ph = np.array([best] * 7 + [worst] * 7 + [best] * 7)
z, u, h, d = run(v, ph)
out = dict(cell=C, tps=tps, cells_per_half=21 * m, small_gain=s.tolist(), best_phase=best, worst_phase=worst, sizes=sizes, best=np.abs(z[:7]).tolist(), best_phase_out=np.degrees(np.angle(z[:7])).tolist(), worst=np.abs(z[7:14]).tolist(), best_other_sign=np.abs(z[14:]).tolist(), speed=u[:7].tolist(), density=h[:7].tolist(), lost=[bool(x) for x in d])
for k, x in enumerate(sizes):
    print("input %.3f: output per input %.2f at the best phase (output %.3f, phase %.1f deg), %.2f at the worst, %.2f for the other sign; speed %.3f, density %.2f%s" % (x, abs(z[k]), abs(z[k]) * x, np.degrees(np.angle(z[k])), abs(z[7 + k]), abs(z[14 + k]), u[k], h[k], " LOST" if d[k] or d[14 + k] else ""), flush=True)
print("%.0f s" % (time.time() - t0))
dump(out, "e1_big_%s.json" % sys.argv[1])
