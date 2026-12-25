# -*- coding: utf-8 -*-
"""Second sitting: does the voltage gain with load (table "With the next cell as a load", s81/s83, 54 to 84 cells per half) hold on finer grids?  One slot, input 0.01 on the outer S gates, load = capacitor of the next cell's outer S gate through 57.2 ohm um.
usage: s99_loadgrid.py <cells per half> [...]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chain import *

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
CASES = [("s81_fix_085.json", "Si"), ("s81_fix_085.json", "So"), ("s81_fix_085.json", "T"), ("s81_free_085.json", "Si"), ("s81_free_085.json", "So")]
t0 = time.time()
path = os.path.join(HERE, "s99_loadgrid.json")
out = json.load(open(path)) if os.path.exists(path) else []
for n in [int(a) for a in sys.argv[1:]]:
    m = (round(n * 0.5), round(n * 0.31), n - round(n * 0.5) - round(n * 0.31))
    R, C = [], []
    for fn, k in CASES:
        b = [q for q in json.load(open(os.path.join(HERE, fn)))["best"] if q["island"].split(":")[1] == k][0]["cand"]
        C.append(b)
        for s in (0.0, 1.0):
            for ph in (0.0, 90.0):
                R.append(dict(stack=tuple(b["stack"]), len=tuple(b["len"]), lev=b["lev"], form="V", tau=b["tau"], load=b["load"], Rc=b["Rc"], dr=[(e, h, a * s, p, "win") for e, h, a, p, _ in b["pump"]] + [("SoR", 1, 0.01, ph, "win"), ("SoL", 1, -0.01, ph, "win")]))
    c = ChainRun("mirror", R, m, envs={"win": lambda t: window(t, 1)})
    r = c.go(10)
    t, y = c.odd()
    Z = phasor_at(t, y, 38.864)
    s = []
    for i, ((fn, k), b) in enumerate(zip(CASES, C)):
        g = [svd2(Z[4 * i + 2 * j], Z[4 * i + 2 * j + 1], 0.01)[1] * shift_factor(tuple(b["stack"])) for j in (0, 1)]
        u = float(r["umax"][:, 4 * i + 2:4 * i + 4].max())
        out.append(dict(file=fn, pump_on=k, cells=list(m), gain_no_pump=float(g[0][0]), gain=float(g[1][0]), worst=float(g[1][1]), speed=u))
        s.append("%s %s %.2f -> %.2f; %.2f (%.3f)" % ("fixed stack" if "fix" in fn else "free stack", k, g[0][0], g[1][0], g[1][1], u))
    print("%d cells per half %s: %s | %.0f s" % (n, m, "   ".join(s), time.time() - t0), flush=True)
    json.dump(out, open(path, "w"), indent=0)
