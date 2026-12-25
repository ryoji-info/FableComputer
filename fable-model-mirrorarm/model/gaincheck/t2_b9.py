# -*- coding: utf-8 -*-
"""Test 2: known numbers that do not come from lane D.  (a) Table B9 of Part VI, third slot, read end 38.864, clock through the top gate (form P), quarter cell 5/5/5.
usage: t2_b9.py [p] [n1 n2 n3]"""
import json
import sys
import time

from tdg import *

p = int(sys.argv[1]) if len(sys.argv) > 1 else 5
ne = tuple(int(v) for v in sys.argv[2:5]) if len(sys.argv) > 4 else (5, 4, 5)
SET = 150.0
env = {"slots": lambda t: window((t - SET) % SLOT) if t >= SET else 0.0}
rows, known = [], []
for name, J, A, sig, src, wave, speed in (("control bit 0", 0.0, 0.140, -0.20, "density", 0.515, 0.386), ("control bit 1", 0.0, 0.140, 0.40, "density", 0.561, 0.304),
                                          ("final bit 0", 0.05975, 0.060, -0.20, "density", 0.423, 0.356), ("final bit 1", 0.05975, 0.060, 0.40, "density", 0.352, 0.252),
                                          ("control bit 0", 0.0, 0.140, -0.20, "pressure", 0.506, 0.360), ("control bit 1", 0.0, 0.140, 0.40, "pressure", 0.551, 0.296),
                                          ("final bit 0", 0.05975, 0.060, -0.20, "pressure", 0.423, 0.351), ("final bit 1", 0.05975, 0.060, 0.40, "pressure", 0.345, 0.247)):
    rows.append(dict(geom="quarter", stack=(5, 5, 5), len=MAIN, lev={"S1": sig}, form="P", dr=[("T", 1, A, 0.0, "slots")], src=src, J=J))
    known.append((name, src, wave, speed))
tic = time.time()
te = SET + 2 * SLOT + 38.864
d = DG(rows, ne=ne, p=p, grade=0.6, envs=env)
print("steps per period", d.npp, "elements", ne, "degree", p, flush=True)
ts, ys, um, um3 = [], [], np.zeros(d.B), np.zeros(d.B)
while d.t <= te + d.dt:
    if d.t > te - T0 - 3 * d.dt:
        ts.append(d.t), ys.append(d.y_ends()[1])
    if d.n % 5 == 0:
        u = np.abs(d.q / d.h).max((0, 1))
        um = np.maximum(um, u)
        if d.t > SET + 2 * SLOT:
            um3 = np.maximum(um3, u)
    if d.n % 16 == 0:
        d.check()
    d.step1()
Z = phasor(np.array(ts), np.array(ys), te)
out = []
for i, (n, s, w, sp) in enumerate(known):
    print("%-14s %-9s wave %.4f (third program %.3f)  speed %.4f (%.3f)%s" % (n, s, abs(Z[i]), w, um[i], sp, "" if np.isnan(d.dead[i]) else "  DEAD"), flush=True)
    out.append(dict(state=n, source=s, wave=abs(Z[i]), speed=um[i], table_wave=w, table_speed=sp))
print("%.0f s" % (time.time() - tic))
json.dump(dict(ne=ne, p=p, npp=d.npp, rows=out), open("t2_b9_p%d_%d-%d-%d.json" % ((p,) + ne), "w"), indent=1)
