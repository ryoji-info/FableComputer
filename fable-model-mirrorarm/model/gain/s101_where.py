# -*- coding: utf-8 -*-
"""Second sitting: where in the loaded cells is the highest speed, and is it a matter of the grid?  Largest |u| in time at every face of the right half, one slot, pump on, input 0.01; cells of s81 (pump on Si) and the simple cell without load.
usage: s101_where.py <cells per half> [...]"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chain import *

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
CASES = [("s81_fix_085.json", "Si"), ("s81_free_085.json", "Si"), ("s81_fix_085.json", "T")]
out = []
for n in [int(a) for a in sys.argv[1:]]:
    m = (round(n * 0.5), round(n * 0.31), n - round(n * 0.5) - round(n * 0.31))
    R = []
    for fn, k in CASES:
        b = [q for q in json.load(open(os.path.join(HERE, fn)))["best"] if q["island"].split(":")[1] == k][0]["cand"]
        R.append(dict(stack=tuple(b["stack"]), len=tuple(b["len"]), lev=b["lev"], form="V", tau=b["tau"], load=b["load"], Rc=b["Rc"], dr=[(e, h, a, p, "win") for e, h, a, p, _ in b["pump"]] + [("SoR", 1, 0.01, 0.0, "win"), ("SoL", 1, -0.01, 0.0, "win")]))
    c = ChainRun("mirror", R, m, envs={"win": lambda t: window(t, 1)})
    U = torch.zeros((c.n + 1, c.B), dtype=torch.float64)
    f0 = c.rates

    def rates(h, q, P, t, o):
        f0(h, q, P, t, o)
        if h is c.h:
            torch.maximum(U, c.u.abs(), out=U)

    c.rates = rates
    c.go(10)
    u, x = U.numpy(), c.g.xf * LU
    for i, (fn, k) in enumerate(CASES):
        L, b0, b1 = c.g.L[i] * LU, c.g.b0[i] * LU, c.g.b1[i] * LU
        r = x[:, i] >= 0
        xx, uu = x[r, i], u[r, i]
        top = np.argsort(-uu)[:1][0]
        prof = {name: float(uu[(xx > a) & (xx <= b)].max()) for name, a, b in (("inner stretch without its last 15 nm", -1, b0 - 15), ("15 nm around the inner step of K", b0 - 15, b0 + 15), ("gap", b0 + 15, b1 - 15), ("15 nm around the outer step", b1 - 15, b1 + 15 if b1 + 15 < L - 13 else L - 13), ("last 13 nm (contact)", L - 13, L + 1))}
        out.append(dict(file=fn, pump_on=k, cells=n, highest=float(uu[top]), place_nm=float(xx[top]), half_length_nm=float(L), steps_nm=[float(b0), float(b1)], parts=prof))
        print("%d cells, %s %s: highest %.3f at %.0f nm (steps of K at %.0f and %.0f, end %.0f nm); " % (n, "fixed stack" if "fix" in fn else "free stack", k, uu[top], xx[top], b0, b1, L) + "; ".join("%s %.3f" % v for v in prof.items()), flush=True)
json.dump(out, open(os.path.join(HERE, "s101_where.json"), "w"), indent=0)
