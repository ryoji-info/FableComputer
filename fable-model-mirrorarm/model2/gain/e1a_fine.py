# -*- coding: utf-8 -*-
"""E1(a), finer: Part V's cell under law G between the pumps 0.25 and 0.31, middle held through R ohm um: how the pumped state goes from period to period, where the rate crosses 0, and where the pumped state itself is lost (second program; then the first at the crossing).
usage: e1a_fine.py <R> <p> [<p> ...] [m=3] [nper=30] [sm=0.2]"""
from gtools import *

opt = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
v = [float(a) for a in sys.argv[1:] if "=" not in a]
R, P = v[0], v[1:]
m, nper, sm = int(opt.get("m", 3)), int(opt.get("nper", 30)), float(opt.get("sm", 0.2))
rows = [dict(stack=(2, 2, 2), len=PART5, form="P", hold=R, dr=N.pump(p)) for p in P]
c = N.Half(rows, m, law="G", sm=sm, ramp=6.0, dt_factor=float(opt.get("dt", 1.0)))
g, u, h, q0 = [], [], [], []
with np.errstate(all="ignore"):
    for k in range(nper):
        a, b, d, z = c.period(rec=True)
        g.append(np.where(c.dead, np.nan, a)), u.append(b), h.append(d), q0.append(z["Q0"].copy())
g, u, h, q0 = map(np.array, (g, u, h, q0))
print("R %g, %d cells, smoothing %.2f, %d steps per period" % (R, c.n, sm, c.npp))
for i, p in enumerate(P):
    print("p %.3f%s" % (p, "  LOST" if c.dead[i] else ""))
    print("   growth  " + " ".join("%+.3f" % x for x in g[:, i]))
    print("   speed   " + " ".join("%.3f" % x for x in u[:, i]))
    print("   density " + " ".join("%.3f" % x for x in h[:, i]))
    print("   mean current at x = 0 " + " ".join("%+.4f" % x for x in q0[:, i]))
dump(dict(R=R, p=P, m=m, sm=sm, growth=g.tolist(), speed=u.tolist(), density=h.tolist(), mean_current=q0.tolist(), lost=c.dead.tolist()), "e1a_fine_R%g_m%d%s.json" % (R, m, opt.get("name", "")))
