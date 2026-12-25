# -*- coding: utf-8 -*-
"""Stage B, part B3: is the difference between this lane's program and the others under law M a matter of how the force of the pressure is written at a front?  Written 24 December 2026.  Processor only (sim3.py, one line changed in memory).   writes b_cons.json
This lane (as Part VI's first code): force = -(h_j / m) x (difference of phi to the next node).  In a front the momentum is then not conserved: the sum over the front depends on its shape.  Changed: h_j -> mean of the two nodes of the difference;
where m, K and V are uniform the force is then the difference of K h^2 / 2, which conserves momentum also in a jump (the second program b_indep.py has this form).  For smooth fields both are the same to second order.
Rates of a small odd wave of run B's cell under law M: pump over 6 units, 40 carrier periods, then two runs with +-1e-6 for 40 periods, slope of ln|Z| over the periods 20 to 39.
usage: b_cons.py <old|new> <cells> <steps per half period> <scale> [scale ...]"""
import json
import math
import os
import sys
import time

import numpy as np

import b_card as C
import b_closed as Q
import cell3 as M
import sim3
from cell3 import HERE, NU0, PS, TC, TEE

FORM, N, npp, SC = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), [float(a) for a in sys.argv[4:]]
if FORM == "new":
    def rate(self, h, w, P, p, plus, f):
        j = self.job; idx = 1 / self.c.dx; x = self.parts(h, w, P, p); g = self.ghosts(h, w, P, p, x); assert not self.lawG and self.c.mirror and not j.Gc.any() and not j.J.any()
        dq, du, dA, dC = ((v[:, 2:] - v[:, 1:-1] if plus else v[:, 1:-1] - v[:, :-2]) * idx for v in g); H = np.concatenate([h[:, 1:2], h, h[:, -2:-1]], 1); hm = 0.5 * (h + (H[:, 2:] if plus else H[:, :-2]))
        return -dq, -dA - hm / p["m"] * dC - w * self.itau, (NU0 * h * du - P) / TEE, 0.0 * h, (dq, dA, dC, du), x
    sim3.Sim.rate = rate
d = Q.block("run_B"); ln = d["half_lengths_nm"]; c = M.Cell("mirror", (ln["Si"], ln["gap"], ln["So"]), d["stack_nm"], N=N); t0 = time.time()
rows = [dict(form="V", lv0=dict(d["levels"]), fast=[dict(v, a=v["a"] * s) for v in d["voltages_at_scale_1"]]) for s in SC for _ in range(3)]; job = C.steady(c, rows, "M", npp); n = 80 * npp; a = sim3.run(job, nsteps=n)["state"]
for k in range(1, 3):
    a[k::3, 0] += (1e-6 if k == 1 else -1e-6) * np.sin(math.pi / 2 * c.x / c.L) * job.start(0)[k::3, 0]
g = npp // 20; y, um, step = [], np.zeros(len(SC)), np.zeros(len(SC))
for k in range(40 * 40):
    o = 0.5 * (a[:, 0, -1] - a[:, 0, 0]); y.append((o[1::3] - o[2::3]) / 2e-6); r = sim3.run(job, nsteps=g, state=a, n0=n + k * g); a = r["state"]; um = np.maximum(um, r["umax"][::3]); step = np.maximum(step, np.abs(np.diff(a[::3, 0], axis=1)).max(1))
t = ((n + g * np.arange(1600)) * job.dt).reshape(40, 40); y = np.array(y).reshape(40, 40, -1); Z = np.array([2j / 40 * (np.exp(-1j * M.W0 * a)[:, None] * (b - b.mean(0))).sum(0) for a, b in zip(t, y)]); f = os.path.join(HERE, "b_cons.json"); out = json.load(open(f))["rows"] if os.path.exists(f) else []
for i, s in enumerate(SC):
    q = float(np.polyfit(np.arange(20, 40), np.log(np.abs(Z[20:, i])), 1)[0] / (TC * PS)); out.append(dict(force=FORM, cells=N, npp=npp, scale=s, rate_per_ps=q, umax=float(um[i]), largest_step=float(step[i]), Z=[Z[:, i].real.tolist(), Z[:, i].imag.tolist()])); print("force %s, %d cells, %d steps, x %.2f: rate %.4f, speed %.4f, largest step from node to node %.3f; %.0f s" % (FORM, N, npp, s, q, um[i], step[i], time.time() - t0), flush=True)
json.dump(dict(what="run B's cell, law M, two forms of the pressure force in this lane's program", rows=out), open(f, "w"))
