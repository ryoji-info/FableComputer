# -*- coding: utf-8 -*-
"""Second sitting: the closed cell with a load (best row of s81_loadsearch.py), checked and varied: grid, smoothing, contact resistance, size of the load, friction time, voltage, input.
usage: s83_loadcheck.py <search file> <kind> <cells: m or n1,n2,n3> [sm=0.2]"""
import json
import os
import sys
import time

fn, kind = sys.argv[1], sys.argv[2]
m = tuple(int(v) for v in sys.argv[3].split(",")) if "," in sys.argv[3] else int(sys.argv[3])
opt = dict(a.split("=") for a in sys.argv[4:] if "=" in a)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chain import *

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
b = [q for q in json.load(open(os.path.join(HERE, fn)))["best"] if q["island"] == kind][0]["cand"]
sm = float(opt.get("sm", 0.2))
sf = shift_factor(tuple(b["stack"]))
V = [("as found", {}), ("no pump", dict(s=0.0)), ("voltage x 0.8", dict(s=0.8)), ("voltage x 0.9", dict(s=0.9)), ("input 0.03", dict(v=0.03)), ("input 0.06", dict(v=0.06)), ("Rc 0", dict(Rc=0.0)), ("Rc 100", dict(Rc=100.0)), ("Rc 200", dict(Rc=200.0)),
     ("load 0", dict(load=0.0)), ("load 0.5", dict(load=0.5)), ("load 2", dict(load=2.0)), ("0.40 ps", dict(tau=TAU * 0.4 / 0.85)), ("0.40 ps, no pump", dict(tau=TAU * 0.4 / 0.85, s=0.0)), ("0.60 ps", dict(tau=TAU * 0.6 / 0.85)), ("1.2 ps", dict(tau=TAU * 1.2 / 0.85)), ("lengths x 0.97", dict(f=0.97)), ("lengths x 1.03", dict(f=1.03))]
R = []
for n, k in V:
    s, v, f = k.get("s", 1.0), k.get("v", 0.01), k.get("f", 1.0)
    for ph in (0.0, 90.0):
        R.append(dict(stack=tuple(b["stack"]), len=tuple(x * f for x in b["len"]), lev=b["lev"], form="V", tau=k.get("tau", b["tau"]), load=k.get("load", b["load"]), Rc=k.get("Rc", b["Rc"]), dr=[(e, h, a * s, p, "win") for e, h, a, p, _ in b["pump"]] + [("SoR", 1, v, ph, "win"), ("SoL", 1, -v, ph, "win")]))
t0 = time.time()
cell.SMOOTH = sm
c = ChainRun("mirror", R, m, envs={"win": lambda t: window(t, 1)})
r = c.go(10)
t, y = c.odd()
Z = phasor_at(t, y, 38.864)
out = []
print("%s %s: stack %s nm, lengths %s nm, density %.3f, voltage %.4f; cells %s, smoothing %.2f" % (fn, kind, "/".join("%.2f" % v for v in b["stack"]), "/".join("%.1f" % v for v in b["len"]), 1 + b["lev"]["T"], b["pump"][0][2], m, sm), flush=True)
for i, (n, k) in enumerate(V):
    g = svd2(Z[2 * i], Z[2 * i + 1], k.get("v", 0.01))[1] * sf
    o = dict(name=n, gain=float(g[0]), worst=float(g[1]), speed=float(r["umax"][:, 2 * i:2 * i + 2].max()), dead=bool((~np.isnan(r["dead"][2 * i:2 * i + 2])).any()))
    out.append(o)
    print("   %-18s voltage gain with load %.2f; worst phase %.2f (speed %.2f)%s" % (n, o["gain"], o["worst"], o["speed"], " DEAD" if o["dead"] else ""), flush=True)
json.dump(dict(file=fn, kind=kind, cand=b, cells=m, sm=sm, rows=out), open(os.path.join(HERE, "s83_%s_%s_m%s_sm%s.json" % (os.path.basename(fn).replace(".json", ""), kind.split(":")[1], str(sys.argv[3]).replace(",", "-"), opt.get("sm", "0.2"))), "w"), indent=0)
print("%.0f s" % (time.time() - t0))
